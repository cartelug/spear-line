# "Is calling": January 2027

Fifteen calls, one about every other day. In each, a line of light draws what is missing, full size, in a real place, and then it rings. It grows out of the New Year poster "2027 is calling" (`ad/new-year`).

Every call is a post (1080 x 1350), a status (1080 x 1920) and a 9 second film with sound (1080 x 1920, 60 pictures a second). There is also a 30 second reel, "One number answers": ten calls and a telephone, where everything changes except the logo and the number.

Only the South Sudan number is shown: +211 920 998 562.

The finished files are on the Desktop, in `Spear Line January/January creative`. Small copies of the posts are in `posts/`. Films and sound are not in git.

## The calls

| Day | Call | What the light draws | Picture |
|---|---|---|---|
| 2 Jan | Your plot is calling. It would like some walls. | a house | SL-022 |
| 4 Jan | 6 a.m. is calling. Pick up. | a dumbbell on a telephone cord | SL-199 |
| 6 Jan | December is calling. It's about the money. | a piggy bank with a moth | SL-331 |
| 8 Jan | Your shelves are calling. The tin is lonely. | full shelves around one old tin | SL-375 |
| 10 Jan | Lunch for ten is calling. Fourteen are coming. | a pot and plates | SL-381 |
| 12 Jan | Your next car is calling. You bring the music. | a car, and its reflection | SL-309 |
| 14 Jan | Half a wall is calling. It would like the other half. | the missing bricks | SL-015 |
| 16 Jan | Your new place is calling. It echoes a little. | a sofa, curtains, a lamp, a plant | SL-377 |
| 18 Jan | The long road is calling. Tell us what has to go, and where. | a truck from one far headlight | SL-317 |
| 20 Jan | Your customers are calling. They looked for you online first. | a laptop that is a shop, and a queue | SL-262 |
| 22 Jan | Friday's fish is calling. It wants to know how many you are. | a leaping fish | SL-312 |
| 23 Jan | Saturday night is calling. The Spear Line Bar opens in 2027. | a guitar and notes | SL-244 |
| 26 Jan | Your own shop is calling. You already know where the counter goes. | an awning, a counter, a till, scales | SL-213 |
| 28 Jan | Your cargo is calling. It would like to come home. | a cargo ship | SL-328 |
| 31 Jan | February is calling. Tell it you're on the other line. | 28 birds on 4 telephone lines, 7 on each | SL-310 |

The pictures are from the January set (`ad/image-prompts/shots.json`); they were made with AI, so switch on the AI label when posting. The reel's telephone stands on SL-381.

## How it is made

Everything is drawn by code in `src/`, and every picture of a film depends only on its time.

- `scenes.py`: the drawings, as strokes in the order a hand would make them, and the settings of each place.
- `strokes.py`: curves, lines and turns, joined into one line that is never lifted.
- `engine.py`: turns the day photo into night with its depth map, draws the line, lights what stands near it, throws the sparks and moves the camera.
- `words.json`, `type.mjs`: the words and the type.
- `film.py`, `sound.py`, `reel.py`: the films. A note for each stroke, then the ring, then the band. All sound is made in code.
- `captions.py`, `deliver.py`: what to post when, and the finished folder with its checks.

```sh
export PIC=<the 400 pictures> WORK=<work folder with depth/ and matte/ from ad/january/src/prep.py>
cd ad/calls/src
python engine.py 1.5 $WORK/calls_still plot gym ...      # the pictures, without type
node type.mjs still $WORK/calls_still $WORK/calls_jpg    # posts and statuses
node type.mjs film $WORK/calls_type                      # the type for the films
python film.py $WORK/calls_type $WORK/calls_film plot gym ...
python sound.py $WORK/calls_film/plot.json $WORK/calls_film/plot.wav
python reel.py film $WORK/calls_type $WORK/calls_film/reel.mp4
python reel.py sound $WORK/calls_film/reel.wav
python deliver.py $WORK/calls_film $WORK/calls_jpg <folder>
```

`python film.py look ...` and `python reel.py look ...` make a strip of moments before a full render.
