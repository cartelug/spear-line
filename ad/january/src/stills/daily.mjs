// 31 daily posts (1080x1350) and 31 daily statuses (1080x1920), drawn from plan.json and art.json.
//   node daily.mjs <pictures> <work> <out-dir> [post|status|both|layers] [day day …]     layers: the status taken apart for the daily films
// The gold line is the edge between picture and words. It enters and leaves at the same height on every piece; in the
// middle it leaves the edge and follows something real in the picture, behind the people. The bead sits at the day's place in the month.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
import { chromium } from 'playwright';
import { C, TEL, FINE, WEB, wordmark, smooth, BASE } from '../../../print/src/kit.mjs';
const here = path.dirname(fileURLToPath(import.meta.url)), read = p => JSON.parse(fs.readFileSync(path.join(here, p), 'utf8'));
const PLAN = read('../../plan.json'), ART = read('art.json');
export const TONES = {
  navy:  { bg: C.navy,  head: '#fff',  num: C.gold2, day: C.gold,  soft: C.chalk2, wm: 'gold' },
  ocean: { bg: C.ocean, head: '#fff',  num: C.gold3, day: C.gold2, soft: C.chalk2, wm: 'white' },
  paper: { bg: C.paper, head: C.navy,  num: C.navy,  day: C.gold,  soft: C.ink2,   wm: 'black' },
  sand:  { bg: C.sand,  head: C.navy,  num: C.navy,  day: '#D27C12', soft: C.ink2, wm: 'black' },
  gold:  { bg: C.gold,  head: C.abyss, num: C.abyss, day: C.abyss, soft: C.abyss,  wm: 'black' },
};
export const FMT = { post: { W: 1080, H: 1350, y0: 868, strip: 316 }, status: { W: 1080, H: 1920, y0: 790, base: 1700 }, poster: { W: 1080, H: 1527, y0: 985, strip: 316 } };
export const size = f => { const b = Buffer.alloc(24), h = fs.openSync(f, 'r'); fs.readSync(h, b, 0, 24, 0); fs.closeSync(h); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

// Where everything sits: the picture's window, the whole picture's place, and the gold line in pixels.
export function layout(d, a, kind, asp) {
  const F = FMT[kind], tall = kind !== 'status' && a.side, S = F.strip;
  const win = kind === 'status' ? [0, F.y0, F.W, F.H - F.y0] : tall ? [a.side === 'r' ? S : 0, 0, F.W - S, F.y0] : [0, 0, F.W, F.y0];
  const [cx, cy, z] = a[kind] || a.post, [x, y, w, h] = win, iw = Math.max(w, h * asp) * z, ih = iw / asp;
  const ix = clamp(x + w / 2 - cx / 100 * iw, x + w - iw, x), iy = clamp(y + h / 2 - cy / 100 * ih, y + h - ih, y);
  const px = p => [ix + p[0] / 100 * iw, iy + p[1] / 100 * ih, ...p.slice(2)];
  const pts = (a[kind + 'Path'] || (kind === 'poster' && a.postPath) || a.path).map(px).filter(p => p[0] > x + 14 && p[0] < x + w - 14 && p[1] > y - 4 && p[1] < y + h + 4), y0 = F.base || F.y0;
  const base = { ...F, win, img: [ix, iy, iw, ih], bead: 64 + (d.day - 1) / 30 * (F.W - 128), tall, x0: x, px };
  if (!pts.length) return { ...base, line: `M-40 ${y0}H${F.W + 40}` };
  const A = pts[0], B = pts[pts.length - 1], near = (p, s) => Math.max(26, Math.min(150, Math.abs(p[1] - y0) * .55)) * s;
  const left = Math.max(A[0] - near(A, 1), tall && a.side === 'r' ? x - 6 : -30), right = Math.min(B[0] + near(B, 1), tall && a.side === 'l' ? x + w + 6 : F.W + 30);
  const lead = left > 0 ? [[-40, y0], [left - 40, y0], [left, y0]] : [[-40, y0]], tail = right < F.W ? [[right, y0], [right + 40, y0], [F.W + 40, y0]] : [[F.W + 40, y0]];
  return { ...base, line: smooth([...lead, ...pts, ...tail]) };
}
// Two short sentences stand on two lines; anything else is balanced by the browser.
export const lines = t => { const s = t.split(/(?<=[.?!]) /); return s.length === 2 && Math.max(...s.map(x => x.length)) <= 25 ? s.map(x => `<span style="white-space:nowrap">${x}</span>`).join('<br>') : t; };
// A second stroke that leaves the line and runs away to the horizon, thinner with distance.
const branch = (p, L) => { const w = p.map((q, i) => 13 - 10 * i / (p.length - 1)), l = p.map((q, i) => [q[0] - w[i], q[1]]), r = p.map((q, i) => [q[0] + w[i], q[1]]).reverse(); return `<g clip-path="url(#c)"><path d="${smooth(l)}L${smooth(r).slice(1)}Z" fill="${C.gold}"/></g>`; };
const num = `<span class="num" data-fit>${TEL.replaceAll(' ', '&nbsp;')}</span>`;
export function html(d, a, kind, pic, cut) {
  const T = TONES[a.tone], [pw, ph] = size(pic), L = layout(d, a, kind, pw / ph), [wx, wy, ww, wh] = L.win, [ix, iy, iw, ih] = L.img, src = pathToFileURL(pic).href;
  const st = kind === 'status', month = new Date(d.date + 'T12:00Z').toLocaleDateString('en-GB', { month: 'long', timeZone: 'UTC' });
  const img = `<img src="${src}" style="position:absolute;left:${ix - wx}px;top:${iy - wy}px;width:${iw}px;height:${ih}px">`;
  const holes = (a[kind + 'Behind'] || a.behind || []).map(([p, q]) => [L.px([p, 0])[0] - wx, L.px([q, 0])[0] - wx]);
  const clipd = holes.map(([p, q]) => `M${p} -10H${q}V${wh + 10}H${p}Z`).join('');
  const over = holes.length && cut ? `<div class="abs cut" data-clip="${clipd}" style="left:${wx}px;top:${wy}px;width:${ww}px;height:${wh}px;overflow:hidden;clip-path:path('${clipd}')">
    <img src="${pathToFileURL(cut).href}" style="position:absolute;left:${ix - wx}px;top:${iy - wy}px;width:${iw}px;height:${ih}px"></div>` : '';
  const foot = (y, w) => d.foot ? `<div class="abs" style="left:60px;top:${y}px;width:${w}px;font-size:42px;line-height:1.2;font-weight:500;color:${T.head}">${d.foot}</div>` : '';
  const words = st ? `
   <div class="abs mark" style="left:60px;top:200px;width:330px">${wordmark(T.wm)}</div>
   <div class="abs date" style="right:160px;top:206px;text-align:right"><b>${d.weekday}</b><br>${d.day} ${month}</div>
   <div class="abs head" style="left:60px;top:318px;width:860px;height:${d.foot ? 128 : 216}px" data-max="104"><p>${lines(d.headline)}</p></div>${foot(456, 860)}
   <div class="abs" style="left:60px;top:556px;width:860px;color:${T.num}">${num}</div>
   <div class="abs row" style="left:60px;top:664px;width:860px"><b>Call or WhatsApp</b><span>${WEB}</span></div>
   <div class="abs fine" style="left:60px;top:724px;width:860px">${FINE}</div>` : `
   ${L.tall ? `<div class="abs strip" style="left:${a.side === 'r' ? 0 : L.W - L.strip}px;top:0;width:${L.strip}px;height:${L.y0}px">
     <div class="abs" style="left:44px;top:52px;width:236px">${wordmark(T.wm)}</div>
     <div class="abs label" style="left:44px;top:128px;width:236px">${d.label}</div>
     <div class="abs cal" style="left:40px;bottom:58px;width:250px"><i>${d.weekday}</i><b>${d.day}</b><i>${month}</i></div></div>`
   : `<div class="abs" style="left:0;top:0;width:100%;height:330px;background:linear-gradient(${C.abyss}cc,${C.abyss}70 45%,${C.abyss}00)"></div>
     <div class="abs" style="left:60px;top:52px;width:310px">${wordmark('white')}</div>
     <div class="abs date" style="right:60px;top:48px;text-align:right;color:#fff"><b>${d.weekday}</b><br>${d.day} ${month}</div>`}
   <div class="abs head" style="left:60px;top:${L.y0 + 46}px;width:960px;height:${d.foot ? 108 : 182}px" data-max="96"><p>${lines(d.headline)}</p></div>${foot(L.y0 + 164, 960)}
   <div class="abs" style="left:60px;top:${L.y0 + 244}px;width:960px;color:${T.num}">${num}</div>
   <div class="abs row" style="left:60px;top:${L.y0 + 360}px;width:960px"><b>Call or WhatsApp</b><span>${WEB}</span></div>
   <div class="abs fine" style="left:60px;top:${L.y0 + 424}px;width:960px">${FINE}</div>`;
  return `<!doctype html><meta charset="utf8"><style>${BASE}
  body{width:${L.W}px;height:${L.H}px;background:${T.bg};position:relative;overflow:hidden}
  .head{font-family:Work;font-weight:750;letter-spacing:-.024em;line-height:1.0;color:${T.head};text-wrap:balance;display:flex;align-items:center}
  .row{display:flex;justify-content:space-between;font-size:38px;line-height:1.2;color:${T.head}}.row b{font-weight:600}.row span{font-weight:500}
  .fine{font-size:20px;line-height:1.25;color:${T.soft};opacity:.92}
  .date{font-size:34px;line-height:1.16;color:${T.head};font-weight:400}.date b{font-weight:600}
  .label{font-size:27px;line-height:1.22;color:${T.soft};font-weight:500}
  .cal i{display:block;font:500 36px/1.1 Mukta;color:${T.head}}.cal b{display:block;font:750 206px/.84 Work;letter-spacing:-.05em;color:${T.day};margin:12px 0 22px -10px;font-feature-settings:"lnum" 1}
  </style><body>
  <div class="abs pic" style="left:${wx}px;top:${wy}px;width:${ww}px;height:${wh}px;overflow:hidden">${img}</div>
  <svg class="abs" style="left:0;top:0" width="${L.W}" height="${L.H}"><defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="${L.W}" y2="0"><stop offset="0" stop-color="${C.gold2}"/><stop offset=".45" stop-color="${C.gold}"/><stop offset="1" stop-color="${C.gold2}"/></linearGradient>
   <filter id="s" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="7"/></filter><clipPath id="c"><rect x="${wx}" y="${wy}" width="${ww}" height="${wh}"/></clipPath></defs>
   ${a.fill && !st ? `<path d="${L.line}L${L.W + 40} ${L.y0 + 90}L-40 ${L.y0 + 90}Z" fill="${T.bg}"/>` : ''}${a.branch ? branch((a[kind + 'Branch'] || a.branch).map(L.px), L) : ''}
   <g clip-path="url(#c)"><path d="${L.line}" fill="none" stroke="${C.abyss}" stroke-opacity=".5" stroke-width="13" transform="translate(0 6)" filter="url(#s)"/></g>
   <path id="l" d="${L.line}" fill="none" stroke="${a.tone === 'gold' ? C.gold3 : 'url(#g)'}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/></svg>
  ${over}
  <svg class="abs" style="left:0;top:0" width="${L.W}" height="${L.H}"><g id="bead" data-x="${L.bead}"><circle r="27" fill="${C.abyss}" opacity=".28" cy="5"/><circle r="25" fill="${a.tone === 'gold' ? C.abyss : C.gold}"/><circle r="25" fill="none" stroke="${a.tone === 'gold' ? C.gold3 : '#fff'}" stroke-width="6"/></g></svg>
  ${words}</body>`;
}
export const READY = () => {
  for (const el of document.querySelectorAll('[data-fit]')) { const w = el.parentElement.clientWidth; el.style.display = 'inline-block'; el.style.fontSize = '100px'; el.style.fontSize = 100 * w / el.offsetWidth + 'px'; }
  const out = [];
  for (const el of document.querySelectorAll('.head')) {
    const p = el.firstElementChild; let f = +el.dataset.max; const lines = () => Math.round(p.offsetHeight / f);
    for (;; f -= 1) { el.style.fontSize = f + 'px'; if (p.offsetHeight <= el.clientHeight && p.scrollWidth <= el.clientWidth) break; }
    out.push(f);
  }
  const l = document.getElementById('l'), b = document.getElementById('bead'), n = l.getTotalLength(), x = +b.dataset.x; let hit = null, near = 1e9;
  // the bead must sit where the line can be seen: not where it runs behind a person
  const c = document.querySelector('.cut img'); let hidden = () => false;
  if (c) { const box = document.querySelector('.cut'), W = document.body.clientWidth, H = document.body.clientHeight, g = new OffscreenCanvas(W, H).getContext('2d', { willReadFrequently: true }), r = c.getBoundingClientRect(), o = box.getBoundingClientRect(), p = new Path2D(box.dataset.clip); g.translate(o.x, o.y); g.clip(p); g.translate(-o.x, -o.y); g.drawImage(c, r.x, r.y, r.width, r.height); const px = g.getImageData(0, 0, W, H).data; hidden = q => { const X = Math.round(q.x), Y = Math.round(q.y); return X >= 0 && Y >= 0 && X < W && Y < H && px[(Y * W + X) * 4 + 3] > 90; }; }
  for (let s = 0; s <= n; s += 2) { const q = l.getPointAtLength(s), d = Math.abs(q.x - x); if (q.x < 40 || q.x > document.body.clientWidth - 40 || d >= near) continue; if ([-8, 0, 8].some(e => hidden(l.getPointAtLength(s + e)))) continue; near = d; hit = q; }
  b.setAttribute('transform', `translate(${hit.x} ${hit.y})`); out.push([Math.round(hit.x), Math.round(hit.y)]);
  return out;
};
// For the daily films: the panel without its headline and logo, the headline alone, and every place in numbers.
async function takeApart(pg, d, a, pic, out) {
  const [pw, ph] = size(pic), L = layout(d, a, 'status', pw / ph);
  const geo = await pg.evaluate(() => {
    const l = document.getElementById('l'), n = l.getTotalLength(), line = []; for (let s = 0; s <= n; s += 4) { const q = l.getPointAtLength(s); line.push([+q.x.toFixed(1), +q.y.toFixed(1)]); }
    const b = document.getElementById('bead').getAttribute('transform').match(/[-\d.]+/g).map(Number), words = [], w = document.createTreeWalker(document.querySelector('.head'), NodeFilter.SHOW_TEXT);
    while (w.nextNode()) for (const m of w.currentNode.data.matchAll(/\S+/g)) { const r = document.createRange(); r.setStart(w.currentNode, m.index); r.setEnd(w.currentNode, m.index + m[0].length); const q = r.getBoundingClientRect(); words.push([q.x, q.y, q.width, q.height].map(v => +v.toFixed(1))); }
    for (const e of document.querySelectorAll('.pic,svg:not(.wm svg),.mark')) if (!e.closest('.wm')) e.style.display = 'none'; document.querySelector('.head').style.visibility = 'hidden'; return { line, bead: b, words };
  });
  await pg.screenshot({ path: out + '-panel.png', clip: { x: 0, y: 0, width: 1080, height: L.y0 } });
  await pg.evaluate(() => { document.body.style.background = 'transparent'; for (const e of document.body.children) if (!e.classList.contains('head')) e.style.visibility = 'hidden'; document.querySelector('.head').style.visibility = 'visible'; });
  await pg.screenshot({ path: out + '-head.png', omitBackground: true, clip: { x: 0, y: 300, width: 1080, height: 250 } });
  fs.writeFileSync(out + '.json', JSON.stringify({ day: d.day, shot: d.shot, y0: L.y0, img: L.img, head: [0, 300, 1080, 250], tone: a.tone, bg: TONES[a.tone].bg, wm: TONES[a.tone].wm, behind: a.statusBehind || a.behind || [], branch: (a.statusBranch || a.branch || []).map(L.px), ...geo }));
}
if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  const [, , PICS, WORK, OUT, what = 'both', ...days] = process.argv, layers = what === 'layers', kinds = what === 'both' ? ['post', 'status'] : layers ? ['status'] : [what];
  const br = await chromium.launch({ args: ['--allow-file-access-from-files'] }), pg = await br.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: layers ? 2 : 1 }); fs.mkdirSync(OUT, { recursive: true });
  for (const d of PLAN.days) {
    if (days.length && !days.includes(String(d.day))) continue;
    const a = { ...ART[d.day] }, up = path.join(WORK, 'up', d.shot + '.png'), pic = [up, path.join(WORK, 'fixed', d.shot + '.png'), path.join(PICS, d.shot + '.png')].find(fs.existsSync), cut = path.join(WORK, 'cut', d.shot + '.webp');
    for (const k of kinds) {
      const f = path.join(OUT, `${k}-${String(d.day).padStart(2, '0')}.html`); fs.writeFileSync(f, html(d, a, k, pic, fs.existsSync(cut) ? cut : null));
      await pg.setViewportSize({ width: 1080, height: FMT[k].H }); await pg.goto(pathToFileURL(f).href); await pg.evaluate(() => document.fonts.ready); const r = await pg.evaluate(READY);
      if (layers) { await takeApart(pg, d, a, pic, path.join(OUT, String(d.day).padStart(2, '0'))); fs.unlinkSync(f); console.log('layers', d.day); continue; }
      await pg.screenshot({ path: f.replace('.html', '.jpg'), type: 'jpeg', quality: 93 }); fs.unlinkSync(f); console.log(k, d.day, JSON.stringify(r));
    }
  }
  await br.close();
}
