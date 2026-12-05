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
cue(0.0, '563', .15, -2); cue(0.0, '3115', 0.0, -10)
alt = [('3115', .11), ('166', .28)]
for k, T in enumerate([.5, 1, 1.5, 2, 2.5, 3]):
    n, a = alt[k % 2]; cue(T, n, a, -13)
cue(3.5, '1143', .56, -3)
cue(4.0, '1490', .74, -9)
cue(5.0, '166', .28, -12); cue(6.0, '166', .28, -12)
cue(7.0, '3120', .05, -8)
cue(8.0, '1489', .72, -9); cue(10.0, '1489', .72, -10)
cue(12.0, '1492', 1.08, -7); cue(12.0, '563', .15, -8)
for k, T in enumerate([16, 20, 24, 28, 32, 36]):
    if k % 2 == 0: cue(T, '1490', .74, -9)
    else: cue(T, '1492', 1.08, -9)
    cue(T, '563', .15, -11)
for T in [14, 18, 22, 26, 30, 34, 38]: cue(T, '166', .28, -14)
cue(23.5, '772', .52, -8); cue(23.5, '2573', .12, -15)
cue(39.5, '1143', .56, -4)
cue(48.0, '1144', 6.25, -17)
cue(48.0, '790', 2.54, -7)
for T in [46.0, 46.25, 46.5, 46.75]: cue(T, '3115', .11, -17)
cue(47.0, '563', .15, -4); cue(47.5, '563', .15, -3)
cue(48.0, '788', 2.18, -2); cue(48.0, '1143', .56, -5)
for k in range(1, 8): cue(48 + k * .25, '3115', .11, -16)
cue(50.0, '2908', 1.0, -6)
cue(54.0, '1490', .74, -9)
cue(54.75, '2354', .06, -8)
cue(55.75, '2358', .04, -12)
cue(58.7, '3120', .05, -14)
# music with light ducking under the big hits
g = np.ones(N, np.float32)
def duck(T, depth_db, dur):
    i0 = int(T * SR); n = int(dur * SR); i1 = min(N, i0 + n)
    env = 1 - (1 - db(depth_db)) * np.sin(np.linspace(0, np.pi, i1 - i0)) ** .5
    g[i0:i1] = np.minimum(g[i0:i1], env)
duck(3.45, -4, .5); duck(39.45, -3, .6); duck(47.95, -3, .5); duck(0.0, -2, .3)
out = music[:N] * g[:, None] * db(-1.0) + mix
sf.write('premaster.wav', out, SR, subtype='FLOAT')
print('premaster peak dB', 20 * np.log10(np.abs(out).max()))
