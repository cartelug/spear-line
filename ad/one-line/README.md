# Spear Line: "One Line" (vertical ad)

A 60-second vertical ad for TikTok, Instagram Reels, YouTube Shorts and WhatsApp, plus a 16-second cut-down. Unlike the two motion-graphics films in `ad/`, it's cut from real footage: 25 licensed clips and five of the site's own images, graded to one look and edited to a 120 BPM track. Every cut lands on the beat.

| File | What it's for |
| --- | --- |
| `spear-line-one-line-60s-tiktok-1080x1920.mp4` | The film: 1080 × 1920, 60 fps, 60 s, H.264 at 8 Mbps with 256 kbps AAC, about −14 LUFS. For TikTok, Reels, Shorts, Facebook and paid social. |
| `spear-line-one-line-60s-whatsapp-720x1280.mp4` | The same film at 720 × 1280, 30 fps and 15 MB, to send in chats and post to WhatsApp Status. |
| `spear-line-one-line-16s-1080x1920.mp4` | A 16-second cut: the brand card, then the drop, the wordmark and the call to action. Use it for Stories, Status and pre-roll, or anywhere 60 seconds is too long. |
| `poster.jpg` | Cover still (the wordmark at 52.8 s). |
| `CREDITS.md` | Every clip, the music and the sound effects, with what their licences allow. |
| `src/` | The build: compositor, edit list, grade, sound and encode scripts. |

## The idea

The brand line, "One line. More possibilities.", is made literal: a gold line runs through the whole film.

- **The brand card** opens on it: the line drops and collapses into the wordmark, then underlines the phone number.
- **The hook** is a hairline through it.
- **The roads:** the line lands on the centre line of real roads and bridges, and every shot is reframed so that it never breaks across a cut.
- **The divisions:** it becomes the route bar that carries the seven divisions.
- **"ONE / LINE.":** it splits the screen.
- **The drop:** it runs through the drop montage.
- **The wordmark:** it collapses into the wordmark.
- **The end card:** it underlines the phone number.

The film opens on the company itself, for four seconds, so anyone who swipes away early still knows who it was and how to reach them: the Spear Line wordmark, "Trading · Supply · Logistics" and spearline.africa, then a call card where +256 708 735 878 dials in digit by digit and holds for over two seconds. The small white wordmark then stays in the corner through the hook and the roads.

The hook then starts from the viewer's need. Seven questions in three and a half seconds: need a vehicle? Building materials? Food and beverages? Cargo moved? A property? A website? Fitness? Viewers recognise their own need before they know who's asking. Then comes the answer: one company, one line.

## Running order

| Time | Beat |
| --- | --- |
| 0–4 s | The company first: the gold line collapses into the wordmark over a city at night and a light sweeps across it. "Trading · Supply · Logistics" and spearline.africa rise in, then a call card: "Call or WhatsApp", the number dialling in, the gold line underlining it. Doors close on it. |
| 4–7.5 s | The doors open on the hook: "NEED…" and seven questions on seven shots, one per beat. |
| 7.5–8 s | "ONE / LINE." on black as the gold line drops down the screen. |
| 8–14 s | The line rides real roads and bridges, shot to shot: "Trading." "Supply." "Logistics." "One company. More ways forward." |
| 14–42 s | The seven divisions, four seconds each. The first shot shows the number and name; the second shot shows the description from the site. A route bar along the top fills one stop per division. A freeze-frame hits the beat at 25.5 s, and hospitality carries "Opening 2027". |
| 42–46 s | The human moment: one man on his phone. "More than the next transaction." "It's understanding the job behind it." |
| 46–47 s | Strobe: eight shots in one second. |
| 47–48 s | "ONE" and "LINE." on black, on two drum hits. |
| 48–50 s | The drop: eight shots in two seconds, with the gold line through all of them. |
| 50–54 s | The line collapses into the wordmark over a city at night: "One line. More possibilities." "Trading, supply & logistics". |
| 54–60 s | "Tell us what you need." Call or WhatsApp +256 708 735 878 (typed in on the beat), +211 920 998 562, enquiries@spearline.africa, spearline.africa, then the fine print. |

The 16-second cut joins the four-second brand card to the drop at 48 s. Both sides of the join are bar lines, so the music carries straight on.

## Copy and claims

The copy comes from the site (`content/site.mjs`, `site-config.js`): the division names and descriptions, "One company", "More ways forward", "More than the next transaction", "Tell us what you need", the tagline and the contact details. The hook's questions name services the site lists, including logistics and websites. Nothing promises delivery times, prices or stock. The fine print reads: "Illustrative footage. Enquiry-led: scope, pricing and arrangements are confirmed in writing. Spear Line Global Limited."

The footage and stills are illustrative. They're stock clips and AI-generated site images, not records of Spear Line staff, stock, vehicles or premises.

The end card shows spearline.africa. Check that the site is live at that address before running paid ads.

## Safe zones

Headlines, the division names and the contact card stay within x 60–920 and y 200–1480 of the 1080 × 1920 frame. That keeps them clear of the buttons down the right-hand side of TikTok and Reels, the caption and music bar at the bottom, and the progress bar at the top of WhatsApp Status. Only the line of fine print sits lower.

## Where it can run

The music licence limits where the film can run: **anywhere online, including paid TikTok, Meta and YouTube ads, but not TV or radio**. Don't register the film or its music with Content ID or any other rights-management service. If a platform raises a claim on the music, forward the details to team@mixkit.co. `CREDITS.md` has the details.

## How it's made

- **Footage:** vertical originals where they exist. 4K horizontal aerials are reframed to 9:16, with the crop placed so that the road's centre line sits under the gold line.
- **Grade:** one 33-point 3D LUT (`src/mklut.py`), applied to every shot as it's extracted. It gives teal-navy shadows and warm gold highlights, pulls greens towards olive and skies towards the brand's ocean blue, warms oranges and skin towards the brand gold, mutes magentas, and lifts the blacks slightly towards navy.
- **Type:** `ASSETS.md` records the site's own fonts (MTN Brighter Sans and Sky Text) as licensed for web use, and a web licence doesn't usually cover video. So the film uses open-licence fonts that match them, all under the SIL Open Font License, with their licences in `fonts/`:
  - Work Sans Bold for the headlines and numbers.
  - Mukta Light for the small text.
  - Mukta Regular for the fine print, which stays legible at 720p.

  They were picked from 108 open-licence families by measuring how closely each one's letters overlap the original's at the same cap height, then checked by eye on real frames. The `@font-face` rules in the compositor scale each font to the cap height of the one it replaces and keep that font's line spacing, so every line sits where the layout put it.
- **Compositor:** `src/compositor.html` draws any moment of the film from `window.__render(t)`. It renders at 60 fps, so type, the gold line and every push-in move smoothly; the footage keeps its own 24 fps. The edit list keeps the film's own clock, with the brand card at −4 to 0 s; the compositor and `mix.py` map the ad's clock onto it (see `edl.py`). It draws the footage frame, type, gold line, route bar, light leaks, flashes and grain. It resolves once every image has decoded, so each frame is exact. `src/render.cjs` captures all 3,600 frames with headless Chromium.
- **Sound:**
  - `musicedit.py` cuts three passages of the track on its beat grid, joined at 46 s and 54 s, so the film ends on the track's own final hit.
  - `mix.py` places 16 sound effects at exact times and ducks the music under the big hits.
  - `master.py` limits the mix and builds the 16-second cut.
- **Encode:** `src/encode.sh` runs two-pass H.264 at 60 fps (30 fps for WhatsApp, with `OFPS=30`) with BT.709 colour tags and fast-start, so the files play as soon as they start downloading.

## Rebuilding

The clips, music and sound effects aren't in the repository: the licences don't allow passing them on as files on their own. Fetch them from Mixkit first, using `CREDITS.md`:

- **Clips:** save each to `src/clips/{id}.mp4` at 1080p, or at 4K where marked.
- **Sound effects:** save each to `src/sfx/{id}.mp3`. Find them by title on mixkit.co/free-sound-effects.
- **Music:** save "Savana" to `src/savana.mp3`.

Then, from `ad/one-line/src` (needs Python 3 with numpy, soundfile and Pillow, plus ffmpeg, Node and Playwright):

```bash
ffmpeg -i savana.mp3 -ar 48000 -ac 2 -c:a pcm_f32le savana.wav
```

```bash
python3 mklut.py spear.cube && python3 edl.py && python3 extract.py
```

`extract.py` writes about 340 MB of graded frames to `frames/`.

Start the local server in a second terminal (it serves `ad/` on port 8766; set `PORT` to change it), then render. You can open `http://localhost:8766/one-line/src/compositor.html?t=48.5` to see any moment.

```bash
node serve.mjs
```

```bash
node render.cjs
```

```bash
python3 musicedit.py && python3 mix.py && python3 master.py
```

```bash
./encode.sh 'out/f%04d.jpg' limited.wav spear-line-one-line-60s-tiktok-1080x1920.mp4 1080x1920 8000 256 pass-tiktok
```

```bash
./encode.sh 'out16/f%04d.jpg' limited16.wav spear-line-one-line-16s-1080x1920.mp4 1080x1920 9000 256 pass-16s
```

```bash
OFPS=30 ./encode.sh 'out/f%04d.jpg' limited.wav spear-line-one-line-60s-whatsapp-720x1280.mp4 720x1280 1850 128 pass-whatsapp
```

Rendering takes about seven minutes on four browser pages (`node render.cjs 4`). To change the edit, edit `edl.py` (shots, sources, crops and speeds) and the timings in `compositor.html`, then rerun from `edl.py`. `extract.py` skips shots it has already extracted unless you pass `--force` or name the shots.
