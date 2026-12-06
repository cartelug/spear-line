#!/usr/bin/env python3
"""Master the soundtrack and lay out the 16-second cut-down.

  premaster.wav (from mix.py)  ->  limited.wav     the 60-second master
                               ->  limited16.wav   the 16-second cut: the 4-second brand intro, then 48-60 s
  out/ (from render.cjs)       ->  out16/          links to the 960 frames of the 16-second cut

The cut joins 4 s (the doors shutting on the brand intro) to 48 s (the drop). Both are bar lines of the
120 BPM track, so the music carries on in time. A 12 ms equal-power crossfade ends exactly on the cut."""
import os
import subprocess

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
LIMIT = 'alimiter=limit=0.84:attack=1.5:release=60:level=false'
FPS, CUT_A, CUT_B, END = 60, 4.0, 48.0, 60.0


def limit(src, dst):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', LIMIT, '-ar', '48000', '-c:a', 'pcm_s24le', dst], check=True)


limit('premaster.wav', 'limited.wav')

x, sr = sf.read('premaster.wav', dtype='float32')
xf, a, b = int(.012 * sr), int(CUT_A * sr), int(CUT_B * sr)
fade_out = np.cos(np.linspace(0, np.pi / 2, xf))[:, None]
fade_in = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
cut = np.concatenate([x[:a - xf], x[a - xf:a] * fade_out + x[b - xf:b] * fade_in, x[b:int(END * sr)]])
tail = int(.03 * sr)
cut[-tail:] *= np.linspace(1, 0, tail)[:, None]
sf.write('premaster16.wav', cut, sr, subtype='FLOAT')
limit('premaster16.wav', 'limited16.wav')

os.makedirs('out16', exist_ok=True)
for name in os.listdir('out16'):
    os.remove(os.path.join('out16', name))
frames = list(range(0, int(CUT_A * FPS))) + list(range(int(CUT_B * FPS), int(END * FPS)))
for i, k in enumerate(frames):
    os.symlink(os.path.join('..', 'out', f'f{k:04d}.jpg'), os.path.join('out16', f'f{i:04d}.jpg'))
print(f'limited.wav, limited16.wav ({len(cut) / sr:.2f} s), out16/ ({len(frames)} frames)')
