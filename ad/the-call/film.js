// Spear Line: THE CALL. A pure function of time: window.seek(t) paints frame t (see lib/motion.js).
// Timing is in beats (u): 120 BPM, a beat is 0.5 s, 120 beats in all. docs/shotlist.md is the plan.
// Footage frames are graded JPEGs in assets/frames/<shot>/ (src/extract.py). draw() reads them from a
// cache; window.seek is wrapped so every frame waits until the images it needs have decoded.
import * as M from './lib/motion.js';

const { W, H, E, prog, lerp, clamp, springU, SPRING, font, layout, fitSize, text, fill, rrect, mulberry32, bump } = M;

const C = {
  abyss: '#061F30', navy: '#082F47', ocean: '#0D3F5C',
  gold: '#EB9122', gold2: '#F6AD46', gold3: '#FFD08A', chalk: '#EEF5F8', chalk2: '#C9DCE5',
};
const D = 'Display', UI = 'UI';
const CX = 540;                                   // content centre; text stays inside x 160..920
const lz = (a, b, p) => a * (b / a) ** clamp(p);  // zooms in log space
const ease = (u, a, b, f = E.inOutCubic) => f(prog(u, a, b));

// ------------------------------------------------------------------ hits (picture and sound together)
const HITS = [];
const hit = (u, label, sfx, opts) => HITS.push(opts ? [u, label, sfx, opts] : [u, label, sfx]);
// the ring: a two-note trill in the track's key (A major), every bar of the call
for (const rb of [0, 2, 4, 6, 8]) for (let i = 0; i < 6; i++)
  hit(rb + i * 0.125, `ring ${rb}`, 'blip', { pitch: i % 2 ? 'C#6' : 'E6', gain: 0.14, len: 0.07 });
hit(0, 'wordmark', 'sub', { len: 0.8, gain: 0.35 });
hit(0.25, 'number rolls', 'type', { len: 1.6, gain: 0.12 });
hit(2.1, 'underline', 'whoosh', { len: 0.35, from: 900, to: 3200, gain: 0.12 });
hit(10.5, 'slide to answer', 'whoosh', { len: 0.5, from: 400, to: 2200, gain: 0.2 });
hit(11.35, 'answered', 'click');
hit(11.6, 'the line splits the card', 'whoosh', { len: 0.4, from: 300, to: 1800, gain: 0.25 });
hit(12, 'answer: NEED', 'sub', { len: 0.9 });
for (let i = 1; i < 6; i++) hit(12 + 2 * i, `need ${i + 1}`, i % 2 ? 'whoosh' : 'click', i % 2 ? { len: 0.3, from: 2600, to: 500, gain: 0.18 } : { gain: 0.22 });
hit(24, 'ONE CALL.', 'thud', { pitch: 140, to: 50 });
hit(26, 'ONE LINE.', 'thud', { pitch: 160, to: 55 });
for (let k = 0; k < 7; k++) {
  const b = 28 + 8 * k;
  hit(b, `division 0${k + 1} whip`, 'whoosh', { len: 0.35, from: 500, to: 3000, pan: k % 2 ? -0.3 : 0.3, gain: 0.26 });
  hit(b + 0.25, `division 0${k + 1} number`, 'tick', { gain: 0.25 });
  hit(b + 4, `division 0${k + 1} line wipe`, 'whoosh', { len: 0.3, from: 2600, to: 700, gain: 0.16 });
}
hit(48 - 0.02, 'juice slows', 'swell', { len: 0.5, gain: 0.18 });
hit(72.5, 'OPENING 2027', 'pop', { pitch: 'A5', gain: 0.22 });
hit(84, 'human moment', 'whoosh', { len: 0.4, from: 500, to: 2400, gain: 0.2 });
hit(86, 'More than the next transaction.', 'tok', { pitch: 'E5', gain: 0.2 });
hit(90, 'understanding the job', 'tok', { pitch: 'A5', gain: 0.2 });
hit(96, 'riser into the drop', 'riser', { len: 2 });
hit(96, 'the drop', 'impact');
for (let i = 1; i < 8; i++) hit(96 + i, `drop shot ${i + 1}`, 'whoosh', { len: 0.25, from: i % 2 ? 3000 : 600, to: i % 2 ? 600 : 3000, gain: 0.14 });
hit(104, 'wordmark', 'impact', { gain: 0.5 });
hit(106, 'light sweep', 'bell', { pitch: 'E6', gain: 0.18 });
hit(110, 'back to the card', 'whoosh', { len: 0.45, from: 2400, to: 500, gain: 0.2 });
hit(112, 'number rolls again', 'type', { len: 1.6, gain: 0.12 });
hit(116, 'underline', 'whoosh', { len: 0.35, from: 900, to: 3200, gain: 0.14 });
hit(116.02, 'underline lands', 'bell', { pitch: 'A5', gain: 0.16 });

// ------------------------------------------------------------------ footage
let META = {};
const CACHE = new Map(), MISSING = new Set(), LIMIT = 40;
function frame(id, s) {
  const m = META[id]; if (!m) return null;
  const key = m.n === 1 ? `${id}/0001` : `${id}/${String(clamp(Math.floor(s * m.fps + 1e-6), 0, m.n - 1)).padStart(4, '0')}`;
  const im = CACHE.get(key);
  if (im) { CACHE.delete(key); CACHE.set(key, im); return im; }
  MISSING.add(key); return null;
}
async function load(key) {
  const im = new Image(); im.src = `assets/frames/${key}.jpg`;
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
// A full-frame shot: s = seconds into the shot's extracted source; z zoom, x/y offset (px), rot (rad).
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

// ------------------------------------------------------------------ transitions
// Line wipe: a gold line crosses the frame at angle a; B is revealed behind it. p 0..1.
function lineWipe(ctx, p, A, B, a = -1.1) {
  const nx = Math.cos(a), ny = Math.sin(a), R = 1150;
  const d = lerp(-R, R, p);                              // signed distance of the line from centre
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
  const e = p;
  ctx.save(); ctx.translate(-dir[0] * W * e, -dir[1] * H * e); A(); ctx.restore();
  ctx.save(); ctx.translate(dir[0] * W * (1 - e), dir[1] * H * (1 - e)); B(); ctx.restore();
}

// ------------------------------------------------------------------ type
// Per-glyph rise: each glyph springs up from below its baseline, clipped to the line.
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
// Odometer: digits reel up into place, left to right. Digits sit in equal cells so nothing shifts.
function odometer(ctx, str, x, y, size, color, u, u0, { stagger = 0.11, spin = 1.5, align = 'center', reel = 10 } = {}) {
  const f = font(size, 700, D); ctx.font = f;
  const cell = Math.max(...'0123456789'.split('').map((d) => ctx.measureText(d).width));
  const ws = [...str].map((ch) => (/\d/.test(ch) ? cell : ch === ' ' ? cell * 0.42 : ctx.measureText(ch).width));
  const total = ws.reduce((a, b) => a + b, 0);
  let xx = align === 'center' ? x - total / 2 : x;
  const LH = size * 1.05;
  ctx.save();
  ctx.beginPath(); ctx.rect(0, y - size * 0.92, W, size * 1.12); ctx.clip();
  ctx.font = f; ctx.fillStyle = color; ctx.textAlign = 'center';
  [...str].forEach((ch, i) => {
    const cx = xx + ws[i] / 2; xx += ws[i];
    const a = u0 + i * stagger;
    if (u < a) return;
    if (!/\d/.test(ch)) {
      const k = springU(u, a, SPRING.snappy);
      ctx.fillText(ch, cx, y + (1 - k) * LH);
      return;
    }
    const len = reel + 10 * (i % 2);                              // whole turns, so it lands on ch
    const p = E.outCubic(prog(u, a, a + spin));
    const pos = Number(ch) - len * (1 - p);                       // rises to the digit
    const n = Math.floor(pos), fr = pos - n;
    for (const m of [n, n + 1]) ctx.fillText(String(((m % 10) + 10) % 10), cx, y + (m - pos) * LH);
    void fr;
  });
  ctx.restore();
  return total;
}
// Wrap words to lines (each word [text, highlighted]).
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

// ------------------------------------------------------------------ the call card (beats 0..12 and 110..120)
// a generic handset symbol (24-unit path), dark on a gold disc
const PHONE = new Path2D('M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z');
function handset(ctx, x, y, r, rot) {
  if (r <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  ctx.fillStyle = C.gold; ctx.beginPath(); ctx.arc(0, 0, r, 0, M.TAU); ctx.fill();
  const s = (r * 1.05) / 24; ctx.scale(s, s); ctx.translate(-12, -12);
  ctx.fillStyle = C.abyss; ctx.fill(PHONE);
  ctx.restore();
}
function halos(ctx, x, y, r, u, beats) {
  for (const rb of beats) for (const off of [0, 0.35]) {
    const p = prog(u, rb + off, rb + off + 1.7);
    if (p <= 0 || p >= 1) continue;
    ctx.save(); ctx.globalAlpha = (1 - p) ** 1.5 * 0.7; ctx.strokeStyle = C.gold; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(x, y, r + 190 * E.outCubic(p), 0, M.TAU); ctx.stroke(); ctx.restore();
  }
}
const buzz = (u, beats) => beats.reduce((a, rb) => a + (u >= rb && u < rb + 0.9 ? Math.sin((u - rb) * 0.5 * M.TAU * 14) * 0.2 * (1 - (u - rb) / 0.9) : 0), 0);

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

function cityBg(ctx, u, soft, dark) {
  const s = u < 60 ? 0.2 + u * 0.5 : (u - 103.5) * 0.5;
  const id = u < 60 ? 'city1' : 'city2';
  const z = u < 60 ? lz(1.14, 1.04, u / 12) : lz(1.04, 1.16, (u - 104) / 16);
  shot(ctx, id, s, { z, soft });
  shade(ctx, C.abyss, dark);
}

const CARD = { x: 100, y: 560, w: 880, h: 880, r: 56 };
function card(ctx, yOff = 0, a = 1) {
  ctx.save(); ctx.globalAlpha *= a;
  ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 70; ctx.shadowOffsetY = 24;
  ctx.fillStyle = 'rgba(6,31,48,0.66)'; rrect(ctx, CARD.x, CARD.y + yOff, CARD.w, CARD.h, CARD.r); ctx.fill();
  ctx.restore();
}
function numberBlock(ctx, u, u0, yCC, yNum, sizeNum) {
  odometer(ctx, '+256', CX, yCC, 64, C.gold, u, u0, { stagger: 0.08, spin: 1.1 });
  odometer(ctx, '708 735 878', CX, yNum, sizeNum, C.chalk, u, u0 + 0.25, { stagger: 0.09, spin: 1.4 });
}
function underline(ctx, y, p, w = 640) {
  if (p <= 0) return;
  ctx.save(); ctx.fillStyle = C.gold;
  const hw = (w / 2) * p; ctx.fillRect(CX - hw, y, hw * 2, 6); ctx.restore();
}

function sceneCall(ctx, u, IMG) {
  cityBg(ctx, u, 1, 0.42);
  grad(ctx, 0, 700, 0.55, 0);
  // wordmark: revealed left to right behind the gold edge, light sweep on beat 3
  const rv = ease(u, -0.3, 0.9, E.outExpo);
  wordmark(ctx, IMG, CX, 300, 620, { reveal: rv, sweep: prog(u, 3, 4.6) });
  if (rv < 1) { const h = 620 * 724 / 2172; ctx.fillStyle = C.gold; ctx.fillRect(CX - 310 + 628 * rv - 3, 300 - h / 2 - 10, 6, h + 20); }
  const tag = 'TRADING · SUPPLY · LOGISTICS';
  rise(ctx, tag, CX, 452, 38, C.chalk2, u, 0.6, { fam: UI, w: 300, track: 38 * 0.2, align: 'center', stagger: 0.012 });
  // card
  const k = springU(u, -0.1, SPRING.gentle);
  card(ctx, (1 - k) * 260, k);
  const rings = [0, 2, 4, 6, 8];
  halos(ctx, CX, 680, 62, u, rings);
  handset(ctx, CX, 680 + (1 - k) * 260, 62 * clamp(springU(u, 0, SPRING.bouncy), 0, 2), buzz(u, rings));
  rise(ctx, 'CALL OR WHATSAPP', CX, 830, 34, C.gold2, u, 0.4, { fam: UI, w: 300, track: 34 * 0.24, align: 'center', stagger: 0.015 });
  numberBlock(ctx, u, 0.15, 920, 1050, fitSize(ctx, '708 735 878', 700, D, 760, 130));
  underline(ctx, 1090, ease(u, 2.0, 2.6, E.outExpo));
  rise(ctx, 'spearline.africa', CX, 1172, 46, C.chalk2, u, 1.2, { fam: UI, w: 300, align: 'center', stagger: 0.015 });
  // slide to answer
  const py = 1320, x0 = 160, x1 = 920, kr = 46;
  const pk = springU(u, 0.9, SPRING.gentle);
  ctx.save(); ctx.globalAlpha = pk;
  ctx.fillStyle = 'rgba(238,245,248,0.10)'; rrect(ctx, x0, py - 60, x1 - x0, 120, 60); ctx.fill();
  const slide = E.inOutCubic(prog(u, 10.5, 11.35));
  const kx = lerp(x0 + 60, x1 - 60, slide);
  ctx.fillStyle = 'rgba(235,145,34,0.85)'; rrect(ctx, x0, py - 60, kx - x0 + 60, 120, 60); ctx.fill();
  // label with a shimmer passing every two beats
  ctx.globalAlpha = pk * (1 - slide);
  text(ctx, 'slide to answer', CX + 40, py + 13, font(40, 300, UI), 'rgba(201,220,229,0.55)', 'center');
  const sh = ((u % 2) / 2) * 1.6 - 0.3;
  ctx.save(); ctx.beginPath(); ctx.rect(lerp(x0, x1, sh) - 60, py - 60, 120, 120); ctx.clip();
  text(ctx, 'slide to answer', CX + 40, py + 13, font(40, 300, UI), C.chalk, 'center'); ctx.restore();
  ctx.globalAlpha = pk;
  ctx.fillStyle = C.chalk; ctx.beginPath(); ctx.arc(kx, py, kr, 0, M.TAU); ctx.fill();
  // chevron on the knob
  ctx.strokeStyle = C.abyss; ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(kx - 8, py - 14); ctx.lineTo(kx + 8, py); ctx.lineTo(kx - 8, py + 14); ctx.stroke();
  ctx.restore();
}
// beats 11.35..12.4: the gold trail runs out to both edges, then the frame splits along it
function callSplit(ctx, u, IMG, below) {
  const py = 1320, p = E.inOutCubic(prog(u, 11.55, 12.3));
  const top = py * p * 1.02, bot = (H - py) * p * 1.05;
  below();
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, py - top); ctx.clip();
  ctx.translate(0, -top); sceneCall(ctx, u, IMG); ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.rect(0, py + bot, W, H); ctx.clip();
  ctx.translate(0, bot); sceneCall(ctx, u, IMG); ctx.restore();
  const run = E.outExpo(prog(u, 11.35, 11.7));
  ctx.fillStyle = C.gold;
  ctx.fillRect(lerp(860, 0, run), py - top - 4, lerp(60, W, run), 8);
  if (p > 0) ctx.fillRect(0, py + bot - 4, W, 8);
}

// ------------------------------------------------------------------ NEED... (beats 12..24)
const NEEDS = [
  ['n1', 'A VEHICLE?'], ['n2', 'MATERIALS?'], ['n3', 'FOOD SUPPLY?'],
  ['n4', 'CARGO MOVED?'], ['n5', 'A PROPERTY?'], ['n6', 'A WORKOUT?'],
];
function needShot(ctx, i, u) {
  const b = 12 + 2 * i, id = NEEDS[i][0];
  const p = prog(u, b - 0.6, b + 2.6);
  const still = id === 'n2';
  shot(ctx, id, (u - b + 0.5) * 0.5, { z: still ? lz(1.06, 1.22, p) : lz(1.04, 1.16, p), x: (i % 2 ? -1 : 1) * lerp(14, -14, p) });
}
function needFootage(ctx, u) {
  const i = clamp(Math.floor((u - 12) / 2), 0, 5);
  const b = 12 + 2 * i;
  // transition into shot i at beat b, from b-0.3 (push-through on odd shots, line wipe on even)
  if (i > 0 && u < b + 0.15) {
    const p = prog(u, b - 0.32, b + 0.12);
    if (i % 2) {   // push-through: the old shot races towards camera and thins out over the new one
      needShot(ctx, i, u);
      ctx.save(); ctx.globalAlpha = 1 - E.inCubic(p);
      ctx.translate(W / 2, H * 0.45); ctx.scale(lz(1, 2.4, E.inCubic(p)), lz(1, 2.4, E.inCubic(p))); ctx.translate(-W / 2, -H * 0.45);
      needShot(ctx, i - 1, u); ctx.restore();
    } else lineWipe(ctx, E.inOutCubic(p), () => needShot(ctx, i - 1, u), () => needShot(ctx, i, u), i % 4 ? -1.15 : -2.0);
  } else needShot(ctx, i, u);
}
function needText(ctx, u, out = 0) {
  grad(ctx, 880, 1920, 0, 0.78);
  ctx.save(); ctx.translate(0, -out * 1400);
  rise(ctx, 'NEED', 70, 1160, 150, C.chalk, u, 11.85, { stagger: 0.05 });
  // the word reel: each word rolls up out of the line as the next rolls in
  const f = 112;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 1190, W, 150); ctx.clip();
  NEEDS.forEach(([, w], i) => {
    const b = 12 + 2 * i, a = i === 0 ? 12.25 : b - 0.32;
    const kin = springU(u, a, SPRING.snappy);
    const kout = i < 5 ? E.inCubic(prog(u, b + 2 - 0.32, b + 2 + 0.02)) : 0;
    if (kin <= 0 || kout >= 1) return;
    const size = Math.min(f, fitSize(ctx, w, 700, D, 830, f));
    text(ctx, w, 72, 1310 + (1 - kin) * 150 - kout * 150, font(size, 700, D), C.gold2);
  });
  ctx.restore(); ctx.restore();
}

// ------------------------------------------------------------------ ONE CALL. ONE LINE. (beats 24..28)
const ROAD_X = 432;     // the median of the top-down highway in the 1080-wide frame
function topShot(ctx, u) {
  const tau = Math.max(0, (u - 24) * 0.5);
  const s = 0.15 + 0.3 * tau + 0.175 * tau * tau;        // speed ramps 30% -> 100% over the two seconds
  const z = lz(1.12, 1.2, prog(u, 23.5, 28.5));
  shot(ctx, 'top', s, { z, x: (W / 2 - ROAD_X) * z });
}
function topScene(ctx, u) {
  topShot(ctx, u);
  shade(ctx, C.abyss, 0.25);
  // the gold line, locked on the road's median
  const run = E.outExpo(prog(u, 23.7, 24.3));
  ctx.fillStyle = C.gold; ctx.fillRect(CX - 4, 0, 8, H * run);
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
  { a: 'd4a', b: 'd4b', cat: 'FITNESS & EVERYDAY WELLBEING', name: ['FITNESS,', 'HEALTH &', 'WELLNESS'], desc: 'Fitness access, personal sessions, group activity and *workplace wellbeing.*', speedB: 1.5 },
  { a: 'd5a', b: 'd5b', cat: 'PROPERTY OPPORTUNITIES', name: ['REAL ESTATE', 'SERVICES'], desc: 'Homes, business space and land, with *scope agreed* for each requirement.' },
  { a: 'd6a', b: 'd6b', cat: 'PLACES & EXPERIENCES', name: ['LEISURE,', 'ENTERTAINMENT', '& HOSPITALITY'], desc: 'Hospitality ideas taking shape around the *Spear Line Bar.*', badge: 'OPENING 2027' },
  { a: 'd7a', b: 'd7b', cat: 'ECONOMY & EVERYDAY MONEY', name: ['MACRO &', 'MICRO FINANCE'], desc: 'Finance enquiries and loan applications, *on clear terms.*' },
];
// source time for the B shot of division 03: it slows to 30% for one beat (beats 5..6 of the division)
function slowS(x) {   // x = beats since the B shot started; returns seconds of source
  const v = (q) => 1 - 0.7 * clamp((q - 0.75) / 0.25) * (1 - clamp((q - 1.75) / 0.25));
  let s = 0; const n = 24, step = Math.max(0, x + 0.5) / n;
  for (let i = 0; i < n; i++) s += v(-0.5 + (i + 0.5) * step) * step;
  return s * 0.5;
}
function divA(ctx, k, u) {
  const d = DIVS[k], b0 = 28 + 8 * k;
  const p = prog(u, b0 - 0.5, b0 + 4.5);
  const focus = 1 - E.outCubic(prog(u, b0 + 0.1, b0 + 1.3));        // rack focus into the shot
  shot(ctx, d.a, (u - b0 + 0.5) * 0.5, { z: lz(1.14, 1.04, p), soft: focus * 0.9 });
}
function divB(ctx, k, u) {
  const d = DIVS[k], b = 28 + 8 * k + 4;
  const p = prog(u, b - 0.5, b + 4.5);
  const isStill = d.b.match(/d[1567]b/) || d.b === 'd4a';
  const s = k === 2 ? slowS(u - b) : (u - b + 0.5) * 0.5 * (d.speedB || 1);
  shot(ctx, d.b, s, { z: isStill ? lz(1.04, 1.2, p) : lz(1.03, 1.12, p), y: isStill ? lerp(20, -20, p) : 0 });
}
function divFootage(ctx, u) {
  const k = clamp(Math.floor((u - 28) / 8), 0, 6), b0 = 28 + 8 * k, x = u - b0;
  const dirs = [[1, 0], [-1, 0], [0, 1], [1, 0], [-1, 0], [0, -1], [1, 0]];
  if (x < 0.15) {   // whip in from the previous division (or from the road)
    const p = E.inOutCubic(prog(u, b0 - 0.3, b0 + 0.12));
    whip(ctx, p, k ? () => divB(ctx, k - 1, u) : () => topShot(ctx, u), () => divA(ctx, k, u), dirs[k]);
  } else if (x > 3.68 && x < 4.15) {
    lineWipe(ctx, E.inOutCubic(prog(u, b0 + 3.68, b0 + 4.12)), () => divA(ctx, k, u), () => divB(ctx, k, u), k % 2 ? -1.0 : -2.1);
  } else if (x < 4) divA(ctx, k, u); else divB(ctx, k, u);
}
function divText(ctx, u) {
  const k = clamp(Math.floor((u - 28) / 8), 0, 6), b0 = 28 + 8 * k, d = DIVS[k];
  grad(ctx, 0, 560, 0.6, 0); grad(ctx, 860, 1920, 0, 0.82);
  // route bar: seven stops, the gold run reaches this division's stop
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
  // the division number: tens digit stays, the units digit reels from the last division to this one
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
  // A: category + name.   B: description.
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
function humanShot(ctx, u) {
  // the clip's own camera tilts from his face down to the phone in his hands: slow on the face,
  // then it accelerates with the riser so the phone lands just before the drop
  const s = u < 92 ? 0.4 * (u - 83.5) : 3.4 + 3.0 * E.inQuad(prog(u, 92, 95.8));
  shot(ctx, 'hu', s, { z: lz(1.04, 1.12, prog(u, 83.5, 92)) * lz(1, 1.18, E.inCubic(prog(u, 92, 96))) });
}
function humanText(ctx, u) {
  grad(ctx, 900, 1920, 0, 0.8);
  const ex = 93.4;
  rise(ctx, 'MORE THAN THE', 70, 1110, 96, C.chalk, u, 86, { stagger: 0.02, exit: ex });
  rise(ctx, 'NEXT TRANSACTION.', 70, 1210, 96, C.chalk, u, 86.3, { stagger: 0.02, exit: ex + 0.05, colorAt: (j, ch) => (ch === '.' ? C.gold : C.chalk) });
  rise(ctx, "It's understanding the", 74, 1320, 52, C.chalk2, u, 90, { fam: UI, w: 300, stagger: 0.012, exit: ex + 0.1 });
  rise(ctx, 'job behind it.', 74, 1390, 52, C.gold2, u, 90.3, { fam: UI, w: 300, stagger: 0.012, exit: ex + 0.15 });
}

// ------------------------------------------------------------------ the drop (beats 96..104)
const DROP = [['m0', 1.5], ['m1', 1], ['m2', 1], ['m3', 1], ['m4', 1.5], ['m5', 1], ['m6', 1], ['m7', 1.5]];
function dropShot(ctx, i, u) {
  const b = 96 + i, [id, sp] = DROP[i];
  shot(ctx, id, (u - b + 0.4) * 0.5 * sp, { z: lz(1.22, 1.06, E.outCubic(prog(u, b, b + 1))), x: id === 'm1' ? 50 : 0 });
}
function dropScene(ctx, u, t) {
  const i = clamp(Math.floor(u - 96), 0, 7), b = 96 + i;
  const dirs = [[1, 0], [0, -1], [-1, 0], [0, 1], [1, 0], [0, -1], [-1, 0]];
  if (i < 7 && u > b + 0.72) {
    whip(ctx, E.inOutCubic(prog(u, b + 0.72, b + 1.12)), () => dropShot(ctx, i, u), () => dropShot(ctx, i + 1, u), dirs[i]);
  } else if (i > 0 && u < b + 0.12) {
    whip(ctx, E.inOutCubic(prog(u, b - 0.28, b + 0.12)), () => dropShot(ctx, i - 1, u), () => dropShot(ctx, i, u), dirs[i - 1]);
  } else dropShot(ctx, i, u);
  // the line runs through the whole drop
  const grow = E.outExpo(prog(u, 96, 96.4));
  ctx.fillStyle = C.gold; ctx.fillRect(CX - 4, H / 2 - (H / 2) * grow, 8, H * grow);
  // the one full flash of the film, on the drop
  const fl = 1 - prog(u, 96, 96.3);
  if (fl > 0 && u >= 96) shade(ctx, '#FFF4E0', 0.5 * fl * fl);
  void t;
}

// ------------------------------------------------------------------ wordmark (104..110) and the call again (110..120)
function markScene(ctx, u, IMG) {
  const m = E.inOutCubic(prog(u, 109.5, 110.5));        // match move back into the card
  cityBg(ctx, u, m, lerp(0.5, 0.42, m));
  grad(ctx, 0, 700, 0.55 * m, 0);
  // the line from the drop turns horizontal and the wordmark rises out of it
  const ly = lerp(1000, 300 + 120, m);
  const lw = E.outExpo(prog(u, 104, 104.6)) * 820 * (1 - m);
  ctx.fillStyle = C.gold; ctx.fillRect(CX - lw / 2, ly - 4, lw, 8);
  const r = E.outExpo(prog(u, 104.15, 105.1));
  const w = lerp(800, 620, m), cy = lerp(840, 300, m);
  const h = w * 724 / 2172;
  ctx.save(); if (m <= 0) { ctx.beginPath(); ctx.rect(0, 0, W, 996); ctx.clip(); }
  ctx.translate(0, (1 - r) * (h + 60) * (1 - m));
  wordmark(ctx, IMG, CX, cy, w, { sweep: prog(u, 106, 107.4) });
  ctx.restore();
  rise(ctx, 'ONE LINE.', CX, 1150, 92, C.chalk, u, 106.4, { align: 'center', stagger: 0.03, exit: 109.3 });
  rise(ctx, 'MORE POSSIBILITIES.', CX, 1250, 74, C.gold2, u, 106.8, { align: 'center', stagger: 0.02, exit: 109.35 });
  if (u >= 109.6) endCard(ctx, u, IMG, m);
}
function endCard(ctx, u, IMG, m) {
  const k = springU(u, 109.8, SPRING.gentle);
  card(ctx, (1 - k) * 400, clamp(k));
  const hsz = fitSize(ctx, 'TELL US WHAT YOU NEED.', 700, D, 800, 70);
  rise(ctx, 'TELL US WHAT YOU NEED.', CX, 490, hsz, C.chalk, u, 110.2, { align: 'center', stagger: 0.015 });
  halos(ctx, CX, 680, 54, u, [111.8, 113.8]);
  handset(ctx, CX, 680 + (1 - k) * 400, 54 * clamp(springU(u, 110.4, SPRING.bouncy), 0, 2), buzz(u, [111.8]));
  rise(ctx, 'CALL OR WHATSAPP', CX, 810, 34, C.gold2, u, 111.2, { fam: UI, w: 300, track: 34 * 0.24, align: 'center', stagger: 0.015 });
  numberBlock(ctx, u, 112, 900, 1030, fitSize(ctx, '708 735 878', 700, D, 760, 130));
  underline(ctx, 1070, ease(u, 116, 116.6, E.outExpo));
  rise(ctx, '+211 920 998 562', CX, 1160, 46, C.chalk2, u, 113.6, { fam: UI, w: 400, align: 'center', stagger: 0.012 });
  rise(ctx, 'enquiries@spearline.africa', CX, 1235, 44, C.chalk, u, 114, { fam: UI, w: 300, align: 'center', stagger: 0.01 });
  rise(ctx, 'spearline.africa', CX, 1360, 76, C.gold, u, 114.5, { align: 'center', stagger: 0.025 });
  const fp = clamp(springU(u, 116.5, SPRING.gentle));
  ctx.save(); ctx.globalAlpha = 0.85 * fp;
  text(ctx, 'Illustrative footage. Enquiry-led: scope, pricing and arrangements', CX, 1740, font(25, 400, UI), C.chalk2, 'center');
  text(ctx, 'are confirmed in writing. Spear Line Global Limited.', CX, 1774, font(25, 400, UI), C.chalk2, 'center');
  ctx.restore();
  void m; void IMG;
}

// ------------------------------------------------------------------ the film
function draw(ctx, u, t, IMG) {
  if (u < 11.35) sceneCall(ctx, u, IMG);
  else if (u < 12.35) callSplit(ctx, u, IMG, () => { needFootage(ctx, u); needText(ctx, u); });
  else if (u < 23.7) { needFootage(ctx, u); needText(ctx, u); }
  else if (u < 24.3) {          // the gold line drops down the median and the road wipes in behind it
    const p = E.inOutCubic(prog(u, 23.7, 24.15));
    needFootage(ctx, u); needText(ctx, u, E.inCubic(prog(u, 23.7, 24.0)));
    ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, H * p); ctx.clip(); topScene(ctx, u); ctx.restore();
  } else if (u < 27.7) topScene(ctx, u);
  else if (u < 83.7) { divFootage(ctx, u); divText(ctx, u); }
  else if (u < 84.15) {
    whip(ctx, E.inOutCubic(prog(u, 83.7, 84.12)), () => divB(ctx, 6, u), () => humanShot(ctx, u), [0, -1]);
    divText(ctx, u);
  } else if (u < 96) { humanShot(ctx, u); humanText(ctx, u); }
  else if (u < 104) dropScene(ctx, u, t);
  else markScene(ctx, u, IMG);
}

// grain and a soft vignette, after the motion-blur accumulation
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
// sub-frame samples: more where things move fast (whips, wipes, the drop), fewer on held cards
function samples(t) {
  const u = t * 2;
  const fast = [11.35, 12.35, 23.7, 24.3, 95.8, 104.2, 109.5, 110.6];
  for (let i = 0; i < fast.length; i += 2) if (u >= fast[i] && u < fast[i + 1]) return 8;
  if (u >= 27.6 && u < 84.2) { const x = (u - 28) % 8 + 0.0; return x > 7.6 || x < 0.25 || (x > 3.6 && x < 4.2) ? 8 : 3; }
  if (u >= 12 && u < 24) { const x = (u - 12) % 2; return x > 1.6 || x < 0.2 ? 8 : 3; }
  return 3;
}

META = await fetch('assets/frames/meta.json').then((r) => r.json());
await M.film({ draw, init, post, samples, shutter: 0.5, hits: HITS, fonts: ['700 100px Display', '300 40px UI', '400 40px UI'], images: { mark: '../img/logo-wordmark-gold.png' } });
const seek0 = window.seek;
window.seek = async (t) => {
  for (let k = 0; k < 6; k++) {
    MISSING.clear(); seek0(t);
    if (!MISSING.size) return;
    await Promise.all([...MISSING].map(load));
  }
};
window.filmReady = true;
await window.seek(0);
