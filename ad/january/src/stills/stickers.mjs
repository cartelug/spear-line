// 12 WhatsApp stickers: step 2 of 3. python stickers.py cut … → node stickers.mjs <work> → python stickers.py finish …
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url'; import { chromium } from 'playwright';
import { BASE, C, wordmark } from '../../../print/src/kit.mjs';
const W = path.join(process.argv[2], 'stickers'), S = JSON.parse(fs.readFileSync(path.join(W, 'stickers.json'), 'utf8')), br = await chromium.launch(), pg = await br.newPage({ viewport: { width: 512, height: 512 }, deviceScaleFactor: 2 });
for (const s of S) {
  const f = path.join(W, s.id + '.html'), k = Math.min(452 / s.w, 404 / s.h), w = s.w * k, h = s.h * k, dark = s.tone === 'navy';
  fs.writeFileSync(f, `<!doctype html><meta charset="utf8"><style>${BASE}body{width:512px;height:512px;position:relative;background:transparent;overflow:hidden}</style>
  <img class="abs" src="${pathToFileURL(path.join(W, s.id + '-cut.png')).href}" style="left:${256 - w / 2 + (s.dx || 0)}px;top:${430 - h}px;width:${w}px">
  <div class="abs" id="p" style="left:0;right:0;bottom:22px;display:flex;flex-direction:column;align-items:center"><div style="background:${dark ? C.navy : C.gold};border-radius:26px;padding:13px 24px 15px;text-align:center;min-width:372px;box-sizing:border-box"><div style="width:116px;margin:0 auto 9px">${wordmark(dark ? 'gold' : 'black')}</div><div id="t" class="disp" style="font-size:64px;line-height:.92;white-space:nowrap;color:${dark ? '#fff' : C.abyss}">${s.words}</div></div></div>`);
  await pg.goto(pathToFileURL(f).href); await pg.evaluate(async () => { await document.fonts.ready; const t = document.getElementById('t'); let z = 64; while (t.offsetWidth > 412) t.style.fontSize = --z + 'px'; await Promise.all([...document.images].map(i => i.decode())); });
  await pg.screenshot({ path: path.join(W, s.id + '-page.png'), omitBackground: true }); fs.unlinkSync(f);
}
await br.close();
