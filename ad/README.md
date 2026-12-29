# Spear Line: 60-second ad

"One line. More possibilities." A 60-second brand film built from the site's own copy, colours, fonts, wordmark and imagery.

- `spear-line-ad-60s.mp4`: the finished film, 1920 × 1080, 30 fps, with its soundtrack. Ready for YouTube, Facebook, LinkedIn, WhatsApp and screens.
- `index.html`: the same film as a playable web page (open it and press play). Its soundtrack is synthesised live in the browser.
- `poster.jpg`: a still for thumbnails.

## January 2027 pack (planned)

`january/` holds the plan for "Long January. Short call.": a line and a picture for all 31 days, scripts for the films, and `PROMPT.md`, the message to paste into Claude Code on the PC where the 400 pictures are.

## Posters, flyers and social pictures

`print/` holds the "One line" print set: 11 A3 posters, 8 two-sided A5 flyers, a folded leaflet, a tear-off notice, a business card, a sticker, a roll-up, a vinyl banner and two billboards as print-ready PDFs, plus 11 feed posts and 11 WhatsApp statuses. See `print/README.md` for what to send to the printer.

## Image prompts

`image-prompts/SPEAR-LINE-IMAGE-PROMPT.txt` is one long prompt to paste into ChatGPT. It makes 400 candid pictures for future ads. See `image-prompts/README.md`.

## "Name It": the newest vertical ad (TikTok, Reels, Shorts, WhatsApp)

`name-it/` holds the newest film, a 60-second vertical ad with a 16-second cut. A man on the phone, keyed in front of Kampala at dusk, names what he needs, and the country moves behind him. The wordmark is on screen from the first frame, and +256 708 735 878 rolls in within half a second and stays big for six seconds, then on one line until twelve. It comes back for the last five. Nearly every picture is one of the site's own photographs turned into a moving shot with real depth (upscaled, given a depth map, then moved with a 2.5-D camera). The film runs through six needs, the seven divisions, a human moment and a drop, then the wordmark and the caller again. It's rendered at 60 fps with motion blur.

- `name-it/spear-line-name-it-60s-1080x1920.mp4`: TikTok, Reels, Shorts and paid social.
- `name-it/spear-line-name-it-60s-whatsapp-720x1280.mp4`: WhatsApp (under 16 MB).
- `name-it/spear-line-name-it-16s-1080x1920.mp4`: the 16-second cut.

Online use only (the music licence rules out TV and radio). See `name-it/README.md` and `name-it/CREDITS.md`.

## "The Call" (TikTok, Reels, Shorts, WhatsApp)

`the-call/` holds a 60-second vertical ad with a 16-second cut. It opens as an incoming call from Spear Line, with +256 708 735 878 rolling in on a call card and held on screen for over four seconds. The viewer "answers", and the film runs through what one call can get them: six needs, the seven divisions, a human moment, a drop, the wordmark, then the call again. It uses the same licensed footage, grade, fonts and track as "One Line", rendered at 60 fps with motion blur.

- `the-call/spear-line-the-call-60s-1080x1920.mp4`: TikTok, Reels, Shorts and paid social.
- `the-call/spear-line-the-call-60s-whatsapp-720x1280.mp4`: WhatsApp (under 16 MB).
- `the-call/spear-line-the-call-16s-1080x1920.mp4`: the 16-second cut.

Online use only (the music licence rules out TV and radio). See `the-call/README.md` and `the-call/CREDITS.md`.

## "One Line": the footage cut (TikTok, Reels, Shorts, WhatsApp)

`one-line/` holds a third film. It's a 60-second vertical ad, with a 16-second cut-down, edited from real footage rather than motion graphics. It uses 25 licensed stock clips and five of the site's images, graded to one look and cut on the beat of a licensed house track. It opens on the company (wordmark, web address and number) so viewers who skip still know who it was. A gold line runs through every shot. Its lettering is set in open-licence fonts (Work Sans and Mukta) that closely match the site's own.

- `one-line/spear-line-one-line-60s-tiktok-1080x1920.mp4`: TikTok, Reels, Shorts and paid social.
- `one-line/spear-line-one-line-60s-whatsapp-720x1280.mp4`: WhatsApp (15 MB).
- `one-line/spear-line-one-line-16s-1080x1920.mp4`: the 16-second cut.

Its music is licensed for online use only, so the film can't run on TV or radio. The running order, credits, licence limits and rebuild steps are in `one-line/README.md` and `one-line/CREDITS.md`.

## Vertical cut (TikTok, Reels, Shorts, WhatsApp Status)

- `spear-line-ad-tiktok-1080x1920.mp4`: 9:16, full quality, for TikTok, Instagram Reels and YouTube Shorts.
- `spear-line-ad-whatsapp-720x1280.mp4`: the same film under 16 MB, so WhatsApp sends it without crushing it.
- `vertical.html`: the playable page.

It's not a crop: it's built as a feed, where each scene swipes up like the next post. It opens on a one-second hook ("One line." slashed by the gold line, then a photo strobe), then the line climbs a road to the sun past three stops. Three gold-block word reveals follow, then the seven divisions as story cards with a progress bar, a three-column montage, and a call to action led by WhatsApp. Key text stays inside the area that TikTok and WhatsApp buttons and captions don't cover (x 60–900, y 200–1490).

## Running order

| Time | Scene |
| --- | --- |
| 0–5 s | A gold dot draws the route line through three stops: "Every road starts with a single line." |
| 5–10 s | The line opens onto a highland road: "One line. More possibilities." |
| 10–16 s | Three fast cuts: the right vehicle, the supplies you need, a clear way to get there |
| 16–44 s | The seven divisions, one stop each on a single route bar |
| 44–50 s | Montage: "Seven divisions. One conversation." The grid collapses into the line |
| 50–55 s | The line draws the Spear Line wordmark |
| 55–60 s | Call to action: spearline.africa, phone and WhatsApp numbers, email |

## Re-rendering

The film is a pure function of time (`window.__render(t)`), so every frame is exact. Open `index.html?capture&t=12.5` to see any moment. To export, step `__render` through 1,800 frames at 30 fps in a headless browser, take `window.__audio()` (a WAV, base64) for the soundtrack and mux both with ffmpeg.

Contact details match `site-config.js`. The imagery is AI-generated and illustrative, and the end card says so.
