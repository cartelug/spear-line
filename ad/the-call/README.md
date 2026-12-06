# Spear Line: "The Call" (vertical ad)

A 60-second vertical ad for TikTok, Instagram Reels, YouTube Shorts and WhatsApp, plus a 16-second cut. It's built as a phone call: the film opens on an incoming call from Spear Line, with the number on screen from the first second and fully readable for over four seconds. Then the viewer "answers" and the film shows what the one call can get them.

| File | What it's for |
| --- | --- |
| `spear-line-the-call-60s-1080x1920.mp4` | The film: 1080 × 1920, 60 fps, 60 s, H.264 at 8 Mbps with 256 kbps AAC, about −15 LUFS with 1.5 dB of true-peak headroom. TikTok, Reels, Shorts, Facebook and paid social. |
| `spear-line-the-call-60s-whatsapp-720x1280.mp4` | The same film at 720 × 1280 and 30 fps, under 16 MB, to send in chats and post to WhatsApp Status. |
| `spear-line-the-call-16s-1080x1920.mp4` | A 16-second cut: the call, the answer, then the wordmark and the call again. Stories, Status and pre-roll. |
| `poster.jpg` | Cover still. |
| `CREDITS.md` | Every clip and the music, with what their licences allow. |
| `docs/` | The shot list and the critique log. |

## Running order

| Time | Beat |
| --- | --- |
| 0–6 s | **Incoming call.** The gold wordmark, "Trading · Supply · Logistics", and a call card over the city at night: "Call or WhatsApp", +256 708 735 878 rolling in like an odometer, spearline.africa. The handset rings every bar. At 5.3 s the "slide to answer" slider runs across, the gold trail runs out to the edges and the frame splits open. |
| 6–12 s | **"NEED…"** Six needs, one per bar: a vehicle, materials, food supply, cargo moved, a property, a workout. One continuous push-in, joined by push-throughs and gold line wipes. |
| 12–14 s | **"ONE CALL. ONE LINE."** The gold line drops onto the median of a highway seen from above and stays locked to it while the footage ramps from 30% to full speed. |
| 14–42 s | **The seven divisions**, four seconds each: the number rolls on, the name rises in over a rack focus, a gold line wipes to the description. A route bar fills one stop per division. Division 03's juice pour slows to 30% for one beat; division 06 carries "Opening 2027". Whips join the divisions. |
| 42–48 s | **The human moment.** "More than the next transaction." "It's understanding the job behind it." The camera tilts from his face to the phone in his hands, accelerating into the drop. |
| 48–52 s | **The drop.** Eight shots in four seconds, one per beat, with the gold line through all of them. The film's one full flash is on the drop. |
| 52–55 s | **The wordmark** rises out of the line over the city: "One line. More possibilities.", with a light sweep. |
| 55–60 s | **The call again.** The wordmark glides back to the top as the card returns: "Tell us what you need.", the number rolling in again and holding to the end, +211 920 998 562, enquiries@spearline.africa, spearline.africa and the fine print. |

The 16-second cut joins the first 8 seconds to the last 8. Both sides of the join are bar lines, so the music carries straight on.

## Copy and claims

The copy is the site's own (`content/site.mjs`, `site-config.js`). Nothing promises delivery times, prices or stock. The fine print reads: "Illustrative footage. Enquiry-led: scope, pricing and arrangements are confirmed in writing. Spear Line Global Limited." The call card is drawn for the film; it doesn't imitate WhatsApp or any phone's call screen.

Check that spearline.africa is live before running paid ads.

## Safe zones

Headlines, the number and the contact lines stay within x 60–920 and y 200–1480 of the 1080 × 1920 frame, clear of the TikTok and Reels buttons, captions and the WhatsApp Status progress bar. Only the fine print sits lower.

## Where it can run

The music licence limits the film to **online use, including paid TikTok, Meta and YouTube ads, but not TV or radio**. Don't register the film or its music with Content ID or any other rights-management service. See `CREDITS.md`.

## How it's made

The film is a canvas animation that's a pure function of time: `window.seek(t)` in `film.js` paints any frame exactly. It's rendered with the Motion Reel toolchain (Playwright and Chromium, 60 fps, with sub-frame motion blur on every whip, wipe and roll).

- **Footage:** `src/shots.json` lists every shot's clip, in-point and crop. `src/extract.py` cuts graded 1080 × 1920 frames to `assets/frames/`, through the same 3D LUT as "One Line" (`src/mklut.py`). The two slowed shots are motion-interpolated to 60 fps first. `film.js` loads frames as it needs them, and each frame waits until its images have decoded.
- **Motion:** closed-form springs for type and the number reels, log-space zooms, whips with both shots on screen, and line wipes along the brand's gold line.
- **Sound:** `src/score.py` edits the track and writes the beat grid (`beats.json`). Every visual accent in `film.js` (`HITS`) has its own synthesised sound, so the sound can't drift from the picture. The ring is a two-note trill in the track's key. The mix is mastered to −14 LUFS and −1 dBTP, and goes into the files 1 dB lower (2 dB for WhatsApp) so the AAC encode can't clip.
- **Encode:** `src/deliver.sh` makes the three files: two-pass H.264 with BT.709 tags and fast-start.

## Rebuilding

The clips and music aren't in the repository: the licences don't allow passing them on as files on their own. Fetch them from Mixkit first, using `CREDITS.md`: each clip to `the-call/clips/{id}.mp4`, and "Savana" decoded to `the-call/audio/savana.wav` (`ffmpeg -i savana.mp3 -ar 48000 -ac 2 -c:a pcm_f32le savana.wav`).

You need Python 3 with numpy, scipy, soundfile and Pillow, plus ffmpeg, Node, Playwright and the Motion Reel scripts (`<skill>` below is their folder). From `ad/the-call/src`:

```bash
python3 mklut.py spear.cube && python3 extract.py && python3 score.py
```

Then from `ad/`:

```bash
node <skill>/scripts/render.mjs --film the-call --format 9x16 --video-only
```

```bash
node <skill>/scripts/sfx.mjs the-call && node <skill>/scripts/mix.mjs the-call
```

```bash
the-call/src/deliver.sh
```

Open `the-call/index.html` through a local server (from `ad/`) to scrub the film in a browser.
