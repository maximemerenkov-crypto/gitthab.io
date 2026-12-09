z"""MANGA.TL — сайт-переводчик манги EN → RU (Gemini API) в одном файле.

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
