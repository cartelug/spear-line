# Spear Line: 60-second ad

"One line. More possibilities." A 60-second brand film built from the site's own copy, colours, fonts, wordmark and imagery.

- `spear-line-ad-60s.mp4`: the finished film, 1920 × 1080, 30 fps, with its soundtrack. Ready for YouTube, Facebook, LinkedIn, WhatsApp and screens.
- `index.html`: the same film as a playable web page (open it and press play). Its soundtrack is synthesised live in the browser.
- `poster.jpg`: a still for thumbnails.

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
