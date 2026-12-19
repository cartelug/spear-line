"""NAME IT: music edit and beat grid (the same edit as THE CALL). Writes ../audio/music.wav (60 s) and ../beats.json.
Needs ../audio/savana.wav: Mixkit track 186 "Savana" (Andrew Ev), decoded with
  ffmpeg -i savana.mp3 -ar 48000 -ac 2 -c:a pcm_f32le savana.wav
Three passages of the track, joined on bar lines (120 BPM: beat 0.5 s, bar 2 s):
  ad 0-46 = track 86.048-132.048, ad 46-54 = 190.048-198.048 (the drop lands at ad 48),
  ad 54-60 = 282.048-288.048 (the track's last bars).
The opening (ad 0-6, the caller and the number) is heard through a closed low-pass that opens at 6 s."""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
y, sr = sf.read(os.path.join(ROOT, 'audio', 'savana.wav'), dtype='float32')
plan = [(0.0, 86.048, 132.048), (46.0, 190.048, 198.048), (54.0, 282.048, 288.048)]
XF = int(0.04 * sr)
N = int(60.0 * sr)
out = np.zeros((N + sr, 2), np.float32)
for k, (T, a, b) in enumerate(plan):
    i0 = int(round(T * sr)); s = y[int(round(a * sr)) - (XF if k else 0):int(round(b * sr)) + XF]
    st = i0 - (XF if k else 0)
    if k:
        fi = np.sin(np.linspace(0, np.pi / 2, XF))[:, None]; fo = np.cos(np.linspace(0, np.pi / 2, XF))[:, None]
        out[st:st + XF] = out[st:st + XF] * fo + s[:XF] * fi
        out[st + XF:st + len(s)] = s[XF:]
    else:
        out[st:st + len(s)] = s
out = out[:N]
# the opening: low-passed (heard down the line), opening over the last beat before 6 s
lp = sosfilt(butter(4, 700, 'low', fs=sr, output='sos'), out, axis=0).astype(np.float32)
t = np.arange(N) / sr
w = np.clip((t - 5.5) / 0.5, 0, 1) ** 2            # 0 = filtered, 1 = open
g = 0.78 + 0.22 * w                                 # a touch lower under the number
out = (lp * (1 - w)[:, None] + out * w[:, None]) * g[:, None]
f = int(0.03 * sr); out[-f:] *= np.linspace(1, 0, f)[:, None]
sf.write(os.path.join(ROOT, 'audio', 'music.wav'), out, sr, subtype='FLOAT')
beats = [round(i * 0.5, 3) for i in range(120)]
sections = [[0, 12, 'caller'], [12, 28, 'name it'], [28, 84, 'divisions'], [84, 96, 'human'], [96, 104, 'drop'], [104, 120, 'end']]
rms = [float(np.sqrt((out[int(i * 2 * sr):int((i + 1) * 2 * sr)] ** 2).mean())) for i in range(30)]
mx = max(rms)
json.dump({'bpm': 120, 'offset': 0.0, 'period': 0.5, 'beats': beats, 'downbeats': beats[::4],
           'sections': [{'from': a, 'to': b, 'name': n} for a, b, n in sections],
           'bar_energy': [round(r / mx, 3) for r in rms]}, open(os.path.join(ROOT, 'beats.json'), 'w'), indent=1)
print('music.wav', out.shape, 'peak dB', round(20 * np.log10(np.abs(out).max()), 2))
