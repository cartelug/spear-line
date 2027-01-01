// The type of the "is calling" campaign.   node type.mjs still <pictures> <out> [name ...]: posts (1080x1350) and statuses (1080x1920) as JPG
//                                          node type.mjs film <out> [name ...]: each line of type on its own clear sheet, for the films
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url'; import { createRequire } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url)), need = createRequire(path.join(here, '../../january/src/stills/print.mjs')), { chromium } = need('playwright'), W = JSON.parse(fs.readFileSync(path.join(here, 'words.json'), 'utf8')), u = p => pathToFileURL(path.resolve(here, p)).href;
const [mode, ...rest] = process.argv.slice(2), film = mode === 'film', PIC = film ? null : rest.shift(), OUT = rest.shift(), names = rest.length ? rest : Object.keys(W.calls); fs.mkdirSync(OUT, { recursive: true });
const face = (f, n, w) => `@font-face{font-family:${f};src:url("${u('../../print/fonts/' + n + '.woff2')}");font-weight:${w}}`;
// top: how much of the tall picture is cut away above; the rest: where each line of type starts
const F = { status: { h: 1920, top: 0, x1: 920, logo: 170, lw: 284, head: 958, size: 120, step: 118, sub: 1207, ss: 40, num: 1265, label: 1374, ls: 33, foot: 1446, fs: 25, fine: 14.5 },
  post: { h: 1350, top: 150, x1: 1000, logo: 58, lw: 284, head: 782, size: 122, step: 120, sub: 1033, ss: 41, num: 1086, label: 1201, ls: 34, foot: 1268, fs: 26, fine: 14 } };
const page = (n, f) => { const c = W.calls[n] ?? W.reel[n], x0 = 80, lx = c.logo === 'right' ? f.x1 - f.lw + 15 * f.lw / 330 : x0 - 15 * f.lw / 330; return `<!doctype html><meta charset="utf-8"><style>${face('WS', 'work-sans-750', 750)}${face('Mu', 'mukta-600', 600)}${face('Mu', 'mukta-400', 400)}
*{margin:0;box-sizing:border-box}body{width:1080px;height:${f.h}px;position:relative;overflow:hidden;font-kerning:normal;${film ? '' : 'background:#061F30'}}.a{position:absolute;white-space:nowrap}.ws{font-family:WS;font-weight:750;line-height:1}.mu{font-family:Mu;font-weight:600;line-height:1.2}</style>
${film ? '' : `<img class="a" style="left:0;top:${f.top ? -(c.top ?? f.top) : 0}px;width:1080px" src="${pathToFileURL(path.resolve(PIC, n + '.png')).href}">`}
<img class="a k" id="logo" style="left:${lx}px;top:${f.logo}px;width:${f.lw}px" src="${u('../../../assets/logo-wordmark-white.svg')}">
${c.head.map((t, i) => `<div class="a ws ink k" id="h${i}" style="left:${x0}px;top:${f.head + i * f.step}px;font-size:${f.size}px;letter-spacing:-.035em;color:#fff">${t}</div>`).join('')}
<div class="a mu ink k" id="sub" style="left:${x0}px;top:${f.sub}px;font-size:${f.ss}px;color:#fff">${c.sub}</div>
<div class="a ws ink k" id="num" data-w="${f.x1 - x0}" style="left:${x0}px;top:${f.num}px;letter-spacing:-.022em;color:#FFB84D">${W.number}</div>
<div class="a mu ink k" id="label" style="left:${x0}px;top:${f.label}px;font-size:${f.ls}px;font-weight:400;color:#E6EDF1">${c.label}</div>
<div class="k" id="foot" style="position:absolute;inset:0"><div class="a mu" style="left:${x0}px;top:${f.foot + f.fs * 1.2 - f.fine * 2.5}px;font-size:${f.fine}px;line-height:1.25;font-weight:400;color:#A9BAC5">${W.fine}<br>Spear Line Global Limited.</div><div class="a mu" style="right:${1080 - f.x1}px;top:${f.foot}px;font-size:${f.fs}px;color:#fff">spearline.africa</div></div>`; };
const br = await chromium.launch(), tmp = path.join(OUT, '.t.html');
for (const n of names) for (const [k, f] of Object.entries(film ? { status: F.status } : F)) {
  const pg = await br.newPage({ viewport: { width: 1080, height: f.h } }); fs.writeFileSync(tmp, page(n, f)); await pg.goto(pathToFileURL(tmp).href); await pg.evaluate(() => document.fonts.ready);
  const r = await pg.evaluate(() => { const c = document.createElement('canvas').getContext('2d'), ink = e => { const s = getComputedStyle(e), t = e.textContent; c.font = `${s.fontWeight} ${s.fontSize} ${s.fontFamily}`; c.letterSpacing = s.letterSpacing === 'normal' ? '0px' : s.letterSpacing; const m = c.measureText(t); return { l: -m.actualBoundingBoxLeft, w: m.actualBoundingBoxRight + m.actualBoundingBoxLeft }; };
    const H = [...document.querySelectorAll('.ws:not([data-w])')], room = +document.querySelector('#num').dataset.w, wide = Math.max(...H.map(e => ink(e).w)); if (wide > room) H.forEach((e, i) => { const z = parseFloat(e.style.fontSize), k = room / wide; e.style.fontSize = z * k + 'px'; e.style.top = parseFloat(e.style.top) + z * (1 - k) * (i ? .62 : 1.25) + 'px'; });   // a long first line: both lines get smaller together
    return [...document.querySelectorAll('.ink')].map(e => { if (e.dataset.w) { e.style.fontSize = '100px'; e.style.fontSize = 100 * e.dataset.w / ink(e).w + 'px'; } const i = ink(e); e.style.marginLeft = -i.l + 'px'; const q = e.getBoundingClientRect(); return Math.round(q.left + i.l + i.w); }).concat([...document.fonts].filter(x => x.status !== 'loaded').map(x => 'FONT ' + x.family)); });
  if (r.some(x => typeof x === 'string' || x > f.x1 + 2)) console.log('LOOK', n, k, JSON.stringify(r));
  if (film) for (const id of ['logo', 'h0', 'h1', 'sub', 'num', 'label', 'foot']) { await pg.evaluate(id => document.querySelectorAll('.k').forEach(e => e.style.visibility = e.id === id ? 'visible' : 'hidden'), id); await pg.screenshot({ path: path.join(OUT, `${n}-${id}.png`), omitBackground: true }); }
  else await pg.screenshot({ path: path.join(OUT, `${n}-${k}.jpg`), type: 'jpeg', quality: 94 });
  await pg.close(); }
await br.close(); fs.rmSync(tmp); console.log('type done', names.length);
