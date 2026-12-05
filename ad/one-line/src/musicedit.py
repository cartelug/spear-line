import numpy as np, soundfile as sf
# savana.wav: Mixkit track 186 "Savana" (Andrew Ev), decoded with
#   ffmpeg -i savana.mp3 -ar 48000 -ac 2 -c:a pcm_f32le savana.wav
y, sr = sf.read('savana.wav', dtype='float32')
def seg(a, b):
    return y[int(round(a*sr)):int(round(b*sr))]
# (ad_start, track_start, track_end)
# The first passage starts one bar (2 s) earlier than the original cut, under the brand intro, and ends two
# seconds earlier, where the human beat was shortened; the joins stay at 46 s and 54 s.
plan = [(0.0, 86.048, 132.048), (46.0, 190.048, 198.048), (54.0, 282.048, 288.048)]
XF = int(0.045*sr); PRE = int(0.008*sr)
out = np.zeros((int(60.0*sr)+sr, 2), dtype=np.float32)
for k, (T, a, b) in enumerate(plan):
    s = seg(a - (XF+PRE)/sr if k else a, b)
    i0 = int(round(T*sr)) - (XF+PRE if k else 0)
    if k:
        # equal-power crossfade: outgoing tail already in buffer continues into region [i0, i0+XF+PRE]
        fade_in = np.sin(np.linspace(0, np.pi/2, XF))**1
        fade_out = np.cos(np.linspace(0, np.pi/2, XF))
        # extend previous segment's tail for the crossfade region
        # region before boundary: outgoing already present up to T; we need outgoing to continue XF beyond the fade start
        # simpler: build crossfade explicitly
        out[i0:i0+XF] = out[i0:i0+XF]*fade_out[:,None] + s[:XF]*fade_in[:,None]
        out[i0+XF:i0+len(s)] = s[XF:]
    else:
        out[i0:i0+len(s)] = s
n = int(60.0*sr)
out = out[:n]
# gentle fade on very last 30 ms to avoid click
f = int(0.03*sr); out[-f:] *= np.linspace(1,0,f)[:,None]
sf.write('music_edit.wav', out, sr, subtype='FLOAT')
print('peak', 20*np.log10(np.abs(out).max()), 'rms', 20*np.log10(np.sqrt((out**2).mean())))
