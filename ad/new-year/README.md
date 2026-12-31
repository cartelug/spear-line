# New Year film: "Ten things for 2027"

30 seconds, 1080x1920, 60 frames a second, one camera move without a cut. A sparkler burns "2026" away and then counts down a
shopping list, 10 to 1. Each number lights up on the beat and throws its light on the picture under it. After "1 call." the spark
goes up as a rocket, everything goes quiet, and at midnight it writes 2027 over the river.

- **Number:** only +211 920 998 562, on screen from the first frame until the climb, then full size for the last 6 seconds.
- **It says "Call", not "WhatsApp":** the website lists WhatsApp for the Ugandan number only.
- **List:** 10 roofing sheets, 9 bags of cement, 8 hands, 7 seats, 6 in the morning, 5 sacks of rice, 4 wheels, 3 bedrooms, 2 countries, 1 call.
- **When posting:** switch on the AI-generated label. The caption is in `caption.txt`.

## Make it again

The pictures are the January ones (see `../january`). `T` is the work folder, `PIC` the unzipped pictures.

    python ../january/src/prep.py PIC T MODELS up|depth|matte 73 69 382 97 365 124 99 206 351 16
    python src/night.py PIC T                          day pictures become parts that can be lit
    python src/words.py T/ny/jobs.json && node ../january/src/film/sprites.mjs T/ny/jobs.json T/ny/spr
    python src/film.py T events T/ny/events.json
    python src/score.py T/ny/events.json T/ny/score.wav
    python src/check_motion.py T                       every frame, small: jumps, frozen frames, flashes
    python src/film.py T render T/ny/out/a.mp4 0 15    (and b.mp4 15 30; the two can run side by side)
    python src/deliver.py T FOLDER

Look at single moments with `SCALE=.4 python src/film.py T at out.jpg 3.4 20.6 24`.

## The poster: "2027 is calling"

One line of light leaves her phone, writes 2027 and the type finishes the sentence. She is SL-057, lit by the line itself; the night is SL-244 out of focus. This is the one to use.

    python ../january/src/prep.py PIC T MODELS depth|up 57
    SCALE=2.5 python src/calling.py PIC T T/ny/calling.png         the picture, about a minute (src/light.py is the handwriting)
    node src/calling.mjs T/ny/calling.png OUT                      the type, all sizes

## The first poster

The gold 20 / 27 with lit bulbs, the man from SL-056 beside it on the call, the gold line as a fuse. Status, feed and A3 (JPG, and PDF with 3 mm bleed).

    python ../january/src/prep.py PIC T MODELS depth|up 56
    SCALE=2.5 SUB=14 python src/poster.py T T/ny/poster.png        the picture
    node src/poster.mjs T/ny/poster.png OUT                        the words, all sizes

## Credits

Pictures: made for Spear Line with an AI image generator (SL-016, 069, 073, 097, 099, 124, 206, 351, 365, 382; first poster SL-056; "2027 is calling" SL-057 and SL-244). Music and every
sound: written in code for this film (`src/score.py`), no recordings or samples from anyone else, so free to use in online ads.
The sound file is not in the repository. Fonts: Work Sans and Mukta (SIL Open Font License 1.1).
