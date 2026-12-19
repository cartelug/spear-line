# NAME IT: shot list

60 s, 9:16, 1080 × 1920 at 60 fps. 120 BPM: a beat (u) is 0.5 s, a bar is 2 s. 120 beats.
The music is the same edit of Mixkit's "Savana" as THE CALL (`src/score.py`): low-passed until 6 s, the drop at 48 s.

The idea: a man on the phone names what he needs, and the country moves behind him. The number is on screen from the
first second, big for six seconds, then tucked into one line that stays until 12 s; it comes back big for the last five.

Every background is one of the site's own photographs made into a moving shot ("living stills", `src/living.py`):
upscaled ×2 with Real-ESRGAN, given a depth map by Depth Anything V2, then moved with a 2.5-D camera (near things move more
than far ones). The caller is Mixkit 28286, keyed off its green screen, graded and tracked (`src/key.py`, `src/build.py`).
One more Mixkit clip (39808, a man on a call at night) opens the human moment.

| Beats | Time | Shot | Picture | Type | Transition / sound |
| --- | --- | --- | --- | --- | --- |
| 0–12 | 0–6 s | `city` + `caller` | The caller, on the phone, in front of Kampala at dusk (soft focus, slow push-in). Gold wordmark top, tagline. The navy sheet rises with the gold rule drawing across. | CALL OR WHATSAPP · +256 · 708 735 878 rolls in like an odometer, gold underline · spearline.africa | Two-tone "line connects" blip, wordmark sub. Music low-passed, opening at 6 s. |
| 11.4–12.1 | 5.7–6.05 s | | The number tucks up into one small line at the top of the sheet and stays. | +256 708 735 878 | whoosh |
| 12–24 | 6–12 s | `n1`–`n6` behind `caller` | The world behind him changes every bar: a vehicle, building materials, produce, a truck, a property, a track at sunrise. Whips on odd bars, gold line wipes (behind him) on even bars. | NAME IT. / A VEHICLE. MATERIALS. FOOD SUPPLY. CARGO MOVED. A PROPERTY. A WORKOUT. | sub on NAME IT., whoosh / click per need |
| 23.7–28 | 11.85–14 s | `road` | The gold line drops down the frame and a road at sunrise wipes in behind it (13-mobile-hero, push-in). | ONE CALL. / ONE LINE. | thuds on 24 and 26 |
| 28–84 | 14–42 s | `d1a`…`d7b` | The seven divisions, 8 beats each: A shot with a rack focus in, gold line wipe to B. Whips between divisions. Route bar, division number reel, name, description. | Division names and descriptions from the site; OPENING 2027 on division 06 | whoosh, tick, wipe per division |
| 84–90 | 42–45 s | `hu1` | A man on a call at night (Mixkit 39808). | MORE THAN THE / NEXT TRANSACTION. | whoosh, tok |
| 90–96 | 45–48 s | `hu2` | Gold line wipe to a market trader laughing (60-market-laugh), push-in accelerating into the drop. | It's understanding the / job behind it. | wipe, tok, riser |
| 96–104 | 48–52 s | `m0`–`m7` | The drop: eight living stills, one per beat, strong moves, whips; the gold line runs through all of them. The film's one flash. | | impact, whooshes |
| 104–109.4 | 52–54.7 s | `river` | The line turns horizontal and the wordmark rises out of it over the river at sunset; light sweep. | ONE LINE. / MORE POSSIBILITIES. | impact, bell |
| 109.4–120 | 54.7–60 s | `city2` + `caller` | Gold line wipe back to the caller over the city; the wordmark glides to the top; the sheet rises again. | TELL US WHAT YOU NEED. · CALL OR WHATSAPP · +256 708 735 878 (rolls at 56 s, holds) · +211 920 998 562 · enquiries@spearline.africa · spearline.africa · fine print | whoosh, type, underline bell |

Safe zone: headlines, the number and the contacts stay inside x 60–920, y 200–1480. Only spearline.africa (in the
opening sheet) and the fine print sit lower.
