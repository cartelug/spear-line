// Shared parts: units, the gold line, type fitting, contact details, QR codes.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import qrcode from 'qrcode-generator';

export const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const SITE = path.join(ROOT, '..', '..', 'assets');
export const url = p => pathToFileURL(path.join(ROOT, p)).href;   // also right on Windows
const svgFile = name => fs.readFileSync(path.join(SITE, name), 'utf8').replace(/<\?xml[^>]*>\s*/, '').replace(/<title>.*?<\/title>/s, '');

export const C = { abyss: '#061F30', navy: '#082F47', ocean: '#0D3F5C', gold: '#EB9122', gold2: '#F6AD46', gold3: '#FFD08A', chalk: '#EEF5F8', chalk2: '#C9DCE5', paper: '#FBF8F2', sand: '#F0E7D8', ink: '#162C39', ink2: '#4B6270' };
export const TEL = '+256 708 735 878', TEL2 = '+211 920 998 562', MAIL = 'enquiries@spearline.africa', WEB = 'spearline.africa';
export const FINE = 'Illustrative image. Scope, pricing and arrangements are confirmed in writing. Spear Line Global Limited.';

// The approved wordmark artwork, inlined so it stays sharp at any size. Geometry is never changed.
const tight = (s, box) => s.replace(/viewBox="[^"]*"/, `viewBox="${box}"`).replace(/ width="\d+" height="\d+"/, '');  // drops only the empty margin
const wm = { white: tight(svgFile('logo-wordmark-white.svg'), '109 170 1926 429'), gold: tight(svgFile('logo-wordmark-gold.svg'), '109 170 1926 429'), black: tight(svgFile('logo-wordmark-black.svg'), '109 170 1926 429') };
const seal = { white: tight(svgFile('logo-seal-white.svg'), '58 77 1122 1085'), gold: tight(svgFile('logo-seal-gold.svg'), '58 77 1122 1085'), black: tight(svgFile('logo-seal-black.svg'), '58 77 1122 1085') };
export const wordmark = (tone, cls = '') => `<span class="wm ${cls}">${wm[tone]}</span>`;
export const sealMark = (tone, cls = '') => `<span class="seal ${cls}">${seal[tone]}</span>`;

// QR codes open a WhatsApp chat with the first words already typed. Small pieces pass '' for a shorter, coarser code.
export function qr(text, { dark = C.navy, light = '#fff' } = {}) {
  const q = qrcode(0, 'M'); q.addData('https://wa.me/256708735878' + (text ? `?text=${encodeURIComponent(text)}` : '')); q.make();
  const n = q.getModuleCount(), m = 4; let d = '';
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (q.isDark(y, x)) d += `M${x + m} ${y + m}h1v1h-1z`;
  return `<svg class="qr" viewBox="0 0 ${n + 2 * m} ${n + 2 * m}" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="${light}"/><path d="${d}" fill="${dark}"/></svg>`;
}

// One smooth line through points (centripetal Catmull-Rom as Béziers). Points may be [x, y] or [x, y, 'corner'].
export function smooth(pts, k = 0.5) {
  let d = `M${pts[0][0].toFixed(2)} ${pts[0][1].toFixed(2)}`;
  for (let i = 0; i < pts.length - 1; i++) {
    const p1 = pts[i], p2 = pts[i + 1], p0 = pts[i - 1] || p1, p3 = pts[i + 2] || p2;
    const dist = (a, b) => Math.max(1e-3, Math.hypot(a[0] - b[0], a[1] - b[1])), L = dist(p1, p2);
    const tan = (a, b, c, corner) => corner ? [0, 0] : [0, 1].map(j => (c[j] - a[j]) / (dist(a, b) + dist(b, c)) * L * k * 0.66);
    const t1 = tan(p0, p1, p2, p1[2] === 'corner'), t2 = tan(p1, p2, p3, p2[2] === 'corner');
    d += `C${(p1[0] + t1[0]).toFixed(2)} ${(p1[1] + t1[1]).toFixed(2)} ${(p2[0] - t2[0]).toFixed(2)} ${(p2[1] - t2[1]).toFixed(2)} ${p2[0].toFixed(2)} ${p2[1].toFixed(2)}`;
  }
  return d;
}

// Fits every [data-fit] line to its box width, and [data-shrink] text to its box. Runs in the page.
export const FIT = `() => {
  for (const el of document.querySelectorAll('[data-fit]')) {
    const w = el.parentElement.clientWidth * (+el.dataset.fit || 1), cs = getComputedStyle(el); el.style.display = 'inline-block'; el.style.whiteSpace = 'nowrap';
    el.style.fontSize = '200px'; el.style.fontSize = 200 * w / el.offsetWidth + 'px';   // offsetWidth ignores rotation
  }
  const bad = [];
  for (const el of document.querySelectorAll('[data-lines]')) {
    const spans = [...el.children], max = el.clientWidth; let widest = 0;
    for (const s of spans) { s.style.whiteSpace = 'nowrap'; s.style.display = 'table'; widest = Math.max(widest, s.getBoundingClientRect().width); }
    const f = parseFloat(getComputedStyle(el).fontSize); if (widest > max) el.style.fontSize = f * max / widest + 'px';
  }
  return bad;
}`;

export const BASE = `
${[650, 750, 800].map(w => `@font-face{font-family:Work;src:url(${url(`fonts/work-sans-${w}.woff2`)});font-weight:${w}}`).join('\n')}
@font-face{font-family:Mukta;src:url(${url('fonts/mukta-300.woff2')});font-weight:300}
@font-face{font-family:Mukta;src:url(${url('fonts/mukta-400.woff2')});font-weight:400}
@font-face{font-family:Mukta;src:url(${url('fonts/mukta-500.woff2')});font-weight:500}
@font-face{font-family:Mukta;src:url(${url('fonts/mukta-600.woff2')});font-weight:600}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:Mukta,sans-serif;font-weight:400;color:${C.chalk};font-kerning:normal}
.sheet{position:relative;overflow:hidden;width:calc(var(--W) + 2*var(--b));height:calc(var(--H) + 2*var(--b));break-after:page;break-inside:avoid}
.sheet:last-child{break-after:auto}
.trim{position:absolute;left:var(--b);top:var(--b);width:var(--W);height:var(--H)}
.abs{position:absolute}
.disp{font-family:Work,sans-serif;font-weight:750;letter-spacing:-.022em;line-height:.98}
.num{font-family:Work,sans-serif;font-weight:750;letter-spacing:-.02em;line-height:1;font-feature-settings:"tnum" 0,"lnum" 1;white-space:nowrap}
.wm,.seal,.qr{display:block}.wm svg,.seal svg{display:block;width:100%;height:auto}
.qr{height:auto}
img{display:block}
`;
