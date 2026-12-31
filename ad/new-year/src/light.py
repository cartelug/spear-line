"""2027 written in the air with a sparkler, in one line. The numbers are written slowly (bright), the ways between them fast (thin and faint), as in a real long exposure."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
def spline(P, step=1.2):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1)**.6)]; f = CubicSpline(d, P, bc_type='natural'); u = f(np.linspace(0, d[-1], 1600)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(u, axis=0), axis=1))]; n = max(int(s[-1]/step), 8); t = np.linspace(0, s[-1], n); return np.c_[np.interp(t, s, u[:, 0]), np.interp(t, s, u[:, 1])]
TWO = [[(.02, .30), (.09, .09), (.29, .0), (.49, .09), (.55, .29), (.45, .53), (.25, .77), (.05, .965)], [(.05, .965), (.16, .905), (.30, .925), (.46, .985), (.60, .985), (.70, .90)]]
ZERO = [[(.09, .74), (.04, .50), (.08, .23), (.21, .04), (.38, .0), (.54, .13), (.61, .40), (.58, .70), (.45, .93), (.29, 1.0), (.14, .87), (.055, .62), (.065, .34), (.17, .10), (.33, .005)]]
SEVEN = [[(.0, .13), (.06, .035), (.22, .045), (.40, .075), (.62, .02)], [(.62, .02), (.50, .27), (.37, .58), (.285, .84), (.25, 1.04)]]
def year(x0, y0, h, start=None, slant=.10, gap=.17):
    """Pieces of (points in px, how slowly it was written 0..1)."""
    out, x, last = [], 0., None; W = (.66, .64, .66, .62)
    def put(P): P = np.asarray(P, float); return np.c_[(P[:, 0]+x-slant*(P[:, 1]-.5))*h+x0, P[:, 1]*h+y0]
    for i, (D, w) in enumerate(zip((TWO, ZERO, TWO, SEVEN), W)):
        S = [spline(put(k)) for k in D]
        if last is not None:
            a, da = last; b = S[0][0]; db = S[0][6]-S[0][0]; db = db/np.linalg.norm(db); L = np.linalg.norm(b-a); t = np.linspace(0, 1, max(int(L/1.2), 6))[:, None]; m0, m1 = da*L*1.1, db*L*1.1; out.append(((2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*m0+(-2*t**3+3*t**2)*b+(t**3-t**2)*m1, 0.))
        elif start is not None: out.append((spline(np.vstack([start, S[0][0]])), 0.))
        out += [(s, 1.) for s in S]; e = S[-1]; da = e[-1]-e[-7]; last = (e[-1], da/np.linalg.norm(da)); x += w+gap
    return out
def chain(pieces, ease=26):
    """One line: points, and brightness that swells and fades where the hand slows down and speeds up."""
    P = np.vstack([p for p, _ in pieces]); k = np.concatenate([np.full(len(p), v) for p, v in pieces]); return P, gaussian_filter1d(k, ease, mode='nearest')
