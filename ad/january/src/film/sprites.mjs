// node sprites.mjs jobs.json outdir   Renders words and marks to transparent PNGs with the brand fonts, and writes outdir/sprites.json with every word's box.
// job: { id, html | text, size, weight, font, color, width, align, lh, ls }   Boxes are in pixels at scale 1; PNGs are rendered at scale `k` (default 2).
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url)), tools = process.env.SPEAR_TOOLS || 'C:/Users/shyak/spear-line-tools'; const { chromium } = createRequire(tools + '/node/package.json')('playwright');
const [jobsFile, out] = process.argv.slice(2), jobs = JSON.parse(fs.readFileSync(jobsFile, 'utf8')), k = +process.env.K || 2; fs.mkdirSync(out, { recursive: true });
const F = path.resolve(here, '../../../print/fonts'), A = path.resolve(here, '../../../../assets'); const b64 = f => fs.readFileSync(f).toString('base64');
const faces = [['Work Sans', 650, 'work-sans-650'], ['Work Sans', 750, 'work-sans-750'], ['Work Sans', 800, 'work-sans-800'], ['Mukta', 400, 'mukta-400'], ['Mukta', 500, 'mukta-500'], ['Mukta', 600, 'mukta-600']].map(([f, w, n]) => `@font-face{font-family:'${f}';font-weight:${w};src:url(data:font/woff2;base64,${b64(`${F}/${n}.woff2`)})}`).join('');
const wordmark = c => { let s = fs.readFileSync(`${A}/logo-wordmark-${c}.svg`, 'utf8'); s = s.slice(s.indexOf('<svg')); return s.replace(/<svg[^>]*>/, m => m.replace(/viewBox="[^"]*"/, 'viewBox="109 170 1926 429"').replace(/\s(width|height)="[^"]*"/g, '').replace('<svg', '<svg style="display:block;width:100%"')) };
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: k }), meta = {};
for (const j of jobs) {
  const body = j.wordmark ? `<div style="width:${j.width}px">${wordmark(j.wordmark)}</div>` : (j.html || j.text.split('\n').map(l => l.split(' ').map(w => `<span class=w>${w}</span>`).join(' ')).join('<br>'));
  await p.setContent(`<style>${faces}*{margin:0}body{background:transparent;padding:24px}#x{display:inline-block;${j.width ? `width:${j.width}px;` : 'white-space:nowrap;'}font:${j.weight || 750} ${j.size || 80}px/${j.lh || 1.06} '${j.font || 'Work Sans'}';letter-spacing:${j.ls ?? '-.02em'};color:${j.color || '#fff'};text-align:${j.align || 'left'};font-kerning:normal;text-wrap:${j.wrap || 'balance'}}.w{display:inline-block}${j.css || ''}</style><div id=x>${body}</div>`);
  await p.evaluate(() => document.fonts.ready); const r = await p.evaluate(() => { const x = document.getElementById('x').getBoundingClientRect(); return { x: x.x, y: x.y, w: x.width, h: x.height, words: [...document.querySelectorAll('.w')].map(e => { const q = e.getBoundingClientRect(); return [q.x - x.x, q.y - x.y, q.width, q.height] }) } });
  const m = 12; await p.screenshot({ path: `${out}/${j.id}.png`, omitBackground: true, clip: { x: r.x - m, y: r.y - m, width: r.w + 2 * m, height: r.h + 2 * m } }); meta[j.id] = { w: r.w, h: r.h, m, k, words: r.words };
}
fs.writeFileSync(`${out}/sprites.json`, JSON.stringify(meta)); await b.close(); console.log(Object.keys(meta).length, 'sprites');
