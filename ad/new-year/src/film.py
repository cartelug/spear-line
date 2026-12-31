"""The New Year film, 30 s, 1080x1920. A sparkler on the gold line counts down a list for 2027, then midnight over the river, then the number. One camera move, no cuts.
  python film.py <work> sheet out.jpg <a> <b> <n> [cols]     python film.py <work> at out.jpg t1 t2 …     python film.py <work> render out.mp4 [a b]     python film.py <work> events out.json
SCALE=.5 draws small, SUB=4 sub-frames, FPS=60."""
import sys, os, json, time, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, f'{HERE}/../../january/src/film']
from gfx import *; from engine import bezier, encoder, halton
BAR = 30/19; BEAT = BAR/4; DUR = 30.; MID = 13*BAR; CARD = 15*BAR; FPS = int(os.environ.get('FPS', 60)); SUB = int(os.environ.get('SUB', 8)); PXY = lambda x, y: ((x/W-.5)*ASP, y/H-.5)
def sm(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def ss(x): x = np.clip(x, 0, 1); return x**3*(x*(6*x-15)+10)
def out3(x): return 1-(1-np.clip(x, 0, 1))**3
def back(x): x = np.clip(x, 0, 1); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def ramp(t, a, d): return float(sm((t-a)/d))
def T_(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = x, y, z; return M
def S_(k): return np.diag([k, k, k, 1.])
def R3(yaw=0, pitch=0, roll=0):
    a, b, c = np.radians([yaw, pitch, roll]); Y = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); X = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Y@X@Z
def R_(*a): M = np.eye(4); M[:3, :3] = R3(*a); return M
# ---- one-stroke numerals, 1 high; a numeral may need a second stroke, the spark hops between them
c_ = 'c'
NUM = {'0': [[(.33, 0), (.13, .09), (.02, .32), (.02, .68), (.13, .91), (.33, 1), (.53, .91), (.64, .68), (.64, .32), (.53, .09), (.33, 0)]],
 '1': [[(.40, 1), (.40, .5), (.40, .01, c_), (.12, .25)]],
 '2': [[(.04, .27), (.11, .08), (.32, 0), (.54, .08), (.61, .27), (.53, .48), (.30, .74), (.04, .985, c_), (.35, .985), (.66, .985)]],
 '3': [[(.05, .13), (.28, 0), (.53, .07), (.59, .25), (.50, .41), (.25, .47, c_), (.52, .53), (.64, .73), (.55, .93), (.31, 1), (.10, .95), (.0, .82)]],
 '4': [[(.48, .0), (.25, .36), (.01, .715, c_), (.35, .715), (.70, .715)], [(.48, .0), (.48, .5), (.48, 1)]],
 '5': [[(.58, .015), (.36, .015), (.14, .015, c_), (.10, .24), (.075, .45, c_), (.32, .35), (.55, .45), (.64, .67), (.55, .90), (.32, 1), (.11, .95), (.0, .82)]],
 '6': [[(.50, .0), (.26, .18), (.08, .45), (.02, .70), (.12, .92), (.33, 1), (.55, .92), (.64, .70), (.55, .49), (.34, .41), (.12, .50), (.02, .70)]],
 '7': [[(.03, .015), (.33, .015), (.63, .015, c_), (.42, .47), (.24, 1)]],
 '8': [[(.54, .11), (.33, 0), (.12, .10), (.09, .29), (.33, .465), (.57, .60), (.65, .79), (.53, .95), (.33, 1), (.13, .95), (.01, .79), (.09, .60), (.33, .465), (.57, .29), (.54, .11)]],
 '9': [[(.64, .30), (.55, .51), (.33, .59), (.11, .51), (.02, .30), (.11, .08), (.33, 0), (.55, .08), (.64, .30), (.58, .55), (.40, .82), (.16, 1)]]}
WID = {'1': .42, '4': .70}; LOOP = {'0': (.33, .5, .31, .5), '6': (.33, .705, .31, .295), '8': (.33, .735, .32, .27), '9': (.33, .295, .31, .295)}      # loop: middle and half-sizes
TUBE = .080
# ---- the list. pic; photo scale and top-left corner; numeral and its middle and height (px); in front of the photo's back ('mid') or behind everything but the sky ('sky'); how the camera leaves
WORLDS = [
 dict(n='10', pic=73, sc=1.10, at=(-60, 60), num=(360, 550, 428), layer='sky', out='in', say='roofing sheets.', amb=1.0),
 dict(n='9', pic=69, sc=1.10, at=(-50, 250), num=(330, 595, 513), layer='sky', out='right', say='bags of cement.', amb=1.0),
 dict(n='8', pic=382, sc=1.12, at=(-60, 330), num=(560, 605, 532), layer='mid', out='in', say='hands. One table.', amb=.8, lit=.48),
 dict(n='7', pic=97, sc=1.12, at=(-60, 250), num=(500, 600, 522), layer='sky', out='down', trail='front', say='seats. Grandma has hers.', amb=1.0),
 dict(n='6', pic=365, sc=1.12, at=(-40, 330), num=(620, 605, 532), layer='sky', out='in', say='in the morning. Wait!', amb=1.0),
 dict(n='5', pic=124, sc=1.14, at=(-70, 225), num=(520, 605, 532), layer='mid', out='left', say='sacks of rice. One nap.', amb=.9, lit=.62),
 dict(n='4', pic=99, sc=1.12, at=(-60, 180), num=(560, 605, 532), layer='sky', out='in4', say='wheels. Any road.', amb=1.0),
 dict(n='3', pic=206, sc=1.10, at=(-50, 130), num=(610, 560, 470), layer='mid', out='right', say='bedrooms. No beds yet.', amb=.9, lit=.55),
 dict(n='2', pic=351, sc=1.12, at=(-60, 20), num=(420, 615, 551), layer='sky', out='right', say='countries. One road.', amb=1.0),
 dict(n='1', pic=16, sc=1.10, at=(-50, 330), num=(800, 630, 570), layer='mid', out='up', say='call.', amb=1.0)]
N = len(WORLDS); IG = [0.]+[(i+2)*BAR for i in range(N)]+[MID]       # when each numeral lights: 1..10, then midnight
EXT = {'right': (.70, 0, .06, 30, 0, 0), 'left': (-.70, 0, .06, -30, 0, 0), 'down': (0, 1.12, .05, 0, -26, 0), 'up': (0, -1.45, 0, 0, 0, 0)}
def resample(P, step):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(int(d[-1]/step), 2); s = np.linspace(0, d[-1], n); return np.stack([np.interp(s, d, P[:, k]) for k in range(P.shape[1])], 1)
def curve3(pts, per=16):
    """Catmull-Rom through 3D points."""
    P = np.array(pts, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); t = np.linspace(0, 1, per, endpoint=False)[:, None]; o = []
    for i in range(1, len(Q)-2): a, b, c, d = Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
class Path:
    """A chain of pieces; each: points (n,3), kind 1 numeral / 0 thin trail, times at which the spark passes."""
    def __init__(s): s.P, s.K, s.TP, s.R, s.B = [], [], [], [], []
    def add(s, P, kind, t0, t1, r, ease=None, step=.004, burn=1e9):
        P = resample(np.asarray(P, float), step if kind > .5 else step*1.4); n = len(P); u = np.linspace(0, 1, n); f = np.interp(u, (ease or (lambda x: x))(np.linspace(0, 1, 400)), np.linspace(0, 1, 400)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        rr = np.full(n, r) if kind < .5 else r*np.sqrt(np.clip(1-np.clip(1-np.minimum(d, d[-1]-d)/r, 0, 1)**2, .0004, 1)); s.P.append(P); s.K.append(np.full(n, float(kind))); s.TP.append(t0+(t1-t0)*f); s.R.append(rr); s.B.append(np.full(n, float(burn)) if np.ndim(burn) == 0 else np.interp(u, np.linspace(0, 1, len(burn)), burn)); return s
    def head(s, t):
        """Where the spark is at time t (None: not on this path)."""
        for P, T in zip(s.P, s.TP):
            if T[0] <= t <= T[-1]: return np.array([np.interp(t, T, P[:, k]) for k in range(3)])
        for a in range(len(s.P)-1):
            if s.TP[a][-1] <= t <= s.TP[a+1][0]: return s.P[a][-1]*1.
        return None
    def mesh(s, card, sides=20):
        V, I, o = [], [], 0; a = np.linspace(0, 2*np.pi, sides, endpoint=False)
        for P, K, TP, R, B in zip(s.P, s.K, s.TP, s.R, s.B):
            t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)+1e-12; n = np.zeros_like(P); v = np.cross(t[0], [0, 0, 1.]); n[0] = v/(np.linalg.norm(v)+1e-9)
            for i in range(1, len(P)): v = n[i-1]-t[i]*np.dot(n[i-1], t[i]); n[i] = v/(np.linalg.norm(v)+1e-9)
            b = np.cross(t, n); m = len(P); X = np.zeros((m, sides, 15), 'f4'); X[:, :, 0:3] = P[:, None]; X[:, :, 3:6] = n[:, None]; X[:, :, 6:9] = b[:, None]; X[:, :, 9] = np.cos(a); X[:, :, 10] = np.sin(a); X[:, :, 11] = R[:, None]; X[:, :, 12] = TP[:, None]; X[:, :, 13] = K[:, None]; X[:, :, 14] = B[:, None]; V.append(X.reshape(-1, 15))
            i = np.arange(m-1)[:, None]*sides+np.arange(sides); j = np.arange(m-1)[:, None]*sides+(np.arange(sides)+1) % sides; I.append(np.stack([i, j, i+sides, j, j+sides, i+sides], -1).reshape(-1)+o); o += m*sides
        return card.tubeva(np.vstack(V), np.concatenate(I))
def strokes(txt, cx, cy, h, lean=.045):
    """Numeral strokes in frame units, centred on (cx, cy) px; each stroke leans a little into depth so crossings read as over and under."""
    w = [WID.get(q, .66) for q in txt]; gap = .20; tw = sum(w)+gap*(len(w)-1); x = -tw/2; out = []
    for q, v in zip(txt, w):
        for st in NUM[q]:
            P = bezier(st, 22); X = (P[:, 0]+x)*h+cx; Y = (P[:, 1]-.5)*h+cy; a, b = PXY(X, Y); k = np.linspace(0, 1, len(P)); out.append((q, x, np.c_[a, b, lean*(.5-k)*h/600]))
        x += v+gap
    return out
def loopat(q, x, cx, cy, h):
    a, b, rx, ry = LOOP[q]; return *PXY((a+x)*h+cx, (b-.5)*h+cy), rx*h/H, ry*h/H
def sparks(rng, path, t0, t1, rate, sp=.34, life=(.18, .62), size=(.0006, .0017), g=.62, bright=(2.2, 11.), kick=0.):
    n = int(rate*(t1-t0)); te = np.sort(rng.uniform(t0, t1, n)); p = np.array([path.head(t) if path.head(t) is not None else (9, 9, 9) for t in te]); ok = p[:, 0] < 8; te, p = te[ok], p[ok]; n = len(te)
    q = np.array([path.head(t-.012) if path.head(t-.012) is not None else a for t, a in zip(te, p)]); vel = (p-q)/.012; d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); s = sp*rng.gamma(2.2, .42, n)[:, None]; v = d*s*[1, 1, .7]+vel*.10; v[:, 1] -= .05+kick
    a = np.zeros((n, 14), 'f4'); a[:, :3] = p; a[:, 3:6] = v; a[:, 6] = te; a[:, 7] = rng.uniform(*life, n); a[:, 8] = rng.uniform(*size, n); a[:, 9] = rng.random(n); a[:, 10] = g; a[:, 11] = 2.6; a[:, 13] = np.exp(rng.uniform(np.log(bright[0]), np.log(bright[1]), n)); return a
def shell(rng, c, t, n, speed, life, g=.16, drag=1.5, size=.0024, bright=5., blue=False, lags=9, dl=.030, squash=1.):
    d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); s = speed*(.90+.13*rng.random((n, 1))); s[::4] *= .62; v = d*s; v[:, 1] *= squash; L = np.repeat(np.arange(lags), n)*dl; a = np.zeros((n*lags, 14), 'f4'); a[:, :3] = c; a[:, 3:6] = np.tile(v, (lags, 1)); a[:, 6] = t; lf = np.tile(rng.uniform(.75, 1.1, n)*life, lags); a[:, 7] = lf; k = L/(dl*lags)
    a[:, 8] = size*(1-.55*k); a[:, 9] = np.tile(rng.random(n), lags)+(3. if blue else 0.); a[:, 10] = g; a[:, 11] = drag; a[:, 12] = L; a[:, 13] = bright*(1-k)**1.6; return a

class Film:
    def __init__(f, work, scale=1.):
        f.w = work; f.c = Card(scale); f.rng = np.random.default_rng(2027); f.meta = json.load(open(f'{work}/ny/spr/sprites.json')); f.sp = {}; f.build()
    # ---------------------------------------------------------------- paths, once
    def exitof(f, i):
        """Frame of the next world inside world i (0 is the river with 2026)."""
        if i == 0:
            x, y, rx, ry = f.L0; sh = 2.18*rx/ASP; z = .70*sh*D0; return T_(x, y, z)@S_(sh), sh, (x, y, z)
        w = WORLDS[i-1]; k = w['out']
        if k[:2] == 'in':
            if k == 'in4': cx, cy, h = w['num']; x, y = PXY(cx+(.315-.35)*h, cy+(.55-.5)*h); sh = .56*h/H
            else: x, y, rx, ry = f.loops[i]; sh = max(2.18*ry, 2.18*rx/ASP)
            z = .70*sh*D0; return T_(x, y, z)@S_(sh), sh, (x, y, z)
        dx, dy, dz, ya, pi, ro = EXT[k]; return T_(dx, dy, dz)@R_(ya, pi, ro), 1., (dx, dy, dz)
    def build(f):
        rng = f.rng; W0 = (540, 672, 288); f.y0 = .145     # the year that is ending, over the water
        f.loops = {}; st0 = strokes('2026', *W0); f.L0 = loopat('6', st0[-1][1], *W0)
        for i, w in enumerate(WORLDS, 1):
            cx, cy, h = w['num']; ss_ = strokes(w['n'], cx, cy, h); w['st'] = ss_
            for q, x, P in ss_:
                if q in LOOP: f.loops[i] = loopat(q, x, cx, cy, h)
        f.A = [f.exitof(i) for i in range(N+1)]; f.paths = []; f.parts = []; f.sch = []; f.back = []
        # 2026 burns away from left to right
        p = Path(); t = .22; r0 = TUBE*W0[2]/H; fuse = curve3([(-.62, .02, -.25), (-.42, .035, -.10), (-.30, st0[0][2][0, 1]+.03, 0), st0[0][2][0]]); burn = Path(); burn.add(fuse, 0, -.25, t, .0035); prev = None
        durs = [.42, .40, .42, .40]
        for (q, x, P), d in zip(st0, durs):
            if prev is not None: burn.add(curve3([prev, (prev+P[0])/2+[0, -.012, -.03], P[0]]), 0, t, t+.05, .003); t += .05
            keep = q == '6'; P2 = resample(P, .004); u = np.linspace(0, 1, len(P2)); p.add(P2, 1, -9, -8.9, r0, burn=(t+d*u if not keep else 1e9)); burn.add(P2, 0, t, t+d, .0001); t += d; prev = P[-1]
        f.t6 = t; E = np.array(f.A[0][2]); tx = IG[1]-.60; burn.add(curve3([prev, prev*.6+E*.4+[-.012, 0, -.04], E+[0, 0, -.03], E]), -1, tx-.16, tx, .0035); f.burn = burn; f.paths.append(p); f.sch.append(None)
        pa = [sparks(rng, burn, 0., t, 1500, sp=.42, kick=.05), sparks(rng, burn, t, tx, 1500, sp=.30)]; b = sparks(rng, burn, .2, t, 1100, sp=.10, life=(.5, 1.25), g=.30, size=(.0005, .0014), bright=(1.2, 5.)); pa.append(b); f.parts.append(np.vstack(pa))
        for i, w in enumerate(WORLDS, 1):
            p = Path(); st = w['st']; h = w['num'][2]; r = TUBE*h/H; ig = IG[i]; Ai, sh, Q = f.A[i-1]; tx = ig-.60; tw = ig-.44
            e0 = np.linalg.inv(Ai)@np.array([*f.E(i-1), 1.]); a = e0[:3]; b = st[0][2][0]; m = (a+b)/2; tan = (st[0][2][3]-b); tan /= np.linalg.norm(tan)
            p.add(curve3([a, a*.62+b*.38+[0, .02, -.05], b-tan*.05+[0, 0, -.02], b]), 0 if i > 1 and WORLDS[i-2]['out'][:2] != 'in' else -1, tx, tw, .0042); L = np.array([np.linalg.norm(np.diff(P, axis=0), axis=1).sum() for _, _, P in st]); hop = .045*(len(st)-1); tt = tw
            for j, (q, x, P) in enumerate(st):
                if j: c = st[j-1][2][-1]; p.add(curve3([c, (c+P[0])/2+[0, 0, -.05], P[0]]), 0, tt, tt+.045, .004); tt += .045
                d = (ig-tw-hop)*L[j]/L.sum(); p.add(P, 1, tt, tt+d, r, ease=(lambda x: x**.92)); tt += d
            z = st[-1][2][-1]; t1 = IG[i+1]-.60 if i < N else MID; t0 = IG[i+1]-.84 if i < N else ig+.86; E = np.array(f.E(i)); td = st[-1][2][-1]-st[-1][2][-4]; td /= np.linalg.norm(td)
            if w['out'] == 'up': p.add(curve3([z, z+[-.05, -.02, -.04], z+[-.10, -.12, -.03], (z*[.5, 1, 1]+[0, -.30, 0]), E]), 0, t0, t0+.36, .005)
            elif w['out'][:2] == 'in': p.add(curve3([z, z+td*.05+[0, 0, -.05], E+[0, 0, -.06], E]), -1, t0, t1, .0042)
            else: p.add(curve3([z, z+td*.05+[0, 0, -.03], z*.45+E*.55+[0, .02, -.02], E]), 0, t0, t1, .0042)
            f.paths.append(p); f.back.append(np.vstack([sparks(rng, p, tx, tw, 1800, sp=.28), sparks(rng, p, ig, t0, 1100, sp=.34), sparks(rng, p, t0, t0+.36 if w['out'] == 'up' else t1, 1900, sp=.28)])); f.parts.append(np.vstack([sparks(rng, p, tw, ig, 2600, sp=.40), sparks(rng, p, ig-.01, ig+.05, 5200, sp=.75, life=(.3, .9))]))
        # midnight: the rocket, the burst, four comets write the year
        f.trk = IG[N]+1.22; e = np.linalg.inv(f.A[N][0])@np.array([*f.E(N), 1.]); f.BU = np.array([.015, -.47, .02]); p = Path(); p.add(curve3([e[:3], e[:3]*.6+f.BU*.4+[.03, 0, 0], e[:3]*.25+f.BU*.75+[-.02, 0, 0], f.BU]), 0, f.trk, MID, .004, ease=lambda x: 1-(1-x)**1.7); f.rocket = p
        f.parts.append(np.vstack([sparks(rng, p, f.trk, MID, 2600, sp=.16, life=(.3, .8), g=.5)])); Y = (540, 660, 360); f.year = []; ys = strokes('2027', *Y); yp = []; f.ty = MID+.86; f.tb = CARD-.52
        for j, (q, x, P) in enumerate(ys):
            p = Path(); b = P[0]; a = f.BU; d = np.array([(j-1.5)*.16, -.10-.03*(j % 2), -.06]); p.add(curve3([a, a+d*.8, (a+d)*.35+b*.65+[(j-1.5)*.05, -.04, 0], b]), 0, MID, MID+.36, .0045, ease=lambda x: x**.8); u = resample(P, .004); s = np.linspace(0, 1, len(u)); p.add(u, 1, MID+.36, f.ty, TUBE*Y[2]/H, burn=f.tb+.07*j+.34*s); f.year.append(p)
            yp += [sparks(rng, p, MID, f.ty, 2000, sp=.30)]; k = Path(); k.add(u, 0, f.tb+.07*j, f.tb+.07*j+.34, .001); yp += [sparks(rng, k, f.tb+.07*j, f.tb+.07*j+.34, 5200, sp=.17, life=(.6, 1.7), g=.34, size=(.0005, .0016), bright=(1.4, 7.))]
        f.parts.append(np.vstack(yp))
        # shells: (time, x, y, z, size, blue)
        f.SH = [(MID, .015, -.47, .02, 1.0, 0), (MID+.80, -.20, -.36, .5, .62, 1), (MID+1.18, .24, -.42, .55, .70, 0), (MID+1.60, -.02, -.50, .7, .55, 0), (MID+2.02, -.26, -.44, .6, .6, 0), (MID+2.38, .20, -.34, .7, .55, 1), (CARD, 0., -.46, .5, .95, 0)] + [(CARD+BAR*k*.5+.03, x, y, .75, s, b) for k, x, y, s, b in ((1, -.25, -.38, .5, 0), (2, .27, -.46, .55, 1), (3, -.12, -.52, .5, 0), (4, .22, -.36, .5, 0), (5, -.28, -.48, .55, 1), (6, .06, -.54, .5, 0), (7, .24, -.47, .5, 0))]
        f.parts.append(np.vstack([shell(rng, (x, y, z), t, int(150*(1.7 if s >= .95 else 1)), .62*s+.10, 1.15+.55*s, blue=bool(b), size=.0017*(.7+.5*s), bright=2.3 if s >= .95 else 2.1) for t, x, y, z, s, b in f.SH]))
        f.nw = [p.mesh(f.c) for p in f.paths]; f.burnva = f.burn.mesh(f.c, 10); f.rva = f.rocket.mesh(f.c, 10); f.yva = [p.mesh(f.c) for p in f.year]; f.pv = [(f.c.parva(a[np.argsort(a[:, 6])]), np.sort(a[:, 6]), float(a[:, 7].max()+a[:, 12].max())) for a in f.parts]; f.bv = [None]+[(f.c.parva(a[np.argsort(a[:, 6])]), np.sort(a[:, 6]), float(a[:, 7].max()+a[:, 12].max())) for a in f.back]
        f.por = {}; f.full = f.c.porva(np.array([[-4, -4, 0, 0], [4, -4, 0, 0], [4, 4, 0, 0], [-4, 4, 0, 0]], float), np.array([0, 1, 2, 0, 2, 3]))
        for i in range(0, N):
            if i and WORLDS[i-1]['out'][:2] != 'in': continue
            if i and WORLDS[i-1]['out'] == 'in4': cx, cy, h = WORLDS[i-1]['num']; q = [PXY((a-.35)*h+cx, (b-.5)*h+cy) for a, b in ((.48, .0), (.01, .715), (.48, .715))]; q = resample(np.array(q+q[:1]), .01); c = q.mean(0); e = q
            else: x, y, rx, ry = f.L0 if i == 0 else f.loops[i]; a = np.linspace(0, 2*np.pi, 73); c = np.array([x, y]); n = .86; e = np.c_[x+np.sign(np.cos(a))*abs(np.cos(a))**n*rx, y+np.sign(np.sin(a))*abs(np.sin(a))**n*ry]
            v = [[*c, .0, 0]]+[[*q, .0, 1] for q in e]; m = len(e); f.por[i] = f.c.porva(np.array(v), np.stack([np.zeros(m-1), np.arange(1, m), np.arange(2, m+1)], -1).ravel())
        f.win = [(0., IG[1]-.10)]+[(IG[i]-(.72 if WORLDS[i-2]['out'][:2] != 'in' or i == 1 else .72), IG[i+1]-.08 if i < N else f.trk+.42) for i in range(1, N+1)]
    def E(f, i):
        """Where the line leaves world i, in its own frame."""
        if i == 0: return f.A[0][2]
        w = WORLDS[i-1]; k = w['out']; x, y, z = f.A[i][2]
        return {'in': (x, y, z), 'ri': (.35, -.05, .0), 'le': (-.35, -.05, 0.), 'do': (.085, .56, 0.), 'up': (0., -.86, 0.)}[k[:2]]
    # ---------------------------------------------------------------- camera
    def tr(f, i):
        """How far the camera has gone from world i to the next, 0..1."""
        return (IG[i+1]-.74, IG[i+1]-.10) if i < N else (IG[N]+.84, MID+.02)
    def camera(f, t):
        """(world it belongs to, camera matrix in that world's frame, scale, lens shift)"""
        i = 0
        while i < N and t >= f.tr(i)[1]: i += 1
        if i == N and t >= f.tr(N)[1]: i = N+1
        n = lambda a, s: np.sin(t*a+s)+.55*np.sin(t*a*2.17+s*3.1)
        yaw = 7.0*np.sin(np.pi*t/BAR*.5+.6)+.22*n(3.1, 1.); pit = 1.0*np.sin(np.pi*t/BAR*.37+2.)+.18*n(2.7, 2.); rol = 1.1*np.sin(np.pi*t/BAR*.29)+.12*n(2.2, 4.); shift = 0.; dist = 1.; k = 1.; Q = np.zeros(3); ang = np.zeros(3)
        if i == 0:
            a, b = f.tr(0); x6 = f.L0[0]; e = ss(ramp(t, .15, 1.25)); hd = f.burn.head(min(t, f.t6)); hx = 0. if hd is None else hd[0]; foll = ramp(t, .25, .7); Qa = np.array([hx*.80*foll, +.05*foll, 0.]); ka = 1.-.42*ramp(t, .1, 1.5); yaw = yaw*.4+20*np.sin(np.pi*min(t/f.t6, 1)*.95)*foll-10*foll; e = float(ss((t-a)/(b-a))); shift = f.y0*(1-ramp(t, a-.15, b-a+.1)); A, sh, Qe = f.A[0]; Qe = np.array(Qe); k = ka*(sh/ka)**e; q = (ka-k)/(ka-sh); Q = Qa+(Qe-Qa)*q; yaw = yaw*(1-e)+7.0*np.sin(np.pi*t/BAR*.5+.6)*e
        elif i <= N:
            w = WORLDS[i-1]; a, b = f.tr(i); u = (t-a)/(b-a); A, sh, Qe = f.A[i]; Qe = np.array(Qe); push = 1.0-.035*sm((t-IG[i]+.2)/1.2); punch = .030*np.exp(-max(t-IG[i], 0)*7)*(t >= IG[i]); dist = push-punch
            if w['out'][:2] == 'in': e = float(ss(u)); k = sh**e; Q = Qe*(1-k)/(1-sh); dist = dist*(1-e)+e; rol += 9*np.sin(np.pi*e)*(1 if i % 2 else -1)
            elif w['out'] == 'up': e = float(ss(u)); Q = Qe*e; dist = dist*(1-e)+e; pit += 12*np.sin(np.pi*e); shift = .44*ramp(t, a+.5, b-a-.5)
            else: e = float(ss(u)); Q = Qe*e+np.array([0, 0, -.0]); ang = np.array(EXT[w['out']][3:])*e; dist = (dist*(1-e)+e)*(1+.16*np.sin(np.pi*e)); rol += (5 if w['out'] == 'right' else -5)*np.sin(np.pi*e)*(w['out'] != 'down')
        else:
            g = ss((t-MID)/1.15); shift = .44+(f.y0-.44)*float(g); u = t-MID; dist = 1.+.26*float(out3(u/1.6)-0)*(1-.35*ramp(t, MID+1.2, 2.))+.05*np.exp(-u*5)*np.sin(u*30)*.0; yaw = yaw*.55+9*np.sin((t-MID)*.42)*(1-ramp(t, CARD-.6, 1.5)); pit = pit*.5; rol = rol*.6; hit = np.exp(-u*4.2); yaw += hit*1.1*np.sin(u*41); pit += hit*.9*np.sin(u*37+1)
            if t >= CARD: v = t-CARD; dist += .02*np.exp(-v*5)*np.cos(v*20); yaw *= .6; pit *= .6
        # the sky is one sky: it keeps turning with every whip instead of starting again in the next scene
        ex = EXT.get(WORLDS[i-1]['out']) if 1 <= i <= N else None; e = 0. if ex is None or not ex[4] else ang[1]/ex[4]; cy = -60.+sum(EXT[w['out']][3] for w in WORLDS[:max(i, 1)-1] if w['out'] in EXT) if i <= N else 0.
        Rd = np.eye(4); Rd[:3, :3] = R3(yaw, pit, rol); f.SR = R3(cy+ang[0], .5*ang[1]*(1-e)*2, 0)@Rd[:3, :3]; return i, T_(*Q)@R_(*ang)@S_(k)@Rd@T_(0, 0, -D0*dist), k, shift
    # ---------------------------------------------------------------- pictures
    def tx(f, kind, pic):
        k = (kind, pic)
        if k not in f.sp:
            p = f'{f.w}/{dict(img="up", nrm="ny", mat="matte")[kind]}/SL-{pic:03d}{"-n" if kind == "nrm" else ""}.png'
            if kind == 'img' and not os.path.exists(p): p = f'{f.w}/fixed/SL-{pic:03d}.png' if os.path.exists(f'{f.w}/fixed/SL-{pic:03d}.png') else f'C:/Users/shyak/OneDrive/Desktop/dpsealrien/Spear-Line-pictures-unzipped/SL-{pic:03d}.png'
            a = cv2.imread(p, cv2.IMREAD_GRAYSCALE if kind == 'mat' else cv2.IMREAD_UNCHANGED); f.sp[k] = f.c.tex(a if kind == 'mat' else a[:, :, ::-1] if kind == 'img' else a[:, :, [2, 1, 0, 3]]); 
            if kind == 'nrm': f.sp[('mid', pic)] = float(np.median(a[..., 0]))/255
        return f.sp[k]
    def rot(f, M): Q = M[:3, :3]; return Q/np.cbrt(max(np.linalg.det(Q), 1e-12))
    def world(f, fbo, i, V, t, portal=None):
        """V: world i's frame to the camera's."""
        c = f.c; w = WORLDS[i-1]; M = c.P@V; iV = np.linalg.inv(V); eye = iV[:3, 3]; Rw = f.rot(iV).T*1.; p = f.paths[i]; ig = IG[i]; age = t-ig; pic = w['pic']; img, nrm = f.tx('img', pic), f.tx('nrm', pic); hh = w['sc']; a = img.width/img.height; pw = hh*H*a
        x0, y0 = w['at']; cx, cy = PXY(x0+pw/2, y0+hh*H/2); PM = T_(cx, cy, 0)@S_(hh); inv = lambda q: ((q[0]-cx)/hh, (q[1]-cy)/hh, q[2]/hh); ey = inv(eye); home = inv((0, 0, -D0))
        # light: the head of the spark, and points along the numeral as far as it is written
        L = []; hd = p.head(t) if t < (IG[i+1] if i < N else f.trk) else None; fl = 1+.16*np.sin(t*47)+.10*np.sin(t*83+1)
        if hd is not None: L.append((inv((hd[0], hd[1], hd[2]-.10)), .20/hh, np.array([1., .50, .18])*7.*fl*w.get('lit', 1.)))
        pulse = float(np.exp(-max(age, 0)*2.6))*(age >= 0); D = [(q, tp) for q, tp, kd in zip(p.P, p.TP, p.K) if kd[0] > .5]; Pn = np.vstack([q for q, _ in D]); Tn = np.concatenate([q for _, q in D]); idx = np.linspace(0, len(Pn)-1, 11).astype(int)
        for j in idx:
            if Tn[j] <= t: L.append((inv((Pn[j, 0], Pn[j, 1], -.13)), .22/hh, np.array([1., .50, .17])*(.62+1.5*np.exp(-(t-Tn[j])*5)+2.1*pulse)*w.get('lit', 1.)))
        fe = (.085, .105) if (w['layer'] == 'mid') else (-.5, .1); kw = dict(eye=home, lights=L, amp=.34, dref=f.sp[('mid', pic)], amb=.60*w['amb'], cool=(.30, .52, .95), fill=.030+.09*pulse, emis=w.get('emis', 0.), feather=fe)
        def tube():
            if portal is not None: k, tex = portal; c.portal(fbo, M, f.por[i], tex, k)
            c.tube(fbo, M, f.nw[i], t, eye, Rw, base=.42+.10*np.sin(t*9)*.3, pulse=1.5*pulse, near=.10)
            if w.get('trail') != 'front': f.fly(fbo, M, i, t, wd=i, back=True)
            if hd is not None: c.glow(fbo, M, hd, .15, np.array([1., .56, .20])*1.25*fl, 1., np.floor(t*24)); 
        def photo(mat=None): c.photo(fbo, M@PM, img, nrm, mat=mat, **{k: v for k, v in kw.items()})
        if w['layer'] == 'sky': tube(); photo()
        else: photo(); tube(); photo(f.tx('mat', pic)) if w.get('front', True) else None
        f.fly(fbo, M, i, t, wd=i)
        if w.get('trail') == 'front': f.fly(fbo, M, i, t, wd=i, back=True)
    def before(f, j, M):
        """The same world as the camera saw it one sub-frame ago."""
        p = f.prev; return M if j is None or p is None or j not in p else f.c.P@p[j]
    prev = None; now = {}; tprev = -9.; fast = 0.; dt = .001
    def fly(f, fbo, M, i, t, streak=.022, scl=1., wd=None, back=False):
        va, te, life = (f.bv if back else f.pv)[i]; streak = streak*(1-f.fast)+min(f.dt, streak)*f.fast; b = int(np.searchsorted(te, t)); a = int(np.searchsorted(te, t-life))
        if b > a: f.c.par(fbo, M, va, b, t, streak=streak, scl=scl, M0=f.before(wd, M))
    def river(f, fbo, V, t, yearend=False, portal=None):
        c = f.c; M = c.P@V; iV = np.linalg.inv(V); eye = iV[:3, 3]; Rw = f.rot(iV).T; R = f.rot(iV); h = V[:3, :3]@np.array([0, 0, 1.]); yh = .5-(h[1]/h[2]*F+2*c.shift)/2; top = c.above; flash = np.zeros(3); fp = (.5, .7)
        if yearend:
            for ts, x, y, z, s, b in f.SH:
                a = t-ts
                if 0 <= a < 2.4: q = M@np.array([x, y, z, 1.]); fp_ = ((q[0]/q[3]+1)/2, (q[1]/q[3]-2*c.shift+1)/2); g = np.exp(-a*3.2)*s**1.5; flash += np.array([1., .40, .09] if not b else [.45, .62, 1.])*.055*g; fp = fp_ if g > .25 else fp
        c.sky(top, R, warm=.62, tm=t, flash=flash, fpos=fp); top.use(); c.mode('a'); c.set('shore', yh=float(yh), asp=ASP, pan=float(np.arctan2(R[0, 2], R[2, 2])*.9+.3), sc=1.); c.va['shore'].render(moderngl.TRIANGLE_STRIP)
        def air(to):
            if yearend:
                f.fly(to, M, N+3, t, streak=.045, wd=N+1)
                if t < MID+.4: c.tube(to, M, f.rva, t, eye, Rw, base=.4, near=.02); 
                f.fly(to, M, N+1, t, wd=N+1)
                for p, va in zip(f.year, f.yva):
                    if MID <= t < f.tb+.8: c.tube(to, M, va, t, eye, Rw, base=.42, pulse=1.4*float(np.exp(-max(t-f.ty, 0)*2.4))*(t >= f.ty), near=.05)
                    hd = p.head(t) if t <= f.ty+.05 else None
                    if hd is not None: c.glow(to, M, hd, .11, np.array([1., .54, .18])*1.2*ramp(t, MID+.04, .3), 1., np.floor(t*24))
                f.fly(to, M, N+2, t, wd=N+1); a = t-MID
                if a < 0 and t > f.trk: hd = f.rocket.head(t); c.glow(to, M, hd, .16, np.array([1., .66, .32])*1.8, 1., np.floor(t*24))
                if 0 <= a < .5: c.glow(to, M, f.BU, .30+1.0*a, np.array([1., .60, .24])*2.0*np.exp(-a*9), 0.)
            else:
                if portal is not None: k, tex = portal; c.portal(to, M, f.por[0], tex, k)
                c.tube(to, M, f.nw[0], t, eye, Rw, base=.30+.5*ramp(t, f.t6-.4, .5), near=.05, pulse=.5*np.exp(-max(t-f.t6, 0)*3)*(t > f.t6)); c.tube(to, M, f.burnva, t, eye, Rw, near=.05); f.fly(to, M, 0, t, wd=0); hd = f.burn.head(t)
                if hd is not None and t < IG[1]-.55: c.glow(to, M, hd, .15, np.array([1., .62, .26])*1.5*(1+.15*np.sin(t*47)), 1., np.floor(t*24))
        air(top)
        fbo.use(); c.c.disable(moderngl.BLEND); c.c.disable(moderngl.DEPTH_TEST); top.color_attachments[0].use(0); c.set('up', img=0, px=(0., 0.), k=1.); c.va['up'].render(moderngl.TRIANGLE_STRIP); c.mode('a'); c.set('water', img=0, yh=float(yh), tm=t, asp=ASP, res=c.sz); c.va['water'].render(moderngl.TRIANGLE_STRIP); air(fbo)
    def through(f, t, i):
        """The last tenth of a second of a dive: the metal ring passes the lens and melts away instead of vanishing."""
        k = float(sm((t-f.tr(i)[1]+.13)/.12)); c = f.c
        if k > .003: c.portal(c.sub, np.eye(4), f.full, c.sub2.color_attachments[0], -min(k, .9999))
    def scene(f, t):
        c = f.c; i, Cam, k, shift = f.camera(t); V = np.linalg.inv(Cam); V = V.copy(); c.shift = shift; R = f.SR.copy()
        def nxt(j): return V@f.A[j][0]
        f.prev = f.now if f.now and 0 < t-f.tprev < .02 else None; f.now = {i: V}; f.tprev = t
        if i <= N: f.now[i+1] = nxt(i)
        def draw(fbo, j, V, portal=None):
            if j == 0: f.river(fbo, V, t, portal=portal)
            elif j == N+1: f.river(fbo, V, t, True)
            else: f.world(fbo, j, V, t, portal)
        thru = i <= N and (i == 0 or WORLDS[i-1]['out'][:2] == 'in'); por = None
        if thru:
            op = f.t6-.02 if i == 0 else IG[i]+.03; ko = float(out3((t-op)/.30))
            if ko > 0: iV = np.linalg.inv(nxt(i)); c.sky(c.sub2, R, warm=1., tm=t); f.world(c.sub2, i+1, nxt(i), t); por = (ko, c.sub2.color_attachments[0])
        if i == 0: f.river(c.sub, V, t, portal=por); f.through(t, 0)
        elif i <= N:
            up = WORLDS[i-1]['out'] == 'up' and t > f.tr(N)[0]
            if up and t > f.tr(N)[0]+.35: f.river(c.sub, nxt(N), t, True)
            else: c.sky(c.sub, R, warm=1., tm=t)
            if i < N and not thru and not up and t > f.tr(i)[0]-.05: f.world(c.sub, i+1, nxt(i), t)
            if not up or t < f.tr(N)[0]+1.25: f.world(c.sub, i, V, t, por)
            if thru: f.through(t, i)
        else: f.river(c.sub, V, t, True)
    # ---------------------------------------------------------------- words on top
    def spr(f, n):
        if n not in f.sp: f.sp[n] = f.c.tex(cv2.imread(f'{f.w}/ny/spr/{n}.png', cv2.IMREAD_UNCHANGED)[:, :, [2, 1, 0, 3]])
        return f.sp[n]
    def words(f, name, x, y, t, a, b, rise=46, gap=.045):
        """Word by word: each one climbs out from behind its own baseline."""
        m = f.meta[name]
        if t < a or t > b+.2: return
        tx = f.spr(name); w, h = m['w']+2*m['m'], m['h']+2*m['m']; o = 1-ramp(t, b, .16)
        for j, (wx, wy, ww, wh) in enumerate(m['words']):
            e = float(back((t-a-gap*j)/.26)) if t < a+gap*j+.26 else 1.; al = float(np.clip((t-a-gap*j)/.10, 0, 1))*o; d = (1-e)*rise-(1-o)*14; q = 10; X, Y = x+wx, y+wy
            f.c.sprite(tx, (X-q, Y-q+d, X+ww+q, Y+wh+q+d), ((wx-q+m['m'])/w, (wy-q+m['m'])/h, (wx+ww+q+m['m'])/w, (wy+wh+q+m['m'])/h), al)
    def put(f, name, x, y, alpha=1., sc=1.):
        m = f.meta[name]; q = m['m']*sc; f.c.sprite(f.spr(name), (x-q, y-q, x+m['w']*sc+q, y+m['h']*sc+q), alpha=alpha)
    def overlay(f, t):
        X = 84; f.put('wm', X, 176, 1.); dn = 1-ramp(t, MID-1.30, .35)
        if t < MID: f.put('tel', X, 1352, dn); f.put('call_s', X+f.meta['tel']['w']+22, 1352+f.meta['tel']['h']-f.meta['call_s']['h']-7, dn); f.put('fine', X, 1446, dn*.9)
        f.words('open', X, 1336-f.meta['open']['h'], t, -.5, IG[1]-.80)
        for i, w in enumerate(WORLDS, 1): f.words(f'w{i}', X, 1336-f.meta[f'w{i}']['h'], t, IG[i]-.10, (IG[i+1]-.66) if i < N else IG[N]+.86)
        if t > MID: f.words('hny', X, 1240, t, MID+.42, CARD-.55, 60, .09)
        if t >= CARD-.42:
            v = t-CARD; f.words('hny2', X, 318, t, CARD-.10, 99, 40, .06); fl = np.zeros(3); fp = (.5, .1)
            for ts, x, y, z, s, b in f.SH:
                a = t-ts
                if 0 <= a < 2: g = np.exp(-a*3.); fl += np.array([1., .72, .4] if not b else [.6, .75, 1.])*1.1*g*s; fp = (.5+x/ASP, .5+y+f.y0) if g > .3 else fp
            m = f.meta['num']; f.c.gold(f.gm('num'), (X-m['m'], 452-m['m'], X+m['w']+m['m'], 452+m['h']+m['m']), wipe=-.05+1.25*sm((v+.40)/.62), sweep=-.4+1.9*((v-1.0) % 3.158)/1.5, hot=.9*np.exp(-max(v, 0)*5)*(v > 0), fl=fl, fp=fp)
            k = ramp(t, CARD+.30, .35); f.put('call', X+f.meta['num']['w']-f.meta['call']['w']-4, 474, ramp(t, CARD+.05, .3)); f.put('web', X, 1372, k); f.put('mail', X+f.meta['web']['w']+44, 1372, k); f.put('fine2', X, 1428, k*.9)
    def gm(f, n):
        """A word as embossed metal: slope and height from the distance to its edge."""
        if ('g', n) not in f.sp:
            a = cv2.imread(f'{f.w}/ny/spr/{n}.png', cv2.IMREAD_UNCHANGED)[:, :, 3]; d = cv2.distanceTransform((a > 127).astype(np.uint8), cv2.DIST_L2, 5); b = 17.; h = np.minimum(d/b, 1); h = np.sqrt(1-(1-h)**2)*b; h = cv2.GaussianBlur(h, (0, 0), 1.6); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3)/8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3)/8; q = np.stack([-gx*.5+.5, -gy*.5+.5, h/b, a/255.], -1); f.sp[('g', n)] = f.c.tex((np.clip(q, 0, 1)*255+.5).astype(np.uint8))
        return f.sp[('g', n)]
    def frame(f, t, sub=None):
        c = f.c; sh = .5/FPS*1.15; n = sub or SUB
        if not sub and SUB >= 6:      # more sub-frames when the camera moves fast
            i, A, k, s0 = f.camera(t); j, B, k2, s1 = f.camera(min(t+sh, DUR-1e-3))
            if i == j: q = c.P@np.linalg.inv(A), c.P@np.linalg.inv(B); d = max(np.abs((lambda a, b: a[:2]/a[3]-b[:2]/b[3])(q[0]@p, q[1]@p)).max()*960+abs(s1-s0)*1920 for p in (A@np.array([x, y, D0, 1.]) for x, y in ((0, 0), (.25, .4), (-.25, -.4)))); n = int(np.clip(d/9, SUB, 22)); f.fast = float(sm((d-14)/60))
            else: n = 16
        f.dt = sh/n; c.begin(); f.now = {}
        for j in range(n):
            tj = t+(j+.5)/n*sh; jx, jy = halton(j+1, 2)-.5, halton(j+1, 3)-.5; c.jit = (jx*2/c.W, jy*2/c.H); f.scene(min(max(tj, 0), DUR-1e-4)); c.add()
        c.jit = (0., 0.); a = t-MID; low = .80 if t < MID-.9 else .80*(1-ramp(t, MID-.9, .5)); low = max(low, .55*ramp(t, MID+.4, .3)*(1-ramp(t, CARD-.6, .3))); dark = .50*ramp(t, CARD-.45, .5)
        return c.finish(bloom=.24-.07*ramp(t, MID-.1, .1), overlay=lambda: f.overlay(t), expo=1.05, low=low, lowy=.665, top=.55, seed=(t*FPS) % 61, ca=.0016+.004*np.exp(-max(a, 0)*6)*(a >= 0), dark=dark, vig=.28)
    def img(f, t, sub=None): return np.frombuffer(f.frame(t, sub), np.uint8).reshape(f.c.H, f.c.W, 3)[::-1]
def events(f):
    hits = [dict(t=IG[i], n=WORLDS[i-1]['n'], out=WORLDS[i-1]['out']) for i in range(1, N+1)]; return dict(dur=DUR, bar=BAR, mid=MID, card=CARD, ig=hits, burn=[.22, f.t6], rocket=f.trk, year=f.ty, melt=f.tb, shells=[[float(v) for v in s] for s in f.SH])
if __name__ == '__main__':
    work, what = sys.argv[1:3]; sc = float(os.environ.get('SCALE', 1)); f = Film(work, sc)
    if what == 'events': json.dump(events(f), open(sys.argv[3], 'w'), indent=1)
    elif what in ('sheet', 'at'):
        out = sys.argv[3]; ts = np.linspace(float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6])) if what == 'sheet' else [float(x) for x in sys.argv[4:]]; cols = int(sys.argv[7]) if what == 'sheet' and len(sys.argv) > 7 else min(len(ts), 8); r = []; t0 = time.time()
        for t in ts: k = f.img(t)[:, :, ::-1].copy(); cv2.putText(k, f'{t:.2f}', (6, k.shape[0]-8), 0, .5, (255, 0, 255), 1); r.append(k)
        while len(r) % cols: r.append(np.zeros_like(r[0]))
        cv2.imwrite(out, np.vstack([np.hstack(r[j:j+cols]) for j in range(0, len(r), cols)])); print(f'{(time.time()-t0)/len(ts):.2f} s a frame')
    else:
        out = sys.argv[3]; a, b = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0, DUR); n0, n1 = round(a*FPS), round(b*FPS); e = encoder(out, f.c.W, f.c.H, FPS, quality=int(os.environ.get('Q', 18))); t0 = time.time()
        for j in range(n0, n1):
            e.stdin.write(f.frame(j/FPS))
            if (j-n0) % 120 == 119: print(f'{j-n0+1} of {n1-n0}  {(j-n0+1)/(time.time()-t0):.2f} fps', flush=True)
        e.stdin.close(); e.wait(); print('done', flush=True)
