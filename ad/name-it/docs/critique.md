# NAME IT: critique log

Scores are 1–10 on the Motion Reel rubric: hook, readability at phone size, motion quality, variety, brand accuracy, sound sync.

## Round 1: first full contact sheet (every 2 beats) and phone sheets

| Hook | Readability | Motion | Variety | Brand | Sync |
| --- | --- | --- | --- | --- | --- |
| 8 | 6 | 8 | 9 | 8 | 7 |

What works: the keyed caller sits convincingly in front of the living city, with the key holding through his hair and hands. The number is readable from 0.6 s. The living stills move like real dolly and truck shots, with parallax and no tearing.

Worst three:
1. During the gold line wipe back to the caller at 54.7 s, the bottom edge of his frame shows across his shirt before the sheet rises.
2. The end card's contact line (+211 and the email on one 32 px line) is unreadable at phone size, and the caller sits small and off to the right with empty space around him.
3. "It's understanding the job behind it." (60 px Mukta Light) is too thin to read on a phone, and "More than the next transaction." sat across the night caller's chin.

Fixes: the end sheet is part of the scene the wipe reveals, so his frame edge is never seen. The end card was rebuilt: the number and contacts on their own lines at 42 px, spearline.africa moved under the wordmark, and the caller drawn larger and centred. The human-moment type moved down to his shirt, and the second line is now 68 px Mukta Regular. Other changes: the brightest drop shot (41-dusk-loading) now lands on the drop instead of the night shot, the wordmark gets a deeper shade over the daylight scenes behind the caller, the NAME IT type is centred, and the tagline leaves when NAME IT arrives.

## Round 2: stills of every changed moment, transition strips

| Hook | Readability | Motion | Variety | Brand | Sync |
| --- | --- | --- | --- | --- | --- |
| 8 | 8 | 8 | 9 | 9 | 8 |

Strips checked: the number tucking into one line (5.65–6.25 s), a need swap behind the caller (6.8–7.1 s), the gold line dropping into the road (11.8–12.2 s), the road whipping into division 01 (13.6–14.2 s) and a division line wipe (23.6–24.4 s). All keep both shots on screen through the move, with no blank frames.

Worst three:
1. The sheet was empty for a fifth of a second at 6.0 s, between the number tucking up and NAME IT rising.
2. The gold line on the road vanished a moment before the whip into division 01.
3. Sync: the median offset between picture hits and sound onsets is 21 ms (about one frame at 60 fps). Most of the late-looking hits are whooshes, whose onset the detector finds at the start of the swell.

Fixes: NAME IT now rises at 5.93 s, overlapping the tuck. The road keeps its gold line through the whip. The whooshes are left as they are, because their swell is meant to lead the cut.

## Round 3: after the full render

| Hook | Readability | Motion | Variety | Brand | Sync |
| --- | --- | --- | --- | --- | --- |
| 8 | 8 | 8 | 9 | 9 | 8 |

The full render is 3,600 frames at 60 fps, exactly 60.000 s, with sub-frame motion blur, and took 42 minutes. Frames pulled from the mixed `final.mp4` at 0.5, 7.5, 13, 19, 35.5, 43.5, 46, 49, 53.5 and 59.5 s all match the contact sheet, so the encode has not changed the picture.

Sound: the master is −14.1 LUFS integrated and −1.3 dBTP. 23 of the 57 picture hits land within 20 ms of a sound onset, and the median offset is 21 ms.

Deliverables, all H.264 yuv420p with BT.709 primaries and AAC audio:

| File | Size | Frame rate | Video bitrate | Loudness | Peak |
| --- | --- | --- | --- | --- | --- |
| `spear-line-name-it-60s-1080x1920.mp4` | 62.8 MB | 60 fps | 8.4 Mb/s | −15.1 LUFS | −2.1 dB |
| `spear-line-name-it-60s-whatsapp-720x1280.mp4` | 15.1 MB, under WhatsApp's 16 MB | 30 fps | 2.0 Mb/s | −16.1 LUFS | −1.5 dB |
| `spear-line-name-it-16s-1080x1920.mp4` | 18.6 MB | 60 fps | 9.3 Mb/s | −15.9 LUFS | −1.2 dB |

The poster moved from 57 s to 3 s. At 57 s it caught the end number partway through its roll. At 3 s it shows the wordmark, the caller and the whole number.

Still open, for the next pass:
1. Whooshes register about a frame late, because the detector finds their onset at the start of the swell. That is intended, but the swells could be trimmed so the peak sits on the cut.
2. The WhatsApp copy at 30 fps blurs the whips more than the 60 fps master. A 60 fps copy at the same size would need a lower bitrate, and the type would soften.
3. The film is music and type only. A short voice line on the opening ("Name it.") would land the idea for viewers who watch with sound on.
