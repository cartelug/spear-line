"""The handwriting: strokes in frame pixels (1080 x 1920), joined into one line that is never lifted. Strokes are slow and bright, the ways between them fast and faint."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
STEP = 1.2
def even(p, step=STEP): p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(int(s[-1]/step), 4); t = np.linspace(0, s[-1], n); return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
def C(*pts):
    """A curve through the points."""
    p = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1)**.6)]; return even(CubicSpline(d, p, bc_type='natural')(np.linspace(0, d[-1], 900)))
def L(*pts, r=9):
    """Straight lines with softly turned corners."""
    p = np.asarray(pts, float); o = [p[:1]]
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]): u, v = a-b, c-b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); q = min(r, lu*.45, lv*.45); t = np.linspace(0, 1, 9)[:, None]; A, B = b+u/lu*q, b+v/lv*q; o.append((1-t)**2*A+2*t*(1-t)*b+t*t*B)
    return even(np.vstack([*o, p[-1:]]))
def O(cx, cy, rx, ry=None, a0=-90, a1=275, rot=0):
    """A turn of an ellipse, in degrees; 0 is right, 90 is down."""
    ry = rx if ry is None else ry; t = np.radians(np.linspace(a0, a1, 200)); x, y = rx*np.cos(t), ry*np.sin(t); q = np.radians(rot); return even(np.c_[cx+x*np.cos(q)-y*np.sin(q), cy+x*np.sin(q)+y*np.cos(q)])
def J(*parts): return even(np.vstack(parts))
def chain(strokes, start, span, seed=0, wob=1.5):
    rng = np.random.default_rng(seed); out = []; last = None
    def way(a, da, b, db): d = np.linalg.norm(b-a); t = np.linspace(0, 1, max(int(d/STEP), 6))[:, None]; q = min(d*.45, 46.); m0, m1 = da*q, db*q; return (2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*m0+(-2*t**3+3*t**2)*b+(t**3-t**2)*m1
    unit = lambda v: v/(np.linalg.norm(v)+1e-9)
    for s in strokes:
        s = np.asarray(s, float); db = unit(s[min(6, len(s)-1)]-s[0])
        if last is None and start is not None: out.append((even(C(*start, s[0])), 0.))
        elif last is not None and np.linalg.norm(s[0]-last[0]) > 4: out.append((even(way(last[0], last[1], s[0], db)), 0.))
        out.append((s, 1.)); last = (s[-1], unit(s[-1]-s[-min(7, len(s))]))
    P = np.vstack([p for p, _ in out]); v = np.concatenate([np.full(len(p), k) for p, k in out]); n = len(P); w = gaussian_filter1d(rng.normal(size=(n+400, 2)), 46, axis=0)[200:200+n]; P = P+w/w.std()*wob*.75+gaussian_filter1d(rng.normal(size=(n, 2)), 9, axis=0)*1.1
    v = gaussian_filter1d(v, 11, mode='nearest'); dt = np.where(v > .5, 1., .42); dt = gaussian_filter1d(dt, 20, mode='nearest'); u = np.cumsum(dt); u = (u-u[0])/(u[-1]-u[0]); e = u+.085*np.sin(2*np.pi*u)*-1; T = span[0]+(span[1]-span[0])*e
    i = np.cumsum([0]+[len(p) for p, _ in out])[:-1]; return P, v, T, [float(T[a]) for a, (p, k) in zip(i, out) if k > .5]
