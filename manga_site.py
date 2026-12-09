"""MANGA.TL — сайт-переводчик манги EN → RU (Gemini API) в одном файле.

Запуск:
    pip install -r requirements.txt
    python manga_site.py
Откройте http://127.0.0.1:8000

Нужен Python 3.10+ и файл .env рядом:
    GEMINI_API_KEY=...
    FONT_PATH=путь/к/шрифту.ttf   (необязательно)
"""

import asyncio
import base64
import io
import ipaddress
import json
import logging
import os
import re
import socket
import threading
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Sequence
from urllib.parse import ParseResult, urljoin, urlparse

import aiohttp
import numpy as np
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from google import genai
from google.genai import types
from PIL import Image, ImageDraw, ImageFont

# ============================================================================
# Настройки
# ============================================================================

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    font_path: str | None = None
    gemini_model: str = "gemini-3.8-flash"
    ocr_gpu: bool = False
    download_timeout: float = 20.0
    max_image_bytes: int = 20 * 1024 * 1024
    max_concurrent_jobs: int = 2
    log_level: str = "INFO"


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def load_settings() -> Settings:
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Не задан GEMINI_API_KEY. Создайте файл .env с ключом из Google AI Studio."
        )

    return Settings(
        gemini_api_key=api_key,
        font_path=os.getenv("FONT_PATH", "").strip() or None,
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip(),
        ocr_gpu=_env_bool("OCR_GPU", False),
        max_concurrent_jobs=max(1, int(os.getenv("MAX_CONCURRENT_JOBS", "2"))),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )


# ============================================================================
# Исключения
# ============================================================================

class PageTranslationError(Exception):
    def __init__(self, user_message: str) -> None:
        super().__init__(user_message)
        self.user_message = user_message


class DownloadError(PageTranslationError):
    pass


class OCRError(PageTranslationError):
    pass


class NoTextFoundError(PageTranslationError):
    pass


class TranslationError(PageTranslationError):
    pass


class TypesettingError(PageTranslationError):
    pass


# ============================================================================
# Загрузка изображения
# ============================================================================

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}
GENERIC_CONTENT_TYPES = {"", "application/octet-stream", "binary/octet-stream"}
MAX_REDIRECTS = 5
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)


def validate_url(url: str) -> ParseResult:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise DownloadError(
            "Это не похоже на ссылку. Пришлите адрес, начинающийся с http:// или https://"
        )
    return parsed


async def _ensure_public_host(host: str) -> None:
    """Защита от SSRF: не ходим на localhost и во внутренние сети."""
    loop = asyncio.get_running_loop()
    try:
        infos = await loop.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise DownloadError("Не удалось найти сайт по этой ссылке.") from exc
    for info in infos:
        raw_ip = str(info[4][0]).split("%")[0]
        try:
            ip = ipaddress.ip_address(raw_ip)
        except ValueError:
            continue
        if not ip.is_global:
            raise DownloadError("Эта ссылка ведёт на недоступный адрес.")


def _is_image_response(content_type: str, parsed: ParseResult) -> bool:
    if content_type in ALLOWED_CONTENT_TYPES:
        return True
    ext = PurePosixPath(parsed.path).suffix.lower()
    return content_type in GENERIC_CONTENT_TYPES and ext in ALLOWED_EXTENSIONS


def _verify_image(data: bytes) -> None:
    try:
        with Image.open(io.BytesIO(data)) as img:
            img.verify()
    except (OSError, Image.DecompressionBombError) as exc:
        raise DownloadError("Файл не удалось открыть как изображение.") from exc


async def download_image(
    url: str, *, timeout: float = 20.0, max_bytes: int = 20 * 1024 * 1024
) -> bytes:
    """Скачивает картинку по URL и возвращает её байты."""
    parsed = validate_url(url)
    referer = f"{parsed.scheme}://{parsed.netloc}/"
    headers = {
        "User-Agent": USER_AGENT,
        "Referer": referer,
        "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    client_timeout = aiohttp.ClientTimeout(total=timeout, connect=10)

    try:
        async with aiohttp.ClientSession(headers=headers, timeout=client_timeout) as session:
            current = url.strip()
            for _ in range(MAX_REDIRECTS + 1):
                parsed = validate_url(current)
                await _ensure_public_host(parsed.hostname or "")
                async with session.get(current, allow_redirects=False) as resp:
                    if resp.status in {301, 302, 303, 307, 308}:
                        location = resp.headers.get("Location")
                        if not location:
                            raise DownloadError("Сайт вернул некорректный редирект.")
                        current = urljoin(current, location)
                        continue
                    return await _read_response(resp, parsed, max_bytes)
            raise DownloadError("Слишком много перенаправлений по этой ссылке.")
    except asyncio.TimeoutError as exc:
        raise DownloadError("Сайт слишком долго отвечает. Попробуйте позже.") from exc
    except aiohttp.ClientError as exc:
        logger.warning("Download failed for %s: %s", url, exc)
        raise DownloadError("Не удалось скачать изображение: проблема с сетью или сайтом.") from exc


async def _read_response(
    resp: aiohttp.ClientResponse, parsed: ParseResult, max_bytes: int
) -> bytes:
    if resp.status in {401, 403}:
        raise DownloadError(f"Сайт запретил скачивание (код {resp.status}).")
    if resp.status == 404:
        raise DownloadError("По этой ссылке ничего нет (404).")
    if resp.status != 200:
        raise DownloadError(f"Сайт ответил ошибкой (код {resp.status}).")

    content_type = resp.headers.get("Content-Type", "").split(";")[0].strip().lower()
    if not _is_image_response(content_type, parsed):
        raise DownloadError(
            "Ссылка ведёт не на изображение. Нужен прямой адрес JPG, PNG или WEBP."
        )
    if resp.content_length and resp.content_length > max_bytes:
        raise DownloadError(
            f"Изображение слишком большое (максимум {max_bytes // 1024 // 1024} МБ)."
        )

    buffer = bytearray()
    async for chunk in resp.content.iter_chunked(64 * 1024):
        buffer.extend(chunk)
        if len(buffer) > max_bytes:
            raise DownloadError(
                f"Изображение слишком большое (максимум {max_bytes // 1024 // 1024} МБ)."
            )
    if not buffer:
        raise DownloadError("Сайт вернул пустой файл.")

    data = bytes(buffer)
    _verify_image(data)
    return data


# ============================================================================
# OCR и перевод через Gemini API
# ============================================================================

BBox = tuple[int, int, int, int]


@dataclass(frozen=True)
class TextBlock:
    index: int
    text: str
    bbox: BBox  # (x0, y0, x1, y1)


class OCRReader:
    """Обёртка над EasyOCR. Модель грузится лениво при первом вызове."""

    def __init__(self, languages: Sequence[str] = ("en",), use_gpu: bool = False) -> None:
        self._languages = list(languages)
        self._use_gpu = use_gpu
        self._reader = None
        self._lock = threading.Lock()

    def _get_reader(self):
        if self._reader is None:
            import easyocr

            logger.info("Загружаю модель EasyOCR (первый запуск может занять время)...")
            self._reader = easyocr.Reader(
                self._languages, gpu=self._use_gpu, verbose=False
            )
        return self._reader

    def read_blocks(self, image_bytes: bytes) -> list[TextBlock]:
        """Блокирующая функция — вызывайте через asyncio.to_thread."""
        try:
            with Image.open(io.BytesIO(image_bytes)) as img:
                array = np.asarray(img.convert("RGB"))
        except (OSError, Image.DecompressionBombError) as exc:
            raise OCRError("Не удалось открыть изображение.") from exc

        try:
            with self._lock:
                raw = self._get_reader().readtext(array, paragraph=True)
        except Exception as exc:
            logger.exception("OCR failed")
            raise OCRError("Не удалось распознать текст на картинке.") from exc

        found: list[tuple[int, int, str, BBox]] = []
        for item in raw:
            points, text = item[0], _clean(str(item[1]))
            if not _looks_like_text(text):
                continue
            xs = [int(p[0]) for p in points]
            ys = [int(p[1]) for p in points]
            bbox = (min(xs), min(ys), max(xs), max(ys))
            found.append((bbox[1], bbox[0], text, bbox))

        found.sort(key=lambda b: (b[0], b[1]))
        return [
            TextBlock(i, text, bbox) for i, (_, _, text, bbox) in enumerate(found)
        ]


def _clean(text: str) -> str:
    return " ".join(text.split())


def _looks_like_text(text: str) -> bool:
    return len(re.findall(r"[A-Za-z]", text)) >= 2


SYSTEM_PROMPT = """Ты — профессиональный локализатор манги и комиксов (английский → русский).

Тебе передают JSON-список текстовых блоков одной страницы, распознанных OCR, в порядке чтения сверху вниз. Формат: [{"id": 0, "text": "..."}, ...].

Правила перевода:
1. Переводи живо и естественно, как в хорошей локализации — не дословно. Пиши так, как говорили бы русскоязычные персонажи.
2. Реплики на странице связаны: учитывай контекст диалога, кто к кому обращается, согласуй род, «ты»/«вы» и тон между блоками.
3. Сленг, междометия и крики заменяй естественными русскими эквивалентами.
4. Текст должен быть КОРОТКИМ — он вставляется в речевые облачка. Убирай воду и сокращай, сохраняя смысл и эмоцию.
5. OCR мог ошибиться (перепутанные буквы, разорванные слова, мусор) — молча исправляй очевидные ошибки по смыслу.
6. Если блок — не текст (шум, фрагмент рисунка, номер страницы, адрес сайта, водяной знак) или переводить его не нужно, верни для него пустую строку "".
7. Имена собственные транслитерируй единообразно. Пиши обычным регистром, КАПС — только для коротких криков.

Формат ответа — СТРОГО валидный JSON-массив и ничего кроме него (без пояснений, без markdown, без ```):
[{"id": 0, "ru": "перевод"}, {"id": 1, "ru": "перевод"}]
Каждый id из входных данных должен встретиться ровно один раз."""


class GeminiTranslator:
    def __init__(
        self,
        api_key: str,
        model: str,
        *,
        max_tokens: int = 4096,
        timeout: float = 60.0,
    ) -> None:
        self._client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=timeout),
        )
        self._model = model
        self._max_tokens = max_tokens

    async def translate(
        self, blocks: Sequence[TextBlock], style: str | None = None
    ) -> dict[int, str]:
        """Возвращает {index блока: русский перевод}. Пустая строка = блок не трогаем."""
        payload = json.dumps(
            [{"id": b.index, "text": b.text} for b in blocks], ensure_ascii=False
        )
        prompt = (
            "Переведи блоки этой страницы."
            + (f" Стиль перевода: {style}." if style else "")
            + "\n"
            + payload
        )

        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    max_output_tokens=self._max_tokens,
                    temperature=0.3,
                ),
            )
        except Exception as exc:
            logger.exception("Gemini API error")
            msg = str(exc).lower()
            if any(
                k in msg
                for k in ("api key", "permission", "unauthenticated", "401", "403")
            ):
                raise TranslationError(
                    "Проблема с доступом к Gemini API (проверьте GEMINI_API_KEY)."
                ) from exc
            if any(k in msg for k in ("quota", "rate", "429")):
                raise TranslationError(
                    "Лимит запросов к Gemini API исчерпан или сервис перегружен. Попробуйте позже."
                ) from exc
            if any(k in msg for k in ("timeout", "timed out")):
                raise TranslationError(
                    "Gemini API слишком долго отвечает. Попробуйте ещё раз."
                ) from exc
            raise TranslationError("Ошибка при обращении к Gemini API.") from exc

        if response.candidates and str(
            response.candidates[0].finish_reason
        ).endswith("MAX_TOKENS"):
            raise TranslationError(
                "На странице слишком много текста — ответ перевода обрезан."
            )

        raw = response.text or ""
        return _parse_response(raw, {b.index for b in blocks})


def _parse_response(raw: str, expected_ids: set[int]) -> dict[int, str]:
    start, end = raw.find("["), raw.rfind("]")
    if start == -1 or end <= start:
        logger.error("Gemini returned non-JSON: %r", raw[:300])
        raise TranslationError(
            "Перевод вернулся в неожиданном формате. Попробуйте ещё раз."
        )
    try:
        data = json.loads(raw[start : end + 1])
    except json.JSONDecodeError as exc:
        logger.error("Bad JSON from Gemini: %r", raw[:300])
        raise TranslationError(
            "Перевод вернулся в неожиданном формате. Попробуйте ещё раз."
        ) from exc

    result: dict[int, str] = {}
    for item in data:
        if not isinstance(item, dict):
            continue
        try:
            idx = int(item["id"])
        except (KeyError, TypeError, ValueError):
            continue
        ru = item.get("ru")
        if idx in expected_ids and isinstance(ru, str):
            result[idx] = ru.strip()

    if not result:
        raise TranslationError("Не удалось получить перевод. Попробуйте ещё раз.")
    missing = expected_ids - result.keys()
    if missing:
        logger.warning("Gemini не вернул переводы для блоков: %s", sorted(missing))
    return result


# ============================================================================
# Закраска и вставка русского текста
# ============================================================================

LINE_SPACING = 1.12
MIN_FONT_SIZE = 9
MAX_FONT_SIZE = 72
FLAT_STD_THRESHOLD = 14.0
GROW_RATIO = 0.12
SMALL_RATIO = 0.04
RING_WIDTH = 3

FALLBACK_FONTS = [
    "DejaVuSans.ttf",
    "LiberationSans-Regular.ttf",
    "NotoSans-Regular.ttf",
    "Arial.ttf",
    "arial.ttf",
    "Verdana.ttf",
    "Roboto-Regular.ttf",
]


class FontProvider:
    """Подбирает кириллический шрифт: FONT_PATH → системные → встроенный Pillow."""

    def __init__(self, font_path: str | None) -> None:
        self._source = self._resolve(font_path)
        self._cache: dict[int, ImageFont.ImageFont] = {}

    @staticmethod
    def _resolve(font_path: str | None) -> str | None:
        if font_path:
            path = Path(font_path).expanduser()
            if path.is_file():
                logger.info("Использую шрифт: %s", path)
                return str(path)
            logger.warning("FONT_PATH=%s не найден — ищу системный шрифт.", font_path)
        else:
            logger.warning("FONT_PATH не задан — ищу системный шрифт с кириллицей.")

        for name in FALLBACK_FONTS:
            try:
                ImageFont.truetype(name, 12)
            except OSError:
                continue
            logger.info("Найден системный шрифт: %s", name)
            return name

        logger.warning(
            "Кириллический шрифт не найден, используется встроенный шрифт Pillow: "
            "русские буквы могут отображаться некорректно. Задайте FONT_PATH."
        )
        return None

    def get(self, size: int) -> ImageFont.ImageFont:
        if size not in self._cache:
            if self._source:
                self._cache[size] = ImageFont.truetype(self._source, size)
            else:
                try:
                    self._cache[size] = ImageFont.load_default(size)
                except TypeError:
                    self._cache[size] = ImageFont.load_default()
        return self._cache[size]


def _clamp(rect: BBox, size: tuple[int, int]) -> BBox:
    w, h = size
    x0, y0, x1, y1 = rect
    return max(0, x0), max(0, y0), min(w, x1), min(h, y1)


def _grow(bbox: BBox, ratio: float, size: tuple[int, int]) -> BBox:
    x0, y0, x1, y1 = bbox
    dx = max(3, int((x1 - x0) * ratio))
    dy = max(3, int((y1 - y0) * ratio))
    return _clamp((x0 - dx, y0 - dy, x1 + dx, y1 + dy), size)


def _sample_ring(
    arr: np.ndarray, rect: BBox
) -> tuple[tuple[int, int, int], float] | None:
    """Медианный цвет и разброс пикселей в тонком кольце вокруг прямоугольника."""
    h, w = arr.shape[:2]
    x0, y0, x1, y1 = rect
    ex0, ey0 = max(0, x0 - RING_WIDTH), max(0, y0 - RING_WIDTH)
    ex1, ey1 = min(w, x1 + RING_WIDTH), min(h, y1 + RING_WIDTH)
    strips = [
        arr[ey0:y0, ex0:ex1],
        arr[y1:ey1, ex0:ex1],
        arr[y0:y1, ex0:x0],
        arr[y0:y1, x1:ex1],
    ]
    pixels = [s.reshape(-1, 3) for s in strips if s.size]
    if not pixels:
        return None
    ring = np.concatenate(pixels).astype(np.float32)
    color = tuple(int(v) for v in np.median(ring, axis=0))
    return color, float(ring.std(axis=0).mean())  # type: ignore[return-value]


def _choose_area(arr: np.ndarray, bbox: BBox, size: tuple[int, int]):
    """Возвращает (область заливки, цвет заливки, плоский ли фон)."""
    for ratio in (GROW_RATIO, SMALL_RATIO):
        rect = _grow(bbox, ratio, size)
        sample = _sample_ring(arr, rect)
        if sample and sample[1] <= FLAT_STD_THRESHOLD:
            return rect, sample[0], True
    rect = _grow(bbox, SMALL_RATIO, size)
    sample = _sample_ring(arr, rect)
    return rect, (sample[0] if sample else (255, 255, 255)), False


def _luminance(color: tuple[int, int, int]) -> float:
    r, g, b = color
    return 0.299 * r + 0.587 * g + 0.114 * b


def _text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    return int(bbox[2] - bbox[0])


def _wrap(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.ImageFont,
    max_width: int,
) -> list[str]:
    lines: list[str] = []
    max_width = max(10, max_width)
    for paragraph in text.split("\n"):
        current = ""
        for word in paragraph.split():
            candidate = f"{current} {word}".strip()
            if not current or _text_width(draw, candidate, font) <= max_width:
                current = candidate
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines or [text]


def _line_height(draw: ImageDraw.ImageDraw, font: ImageFont.ImageFont) -> int:
    bbox = draw.textbbox((0, 0), "AgЖ", font=font)
    h = int(bbox[3] - bbox[1])
    return max(10, int(h * LINE_SPACING))


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    fonts: FontProvider,
    box_w: int,
    box_h: int,
) -> tuple[ImageFont.ImageFont, list[str], int]:
    """Подбирает максимальный размер шрифта, помещающийся в прямоугольник."""
    inner_w = max(12, int(box_w * 0.92))
    inner_h = max(12, int(box_h * 0.92))

    chosen_font = fonts.get(MIN_FONT_SIZE)
    chosen_lines = _wrap(draw, text, chosen_font, inner_w)
    chosen_lh = _line_height(draw, chosen_font)

    for size in range(MAX_FONT_SIZE, MIN_FONT_SIZE - 1, -1):
        font = fonts.get(size)
        lines = _wrap(draw, text, font, inner_w)
        lh = _line_height(draw, font)
        total_h = len(lines) * lh
        max_w = max((_text_width(draw, ln, font) for ln in lines), default=0)
        if max_w <= inner_w and total_h <= inner_h:
            return font, lines, lh

    return chosen_font, chosen_lines, chosen_lh


def render_translated_page(
    image_bytes: bytes,
    blocks: Sequence[TextBlock],
    translations: dict[int, str],
    fonts: FontProvider,
) -> bytes:
    """Закрашивает распознанные блоки и вписывает русский перевод."""
    try:
        base_img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except (OSError, Image.DecompressionBombError) as exc:
        raise TypesettingError("Не удалось открыть изображение для отрисовки.") from exc

    arr = np.asarray(base_img)
    canvas = base_img.copy()
    draw = ImageDraw.Draw(canvas)
    size = canvas.size

    rendered_any = False
    for block in blocks:
        ru = translations.get(block.index, "").strip()
        if not ru:
            continue

        rect, fill_color, is_flat = _choose_area(arr, block.bbox, size)
        x0, y0, x1, y1 = rect
        box_w = max(16, x1 - x0)
        box_h = max(16, y1 - y0)

        if is_flat:
            draw.rectangle([x0, y0, x1, y1], fill=fill_color)
        else:
            pad = 4
            px0, py0 = max(0, x0 - pad), max(0, y0 - pad)
            px1, py1 = min(size[0], x1 + pad), min(size[1], y1 + pad)
            draw.rounded_rectangle(
                [px0, py0, px1, py1],
                radius=10,
                fill=fill_color,
            )

        font, lines, lh = _fit_font(draw, ru, fonts, box_w, box_h)
        is_dark_bg = _luminance(fill_color) < 130
        text_color = (248, 248, 250) if is_dark_bg else (18, 18, 22)
        outline_color = (18, 18, 22) if is_dark_bg else (255, 255, 255)

        total_h = len(lines) * lh
        start_y = y0 + max(0, (box_h - total_h) // 2)

        for idx, line in enumerate(lines):
            lw = _text_width(draw, line, font)
            tx = x0 + max(0, (box_w - lw) // 2)
            ty = start_y + idx * lh
            stroke = 2 if not is_flat else 1
            draw.text(
                (tx, ty),
                line,
                font=font,
                fill=text_color,
                stroke_width=stroke,
                stroke_fill=outline_color,
            )

        rendered_any = True

    if not rendered_any:
        raise NoTextFoundError(
            "На странице не нашлось английского текста для перевода."
        )

    out = io.BytesIO()
    canvas.save(out, format="JPEG", quality=90, optimize=True)
    return out.getvalue()


# ============================================================================
# Веб-приложение (FastAPI + Tokyo Scanlation UI)
# ============================================================================

HTML_PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MANGA.TL — Tokyo Scanlation EN → RU</title>
  <style>
    :root {
      --bg: #0b0c10;
      --panel: #13151d;
      --panel-2: #191c27;
      --line: #272c3d;
      --ink: #f3f5f8;
      --muted: #98a0b3;
      --accent: #ff2e55;
      --accent-2: #ff6b86;
      --ok: #25d08a;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background:
        radial-gradient(circle at 85% 0%, rgba(255, 46, 85, 0.14), transparent 42%),
        radial-gradient(circle at 10% 100%, rgba(77, 124, 255, 0.10), transparent 45%),
        var(--bg);
      color: var(--ink);
      min-height: 100vh;
    }
    .wrap {
      max-width: 1040px;
      margin: 0 auto;
      padding: 24px 18px 56px;
    }
    header {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      padding-bottom: 18px;
      border-bottom: 1px solid var(--line);
      margin-bottom: 24px;
    }
    .brand {
      display: flex;
      align-items: baseline;
      gap: 10px;
    }
    .brand-tag {
      font-size: 11px;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: var(--accent-2);
      background: rgba(255, 46, 85, 0.12);
      border: 1px solid rgba(255, 46, 85, 0.35);
      padding: 3px 8px;
      border-radius: 4px;
      font-weight: 700;
    }
    h1 {
      margin: 0;
      font-size: 24px;
      letter-spacing: 0.04em;
    }
    .sub {
      color: var(--muted);
      font-size: 13px;
    }
    .card {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 14px;
      padding: 20px;
      box-shadow: 0 14px 36px rgba(0, 0, 0, 0.35);
    }
    .grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
    }
    @media (max-width: 720px) {
      .grid { grid-template-columns: 1fr; }
    }
    label {
      display: block;
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      margin-bottom: 7px;
    }
    input[type="text"],
    input[type="file"],
    select {
      width: 100%;
      background: var(--panel-2);
      color: var(--ink);
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 11px 13px;
      font-size: 14px;
      outline: none;
    }
    input[type="text"]:focus,
    select:focus {
      border-color: var(--accent);
    }
    .actions {
      margin-top: 18px;
      display: flex;
      align-items: center;
      gap: 14px;
      flex-wrap: wrap;
    }
    button {
      background: linear-gradient(135deg, var(--accent), #d61c40);
      color: #fff;
      border: 0;
      border-radius: 10px;
      padding: 12px 22px;
      font-size: 14px;
      font-weight: 700;
      letter-spacing: 0.03em;
      cursor: pointer;
    }
    button:disabled {
      opacity: 0.55;
      cursor: not-allowed;
    }
    .status {
      font-size: 13px;
      color: var(--muted);
    }
    .error {
      margin-top: 14px;
      padding: 12px 14px;
      border-radius: 10px;
      background: rgba(255, 46, 85, 0.14);
      border: 1px solid rgba(255, 46, 85, 0.45);
      color: #ff9cb0;
      font-size: 14px;
      display: none;
    }
    .result {
      margin-top: 24px;
      display: none;
    }
    .result-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 12px;
      flex-wrap: wrap;
    }
    .badge {
      color: var(--ok);
      font-size: 12px;
      font-weight: 600;
    }
    .result img {
      width: 100%;
      height: auto;
      border-radius: 10px;
      border: 1px solid var(--line);
      display: block;
    }
    .dl-link {
      color: var(--ink);
      text-decoration: none;
      font-size: 13px;
      padding: 8px 14px;
      border-radius: 8px;
      background: var(--panel-2);
      border: 1px solid var(--line);
    }
    .blocks {
      margin-top: 16px;
      display: grid;
      gap: 8px;
    }
    .blk {
      background: var(--panel-2);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 10px 12px;
      font-size: 13px;
    }
    .blk .en { color: var(--muted); }
    .blk .ru { color: var(--ink); margin-top: 3px; font-weight: 500; }
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div class="brand">
        <h1>MANGA.TL</h1>
        <span class="brand-tag">Tokyo Scanlation</span>
      </div>
      <div class="sub">Автоперевод страниц манги EN → RU · EasyOCR + Gemini</div>
    </header>

    <form id="form" class="card">
      <div class="grid">
        <div>
          <label for="image_url">Ссылка на страницу (JPG / PNG / WEBP)</label>
          <input id="image_url" name="image_url" type="text" placeholder="[https://example.com/page-01.jpg](https://example.com/page-01.jpg)" />
        </div>
        <div>
          <label for="file">Или загрузить файл со страницы</label>
          <input id="file" name="file" type="file" accept="image/jpeg,image/png,image/webp" />
        </div>
      </div>

      <div style="margin-top: 14px; max-width: 320px;">
        <label for="style">Стиль локализации</label>
        <select id="style" name="style">
          <option value="">Естественный разговорный (по умолчанию)</option>
          <option value="сёнен / динамичный экшен">Сёнен / динамичный экшен</option>
          <option value="повседневность / комедия">Повседневность / комедия</option>
          <option value="мрачный драматичный / сэйнэн">Мрачный драматичный / сэйнэн</option>
        </select>
      </div>

      <div class="actions">
        <button id="submitBtn" type="submit">Перевести страницу</button>
        <span id="status" class="status">Выберите файл или вставьте прямую ссылку на картинку.</span>
      </div>

      <div id="error" class="error"></div>
    </form>

    <section id="result" class="card result">
      <div class="result-head">
        <span class="badge" id="summary">Готово</span>
        <a id="downloadLink" class="dl-link" download="translated_manga.jpg">Скачать JPG</a>
      </div>
      <img id="outputImg" alt="Переведённая страница манги" />
      <div id="blocks" class="blocks"></div>
    </section>
  </div>

  <script>
    const form = document.getElementById("form");
    const btn = document.getElementById("submitBtn");
    const statusEl = document.getElementById("status");
    const errorEl = document.getElementById("error");
    const resultEl = document.getElementById("result");
    const imgEl = document.getElementById("outputImg");
    const dlEl = document.getElementById("downloadLink");
    const summaryEl = document.getElementById("summary");
    const blocksEl = document.getElementById("blocks");

    function showError(msg) {
      errorEl.textContent = msg;
      errorEl.style.display = "block";
      resultEl.style.display = "none";
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      errorEl.style.display = "none";

      const urlVal = document.getElementById("image_url").value.trim();
      const fileInput = document.getElementById("file");
      const hasFile = fileInput.files && fileInput.files.length > 0;

      if (!urlVal && !hasFile) {
        showError("Укажите ссылку на изображение или выберите файл.");
        return;
      }

      const fd = new FormData();
      if (urlVal) fd.append("image_url", urlVal);
      if (hasFile) fd.append("file", fileInput.files[0]);
      const styleVal = document.getElementById("style").value;
      if (styleVal) fd.append("style", styleVal);

      btn.disabled = true;
      statusEl.textContent = "Распознаём текст и переводим через Gemini...";

      try {
        const resp = await fetch("/api/translate", { method: "POST", body: fd });
        const data = await resp.json();
        if (!resp.ok) {
          showError(data.error || "Ошибка при переводе страницы.");
          return;
        }
        const dataUrl = "data:image/jpeg;base64," + data.image_base64;
        imgEl.src = dataUrl;
        dlEl.href = dataUrl;
        summaryEl.textContent = `Переведено блоков: ${data.translated_count} из ${data.total_blocks}`;

        blocksEl.innerHTML = "";
        for (const item of data.items || []) {
          const row = document.createElement("div");
          row.className = "blk";
          row.innerHTML = `<div class="en">EN: ${escapeHtml(item.en)}</div><div class="ru">RU: ${escapeHtml(item.ru || "[пропущено]")}</div>`;
          blocksEl.appendChild(row);
        }
        resultEl.style.display = "block";
      } catch (err) {
        showError("Сетевая ошибка при обращении к серверу.");
      } finally {
        btn.disabled = false;
        statusEl.textContent = "Готово. Можно перевести следующую страницу.";
      }
    });

    function escapeHtml(s) {
      return String(s)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;");
    }
  </script>
</body>
</html>
"""


def create_app() -> FastAPI:
    settings = load_settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level, logging.INFO),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    app = FastAPI(title="MANGA.TL", version="1.0.0")
    ocr = OCRReader(languages=("en",), use_gpu=settings.ocr_gpu)
    translator = GeminiTranslator(
        api_key=settings.gemini_api_key,
        model=settings.gemini_model,
    )
    fonts = FontProvider(settings.font_path)
    semaphore = asyncio.Semaphore(settings.max_concurrent_jobs)

    @app.get("/", response_class=HTMLResponse)
    async def index() -> str:
        return HTML_PAGE

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/translate")
    async def translate_page(
        image_url: str = Form(default=""),
        style: str = Form(default=""),
        file: UploadFile | None = File(default=None),
    ) -> JSONResponse:
        async with semaphore:
            try:
                if file is not None and file.filename:
                    raw_bytes = await file.read()
                    if not raw_bytes:
                        raise DownloadError("Загруженный файл пуст.")
                    if len(raw_bytes) > settings.max_image_bytes:
                        raise DownloadError(
                            f"Файл слишком большой (максимум {settings.max_image_bytes // 1024 // 1024} МБ)."
                        )
                    _verify_image(raw_bytes)
                elif image_url.strip():
                    raw_bytes = await download_image(
                        image_url.strip(),
                        timeout=settings.download_timeout,
                        max_bytes=settings.max_image_bytes,
                    )
                else:
                    raise DownloadError("Укажите ссылку на картинку или загрузите файл.")

                blocks = await asyncio.to_thread(ocr.read_blocks, raw_bytes)
                if not blocks:
                    raise NoTextFoundError(
                        "На странице не удалось найти английский текст."
                    )

                translations = await translator.translate(
                    blocks, style=style.strip() or None
                )
                rendered_bytes = await asyncio.to_thread(
                    render_translated_page,
                    raw_bytes,
                    blocks,
                    translations,
                    fonts,
                )

                items = [
                    {
                        "id": b.index,
                        "en": b.text,
                        "ru": translations.get(b.index, ""),
                    }
                    for b in blocks
                ]
                translated_count = sum(1 for it in items if it["ru"].strip())

                return JSONResponse(
                    {
                        "image_base64": base64.b64encode(rendered_bytes).decode("ascii"),
                        "total_blocks": len(blocks),
                        "translated_count": translated_count,
                        "items": items,
                    }
                )
            except PageTranslationError as exc:
                return JSONResponse(
                    status_code=400,
                    content={"error": exc.user_message},
                )
            except Exception as exc:
                logger.exception("Unexpected error during translation")
                return JSONResponse(
                    status_code=500,
                    content={"error": f"Внутренняя ошибка сервера: {exc}"},
                )

    return app


if __name__ == "__main__":
    cfg = load_settings()
    uvicorn.run(
        "manga_site:create_app",
        factory=True,
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        reload=False,
    )
