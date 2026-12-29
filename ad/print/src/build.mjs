// node src/build.mjs [--only id,id] [--fast]   writes pdf/, preview/ and social/
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import { PDFDocument } from 'pdf-lib';
import { ROOT, BASE, FIT } from './kit.mjs';
import { PIECES } from './pieces.mjs';
let chromium;
for (const m of ['playwright', '/opt/node22/lib/node_modules/playwright']) { try { ({ chromium } = createRequire(import.meta.url)(m)); break; } catch {} }
const arg = n => { const i = process.argv.indexOf('--' + n); return i < 0 ? null : process.argv[i + 1] || true; };
const only = arg('only') && String(arg('only')).split(','), fast = process.argv.includes('--fast');
const MM = 72 / 25.4, PX = 96 / 25.4;
const jobs = PIECES.filter(p => !only || only.some(o => p.id === o || p.id.startsWith(o + '-') || p.group === o));
const browser = await chromium.launch({ args: ['--font-render-hinting=none'] });
const out = d => { const p = path.join(ROOT, d); fs.mkdirSync(p, { recursive: true }); return p; };
const tmp = out('.tmp');
async function make(p) {
  const px = p.unit === 'px', b = p.bleed || 0, u = px ? 'px' : 'mm';
  const html = `<!doctype html><meta charset="utf-8"><title>${p.title}</title><style>${BASE}
:root{--W:${p.w}${u};--H:${p.h}${u};--b:${b}${u};--u:${p.w / 100}${u}}
@page{size:${p.w + 2 * b}${u} ${p.h + 2 * b}${u};margin:0}${p.css || ''}</style>${p.pages.map(h => `<section class="sheet ${p.cls || ''}">${h}</section>`).join('')}`;
  const f = path.join(tmp, p.id + '.html'); fs.writeFileSync(f, html);
  const wpx = (p.w + 2 * b) * (px ? 1 : PX), hpx = (p.h + 2 * b) * (px ? 1 : PX);
  const scale = px ? 1 : ((p.preview || 1200) * .85) / (p.w * PX);
  const page = await browser.newPage({ viewport: { width: Math.ceil(wpx), height: Math.ceil(hpx) }, deviceScaleFactor: scale });
  await page.goto(pathToFileURL(f).href); await page.evaluate(() => document.fonts.ready);
  await page.evaluate(`(${FIT})()`);
  const over = await page.evaluate(() => [...document.querySelectorAll('.sheet')].flatMap((s, i) => { const r = s.querySelector('.trim').getBoundingClientRect(); return [...s.querySelectorAll('.t')].filter(e => { const q = e.getBoundingClientRect(); return q.left < r.left - 1 || q.right > r.right + 1 || q.bottom > r.bottom + 1 || q.top < r.top - 1; }).map(e => `page ${i + 1}: "${e.textContent.trim().slice(0, 40)}" leaves the page`); }));
  over.forEach(o => console.log('  !', p.id, o));
  const n = p.pages.length;
  for (let i = 0; i < n; i++) {
    const name = p.id + (n > 1 ? `-${i + 1}` : ''), el = page.locator('.sheet .trim').nth(i);
    const box = await el.boundingBox();
    const dir = px ? out('social') : out('preview');
    await page.screenshot({ path: path.join(dir, name + '.jpg'), type: 'jpeg', quality: px ? 90 : 84, fullPage: true, clip: box });
  }
  if (!px && !fast) {
    const pdf = await page.pdf({ preferCSSPageSize: true, printBackground: true });
    const doc = await PDFDocument.load(pdf); doc.setTitle(p.title); doc.setAuthor('Spear Line Global Limited');
    if (doc.getPageCount() !== n) console.log(`  ! ${p.id}: ${doc.getPageCount()} PDF pages, expected ${n}`);
    for (const g of doc.getPages()) { const { width: W, height: H } = g.getSize(), m = b * MM; g.setTrimBox(m, m, W - 2 * m, H - 2 * m); g.setBleedBox(0, 0, W, H); }
    fs.writeFileSync(path.join(out('pdf'), p.id + '.pdf'), await doc.save());
  }
  await page.close(); console.log('ok', p.id);
}
const q = [...jobs]; await Promise.all([1, 2, 3].map(async () => { while (q.length) await make(q.shift()); }));
if (!fast) console.log('now run src/shrink.py, then src/check.py');
await browser.close(); fs.rmSync(tmp, { recursive: true, force: true });
