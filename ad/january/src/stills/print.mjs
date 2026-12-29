// Posters, calendars, flyer and covers. Everything is laid out on a page 1080 wide and scaled to its real size.
//   node print.mjs <pictures> <work> <out-dir> [--fast] [id …]     PDFs with bleed for print, JPGs for screens and approval. --fast skips the PDFs.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
import { chromium } from 'playwright'; import { PDFDocument } from 'pdf-lib';
import { C, TEL, TEL2, MAIL, WEB, FINE, wordmark, sealMark, qr, smooth, BASE } from '../../../print/src/kit.mjs';
import { PIECES } from '../../../print/src/pieces.mjs';
import { TONES, layout, lines, size } from './daily.mjs';
const here = path.dirname(fileURLToPath(import.meta.url)), read = p => JSON.parse(fs.readFileSync(path.join(here, p), 'utf8'));
const PLAN = read('../../plan.json'), ART = read('art.json'), args = process.argv.slice(2), fast = args.includes('--fast'), [PICS, WORK, OUT, ...only] = args.filter(a => a !== '--fast');
const file = p => pathToFileURL(p).href, picOf = s => { const up = path.join(WORK, 'up', s + '.png'); return fs.existsSync(up) ? up : path.join(PICS, s + '.png'); }, cutOf = s => { const c = path.join(WORK, 'cut', s + '.webp'); return fs.existsSync(c) ? c : null; };
const box = (x, y, w, h, html = '', css = '', cls = '') => `<div class="abs ${cls}" style="left:${x}px;top:${y}px;${w == null ? '' : `width:${w}px;`}${h == null ? '' : `height:${h}px;`}${css}">${html}</div>`;
const T_ = (s, size, css = '') => `<div class="t" style="font-size:${size}px;line-height:1.25;${css}">${s}</div>`;
const NUM = TEL.replaceAll(' ', '&nbsp;'), B = 12;                                            // B: how far colour runs past the edge, in page units
const paint = (y0, y1, colour, H) => box(-B, y0 <= 0 ? -B : y0, 1080 + 2 * B, (y1 >= H ? H + B : y1) - (y0 <= 0 ? -B : y0), '', `background:${colour}`);
const one = (x, y, w, colour) => box(x, y, w, null, `<span class="num t" data-fit>${NUM}</span>`, `color:${colour}`);
const stroke = (d, H, colour = 'url(#gl)', width = 11, extra = '') => `<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="${H}"><defs><linearGradient id="gl" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="1080" y2="0"><stop offset="0" stop-color="${C.gold2}"/><stop offset=".45" stop-color="${C.gold}"/><stop offset="1" stop-color="${C.gold2}"/></linearGradient></defs><path d="${d}" fill="none" stroke="${colour}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"/>${extra}</svg>`;
// The number cut out of the 400 pictures. rows: one string a row; the page fits each one to the width.
const made = (x, y, w, rows, o = {}) => box(x, y, w, null, '', '', 'made').replace('<div ', `<div data-made='${JSON.stringify({ rows, w, gap: o.gap ?? w * .026, src: file(path.join(WORK, 'mosaic', 'sheet-big.jpg')), tile: o.tile || .062 })}' `);
const contacts = (colour, size = 27) => T_(`${WEB}<br>${MAIL}<br>South Sudan ${TEL2}`, size, `line-height:1.36;color:${colour}`);
const scan = (x, y, s, ask, t, small) => box(x, y, s, s, qr(ask, t)) + box(x - 230, y + s - 62, 210, null, T_('Scan to<br>start a chat', 25, `text-align:right;line-height:1.2;color:${small}`));
const ASK = { materials: 'I need building materials: ', motors: 'I am looking for a vehicle: ', food: 'I need a supply order: ', fitness: 'I want to get moving: ', property: 'I am looking for a place: ', finance: 'I have a question about business finance: ', logistics: 'I need something moved: ', digital: 'I need help with a website: ' };
const X = [];

// ---- 11 posters from the daily pictures: the daily post grown to A3, with a QR code where the date was. The line hangs at the same height on all twelve.
const A3 = { mm: [297, 420], H: 1527.27, bleed: 3 }, LINE = 985;
PLAN.posters_from_days.forEach((n, i) => {
  const d = PLAN.days[n - 1], a = ART[n];
  X.push({ id: `poster-${String(i + 2).padStart(2, '0')}-${d.division}`, title: `Spear Line poster: ${d.headline}`, ...A3, dir: 'Posters', html: () => {
    const pic = picOf(d.shot), cut = cutOf(d.shot), T = TONES[a.tone], H = A3.H, [pw, ph] = size(pic), L = layout(d, a, 'poster', pw / ph), [ix, iy, iw, ih] = L.img, y0 = L.y0, right = a.side === 'r', sx = right ? 0 : 1080 - L.strip, wx = right ? L.strip : -B, ww = 1080 - L.strip + B, light = ['paper', 'sand', 'gold'].includes(a.tone);
    const k = 1 + B * 2 / ih, im = s => `<img src="${file(s)}" style="position:absolute;left:${(ix - 540) * 1 + 540 - wx - (iw * k - iw) / 2}px;top:${iy + B - (ih * k - ih) / 2}px;width:${iw * k}px;height:${ih * k}px">`;
    const pics = (s, clip = '') => box(wx, -B, ww, y0 + B, im(s), `overflow:hidden;${clip}`), holes = (a.postBehind || a.behind || []).map(([p, q]) => [L.px([p, 0])[0] - wx - (p <= 0 ? 40 : 0), L.px([q, 0])[0] - wx + (q >= 100 ? 40 : 0)]);
    const over = holes.length && cut ? pics(cut, `clip-path:path('${holes.map(([p, q]) => `M${p} -10H${q}V${y0 + 40}H${p}Z`).join('')}');`) : '';
    return `${paint(-B, H, T.bg, H)}${pics(pic)}<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="${H}"><defs><filter id="sh" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="7"/></filter><clipPath id="w"><rect x="${wx}" y="${-B}" width="${ww}" height="${y0 + B}"/></clipPath></defs><g clip-path="url(#w)"><path d="${L.line}" fill="none" stroke="${C.abyss}" stroke-opacity=".45" stroke-width="12" transform="translate(0 6)" filter="url(#sh)"/></g></svg>
    ${stroke(L.line, H)}${over}
    ${box(sx + 32, 56, 252, null, wordmark(T.wm), '', 't')}${box(sx + 34, 138, 250, null, T_(d.label, 27, `color:${T.soft};font-weight:500;line-height:1.2`))}
    ${box(sx + 34, y0 - 358, 240, null, T_('Scan to<br>start a chat', 30, `color:${T.head};font-weight:500;line-height:1.16;margin-bottom:14px`) + `<div style="width:240px">${qr(`Hello Spear Line, ${ASK[d.division] || 'I need: '}`, { dark: light ? C.abyss : C.navy, light: '#fff' })}</div>`)}
    ${box(60, y0 + 38, 960, 214, `<p>${lines(d.headline)}</p>`, `color:${T.head}`, 'head').replace('<div ', '<div data-max="108" ')}${one(60, y0 + 268, 960, T.num)}
    ${box(60, y0 + 392, 960, null, `<div style="display:flex;justify-content:space-between;font-size:38px;line-height:1.2;color:${T.head}"><b class="t" style="font-weight:600">Call or WhatsApp</b><span class="t" style="font-weight:500">${WEB}</span></div><div style="display:flex;justify-content:space-between;font-size:27px;line-height:1.3;color:${T.soft};margin-top:3px"><span class="t">South Sudan ${TEL2}</span><span class="t">${MAIL}</span></div>` + T_(`${d.foot ? d.foot + ' ' : ''}${FINE}`, 16, `color:${T.soft};margin-top:7px;white-space:nowrap`))}`; } });
});

// ---- the campaign: the number, made of 400 pictures, and one line that goes round it
const campaign = (H, o = {}) => { const h = o.line ?? LINE, w = o.w || 740, x = (1080 - w) / 2; return `${paint(-B, H, `radial-gradient(120% 80% at 50% 42%,${C.ocean} 0%,${C.navy} 45%,${C.abyss} 100%)`, H)}
  ${stroke(`M-40 ${h}H8C44 ${h} 58 ${h + 22} 58 ${h + 64}V${o.low - 60}C58 ${o.low - 12} 82 ${o.low} 126 ${o.low}H954C998 ${o.low} 1022 ${o.low - 12} 1022 ${o.low - 60}V${h + 64}C1022 ${h + 22} 1036 ${h} 1072 ${h}H1120`, H)}
  ${box(60, 58, 330, null, wordmark('gold'), '', 't')}
  ${box(60, o.head, 960, null, '<span class="disp t" data-fit style="letter-spacing:-.03em">Long January.&nbsp;Short call.</span>', 'color:#fff')}
  ${box(x, o.top, w, null, `<div style="display:flex;justify-content:space-between;align-items:baseline"><span class="num t" style="font-size:104px;font-weight:800;color:${C.gold2};letter-spacing:-.035em">+256</span><span class="t" style="font:600 46px/1 Mukta;color:#fff">Call or WhatsApp</span></div>`)}
  ${made(x, o.top + 112, w, ['708', '735', '878'], { gap: 20 })}`; };
X.push({ id: 'poster-01-campaign', title: 'Spear Line poster: Long January. Short call.', ...A3, dir: 'Posters', html: () => `${campaign(A3.H, { head: 172, top: 282, low: 1372 })}
  ${box(60, 1404, 640, null, T_(`${WEB}   ${MAIL}`, 27, `white-space:pre;color:${C.chalk2}`) + T_(`South Sudan ${TEL2}`, 27, `color:${C.chalk2}`) + T_(FINE.replace('Illustrative image.', 'Illustrative images.'), 13.4, `color:${C.chalk2};margin-top:4px;white-space:nowrap`))}${scan(908, 1392, 112, 'Hello Spear Line, I need: ', { dark: C.navy, light: '#fff' }, C.chalk2)}` });
const BACK = PIECES.find(p => p.id === 'flyer-09-name-it').pages[1];
X.push({ id: 'flyer-campaign', title: 'Spear Line flyer: Long January. Short call.', mm: [148, 210], H: 1532.43, bleed: 3, dir: 'Print', back: BACK, html: () => `${campaign(1532.43, { head: 176, top: 288, low: 1380 })}
  ${box(60, 1410, 960, null, `<div style="display:flex;justify-content:space-between;font-size:33px;line-height:1.2;color:${C.chalk}"><span class="t">${WEB}</span><span class="t">${MAIL}</span></div>` + T_(FINE.replace('Illustrative image.', 'Illustrative images.'), 19.6, `color:${C.chalk2};margin-top:8px;white-space:nowrap`))}` });

// ---- 2027 on one line. Public holidays: the list of the Uganda Consulate in Mombasa (mofa.go.ug); New Year's Day from the UN list for Uganda.
// Good Friday and Easter Monday are worked out from Easter 2027 (28 March). The two Eids follow the moon, so they are named, not dated.
const HOLIDAYS = { '1-1': "New Year’s Day", '1-26': 'Liberation Day', '2-16': 'Archbishop Janani Luwum Day', '3-8': 'International Women’s Day', '3-26': 'Good Friday', '3-29': 'Easter Monday', '5-1': 'Labour Day', '6-3': 'Martyrs’ Day', '6-9': 'National Heroes’ Day', '10-9': 'Independence Day', '12-25': 'Christmas Day', '12-26': 'Boxing Day' };
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const grid = (m, w, f) => { const first = (new Date(Date.UTC(2027, m, 1)).getUTCDay() + 6) % 7, n = new Date(Date.UTC(2027, m + 1, 0)).getUTCDate(), c = w / 7, r = f * 1.42; let s = '';
  ['M', 'T', 'W', 'T', 'F', 'S', 'S'].forEach((d, i) => { s += box(i * c, 0, c, null, d, `text-align:center;font:500 ${f * .62}px/1 Mukta;color:${i === 6 ? '#B4690B' : C.ink2}`); });
  for (let d = 1; d <= n; d++) { const q = first + d - 1, x = (q % 7) * c, y = f * .98 + Math.floor(q / 7) * r, hol = HOLIDAYS[`${m + 1}-${d}`], sun = q % 7 === 6;
    if (hol) s += box(x + c / 2 - r * .47, y + r / 2 - r * .47, r * .94, r * .94, '', `border-radius:50%;background:${C.gold}`);
    s += box(x, y, c, r, String(d), `text-align:center;font:${hol ? 750 : 650} ${f * .84}px/${r}px Work;letter-spacing:-.02em;color:${hol ? C.abyss : sun ? '#B4690B' : C.navy}`); }
  return s; };
X.push({ id: 'calendar-2027-a3', title: 'Spear Line wall calendar 2027', ...A3, dir: 'Print', html: () => { const H = A3.H, gx = 60, gw = 288, gap = 48, y1 = 212, rh = 253, f = 22.4, ly = r => y1 + r * rh + 12, R = rh / 2; let d = `M-40 ${ly(0)}`;
  for (let r = 0; r < 4; r++) { const right = r % 2 === 0; d += `H${right ? 1080 - 30 - 40 : 70}`; if (r < 3) d += right ? `C1062 ${ly(r)} 1062 ${ly(r + 1)} 1010 ${ly(r + 1)}` : `C18 ${ly(r)} 18 ${ly(r + 1)} 70 ${ly(r + 1)}`; }
  const foot = 1214; d += `C24 ${ly(3)} 34 ${ly(3) + 90} 34 ${ly(3) + 150}V${foot - 50}C34 ${foot - 14} 46 ${foot} 84 ${foot}H1120`;
  let s = `${paint(-B, H, C.paper, H)}${paint(foot, H, C.navy, H)}${stroke(d, H, C.gold, 7)}`;
  s += box(60, 58, 400, null, wordmark('black'), '', 't') + box(62, 158, 600, null, T_('One line. More possibilities.', 29, `color:${C.ink2};font-weight:500`)) + box(560, 34, 460, null, `<div class="num t" style="font-size:196px;font-weight:800;letter-spacing:-.05em;line-height:.9;text-align:right;color:${C.gold}">2027</div>`);
  for (let m = 0; m < 12; m++) { const x = gx + (m % 3) * (gw + gap), y = y1 + Math.floor(m / 3) * rh; s += box(x - 12, y - 6, null, null, `<span class="t" style="display:block;background:${C.paper};padding:0 14px 0 12px;font:750 31px/36px Work;letter-spacing:-.02em;color:${C.navy}">${MONTHS[m]}</span>`) + box(x, y + 40, gw, rh - 40, grid(m, gw, f)); }
  const hs = Object.entries(HOLIDAYS).map(([k, v]) => { const [m, q] = k.split('-').map(Number); return `<span style="white-space:nowrap"><b style="font-weight:600;color:#fff">${q} ${MONTHS[m - 1].slice(0, 3)}</b> ${v}</span>`; }).join('  ');
  return s + box(60, foot + 20, 960, null, T_('Call or WhatsApp', 31, `color:${C.chalk2};font-weight:500`)) + one(60, foot + 56, 960, C.gold2)
    + box(60, foot + 180, 780, null, T_(`${WEB}   ${MAIL}   South Sudan ${TEL2}`, 22.5, `white-space:pre;color:#fff`) + T_(`Public holidays in Uganda: ${hs}. Eid al-Fitr and Eid al-Adha follow the moon and are announced each year.`, 14.6, `color:${C.chalk2};line-height:1.32;margin-top:7px`)) + box(908, foot + 176, 112, 112, qr('Hello Spear Line, I need: ', { dark: C.navy, light: '#fff' })); } });

// ---- January: 31 pictures strung on one line, in weeks. The line runs back between the rows, so it meets every day in order.
const FACE = { 2: [40, 34], 3: [36, 43], 9: [46, 24], 26: [52, 40], 14: [52, 44], 13: [55, 38] };
const janPage = (H, o) => {
  const { top, pitch, r: R, foot: f } = o, col = (960 - 2 * R) / 6, X_ = q => 60 + R + q * col, y = r => top + r * pitch, mid = r => y(r) + R + (pitch - 2 * R) * .56, e = 34; let d = `M-40 ${y(0)}`, s = '';
  for (let r = 0; r < 5; r++) d += r < 4 ? `H${1020}C${1020 + e} ${y(r)} ${1020 + e} ${mid(r)} 1016 ${mid(r)}H64C${60 - e} ${mid(r)} ${60 - e} ${y(r + 1)} 60 ${y(r + 1)}` : 'H1120';
  for (const D of PLAN.days) { const q = D.day + 3, r = Math.floor(q / 7), x = X_(q % 7), [cx, cy] = FACE[D.day] || ART[D.day].status, pic = path.join(WORK, 'mosaic', D.shot + '.jpg'), [pw, ph] = size(picOf(D.shot)), iw = 2 * R * 1.16 * Math.max(1, pw / ph), ih = iw * ph / pw, cl = (v, a, b) => Math.max(a, Math.min(b, v)), F = o.f, sun = q % 7 === 6 || HOLIDAYS['1-' + D.day];
    s += box(x - R, y(r) - R, 2 * R, 2 * R, `<img src="${file(pic)}" style="position:absolute;left:${cl(R - cx / 100 * iw, 2 * R - iw, 0)}px;top:${cl(R - cy / 100 * ih, 2 * R - ih, 0)}px;width:${iw}px;height:${ih}px">`, `border-radius:50%;overflow:hidden;box-shadow:0 0 0 5px ${C.gold}`)
      + box(x - R - 6, y(r) + R - F * 1.06, null, null, `<span style="display:inline-block;min-width:${F * 1.36}px;text-align:center;background:${sun ? C.gold : C.navy};color:${sun ? C.abyss : '#fff'};font:750 ${F}px/${F * 1.3}px Work;letter-spacing:-.03em;border-radius:${F}px;padding:0 ${F * .34}px;box-shadow:0 0 0 4px ${C.paper}">${D.day}</span>`); }
  ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'].forEach((n, i) => { s += box(X_(i) - col / 2, top - R - o.wd, col, null, n, `text-align:center;font:500 ${o.wf}px/1 Mukta;color:${i === 6 ? '#B4690B' : C.ink2}`); });
  return `${paint(-B, H, C.paper, H)}${paint(f, H, C.navy, H)}${stroke(d, H, C.gold, 8)}${s}
  ${box(60, y(0) - 60, X_(4) - R - 60 - 26, null, `<span class="disp t" data-fit>Long January.&nbsp;<span style="color:#B4690B">Short call.</span></span>`, `color:${C.navy}`)}${box(60, f - o.note, 960, null, T_('Gold numbers: Sundays, and the public holidays in Uganda on 1 and 26 January.', 20, `color:${C.ink2};text-align:right`))}
  ${box(60, o.y, 330, null, wordmark('black'), '', 't')}${box(440, o.y - 12, 580, null, `<div class="disp t" style="font-size:74px;text-align:right;color:${C.navy};white-space:nowrap">January 2027</div>`)}
  ${one(60, f + 24, 960, C.gold2)}${box(60, f + 138, 960, null, `<div style="display:flex;justify-content:space-between;font-size:34px;line-height:1.2;color:#fff"><b class="t" style="font-weight:600">Call or WhatsApp</b><span class="t">${WEB}</span></div>` + T_(FINE.replace('Illustrative image.', 'Illustrative images. The Spear Line Bar opens in 2027.'), 16.6, `color:${C.chalk2};margin-top:6px;white-space:nowrap`))}`; };
X.push({ id: 'calendar-january-1080x1350', title: 'January 2027', px: [1080, 1350], H: 1350, dir: 'Daily', html: () => janPage(1350, { y: 50, r: 62, top: 264, pitch: 177, f: 32, foot: 1112, wd: 34, wf: 22, note: 45 }) });
X.push({ id: 'calendar-january-a4', title: 'Spear Line January calendar 2027', mm: [210, 297], H: 1527.43, bleed: 3, dir: 'Print', html: () => janPage(1527.43, { y: 58, r: 63, top: 296, pitch: 208, f: 36, foot: 1286, wd: 44, wf: 23, note: 58 }) });

// ---- covers. Other widths: w0 is the page's own width in units.
const ground = (W, H) => box(0, 0, W, H, '', `background:radial-gradient(90% 90% at 62% 45%,${C.ocean} 0%,${C.navy} 48%,${C.abyss} 100%)`), gold = (d, W, H, w = 11) => stroke(d, H, C.gold, w).replace('width="1080"', `width="${W}"`);
const say = (x, y, s, size) => box(x, y, null, null, `<div class="disp t" style="font-size:${size}px;color:#fff;white-space:nowrap;letter-spacing:-.03em">${s}</div>`);
X.push({ id: 'screen-1920x1080', title: 'Spear Line shop screen', px: [1920, 1080], w0: 1920, H: 1080, dir: 'Posters', html: () => `${ground(1920, 1080)}${gold('M-40 866H1010C1070 866 1096 836 1096 780V150C1096 100 1122 74 1172 74H1772C1822 74 1848 100 1848 150V796C1848 846 1862 866 1900 866H1960', 1920, 1080)}
  ${box(96, 84, 470, null, wordmark('gold'), '', 't')}${say(90, 292, 'Long January.', 138)}${say(90, 432, 'Short call.', 138)}
  ${box(96, 640, 640, null, T_('Call or WhatsApp', 52, 'color:#fff;font-weight:600') + T_('Tell us what you need. A rough list is enough to begin.', 36, `color:${C.chalk2};margin-top:8px;line-height:1.3`))}
  ${box(806, 632, 200, 200, qr('Hello Spear Line, I need: ', { dark: C.navy, light: '#fff' }))}
  ${box(1172, 116, 604, null, `<span class="num t" style="font-size:112px;font-weight:800;color:${C.gold2};letter-spacing:-.035em">+256</span>`)}${made(1172, 236, 604, ['708', '735', '878'], { gap: 18 })}
  ${box(96, 908, 960, null, T_(`${WEB}    ${MAIL}    South Sudan ${TEL2}`, 29.5, `white-space:pre;color:${C.chalk}`) + T_(FINE.replace('Illustrative image.', 'Illustrative images.'), 20, `color:${C.chalk2};margin-top:8px`))}` });
X.push({ id: 'cover-facebook', title: 'Spear Line page cover', px: [1640, 720], w0: 1640, H: 720, dir: 'Posters', html: () => `${ground(1640, 720)}${gold('M-40 540H1440C1520 540 1584 526 1584 474C1584 442 1562 424 1536 424C1510 424 1488 442 1488 474C1488 526 1552 540 1632 540H1690', 1640, 720, 9)}
  ${box(210, 66, 360, null, wordmark('gold'), '', 't')}${box(870, 84, 560, null, T_('Call or WhatsApp', 40, 'color:#fff;font-weight:600;text-align:right'))}
  ${box(204, 176, 1232, null, '<span class="disp t" data-fit style="letter-spacing:-.03em;color:#fff">Long January.&nbsp;Short call.</span>')}${made(210, 320, 1220, ['+256 708 735 878'], {})}
  ${box(210, 590, 1220, null, `<div style="display:flex;justify-content:space-between;font-size:28px;color:${C.chalk}"><span class="t">${WEB}</span><span class="t">${MAIL}</span><span class="t">South Sudan ${TEL2}</span></div>` + T_(FINE.replace('Illustrative image.', 'Illustrative images.'), 17, `color:${C.chalk2};margin-top:8px`))}` });
X.push({ id: 'whatsapp-profile', title: 'Spear Line profile picture', px: [1080, 1080], H: 1080, dir: 'Posters', html: () => `${ground(1080, 1080)}${box(180, 192, 720, null, sealMark('gold'), '', 't')}` });

const css = `.head{font-family:Work;font-weight:750;letter-spacing:-.024em;line-height:1.0;text-wrap:balance;display:flex;align-items:center}.made svg{display:block;overflow:visible}`;
const READY = () => {
  for (const el of document.querySelectorAll('[data-fit]')) { const w = el.parentElement.clientWidth; el.style.display = 'inline-block'; el.style.whiteSpace = 'nowrap'; el.style.fontSize = '100px'; el.style.fontSize = 100 * w / el.offsetWidth + 'px'; }
  for (const el of document.querySelectorAll('.head')) { const p = el.firstElementChild; for (let f = +el.dataset.max; f > 20; f--) { el.style.fontSize = f + 'px'; if (p.offsetHeight <= el.clientHeight && p.scrollWidth <= el.clientWidth) break; } }
  const g = document.createElement('canvas').getContext('2d'); let k = 0;
  for (const el of document.querySelectorAll('[data-made]')) { const o = JSON.parse(el.dataset.made); let y = 0, t = ''; g.font = '800 1000px Work'; 
    for (const r of o.rows) { const ls = r.includes(' ') ? 0 : -40; g.letterSpacing = ls + 'px'; const m = g.measureText(r), w = m.actualBoundingBoxLeft + m.actualBoundingBoxRight, f = o.w / w, h = (m.actualBoundingBoxAscent + m.actualBoundingBoxDescent) * f; t += `<text x="${m.actualBoundingBoxLeft * f}" y="${y + m.actualBoundingBoxAscent * f}" style="font:800 ${1000 * f}px Work;letter-spacing:${ls * f}px">${r}</text>`; y += h + o.gap; }
    y -= o.gap; k++; const iw = Math.max(o.w, y * 3564 / 2688) * 1.0; el.innerHTML = `<svg width="${o.w}" height="${y}"><defs><clipPath id="m${k}">${t}</clipPath><linearGradient id="mg${k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE0A6" stop-opacity=".34"/><stop offset="1" stop-color="#EB9122" stop-opacity=".30"/></linearGradient></defs><g clip-path="url(#m${k})"><image href="${o.src}" width="${iw}" height="${iw * 2688 / 3564}" preserveAspectRatio="xMinYMin slice"/><rect width="${o.w}" height="${y}" fill="url(#mg${k})"/></g></svg>`; el.style.height = y + 'px'; }
  return Promise.all([...document.images].map(i => i.decode().catch(() => {})));
};
const MM = 72 / 25.4, br = await chromium.launch({ args: ['--font-render-hinting=none'] });
for (const p of X) {
  if (only.length && !only.some(o => p.id.startsWith(o))) continue;
  const mm = !!p.mm, W = mm ? p.mm[0] * 96 / 25.4 : p.px[0], w0 = p.w0 || 1080, k = W / w0, b = mm ? p.bleed * 96 / 25.4 : 0, Hh = mm ? p.mm[1] * 96 / 25.4 : p.px[1], dir = path.join(OUT, p.dir), u = mm ? p.mm[0] / 100 : 0; fs.mkdirSync(dir, { recursive: true });
  const sheet = h => `<section class="sheet" style="width:${W + 2 * b}px;height:${Hh + 2 * b}px"><div class="abs" style="left:${b}px;top:${b}px;width:${w0}px;height:${p.H}px;transform:scale(${k});transform-origin:0 0">${h}</div></section>`;
  const f = path.join(OUT, p.id + '.html'); fs.writeFileSync(f, `<!doctype html><meta charset="utf-8"><title>${p.title}</title><style>${BASE}${css}@page{size:${W + 2 * b}px ${Hh + 2 * b}px;margin:0}:root{--W:${W}px;--H:${Hh}px;--b:${b}px;--u:${W / 100}px}</style>${sheet(p.html())}${p.back ? `<section class="sheet">${p.back}</section>` : ''}`);
  const pg = await br.newPage({ viewport: { width: Math.ceil(W + 2 * b), height: Math.ceil(Hh + 2 * b) }, deviceScaleFactor: mm ? 1200 / W : 1 }); await pg.goto(pathToFileURL(f).href); await pg.evaluate(() => Promise.all([...document.fonts].map(f => f.load()))); await pg.evaluate(READY);
  if (p.back) await pg.evaluate(() => { for (const el of document.querySelectorAll('.sheet:last-of-type [data-lines]')) { const s = [...el.children]; let w = 0; for (const x of s) { x.style.whiteSpace = 'nowrap'; x.style.display = 'table'; w = Math.max(w, x.offsetWidth); } const z = parseFloat(getComputedStyle(el).fontSize); if (w > el.clientWidth) el.style.fontSize = z * el.clientWidth / w + 'px'; } });
  const bad = await pg.evaluate(([W, H, b]) => [...document.querySelectorAll('.sheet:first-of-type .t, .sheet:first-of-type .head p')].filter(e => { const r = e.getBoundingClientRect(); return r.left < b + W * .03 || r.right > b + W * .975 || r.top < b || r.bottom > b + H * .992; }).map(e => e.textContent.trim().slice(0, 50)), [W, Hh, b]); if (bad.length) console.log('  ! near or past the edge:', p.id, bad);
  const shot = async (n, name) => pg.screenshot({ path: path.join(dir, name), type: 'jpeg', quality: 92, fullPage: true, clip: { x: b, y: n * (Hh + 2 * b) + b, width: W, height: Hh } });
  await shot(0, p.id + (p.back ? '-front' : '') + '.jpg'); if (p.back) await shot(1, p.id + '-back.jpg');
  if (mm && !fast) { const doc = await PDFDocument.load(await pg.pdf({ preferCSSPageSize: true, printBackground: true })); doc.setTitle(p.title); doc.setAuthor('Spear Line Global Limited'); if (doc.getPageCount() !== (p.back ? 2 : 1)) console.log('  ! pages', doc.getPageCount()); for (const g of doc.getPages()) { const { width: w, height: h } = g.getSize(), m = p.bleed * MM; g.setTrimBox(m, m, w - 2 * m, h - 2 * m); g.setBleedBox(0, 0, w, h); } fs.writeFileSync(path.join(dir, p.id + '.pdf'), await doc.save()); }
  await pg.close(); fs.unlinkSync(f); console.log('ok', p.id);
}
await br.close();
