// Spear Line: NAME IT. A pure function of time: window.seek(t) paints frame t (see lib/motion.js).
// Timing is in beats (u): 120 BPM, a beat is 0.5 s, 120 beats in all. docs/shotlist.md is the plan.
// A man on the phone names what he needs, and the country moves behind him. Footage is graded frames in
// assets/frames/<shot>/ (src/build.py): living stills made from the site's photographs, a keyed caller (RGBA WebP)
// and one Mixkit clip. window.seek is wrapped so every frame waits until the images it needs have decoded.
import * as M from './lib/motion.js';

const { W, H, E, prog, lerp, clamp, springU, SPRING, font, layout, fitSize, text, fill, rrect, mulberry32 } = M;

const C = {
  abyss: '#061F30', navy: '#082F47', ocean: '#0D3F5C',
  gold: '#EB9122', gold2: '#F6AD46', gold3: '#FFD08A', chalk: '#EEF5F8', chalk2: '#C9DCE5',
};
const D = 'Display', UI = 'UI';
const CX = 540;
const lz = (a, b, p) => a * (b / a) ** clamp(p);  // zooms in log space
const ease = (u, a, b, f = E.inOutCubic) => f(prog(u, a, b));

// ------------------------------------------------------------------ hits (picture and sound together)
const HITS = [];
const hit = (u, label, sfx, opts) => HITS.push(opts ? [u, label, sfx, opts] : [u, label, sfx]);
hit(0, 'the line connects', 'blip', { pitch: 'E6', gain: 0.12, len: 0.07 });
hit(0.12, 'the line connects', 'blip', { pitch: 'A6', gain: 0.12, len: 0.09 });
hit(0, 'wordmark', 'sub', { len: 0.8, gain: 0.35 });
hit(0.3, 'sheet rule', 'whoosh', { len: 0.35, from: 700, to: 2600, gain: 0.1 });
hit(0.4, 'number rolls', 'type', { len: 1.6, gain: 0.12 });
hit(2.2, 'underline', 'whoosh', { len: 0.35, from: 900, to: 3200, gain: 0.12 });
hit(11.5, 'number tucks up', 'whoosh', { len: 0.4, from: 2400, to: 600, gain: 0.16 });
hit(11.85, 'NAME IT.', 'sub', { len: 0.9 });
for (let i = 1; i < 6; i++) hit(12 + 2 * i, `need ${i + 1}`, i % 2 ? 'whoosh' : 'click', i % 2 ? { len: 0.3, from: 2600, to: 500, gain: 0.18 } : { gain: 0.22 });
hit(23.7, 'the line drops', 'whoosh', { len: 0.4, from: 3000, to: 400, gain: 0.2 });
hit(24, 'ONE CALL.', 'thud', { pitch: 140, to: 50 });
hit(26, 'ONE LINE.', 'thud', { pitch: 160, to: 55 });
for (let k = 0; k < 7; k++) {
  const b = 28 + 8 * k;
  hit(b, `division 0${k + 1} whip`, 'whoosh', { len: 0.35, from: 500, to: 3000, pan: k % 2 ? -0.3 : 0.3, gain: 0.26 });
  hit(b + 0.25, `division 0${k + 1} number`, 'tick', { gain: 0.25 });
  hit(b + 4, `division 0${k + 1} line wipe`, 'whoosh', { len: 0.3, from: 2600, to: 700, gain: 0.16 });
}
hit(72.5, 'OPENING 2027', 'pop', { pitch: 'A5', gain: 0.22 });
hit(84, 'human moment', 'whoosh', { len: 0.4, from: 500, to: 2400, gain: 0.2 });
hit(86, 'More than the next transaction.', 'tok', { pitch: 'E5', gain: 0.2 });
hit(90, 'line wipe to the market', 'whoosh', { len: 0.3, from: 2600, to: 700, gain: 0.14 });
hit(90.4, 'understanding the job', 'tok', { pitch: 'A5', gain: 0.2 });
hit(96, 'riser into the drop', 'riser', { len: 2 });
hit(96, 'the drop', 'impact');
for (let i = 1; i < 8; i++) hit(96 + i, `drop shot ${i + 1}`, 'whoosh', { len: 0.25, from: i % 2 ? 3000 : 600, to: i % 2 ? 600 : 3000, gain: 0.14 });
hit(104, 'wordmark', 'impact', { gain: 0.5 });
hit(106, 'light sweep', 'bell', { pitch: 'E6', gain: 0.18 });
hit(109.5, 'back to the caller', 'whoosh', { len: 0.45, from: 2400, to: 500, gain: 0.2 });
hit(112, 'number rolls again', 'type', { len: 1.6, gain: 0.12 });
hit(116, 'underline', 'whoosh', { len: 0.35, from: 900, to: 3200, gain: 0.14 });
hit(116.02, 'underline lands', 'bell', { pitch: 'A5', gain: 0.16 });

// ------------------------------------------------------------------ footage
let META = {};
const CACHE = new Map(), MISSING = new Set(), LIMIT = 64;
function frame(id, s) {
  const m = META[id]; if (!m) return null;
  const key = `${id}/${String(clamp(Math.floor(s * m.fps + 1e-6), 0, m.n - 1)).padStart(4, '0')}`;
  const im = CACHE.get(key);
  if (im) { CACHE.delete(key); CACHE.set(key, im); return im; }
  MISSING.add(key); return null;
}
async function load(key) {
  const im = new Image(); im.src = `assets/frames/${key}.${META[key.split('/')[0]].ext || 'jpg'}`;
  await im.decode(); CACHE.set(key, im);
  while (CACHE.size > LIMIT) CACHE.delete(CACHE.keys().next().value);
}
// soft focus by down- and up-sampling (cheap, and it doesn't vary with the motion-blur samples)
const SOFT = new Map();
function softOf(im) {
  let c = SOFT.get(im); if (c) return c;
  const a = document.createElement('canvas'); a.width = 68; a.height = 120;
  const x = a.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, 68, 120);
  const b = document.createElement('canvas'); b.width = 270; b.height = 480;
  const y = b.getContext('2d'); y.imageSmoothingQuality = 'high'; y.filter = 'blur(2px)'; y.drawImage(a, 0, 0, 270, 480);
  SOFT.set(im, b); if (SOFT.size > 12) SOFT.delete(SOFT.keys().next().value);
  return b;
}
// A full-frame shot: s = seconds into the shot's frames; z zoom, x/y offset (px), rot (rad).
function shot(ctx, id, s, o = {}) {
  const im = frame(id, s);
  ctx.save();
  if (o.alpha != null) ctx.globalAlpha *= o.alpha;
  const z = o.z ?? 1;
  ctx.translate(W / 2 + (o.x || 0), H / 2 + (o.y || 0));
  if (o.rot) ctx.rotate(o.rot);
  ctx.scale(z, z);
  if (!im) { ctx.fillStyle = C.navy; ctx.fillRect(-W / 2, -H / 2, W, H); }
  else {
    const soft = o.soft || 0;
    if (soft < 1) ctx.drawImage(im, -W / 2, -H / 2, W, H);
    if (soft > 0) { ctx.globalAlpha *= soft >= 1 ? 1 : soft; ctx.drawImage(softOf(im), -W / 2, -H / 2, W, H); }
  }
  ctx.restore();
}
function shade(ctx, color, a) { ctx.save(); ctx.globalAlpha = a; fill(ctx, color); ctx.restore(); }
function grad(ctx, y0, y1, a0, a1, color = '6,31,48') {
  const g = ctx.createLinearGradient(0, y0, 0, y1);
  g.addColorStop(0, `rgba(${color},${a0})`); g.addColorStop(1, `rgba(${color},${a1})`);
  ctx.fillStyle = g; ctx.fillRect(0, Math.min(y0, y1), W, Math.abs(y1 - y0));
}

// The caller: keyed frames (1500 x 1080, centred on him). sc scales him about the crop's centre-top;
// x is where the crop's centre lands, y where its top edge lands.
function caller(ctx, s, { sc = 0.85, x = 560, y = 440, alpha = 1 } = {}) {
  const im = frame('caller', s); if (!im) return;
  const m = META.caller;
  ctx.save(); ctx.globalAlpha *= alpha;
  ctx.drawImage(im, x - (m.w / 2) * sc, y, m.w * sc, m.h * sc);
  ctx.restore();
}

// ------------------------------------------------------------------ transitions
// Line wipe: a gold line crosses the frame at angle a; B is revealed behind it. p 0..1.
function lineWipe(ctx, p, A, B, a = -1.1) {
  const nx = Math.cos(a), ny = Math.sin(a), R = 1150;
  const d = lerp(-R, R, p);
  const px = W / 2 + nx * d, py = H / 2 + ny * d, tx = -ny * 2000, ty = nx * 2000;
  A();
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(px + tx, py + ty); ctx.lineTo(px - tx, py - ty);
  ctx.lineTo(px - tx - nx * 3000, py - ty - ny * 3000); ctx.lineTo(px + tx - nx * 3000, py + ty - ny * 3000);
  ctx.closePath(); ctx.clip();
  B();
  ctx.restore();
  if (p > 0 && p < 1) {
    ctx.save(); ctx.strokeStyle = C.gold; ctx.lineWidth = 7; ctx.beginPath();
    ctx.moveTo(px + tx, py + ty); ctx.lineTo(px - tx, py - ty); ctx.stroke();
    ctx.strokeStyle = C.gold3; ctx.lineWidth = 2; ctx.stroke(); ctx.restore();
  }
}
// Whip: a fast pan with both shots on screen. dir: [1,0] = new shot enters from the right.
function whip(ctx, p, A, B, dir = [1, 0]) {
  ctx.save(); ctx.translate(-dir[0] * W * p, -dir[1] * H * p); A(); ctx.restore();
  ctx.save(); ctx.translate(dir[0] * W * (1 - p), dir[1] * H * (1 - p)); B(); ctx.restore();
}

// ------------------------------------------------------------------ type
function rise(ctx, str, x, y, size, color, u, u0, { fam = D, w = 700, track = 0, stagger = 0.022, align = 'left', exit = null, clipPad = 0.3, colorAt = null } = {}) {
  const f = font(size, w, fam), L = layout(ctx, str, f, track);
  const x0 = align === 'center' ? x - L.width / 2 : align === 'right' ? x - L.width : x;
  ctx.save();
  ctx.beginPath(); ctx.rect(0, y - size * 1.05, W, size * (1.05 + clipPad)); ctx.clip();
  L.glyphs.forEach((g, j) => {
    const k = springU(u, u0 + j * stagger, SPRING.snappy);
    if (k <= 0) return;
    let dy = (1 - k) * size * 1.1;
    if (exit != null) dy -= E.inCubic(prog(u, exit + j * stagger * 0.5, exit + 0.45 + j * stagger * 0.5)) * size * 1.2;
    M.glyph(ctx, g.ch, x0 + g.cx, y + dy, f, colorAt ? colorAt(j, g.ch) : color);
  });
  ctx.restore();
  return L.width;
}
// Odometer: digits reel up into place, left to right, in equal cells so nothing shifts. Whole turns, so each
// reel lands on its digit. u0 = Infinity draws the landed number.
function odometer(ctx, str, x, y, size, color, u, u0, { stagger = 0.11, spin = 1.5, align = 'center', reel = 10, clip = true } = {}) {
  const f = font(size, 700, D); ctx.font = f;
  const cell = Math.max(...'0123456789'.split('').map((d) => ctx.measureText(d).width));
  const ws = [...str].map((ch) => (/\d/.test(ch) ? cell : ch === ' ' ? cell * 0.42 : ctx.measureText(ch).width));
  const total = ws.reduce((a, b) => a + b, 0);
  let xx = align === 'center' ? x - total / 2 : x;
  const LH = size * 1.05;
  ctx.save();
  if (clip) { ctx.beginPath(); ctx.rect(0, y - size * 0.92, W, size * 1.12); ctx.clip(); }
  ctx.font = f; ctx.fillStyle = color; ctx.textAlign = 'center';
  [...str].forEach((ch, i) => {
    const cx = xx + ws[i] / 2; xx += ws[i];
    if (u0 === Infinity) { ctx.fillText(ch, cx, y); return; }
    const a = u0 + i * stagger;
    if (u < a) return;
    if (!/\d/.test(ch)) { ctx.fillText(ch, cx, y + (1 - springU(u, a, SPRING.snappy)) * LH); return; }
    const len = reel + 10 * (i % 2);
    const pos = Number(ch) - len * (1 - E.outCubic(prog(u, a, a + spin)));
    const n = Math.floor(pos);
    for (const m of [n, n + 1]) ctx.fillText(String(((m % 10) + 10) % 10), cx, y + (m - pos) * LH);
  });
  ctx.restore();
  return total;
}
function odoWidth(ctx, str, size) {
  ctx.font = font(size, 700, D);
  const cell = Math.max(...'0123456789'.split('').map((d) => ctx.measureText(d).width));
  return [...str].reduce((a, ch) => a + (/\d/.test(ch) ? cell : ch === ' ' ? cell * 0.42 : ctx.measureText(ch).width), 0);
}
function wrap(ctx, words, f, maxW) {
  ctx.font = f; const sp = ctx.measureText(' ').width;
  const lines = [[]]; let w = 0;
  for (const wd of words) {
    const ww = ctx.measureText(wd[0]).width;
    if (w + ww > maxW && lines[lines.length - 1].length) { lines.push([]); w = 0; }
    lines[lines.length - 1].push({ t: wd[0], hl: wd[1], x: w, w: ww }); w += ww + sp;
  }
  return lines;
}
function words(str) {   // "plain *highlighted words*"
  const out = []; let hl = false;
  for (const part of str.split('*')) { for (const w of part.split(' ').filter(Boolean)) out.push([w, hl]); hl = !hl; }
  return out;
}

// ------------------------------------------------------------------ brand pieces
function wordmark(ctx, IMG, cx, cy, w, { reveal = 1, sweep = -1, alpha = 1 } = {}) {
  const im = IMG.mark; if (!im) return;
  const h = w * im.height / im.width;
  ctx.save(); ctx.globalAlpha *= alpha;
  ctx.beginPath(); ctx.rect(cx - w / 2 - 4, cy - h / 2 - 4, (w + 8) * reveal, h + 8); ctx.clip();
  ctx.drawImage(im, cx - w / 2, cy - h / 2, w, h);
  if (sweep > -0.5 && sweep < 1.5) {          // a light sweep across the letters only
    const sc = SWEEP; const g = sc.getContext('2d');
    g.clearRect(0, 0, sc.width, sc.height); g.globalCompositeOperation = 'source-over';
    g.drawImage(im, 0, 0, sc.width, sc.height); g.globalCompositeOperation = 'source-in';
    const bx = lerp(-0.4, 1.4, sweep) * sc.width;
    const gr = g.createLinearGradient(bx - 140, 0, bx + 140, sc.height * 0.3);
    gr.addColorStop(0, 'rgba(255,240,210,0)'); gr.addColorStop(0.5, 'rgba(255,244,222,0.95)'); gr.addColorStop(1, 'rgba(255,240,210,0)');
    g.fillStyle = gr; g.fillRect(0, 0, sc.width, sc.height);
    ctx.drawImage(sc, cx - w / 2, cy - h / 2, w, h);
  }
  ctx.restore();
  return h;
}
let SWEEP = null;
// The sheet: a navy panel from `top` to the bottom of the frame with the gold rule along its edge.
// It hides the bottom of the caller's frame, and holds the number.
function sheet(ctx, top, rule = 1) {
  grad(ctx, top - 120, top, 0, 0.35);
  const g = ctx.createLinearGradient(0, top, 0, H);
  g.addColorStop(0, C.navy); g.addColorStop(1, C.abyss);
  ctx.fillStyle = g; ctx.fillRect(0, top, W, H - top + 2);
  if (rule > 0) { ctx.fillStyle = C.gold; ctx.fillRect(0, top - 3, W * rule, 6); }
}
function underline(ctx, y, p, w = 640) {
  if (p <= 0) return;
  ctx.save(); ctx.fillStyle = C.gold;
  const hw = (w / 2) * p; ctx.fillRect(CX - hw, y, hw * 2, 6); ctx.restore();
}
function topBrand(ctx, IMG, u, { y = 300, w = 560, sweepAt = 3, tag = 'TRADING · SUPPLY · LOGISTICS', tagAt = 0.6, tagExit = null, dark = 0.6 } = {}) {
  grad(ctx, 0, 700, dark, 0);
  const rv = ease(u, -0.3, 0.9, E.outExpo);
  wordmark(ctx, IMG, CX, y, w, { reveal: rv, sweep: prog(u, sweepAt, sweepAt + 1.6) });
  if (rv < 1) { const h = w * 724 / 2172; ctx.fillStyle = C.gold; ctx.fillRect(CX - w / 2 + (w + 8) * rv - 3, y - h / 2 - 10, 6, h + 20); }
  rise(ctx, tag, CX, y + 152, 36, C.chalk2, u, tagAt, { fam: UI, w: 300, track: 36 * 0.2, align: 'center', stagger: 0.012, exit: tagExit });
}

// ------------------------------------------------------------------ the caller (beats 0..24)
const SHEET0 = 1180;                // the sheet's top edge while he's on screen
const NEEDS = [
  ['n1', 'A VEHICLE.'], ['n2', 'MATERIALS.'], ['n3', 'FOOD SUPPLY.'],
  ['n4', 'CARGO MOVED.'], ['n5', 'A PROPERTY.'], ['n6', 'A WORKOUT.'],
];
function needShot(ctx, i, u) {
  const b = 12 + 2 * i, id = NEEDS[i][0];
  shot(ctx, id, (u - b + 0.5) * 0.5, { z: lz(1.0, 1.05, prog(u, b - 0.5, b + 2.5)) });
}
function callerBg(ctx, u) {
  if (u < 12) { shot(ctx, 'city', (u + 0.5) * 0.5); shade(ctx, C.abyss, 0.12); return; }
  const i = clamp(Math.floor((u - 12) / 2), 0, 5), b = 12 + 2 * i;
  if (u < b + 0.12) {                 // into each need: a whip on odd needs, a gold line wipe behind him on even
    const p = E.inOutCubic(prog(u, b - 0.32, b + 0.12));
    const A = i ? () => needShot(ctx, i - 1, u) : () => { shot(ctx, 'city', (u + 0.5) * 0.5); shade(ctx, C.abyss, 0.12); };
    if (i % 2) whip(ctx, p, A, () => needShot(ctx, i, u), i % 4 === 1 ? [1, 0] : [-1, 0]);
    else lineWipe(ctx, p, A, () => needShot(ctx, i, u), i % 4 ? -1.15 : -2.0);
  } else needShot(ctx, i, u);
}
function callerOn(ctx, u) {
  // a slow push towards his face over the whole 12 s, anchored at his eyes
  const z = lz(1, 1.06, prog(u, 0, 24)), ay = 800;
  caller(ctx, u * 0.5, { sc: 0.85 * z, x: 560, y: ay - (ay - 440) * z });
}
// the number: big in the sheet for the first six seconds, then it tucks up into one small line and stays
function numberIn(ctx, u, top) {
  const tuck = E.inOutCubic(prog(u, 11.4, 12.1));
  const bigCC = 64, bigN = fitSize(ctx, '708 735 878', 700, D, 760, 128), small = 40;
  if (tuck <= 0) {
    odometer(ctx, '+256', CX, top + 145, bigCC, C.gold, u, 0.3, { stagger: 0.08, spin: 1.1 });
    odometer(ctx, '708 735 878', CX, top + 272, bigN, C.chalk, u, 0.55, { stagger: 0.09, spin: 1.4 });
    return;
  }
  // tucked: "+256 708 735 878" on one line at top + 62
  const wc = odoWidth(ctx, '+256 ', small), wn = odoWidth(ctx, '708 735 878', small), x0 = CX - (wc + wn) / 2;
  const sCC = lerp(bigCC, small, tuck), sN = lerp(bigN, small, tuck);
  odometer(ctx, '+256', lerp(CX, x0 + odoWidth(ctx, '+256', small) / 2, tuck), lerp(top + 145, top + 62, tuck), sCC, C.gold, u, Infinity, { clip: false });
  odometer(ctx, '708 735 878', lerp(CX, x0 + wc + wn / 2, tuck), lerp(top + 272, top + 62, tuck), sN, lerp(0, 1, tuck) > 0.5 ? C.chalk2 : C.chalk, u, Infinity, { clip: false });
}
function callerSheet(ctx, u) {
  const k = springU(u, -0.6, SPRING.gentle);
  const top = lerp(H + 40, SHEET0, k);
  sheet(ctx, top, E.outExpo(prog(u, -0.3, 0.7)));
  rise(ctx, 'CALL OR WHATSAPP', CX, top + 70, 32, C.gold2, u, 0.2, { fam: UI, w: 300, track: 32 * 0.24, align: 'center', stagger: 0.015, exit: 11.3 });
  numberIn(ctx, u, top);
  underline(ctx, top + 298, ease(u, 2.2, 2.8, E.outExpo) * (1 - ease(u, 11.3, 11.8, E.inCubic)));
  // NAME IT. and the word reel
  rise(ctx, 'NAME IT.', CX, top + 190, 112, C.chalk, u, 11.85, { align: 'center', stagger: 0.04, colorAt: (j, ch) => (ch === '.' ? C.gold : C.chalk) });
  rise(ctx, 'spearline.africa', CX, top + 372, 40, C.chalk2, u, 0.9, { fam: UI, w: 300, align: 'center', stagger: 0.012 });
  const f = 96;
  ctx.save(); ctx.beginPath(); ctx.rect(0, top + 210, W, 104); ctx.clip();
  NEEDS.forEach(([, w], i) => {
    const b = 12 + 2 * i, a = i === 0 ? 12.35 : b - 0.32;
    const kin = springU(u, a, SPRING.snappy);
    const kout = i < 5 ? E.inCubic(prog(u, b + 2 - 0.32, b + 2 + 0.02)) : 0;
    if (kin <= 0 || kout >= 1) return;
    const size = Math.min(f, fitSize(ctx, w, 700, D, 900, f));
    text(ctx, w, CX, top + 292 + (1 - kin) * 104 - kout * 104, font(size, 700, D), C.gold2, 'center');
  });
  ctx.restore();
}
function callerScene(ctx, u, IMG) {
  callerBg(ctx, u);
  callerOn(ctx, u);
  // over the bright daylight scenes behind him the wordmark needs a deeper shade at the top
  topBrand(ctx, IMG, u, { tagExit: 11.3, dark: lerp(0.6, 0.85, ease(u, 11.6, 12.2)) });
  callerSheet(ctx, u);
}

// ------------------------------------------------------------------ ONE CALL. ONE LINE. (beats 24..28)
const ROAD_X = 540;     // the road's centre line in the frame
function topShot(ctx, u) {
  shot(ctx, 'road', (u - 24 + 0.5) * 0.5, { z: lz(1.0, 1.04, prog(u, 23.5, 28.5)) });
}
function topScene(ctx, u) {
  topShot(ctx, u);
  shade(ctx, C.abyss, 0.22);
  const run = E.outExpo(prog(u, 23.7, 24.3));
  ctx.fillStyle = C.gold; ctx.fillRect(ROAD_X - 4, 0, 8, H * run);
  ctx.save(); ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 30;
  rise(ctx, 'ONE', CX - 30, 760, 170, C.chalk, u, 24, { align: 'right', stagger: 0.04, exit: 27.2 });
  rise(ctx, 'CALL.', CX + 34, 760, 170, C.chalk, u, 24.25, { stagger: 0.04, exit: 27.25 });
  rise(ctx, 'ONE', CX - 30, 1300, 170, C.chalk, u, 26, { align: 'right', stagger: 0.04, exit: 27.3 });
  rise(ctx, 'LINE.', CX + 34, 1300, 170, C.gold2, u, 26.25, { stagger: 0.04, exit: 27.35 });
  ctx.restore();
}

// ------------------------------------------------------------------ the seven divisions (beats 28..84)
const DIVS = [
  { a: 'd1a', b: 'd1b', cat: 'CONSTRUCTION & SOURCING', name: ['BUILDING', 'MATERIALS &', 'EQUIPMENT'], desc: 'Building materials, tools and equipment, through a considered *sourcing conversation.*' },
  { a: 'd2a', b: 'd2b', cat: 'VEHICLES & MOBILITY', name: ['MOTORS &', 'AUTOMOTIVE'], desc: 'Vehicle trading and sourcing, shaped around your *model, destination and budget.*' },
  { a: 'd3a', b: 'd3b', cat: 'BUSINESS SUPPLY', name: ['FOOD &', 'BEVERAGES'], desc: 'Product lists, quantities, packaging and *delivery requirements.*' },
  { a: 'd4a', b: 'd4b', cat: 'FITNESS & EVERYDAY WELLBEING', name: ['FITNESS,', 'HEALTH &', 'WELLNESS'], desc: 'Fitness access, personal sessions, group activity and *workplace wellbeing.*' },
  { a: 'd5a', b: 'd5b', cat: 'PROPERTY OPPORTUNITIES', name: ['REAL ESTATE', 'SERVICES'], desc: 'Homes, business space and land, with *scope agreed* for each requirement.' },
  { a: 'd6a', b: 'd6b', cat: 'PLACES & EXPERIENCES', name: ['LEISURE,', 'ENTERTAINMENT', '& HOSPITALITY'], desc: 'Hospitality ideas taking shape around the *Spear Line Bar.*', badge: 'OPENING 2027' },
  { a: 'd7a', b: 'd7b', cat: 'ECONOMY & EVERYDAY MONEY', name: ['MACRO &', 'MICRO FINANCE'], desc: 'Finance enquiries and loan applications, *on clear terms.*' },
];
function divA(ctx, k, u) {
  const d = DIVS[k], b0 = 28 + 8 * k;
  const p = prog(u, b0 - 0.5, b0 + 4.5);
  const focus = 1 - E.outCubic(prog(u, b0 + 0.1, b0 + 1.3));        // rack focus into the shot
  shot(ctx, d.a, (u - b0 + 0.5) * 0.5, { z: lz(1.08, 1.02, p), soft: focus * 0.9 });
}
function divB(ctx, k, u) {
  const d = DIVS[k], b = 28 + 8 * k + 4;
  shot(ctx, d.b, (u - b + 0.5) * 0.5, { z: lz(1.02, 1.08, prog(u, b - 0.5, b + 4.5)) });
}
function divFootage(ctx, u) {
  const k = clamp(Math.floor((u - 28) / 8), 0, 6), b0 = 28 + 8 * k, x = u - b0;
  const dirs = [[1, 0], [-1, 0], [0, 1], [1, 0], [-1, 0], [0, -1], [1, 0]];
  if (x < 0.15) {
    const p = E.inOutCubic(prog(u, b0 - 0.3, b0 + 0.12));
    const road = () => { topShot(ctx, u); shade(ctx, C.abyss, 0.22); ctx.fillStyle = C.gold; ctx.fillRect(ROAD_X - 4, 0, 8, H); };
    whip(ctx, p, k ? () => divB(ctx, k - 1, u) : road, () => divA(ctx, k, u), dirs[k]);
  } else if (x > 3.68 && x < 4.15) {
    lineWipe(ctx, E.inOutCubic(prog(u, b0 + 3.68, b0 + 4.12)), () => divA(ctx, k, u), () => divB(ctx, k, u), k % 2 ? -1.0 : -2.1);
  } else if (x < 4) divA(ctx, k, u); else divB(ctx, k, u);
}
function divText(ctx, u) {
  const k = clamp(Math.floor((u - 28) / 8), 0, 6), b0 = 28 + 8 * k, d = DIVS[k];
  grad(ctx, 0, 560, 0.6, 0); grad(ctx, 860, 1920, 0, 0.82);
  const bx0 = 74, bx1 = 900, by = 236;
  const appear = ease(u, 27.8, 28.6, E.outExpo), leave = ease(u, 83.6, 84.2, E.inCubic);
  ctx.save(); ctx.globalAlpha = 1 - leave;
  ctx.fillStyle = 'rgba(201,220,229,0.35)'; ctx.fillRect(bx0, by - 1.5, (bx1 - bx0) * appear, 3);
  let reach = 0;
  for (let j = 0; j < 7; j++) reach += springU(u, 28 + 8 * j - 0.1, SPRING.gentle);
  const rx = bx0 + (bx1 - bx0) * clamp((reach - 1) / 6, 0, 1) * appear;
  ctx.fillStyle = C.gold; ctx.fillRect(bx0, by - 3, rx - bx0, 6);
  for (let j = 0; j < 7; j++) {
    const sx = bx0 + ((bx1 - bx0) * j) / 6;
    if (sx > bx0 + (bx1 - bx0) * appear) continue;
    const on = sx <= rx + 0.5;
    ctx.fillStyle = on ? C.gold : C.chalk2; ctx.beginPath(); ctx.arc(sx, by, on ? 9 : 6, 0, M.TAU); ctx.fill();
  }
  ctx.restore();
  ctx.save(); ctx.globalAlpha = 1 - leave;
  const f = font(250, 700, D); ctx.font = f;
  const cell = Math.max(...'0123456789'.split('').map((c) => ctx.measureText(c).width));
  const ny = 530, nx = 70;
  ctx.beginPath(); ctx.rect(0, ny - 230, W, 290); ctx.clip();
  ctx.fillStyle = C.gold; ctx.textAlign = 'center';
  const e0 = springU(u, 27.9, SPRING.snappy);
  ctx.fillText('0', nx + cell / 2, ny + (1 - e0) * 270);
  let pos = 0; for (let j = 0; j < 7; j++) pos += springU(u, 28 + 8 * j - 0.1 + 0.15, SPRING.snappy);
  for (const m of [Math.floor(pos), Math.floor(pos) + 1]) if (m >= 1 && m <= 7) ctx.fillText(String(m), nx + cell * 1.5, ny + (m - pos) * 262);
  ctx.restore();
  text(ctx, '/ 07', nx + cell * 2 + 22, ny, font(44, 300, UI), `rgba(201,220,229,${0.9 * (1 - leave) * appear})`);
  const n = d.name.length, nameBase = 1370 - (n - 1) * 104;
  rise(ctx, d.cat, 74, nameBase - 120, 32, C.gold2, u, b0 + 0.3, { fam: UI, w: 300, track: 32 * 0.22, stagger: 0.008, exit: b0 + 3.6 });
  d.name.forEach((ln, i) => rise(ctx, ln, 70, nameBase + i * 104, 108, C.chalk, u, b0 + 0.45 + i * 0.12, { stagger: 0.02, exit: b0 + 3.62 + i * 0.04 }));
  const fd = font(48, 300, UI), lines = wrap(ctx, words(d.desc), fd, 800);
  const dy0 = 1400 - (lines.length - 1) * 60;
  lines.forEach((ln, li) => {
    ctx.save(); ctx.beginPath(); ctx.rect(0, dy0 + li * 60 - 50, W, 66); ctx.clip();
    ln.forEach((w, wi) => {
      const a = b0 + 4.2 + li * 0.18 + wi * 0.04;
      const kk = springU(u, a, SPRING.snappy), out = E.inCubic(prog(u, b0 + 7.6, b0 + 7.95));
      if (kk <= 0) return;
      text(ctx, w.t, 74 + w.x, dy0 + li * 60 + (1 - kk) * 60 - out * 60, fd, w.hl ? C.gold2 : C.chalk);
    });
    ctx.restore();
  });
  if (d.badge) {
    const kb = springU(u, b0 + 4.5, SPRING.bouncy), out = E.inCubic(prog(u, b0 + 7.6, b0 + 7.9));
    if (kb > 0) {
      ctx.save(); ctx.translate(74, dy0 - 140); ctx.scale(kb * (1 - out), kb * (1 - out));
      const fb = font(34, 700, D); ctx.font = fb; ctx.letterSpacing = '3px'; const bw = ctx.measureText(d.badge).width + 56;
      ctx.fillStyle = C.gold; rrect(ctx, 0, 0, bw, 64, 32); ctx.fill();
      ctx.fillStyle = C.abyss; ctx.fillText(d.badge, 28, 45); ctx.letterSpacing = '0px';
      ctx.restore();
    }
  }
}

// ------------------------------------------------------------------ human moment (beats 84..96)
function hu1(ctx, u) { shot(ctx, 'hu1', (u - 84 + 0.5) * 0.5, { z: lz(1.04, 1.12, prog(u, 83.5, 90.5)) }); }
function hu2(ctx, u) {
  // a slow push on her laugh, then it accelerates with the riser into the drop
  shot(ctx, 'hu2', (u - 90 + 0.5) * 0.5, { z: lz(1.0, 1.05, prog(u, 89.7, 93)) * lz(1, 1.2, E.inCubic(prog(u, 92.5, 96))) });
}
function humanShot(ctx, u) {
  if (u < 89.68) hu1(ctx, u);
  else if (u < 90.12) lineWipe(ctx, E.inOutCubic(prog(u, 89.68, 90.12)), () => hu1(ctx, u), () => hu2(ctx, u), -2.0);
  else hu2(ctx, u);
}
function humanText(ctx, u) {
  grad(ctx, 1000, 1920, 0, 0.85);
  rise(ctx, 'MORE THAN THE', 70, 1350, 96, C.chalk, u, 86, { stagger: 0.02, exit: 89.2 });
  rise(ctx, 'NEXT TRANSACTION.', 70, 1450, 96, C.chalk, u, 86.3, { stagger: 0.02, exit: 89.25, colorAt: (j, ch) => (ch === '.' ? C.gold : C.chalk) });
  rise(ctx, "It's understanding the", 74, 1370, 68, C.chalk, u, 90.4, { fam: UI, w: 400, stagger: 0.012, exit: 94.6 });
  rise(ctx, 'job behind it.', 74, 1456, 68, C.gold2, u, 90.7, { fam: UI, w: 400, stagger: 0.012, exit: 94.65 });
}

// ------------------------------------------------------------------ the drop (beats 96..104)
const DROP = ['m1', 'm0', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7'];     // the brightest shot lands on the drop
function dropShot(ctx, i, u) {
  const b = 96 + i;
  shot(ctx, DROP[i], (u - b + 0.4) * 0.5, { z: lz(1.22, 1.06, E.outCubic(prog(u, b, b + 1))) });
}
function dropScene(ctx, u) {
  const i = clamp(Math.floor(u - 96), 0, 7), b = 96 + i;
  const dirs = [[1, 0], [0, -1], [-1, 0], [0, 1], [1, 0], [0, -1], [-1, 0]];
  if (i < 7 && u > b + 0.72) {
    whip(ctx, E.inOutCubic(prog(u, b + 0.72, b + 1.12)), () => dropShot(ctx, i, u), () => dropShot(ctx, i + 1, u), dirs[i]);
  } else if (i > 0 && u < b + 0.12) {
    whip(ctx, E.inOutCubic(prog(u, b - 0.28, b + 0.12)), () => dropShot(ctx, i - 1, u), () => dropShot(ctx, i, u), dirs[i - 1]);
  } else dropShot(ctx, i, u);
  const grow = E.outExpo(prog(u, 96, 96.4));
  ctx.fillStyle = C.gold; ctx.fillRect(CX - 4, H / 2 - (H / 2) * grow, 8, H * grow);
  const fl = 1 - prog(u, 96, 96.3);              // the one full flash of the film, on the drop
  if (fl > 0 && u >= 96) shade(ctx, '#FFF4E0', 0.5 * fl * fl);
}

// ------------------------------------------------------------------ the wordmark (104..110) and the caller again (110..120)
const SHEET1 = 1000;
function riverBase(ctx, u) {
  shot(ctx, 'river', (u - 104 + 0.5) * 0.5, { z: lz(1.0, 1.05, prog(u, 104, 110)) });
  shade(ctx, C.abyss, 0.32);
}
function endBase(ctx, u) {
  shot(ctx, 'city2', (u - 109.4 + 0.5) * 0.5); shade(ctx, C.abyss, 0.12);
  caller(ctx, 4.0 + (u - 109.4) * 0.5, { sc: 0.8, x: 500, y: 400 });
  grad(ctx, 0, 560, 0.6, 0);
  sheet(ctx, SHEET1, E.outExpo(prog(u, 109.9, 110.8)));
}
function endSheet(ctx, u) {
  const T = SHEET1;
  rise(ctx, 'spearline.africa', CX, 412, 44, C.gold, u, 114.4, { align: 'center', stagger: 0.025 });
  const hsz = fitSize(ctx, 'TELL US WHAT YOU NEED.', 700, D, 860, 62);
  rise(ctx, 'TELL US WHAT YOU NEED.', CX, T + 78, hsz, C.chalk, u, 110.3, { align: 'center', stagger: 0.015 });
  rise(ctx, 'CALL OR WHATSAPP', CX, T + 132, 34, C.gold2, u, 111.2, { fam: UI, w: 300, track: 34 * 0.22, align: 'center', stagger: 0.015 });
  odometer(ctx, '+256', CX, T + 196, 54, C.gold, u, 112, { stagger: 0.08, spin: 1.1 });
  odometer(ctx, '708 735 878', CX, T + 310, fitSize(ctx, '708 735 878', 700, D, 740, 118), C.chalk, u, 112.25, { stagger: 0.09, spin: 1.4 });
  underline(ctx, T + 334, ease(u, 116, 116.6, E.outExpo));
  rise(ctx, '+211 920 998 562', CX, T + 398, 42, C.chalk, u, 113.6, { fam: UI, w: 400, align: 'center', stagger: 0.01 });
  rise(ctx, 'enquiries@spearline.africa', CX, T + 452, 42, C.chalk2, u, 114.0, { fam: UI, w: 300, align: 'center', stagger: 0.008 });
  const fp = clamp(springU(u, 116.5, SPRING.gentle));
  ctx.save(); ctx.globalAlpha = 0.85 * fp;
  text(ctx, 'Illustrative footage. Enquiry-led: scope, pricing and arrangements', CX, 1740, font(25, 400, UI), C.chalk2, 'center');
  text(ctx, 'are confirmed in writing. Spear Line Global Limited.', CX, 1774, font(25, 400, UI), C.chalk2, 'center');
  ctx.restore();
}
function endScene(ctx, u, IMG) {
  // the river gives way to the city on a gold line wipe; the wordmark glides from centre frame to the top
  const p = E.inOutCubic(prog(u, 109.4, 109.95));
  if (u < 109.4) riverBase(ctx, u);
  else if (p < 1) lineWipe(ctx, p, () => riverBase(ctx, u), () => endBase(ctx, u), -2.0);
  else endBase(ctx, u);
  const m = E.inOutCubic(prog(u, 109.3, 110.3));
  const ly = 1000, lw = E.outExpo(prog(u, 104, 104.6)) * 820 * (1 - E.inCubic(prog(u, 108.9, 109.4)));
  ctx.fillStyle = C.gold; ctx.fillRect(CX - lw / 2, ly - 4, lw, 8);
  const r = E.outExpo(prog(u, 104.15, 105.1));
  const w = lerp(800, 520, m), cy = lerp(840, 262, m), h = w * 724 / 2172;
  ctx.save(); if (m <= 0) { ctx.beginPath(); ctx.rect(0, 0, W, 996); ctx.clip(); }
  ctx.translate(0, (1 - r) * (h + 60) * (1 - m));
  wordmark(ctx, IMG, CX, cy, w, { sweep: prog(u, 106, 107.4) });
  ctx.restore();
  rise(ctx, 'ONE LINE.', CX, 1150, 92, C.chalk, u, 106.4, { align: 'center', stagger: 0.03, exit: 109.0 });
  rise(ctx, 'MORE POSSIBILITIES.', CX, 1250, 74, C.gold2, u, 106.8, { align: 'center', stagger: 0.02, exit: 109.05 });
  if (u >= 110.2) endSheet(ctx, u);
}

// ------------------------------------------------------------------ the film
function draw(ctx, u, t, IMG) {
  if (u < 23.7) callerScene(ctx, u, IMG);
  else if (u < 24.3) {          // the gold line drops down the road's centre and the road wipes in behind it
    const p = E.inOutCubic(prog(u, 23.7, 24.15));
    callerScene(ctx, u, IMG);
    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, H * p); ctx.clip(); topScene(ctx, u); ctx.restore();
  } else if (u < 27.7) topScene(ctx, u);
  else if (u < 83.7) { divFootage(ctx, u); divText(ctx, u); }
  else if (u < 84.15) {
    whip(ctx, E.inOutCubic(prog(u, 83.7, 84.12)), () => divB(ctx, 6, u), () => humanShot(ctx, u), [0, -1]);
    divText(ctx, u);
  } else if (u < 96) { humanShot(ctx, u); humanText(ctx, u); }
  else if (u < 104) dropScene(ctx, u);
  else endScene(ctx, u, IMG);
  void t;
}

let GRAIN = [], VIG = null;
function post(ctx, u, t) {
  ctx.drawImage(VIG, 0, 0);
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = 0.07;
  ctx.drawImage(GRAIN[Math.floor(t * 24) % GRAIN.length], 0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
}
function init() {
  for (let g = 0; g < 4; g++) {
    const c = document.createElement('canvas'); c.width = 540; c.height = 960;
    const x = c.getContext('2d'), d = x.createImageData(540, 960), r = mulberry32(17 + g * 101);
    for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (r() - 0.5) * 200; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
    x.putImageData(d, 0, 0); GRAIN.push(c);
  }
  VIG = document.createElement('canvas'); VIG.width = W; VIG.height = H;
  const v = VIG.getContext('2d'), g = v.createRadialGradient(W / 2, H * 0.48, H * 0.3, W / 2, H * 0.5, H * 0.75);
  g.addColorStop(0, 'rgba(3,15,24,0)'); g.addColorStop(1, 'rgba(3,15,24,0.45)');
  v.fillStyle = g; v.fillRect(0, 0, W, H);
  SWEEP = document.createElement('canvas'); SWEEP.width = 1086; SWEEP.height = 362;
}
// sub-frame samples: more where things move fast (whips, wipes, the drop), fewer on held frames
function samples(t) {
  const u = t * 2;
  const fast = [11.4, 12.4, 23.6, 24.4, 89.6, 90.2, 95.8, 104.2, 109.3, 110.4];
  for (let i = 0; i < fast.length; i += 2) if (u >= fast[i] && u < fast[i + 1]) return 8;
  if (u >= 27.6 && u < 84.2) { const x = (u - 28) % 8; return x > 7.6 || x < 0.25 || (x > 3.6 && x < 4.2) ? 8 : 3; }
  if (u >= 12 && u < 24) { const x = (u - 12) % 2; return x > 1.6 || x < 0.2 ? 8 : 3; }
  return 3;
}

META = await fetch('assets/frames/meta.json').then((r) => r.json());
await M.film({ draw, init, post, samples, shutter: 0.5, hits: HITS, fonts: ['700 100px Display', '300 40px UI', '400 40px UI'], images: { mark: '../img/logo-wordmark-gold.png' } });
const seek0 = window.seek;
window.seek = async (t) => {
  for (let k = 0; k < 8; k++) {
    MISSING.clear(); seek0(t);
    if (!MISSING.size) return;
    await Promise.all([...MISSING].map(load));
  }
};
window.filmReady = true;
await window.seek(0);
