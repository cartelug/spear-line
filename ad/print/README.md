# Spear Line print and social set

**The idea: one line.** Each poster is something a customer says, in their own words. One gold line runs through every photo and becomes something real: the strap on the load, the steel on a shoulder, the road, the washing line, the string lights, the pen stroke, the running lane. It enters and leaves every poster at the same height, so posters hung side by side join into one line. Hang them in number order, or any order.

+256 708 735 878 is the biggest thing on every sheet after the headline. The wordmark is always at the top.

## What to send where

| Folder | Files | Use |
| --- | --- | --- |
| `pdf/` | `poster-01` to `poster-11` | A3 posters. They also print at A2 and A1 (same shape) |
| `pdf/` | `flyer-01` to `flyer-09` | A5 flyers, two sides. The back is a short form: write on it, photograph it, send it on WhatsApp |
| `pdf/` | `leaflet-a4-trifold` | A4 leaflet folded in three, two sides. Panels are 97, 100 and 100 mm |
| `pdf/` | `notice-tear-off` | A4 notice with eight numbers to tear off. Mostly white, so it prints cheaply in the office. Cut along the dashes |
| `pdf/` | `card-general` | Business card, 85 x 55 mm, two sides |
| `pdf/` | `sticker-round` | Sticker, cut to a 75 mm circle |
| `pdf/` | `rollup-850x2000` | Roll-up banner. The lowest part is plain for the stand |
| `pdf/` | `banner-3x1m` | Vinyl banner, full size |
| `pdf/` | `billboard-01`, `billboard-02` | 6 x 3 m billboards, drawn at one tenth: print at 1000% |
| `social/` | `post-01` to `post-11` | 1080 x 1350 for Instagram and Facebook. Posted as a carousel, 01 to 08 join into one line |
| `social/` | `status-01` to `status-11` | 1080 x 1920 for WhatsApp Status, Stories and TikTok |
| `social/` | `cover-facebook`, `screen-16x9-name-it` | Page cover, and a 1920 x 1080 slide for shop screens |
| `preview/` | | Small pictures of the print pieces, for approval only |

There is no flyer 06: the Bar has not opened, so there is nothing to order yet.

## For the printer

- PDFs are RGB with bleed on every side: 3 mm on small pieces, 5 mm on the billboards, 10 mm on the roll-up, 20 mm on the banner. Trim and bleed boxes are set. Ask the shop to convert to its own CMYK profile and to show a proof: the gold is the colour to check.
- Photos print at 140 to 280 dpi at A3. That is fine at arm's length. At A1 they are half that, which suits a wall, not a hand.
- Every QR code opens a WhatsApp chat with +256 708 735 878. Print one and scan it before a big run.

## Photos

The photos are the site's own AI-made pictures, enlarged. The small print on each piece says "Illustrative image". Joh Ayom's portraits are not used. In December 2026 three posters got better pictures from the 400 in `../image-prompts/`: 04 fitness (SL-200, six runners by the lake), 06 bar (SL-244, the terrace at night, with no bottles in sight) and 07 finance (SL-264, a workshop where someone reads the figures). The others were compared and kept: the old picture was as good or better. To swap in new pictures (see `../image-prompts/`):

1. Put the enlarged picture in one folder, and its cut-out mask in another if someone should stand in front of the line.
2. Run `src/assets.py` (it names the folders it wants).
3. Change `photo` and the line points in `src/series.mjs`.

## Rebuild

```bash
npm install
node src/build.mjs
uv run --with pymupdf --with opencv-python-headless --with numpy python src/shrink.py
uv run --with pymupdf --with zxing-cpp --with numpy python src/check.py
```

Add `--only posters` (or `flyers`, `posts`, `statuses`, `large`, `small`, or one file name) to build part of it, and `--fast` to skip the PDFs. `check.py` opens every PDF and tests page size, bleed, fonts, the phone number and every QR code.

- `src/series.mjs`: the eight posters: words, photo, line.
- `src/copy.mjs`: words on the flyer backs, the list poster and the leaflet.
- `src/pieces.mjs`: layouts. `src/kit.mjs`: colours, contacts, logo, QR.

## Credits

Type: Work Sans and Mukta, both under the SIL Open Font License (in `fonts/`). Enlarging: Real-ESRGAN (BSD). Cut-outs: BiRefNet (MIT). QR codes: qrcode-generator (MIT).
