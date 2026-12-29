"""Music made in code: a phone ring that turns into a rhythm. No samples, no recordings, nothing to licence.
  from music import score, save      python music.py out.wav 60   (test)
score(dur, bpm=120, seed, plan, whooshes, hits) returns float32 stereo at 48 kHz, mastered near -14 LUFS, peaks under -1 dBFS.
plan: list of (start_s, end_s, level 0..4): 0 ring only, 1 ring + shaker + kick, 2 + bass and guitar, 3 full band, 4 night (soft)."""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve, lfilter, resample_poly
SR = 48000
def T(d): return np.arange(int(d*SR)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def hz(m): return 440 * 2**((m-69)/12)
class Mix:
    def __init__(s, dur): s.n = int(dur*SR); s.b = {}
    def add(s, bus, t, x, g=1., pan=0.):
        a = s.b.setdefault(bus, np.zeros((s.n, 2), np.float32)); i = int(round(t*SR))
        if i >= s.n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        x = x[:s.n-i]
        if x.ndim == 1: x = np.stack([x*np.cos((pan+1)*np.pi/4), x*np.sin((pan+1)*np.pi/4)], 1)*1.414
        a[i:i+len(x)] += (x*g).astype(np.float32)
# ---- instruments
def kalimba(m, d=1.1, rng=None):
    t = T(d); f = hz(m); e = np.exp(-t*4.2)
    x = np.sin(2*np.pi*f*t)*e + .22*np.sin(2*np.pi*f*2.0*t+.4)*np.exp(-t*7) + .16*np.sin(2*np.pi*f*5.43*t)*np.exp(-t*26) + .05*np.sin(2*np.pi*f*8.9*t)*np.exp(-t*45)
    return x * np.minimum(1, t*900)
def ring(d=.42, lo=88, hi=92, rate=22):
    """One burst of a phone bell: two notes trilling, made of soft struck bars. Not a copy of any phone's tone."""
    out = np.zeros(int((d+.5)*SR)); n = int(d*rate)
    for i in range(n):
        x = kalimba(hi if i % 2 else lo, .5); a = int(i/rate*SR); k = min(len(x), len(out)-a); out[a:a+k] += x[:k]*(.75+.25*(i % 2))*np.exp(-i*.03)
    return out * .55
def logdrum(m, d=.55):
    t = T(d); f = hz(m); ph = 2*np.pi*np.cumsum(f*(1+.9*np.exp(-t*60)))/SR
    x = np.sin(ph) + .35*np.sin(2*ph)*np.exp(-t*14) + .12*np.sin(3*ph)*np.exp(-t*22); return np.tanh(1.7*x*np.exp(-t*6.5))*np.minimum(1, t*1500)*np.clip((d-t)*30, 0, 1)
def kick():
    t = T(.34); return np.tanh(1.6*np.sin(2*np.pi*np.cumsum(47+105*np.exp(-t*34))/SR)*np.exp(-t*11)) + .15*np.exp(-t*600)
def noise(rng, d): return rng.standard_normal(int(d*SR))
def shaker(rng, acc): t = T(.07); return filt(noise(rng, .07), 'bandpass', [5200, 11500])*np.minimum(1, t*160)*np.exp(-t*(46 if acc else 70))
def rim(rng): t = T(.09); return (np.sin(2*np.pi*1720*t)+.6*np.sin(2*np.pi*2480*t))*np.exp(-t*75) + .4*filt(noise(rng, .09), 'highpass', 2500)*np.exp(-t*120)
def clap(rng):
    t = T(.22); e = sum(np.where(t > d, np.exp(-(t-d)*a), 0) for d, a in ((0, 190), (.011, 190), (.023, 24))); return filt(noise(rng, .22), 'bandpass', [900, 4200])*e
def conga(m): t = T(.3); f = hz(m); return np.sin(2*np.pi*np.cumsum(f*(1+.18*np.exp(-t*50)))/SR)*np.exp(-t*13) + .1*np.exp(-t*300)
def pluck(m, rng, d=1.0, bright=.55):
    """Clean guitar string (Karplus-Strong), for the picked highlife-style line."""
    f = hz(m); p = int(SR/f - .5); b = rng.uniform(-1, 1, p); b = np.convolve(b, np.ones(5)/5, 'same')*(1-bright) + b*bright; n = int(d*SR); ex = np.zeros(n); ex[:p] = b
    a = np.zeros(p+2); a[0] = 1; g = .9965**(p/100); a[p] = -.5*g; a[p+1] = -.5*g
    x = lfilter([1.], a, ex); t = T(d)[:n]; return filt(x, 'highpass', 160)*np.clip((d-t)*18, 0, 1)*.7
def pad(ms, d, rng):
    t = T(d); x = np.zeros((len(t), 2))
    for m in ms:
        for k in range(4):
            f = hz(m)*(1+rng.uniform(-.0035, .0035)); s = 2*((f*t+rng.random()) % 1)-1; x[:, k % 2] += s
    x = filt(x, 'lowpass', 1050); return x/len(ms)*np.minimum(1, np.minimum(t*2.4, (d-t)*2.4))[:, None]
def whoosh(rng, d=.8, peak=.55, lo=300, hi=5200, pan=(-.6, .6)):
    n = int(d*SR); t = np.arange(n)/n; w = noise(rng, d); e = np.where(t < peak, (t/peak)**2.4, np.exp(-(t-peak)*7.5))
    bands = np.geomspace(lo, hi, 9); c = np.log(lo) + (np.log(hi)-np.log(lo))*e; x = np.zeros(n)
    for i in range(8): x += filt(w, 'bandpass', [bands[i], bands[i+1]])*np.exp(-((np.log((bands[i]*bands[i+1])**.5)-c)/.55)**2)
    p = pan[0]+(pan[1]-pan[0])*t; x = x*e; return np.stack([x*np.cos((p+1)*np.pi/4), x*np.sin((p+1)*np.pi/4)], 1)*1.5
def riser(rng, d, m=57):
    n = int(d*SR); u = np.arange(n)/n; x = filt(noise(rng, d), 'highpass', 1500)*u**2.6*.35; f = hz(m)*2**(u**1.7*1.0)
    for k, a in ((1, .30), (1.5, .16), (2, .14)): x += a*np.sin(2*np.pi*np.cumsum(f*k)/SR)*u**1.8*(.8+.2*np.sin(2*np.pi*np.cumsum(4+14*u)/SR))
    return x*np.clip((1-u)*60, 0, 1)
def boom(rng):
    t = T(2.4); x = np.sin(2*np.pi*np.cumsum(38+62*np.exp(-t*9))/SR)*np.exp(-t*2.3); s = filt(noise(rng, 2.4), 'highpass', 4200)*np.exp(-t*2.6)*.16; return np.tanh(1.5*x)+s
def verb(x, rng, d=1.7, lp=5200):
    n = int(d*SR); t = np.arange(n)/SR; ir = rng.standard_normal((n, 2))*np.exp(-t*3.9)[:, None]; ir[:int(.012*SR)] = 0; ir = filt(filt(ir, 'lowpass', lp), 'highpass', 260); ir /= np.sqrt((ir**2).sum(0))
    return np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
# ---- the tune
PROG = {'A': [(57, (57, 61, 64)), (54, (54, 57, 61)), (50, (50, 54, 57)), (52, (52, 56, 59))], 'B': [(50, (50, 54, 57)), (52, (52, 56, 59)), (57, (57, 61, 64)), (57, (57, 61, 64))], 'C': [(57, (57, 61, 64)), (50, (50, 54, 57)), (54, (54, 57, 61)), (52, (52, 56, 59))]}
BASS = [[(0, 0), (.75, 0), (1.5, 7), (2.5, 0), (3.25, 5)], [(0, 0), (1.5, 0), (2, 12), (2.75, 7), (3.5, 0)], [(0, 0), (.5, 0), (1.5, 7), (2.5, 12), (3, 7)]]
GTR = [[0, 2, 1, 2, 3, 2, 1, 2], [0, 1, 2, 3, 2, 1, 2, 1], [2, 1, 0, 1, 3, 2, 1, 0], [0, 3, 2, 3, 1, 3, 2, 1]]
MEL = [[(0, 12), (.75, 16), (1.5, 19), (2.5, 16), (3, 14)], [(.5, 19), (1, 21), (1.75, 19), (2.5, 16)], [(0, 16), (.75, 14), (1.5, 12), (2.25, 14), (3, 16)], [(0, 19), (1, 16), (1.5, 14), (2.5, 12)]]
def score(dur, bpm=120., seed=1, plan=None, whooshes=(), hits=(), risers=(), ring_at=(0.,), root=0, prog=None, target=-14.):
    rng = np.random.default_rng(seed); b = 60/bpm; bar = 4*b; M = Mix(dur); plan = plan or [(0, dur, 3)]; pr = PROG[prog or 'ABC'[seed % 3]]; bs = BASS[seed % 3]
    lev = lambda t: next((l for a, z, l in plan if a <= t+1e-6 < z), -1)
    for t in ring_at:
        for k in (0, 1): M.add('ring', t+k*.62*b/.5, ring(.42, 88+root, 92+root), .62, -.12+.24*k)
    memo = {}
    def P(m, d=.9, br=.55):
        k = (m, d); memo.setdefault(k, [])
        if len(memo[k]) < 2: memo[k].append(pluck(m, rng, d, br)); return memo[k][-1]
        return memo[k][rng.integers(2)]
    CG, CL, RM = {m: conga(m) for m in (57, 62, 64)}, clap(rng), rim(rng)
    K, SH = kick(), [[shaker(rng, a) for _ in range(5)] for a in (0, 1)]; kicks = []
    for n in range(int(np.ceil(dur/bar))):
        t0 = n*bar; r, ch = pr[n % 4]; r += root; ch = [c+root for c in ch]; L = lev(t0)
        for s in range(16):
            t = t0+s*b/4+(.014 if s % 2 else 0); l = lev(t0+s*b/4)
            if l < 1: continue
            if l != 4 or s % 2 == 0: M.add('perc', t, SH[s % 4 == 2][rng.integers(5)], (.5 if s % 4 == 2 else .26)*(1 if l > 1 else .75), .35)
            if s % 4 == 0 and (l in (1, 2, 3)): M.add('kick', t0+s*b/4, K, .85 if l > 1 else .6); kicks.append(t0+s*b/4)
            if l == 4 and s in (0, 10): M.add('kick', t0+s*b/4, K, .5); kicks.append(t0+s*b/4)
            if l >= 2 and s in (3, 6, 10, 12): M.add('perc', t, RM, .20, -.4)
            if l == 3 and s in (4, 12): M.add('perc', t0+s*b/4, CL, .5, .05)
            if l >= 2 and s in (2, 7, 11, 14, 15): M.add('perc', t, CG[(62, 57, 62, 64, 57)[(2, 7, 11, 14, 15).index(s)]], .20, .5)
        if L >= 2:
            for q, iv in bs: M.add('bass', t0+q*b, logdrum(r-12+iv-(12 if iv == 12 else 0)), .62 if L != 4 else .45)
            v = [ch[0]+12, ch[1]+12, ch[2]+12, ch[0]+24]; g = GTR[(n//2+seed) % 4]
            for s in range(8):
                if L == 4 and s % 2: continue
                M.add('gtr', t0+s*b/2+(.01 if s % 2 else 0), P(v[g[s]]), .36+.08*(s % 4 == 0), -.45); 
                if L == 3 and s % 2: M.add('gtr', t0+s*b/2, P(v[(g[s]+1) % 4]+12, .5, .4), .15, .55)
            M.add('pad', t0, pad(ch+[ch[0]+12], bar+.35, rng), .20 if L != 4 else .30)
        if L >= 3 or (L == 2 and n % 2):
            for q, iv in MEL[(n+seed) % 4]: M.add('kal', t0+q*b, kalimba(69+root+iv-(0 if L != 4 else 12)), .30, .2-.4*rng.random())
        if L == 1:
            for q in (0, 1.25, 2.5): M.add('kal', t0+q*b, kalimba((88, 92, 88)[int(q/1.25)]+root), .24, .1)
    for w in whooshes:
        w = w if isinstance(w, dict) else {'t': w}; d = w.get('d', .8); k = w.get('peak', .55); p = w.get('pan', (-.6, .6)); M.add('fx', w['t']-d*k, whoosh(rng, d, k, pan=p, hi=w.get('hi', 5200)), w.get('g', .42))
    for t, d in risers: M.add('fx', t, riser(rng, d, 57+root), .8)
    for h in hits:
        t, g = h if isinstance(h, tuple) else (h, 1.); M.add('hit', t, boom(rng), .85*g)
        for c in (69, 73, 76, 81, 88): M.add('kal', t, kalimba(c+root, 2.2), .22*g, (c-78)/14)
    n = M.n; duck = np.ones(n)
    for k in kicks:
        i = int(k*SR); u = T(.22); e = 1-.42*np.exp(-u*16); m = min(len(u), n-i); duck[i:i+m] = np.minimum(duck[i:i+m], e[:m])
    B = lambda k: M.b.get(k, np.zeros((n, 2), np.float32)); wet = verb(B('kal')*.55+B('ring')*.5+B('gtr')*.38+B('perc')*.12+B('fx')*.30+B('hit')*.18, rng)
    x = B('kick') + B('bass')*duck[:, None] + (B('pad')+B('gtr')*.9)*duck[:, None] + B('kal') + B('ring') + B('perc')*.85 + B('fx') + B('hit') + wet*.55
    x = filt(x, 'highpass', 32); f = int(.004*SR); x[:f] *= np.linspace(0, 1, f)[:, None]; f = int(.35*SR); x[-f:] *= (np.linspace(1, 0, f)**1.5)[:, None]
    return master(x, target)
def lufs(x):
    """Integrated loudness, ITU-R BS.1770-4 (K-weighting at 48 kHz, gated)."""
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
    w, h = int(.4*SR), int(.1*SR); c = np.vstack([np.zeros((1, 2)), np.cumsum(y.astype(np.float64)**2, 0)]); i = np.arange(0, max(1, len(y)-w+1), h); p = ((c[np.minimum(i+w, len(y))]-c[i])/w).sum(1); L = -.691+10*np.log10(p+1e-12)
    g = p[L > -70]; r = -.691+10*np.log10(g.mean())-10; return -.691+10*np.log10(p[(L > -70) & (L > r)].mean())
def limit(x, ceil=.84, look=.004):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1); pk = pk[:len(pk)//4*4].reshape(-1, 4).max(1); pk = np.pad(pk, (0, len(x)-len(pk)), 'edge'); g = np.minimum(1, ceil/np.maximum(pk, 1e-9)); w = int(look*SR)*2+1
    g = uniform_filter1d(minimum_filter1d(g, w), w); return x*g[:, None]
def master(x, target=-14.):
    for k in range(4):
        x = x*10**((target-lufs(x))/20)
        if k < 3: x = np.where(np.abs(x) > .6, np.sign(x)*(.6+.4*np.tanh((np.abs(x)-.6)/.4)), x)
    return limit(x).astype(np.float32)
def save(p, x):
    import soundfile as sf; sf.write(p, x, SR, subtype='PCM_24')
if __name__ == '__main__':
    import time; t = time.time(); d = float(sys.argv[2]); x = score(d, plan=[(0, 2, 0), (2, 4, 1), (4, 6, 2), (6, 8, 1), (8, 40, 3), (40, 44, 4), (44, 48, -1), (48, 58, 3), (58, 60, -1)], ring_at=(0, 2, 58.), risers=((6, 2), (44, 4)), hits=(48,), whooshes=[10, 12, 14]); save(sys.argv[1], x); print(x.shape, 'LUFS', round(lufs(x), 2), 'peak dB', round(20*np.log10(abs(x).max()), 2), round(time.time()-t, 1), 's')
