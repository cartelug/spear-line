// The type on "2027 is calling": node calling.mjs <picture.png> <out-dir> [--fast]   Status 1080x1920, feed 1080x1350, A3 as JPG and PDF (3 mm bleed). --fast: small JPGs, no PDF.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url)), need = createRequire(path.join(here, '../../january/src/stills/print.mjs')), { chromium } = need('playwright'), { PDFDocument } = need('pdf-lib');
const [PIC, OUT] = process.argv.slice(2), fast = process.argv.includes('--fast'), u = p => pathToFileURL(path.resolve(here, p)).href; fs.mkdirSync(OUT, { recursive: true });
const fonts = fs.readdirSync(path.join(here, '../../print/fonts')); const face = (fam, re, w) => { const f = fonts.find(x => re.test(x)); return f ? `@font-face{font-family:"${fam}";src:url("${u('../../print/fonts/' + f)}");font-weight:${w}}` : ''; };
// top: how much of the tall picture is cut away above; x0, x1: the one column everything stands on; then the top of each line of type
const F = {
  status: { w: 1080, h: 1920, top: 0, x0: 80, x1: 920, logo: 170, lw: 284, head: 1054, size: 144, line: 1217, ls: 40, num: 1277, serv: 1387, foot: 1450, small: 25, fine: 14.5 },
  feed: { w: 1080, h: 1350, top: 160, x0: 80, x1: 1000, logo: 60, lw: 280, head: 876, size: 148, line: 1039, ls: 42, num: 1097, serv: 1212, foot: 1273, small: 26, fine: 14 },
  a3: { w: 1080, h: 1527.27, top: 70, x0: 80, x1: 1000, logo: 84, lw: 316, head: 980, size: 172, line: 1172, ls: 46, num: 1242, serv: 1362, foot: 1432, small: 28, fine: 14, bleed: 10.9 } };
const page = (k, f) => { const b = k === 'a3' && !fast ? f.bleed : 0, W = f.x1 - f.x0; return `<!doctype html><meta charset="utf-8"><style>
${face('WS', /work-sans-750/, 750)}${face('Mu', /mukta-600/, 600)}${face('Mu', /mukta-400/, 400)}
*{margin:0;box-sizing:border-box}@page{size:${f.w + 2 * b}px ${f.h + 2 * b}px;margin:0}body{width:${f.w + 2 * b}px;height:${f.h + 2 * b}px;position:relative;overflow:hidden;background:#061F30;font-kerning:normal}
.a{position:absolute;white-space:nowrap}.ws{font-family:WS;font-weight:750;line-height:1}.mu{font-family:Mu;font-weight:600;line-height:1.2}</style>
<img class="a" style="left:0;top:${-(f.top) * (1 + 2 * b / f.w)}px;width:${f.w + 2 * b}px" src="${pathToFileURL(path.resolve(PIC)).href}">
<div style="position:absolute;left:${b}px;top:${b}px;width:${f.w}px;height:${f.h}px">
<img class="a" style="left:${f.x0 - 15 * f.lw / 330}px;top:${f.logo}px;width:${f.lw}px" src="${u('../../../assets/logo-wordmark-white.svg')}">
<div class="a ws ink" style="left:${f.x0}px;top:${f.head}px;font-size:${f.size}px;letter-spacing:-.035em;color:#fff">is calling.</div>
<div class="a mu ink" style="left:${f.x0}px;top:${f.line}px;font-size:${f.ls}px;color:#fff">Happy New Year. Start it with one call.</div>
<div class="a ws ink fit" data-w="${W}" style="left:${f.x0}px;top:${f.num}px;letter-spacing:-.022em;color:#FFB84D">+211 920 998 562</div>
<div class="a mu ink fit" data-w="${W}" style="left:${f.x0}px;top:${f.serv}px;font-weight:400;color:#E6EDF1">Building materials, food, vehicles, transport and property.</div>
<div class="a mu ink" style="left:${f.x0}px;top:${f.foot + f.small * 1.2 - f.fine * 2.5}px;font-size:${f.fine}px;line-height:1.25;font-weight:400;color:#A9BAC5">Illustrative image. Scope, pricing and arrangements are confirmed in writing.<br>Spear Line Global Limited.</div>
<div class="a mu" style="right:${f.w - f.x1}px;top:${f.foot}px;font-size:${f.small}px;color:#fff">spearline.africa</div></div>`; };
const br = await chromium.launch(), tmp = path.join(OUT, '.p.html');
for (const [k, f] of Object.entries(F)) {
  fs.writeFileSync(tmp, page(k, f)); const b = k === 'a3' && !fast ? f.bleed : 0, pg = await br.newPage({ viewport: { width: Math.round(f.w + 2 * b), height: Math.round(f.h + 2 * b) }, deviceScaleFactor: fast ? .8 : k === 'a3' ? 3 : 1 }); await pg.goto(pathToFileURL(tmp).href); await pg.evaluate(() => document.fonts.ready);
  // every line starts and ends where its ink does, not where its box does
  const r = await pg.evaluate(() => { const c = document.createElement('canvas').getContext('2d'), ink = e => { const s = getComputedStyle(e), t = e.firstChild.textContent; c.font = `${s.fontWeight} ${s.fontSize} ${s.fontFamily}`; c.letterSpacing = s.letterSpacing === 'normal' ? '0px' : s.letterSpacing; const m = c.measureText(t); return { l: -m.actualBoundingBoxLeft, w: m.actualBoundingBoxRight + m.actualBoundingBoxLeft }; };
    return [...document.querySelectorAll('.ink')].map(e => { if (e.dataset.w) { e.style.fontSize = '100px'; e.style.fontSize = 100 * e.dataset.w / ink(e).w + 'px'; } const i = ink(e); e.style.marginLeft = -i.l + 'px'; const q = e.getBoundingClientRect(); return [e.textContent.slice(0, 12), Math.round(q.top), Math.round(q.bottom), Math.round(q.left + i.l), Math.round(q.left + i.l + i.w), e.style.fontSize]; }); }); if (fast) console.log(k, JSON.stringify(r), await pg.evaluate(() => [...document.fonts].map(x => x.family + x.weight + ' ' + x.status).join(', ')));
  const clip = b ? { x: b, y: b, width: f.w, height: Math.floor(f.h) } : undefined; await pg.screenshot({ path: path.join(OUT, `poster-${k}.jpg`), type: 'jpeg', quality: fast ? 88 : 94, clip });
  if (b) { const mm = 72 / 25.4, raw = await pg.pdf({ width: `${f.w + 2 * b}px`, height: `${f.h + 2 * b}px`, printBackground: true, pageRanges: '1' }), src = await PDFDocument.load(raw), d = await PDFDocument.create(), [e] = await d.embedPages([src.getPage(0)]), p = d.addPage([303 * mm, 426 * mm]); p.drawPage(e, { x: 0, y: 0, width: 303 * mm, height: 426 * mm }); p.setTrimBox(3 * mm, 3 * mm, 297 * mm, 420 * mm); p.setBleedBox(0, 0, 303 * mm, 426 * mm); d.setTitle('Spear Line - 2027 is calling'); fs.writeFileSync(path.join(OUT, 'poster-a3.pdf'), await d.save()); }
  await pg.close(); }
await br.close(); fs.rmSync(tmp);
