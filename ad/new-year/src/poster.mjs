// The words on the New Year poster: node poster.mjs <picture.png> <out-dir> [--fast]   Status 1080x1920, feed 1080x1350, A3 as JPG and PDF (3 mm bleed). --fast: small JPGs, no PDF.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url)), need = createRequire(path.join(here, '../../january/src/stills/print.mjs')), { chromium } = need('playwright'), { PDFDocument } = need('pdf-lib');
const [PIC, OUT] = process.argv.slice(2), fast = process.argv.includes('--fast'), u = p => pathToFileURL(path.resolve(here, p)).href; fs.mkdirSync(OUT, { recursive: true });
const fonts = fs.readdirSync(path.join(here, '../../print/fonts')); const face = (fam, re, w) => { const f = fonts.find(x => re.test(x)); return f ? `@font-face{font-family:"${fam}";src:url("${u('../../print/fonts/' + f)}");font-weight:${w}}` : ''; };
const FINE = 'Illustrative image. Scope, pricing and arrangements are confirmed in writing. Spear Line Global Limited.';
// top: how much of the tall picture is cut away above; x0, x1: words between these; y: logo, headline, line, number, foot
const F = {
  status: { w: 1080, h: 1920, top: 0, x0: 80, x1: 920, logo: 172, head: 1132, line: 1256, num: 1306, foot: 1424, small: 25, fine: 15.5 },
  feed: { w: 1080, h: 1350, top: 124, x0: 80, x1: 1000, logo: 54, head: 974, line: 1111, num: 1152, foot: 1268, small: 26, fine: 14.5 },
  a3: { w: 1080, h: 1527.27, top: 66, x0: 80, x1: 1000, logo: 84, head: 1060, line: 1200, num: 1252, foot: 1396, small: 30, fine: 15, bleed: 10.9 } };
const page = (k, f) => { const b = k === 'a3' && !fast ? f.bleed : 0, W = f.x1 - f.x0; return `<!doctype html><meta charset="utf-8"><style>
${face('WS', /work-sans-800/, 800)}${face('Mu', /mukta-600/, 600)}${face('Mu', /mukta-400/, 400)}
*{margin:0;box-sizing:border-box}@page{size:${f.w + 2 * b}px ${f.h + 2 * b}px;margin:0}body{width:${f.w + 2 * b}px;height:${f.h + 2 * b}px;position:relative;overflow:hidden;background:#061F30;font-kerning:normal}
.a{position:absolute;white-space:nowrap}.ws{font-family:WS;font-weight:800;letter-spacing:-.012em;line-height:1}.mu{font-family:Mu;font-weight:600;line-height:1.2}</style>
<img class="a" style="left:0;top:${-(f.top) * (1 + 2 * b / f.w)}px;width:${f.w + 2 * b}px" src="${pathToFileURL(path.resolve(PIC)).href}">
<div class="a" style="left:0;right:0;top:${b + f.head - 34}px;bottom:0;background:linear-gradient(180deg,rgba(6,31,48,0) 0,rgba(5,24,38,.60) 24%,rgba(4,20,32,.82) 60%,rgba(4,20,32,.88))"></div>
<div style="position:absolute;left:${b}px;top:${b}px;width:${f.w}px;height:${f.h}px">
<img class="a" style="left:${f.x0 - 15}px;top:${f.logo}px;width:${k === 'status' ? 330 : 318}px" src="${u('../../../assets/logo-wordmark-white.svg')}">
<div class="a ws fit" data-w="${W}" style="left:${f.x0}px;top:${f.head}px;color:#fff">Happy New Year.</div>
<div class="a mu fit" data-w="${W}" style="left:${f.x0}px;top:${f.line}px;color:#fff">One call for building materials, food, vehicles, transport and property.</div>
<div class="a ws fit" data-w="${W}" style="left:${f.x0}px;top:${f.num}px;color:#F9AE45">+211 920 998 562</div>
<div class="a mu" style="left:${f.x0}px;top:${f.foot}px;font-size:${f.small}px;color:#fff">spearline.africa</div>
<div class="a mu" style="left:${f.x0}px;top:${f.foot + f.small * 1.32}px;font-size:${f.fine}px;font-weight:400;color:#C9D6DE">${FINE}</div></div>`; };
const br = await chromium.launch(), tmp = path.join(OUT, '.p.html');
for (const [k, f] of Object.entries(F)) {
  fs.writeFileSync(tmp, page(k, f)); const b = k === 'a3' && !fast ? f.bleed : 0, pg = await br.newPage({ viewport: { width: Math.round(f.w + 2 * b), height: Math.round(f.h + 2 * b) }, deviceScaleFactor: fast ? .8 : k === 'a3' ? 3 : 1 }); await pg.goto(pathToFileURL(tmp).href); await pg.evaluate(() => document.fonts.ready);
  const r = await pg.evaluate(() => [...document.querySelectorAll('.fit')].map(e => { e.style.fontSize = '100px'; e.style.fontSize = 100 * e.dataset.w / e.getBoundingClientRect().width + 'px'; const q = e.getBoundingClientRect(); return [e.textContent.slice(0, 16), Math.round(q.top), Math.round(q.bottom), Math.round(q.right)]; })); if (fast) console.log(k, JSON.stringify(r), await pg.evaluate(() => [...document.fonts].map(x => x.family + x.weight + ' ' + x.status).join(', ')));
  const clip = b ? { x: b, y: b, width: f.w, height: Math.floor(f.h) } : undefined; await pg.screenshot({ path: path.join(OUT, `poster-${k}.jpg`), type: 'jpeg', quality: fast ? 88 : 94, clip });
  if (b) { const mm = 72 / 25.4, raw = await pg.pdf({ width: `${f.w + 2 * b}px`, height: `${f.h + 2 * b}px`, printBackground: true, pageRanges: '1' }), src = await PDFDocument.load(raw), d = await PDFDocument.create(), [e] = await d.embedPages([src.getPage(0)]), p = d.addPage([303 * mm, 426 * mm]); p.drawPage(e, { x: 0, y: 0, width: 303 * mm, height: 426 * mm }); p.setTrimBox(3 * mm, 3 * mm, 297 * mm, 420 * mm); p.setBleedBox(0, 0, 303 * mm, 426 * mm); d.setTitle('Spear Line - Happy New Year 2027'); fs.writeFileSync(path.join(OUT, 'poster-a3.pdf'), await d.save()); }
  await pg.close(); }
await br.close(); fs.rmSync(tmp);
