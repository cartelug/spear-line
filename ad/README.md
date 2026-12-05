# Spear Line: 60-second ad

"One line. More possibilities." A 60-second brand film built from the site's own copy, colours, fonts, wordmark and imagery.

- `spear-line-ad-60s.mp4`: the finished film, 1920 × 1080, 30 fps, with its soundtrack. Ready for YouTube, Facebook, LinkedIn, WhatsApp and screens.
- `index.html`: the same film as a playable web page (open it and press play). Its soundtrack is synthesised live in the browser.
- `poster.jpg`: a still for thumbnails.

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
