"""The sound of a film, in code: python sound.py <film.json> <out.wav>     The line plays a note for each stroke; then the drawing rings, and the band picks up."""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../january/src/film'))
from music import SR, T, filt, hz, Mix, kalimba, ring, noise, boom, verb, score, master, save, logdrum
ev = json.load(open(sys.argv[1])); DUR, td, t0 = ev['dur'], ev['td'], ev['t0']; rng = np.random.default_rng(ev['id']); M = Mix(DUR); key = ev['id'] % 5
def crackle(d, rate):
    n = int(d*SR); x = np.zeros(n+800); k = rng.poisson(rate*d)
    for i, g in zip(rng.integers(0, n, k), rng.gamma(1.2, .5, k)): L = int(rng.integers(60, 420)); x[i:i+L] += g*rng.standard_normal(L)*np.exp(-np.arange(L)/SR*900*rng.uniform(.6, 2.2))
    return filt(x[:n], 'bandpass', [2600, 11000])
def env(x, a=.02, r=.05): n = len(x); i, j = min(int(a*SR), n//2), min(int(r*SR), n//2); x = x.copy(); x[:i] *= np.linspace(0, 1, i); x[n-j:] *= np.linspace(1, 0, j)**1.5; return x
# night: air, and a cricket or two
t = T(DUR); air = filt(noise(rng, DUR), 'bandpass', [180, 900])*.012; ck = np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*27*t) > .2)*(np.sin(2*np.pi*1.35*t+key) > .35)*.010; M.add('air', 0, air+ck, 1., .35)
# the tip writes: a hiss that goes where the line goes, a note for every stroke
p = np.array(ev['path']); hiss = filt(noise(rng, td-t0), 'bandpass', [3200, 9500])*.05+crackle(td-t0, 420)*.55; tt = t0+np.arange(len(hiss))/SR; pan = np.interp(tt, p[:, 0], p[:, 1]*1.5-.75); hiss = env(hiss, .03, .05); M.add('spk', t0, np.stack([hiss*np.cos((pan+1)*np.pi/4), hiss*np.sin((pan+1)*np.pi/4)], 1)*1.4)
M.add('spk', td, env(crackle(DUR-td, 110), .05, .5), .32)
SC = [0, 2, 4, 7, 9]; root = 69; up = lambda k: root+12*(k//5)+SC[k % 5]; last = -1.; n = len(ev['starts']); line = np.linspace(0, 9, n)+rng.integers(-1, 2, n)
for i, (s, x) in enumerate(zip(ev['starts'], ev['pan'])):
    if s-last < .065: continue
    last = s; M.add('kal', s, kalimba(up(int(np.clip(round(line[i]), 0, 11))), 1.4), .30+.10*(i == 0), float(np.clip(x*1.4-.7, -.8, .8)))
# finished: it rings
M.add('hit', td, boom(rng), .42)
for c, m in enumerate((57, 64, 69, 73, 76, 81)): M.add('kal', td+.014*c, kalimba(m+12, 2.4), .22, (c-2.5)/4)
for a in ev['rings']: b = T(.30); M.add('ring', a, ring(.26), .50, .05); M.add('ring', a, np.tanh(2*np.sin(2*np.pi*168*b))*(.6+.4*np.sin(2*np.pi*31*b))*np.minimum(1, np.minimum(b*60, (.30-b)*40)), .085)
for c, m in enumerate((69, 76, 81, 85)): M.add('kal', ev['type']['num']+.05*c, kalimba(m+12, 2.), .22, (c-1.5)/3)
bar = td/2; bed = score(DUR, bpm=240/bar, seed=ev['id'], plan=[(0, td-.001, -1), (td-.001, DUR+1, 2+(ev['id'] % 2))], ring_at=(), risers=(), target=-17.)
n = M.n; B = lambda k: M.b.get(k, np.zeros((n, 2), np.float32)); wet = verb(B('kal')*.7+B('ring')*.45+B('hit')*.3+B('spk')*.10, rng, d=2.2); fx = B('kal')+B('ring')+B('hit')+B('spk')*.55+B('air')+wet*.6
duck = np.ones(n)
for a in ev['rings']: i = int(a*SR); u = T(.5); m = min(len(u), n-i); duck[i:i+m] = np.minimum(duck[i:i+m], (1-.45*np.exp(-u*5))[:m])
x = filt(bed[:n]*duck[:, None]*.85+fx*.62, 'highpass', 30); f = int(.7*SR); x[-f:] *= (np.linspace(1, 0, f)**1.3)[:, None]; save(sys.argv[2], master(x, -14.))
