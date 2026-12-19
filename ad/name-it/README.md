# Spear Line: "Name It" (vertical ad)

A 60-second vertical ad for TikTok, Instagram Reels, YouTube Shorts and WhatsApp, plus a 16-second cut. A man on the phone names what he needs, and the country moves behind him. The company and the number come first: the wordmark is on screen from the first frame, and +256 708 735 878 rolls in within half a second and stays big for six seconds. It then tucks up into one line that stays until 12 s, and comes back big for the last five seconds.

Nearly every picture is one of the site's own photographs, brought to life as a moving shot, so the film shows East African places, roads, markets and people throughout.

| File | What it's for |
| --- | --- |
| `spear-line-name-it-60s-1080x1920.mp4` | The film: 1080 × 1920, 60 fps, 60 s, H.264 with AAC sound, mastered to −14 LUFS. TikTok, Reels, Shorts, Facebook and paid social. |
| `spear-line-name-it-60s-whatsapp-720x1280.mp4` | The same film at 720 × 1280 and 30 fps, under 16 MB, to send in chats and post to WhatsApp Status. |
| `spear-line-name-it-16s-1080x1920.mp4` | A 16-second cut: the caller and the number, then the wordmark and the end card. Stories, Status and pre-roll. |
| `poster.jpg` | Cover still. |
| `CREDITS.md` | Every photograph, clip and the music, with what their licences allow. |
| `docs/` | The shot list and the critique log. |

## Running order

| Time | Beat |
| --- | --- |
| 0–6 s | **The caller.** A man on the phone in front of Kampala at dusk. The gold wordmark and "Trading · Supply · Logistics" at the top. A navy sheet rises with the gold line drawing across it: "Call or WhatsApp", +256 708 735 878 rolling in like an odometer, spearline.africa. The music is heard as if down the line. |
| 6–12 s | **"Name it."** The number tucks into one line. Every two seconds the world behind him changes to what he's asking for: a vehicle, materials, food supply, cargo moved, a property, a workout. |
| 12–14 s | **"One call. One line."** The gold line drops down the frame and a road at sunrise wipes in behind it. |
| 14–42 s | **The seven divisions**, four seconds each: the number rolls on, the name rises in over a rack focus, and a gold line wipes to the description. A route bar fills one stop per division. Division 06 carries "Opening 2027". |
| 42–48 s | **The human moment.** "More than the next transaction." Then a gold line wipe to a trader laughing: "It's understanding the job behind it." The push-in speeds up into the drop. |
| 48–52 s | **The drop.** Eight shots in four seconds, one per beat, with the gold line through all of them. The film's one full flash is on the drop. |
| 52–55 s | **The wordmark** rises out of the line over the river at sunset: "One line. More possibilities." |
| 55–60 s | **The caller again.** A gold line wipe back to him over the city. The wordmark glides to the top and the sheet returns: "Tell us what you need.", the number rolling in again and holding to the end, +211 920 998 562, enquiries@spearline.africa, spearline.africa and the fine print. |

The 16-second cut joins the first 8 seconds to the last 8. Both sides of the join are bar lines, so the music carries straight on.

## Copy and claims

The copy is the site's own (`content/site.mjs`, `site-config.js`). Nothing promises delivery times, prices or stock. The fine print reads: "Illustrative footage. Enquiry-led: scope, pricing and arrangements are confirmed in writing. Spear Line Global Limited." The sheet that holds the number is drawn for the film and doesn't imitate any app's call screen.

Check that spearline.africa is live before running paid ads.

## Safe zones

Headlines, the number and the contact lines stay within x 60–920 and y 200–1480 of the 1080 × 1920 frame, clear of the TikTok and Reels buttons, captions and the WhatsApp Status progress bar. Only spearline.africa in the opening sheet and the fine print sit lower.

## Where it can run

The music licence limits the film to **online use, including paid TikTok, Meta and YouTube ads, but not TV or radio**. Don't register the film or its music with Content ID or any other rights-management service. See `CREDITS.md`.

## How it's made

The film is a canvas animation that's a pure function of time: `window.seek(t)` in `film.js` paints any frame exactly. It's rendered with the Motion Reel toolchain (Playwright and Chromium, 60 fps, with sub-frame motion blur on every whip, wipe and roll).

- **Moving shots from photographs** (`src/living.py`): each photograph is upscaled ×2 with Real-ESRGAN and given a depth map by Depth Anything V2. Each frame is then a backward warp of the photograph: a dolly, truck, rise or orbit in which every pixel moves according to its depth, so the foreground slides over the background as it would with a real camera. The push-in is fitted per shot so the frame never leaves the photograph.
- **The caller** (`src/key.py`, `src/build.py`): Mixkit 28286 is keyed off its green screen with a despill. It's graded with the film's look and tracked so he stays framed, then saved as frames with transparency that `film.js` draws over the scene.
- **Grade:** every shot goes through the same 3D LUT as the other films (`src/mklut.py`). `src/grade.py` expands it into a full lookup table so the Python builds match ffmpeg's.
- **Sound:** `src/score.py` edits the track and writes the beat grid (`beats.json`). Every visual accent in `film.js` (`HITS`) has its own synthesised sound. The mix is mastered to −14 LUFS and −1 dBTP, and goes into the files 1 dB lower (2 dB for WhatsApp) so the AAC encode can't clip.
- **Encode:** `src/deliver.sh` makes the three files: two-pass H.264 with BT.709 tags and fast-start.

## Rebuilding

The clips, the music and the models aren't in the repository. Fetch them first:

- the two Mixkit clips in `CREDITS.md` to `name-it/clips/{id}.mp4`;
- "Savana" decoded to `name-it/audio/savana.wav` (`ffmpeg -i savana.mp3 -ar 48000 -ac 2 -c:a pcm_f32le savana.wav`);
- Real-ESRGAN x2plus as ONNX (input `input`, 64 × 64 tiles) to `name-it/models/esrgan/model.onnx`, and Depth Anything V2 Small as ONNX (`onnx-community/depth-anything-v2-small`, `onnx/model.onnx`) to `name-it/models/depth/model.onnx`.

You need Python 3 with numpy, scipy, soundfile, opencv-python and onnxruntime, plus ffmpeg, Node, Playwright and the Motion Reel scripts (`<skill>` below is their folder). Prepare each photograph once (about a minute each on a laptop CPU), from `ad/name-it/src`:

```bash
for f in ../../img/*.webp; do n=$(basename $f .webp); python3 living.py prep $f ../assets/living/$n; done
```

```bash
python3 mklut.py spear.cube && python3 build.py && python3 score.py
```

Then from `ad/`:

```bash
node <skill>/scripts/render.mjs --film name-it --format 9x16 --video-only
```

```bash
node <skill>/scripts/sfx.mjs name-it && node <skill>/scripts/mix.mjs name-it
```

```bash
name-it/src/deliver.sh
```

Open `name-it/index.html` through a local server (from `ad/`) to scrub the film in a browser.
