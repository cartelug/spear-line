# January 2027 pack

**Long January. Short call.** December has been spent, the month feels endless, and everybody has a list. Every piece says one real need, in a customer's own words, and gives the number.

The words, dates and picture choices are in `plan.json` (edit them in `make_plan.py`). This file says how the pieces look and move.

## The rule that ties it together

One gold line runs through every piece and enters and leaves at the same height, so any two pieces join. In each picture it becomes something real: the strap, the string, the edge of the road, the washing line. In the daily pieces it also counts the month: a small gold bead sits on the line at day/31 of the way across. The line never sits on a face and never crosses the number.

## 1. The big film: "Inside the number" (60 s, 1080 x 1920, 60 fps)

One camera move that never cuts. The number is built from the 400 photographs, and the camera falls into it.

| Time | What happens |
| --- | --- |
| 0 to 6 s | First frame: the wordmark at the top, +256 708 735 878 stacked huge in solid gold on navy. The digits fill with tiny moving photographs, staying bright enough to read. "Call or WhatsApp". The number holds, fully readable, for all six seconds |
| 6 to 8 s | A slow push that gathers speed into the 0 of 708. One photograph grows to fill the screen |
| 8 to 44 s | Nine worlds, four seconds each (`hero` in `plan.json`). Each opens on a picture with a hole in it: a window, a windscreen, a container door, a mirror, an empty page. The camera goes through the hole into the next picture, and the need appears in the customer's words. The gold line leads the way in |
| 44 to 48 s | The camera pulls back out through all nine in one breath, fast but smooth, until the photographs are digits again |
| 48 to 60 s | The number lands, huge and gold. Wordmark, "One line. More possibilities.", then +211 920 998 562, spearline.africa, enquiries@spearline.africa and the small print. The number holds for at least eight seconds. The last frame matches the first, so it loops |

How to make it smooth:

- Zoom in log space, `scale = a * (b / a) ** p`, with one continuous speed curve for the whole dive. No stop between worlds, only a gentle ease while there are words to read.
- Give each picture depth (Depth Anything V2) so the near things pass the camera before the far things. `../name-it/src/living.py` already does this.
- Paint the next picture inside the hole from the moment the hole is visible, matched in light and blur, so there is never a pop or a cross-fade.
- Motion blur on every fast stretch: 8 or more sub-frames.
- At most three bright flashes in any second, for viewers with epilepsy. The film needs none.

Also cut: 30 s (four worlds), 15 s (number, one world, number) and 6 s (number only, with the digits alive), each starting and ending on the number.

## 2. Short films (1080 x 1920, and 1080 x 1350 where it costs little)

Each starts with the wordmark on frame 1 and the number within the first second, and ends on a number card held for three seconds or more.

- **Eight stories, 15 s** (`stories`). Five pictures, three short lines, one small joke. The gold line passes from picture to picture through a matching shape: the string becomes the road, the road becomes the shelf edge.
- **Eight before-and-afters, 8 s** (`before_after`). The gold line crosses once and the second picture is there behind it. Two words in all.
- **Nine division films, 12 s** (`divisions`). Six pictures on the beat. These use the headlines already on the printed posters, so the wall and the phone match.
- **Thirty-one daily films, 8 s** (`days`). The day's picture moving with depth, the headline, the bead sliding to today's place, the number.

## 3. Stills

- **31 daily posts** (1080 x 1350) and **31 daily statuses** (1080 x 1920).
- **12 A3 posters**: a campaign poster, plus the 11 days in `posters_from_days`. Same sheet as `../print/`.
- **A wall calendar for 2027**, A3, all twelve months, number huge at the bottom, one line running through the year. People keep a calendar for twelve months, so this piece may work hardest. Mark only public holidays you have checked against an official source.
- **A January calendar**, A4 and 1080 x 1350, with the line running through all 31 days.
- **An A5 flyer** for the campaign, with the fill-in back from `../print/`.
- **12 WhatsApp stickers**, 512 x 512 WebP with a clear background, under 100 KB each: people cut from the pictures with two or three words ("Send the list.", "Eleven tonnes?", "Still talking.", "Name it.").
- **Covers**: Facebook, a WhatsApp profile picture made from the seal, and a 1920 x 1080 slide for shop screens.

## 4. Sound

- "Savana" by Mixkit is used in the older films. Give the big film its own track: a free one whose licence allows online ads, or one made in code. A phone ring that turns into the rhythm would suit it.
- Every whoosh and hit sits on the measured beat. Master to -14 LUFS and no higher than -1 dBTP.
- Films must still work with the sound off.

## 5. House rules

- Logo first and at the top. It may be gold, black or white only, never redrawn, stretched or cropped. Files are in `assets/`.
- **+256 708 735 878** is the biggest thing after the headline, always. South Sudan is +211 920 998 562.
- Colours: abyss #061F30, navy #082F47, gold #EB9122, light gold #F6AD46, paper #FBF8F2, ink #162C39. Type: Work Sans for headlines, Mukta for the rest (`../print/fonts/`).
- Sentence case. No tracked capitals, no emoji.
- No promises about delivery times, prices, stock or results. No loan offers. No invented reviews: the lines are requests, not testimonials.
- Small print on every piece with a picture: "Illustrative image. Scope, pricing and arrangements are confirmed in writing. Spear Line Global Limited."
- The Bar "opens in 2027", and no alcohol is shown.
- No copy of WhatsApp, or of any phone maker's call screen. No other company's logo.
- Do not use the founder's AI portraits (Joh Ayom): they await approval.
- 26 January is a public holiday in Uganda. Keep that day's piece friendly and out of politics, and don't state opening hours.
- Keep words inside x 60 to 920 and y 200 to 1480 on 1080 x 1920, clear of app buttons.

## 6. The pictures

There are 400, made from `../image-prompts/`. `shots.json` there says what each number should show. They are not in this repository, and the full-size set should stay out of it: it is about 1 GB.

- File names may not carry the shot numbers. Make contact sheets, look at them, and match by what is in the picture. Record the result in `picks.json`.
- Turn down any picture with wrong hands or faces, garbled writing, a real brand or number plate, or alcohol. Use the spare shots in `plan.json`.
- AI pictures of people must not be passed off as real customers. Switch on the "AI-generated" label when posting to TikTok, Facebook and Instagram.
- Most pictures are smaller than the screen or the sheet. Enlarge the chosen ones with Real-ESRGAN before use.
