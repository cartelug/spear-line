# January 2027 pack: where it stands

Updated 29 December 2026. A new chat can carry on from here: read `BRIEF.md`, `plan.json`, then this file.

| Part | State |
| --- | --- |
| A. The big film | **Done.** 60 s, 30 s, 15 s, 6 s and a WhatsApp copy (14.5 MB) are in "Spear Line January / Films" on the Desktop. All pass `src/check_films.py`. To do: draw them once more with the darker top (`Film.shade`), so the logo stands out against the white sky of the house scene. |
| B. 31 posts, 31 statuses | Templates and art direction done (`src/stills/daily.mjs`, `art.json`). To do: people cut-outs, last look, final draw. |
| C. 56 short films | Engine written (`src/film/shorts.py`, `shorts.json`). To do: look at each one, then render. |
| D. Posters, calendars, flyer, stickers, covers | Not started. |
| E. New pictures in `ad/print` | Not started. |
| F. `POSTING.md` | Not started. |

## How to run it

Everything heavy lives outside git, in `C:\Users\shyak\spear-line-tools` (`venv`, `node`, `models`, `work`). The 400 pictures are in `dpsealrien\Spear-Line-pictures-unzipped` on the Desktop. Run one heavy job at a time: the PC has two cores and a small graphics chip.

```
P=C:/Users/shyak/spear-line-tools/venv/Scripts/python.exe   W=C:/Users/shyak/spear-line-tools/work   PIC=<the 400 pictures>
$P src/prep.py $PIC $W <models> up|depth|matte 2 73 …       enlarge, measure depth, cut people out (skips what is there)
$P src/film/make.py $W $W/out 60 30 15 6 whatsapp           the big film, all versions
node src/stills/daily.mjs $PIC $W <out-dir> both            31 posts and 31 statuses
node src/stills/daily.mjs $PIC $W $W/layers layers          the parts the daily films need
$P src/film/shorts.py $W $PIC sheet day-02 look.jpg 24      a contact sheet of one short film
$P src/film/shorts.py $W $PIC render <out-dir> all          all 56 short films
$P src/check_films.py <files>                               size, length, sound, black or frozen frames, flashes
```

`h264_qsv` with look-ahead hangs on this chip; the scripts use it without.
