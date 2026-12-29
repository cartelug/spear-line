// Every printed and posted piece. Sizes inside a piece are in u: hundredths of its width.
import { SERIES } from './series.mjs';
import { BACKS, NINE, SAY, STEPS } from './copy.mjs';
import { url, C, TEL, TEL2, MAIL, WEB, FINE, wordmark, sealMark, qr, smooth } from './kit.mjs';
export const PIECES = [];
const u = n => `calc(var(--u)*${+n.toFixed(3)})`, BL = 'calc(-1*var(--b))';
const TONES = {
  navy:  { bg: C.navy,  say: '#fff', num: C.gold2, small: C.chalk2, label: C.gold3, qr: { dark: C.navy, light: '#fff' } },
  gold:  { bg: C.gold,  say: C.abyss, num: C.abyss, small: C.abyss, label: C.abyss, qr: { dark: C.abyss, light: '#fff' } },
  paper: { bg: C.paper, say: C.navy, num: C.navy, small: C.ink2, label: '#8A4B08', qr: { dark: C.navy, light: '#fff' } },
};
const HELLO = 'Hello Spear Line, I need: ';

// ---- small parts
const at = (x, y, w, html, css = '', cls = '') => `<div class="abs ${cls}" style="left:${u(x)};top:${u(y)};${w == null ? '' : `width:${u(w)};`}${css}">${html}</div>`;
const fill = (y0, y1, colour, H) => `<div class="abs" style="left:${BL};right:${BL};top:${y0 === 0 ? BL : u(y0)};${y1 >= H ? `bottom:${BL}` : `height:calc(var(--u)*${y1 - y0} + ${y0 === 0 ? 'var(--b)' : '0px'})`};background:${colour}"></div>`;
const text = (s, size, css = '') => `<div class="t" style="font-size:${u(size)};line-height:1.25;${css}">${s}</div>`;
const number = (colour, w = 1, css = '') => `<div class="num t" data-fit="${w}" style="color:${colour};font-size:${u(9)};${css}">${TEL}</div>`;
const line = (pts, H, colour, width, css = '') => `<svg class="abs" viewBox="-10 -10 120 ${H + 20}" style="left:${u(-10)};top:${u(-10)};width:${u(120)};height:${u(H + 20)};overflow:visible;${css}"><path d="${typeof pts === 'string' ? pts : smooth(pts)}" fill="none" stroke="${colour}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const cutout = (stem, { x, y, k, flip, clip }) => `<div class="abs" style="left:${BL};right:${BL};top:${BL};${clip ? `height:calc(var(--u)*${clip} + var(--b))` : `bottom:${BL}`};overflow:hidden"><img class="abs" src="${url(`assets/cuts/${stem}.webp`)}" style="left:calc(var(--b) + var(--u)*${x});top:calc(var(--b) + var(--u)*${y});width:${u(1536 * k)};${flip ? 'transform:scaleX(-1)' : ''}"></div>`;
const photo = (stem, x, y, w, h, pos = '50% 50%', css = '') => `<div class="abs" style="left:${u(x)};top:${u(y)};width:${u(w)};height:${u(h)};background:url(${url(`assets/photos/${stem}.jpg`)}) ${pos}/cover;${css}"></div>`;
const brand = (x, y, w, tone, ink, sub = true) => at(x, y, w, wordmark(tone), '', 't') + (sub ? at(x, y + w * .2228 + w * .04, null, 'Trading, supply and logistics', `font-size:${u(w * .0725)};line-height:1.1;color:${ink};white-space:nowrap`, 't') : '');
const scan = (ask, size, t, sm) => `<div style="flex:none;display:flex;align-items:flex-end;gap:${u(1.6)}">${sm ? `<div class="t" style="font-size:${u(sm)};line-height:1.2;color:${t.small};text-align:right">Scan to<br>start a chat</div>` : ''}<div style="width:${u(size)}">${qr(ask, t.qr)}</div></div>`;

// ---- "One line": the eight-poster series
const L = {
  a3:    { H: 50, S: 79, m: 6, wm: 38, wmTop: 6, say: 9.2, say3: 6.15, lab: 2.5, sm: 2.35, fine: .98, qr: 13, stroke: 1.05, pad: 4, end: 4.8 },
  a5:    { H: 50, S: 78, m: 6, wm: 38, wmTop: 6, say: 8.8, say3: 6, lab: 2.9, sm: 2.75, fine: 1.42, qr: 14.5, stroke: 1.15, pad: 3.8, end: 4.6 },
  post:  { H: 46, S: 67.4, m: 6.5, wm: 36, wmTop: 5.4, say: 9, say3: 6.2, lab: 3.1, sm: 3, fine: 1.75, qr: 0, stroke: 1.15, pad: 4.4, end: 4.8 },
  story: { H: 71, S: 103, m: 7, wm: 42, wmTop: 14.6, say: 9.4, say3: 7.2, lab: 3.5, sm: 3.4, fine: 1.95, qr: 0, stroke: 1.25, pad: 5.5, end: 14.5 },
};
function lineArt(p0, l, bleed) {                      // photo + gold line + whoever stands in front of it
  const p = p0.yS && !l.qr ? { ...p0, yH: p0.yS } : p0;
  let [x0, x1] = p.view, k = 100 / (x1 - x0); const own = k, ext = p.ext || 0;
  const need = Math.max((l.H + bleed + .2) / (p.yH + ext), (l.S - l.H + .3) / (1024 - p.yH));
  if (need > k) { const f = (p.fx - x0) * k; k = need; x0 = Math.min(Math.max(0, p.fx - f / k), 1536 - 100 / k); }
  const X = x => (x - x0) * k, Y = y => l.H + (y - p.yH) * k, map = q => q.map(([x, y, c]) => [X(x), Y(y), c]);
  const mid = map(k > own * 1.05 && p.tall || p.line).filter(q => q[0] > 5 && q[0] < 95), out = [[101, l.H], [108, l.H]];
  const front = (p.front || []).map((f, i, a) => { const q = map(f).filter(q => q[0] < 95); return q.length > 1 ? smooth(i === a.length - 1 ? [...q, ...out] : q) : ''; }).join('');
  const strap = (p.strap || []).map(q => smooth(map(q))).join('');
  const im = (dir, e) => `<img class="abs" src="${url(`assets/${dir}/${p.photo}.${e}`)}" style="left:${u(X(0))};top:${u(Y(-ext))};width:${u(1536 * k)};height:${u((1024 + ext) * k)}">`;
  const wash = `<div class="abs" style="inset:0;background:${p.wm === 'right' ? 'linear-gradient(205deg,rgba(4,22,34,.9) 0%,rgba(4,22,34,.7) 22%,rgba(4,22,34,0) 47%)' : 'linear-gradient(168deg,rgba(4,22,34,.88) 0%,rgba(4,22,34,.64) 20%,rgba(4,22,34,0) 46%)'}"></div>`;
  const inner = h => `<div class="abs" style="left:var(--b);top:var(--b);width:var(--W)">${h}</div>`;
  return `<div class="abs" style="left:${BL};right:${BL};top:${BL};height:calc(var(--u)*${l.S} + var(--b));overflow:hidden;background:${C.navy}">
    ${inner(im('photos', 'jpg'))}${p.cut ? '' : wash}${inner(line([[-8, l.H], [-1, l.H], ...mid, ...out], l.S, C.gold, l.stroke))}
    ${p.cut ? `<div class="abs" style="left:0;top:calc(var(--b) + var(--u)*${l.H - 22});width:100%;height:${u(54)};overflow:hidden"><div class="abs" style="left:var(--b);top:${u(22 - l.H)}">${im('cuts', 'webp')}</div></div>${strap ? inner(line(strap, l.S, C.gold, 25 * k).replace('"round" stroke-linejoin', '"butt" stroke-linejoin')) : ''}${front ? inner(line(front, l.S, C.gold, l.stroke)) : ''}${wash}` : ''}</div>`;
}
function poster(p, fmt, bleedU) {
  const l = L[fmt], t = TONES[p.tone], social = !l.qr, x = p.wm === 'right' ? 100 - l.m - l.wm : l.m;
  return `<div class="trim">${lineArt(p, l, bleedU)}${brand(x, l.wmTop, l.wm, 'white', '#fff')}${fill(l.S, 999, t.bg, 0)}
  <div class="abs" style="left:${u(l.m)};right:${u(l.m)};top:${u(l.S + l.pad)};bottom:${u(l.end)};display:flex;flex-direction:column;color:${t.say}">
    ${text(p.label, l.lab, `color:${t.label};font-weight:500;margin-bottom:${u(1)}`)}
    <div class="disp t" data-lines style="font-size:${u(p.say.length > 2 ? l.say3 : l.say)}">${p.say.map(s => `<span>${s}</span>`).join('')}</div>
    <div style="margin-top:auto">${text((p.foot ? p.foot + ' ' : '') + 'Call or WhatsApp', l.lab, `color:${t.small};font-weight:500`)}${number(t.num, 1, `margin:${u(.4)} 0 ${u(1.4)}`)}</div>
    <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:${u(3)}">
      <div style="${social ? 'width:100%' : ''}">${social ? `<div style="display:flex;justify-content:space-between;font-size:${u(l.sm)};line-height:1.25;color:${t.small}"><span class="t">${WEB}</span><span class="t">${MAIL}</span></div>`
    : text(`${WEB}<br>${MAIL}<br>South Sudan ${TEL2}`, l.sm, `line-height:1.38;color:${t.small}`)}${text(FINE, l.fine, `color:${t.small};margin-top:${u(.9)}`)}</div>
      ${l.qr ? scan(p.ask, l.qr, t, l.sm * .86) : ''}
    </div>
  </div></div>`;
}

// ---- contact panel shared by the other pieces
const panel = (l, t, { top, ask = HELLO, lead = 'Call or WhatsApp', fine = FINE, sud = true }) => `<div class="abs" style="left:${u(l.m)};right:${u(l.m)};top:${u(top)};bottom:${u(l.end)};display:flex;flex-direction:column;justify-content:space-between">
  <div>${text(lead, l.lab, `color:${t.small};font-weight:500`)}${number(t.num, 1, `margin-top:${u(.4)}`)}</div>
  <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:${u(3)}"><div>${!l.qr ? `<div style="display:flex;justify-content:space-between;width:${u(100 - 2 * l.m)};font-size:${u(l.sm)};line-height:1.25;color:${t.small}"><span class="t">${WEB}</span><span class="t">${MAIL}</span></div>` : text([WEB, MAIL, ...(sud ? [`South Sudan ${TEL2}`] : [])].join('<br>'), l.sm, `line-height:1.38;color:${t.small}`)}${text(fine, l.fine, `color:${t.small};margin-top:${u(.9)}`)}</div>${l.qr ? scan(ask, l.qr, t, l.sm * .86) : ''}</div></div>`;

// ---- "Name it." A man on the phone in front of the words
function hero(l, Hh) {
  const P = l.P, k = l.k, w = l.word;                // P: top of the navy panel
  return `<div class="trim">${fill(0, Hh, C.gold, Hh)}
  ${line([[-8, l.H], [108, l.H]], Hh, C.abyss, l.stroke)}
  ${brand(l.m, l.wmTop, l.wm, 'black', C.abyss)}
  ${at(l.m - w * .05, l.y, null, 'Name', `font-size:${u(w)};line-height:.8;color:${C.abyss};letter-spacing:-.045em;font-weight:800`, 'disp')}
  ${at(l.m - w * .05, l.y2, null, 'it.', `font-size:${u(w)};line-height:.8;color:${C.abyss};letter-spacing:-.045em;font-weight:800`, 'disp')}
  ${l.sub ? at(l.m, l.sub[1], l.sub[2], 'Say what you need in your own words. One call starts it.', `font-size:${u(l.sub[0])};line-height:1.24;color:${C.abyss};font-weight:500`, 't') : ''}
  ${cutout('59-city-call', { x: l.x, y: P - 972 * k, k, flip: true, clip: P })}
  ${fill(P, Hh, C.navy, Hh)}${panel(l, TONES.navy, { top: P + l.pad })}</div>`;
}
const HERO = {
  a3:    { ...L.a3, H: 48.4, P: 99, k: .0605, x: 14, y: 21.4, y2: 52.4, word: 33.5, sub: [3.1, 81, 30], pad: 3.6 },
  a5:    { ...L.a5, H: 48.4, P: 97, k: .059, x: 15, y: 21.4, y2: 52.4, word: 33.5, sub: [3.4, 80, 31], pad: 3.4 },
  post:  { ...L.post, H: 45.2, P: 91, k: .0555, x: 17, y: 20, y2: 48.8, word: 31.5, sub: [3.5, 76, 33], pad: 4 },
  story: { ...L.story, H: 62.4, P: 113, k: .0625, x: 12, y: 35.4, y2: 66.4, word: 33, sub: [3.7, 94, 34], pad: 5.5 },
};

// ---- the number, as big as the sheet
function digits(l, Hh, t = TONES.navy) {
  const rows = ['708', '735', '878'], z = [0, 2, 0];
  const cell = (r, i) => `<div class="abs num" style="left:${u(l.m)};width:${u(100 - 2 * l.m)};top:${u(l.y + i * l.step)};z-index:${z[i]};color:${t.num};font-weight:800;letter-spacing:-.045em;line-height:.8"><span data-fit="${l.f}" style="font-size:${u(40)}">${r}</span></div>`;
  const a = l.y + l.cap / 2, s = l.step;
  return `<div class="trim">${fill(0, Hh, t.bg, Hh)}${brand(l.m, l.wmTop, l.wm, 'white', '#fff')}
  ${l.side ? at(50, l.wmTop - 1, 50 - l.m, `<span class="num t" style="font-size:${u(l.plus)};color:${t.num}">+256</span>`, 'text-align:right') : at(l.m, l.y - l.lab * .8 - l.plus, 100 - 2 * l.m, `<div style="display:flex;justify-content:space-between;align-items:flex-end"><span class="num t" style="font-size:${u(l.plus)};color:${t.num}">+256</span><span class="t" style="font-size:${u(l.lab * 1.15)};color:${t.small};line-height:1.2;text-align:right">Say what you need.<br>Call or WhatsApp</span></div>`)}
  ${rows.map(cell).join('')}
  ${line([[-8, a + 2], [6, a + 1], [28, a - 5], [52, a + 6], [76, a - 3], [97.5, a + s * .42], [84, a + s * .93], [62, a + s * 1.06], [38, a + s * .92], [15, a + s * 1.1], [2.5, a + s * 1.55], [16, a + s * 2.02], [40, a + s * 1.92], [64, a + s * 2.08], [88, a + s * 1.95], [108, a + s * 1.95]], Hh, '#fff', l.stroke * 1.25, 'z-index:1')}
  <div class="abs" style="left:${u(l.m)};right:${u(l.m)};bottom:${u(l.end)};display:flex;justify-content:space-between;align-items:flex-end;gap:${u(3)}"><div>${text(`${WEB}<br>${MAIL}${l.qr ? `<br>South Sudan ${TEL2}` : ''}`, l.sm, `line-height:1.38;color:${t.small}`)}</div>${l.qr ? scan(HELLO, l.qr, t, l.sm * .86) : text(l.side ? 'Say what you need.<br>Call or WhatsApp' : 'One line.<br>More possibilities.', l.sm, `text-align:right;line-height:1.38;` + `color:${t.small}`)}</div></div>`;
}

// ---- things to say when we pick up
function list(l, Hh) {
  const t = TONES.paper, n = l.items, y = i => l.y + i * l.row, R = 95.5, Lx = 3.2, r = l.row / 2, yn = i => y(i) + l.row * .855;
  let d = `M-8 ${yn(0)}`;                            // one line, back and forth under every request, then off to the number
  for (let i = 0; i < n; i++) { const right = i % 2 === 0, x = right ? R - r : Lx + r; d += `H${x}`; if (i < n - 1) d += `A${r} ${r} 0 0 ${right ? 1 : 0} ${x} ${yn(i + 1)}`; }
  d += `H${n % 2 ? 108 : -8}`;
  return `<div class="trim">${fill(0, Hh, t.bg, Hh)}${brand(l.m, l.wmTop, l.wm, 'black', C.navy)}
  ${at(l.m, l.y - l.gap, 100 - 2 * l.m, 'Things to say when we pick up', `font-size:${u(l.lab * 1.35)};line-height:1.2;color:${t.label};font-weight:500`, 't')}
  ${line(d, Hh, C.gold, l.stroke)}
  ${SAY.slice(0, n - 1).concat(SAY.at(-1)).map((s, i) => at(l.m + 1.5, y(i), null, s, `font-size:${u(l.size)};line-height:1;color:${C.navy};white-space:nowrap;font-weight:650`, 'disp t')).join('')}
  ${fill(l.P, Hh, C.navy, Hh)}${panel(l, TONES.navy, { top: l.P + l.pad, fine: 'Scope, pricing and arrangements are confirmed in writing. Spear Line Global Limited.' })}</div>`;
}

// ---- the back of a flyer: a form drawn with one line
function back(b) {
  const l = L.a5, Hh = 141.9, t = TONES.paper, top = 26, row = 11.7, n = b.ask.length, r = row / 2, Rr = 95.5, Lx = 4.5, y = i => top + (i + 1) * row;
  let d = `M-8 ${y(0)}`;
  for (let i = 0; i < n; i++) { const right = i % 2 === 0, x = right ? Rr - r : Lx + r; d += `H${x}`; if (i < n - 1) d += `A${r} ${r} 0 0 ${right ? 1 : 0} ${x} ${y(i + 1)}`; }
  d += `H${n % 2 ? 108 : -8}`;
  const P = 101;
  return `<div class="trim">${fill(0, Hh, C.paper, Hh)}
  ${at(l.m, 4.9, 25, wordmark('black'), '', 't')}
  ${at(l.m, 12.3, 88, `<div class="disp t" data-lines style="font-size:${u(6.9)};color:${C.navy}"><span>${b.title}</span></div>${text('Write it here, take a photo and send it on WhatsApp.', 3.15, `color:${C.ink2};margin-top:${u(1.3)}`)}`)}
  ${line(d, Hh, C.gold, .55)}
  ${b.ask.map((q, i) => at(9, y(i) - row + 1.6, null, q, `font-size:${u(2.95)};line-height:1.2;color:${C.navy};font-weight:600;white-space:nowrap`, 't')).join('')}
  ${fill(P, Hh, C.navy, Hh)}
  <div class="abs" style="left:${u(l.m)};right:${u(l.m)};top:${u(P + 4)};bottom:${u(l.end)};display:flex;flex-direction:column;justify-content:space-between;color:${C.chalk2}">
    <div>${text('Call or WhatsApp', 2.9, 'font-weight:500')}${number(C.gold2, 1, `margin-top:${u(.4)}`)}</div>
    <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:${u(4)}">
      <div style="flex:1">${text(`<b style="font-weight:600;color:#fff">What happens next.</b> We go through the details with you. Then scope, price and arrangements are put in writing before you commit to anything.`, 2.7, 'line-height:1.32')}${text(`${WEB}   ${MAIL}   South Sudan ${TEL2}`, 2.02, `white-space:pre;margin-top:${u(1.6)}`)}</div>
      ${scan(b.hello || HELLO, 14.5, TONES.navy, 0)}</div>
  </div></div>`;
}

SERIES.forEach((p, i) => {
  const n = String(i + 1).padStart(2, '0');
  PIECES.push({ id: `poster-${n}-${p.id}`, group: 'posters', title: `Spear Line poster: ${p.label}`, w: 297, h: 420, bleed: 3, pages: [poster(p, 'a3', 1.01)] });
  PIECES.push({ id: `post-${n}-${p.id}`, group: 'posts', title: p.label, unit: 'px', w: 1080, h: 1350, pages: [poster(p, 'post', 0)] });
  PIECES.push({ id: `status-${n}-${p.id}`, group: 'statuses', title: p.label, unit: 'px', w: 1080, h: 1920, pages: [poster(p, 'story', 0)] });
  if (BACKS[p.id]) PIECES.push({ id: `flyer-${n}-${p.id}`, group: 'flyers', title: `Spear Line flyer: ${p.label}`, w: 148, h: 210, bleed: 3, pages: [poster(p, 'a5', 2.03), back({ ...BACKS[p.id], hello: p.ask })] });
});
const trio = { a3: [297, 420, 'mm', 3, 'poster'], post: [1080, 1350, 'px', 0, 'post'], story: [1080, 1920, 'px', 0, 'status'] };
const NUM = {
  a3: { ...L.a3, y: 32.6, step: 29, cap: 32.4, f: .87, plus: 8 }, post: { ...L.post, y: 20.6, step: 28.6, cap: 31.6, f: .87, plus: 9, side: 1 }, story: { ...L.story, y: 47, step: 31.8, cap: 35, f: .97, plus: 10, end: 17 },
};
const LST = {
  a3: { ...L.a3, y: 29, row: 8.1, size: 5.35, gap: 6.4, items: 9, P: 103, pad: 3.4 },
  post: { ...L.post, y: 27.5, row: 8.9, size: 5.7, gap: 6.6, items: 7, P: 93.5, pad: 4 },
  story: { ...L.story, y: 42, row: 9.1, size: 5.95, gap: 7.6, items: 9, P: 127, pad: 4.6 },
};
for (const [f, [w, h, unit, bleed, kind]] of Object.entries(trio)) {
  const Hh = h / w * 100, base = { unit, w, h, bleed, group: kind === 'status' ? 'statuses' : kind + 's' };
  PIECES.push({ ...base, id: `${kind}-09-name-it`, title: 'Spear Line: Name it', pages: [hero(HERO[f], Hh)] });
  PIECES.push({ ...base, id: `${kind}-10-number`, title: 'Spear Line: the number', pages: [digits(NUM[f], Hh)] });
  PIECES.push({ ...base, id: `${kind}-11-things-to-say`, title: 'Spear Line: things to say when we pick up', pages: [list(LST[f], Hh)] });
}
PIECES.push({ id: 'flyer-09-name-it', group: 'flyers', title: 'Spear Line flyer: Name it', w: 148, h: 210, bleed: 3, pages: [hero(HERO.a5, 141.9), back(BACKS.general)] });

// ---- A4 notice with tear-off numbers. The one line is also the line you cut along.
(() => {
  const Hh = 141.43, n = 8, w = 100 / n, T = 107.5, dark = C.navy;
  let d = `M-8 86H0`, up = `M0 ${T}H100`;
  const cuts = `M0 ${T}` + Array.from({ length: n - 1 }, (_, i) => { const x = (i + 1) * w; return `M${x} ${T}V${Hh + 4}`; }).join('');
  const tab = i => `<div class="abs" style="left:${u(i * w)};top:${u(T)};width:${u(w)};height:${u(Hh - T)}"><div class="abs" style="left:50%;top:50%;width:${u(Hh - T - 4)};transform:translate(-50%,-50%) rotate(-90deg)"><div style="width:${u(15)};margin-bottom:${u(1)}">${wordmark('black')}</div><div class="num" data-fit="1" style="color:${dark};font-size:${u(3)}">${TEL}</div><div style="font-size:${u(1.75)};line-height:1.2;color:${C.ink2};margin-top:${u(.5)}">Call or WhatsApp. ${WEB}</div></div></div>`;
  PIECES.push({ id: 'notice-tear-off', group: 'notices', title: 'Spear Line notice with tear-off numbers', w: 210, h: 297, bleed: 3, pages: [`<div class="trim">${fill(0, Hh, '#fff', Hh)}
    ${brand(6, 6, 38, 'black', C.navy)}
    ${at(6, 27.5, 88, `<div class="disp t" data-lines style="font-size:${u(14)};color:${dark}"><span>Need something?</span><span>Take a number.</span></div>`)}
    ${line([[-8, 60], [6, 60], [30, 57.6], [56, 61], [80, 58.4], [94, 59.4], [108, 59]], Hh, C.gold, 1.05)}
    ${at(6, 65, 60, text('Cement, a car, rice for a wedding, a lorry to Juba, a plot, a website. Say it in your own words.', 3.5, `color:${C.ink2};line-height:1.3`))}
    ${at(76.4, 63.6, 18.6, qr('', { dark, light: '#fff' }))}
    ${at(6, 84.4, 88, text('Call or WhatsApp', 2.6, `color:${C.ink2};font-weight:500`) + number(dark, 1, `margin-top:${u(.3)}`))}
    ${at(6, 102, 88, `<div style="display:flex;justify-content:space-between;font-size:${u(2.2)};line-height:1.2;color:${C.ink2}"><span class="t">${WEB}</span><span class="t">${MAIL}</span><span class="t">South Sudan ${TEL2}</span></div>`)}
    <svg class="abs" viewBox="0 0 100 ${Hh + 4}" style="left:0;top:0;width:${u(100)};height:${u(Hh + 4)}"><path d="${cuts}${up}" fill="none" stroke="${C.gold}" stroke-width=".32" stroke-dasharray="1.3 1"/></svg>
    ${Array.from({ length: n }, (_, i) => tab(i)).join('')}</div>`] });
})();

// ---- business card
PIECES.push({ id: 'card-general', group: 'small', title: 'Spear Line business card', w: 85, h: 55, bleed: 3, pages: [
  `<div class="trim">${fill(0, 64.7, C.navy, 64.7)}${line([[-8, 46], [8, 46], [34, 42.4], [62, 47.6], [88, 43.4], [108, 44]], 64.7, C.gold, 1.5)}
   ${brand(8, 12.5, 62, 'white', '#fff')}</div>`,
  `<div class="trim">${fill(0, 64.7, C.paper, 64.7)}${line([[-8, 44], [10, 44], [30, 47], [52, 43.4], [70, 45.6], [108, 44.6]], 64.7, C.gold, 1.5)}
   ${at(8, 7, 84, text('Call or WhatsApp', 4, `color:${C.ink2};font-weight:500`) + number(C.navy, 1, `margin-top:${u(.6)}`))}
   ${at(8, 24.5, 60, text(`${WEB}<br>${MAIL}<br>South Sudan ${TEL2}`, 3.9, `color:${C.navy};line-height:1.34`))}
   ${at(72.6, 23.2, 20.6, qr('', { dark: C.navy, light: C.paper }))}
   ${at(8, 51.8, 84, text('Building materials, motors, food and drink, transport, property, fitness, finance and digital services.', 3, `color:${C.ink2};line-height:1.25`))}</div>`] });

// ---- round sticker, 75 mm. The ring is the seal's own.
(() => {
  const arc = (r, id, over) => over ? `<path id="${id}" d="M${50 - r} 50A${r} ${r} 0 0 1 ${50 + r} 50" fill="none"/>` : `<path id="${id}" d="M${50 - r} 50A${r} ${r} 0 0 0 ${50 + r} 50" fill="none"/>`;
  PIECES.push({ id: 'sticker-round', group: 'small', title: 'Spear Line round sticker, cut to a 75 mm circle', w: 75, h: 75, bleed: 3, round: true, pages: [`<div class="trim">${fill(0, 100, C.gold, 100)}
    <svg class="abs" viewBox="0 0 100 100" style="left:0;top:0;width:${u(100)};height:${u(100)}"><defs>${arc(38.4, 'st', true)}${arc(43.8, 'sb', false)}</defs>
    <text font-family="Mukta" font-weight="500" font-size="6.4" fill="${C.abyss}" text-anchor="middle"><textPath href="#st" startOffset="50%">Trading, supply and logistics</textPath></text>
    <text font-family="Work" font-weight="750" font-size="9.4" letter-spacing="-.1" fill="${C.abyss}" text-anchor="middle"><textPath href="#sb" startOffset="50%">${TEL}</textPath></text></svg>
    ${at(19.5, 20.5, 61, sealMark('black'))}</div>`] });
})();

// ---- wide pieces: billboard, banner, screen, page cover
function wideHero(H, { m = 4, wmW = 33, ph = 13, k = .036, small = 2.5, num = 71, top = 3.4, drop = 2.6 }) {
  const P = H - ph, body = [877, 1372], em = (100 - 2 * m - (body[1] - body[0]) * k - 2.2) / 3.5, base = P - drop, y = base - em * .735;
  const word = (x, s) => at(x, y, null, s, `font-size:${u(em)};line-height:.8;color:${C.abyss};letter-spacing:-.045em;font-weight:800;white-space:nowrap`, 'disp');
  const man = m + em * 2.62 + 1 - body[0] * k;
  return `<div class="trim">${fill(0, H, C.gold, H)}${line([[-8, base + drop * .5], [108, base + drop * .5]], H, C.abyss, .55)}
  ${brand(m, top, wmW, 'black', C.abyss)}${word(m - em * .05, 'Name')}${word(man + body[1] * k + .6, 'it.')}
  ${cutout('59-city-call', { x: man, y: P - 972 * k, k, flip: true, clip: P })}${fill(P, H, C.navy, H)}
  <div class="abs" style="left:${u(m)};right:${u(m)};top:${u(P)};height:${u(ph)};display:flex;align-items:center;justify-content:space-between"><div style="width:${u(num)}">${number(C.gold2, 1)}</div>${text(`Call or WhatsApp<br>${WEB}`, small, `color:${C.chalk};line-height:1.3;text-align:right;font-weight:500`)}</div></div>`;
}
PIECES.push({ id: 'billboard-01-name-it', group: 'large', title: 'Spear Line billboard 6 x 3 m, drawn at one tenth', w: 600, h: 300, bleed: 5, preview: 1800, pages: [wideHero(50, { k: .036 })] });
PIECES.push({ id: 'screen-16x9-name-it', group: 'social', title: 'Spear Line: Name it', unit: 'px', w: 1920, h: 1080, pages: [wideHero(56.25, { k: .0415, ph: 14, wmW: 35, top: 4 })] });
PIECES.push({ id: 'cover-facebook', group: 'social', title: 'Spear Line page cover', unit: 'px', w: 1640, h: 720, pages: [wideHero(43.9, { m: 8, k: .0305, ph: 11.6, wmW: 27, num: 62, small: 2.2, top: 3.6, drop: 2.2 })] });

// billboard 2: the strap
(() => {
  const p = SERIES.find(x => x.id === 'logistics'), H = 50, x0 = 40, k = 60 / 1190, py = 26, X = x => x0 + (x - 60) * k, Y = y => 26 + (y - 590) * k, map = q => q.map(([x, y, c]) => [X(x), Y(y), c]);
  const img = (d, e) => `<img class="abs" src="${url(`assets/${d}/${p.photo}.${e}`)}" style="left:${u(X(0))};top:${u(Y(0))};width:${u(1536 * k)}">`, P = 37;
  const box = (h, css = '') => `<div class="abs" style="left:${u(x0)};right:${BL};top:${BL};height:calc(var(--u)*${P} + var(--b));overflow:hidden;${css}"><div class="abs" style="left:${u(-x0)};top:var(--b);width:var(--W)">${h}</div></div>`;
  PIECES.push({ id: 'billboard-02-kampala-juba', group: 'large', title: 'Spear Line billboard 6 x 3 m, drawn at one tenth', w: 600, h: 300, bleed: 5, preview: 1800, pages: [`<div class="trim">${fill(0, H, C.gold, H)}${box(img('photos', 'jpg'))}
    <div class="abs" style="left:0;top:0;width:var(--W)">${line([[X(700), Y(640), 'corner'], [X(780), Y(592)], [X(920), Y(508)], [X(1060), Y(402)], [X(1140), Y(342), 'corner'], [X(1172), Y(450)], [X(1206), Y(560)], [101, 25], [108, 25]], H, C.gold, .8)}</div>
    ${box(img('cuts', 'webp'))}${p.strap.map(q => line(map(q), H, C.gold, 25 * k).replace('"round" stroke-linejoin', '"butt" stroke-linejoin')).join('')}${line([...map(p.front[0]), [101, 25], [108, 25]], H, C.gold, .8)}
    ${brand(4, 3.6, 25, 'black', C.abyss)}
    ${at(4, 15.2, 34, `<div class="disp t" data-lines style="font-size:${u(5.25)};color:${C.abyss}"><span>Eleven</span><span>tonnes.</span><span>Kampala</span><span>to Juba.</span></div>`)}
    ${fill(P, H, C.navy, H)}
    <div class="abs" style="left:${u(4)};right:${u(4)};top:${u(P)};height:${u(H - P)};display:flex;align-items:center;justify-content:space-between"><div style="width:${u(71)}">${number(C.gold2, 1)}</div>${text(`Call or WhatsApp<br>${WEB}`, 2.5, `color:${C.chalk};line-height:1.3;text-align:right;font-weight:500`)}</div></div>`] });
})();

// ---- vinyl banner, 3 x 1 m: the number does the work
PIECES.push({ id: 'banner-3x1m', group: 'large', title: 'Spear Line vinyl banner 3 x 1 m', w: 3000, h: 1000, bleed: 20, scale: 5, preview: 1800, pages: [`<div class="trim">${fill(0, 33.33, C.navy, 33.33)}
  ${brand(4, 3.6, 30, 'white', '#fff')}
  ${at(44, 3.3, 52, `<div class="disp t" style="font-size:${u(5.2)};color:#fff;text-align:right">Say what you need.</div>` + text('Call or WhatsApp', 2.3, `color:${C.gold3};text-align:right;margin-top:${u(.5)};font-weight:500`))}
  ${at(4, 15.6, 92, number(C.gold2, 1), 'z-index:1')}
  ${line([[-8, 29], [6, 29], [28, 28], [52, 29.6], [76, 28], [92, 28.8], [108, 28.6]], 33.33, C.gold, .5)}</div>`] });

// ---- roll-up, 850 x 2000 mm, with the lowest 150 mm left plain for the stand
(() => {
  const Hh = 235.3, P = 148, k = .0865, items = ['Building materials', 'Motors', 'Food and drink', 'Transport', 'Property', 'Fitness', 'Finance', 'Digital services'];
  PIECES.push({ id: 'rollup-850x2000', group: 'large', title: 'Spear Line roll-up banner 850 x 2000 mm', w: 850, h: 2000, bleed: 10, preview: 1000, pages: [`<div class="trim">${fill(0, Hh, C.gold, Hh)}
    ${line([[-8, 70.4], [108, 70.4]], Hh, C.abyss, 1.1)}${brand(7, 9, 58, 'black', C.abyss)}
    ${at(5.2, 41, null, 'Name', `font-size:${u(34)};line-height:.8;color:${C.abyss};letter-spacing:-.045em;font-weight:800`, 'disp')}
    ${at(5.2, 74.6, null, 'it.', `font-size:${u(34)};line-height:.8;color:${C.abyss};letter-spacing:-.045em;font-weight:800`, 'disp')}
    ${at(7, 107, 30, 'Say what you need in your own words. One call starts it.', `font-size:${u(3.7)};line-height:1.26;color:${C.abyss};font-weight:500`, 't')}
    ${cutout('59-city-call', { x: 101 - 1372 * k, y: P - 972 * k, k, flip: true, clip: P })}
    ${fill(P, Hh, C.navy, Hh)}
    ${at(7, P + 6, 86, text('Call or WhatsApp', 3.4, `color:${C.chalk2};font-weight:500`) + number(C.gold2, 1, `margin-top:${u(.5)}`))}
    ${at(7, P + 28, 62, `<div style="display:grid;grid-template-columns:1fr 1fr;gap:${u(1.1)} ${u(4)}">${items.map(x => text(x, 3.3, 'color:#fff')).join('')}</div>`)}
    ${at(76, P + 27, 17, qr(HELLO, TONES.navy.qr))}
    ${at(7, P + 53.6, 86, `<div style="display:flex;justify-content:space-between;font-size:${u(3)};color:${C.chalk2}"><span class="t">${WEB}</span><span class="t">${MAIL}</span></div>`)}</div>`] });
})();

// ---- A4 leaflet folded in three. Outside, left to right: flap, back, cover. Inside: nine stops on one line.
(() => {
  const Hh = 70.71, a = 32.66, b = 66.33, k = .0258;
  const out = `<div class="trim">${fill(0, Hh, C.paper, Hh)}
    <div class="abs" style="left:${u(a)};width:${u(b - a)};top:${BL};bottom:${BL};background:${C.navy}"></div><div class="abs" style="left:${u(b)};right:${BL};top:${BL};bottom:${BL};background:${C.gold}"></div>
    ${line([[-8, 24.2], [108, 24.2]], Hh, C.gold, .42)}<div class="abs" style="left:${u(b)};right:${BL};top:${u(23.99)};height:${u(.42)};background:${C.abyss}"></div>
    ${at(3, 4.6, 26.6, `<div class="disp t" data-lines style="font-size:${u(3.6)};color:${C.navy}"><span>How it works</span></div>` + text('Four steps, whatever you are asking for.', 1.45, `color:${C.ink2};margin-top:${u(1)}`))}
    ${STEPS.map(([h, t], i) => at(3, 28 + i * 9.7, 26.6, `<div class="disp t" style="font-size:${u(1.85)};color:${C.navy};letter-spacing:-.01em">${i + 1}. ${h}</div>` + text(t, 1.36, `color:${C.ink2};margin-top:${u(.55)};line-height:1.32`))).join('')}
    ${at(a + 3, 4.6, 16, wordmark('white'))}${at(a + 3, 9.4, 27, text('Trading, supply and logistics', 1.36, 'color:#fff'))}
    ${at(a + 3, 28, 27.6, text('Call or WhatsApp', 1.5, `color:${C.chalk2};font-weight:500`) + number(C.gold2, 1, `margin-top:${u(.3)}`))}
    ${at(a + 3, 36.6, 27.6, text(`${WEB}<br>${MAIL}<br>South Sudan ${TEL2}`, 1.45, `color:#fff;line-height:1.45`))}
    ${at(a + 3, 47.4, 11, qr(HELLO, TONES.navy.qr))}${at(a + 15.2, 54.8, 15, text('Scan to<br>start a chat', 1.36, `color:${C.chalk2}`))}
    ${at(a + 3, 62.6, 27.6, text('Illustrative images. Scope, pricing and arrangements are confirmed in writing. Spear Line Global Limited.', .92, `color:${C.chalk2};line-height:1.35`))}
    ${at(b + 3, 4.6, 20, wordmark('black'))}${at(b + 3, 9.9, 27, text('Trading, supply and logistics', 1.45, `color:${C.abyss}`))}
    ${at(b + 2.5, 15.4, null, 'Name', `font-size:${u(10.5)};line-height:.8;color:${C.abyss};letter-spacing:-.045em;font-weight:800`, 'disp')}
    ${at(b + 2.5, 25.8, null, 'it.', `font-size:${u(10.5)};line-height:.8;color:${C.abyss};letter-spacing:-.045em;font-weight:800`, 'disp')}
    <div class="abs" style="left:${u(b)};right:${BL};top:0;bottom:${BL};overflow:hidden"><img class="abs" src="${url('assets/cuts/59-city-call.webp')}" style="left:${u(33.4 - 1372 * .034)};top:${u(Hh + 1.2 - 972 * .034)};width:${u(1536 * .034)};transform:scaleX(-1)"></div>
    ${at(b + 3, 36.6, 10.4, 'Say what you need in your own words. One call starts it.', `font-size:${u(1.4)};line-height:1.3;color:${C.abyss};font-weight:500`, 't')}</div>`;
  const cw = 100 / 3, pw = 27.6, ph = 9.1, y = i => 10.6 + i * 20.2, yl = i => y(i) + ph;
  const inn = `<div class="trim">${fill(0, Hh, C.paper, Hh)}
    ${at(3, 3.2, 60, `<div class="disp t" style="font-size:${u(3.5)};color:${C.navy}">One line. More possibilities.</div>`)}
    ${at(69.7, 3.1, 27.3, text('Call or WhatsApp', 1.3, `color:${C.ink2};font-weight:500`) + number(C.navy, 1))}
    ${NINE.map(([h, ph1, pos, q, d], i) => { const r = Math.floor(i / 3), c = r === 1 ? 2 - i % 3 : i % 3, x = 3 + c * (cw - .05) + (c === 1 ? 0 : 0); return photo(ph1, x, y(r), pw, ph, pos) + at(x, yl(r) + 1.2, pw, `<div class="disp t" style="font-size:${u(1.75)};color:${C.navy};letter-spacing:-.01em;line-height:1.1">${h}</div>` + text(q, 1.36, `color:#8A4B08;font-weight:500;margin-top:${u(.35)}`) + text(d, 1.26, `color:${C.ink2};line-height:1.32;margin-top:${u(.15)}`)); }).join('')}
    ${line(`M-8 ${yl(0)}H97.2q1.3 0 1.3 1.3V${yl(1) - 1.3}q0 1.3 -1.3 1.3H2.8q-1.3 0 -1.3 1.3V${yl(2) - 1.3}q0 1.3 1.3 1.3H108`, Hh, C.gold, .42)}</div>`;
  PIECES.push({ id: 'leaflet-a4-trifold', group: 'leaflet', title: 'Spear Line leaflet, A4 folded in three', w: 297, h: 210, bleed: 3, preview: 1700, pages: [out, inn] });
})();
