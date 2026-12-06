import numpy as np, soundfile as sf, subprocess, io
SR = 48000
def load(path):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(out, dtype=np.float32).reshape(-1, 2).copy()
music, sr = sf.read('music_edit.wav', dtype='float32'); assert sr == SR
N = int(60.0 * SR)
mix = np.zeros((N, 2), np.float32)
db = lambda g: 10 ** (g / 20)
SFX = {}
def cue(T, name, anchor, gain):
    if name not in SFX: SFX[name] = load(f'sfx/{name}.mp3')
    x = SFX[name]
    start = T - anchor
    i0 = int(round(start * SR)); s0 = 0
    if i0 < 0: s0 = -i0; i0 = 0
    seg = x[s0:]
    n = min(len(seg), N - i0)
    if n <= 0: return
    seg = seg[:n] * db(gain)
    if s0 > 0:  # short fade-in when the head was trimmed
        f = min(n, int(.004 * SR)); seg[:f] *= np.linspace(0, 1, f)[:, None]
    mix[i0:i0 + n] += seg
# Cues below are in film time; ad() maps them to the ad's clock (edl.py): four seconds later until film 8 s,
# two seconds later from film 10 s to 44 s, and the same from 46 s. Film 8-10 and 44-46 are not in the ad.
ad = lambda t: t + 4 if t < 8 else (t + 2 if 10 <= t < 44 else (t if t >= 46 else None))
def fc(t, *a):
    if ad(t) is not None: cue(ad(t), *a)
# brand intro (ad time): the wordmark hit, the call card, the number dialling in, the underline, the doors
cue(0.0, '2908', 1.0, -5); cue(0.0, '563', .15, -5)
cue(.82, '1490', .74, -14)
for k in range(5): cue(1.0 + k * .11, '3115', .11, -22)
cue(1.55, '2358', .04, -11)
cue(1.62, '3120', .05, -10)
cue(3.96, '3115', .11, -12)
fc(0.0, '563', .15, -2); fc(0.0, '3115', 0.0, -10)
alt = [('3115', .11), ('166', .28)]
for k, T in enumerate([.5, 1, 1.5, 2, 2.5, 3]):
    n, a = alt[k % 2]; fc(T, n, a, -13)
fc(3.5, '1143', .56, -3)
fc(4.0, '1490', .74, -9)
fc(5.0, '166', .28, -12); fc(6.0, '166', .28, -12)
fc(7.0, '3120', .05, -8)
fc(8.0, '1489', .72, -9); fc(10.0, '1489', .72, -10)
fc(12.0, '1492', 1.08, -7); fc(12.0, '563', .15, -8)
for k, T in enumerate([16, 20, 24, 28, 32, 36]):
    if k % 2 == 0: fc(T, '1490', .74, -9)
    else: fc(T, '1492', 1.08, -9)
    fc(T, '563', .15, -11)
for T in [14, 18, 22, 26, 30, 34, 38]: fc(T, '166', .28, -14)
fc(23.5, '772', .52, -8); fc(23.5, '2573', .12, -15)
fc(39.5, '1143', .56, -4)
fc(48.0, '1144', 6.25, -17)
fc(48.0, '790', 2.54, -7)
for T in [46.0, 46.25, 46.5, 46.75]: fc(T, '3115', .11, -17)
fc(47.0, '563', .15, -4); fc(47.5, '563', .15, -3)
fc(48.0, '788', 2.18, -2); fc(48.0, '1143', .56, -5)
for k in range(1, 8): fc(48 + k * .25, '3115', .11, -16)
fc(50.0, '2908', 1.0, -6)
fc(54.0, '1490', .74, -9)
fc(54.75, '2354', .06, -8)
fc(55.75, '2358', .04, -12)
fc(58.7, '3120', .05, -14)
# music with light ducking under the big hits
g = np.ones(N, np.float32)
def duck(T, depth_db, dur):
    i0 = int(T * SR); n = int(dur * SR); i1 = min(N, i0 + n)
    env = 1 - (1 - db(depth_db)) * np.sin(np.linspace(0, np.pi, i1 - i0)) ** .5
    g[i0:i1] = np.minimum(g[i0:i1], env)
duck(0.0, -3, .6)
for T, d, n in [(3.45, -4, .5), (39.45, -3, .6), (47.95, -3, .5), (0.0, -2, .3)]: duck(ad(T), d, n)
out = music[:N] * g[:, None] * db(-1.0) + mix
sf.write('premaster.wav', out, SR, subtype='FLOAT')
print('premaster peak dB', 20 * np.log10(np.abs(out).max()))
