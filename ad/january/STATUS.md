# January 2027 pack: where it stands

Updated 29 December 2026. A new chat can carry on from here: read `BRIEF.md`, `plan.json`, then this file.

| Part | State |
| --- | --- |
| A. The big film | **Done.** 60 s, 30 s, 15 s, 6 s and a WhatsApp copy (14.5 MB) are in "Spear Line January / Films" on the Desktop. All pass `src/check_films.py`. Being drawn once more with a clearer logo and number over bright pictures, and without the mirrored man at the edge of the class scene. |
| B. 31 posts, 31 statuses | **Done.** In "Spear Line January / Daily" on the Desktop and in `daily/` here. |
| C. 56 short films | **Done.** 8 stories (15 s), 8 before-and-afters (8 s), 9 divisions (12 s) and 31 daily films (8 s), all 1080x1920, all checked and on the Desktop (`Films`, `Daily`). Not made: 1080x1350 versions of the films. |
| D. Posters, calendars, flyer, stickers, covers | **Done.** 12 A3 posters, 2027 wall calendar (A3), January calendar (A4 and 1080x1350), A5 flyer, 12 stickers, page cover, WhatsApp profile picture and shop-screen slide. PDFs with 3 mm bleed are on the Desktop (`Posters`, `Print`, `Stickers`); pictures of them are in `print/` and `stickers/` here. All pass `src/check_print.py`, every QR code included. |
| E. New pictures in `ad/print` | **Done.** Fitness, bar and finance have better pictures in every format; every flyer back now carries the logo; the leaflet uses the new pictures. All PDFs pass `ad/print/src/check.py`. Copies are on the Desktop. |
| F. `POSTING.md` | **Done.** Every file it names is on the Desktop. `Captions.txt` and `Posting plan.md` are there too. Change words in `captions.json` or `src/posting_head.md`, then run `src/posting.py`. |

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
$P src/repair.py $PIC $W                                    the two retouched pictures
$P src/stills/cut.py $PIC $W                                people cut-outs, after `prep.py matte`
$P src/stills/mosaic.py $PIC $W  and  node src/stills/print.mjs $PIC $W <out-dir>   posters, calendars, flyer, covers
$P src/stills/stickers.py cut|finish …                      stickers (see the top of the file)
$P src/posting.py <Desktop folder>                          POSTING.md, Captions.txt, and a list of missing files
$P src/check_print.py <Desktop folder>                      size, bleed, fonts, sharpness and QR codes of every still
$P src/deliver.py <rendered films> <Desktop folder>          checks the short films, softens peaks that are too loud, copies the good ones
$P src/check_films.py <files>                               size, length, sound, black or frozen frames, flashes
```

`h264_qsv` with look-ahead hangs on this chip; the scripts use it without.
