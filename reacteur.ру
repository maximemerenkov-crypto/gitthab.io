<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>БЩУ энергоблока ВВЭР-1000</title>
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <style>
    :root {
      --bg: #12161a;
      --pn: #22282e;
      --pn2: #181d22;
      --ed: #49535d;
      --tx: #d2dae2;
      --mu: #7e8c99;
      --ok: #22c55e;
      --wn: #eab308;
      --bd: #ef4444;
      --lcd: #8cff6a;
      color-scheme: dark;
      box-sizing: border-box;
      padding-top: env(safe-area-inset-top, 0px);
      padding-bottom: env(safe-area-inset-bottom, 0px);
    }
    @media (prefers-color-scheme: dark) {
      :root:not([data-theme="light"]) {
        --bg: #12161a;
        --pn: #22282e;
      }
    }
    :root[data-theme="dark"] {
      --bg: #12161a;
      --pn: #22282e;
    }
    html {
      scroll-padding-top: env(safe-area-inset-top, 0px);
    }
    * {
      box-sizing: border-box;
    }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--tx);
      font: 13px/1.32 system-ui, -apple-system, sans-serif;
    }
    main {
      max-width: 1140px;
      margin: 0 auto;
      padding: 8px;
    }
    .pn {
      background: linear-gradient(var(--pn), var(--pn2));
      border: 2px solid var(--ed);
      border-radius: 6px;
      padding: 8px;
      margin-bottom: 8px;
      box-shadow: inset 0 0 14px #0009;
    }
    h1 {
      font-size: 15px;
      margin: 0;
    }
    h2 {
      font-size: 11px;
      margin: 0 0 6px;
      color: var(--mu);
      letter-spacing: .08em;
      text-transform: uppercase;
    }
    #top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    svg {
      display: block;
      width: 100%;
      height: auto;
    }
    .eq {
      fill: #2b333a;
      stroke: #8b97a5;
      stroke-width: 2;
    }
    .pp {
      fill: none;
      stroke-width: 6;
    }
    .tx {
      fill: #9aa7b3;
      font-size: 10px;
    }
    .fl {
      stroke-dasharray: 8 8;
      animation: dsh .9s linear infinite;
    }
    @keyframes dsh {
      to {
        stroke-dashoffset: -16;
      }
    }
    .dials {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(132px, 1fr));
      gap: 6px;
    }
    .dial {
      background: #0c1013;
      border: 2px solid var(--ed);
      border-radius: 8px;
      padding: 3px 4px;
      text-align: center;
    }
    .dial small {
      color: var(--mu);
      font-size: 10px;
    }
    .dial b {
      font: 700 13px monospace;
      color: var(--lcd);
      display: block;
    }
    .dg {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(116px, 1fr));
      gap: 6px;
      margin-top: 8px;
    }
    .lc {
      background: #071007;
      border: 2px inset #3a444d;
      border-radius: 4px;
      padding: 3px 6px;
    }
    .lc span {
      display: block;
      font-size: 10px;
      color: var(--mu);
    }
    .lc b {
      font: 700 14px monospace;
      color: var(--lcd);
    }
    .rec {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(205px, 1fr));
      gap: 6px;
    }
    .rec div {
      background: #0c1013;
      border: 1px solid var(--ed);
      border-radius: 4px;
      font-size: 10px;
      color: var(--mu);
      padding: 3px;
    }
    #al {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(126px, 1fr));
      gap: 4px;
    }
    .a {
      background: #11161a;
      border: 1px solid #323b44;
      border-radius: 3px;
      color: #4d5964;
      padding: 5px 4px;
      text-align: center;
      font-size: 11px;
      min-height: 34px;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .a.l1 {
      background: #a16207;
      color: #fff;
      box-shadow: 0 0 10px #eab30888;
    }
    .a.l2 {
      background: #b91c1c;
      color: #fff;
      box-shadow: 0 0 12px #ef4444aa;
    }
    .a.bl {
      animation: bk .65s steps(2) infinite;
    }
    @keyframes bk {
      50% {
        filter: brightness(.38);
      }
    }
    .row {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: flex-end;
    }
    .tg {
      width: 60px;
      text-align: center;
      cursor: pointer;
      user-select: none;
      font-size: 10px;
      color: var(--mu);
    }
    .tg b {
      display: block;
      width: 30px;
      height: 46px;
      margin: 0 auto 3px;
      background: #0b0e11;
      border: 2px solid #56606a;
      border-radius: 6px;
      position: relative;
    }
    .tg b:after {
      content: "";
      position: absolute;
      left: 9px;
      width: 8px;
      height: 26px;
      border-radius: 4px;
      background: linear-gradient(90deg, #9aa4ae, #e5eaee, #6f7a85);
      top: 14px;
      transform-origin: 50% 10%;
      transform: rotate(-35deg);
      transition: .12s;
    }
    .tg.on b:after {
      top: 2px;
      transform-origin: 50% 90%;
      transform: rotate(0);
    }
    .tg.on b {
      border-color: var(--ok);
    }
    .tg.on {
      color: var(--tx);
    }
    .pb {
      background: linear-gradient(#59636d, #39424a);
      color: var(--tx);
      border: 2px solid #0008;
      border-bottom-width: 4px;
      border-radius: 7px;
      padding: 7px 10px;
      font: inherit;
      cursor: pointer;
    }
    .pb:active, .pb.on {
      border-bottom-width: 2px;
      transform: translateY(2px);
      background: #2c343b;
    }
    .pb.on {
      outline: 2px solid var(--wn);
    }
    .pb:disabled {
      opacity: .4;
    }
    .azb {
      background: linear-gradient(#e11d1d, #8a0f0f);
      font-weight: 800;
      font-size: 15px;
      padding: 11px 14px;
    }
    #cov {
      display: inline-block;
      padding: 6px 8px;
      border: 2px solid var(--wn);
      color: var(--wn);
      border-radius: 6px;
      cursor: pointer;
      font-size: 11px;
    }
    input[type=range] {
      width: 145px;
    }
    label.s {
      display: block;
      font-size: 11px;
      color: var(--mu);
    }
    #log {
      max-height: 150px;
      overflow: auto;
      font: 11px monospace;
      color: var(--mu);
    }
    #md {
      display: none;
      position: fixed;
      inset: 0;
      background: #000c;
      z-index: 9;
      align-items: center;
      justify-content: center;
      padding: 14px;
    }
    #md > div {
      background: var(--pn);
      border: 2px solid var(--ed);
      border-radius: 8px;
      max-width: 640px;
      max-height: 85vh;
      overflow: auto;
      padding: 14px;
      font-size: 13px;
    }
    #md li {
      margin: 4px 0;
    }
  </style>
</head>
<body>
<main>
  <div class="pn" id="top">
    <h1>☢ БЩУ · ВВЭР-1000 (3000 МВт т / 1000 МВт э)</h1>
    <div>
      t = <b id="tm">00:00</b>
      <span id="mode"></span>
      <button class="pb" id="hb">Справка / Регламент</button>
    </div>
  </div>

  <div class="pn"><svg id="mim" viewBox="0 0 760 365"></svg></div>

  <div class="pn">
    <div class="dials" id="dials"></div>
    <div class="dg" id="dg"></div>
  </div>

  <div class="pn">
    <h2>Самописцы (последние ~2 мин симуляции)</h2>
    <div class="rec" id="rec"></div>
  </div>

  <div class="pn">
    <h2>Табло сигнализации</h2>
    <div id="al"></div>
    <div style="margin-top:6px"><button class="pb" id="ack">Квитировать</button></div>
  </div>

  <div class="pn">
    <h2>СУЗ · борное регулирование · АЗ</h2>
    <div class="row">
      <div id="grp"></div>
      <button class="pb" id="ru">▲ Вверх</button>
      <button class="pb" id="rd">▼ Вниз</button>
      <button class="pb" id="bp">Борная к-та +</button>
      <button class="pb" id="bm">Дистиллят −</button>
      <span id="cov">крышка АЗ-5</span>
      <button class="pb azb" id="az" disabled>АЗ-5</button>
      <button class="pb" id="azr">Сброс АЗ</button>
    </div>
  </div>

  <div class="pn">
    <h2>Первый контур</h2>
    <div class="row" id="c1"></div>
  </div>

  <div class="pn">
    <h2>Второй контур · турбина</h2>
    <div class="row" id="c2">
      <label class="s">Клапан ТГ (нагрузка) <b id="vtv"></b><br><input type="range" id="vt" min="0" max="105" value="78"></label>
      <label class="s">БРУ-К (ручн.) <b id="bsv"></b><br><input type="range" id="bs" min="0" max="100" value="0"></label>
      <label class="s">Питание ПГ (ручн.) <b id="fvv"></b><br><input type="range" id="fs" min="0" max="120" value="78"></label>
    </div>
  </div>

  <div class="pn">
    <h2>Симуляция и сценарии</h2>
    <div class="row">
      <button class="pb" data-sp="0">⏸ Пауза</button>
      <button class="pb on" data-sp="1">1×</button>
      <button class="pb" data-sp="2">2×</button>
      <button class="pb" data-sp="5">5×</button>
      <button class="pb" id="rst">Сброс в исходное</button>
      <span style="width:10px"></span>
      <button class="pb" data-sc="gcn">Отказ ГЦН</button>
      <button class="pb" data-sc="leak">Малая течь</button>
      <button class="pb" data-sc="iod">Йодная яма</button>
      <button class="pb" data-sc="rej">Сброс нагрузки</button>
      <button class="pb" data-sc="stuck">Заклинивание группы</button>
      <button class="pb" data-sc="pen">Отказ ПЭН</button>
      <button class="pb" data-sc="fix">Устранить неисправности</button>
      <label class="s"><input type="checkbox" id="rnd"> случайные отказы</label>
    </div>
  </div>

  <div class="pn">
    <h2>Журнал событий</h2>
    <div id="log"></div>
  </div>

  <div id="md">
    <div>
      <b>Справка / Регламент оператора ВВЭР-1000</b>
      <ul>
        <li><b>СУЗ:</b> выберите группу Г-1…Г-4 и удерживайте «Вверх/Вниз». При АЗ-5 стержни падают в активную зону, кроме заклинившей группы.</li>
        <li><b>Борное регулирование:</b> «Борная к-та +» повышает концентрацию бора (снижает реактивность), «Дистиллят −» снижает концентрацию (повышает реактивность).</li>
        <li><b>Подпитка / Продувка:</b> подпитка добавляет теплоноситель, продувка снижает уровень в КД и влияет на баланс бора.</li>
        <li><b>Запас до насыщения ($\Delta T_{\text{нас}}$):</b> разность между температурой насыщения при давлении 1-го контура и температурой горячей нитки.</li>
        <li><b>ГЦН и ПЭН:</b> при потере ГЦН или питательного насоса (ПЭН) оперативно снижайте мощность и контролируйте уровень в ПГ и запас до кризиса теплообмена.</li>
        <li><b>ТГ и БРУ-К:</b> при отключении ТГ от сети клапан быстро прикрывается; БРУ-К сбрасывает избыток пара в конденсатор.</li>
        <li>Масштабы времени сжаты для удобства тренировки; модель учебная.</li>
      </ul>
      <button class="pb" id="hc">Закрыть</button>
    </div>
  </div>

  <script>
    const $ = id => document.getElementById(id);
    const cl = (x, a, b) => Math.max(a, Math.min(b, x));
    const fm = (x, d = 0) => x.toFixed(d).replace('.', ',');
    const B = .0065, LAM = .08, LD = .02, KSG = 1 / 26.5, W = [.3, .3, .25, .15], WR = .052;
    const Ts = p => 175 * Math.pow(Math.max(p, .3), .25);
    const eqX = p => .05 * p / (.00667 + .04333 * p);

    let S, R, logs = [], hist = [], speed = 1, AL = [], aud = null, hold = { r: 0, b: 0 }, snd = 1, cover = 0;

    const lg = m => {
      const t = S.t | 0;
      logs.unshift(String(t / 60 | 0).padStart(2, '0') + ':' + String(t % 60).padStart(2, '0') + '  ' + m);
      logs.length = Math.min(logs.length, 60);
    };

    const rodWorth = p => {
      const u = cl(p / 100, 0, 1);
      return u - (.12 * Math.sin(Math.PI * u));
    };

    const rhoOf = s => {
      let r = 0;
      s.rods.forEach((p, i) => {
        r += W[i] * (rodWorth(p) - rodWorth(R.p0[i]));
      });
      const dTf = s.Tf - R.Tf;
      const dTa = s.Ta - R.Ta;
      const dCb = s.Cb - R.Cb;
      const rhoB = (-8.2e-5 * (1 - .0012 * dTa)) * dCb;
      return WR * r - 2.3e-5 * dTf - 1.35e-4 * dTa + rhoB - .012 * (s.X - R.X) - .015 * s.void;
    };

    function setPower(p, keepXe) {
      const s = S;
      s.n = p;
      s.C = B / (LD * LAM) * p;
      s.D = .07 * p;
      s.Ps = 6.4;
      s.Ta = Ts(6.4) + p / KSG;
      s.Tf = s.Ta + p * 450;
      s.valve = p;
      s.vt = Math.round(p * 100);
      s.bru = 0;
      s.Lsg = 50;
      s.fv = p;
      s.void = 0;
      s.freq = 50;
      $('vt').value = s.vt;
      if (!keepXe) {
        s.I = p;
        s.X = eqX(p);
      }
      s.Cb = 600;
      s.Cb = cl(600 + rhoOf(s) / 8.2e-5, 0, 1800);
    }

    function init() {
      const p = .78;
      R = { Ta: Ts(6.4) + p / KSG, X: eqX(p), Cb: 600, p0: [100, 100, 100, 70] };
      R.Tf = R.Ta + p * 450;
      S = {
        t: 0, n: p, C: 0, D: 0, Tf: 0, Ta: 0, P: 15.7, Ps: 6.4, Lm: 55, Lsg: 50, Cb: 600,
        I: p, X: R.X, rods: [...R.p0], rsel: 3, stuck: -1,
        pump: [1, 1, 1, 1], pumpSw: [1, 1, 1, 1], pumpFail: [0, 0, 0, 0],
        htr: [0, 0], spray: 0, pauto: 1, makeup: 0, purge: 0,
        fw: [1, 1], fwFail: [0, 0], fauto: 1, fvSet: 78, fv: p,
        valve: p, vt: 78, grid: 1, freq: 50, bru: 0, bruAuto: 1, bruSet: 0,
        az: 0, azAuto: 1, leak: 0, relief: 0, void: 0, dnbr: 2, tsub: 35,
        Pe: 780, rho: 0, qsg: p, flow: 1, dmg: 0, Th: 0, Tc: 0, Lkd: 55, pth: p, rnd: 0
      };
      setPower(p);
      S.Cb = 600;
      logs = [];
      hist = [];
      AL = ALM.map(() => ({ l: 0, a: 1 }));
      lg('Блок на мощности 78 %, параметры стабильны');
    }

    function step(dt) {
      const s = S;
      s.t += dt;

      s.rods.forEach((p, i) => {
        if (i === s.stuck) return;
        const d = s.az ? -8.5 : (i === s.rsel ? hold.r * 2.2 : 0);
        s.rods[i] = cl(p + d * dt, 0, 100);
      });

      const bRate = hold.b * 1.35 + (s.makeup && !s.purge ? -.12 : 0) + (s.purge && !s.makeup ? .08 : 0);
      s.Cb = cl(s.Cb + bRate * dt, 0, 1800);

      s.pump.forEach((p, i) => {
        const tg = s.pumpSw[i] && !s.pumpFail[i] ? 1 : 0;
        s.pump[i] += cl(tg - p, -dt / 6.5, dt / 3.8);
      });
      const flow = s.pump.reduce((a, b) => a + b) / 4;
      const fe = Math.max(flow, .05);
      s.flow = flow;

      const pth = .93 * s.n + s.D;
      s.pth = pth;
      const dT = cl(32 * pth / fe, 0, 165);
      s.Th = s.Ta + dT / 2;
      s.Tc = s.Ta - dT / 2;

      const tSat1 = Ts(s.P);
      s.tsub = tSat1 - s.Th;
      s.void = cl((s.Th - tSat1 + 8) / 18, 0, 1);
      s.dnbr = cl(1.38 * Math.pow(fe, 1.22) * Math.pow(s.P / 15.7, .58) / Math.max(pth, .05), 0.1, 4);
      const ht = (.22 + .78 * Math.min(fe, 1)) * (1 - .55 * s.void) * (s.dnbr < 1.05 ? .45 : 1);

      const r = rhoOf(s);
      s.rho = r;
      const dn = ((r - B) / LD) * s.n + LAM * s.C;
      s.C = Math.max(0, s.C + ((B / LD) * s.n - LAM * s.C) * dt);
      s.n = cl(s.n + dn * dt, 0, 2.5);
      s.D += (.07 * s.n - s.D) / 180 * dt;
      s.Tf = cl(s.Tf + (pth * 450 - (s.Tf - s.Ta) * ht) / 5.8 * dt, s.Tc, 2800);

      const fwAvail = (0.5 * (s.fw[0] && !s.fwFail[0] ? 1 : 0) + 0.5 * (s.fw[1] && !s.fwFail[1] ? 1 : 0));
      const sgf = (.25 + .75 * cl(s.Lsg / 50, 0, 1)) * (.5 + .5 * Math.min(1, fwAvail * 1.2));
      s.qsg = KSG * Math.max(0, s.Ta - Ts(s.Ps)) * sgf * Math.pow(fe, .22);
      s.Ta += ((s.Tf - s.Ta) * ht / 450 - s.qsg) * 3 * dt;

      const vtg = s.grid ? s.vt / 100 : 0;
      const vr = s.grid ? (vtg > s.valve ? .035 : .16) : .65;
      s.valve += cl(vtg - s.valve, -vr * dt, vr * dt);

      const btg = s.bruAuto ? cl((s.Ps - 6.52) * .95, 0, .75) : s.bruSet / 100 * .75;
      s.bru += (btg - s.bru) * dt / 1.4;

      const cons = (s.valve + s.bru) * s.Ps / 6.4 + (s.Ps > 7.5 ? (s.Ps - 7.5) * 2.2 : 0);
      s.Ps = cl(s.Ps + (s.qsg - cons) * 3.1 * dt, .3, 10.5);

      if (s.grid) {
        s.freq += (50 - s.freq) * dt * 2;
        s.Pe = 1000 * s.valve * s.Ps / 6.4;
      } else {
        const mech = (s.valve * s.Ps / 6.4) * .9;
        s.freq = cl(s.freq + (mech - .55) * 12 * dt, 0, 62);
        s.Pe = 0;
      }

      if (s.fauto) s.fv = cl(s.qsg + .045 * (50 - s.Lsg), 0, 1.2);
      else s.fv = s.fvSet / 100;
      s.Lsg = cl(s.Lsg + (fwAvail * s.fv - s.qsg) * 1.65 * dt, 0, 100);

      const dTa = s.Ta - R.Ta;
      s.Lkd = cl(s.Lm + .62 * dTa, 0, 100);
      if (s.pauto) {
        s.htr[0] = s.P < 15.52 ? 1 : s.P > 15.66 ? 0 : s.htr[0];
        s.htr[1] = s.P < 15.32 ? 1 : s.P > 15.50 ? 0 : s.htr[1];
        s.spray = s.P > 15.92 ? 1 : s.P < 15.78 ? 0 : s.spray;
      }
      const pb = 15.7 + .032 * dTa + (s.Lkd < 55 ? .055 : .012) * (s.Lkd - 55) + (s.Lkd < 30 ? .16 * (s.Lkd - 30) : 0);
      if (s.P > 17.2) s.relief = 1;
      else if (s.P < 16.6) s.relief = 0;
      s.P = cl(s.P + ((pb + .42 * (s.htr[0] + s.htr[1]) - 1.05 * s.spray - s.P) / 24 - s.relief * .52) * dt, .5, 20);
      s.Lm = cl(s.Lm + (s.makeup * .55 - s.purge * .55 - s.leak * Math.sqrt(s.P / 15.7) - s.relief * .12) * dt, 0, 100);

      s.I += (s.n - s.I) / 200 * dt;
      s.X = Math.max(0, s.X + (.03 * s.I + .02 * s.n - s.X * (.00667 + .04333 * s.n)) * dt);

      if (s.Tf > 1200) {
        if ((s.dmg += dt) > 5 && s.dmg < 90) {
          s.dmg = 99;
          lg('☢ ПОВРЕЖДЕНИЕ ТВЭЛОВ: T топлива > 1200 °C');
        }
      } else {
        s.dmg = Math.max(0, s.dmg > 90 ? 99 : 0);
      }
    }

    function protect() {
      const s = S;
      if (s.az || !s.azAuto) return;
      const c = [
        [s.n > 1.1, 'мощность > 110 %'],
        [s.dnbr < 1.15, 'запас до кризиса < 1,15'],
        [s.P > 17.8, 'давление 1к > 17,8 МПа'],
        [s.P < 13.2, 'давление 1к < 13,2 МПа'],
        [s.Lkd < 12, 'уровень КД < 12 %'],
        [s.Lsg < 18, 'уровень ПГ < 18 %'],
        [s.Ps > 8.2, 'давление пара > 8,2 МПа'],
        [s.flow < .45 && s.pth > .2, 'расход ГЦН < 45 %'],
        [s.tsub < 5 && s.pth > .15, 'запас до вскипания < 5 °C']
      ].find(x => x[0]);
      if (c) scram('АЗ по уставке: ' + c[1]);
    }

    function scram(w) {
      if (S.az) return;
      S.az = 1;
      lg('⚠ ' + w + ': сброс стержней СУЗ');
    }

    const ALM = [
      ['Мощность реактора ↑', s => s.n > 1.1 ? 2 : s.n > 1.05 ? 1 : 0],
      ['Запас до кризиса ↓', s => s.dnbr < 1.15 ? 2 : s.dnbr < 1.3 ? 1 : 0],
      ['Малый запас до Tнас', s => s.tsub < 5 ? 2 : s.tsub < 15 ? 1 : 0],
      ['Кипение в а.з.', s => s.void > .3 ? 2 : s.void > 0 ? 1 : 0],
      ['Давление 1к ↑', s => s.P > 17.5 ? 2 : s.P > 16.4 ? 1 : 0],
      ['Давление 1к ↓', s => s.P < 13.5 ? 2 : s.P < 14.8 ? 1 : 0],
      ['Уровень КД ↓', s => s.Lkd < 20 ? 2 : s.Lkd < 40 ? 1 : 0],
      ['Уровень КД ↑', s => s.Lkd > 85 ? 2 : s.Lkd > 72 ? 1 : 0],
      ['Уровень ПГ ↓', s => s.Lsg < 20 ? 2 : s.Lsg < 35 ? 1 : 0],
      ['Уровень ПГ ↑', s => s.Lsg > 80 ? 2 : s.Lsg > 65 ? 1 : 0],
      ['Давление пара ↑', s => s.Ps > 7.6 ? 2 : s.Ps > 6.9 ? 1 : 0],
      ['T гор. нитки ↑', s => s.Th > 335 ? 2 : s.Th > 325 ? 1 : 0],
      ['T топлива ↑', s => s.Tf > 1000 ? 2 : s.Tf > 800 ? 1 : 0],
      ['ГЦН отключён', s => s.flow < .5 ? 2 : s.pumpSw.some(x => !x) ? 1 : 0],
      ['Течь 1 контура', s => s.leak > 0 && s.Lkd < 48 ? (s.Lkd < 30 ? 2 : 1) : 0],
      ['Заклинивание СУЗ', s => s.stuck >= 0 ? 1 : 0],
      ['Ксенон ↑ (йодная яма)', s => s.X > 2 ? 2 : s.X > 1.4 ? 1 : 0],
      ['БРУ-К открыта', s => s.bru > .05 ? 1 : 0],
      ['ТГ отключён от сети', s => s.grid ? 0 : 1],
      ['Аварийная защита', s => s.az ? 2 : 0]
    ];

    function alarms() {
      ALM.forEach((a, i) => {
        const l = a[1](S), o = AL[i];
        if (l > o.l) {
          o.a = 0;
          lg((l > 1 ? 'АВАРИЯ: ' : 'ПРЕДУПР.: ') + a[0]);
        }
        o.l = l;
        if (!l) o.a = 1;
      });
    }

    function fault(k) {
      const s = S;
      if (k === 'gcn') {
        const a = [0, 1, 2, 3].filter(i => s.pumpSw[i] && !s.pumpFail[i]);
        if (!a.length) return;
        const i = a[Math.random() * a.length | 0];
        s.pumpFail[i] = 1;
        s.pumpSw[i] = 0;
        lg('Отказ ГЦН-' + (i + 1) + ', выбег');
      }
      if (k === 'leak') {
        s.leak = .32;
        lg('Малая течь 1 контура: падает уровень и давление');
      }
      if (k === 'iod') {
        setPower(.3, 1);
        lg('Снижение мощности до 30 %: формируется йодная яма');
      }
      if (k === 'rej') {
        s.grid = 0;
        lg('Отключение ТГ от сети: сброс электрической нагрузки');
      }
      if (k === 'stuck') {
        s.stuck = s.rsel;
        lg('Заклинила группа стержней Г-' + (s.rsel + 1));
      }
      if (k === 'pen') {
        const i = s.fwFail[0] ? (!s.fwFail[1] ? 1 : -1) : 0;
        if (i >= 0) {
          s.fwFail[i] = 1;
          s.fw[i] = 0;
          lg('Отказ питательного насоса ПЭН-' + (i + 1));
        }
      }
      if (k === 'fix') {
        s.leak = 0;
        s.stuck = -1;
        s.pumpFail = [0, 0, 0, 0];
        s.fwFail = [0, 0];
        lg('Неисправности устранены; восстановите режим тумблерами');
      }
    }

    const TG = (id, l) => `<div class="tg" id="t_${id}" data-k="${id}"><b></b>${l}</div>`;
    const hue = (v, a, b) => `hsl(${210 - 210 * cl((v - a) / (b - a), 0, 1)},75%,48%)`;

    $('grp').innerHTML = [0, 1, 2, 3].map(i => `<button class="pb" data-g="${i}">Г-${i + 1}</button>`).join(' ');
    $('c1').innerHTML = [0, 1, 2, 3].map(i => TG('g' + i, 'ГЦН-' + (i + 1))).join('') + TG('h0', 'ТЭН-1') + TG('h1', 'ТЭН-2') + TG('sp', 'Впрыск') + TG('pa', 'АВТ КД') + TG('mk', 'Подпитка') + TG('pg', 'Продувка');
    $('c2').insertAdjacentHTML('afterbegin', TG('f0', 'ПЭН-1') + TG('f1', 'ПЭН-2') + TG('fa', 'АВТ ур. ПГ') + TG('gr', 'ТГ в сети') + TG('ba', 'БРУ-К авто'));
    $('grp').parentNode.insertAdjacentHTML('beforeend', TG('aa', 'Автомат АЗ'));

    const TGS = {
      g0: ['pumpSw', 0], g1: ['pumpSw', 1], g2: ['pumpSw', 2], g3: ['pumpSw', 3],
      h0: ['htr', 0], h1: ['htr', 1], sp: ['spray'], pa: ['pauto'], mk: ['makeup'], pg: ['purge'],
      f0: ['fw', 0], f1: ['fw', 1], fa: ['fauto'], gr: ['grid'], ba: ['bruAuto'], aa: ['azAuto']
    };
    function tgget(k) {
      const [a, i] = TGS[k];
      return i === undefined ? S[a] : S[a][i];
    }

    document.addEventListener('click', e => {
      const t = e.target.closest('.tg');
      if (!t) return;
      ini();
      const k = t.dataset.k, [a, i] = TGS[k], v = tgget(k) ? 0 : 1;
      if (['h0', 'h1', 'sp'].includes(k) && S.pauto) {
        lg('КД в автоматике: выключите «АВТ КД»');
        return;
      }
      if (a === 'pumpSw' && v && S.pumpFail[i]) {
        lg('ГЦН-' + (i + 1) + ' неисправен');
        return;
      }
      if (a === 'fw' && v && S.fwFail[i]) {
        lg('ПЭН-' + (i + 1) + ' неисправен');
        return;
      }
      if (a === 'azAuto' && !v) lg('⚠ Автомат АЗ выведен!');
      if (a === 'grid' && !v) lg('ТГ отключён от сети');
      if (a === 'grid' && v && S.az) {
        lg('Нельзя включить ТГ при активной АЗ');
        return;
      }
      if (i === undefined) S[a] = v;
      else S[a][i] = v;
      lg(t.textContent + (v ? ': ВКЛ' : ': ОТКЛ'));
    });

    function ini() {
      if (!aud) try {
        aud = new (window.AudioContext || window.webkitAudioContext)();
      } catch (x) {}
    }
    function beep() {
      if (!aud || !snd) return;
      const o = aud.createOscillator(), g = aud.createGain();
      o.frequency.value = S.az ? 880 : 540;
      g.gain.value = .035;
      o.connect(g);
      g.connect(aud.destination);
      o.start();
      o.stop(aud.currentTime + .14);
    }

    const hb = (id, k, v) => {
      const e = $(id), on = ev => { ev.preventDefault(); hold[k] = v; }, off = () => hold[k] = 0;
      e.onpointerdown = on;
      e.onpointerup = off;
      e.onpointerleave = off;
      e.onpointercancel = off;
    };
    hb('ru', 'r', 1);
    hb('rd', 'r', -1);
    hb('bp', 'b', 1);
    hb('bm', 'b', -1);

    document.querySelectorAll('[data-g]').forEach(b => b.onclick = () => S.rsel = +b.dataset.g);
    document.querySelectorAll('[data-sp]').forEach(b => b.onclick = () => {
      speed = +b.dataset.sp;
      document.querySelectorAll('[data-sp]').forEach(x => x.classList.toggle('on', x === b));
    });
    document.querySelectorAll('[data-sc]').forEach(b => b.onclick = () => fault(b.dataset.sc));
    $('rnd').onchange = e => {
      S.rnd = e.target.checked ? 1 : 0;
      lg('Случайные отказы: ' + (S.rnd ? 'ВКЛ' : 'ОТКЛ'));
    };
    $('cov').onclick = () => {
      cover = !cover;
      $('az').disabled = !cover;
      $('cov').textContent = cover ? 'крышка открыта' : 'крышка АЗ-5';
    };
    $('az').onclick = () => {
      scram('АЗ-5 нажата оператором');
      cover = 0;
      $('az').disabled = 1;
      $('cov').textContent = 'крышка АЗ-5';
    };
    $('azr').onclick = () => {
      if (S.az) {
        S.az = 0;
        lg('АЗ сброшена, стержни остаются в текущем положении');
      }
    };
    $('ack').onclick = () => {
      ini();
      AL.forEach(a => a.a = 1);
    };
    $('vt').oninput = e => S.vt = +e.target.value;
    $('bs').oninput = e => S.bruSet = +e.target.value;
    $('fs').oninput = e => S.fvSet = +e.target.value;
    $('rst').onclick = () => {
      init();
      syncCtl();
    };
    $('hb').onclick = () => $('md').style.display = 'flex';
    $('hc').onclick = () => $('md').style.display = 'none';

    function syncCtl() {
      $('vt').value = S.vt;
      $('bs').value = 0;
      $('fs').value = 78;
      $('rnd').checked = !!S.rnd;
    }

    const DIALS = [
      ['pth', 'Тепл. мощность', '%', 0, 120, 110, 120],
      ['pe', 'Эл. мощность', 'МВт', 0, 1100, 1050, 1100],
      ['p1', 'Давление 1к', 'МПа', 12, 19, 17.5, 19],
      ['th', 'T гор. нитки', '°C', 260, 350, 335, 350],
      ['lkd', 'Уровень КД', '%', 0, 100, 0, 20],
      ['lsg', 'Уровень ПГ', '%', 0, 100, 0, 20]
    ];
    const arc = (a, b) => {
      const p = t => [(45 * Math.sin(t)).toFixed(1), (-45 * Math.cos(t)).toFixed(1)];
      const A = p(a), Bp = p(b);
      return `M${A} A45 45 0 0 1 ${Bp}`;
    };
    $('dials').innerHTML = DIALS.map(d => {
      const z = d[5] === 0 ? [0, (d[6] - d[3]) / (d[4] - d[3])] : [(d[5] - d[3]) / (d[4] - d[3]), 1];
      return `<div class="dial"><small>${d[1]}</small><svg viewBox="-55 -50 110 62"><path d="${arc(-1.571, 1.571)}" fill="none" stroke="#3b444c" stroke-width="6"/><path d="${arc(-1.571 + 3.1416 * z[0], -1.571 + 3.1416 * z[1])}" fill="none" stroke="#b91c1c" stroke-width="6"/><g id="nd_${d[0]}"><line x1="0" y1="0" x2="0" y2="-40" stroke="#f1f5f9" stroke-width="2.5"/></g><circle r="4" fill="#9aa7b3"/></svg><b id="dv_${d[0]}"></b></div>`;
    }).join('');

    const DG = [
      ['Tхол, °C', s => fm(s.Tc, 1)],
      ['ΔTнас, °C', s => fm(s.tsub, 1)],
      ['T топл., °C', s => fm(s.Tf, 0)],
      ['ρ, βэфф', s => fm(s.rho / B, 2)],
      ['Бор, ppm', s => fm(s.Cb, 0)],
      ['Xe-135 (отн.)', s => fm(s.X, 2)],
      ['Давл. пара, МПа', s => fm(s.Ps, 2)],
      ['Частота, Гц', s => fm(s.freq, 1)],
      ['Запас до кризиса', s => fm(s.dnbr, 2)],
      ['Расход ГЦН, %', s => fm(s.flow * 100, 0)],
      ['Г-1…Г-4, %', s => s.rods.map(x => Math.round(x)).join('/')],
      ['Тепл. МВт', s => fm(s.pth * 3000, 0)]
    ];
    $('dg').innerHTML = DG.map((d, i) => `<div class="lc"><span>${d[0]}</span><b id="lc${i}"></b></div>`).join('');

    const REC = [
      ['Мощность: Pтепл % / Pэл (МВт/10)', [['pth', 0, 120, '#22c55e'], ['pe', 0, 120, '#eab308']]],
      ['T гор./хол. нитки °C', [['th', 260, 340, '#ef4444'], ['tc', 260, 340, '#38bdf8']]],
      ['Давление 1к / пара', [['p1', 12, 19, '#f97316'], ['ps', 5, 8.5, '#a78bfa']]],
      ['Уровни КД / ПГ %', [['lkd', 0, 100, '#38bdf8'], ['lsg', 0, 100, '#22c55e']]],
      ['Реактивность β / Xe', [['rho', -2, 2, '#eab308'], ['xe', 0, 3, '#ef4444']]]
    ];
    $('rec').innerHTML = REC.map((r, i) => `<div>${r[0]}<svg viewBox="0 0 200 60"><rect width="200" height="60" fill="#0c1013"/>${r[1].map((c, j) => `<polyline id="rc_${i}_${j}" fill="none" stroke="${c[3]}" stroke-width="1.5"/>`).join('')}</svg></div>`).join('');
    $('al').innerHTML = ALM.map((a, i) => `<div class="a" id="al_${i}">${a[0]}</div>`).join('');

    $('mim').innerHTML = `
      <rect class="eq" x="28" y="85" width="90" height="170" rx="36"/>
      <text class="tx" x="73" y="112" text-anchor="middle">РЕАКТОР</text>
      <g id="m_rods"></g>
      <rect id="m_core" x="45" y="135" width="56" height="82" rx="8" fill="#ea580c" opacity=".6"/>
      <path id="p_hot" class="pp" stroke="#ef4444" d="M118 125 H220 V115 H275"/>
      <path id="p_cold" class="pp fl" stroke="#38bdf8" d="M275 185 H220 V225 H118"/>
      <rect class="eq" x="155" y="25" width="44" height="72" rx="10"/>
      <text class="tx" x="177" y="42" text-anchor="middle">КД</text>
      <rect id="m_lkd" x="158" y="55" width="38" height="39" rx="6" fill="#0284c7" opacity=".7"/>
      <path class="pp" stroke="#94a3b8" stroke-width="4" d="M177 97 V125"/>
      <rect class="eq" x="275" y="80" width="96" height="135" rx="24"/>
      <text class="tx" x="323" y="102" text-anchor="middle">ПАРОГЕНЕРАТОР</text>
      <rect id="m_lsg" x="280" y="135" width="86" height="75" rx="16" fill="#0ea5e9" opacity=".45"/>
      <path id="p_stm" class="pp" stroke="#cbd5e1" d="M323 80 V52 H485 V110"/>
      <path id="p_bru" class="pp" stroke="#eab308" stroke-width="4" d="M410 52 V275 H545"/>
      <path id="p_fw" class="pp fl" stroke="#22c55e" d="M545 295 H323 V215"/>
      <polygon class="eq" points="465,110 555,95 555,155 465,140"/>
      <text class="tx" x="510" y="128" text-anchor="middle">ТУРБИНА</text>
      <rect class="eq" x="585" y="102" width="75" height="46" rx="6"/>
      <text class="tx" x="622" y="129" text-anchor="middle">ТГ</text>
      <line x1="555" y1="125" x2="585" y2="125" stroke="#cbd5e1" stroke-width="5"/>
      <line id="m_grd" x1="660" y1="125" x2="735" y2="125" stroke="#22c55e" stroke-width="4"/>
      <rect class="eq" x="455" y="245" width="135" height="42" rx="12"/>
      <text class="tx" x="522" y="270" text-anchor="middle">КОНДЕНСАТОР</text>
      <line x1="510" y1="148" x2="510" y2="245" stroke="#94a3b8" stroke-width="5"/>
      <g id="m_pumps"></g>
      <text class="tx" id="m_info" x="28" y="315"></text>
      <text class="tx" id="m_st" x="28" y="335"></text>
    `;
    $('m_rods').innerHTML = [0, 1, 2, 3].map(i => `<rect id="mr_${i}" x="${50 + i * 12}" y="118" width="7" height="32" fill="#eab308" rx="2"/>`).join('');
    $('m_pumps').innerHTML = [0, 1, 2, 3].map(i => `<g transform="translate(${132 + i * 22},225)"><circle r="8" class="eq" id="mp_${i}"/><text class="tx" y="20" text-anchor="middle" style="font-size:8px">${i + 1}</text></g>`).join('');

    const getM = (s, k) => ({ pth: s.pth * 100, pe: s.Pe / 10, p1: s.P, th: s.Th, tc: s.Tc, lkd: s.Lkd, lsg: s.Lsg, ps: s.Ps, rho: s.rho / B, xe: s.X }[k]);

    function render() {
      const s = S, t = s.t | 0;
      $('tm').textContent = String(t / 60 | 0).padStart(2, '0') + ':' + String(t % 60).padStart(2, '0');
      $('mode').textContent = s.dmg > 90 ? '· АВАРИЯ ТВЭЛОВ' : s.az ? '· АЗ АКТИВНА' : '· В РАБОТЕ';
      $('mode').style.color = s.dmg > 90 || s.az ? 'var(--bd)' : 'var(--ok)';

      const vals = { pth: s.pth * 100, pe: s.Pe, p1: s.P, th: s.Th, lkd: s.Lkd, lsg: s.Lsg };
      DIALS.forEach(d => {
        const v = vals[d[0]], ang = -90 + 180 * cl((v - d[3]) / (d[4] - d[3]), 0, 1);
        $('nd_' + d[0]).setAttribute('transform', `rotate(${ang.toFixed(1)})`);
        $('dv_' + d[0]).textContent = fm(v, d[4] > 200 ? 0 : d[4] > 20 ? 1 : 2) + ' ' + d[2];
      });
      DG.forEach((d, i) => $('lc' + i).textContent = d[1](s));

      REC.forEach((r, i) => r[1].forEach((c, j) => {
        if (!hist.length) {
          $('rc_' + i + '_' + j).setAttribute('points', '');
          return;
        }
        const n = hist.length, pts = hist.map((h, k) => {
          const x = (k / Math.max(1, n - 1) * 196 + 2).toFixed(1);
          const y = (56 - 52 * cl((getM(h, c[0]) - c[1]) / (c[2] - c[1]), 0, 1)).toFixed(1);
          return x + ',' + y;
        }).join(' ');
        $('rc_' + i + '_' + j).setAttribute('points', pts);
      }));

      let anyBeep = 0;
      ALM.forEach((a, i) => {
        const l = AL[i].l, ac = AL[i].a, el = $('al_' + i);
        el.className = 'a' + (l === 2 ? ' l2' : l === 1 ? ' l1' : '') + (!ac && l ? ' bl' : '');
        if (!ac && l) anyBeep = 1;
      });
      if (anyBeep && !(s.t * 4 | 0) % 4) beep();

      document.querySelectorAll('[data-g]').forEach(b => {
        const g = +b.dataset.g;
        b.classList.toggle('on', g === s.rsel);
        b.textContent = 'Г-' + (g + 1) + (g === s.stuck ? ' 🔒' : '');
      });
      Object.keys(TGS).forEach(k => $('t_' + k).classList.toggle('on', !!tgget(k)));
      $('az').disabled = !cover;
      $('vtv').textContent = s.vt + '%';
      $('bsv').textContent = s.bruSet + '%';
      $('fvv').textContent = Math.round(s.fv * 100) + '%';

      $('m_core').setAttribute('fill', hue(s.Tf, 300, 1150));
      $('m_core').setAttribute('opacity', cl(.25 + .75 * s.n, 0, 1).toFixed(2));
      $('p_hot').setAttribute('stroke', hue(s.Th, 280, 340));
      $('p_cold').setAttribute('stroke', hue(s.Tc, 280, 340));
      $('p_hot').classList.toggle('fl', s.flow > .05);
      $('p_cold').classList.toggle('fl', s.flow > .05);
      $('p_fw').classList.toggle('fl', (s.fw[0] && !s.fwFail[0] ? 1 : 0) + (s.fw[1] && !s.fwFail[1] ? 1 : 0) > 0 && s.fv > .05);
      $('p_bru').setAttribute('opacity', s.bru > .02 ? cl(.3 + s.bru, 0, 1).toFixed(2) : .12);
      $('m_grd').setAttribute('stroke', s.grid ? '#22c55e' : '#64748b');

      s.rods.forEach((p, i) => $('mr_' + i).setAttribute('y', (118 + (100 - p) * .5).toFixed(1)));
      s.pump.forEach((p, i) => $('mp_' + i).setAttribute('fill', s.pumpFail[i] ? '#ef4444' : p > .5 ? '#22c55e' : '#475569'));

      $('m_info').textContent = `Tвх=${fm(s.Tc, 1)}°C  Tвых=${fm(s.Th, 1)}°C  ΔTнас=${fm(s.tsub, 1)}°C  Tтопл=${fm(s.Tf, 0)}°C  Кипение=${fm(s.void * 100, 0)}%  КД=${fm(s.Lkd, 0)}%  ПГ=${fm(s.Lsg, 0)}%`;
      $('m_st').textContent = `ТЭН:${s.htr.join('/')}  Впрыск:${s.spray}  СбросПД:${s.relief}  Подпитка:${s.makeup}  Продувка:${s.purge}  БРУ-К:${fm(s.bru / .75 * 100, 0)}%`;
      $('log').innerHTML = logs.map(x => `<div>${x}</div>`).join('');
    }

    let last = performance.now(), acc = 0, hacc = 0;
    function loop(now) {
      const dt = Math.min(.25, (now - last) / 1000) * speed;
      last = now;
      if (dt > 0) {
        acc += dt;
        while (acc >= .1) {
          step(.1);
          protect();
          alarms();
          acc -= .1;
        }
        hacc += dt;
        if (hacc >= 1) {
          hacc = 0;
          hist.push({ ...S, rods: [...S.rods] });
          if (hist.length > 120) hist.shift();
        }
        if (S.rnd && Math.random() < dt * .015) {
          const ks = ['gcn', 'leak', 'rej', 'stuck', 'pen'];
          fault(ks[Math.random() * ks.length | 0]);
        }
      }
      render();
      requestAnimationFrame(loop);
    }

    init();
    syncCtl();
    render();
    requestAnimationFrame(loop);
  </script>
</main>
</body>
</html>
