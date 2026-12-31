"""Soundtrack of the New Year film, written in code: python score.py <events.json> <out.wav>
The band is the one from the January films (../../january/src/film/music.py). Everything that is heard on screen is placed from film.py's own events, so sound and picture cannot drift apart."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../january/src/film'))
from music import SR, T, filt, hz, Mix, kalimba, ring, noise, whoosh, riser, boom, verb, score, lufs, master, save, rim, clap
ev = json.load(open(sys.argv[1])); DUR, BAR, MID, CARD = ev['dur'], ev['bar'], ev['mid'], ev['card']; b = BAR/4; rng = np.random.default_rng(2027); IG = [h['t'] for h in ev['ig']]
def crackle(d, rate, lo=2600, hi=11000, decay=900.):
    """A sparkler: many tiny snaps, never two alike."""
    n = int(d*SR); x = np.zeros(n+800); k = rng.poisson(rate*d)
    for i, g in zip(rng.integers(0, n, k), rng.gamma(1.2, .5, k)):
        L = int(rng.integers(60, 420)); x[i:i+L] += g*rng.standard_normal(L)*np.exp(-np.arange(L)/SR*decay*rng.uniform(.6, 2.2))
    return filt(x[:n], 'bandpass', [lo, hi])
def env(x, a=.02, r=.05):
    n = len(x); i, j = min(int(a*SR), n//2), min(int(r*SR), n//2); x = x.copy(); x[:i] *= np.linspace(0, 1, i); x[n-j:] *= np.linspace(1, 0, j)**1.5; return x
def write(d):
    """The spark racing along the metal: a hiss that climbs until the number lights."""
    t = T(d); u = t/d; h = filt(noise(rng, d), 'bandpass', [1800, 9000])*u**2.2; f = 420*2**(1.6*u**1.5); return env(h*.5+.10*np.sin(2*np.pi*np.cumsum(f)/SR)*u**2, .02, .012)
def strike(m, g=1.):
    """A lit number: struck metal, inharmonic like a bell, with a short low body."""
    t = T(1.5); f = hz(m); x = sum(a*np.sin(2*np.pi*f*r*t+p)*np.exp(-t*k) for r, a, k, p in ((1, .8, 3.2, 0), (2.01, .45, 4.6, 1), (2.76, .30, 6.5, 2), (5.40, .16, 11., .5), (8.93, .07, 18., 1.7)))
    lo = np.sin(2*np.pi*np.cumsum(52+70*np.exp(-t*34))/SR)*np.exp(-t*8.5); sn = filt(noise(rng, 1.5), 'highpass', 3000)*np.exp(-t*60); return g*(.34*x+.80*lo+.22*sn)*np.minimum(1, t*900)
def bang(size, far):
    """A firework: crack, body and tail; the far ones lose their top."""
    d = 1.1+1.5*size; t = T(d); f = 38+64*np.exp(-t*15); lo = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*(5.2-2.0*size)); bd = filt(noise(rng, d), 'lowpass', 900-450*far)*np.exp(-t*(8-3*size)); ck = filt(noise(rng, d), 'bandpass', [900, 7000])*np.exp(-t*70)
    x = 1.1*lo+.9*bd+(.9-.6*far)*ck; tail = crackle(d, 230*size)*np.clip((t-.16)*5, 0, 1)*np.exp(-t*2.2); return env(x*size+.32*tail*size, .001, .25)
def rocket(d):
    t = T(d); u = t/d; f = 640*2**(1.75*u**.8)*(1+.012*np.sin(2*np.pi*(17+9*u)*t)); a = np.minimum(1, u*7)*(1-u)**.55; return env((.20*np.sin(2*np.pi*np.cumsum(f)/SR)+.05*np.sin(4*np.pi*np.cumsum(f)/SR)+.42*filt(noise(rng, d), 'bandpass', [900, 6500])*(1-.6*u))*a, .01, .10)
# the band: a quiet start, the groove grows with the countdown, silence before midnight, then everyone plays
bar = lambda n: n*BAR
bed = score(DUR, bpm=240/BAR, seed=3, plan=[(0, bar(2), 1), (bar(2), bar(6), 2), (bar(6), IG[-1]+BAR, 3), (IG[-1]+BAR, MID-.001, -1), (MID-.001, bar(18), 3), (bar(18), DUR+1, -1)], ring_at=(), risers=((bar(2)-1.2, 1.2), (IG[-1]+BAR-1.5, 1.5)), target=-17.)
M = Mix(DUR)
# the sparkler never stops until it becomes the rocket
def lay(t0, t1, rate, g, pan=0.): M.add('spk', max(t0, 0), env(crackle(t1-max(t0, 0), rate), .03, .06), g, pan)
lay(0, ev['burn'][1], 210, .55, -.25); M.add('spk', 0, env(filt(noise(rng, ev['burn'][1]), 'bandpass', [3000, 9000]), .05, .2), .035)
SC = [57, 59, 61, 64, 66, 69, 71, 73, 76, 81]          # the countdown climbs, one step for each number
P = {'right': (.55, -.55), 'left': (-.55, .55), 'down': (0., 0.), 'in': (-.15, .15), 'in4': (.15, -.15), 'up': (0., 0.)}
for i, h in enumerate(ev['ig']):
    t = h['t']; nx = ev['ig'][i+1]['t'] if i+1 < len(IG) else t+BAR; pan = (-.3, -.35, 0, -.1, .15, 0, .05, .1, -.2, .4)[i]
    M.add('wr', t-.42, write(.42), .55, pan); M.add('hit', t, strike(SC[i]+12), .62+.02*i, pan*.6)
    for j, c in enumerate((0, 7, 12)): M.add('kal', t+.02*j, kalimba(SC[i]+12+c, 1.6), .20, (-.5, 0, .5)[j])
    lay(t-.42, t+.10, 520, .62, pan); lay(t+.10, nx-.74, 120, .34, pan)
    if i+1 < len(IG): d = .92; M.add('fx', nx-.80, whoosh(rng, d, .52, pan=P[h['out']], hi=6200 if h['out'][:2] == 'in' else 4600), .50)
M.add('fx', bar(2)-.86, whoosh(rng, .95, .52, pan=(-.2, .2), hi=6200), .55)
d = MID-ev['rocket']; M.add('fx', ev['rocket'], rocket(d-.10), .95, .1); lay(ev['rocket'], MID-.18, 160, .30)
for k, (t, x, y, z, s, blue) in enumerate(ev['shells']):
    big = s >= .9; far = 0. if big else min(1., .35+z*.6); M.add('bang', t+(0 if big else .05+.10*z), bang(s if not big else 1.15, far), (1.05 if k == 0 else .72) if big else .36, float(np.clip(x*2.4, -.8, .8)))
for j, c in enumerate((57, 64, 69, 73, 76, 81, 85, 88)): M.add('kal', MID+.012*j, kalimba(c+12, 2.6), .22, (j-3.5)/5)
for j, t in enumerate(np.arange(ev['melt'], CARD-.02, .045)): M.add('kal', t, kalimba((100, 97, 93, 90, 88, 85, 81, 78, 76, 73, 69, 66)[j % 12], .7), .13, .6-1.2*((j % 12)/11))
lay(ev['melt'], CARD+.9, 620, .40)
M.add('hit', CARD, strike(69), .85); M.add('hit', CARD, boom(rng), .55)
e = bar(18); M.add('hit', e, strike(69), .75); M.add('hit', e, boom(rng), .55)
for j, c in enumerate((57, 64, 69, 73, 76, 81, 88)): M.add('kal', e+.022*j, kalimba(c+12, 2.4), .24, (j-3)/4)
n = M.n; B = lambda k: M.b.get(k, np.zeros((n, 2), np.float32)); wet = verb(B('kal')*.6+B('hit')*.35+B('bang')*.55+B('fx')*.35+B('wr')*.3+B('spk')*.10, rng, d=2.3)
fxs = B('kal')+B('hit')+B('bang')+B('fx')*.8+B('wr')*.8+B('spk')*.55+wet*.6
duck = np.ones(n)
for t, g, k in [(t, .30, 9.) for t in IG]+[(MID, .62, 3.2), (CARD, .45, 5.)]:
    i = int(t*SR); u = T(1.4); m = min(len(u), n-i); duck[i:i+m] = np.minimum(duck[i:i+m], (1-g*np.exp(-u*k))[:m])
x = bed[:n]*duck[:, None]+fxs*.62; x = filt(x, 'highpass', 30)
i0, i1 = int((MID-.09)*SR), int((MID-.004)*SR); x[i0:i1] *= .02; f = int(.03*SR); x[i0-f:i0] *= np.linspace(1, .02, f)[:, None]      # the breath before midnight
f = int(.9*SR); x[-f:] *= (np.linspace(1, 0, f)**1.4)[:, None]; x = master(x, -14.); save(sys.argv[2], x)
from scipy.signal import resample_poly
print(f'{len(x)/SR:.2f} s  {lufs(x):.2f} LUFS  true peak {20*np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max()):.2f} dB')
