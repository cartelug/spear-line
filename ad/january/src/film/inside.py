"""The big film, "Inside the number". One camera move that never cuts: the number, nine worlds, and back out to the number.
  python inside.py <work-dir> sheet out.jpg [cut] [t0 t1 n]      contact sheet of n frames
  python inside.py <work-dir> render out.mp4 [cut] [t0 t1]       full-size film (cut: 60, 30, 15, 6)
  python inside.py <work-dir> path [cut]                         camera checks: doorways are passed inside their frame, screen always covered
SCALE=.5 renders small. SUB=8 sets the sub-frames for slow moments (fast ones get more by themselves)."""
import sys, os, json, time, hashlib, numpy as np, cv2
from scipy.linalg import expm, logm
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
from engine import *
W, H, FPS = 1080, 1920, 60; SH = .08; Z0 = 1/(1-2*SH)*1.0   # the camera looks a little above the middle of the screen, clear of the words
ASP = W/H; EASE = lambda x: (lambda u: u*u*u*(u*(6*u-15)+10))(np.clip(x, 0, 1)); SM = lambda x: (lambda u: u*u*(3-2*u))(np.clip(x, 0, 1))

# ---------------------------------------------------------------- the pictures, outside to inside. All positions in % of the picture (x, y).
# focus: where the camera looks when the picture fills the screen.  z: how close.  amp: depth.  hole: the doorway.  gap: how far behind it the next picture stands (0 = printed on it).
# line: the gold line's way in, then it traces the doorway.  fg: things in front of the doorway (mask made by masks.py) and how near they are.
LEVELS = [
 dict(pic=308, focus=(50, 45), hole=[(21.7, 27.2), (77.5, 27.2), (77.3, 58.9), (21.9, 59)], gap=.42, amp=.5, line=[(-6, 71), (4, 70.4), (14, 67), (21.9, 59)], start=3),
 dict(pic=373, pic2=374, focus=(49, 46), z=.80, hole=[(50.35, 43.6), (53.75, 43.6), (53.75, 55.6), (50.35, 55.6)], gap=.3, amp=.35, patch=(44, 36, 60, 62), line=[(9, 76), (9.01, 76, 'c'), (26, 57.6, 'c'), (68.5, 57.6, 'c'), (89, 76, 'c'), (9.2, 76, 'c'), (28, 71), (45, 64), (52, 58.5), (53.7, 55.6)], start=2, wipebox=(.20, .28, .92, .625), lt=(1.02, 2.25)),
 dict(pic=119, focus=(60, 47), hole=[(-60, 5), (30, 2.2), (62, 1.6), (103, 6.5), (160, 14), (160, 72), (100, 69), (76, 65.6), (54, 63.2), (40, 64.6), (18, 65.8), (-60, 72)], gap=.5, amp=.45, fg=.80, line=[(20, 92), (30, 80), (40, 69), (47, 64)], start=None, trace=[(47, 64), (54, 63.3), (66, 64), (76, 65.6), (86, 66), (99, 60)]),
 dict(pic=117, focus=(69, 48), hole=[(69.35, 52.05), (73.9, 52.5), (74.4, 54.95), (68.85, 54.45)], rad=.0025, gap=.3, amp=.6, patch=(60, 43, 82, 66), patch2=(66, 48.5, 78, 59), line=[(40, 101), (46, 86), (57, 77), (72, 71), (90, 73), (92, 68), (80, 63), (72, 60), (68.3, 55.3)], start=3),
 dict(pic=156, over=True, focus=(52, 50), z=1.14, hole=[(7.4, -60), (86.6, -60), (84.4, 0), (82.5, 50), (81.2, 101), (80.4, 160), (13.4, 160), (12, 101), (10.6, 50), (9, 0)], gap=.5, amp=.35, fg=.80, line=[(101, 92), (92, 78), (86, 62), (83, 50)], start=None, trace=[(83, 50), (84, 25), (84.6, 4), (60, 3), (30, 3), (9.6, 4), (10.3, 40)], base='ground'),
 dict(pic=130, focus=(58, 46), hole=[(48.4, 50.4), (80, 46.6), (80, 67.4), (47, 60.6)], gap=0, amp=.45, page=1.55, fg=.90, line=[(-4, 62), (10, 74), (26, 80), (38, 72), (44, 66), (47, 60.6)], start=3),
 dict(pic=303, focus=(66, 45), hole=[(58.6, 35.9), (90.1, 34.2), (90, 52.3), (58.6, 52.3)], gap=.45, amp=.4, shutter=True, line=[(-4, 82), (20, 84.5), (48, 88), (70, 80), (66, 66), (58, 58), (58.6, 52.3)], start=3),
 dict(pic=351, ext=(.12, .12, .22, .12), focus=(59, 48), hole=[(52, 48.2), (79.8, 48), (79.9, 55.8), (52.2, 55.9)], gap=.35, amp=.55, patch=(44, 40, 86, 64), line=[(-4, 76), (18, 72), (40, 78), (62, 73), (60, 66), (53, 62), (52.2, 55.9)], start=3),
 dict(pic=330, focus=(50, 45), z=1.12, peek=30, hole=[(17.8, -60), (160, -60), (160, 72.4), (17.8, 61.4)], gap=.55, amp=.5, line=[(2, 101), (14, 90), (24, 74), (25, 68), (21, 67), (17.8, 61.4)], start=3, trace=[(17.8, 61.4), (60, 64.8), (101, 67.8)]),
 dict(pic=94, focus=(56, 42), path=(33, 47), hole=[(80.1, 29.6), (95.1, 28.3), (95.5, 56), (80.5, 56.4)], gap=.4, amp=.5, line=[(-2, 11), (20, 17), (40, 24.5), (56, 26.6), (70, 22), (80.1, 29.6)], start=0),
 dict(pic=187, jamb=(118, 109, 96), ext=(.32, .12, .12, .12), focus=(62, 41), hole=[(56.6, 24.6), (79.3, 24.7), (79, 37.4), (57.6, 36.8)], gap=.22, amp=.5, patch=(48, 18, 88, 46), fg=.93, line=[(-4, 23.2), (20, 23.4), (44, 23.6), (56.6, 24.6)], start=0),
 dict(pic=386, ext=(.12, .12, .2, .12), focus=(66, 41), z=1.08, hole=[(62.1, 21.9), (87, 20.7), (87.2, 55), (62.1, 55.8)], gap=.4, amp=.5, fg=.88, line=[(-4, 64), (20, 65), (40, 65.4), (56, 64), (62.1, 55.8)], start=3),
 dict(pic=331, ext=(.12, .12, .4, 1.7), focus=(52, 60), hole=[(33.6, 66.4), (63.6, 65.4), (74, 84.3), (26.8, 86.8)], gap=0, amp=.5, page=.78, line=[(-3, 54.6), (20, 52.8), (44, 50), (58, 49), (52, 56), (34, 60), (33.6, 66.4)], start=0),
 dict(pic=370, ext=(.24, .12, .3, .12), focus=(55, 57), z=1.14, hole=[(41, 62.4), (84.4, 57.2), (79.8, 71.8), (45.6, 73.6)], gap=0, amp=.2, page=1.42, fg=.94, line=[(-4, 44), (6, 52), (18, 64), (30, 66), (41, 62.4)], start=0),
 dict(pic=302, focus=(62, 45), hole=[(40, 33), (95.2, 33), (95.2, 62.05), (40, 62.05)], gap=0, amp=0, page=1., hang=(67.6, 26), line=[(-4, 27.6), (20, 24.5), (46, 26), (67.6, 25.6), (54, 29.6), (40, 33)], start=0),
 dict(pic=271, focus=(69, 53), hole=[(61.7, 47), (96, 47), (93.4, 88), (60.6, 87.6)], rad=.012, gap=.35, amp=.5, line=[(-4, 90), (12, 87.6), (38, 88.8), (54, 85), (60.6, 87.6)], start=3),
 dict(pic=244, focus=(57, 36), hole=[(60.46, 18.95), (60.76, 18.95), (60.84, 19.4), (60.91, 19.72), (60.86, 20.04), (60.74, 20.28), (60.59, 20.38), (60.44, 20.28), (60.31, 20.04), (60.26, 19.72), (60.36, 19.4)], rad=.005, soft=.0006, loop=[(60.25, 18.5), (60.96, 18.5), (61.06, 19.1), (61.23, 19.72), (61.13, 20.3), (60.88, 20.72), (60.59, 20.88), (60.3, 20.72), (60.05, 20.3), (59.95, 19.72), (60.12, 19.1), (60.25, 18.5)], gap=.3, amp=.5, patch=(56, 13, 65, 25), line=[(-4, 3), (22, 14), (33, 18.4), (46, 17.4), (56, 15.4), (60.3, 15.1), (60.6, 16.2), (60.6, 17.4), (60.25, 18.5)], start=0, glow=(1., .74, .40)),
 dict(pic=232, focus=(48, 44), hole=None, amp=.45, line=[(60, -3), (101, 6), (89, 14.6), (74, 20.8), (60, 24), (48, 27)], start=None),
]
N = len(LEVELS); TARGET = {}   # level 0 is the number itself; pictures are levels 1..N
WORDS = ['w1', 'w2', 'w3', 'w4', 'w5', 'w6', 'w7', 'w8', 'w9']
LATE = {'w6': .85}   # these words wait until a face has gone by
NX, NY, WX = 148, 322, 72   # the number's place on screen

def cut_plan(name):
    """Which worlds (0-8) a cut keeps, and its times: hold, push, seconds per world, pull-out, total."""
    return {'60': dict(worlds=range(9), hold=6, dive=8, per=4., back=4., dur=60), '30': dict(worlds=[0, 3, 4, 8], hold=2.6, dive=4., per=4., back=2., dur=30), '15': dict(worlds=[0], hold=2.6, dive=4., per=4., back=2., dur=15), '6': dict(worlds=[], hold=6, dive=6, per=0, back=0, dur=6)}[name]

RATIO = {int(x['id'][3:]): x['ratio'] for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../image-prompts/shots.json'), encoding='utf-8'))}
sim = lambda s=1., t=(0, 0, 0), R=None: np.block([[s*(np.eye(3) if R is None else R), np.array(t, float)[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])
def rot(v): return expm(np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]))
LOG = lambda M: np.real(logm(M))

class Film:
    at, rowk = None, 1.   # the short films choose their own tile, and when the +256 row shows
    def __init__(f, work, cut='60', scale=1.):
        f.work, f.cut, f.scale = work, cut, scale; p = f.p = cut_plan(cut); f.T = p['dur']; f.lv = [None] + [LEVELS[2*w+k] for w in p['worlds'] for k in (0, 1)]; f.words = [WORDS[w] for w in p['worlds']]; f.n = len(f.lv)-1
        f.mos = f.mosaic_layout(); f.sizes = [ASP]
        for l in f.lv[1:]:
            l['asp'] = {'9:16': 941/1672, '4:5': 1122/1402, '3:2': 1.5}[RATIO[l['pic']]]; f.sizes.append(l['asp'])
        f.build_space(); f.P = proj(); key = hashlib.md5(repr([[(k, v) for k, v in l.items() if k in ('pic', 'focus', 'z', 'hole', 'gap', 'page', 'asp', 'ext', 'peek', 'rad')] for l in f.lv[1:]]+[p, SH, D0, TIMEV]).encode()).hexdigest()[:10]; c = f'{work}/time-{key}.npz'
        if os.path.exists(c): q = np.load(c); f.grid, f.fl, f.s_t = q['g'], q['f'], (q['t'], q['s']); f.T1, f.T2 = (p['dive']+p['per']*len(f.words), p['dive']+p['per']*len(f.words)+p['back'])
        else:
            f.build_time()
            if f.n: np.savez(c, g=f.grid, f=f.fl, t=f.s_t[0], s=f.s_t[1])
        f.build_lines()
    # ---- the number
    def mosaic_layout(f):
        d = f.sdf = np.load(f'{f.work}/mosaic/digits.npy'); ys, xs = np.where(d > 0); f.box = (xs.min(), ys.min(), xs.max(), ys.max()); th = 50.; tw = th*ASP
        # the target tile sits in the straight left side of the 0 of 708 (second digit of the second row)
        row = [r for r in f.box]; y0 = NY+104-20+147; band = d[int(y0-40):int(y0+40)].min(0); runs = np.split(np.arange(1080), np.flatnonzero(np.diff((band > 0).astype(int)))+1); runs = [r for r in runs if band[r[0]] > 0 and len(r) > 20]
        r = runs[f.pick_run(runs)]; cx = (r[0]+r[-1])/2; cx, y0 = f.at or (cx, y0); f.tile = (tw, th); f.org = (cx-tw/2-np.ceil((cx-tw/2)/tw)*tw, y0-th/2-np.ceil((y0-th/2)/th)*th); f.tgt = (cx-tw/2, y0-th/2, cx+tw/2, y0+th/2)
        gx, gy = int(np.ceil((1080-f.org[0])/tw)), int(np.ceil((1920-f.org[1])/th)); ids = np.zeros((gy, gx), 'f4'); occ = []
        for j in range(gy):
            for i in range(gx):
                x, y = f.org[0]+i*tw, f.org[1]+j*th; c = d[int(max(y, 0)):int(min(y+th, 1919))+1, int(max(x, 0)):int(min(x+tw, 1079))+1]
                if c.size and c.max() > 3: occ.append(((c > 0).mean(), j, i))
        rng = np.random.default_rng(27); order = np.array([i for i in rng.permutation(400) if i+1 not in (120, 183, 241, 376)]); occ.sort(reverse=True); m = len(order); ids = np.zeros((gy, gx, 4), 'f4')
        for n, (_, j, i) in enumerate(occ): ids[j, i] = [order[(n+q*97) % m] for q in range(4)]
        ti, tj = round((f.tgt[0]-f.org[0])/tw), round((f.tgt[1]-f.org[1])/th); ids[tj, ti] = f.lv[1]['pic']-1 if f.n else 307; f.tij = (ti, tj); return ids
    def pick_run(f, runs): return 1   # the 7's stem, then the left side of the 0
    # ---- where every picture stands. G[k] places picture k+1 inside picture k; K[k] is the camera when picture k fills the screen.
    def eye(f, k):
        l = f.lv[k] if k else {}; z = l.get('z', 1.) * (Z0*1.07 if k else 1.); a = f.sizes[k]; fx, fy = l.get('focus', (50, 50-SH*100)); v = .5/z
        x, y = (fx/100-.5)*a, fy/100-.5; lim = a/2-ASP/2/z*1.0; x = np.clip(x, -max(lim, 0), max(lim, 0)); lo, hi = -.5+(.5-SH)/z, .5-(.5+SH)/z; y = np.clip(y, lo, hi) if lo < hi else (lo+hi)/2
        return np.array([x, y, -D0/z])
    def holepts(f, k):
        if k == 0: x0, y0, x1, y1 = f.tgt; return np.array([(x0/W, y0/H), (x1/W, y0/H), (x1/W, y1/H), (x0/W, y1/H)])
        h = f.lv[k].get('hole'); return None if h is None else np.array(h, float)/100
    def build_space(f):
        f.P = proj()
        f.E = [f.eye(k) for k in range(f.n+1)]; f.K = [sim(1, e) for e in f.E]; f.G = []; f.quadfix = []
        for k in range(f.n):
            a, h, l = f.sizes[k], f.holepts(k), (f.lv[k] if k else dict(gap=0, page=1.)); p = np.clip(h, 0, 1)*[a, 1]-[a/2, .5]; c = (p.min(0)+p.max(0))/2; wh = p.max(0)-p.min(0)+2*(l.get('rad', 0) if k else 0); a2 = f.sizes[k+1]; e2 = f.E[k+1]; z2 = D0/-e2[2]; z1 = D0/-f.E[k][2]
            f.quadfix.append(None)
            if l['gap'] > 0:
                g = l['gap']; hsc = min(wh[0]/ASP, wh[1]/(1+2*SH)); cov = 1.06*max(wh[0]/a2, wh[1]); s = max(hsc*z2/(1-g), cov/max(1-cov*g*z1/z2, .25)); gap = g*s*D0/z2
                o = np.array([c[0]-s*e2[0], c[1]-s*(f.lv[k+1]['peek']/100-.5 if 'peek' in f.lv[k+1] else e2[1]), gap])
                E = f.E[k]; lo, hi = c-wh/2, c+wh/2; m = (gap-E[2])/-E[2]; far = [E[:2]+(v-E[:2])*m for v in (lo, hi)]; lo, hi = np.minimum(lo, far[0]), np.maximum(hi, far[1])   # what the doorway shows, from far and from near
                for i_, half in ((0, s*a2/2), (1, s/2)): A, B = hi[i_]-half*.99, lo[i_]+half*.99; o[i_] = np.clip(o[i_], A, B) if A <= B else (A+B)/2
                f.G.append(sim(s, o)); continue
            q = h*[a, 1]-[a/2, .5]; pa = l['page'] if k else ASP   # a print: find how the sheet lies in space from its four corners, then fit the picture over it
            hw, hh = (pa/2, .5); R0 = np.array([(-hw, -hh, 0), (hw, -hh, 0), (hw, hh, 0), (-hw, hh, 0)]); E = f.E[k]
            def pr(v): P = (R0*np.exp(v[3])) @ rot(v[:3]).T + [v[4], v[5], 0]; r = P-E; return E[:2]+r[:, :2]*(-E[2]/r[:, 2:3])
            best = min((least_squares(lambda v: np.r_[(pr(v)-q).ravel()*20, v[:3]*.05, max(0, np.linalg.norm(v[:3])-.38)*30], np.r_[r0, np.log(wh[1]), c]) for r0 in ([0, 0, 0], [.7, 0, 0], [-.7, 0, 0])), key=lambda r: r.cost); v = best.x; sc = np.exp(v[3]); f.tilt = getattr(f, 'tilt', {}); f.tilt[l.get('pic', 0)] = round(float(np.degrees(np.linalg.norm(v[:3]))), 1)
            s = sc*max(pa/a2, 1.)*(1.0 if k == 0 or pa == 1. else 1.02); Rm = rot(v[:3]); foc = np.array([np.clip(e2[0], -(a2/2-pa*sc/s/2), a2/2-pa*sc/s/2), np.clip(e2[1], -(.5-sc/s/2), .5-sc/s/2), 0]) if s > sc else np.zeros(3)
            o = np.array([v[4], v[5], 0]) - Rm@(foc*s); f.G.append(sim(s, o, Rm)); f.quadfix[-1] = (q, R0*sc/s+foc, a2)
        f.K.append(f.K[-1]@sim(.93, (.0, .0, .02)) if f.n else sim(1, f.E[0])); f.G.append(np.eye(4))   # one more key: a slow drift at the deepest point
        f.last = f.n+1; f.C = [m.copy() for m in f.K]
        for _ in range(5 if f.n else 0):   # bend the path so it passes through every planned view
            f._c = {}; er = []
            for i in range(1, f.last): m, b = f.cam(i); er.append(LOG(np.linalg.inv(f.rel(min(i, f.n), b)@m)@f.K[i]))
            for i, e in zip(range(1, f.last), er): f.C[i] = f.C[i]@expm(.75*e)
        f._c = {}; f.P = proj(); f.scov = []
        for k in range(f.n):   # when does the next picture cover the whole screen by itself?
            e_ = f.lv[k+1].get('ext', (MARG,)*4); a = f.sizes[k+1]; R = np.array([((x-.5)*a, y-.5, 0, 1) for x, y in ((-e_[0], -e_[1]), (1+e_[2], -e_[1]), (1+e_[2], 1+e_[3]), (-e_[0], 1+e_[3]))])*[1, 1, 1, 1]; sc = k+1.
            for x in np.arange(k+1.3, k+.3, -.02):
                m, b = f.cam(x); p = R@(f.P@np.linalg.inv(m)@f.rel(b, k+1)).T
                if (p[:, 3] < 1e-3).any(): continue
                q = np.float32(p[:, :2]/p[:, 3:4]*1000).reshape(-1, 1, 2)
                if min(cv2.pointPolygonTest(q, (cx*1000., cy*1000.), True) for cx in (-1, 1) for cy in (-1, 1)) < 0: break
                sc = x
            f.scov.append(float(sc))
    def rel(f, a, b):
        """Places picture b in picture a's space."""
        if not hasattr(f, '_r'): f._r = {}
        if (a, b) in f._r: return f._r[a, b]
        M = np.eye(4)
        if b >= a:
            for k in range(a, b): M = M@f.G[k]
        else:
            for k in range(b, a): M = M@f.G[k]
            M = np.linalg.inv(M)
        f._r[a, b] = M; return M
    def ctrl(f, i, b):
        if i < 0: a, c = f.ctrl(0, b), f.ctrl(1, b); return a@np.linalg.inv(expm(LOG(np.linalg.inv(a)@c)))   # the path starts exactly on the first view
        if i > f.last: a, c = f.ctrl(f.last, b), f.ctrl(f.last-1, b); return a@np.linalg.inv(expm(LOG(np.linalg.inv(a)@c)))
        k = min(i, f.n); return f.rel(b, k)@f.C[i]
    def cam(f, s):
        """Camera at path position s, in the space of picture b = floor(s). A smooth spline on camera poses: position, turn and zoom rate never jump."""
        s = float(np.clip(s, 0, f.last-1e-6)); i = int(s); u = s-i; b = min(i, f.n); key = i
        if not hasattr(f, '_c'): f._c = {}
        if key not in f._c:
            P = [f.ctrl(i+j, b) for j in (-1, 0, 1, 2)]; f._c[key] = (P[0], [LOG(np.linalg.inv(P[j])@P[j+1]) for j in range(3)])
        P0, L = f._c[key]; B = ((5+3*u-3*u*u+u**3)/6, (1+3*u+3*u*u-2*u**3)/6, u**3/6); M = P0
        for j in range(3): M = M@expm(B[j]*L[j])
        return M, b
    # ---- time: the picture moves past the eye at an even pace, slower while there are words to read
    def flow(f, s, ds=.004):
        A, b = f.cam(s); B, b2 = f.cam(min(s+ds, f.last-1e-5)); B = f.rel(b, b2)@B; tot = []
        for x in (-.8, -.3, .3, .8):
            for y in (-.8, -.4, 0, .4):
                r = f.hit(A, b, x, y, True, s)
                if r[0] is None: continue
                k, u = r; q = (f.rel(b, k)@np.r_[(u[0]-.5)*f.sizes[k], u[1]-.5, 0, 1])[:3]
                p = f.P@np.linalg.inv(B)@np.r_[q, 1];
                if p[3] > 1e-6: tot.append(min(np.hypot((p[0]/p[3]-x)*ASP/2, (p[1]/p[3]-y)/2), .5))
        return np.mean(tot)/ds if tot else 1.
    P = None
    def push(f, k, M, s):
        """As the camera goes through doorway k, its frame swings clear of the view: a growth on screen about the doorway's middle."""
        if k >= f.n: return np.eye(3)
        e = SM((s-f.scov[k]+.03)/.42)
        if e <= 0: return np.eye(3)
        h = f.holepts(k); c = np.clip(h, 0, 1).mean(0); p = M@[(c[0]-.5)*f.sizes[k], c[1]-.5, 0, 1]; w = max(p[3], 1e-3); c = np.clip(p[:2]/w, -.7, .7); E = np.exp(2.4*e)
        if f.lv[k] and f.lv[k].get('over'): E = np.exp(.55*e); return np.array([[E, 0, c[0]*(1-E)], [0, E, c[1]*(1-E)-3.4*e*e*(1.6-.6*e)], [0, 0, 1]])   # the camera rises over the people
        return np.array([[E, 0, c[0]*(1-E)], [0, E, c[1]*(1-E)], [0, 0, 1]])
    def gone(f, k, s): return 0. if k >= f.n else float(SM(((s-f.scov[k]+.03)/.42-.62)/.36))
    def ray(f, M, x, y):
        d = np.array([x*ASP*.5/D0, (-y+2*SH)*.5/D0, 1.]); return M[:3, 3], M[:3, :3]@d
    def hit(f, M, b, x, y, info=False, s=None):
        """The first picture surface seen at a point of the screen (x,y in -1..1): outside to inside, through the doorways."""
        for k in range(max(b-3, 0), min(b+4, f.n)+1):
            if s is not None and f.gone(k, s) > .5: continue
            R = f.rel(k, b); Q = np.linalg.inv(f.push(k, f.P@np.linalg.inv(M)@f.rel(b, k), s)) if s is not None else np.eye(3); xx, yy, _ = Q@[x, y, 1.]; o, d = R[:3, :3]@M[:3, 3]+R[:3, 3], R[:3, :3]@(M[:3, :3]@np.array([xx*ASP*.5/D0, (-yy+2*SH)*.5/D0, 1.]))
            if d[2] <= 0: continue
            t = -o[2]/d[2]
            if t <= 1e-9: continue
            p = o+d*t; u = (p[0]/f.sizes[k]+.5, p[1]+.5); h = f.holepts(k)
            if k < f.n and h is not None and cv2.pointPolygonTest(np.float32(h*1e4), (u[0]*1e4, u[1]*1e4), False) >= 0: continue
            if info: return k, u
            return (f.rel(b, k)@np.r_[p, 1])[:3]
        return (None, None) if info else None
    def build_time(f):
        f.P = proj(); p = f.p; f.grid = np.linspace(0, f.n+.55, int((f.n+.55)*24)+1) if f.n else np.array([0., .001]); t = np.arange(0, f.T+1e-9, 1/240)
        if not f.n: f.s_t = (t, np.zeros_like(t)); return
        fl = np.maximum(gaussian_filter1d(np.array([f.flow(s) for s in f.grid]), 2), .05); f.fl = fl; dw = fl**.72+.12; key = [(p['hold'], 0.)]+[(p['dive']+p['per']*w, 2*w+.78) for w in range(len(f.words))]+[(p['dive']+p['per']*len(f.words), f.n+.55)]
        s = np.zeros_like(t); T1 = key[-1][0]
        for (ta, sa), (tb, sb) in zip(key, key[1:]):
            m = (f.grid >= sa-1e-9) & (f.grid <= sb+1e-9); g = f.grid[m]; c = np.r_[0, np.cumsum((dw[m][1:]+dw[m][:-1])/2*np.diff(g))]; c /= c[-1]; i = (t >= ta) & (t < tb); x = (t[i]-ta)/(tb-ta)
            if sa == 0: x = x**2.2*(1-x)+x*x*x if False else x**1.9
            s[i] = np.interp(x, c, g)
        # back out: constant flow, eased at both ends
        F = np.r_[0, np.cumsum((fl[1:]**.94+fl[:-1]**.94)/2*np.diff(f.grid))]; i = t >= T1; x = np.clip((t[i]-T1)/p['back'], 0, 1); e = (lambda v: v*v*v*(v*(6*v-15)+10))(x**.92); sb = np.interp((1-e)*F[-1], F, f.grid); s[i] = sb
        k = int(.30*240); s2 = gaussian_filter1d(s, k, mode='nearest'); hold = p['hold']; w = np.clip((t-hold)/.8, 0, 1); s = np.where(t < hold, 0, s2*SM(w)); T2 = T1+p['back']; w = SM((t-T2+.1)/.9); s = np.where(t > T2-.1, s*(1-w), s); f.s_t = (t, np.maximum(s, 0)); f.T1, f.T2 = T1, T2
    def s(f, t): return float(np.interp(t, *f.s_t))
    def when(f, s, after=0.):
        if not hasattr(f, '_w'): f._w = {}
        if (s, after) not in f._w: t, v = f.s_t; i = np.flatnonzero((v >= s) & (t >= after)); f._w[s, after] = t[i[0]] if len(i) else None
        return f._w[s, after]
    # ---- the gold line, in 3D: across each picture to its doorway, round the doorway, and on into the next picture
    def build_lines(f):
        f.lines = [None]*(f.n+1); L = 0.
        for k in range(1, f.n+1):
            l = f.lv[k]; pts = bezier(l['line']) if l.get('line') else np.zeros((0, 2)); h = l.get('hole'); tr = np.zeros((0, 2))
            if 'trace' in l: tr = bezier(l['trace']) if len(l['trace']) > 1 else tr
            elif l.get('loop'): tr = bezier(l['loop'])
            elif h is not None and l.get('start') is not None:
                q = [np.array(h[(l['start']+j) % len(h)], float) for j in range(len(h)+1)]; tr = np.vstack([np.linspace(a, b, 24) for a, b in zip(q, q[1:])])
            P = np.vstack([pts, tr])/100; xyz = np.c_[(P[:, 0]-.5)*f.sizes[k], P[:, 1]-.5, np.zeros(len(P))]; ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xyz, axis=0), axis=1))]
            f.lines[k] = dict(p=xyz, L=ln/ln[-1], nin=len(pts), whole=ln[-1])
    # ---- drawing
    def load(f):
        f.st = Stage(W, H, f.scale, SH); f.tx = {}; st = f.st; w = f.work; A = cv2.imread(f'{w}/mosaic/atlas.jpg')[:, :, ::-1]; f.atlas = st.texture(A); f.sd = st.texture(f.sdf.astype(np.float32), mip=False); f.sd.filter = (moderngl.LINEAR, moderngl.LINEAR); f.idt = st.texture(f.mos.astype(np.float32), mip=False); f.idt.filter = (moderngl.NEAREST, moderngl.NEAREST)
        f.mp = st.c.program(vertex_shader=MOS_VS, fragment_shader=MOS_FS); q = st.c.buffer(np.float32([0, 0, 1, 0, 0, 1, 1, 1]).tobytes()); f.mq = st.c.vertex_array(f.mp, [(q, '2f', 'uv')]); f.meta = json.load(open(f'{w}/spr/sprites.json')); f.sp = {k: st.texture(cv2.imread(f'{w}/spr/{k}.png', cv2.IMREAD_UNCHANGED)[:, :, [2, 1, 0, 3]]) for k in f.meta}
        f.stat = json.load(open(f'{w}/lum.json')) if os.path.exists(f'{w}/lum.json') else {}
    def tex(f, kind, pic):
        k = (kind, pic)
        if k not in f.tx:
            p = f'{f.work}/{kind}/SL-{pic:03d}.png'
            if not os.path.exists(p): f.tx[k] = None; return None
            im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
            if kind == 'depth': im = (cv2.resize(cv2.GaussianBlur(im, (0, 0), 2.2), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)/65535.).astype(np.float32)
            elif im.ndim == 3:
                im = im[:, :, [2, 1, 0]] if im.shape[2] == 3 else im[:, :, [2, 1, 0, 3]]
                if kind == 'up' and pic not in f.stat: s = cv2.resize(im, (64, 64), interpolation=cv2.INTER_AREA).astype(np.float32)/255; f.stat[pic] = float(((s[:, :, :3]**2.2)@[.2126, .7152, .0722]).mean())
            if kind == 'depth': im = f.flatten(im, pic)
            f.tx[k] = f.st.texture(im);
            if kind == 'depth': f.tx[k].d = im
        return f.tx[k]
    def flatten(f, d, pic):
        """Doorway edges are straight: the relief goes flat close to each doorway."""
        l = next((l for l in f.lv[1:] if l['pic'] == pic and l.get('hole')), None)
        if l is None: return d
        hh, ww = d.shape; h = l['hole']; q = np.clip(np.vstack([np.linspace(h[i], h[(i+1) % len(h)], 12) for i in range(len(h))])/100, .01, .99); on = [(x, y) for x, y in q if .01 < x < .99 and .01 < y < .99] or q
        l['dref'] = r = float(np.median([d[int(y*hh), int(x*ww)] for x, y in on])); m = np.zeros((hh, ww), np.uint8); cv2.fillPoly(m, [np.int32([(np.clip(x, -20, 120)/100*ww, np.clip(y, -20, 120)/100*hh) for x, y in h])], 1)
        dist = cv2.distanceTransform(1-m, cv2.DIST_L2, 5)/hh; k = 1-SM((dist-.012)/.05); return (d*(1-k)+r*k).astype(np.float32)
    def dref(f, k):
        l = f.lv[k]
        if 'dref' not in l:
            d = f.tex('depth', l['pic'])
            if d is None: l['dref'] = .5
            else:
                h = l.get('hole') or [(30, 40), (70, 40), (70, 70), (30, 70)]; q = np.clip(np.vstack([np.linspace(h[i], h[(i+1) % len(h)], 12) for i in range(len(h))])/100, .01, .99); a = d.d; l['dref'] = float(np.median([a[int(y*a.shape[0]), int(x*a.shape[1])] for x, y in q]))
        return l['dref']
    def warp(f, k, V, b, s):
        """For prints: keeps the picture glued to its sheet of paper on screen while the sheet's edges can be seen."""
        if f.quadfix[k] is None or k == 0: return None
        q, r, a2 = f.quadfix[k]; A = V@f.rel(b, k+1); B = V@f.rel(b, k); B[[0, 1, 3]] = f.push(k, B, s)@B[[0, 1, 3]]; ix = [0, 1, 3]
        a = A[np.ix_(ix, [0, 1, 3])]; bb = B[np.ix_(ix, [0, 1, 3])]; h = homog(r[:, :2], q); C = bb@h@np.linalg.inv(a); m = np.r_[r[:, :2].mean(0), 1.]; w0 = (a@m)[2]; return C*(w0/((C@a@m)[2] or 1e-9))   # same distance at the sheet's middle, so nothing flips behind the camera
    def draw(f, t, sub, seed, hist=None):
        st = f.st; st.begin(ABYSS)
        s0, s1 = f.s(t-.5*SHUT/FPS), f.s(t+.5*SHUT/FPS); f.blur = abs(s1-s0)
        for j in range(sub):
            u = (j+.5)/sub-.5; tt = t+u*SHUT/FPS; st.begin_sub((halton(j+1, 2)-.5, halton(j+1, 3)-.5)); f.scene(tt); st.end_sub()
    def scene(f, t):
        st = f.st; s = f.s(t); C, b = f.cam(s); V = f.P@np.linalg.inv(C); todo = []; X = np.eye(3); prev = None; outer = t > f.p['hold']; dark = f.pulling(t)
        for k in range(max(b-4, 0), f.n+1):
            R = f.rel(b, k); M = V@R; Cz = (np.linalg.inv(R)@C)[:3, 3]
            if k:
                w = f.warp(k-1, V, b, s)
                if w is not None and prev is not None:
                    cov = f.cover(k-1, prev); g = 1-SM((cov-.45)/.5); W3 = np.eye(3)+(w-np.eye(3))*g; X = X@W3 if g > 0 else X
            if Cz[2] > .22 or f.gone(k, s) >= .999: prev = None; continue     # already behind the camera
            M2 = M.copy(); M2[[0, 1, 3]] = X@M[[0, 1, 3]]; S = f.push(k, M2, s); M2[[0, 1, 3]] = S@M2[[0, 1, 3]]; M2[2] = f.P[2, 2]*M2[3]+f.P[2, 3]*np.array([0, 0, 0, 1.]); size = f.cover(k-1, prev, px=True) if k and prev is not None else 9e9; prev = M2; todo.append((k, M2, Cz, size))
            if size < 3: break
        # drop everything outside the last doorway that already fills the screen
        for i, (k, M, Cz, size) in enumerate(todo): todo[i] = (k, M, Cz, size)
        first = 0
        for i in range(len(todo)-1):
            k = todo[i][0]
            if f.cover(k, todo[i][1]) >= 1.5 and not (k and f.lv[k].get('fg') and f.gone(k, s) < .999): first = i+1
            elif k and f.lv[k].get('fg'): break      # people and things in front of the doorway slide past the camera, they never vanish
        todo = todo[first:]
        boxes = [None]; full = (-1., -1., 1., 1.)
        for i in range(1, len(todo)):
            q = f.bounds(todo[i-1][0], todo[i-1][1]); o = boxes[-1] or full; boxes.append(None if q is None and boxes[-1] is None else o if q is None else (max(o[0], q[0]), max(o[1], q[1]), min(o[2], q[2]), min(o[3], q[3])))
        for i in range(len(todo)-1, -1, -1):
            k, M, Cz, size = todo[i]; deeper = i < len(todo)-1
            if not st.clip(boxes[i]): continue
            if k == 0: f.number(M, t, deeper)
            else:
                f.picture(k, M, t, s, deeper, size, dark)
                f.goldline(k, M, t, s); f.front(k, M)
    def bounds(f, k, M):
        """The part of the screen doorway k takes up."""
        P = f._hp[k]@M.T; w = P[:, 3]
        if (w <= 1e-4).any(): return None
        q = P[:, :2]/w[:, None]; r = 1.6*(f.lv[k].get('rad', 0.) if k else 0.)/max(w.min(), 1e-3); rx, ry = r*np.hypot(M[0, 0], M[0, 1])+.01, r*np.hypot(M[1, 0], M[1, 1])+.01; return q[:, 0].min()-rx, q[:, 1].min()-ry, q[:, 0].max()+rx, q[:, 1].max()+ry
    def pulling(f, t): return float(SM((t-f.T1)/.5)*(1-SM((t-f.T2+.7)/.6))) if f.n else 0.
    def cover(f, k, M, px=False):
        """How much of the screen doorway k covers: 1 = it just reaches every edge, more = its frame is outside the picture. px=True gives its height in pixels."""
        if not hasattr(f, '_hp'): f._hp = {}
        if k not in f._hp: h = f.holepts(k); f._hp[k] = None if h is None else np.stack([(h[:, 0]-.5)*f.sizes[k], h[:, 1]-.5, np.zeros(len(h)), np.ones(len(h))], 1)
        if f._hp[k] is None: return 0
        P = f._hp[k]@M.T; w = P[:, 3]
        if (w <= 1e-4).any(): return 9e9 if px else 2. if (w <= 1e-4).all() else 1.
        q = P[:, :2]/w[:, None]
        if px: return min((q[:, 1].max()-q[:, 1].min())*H/2, (q[:, 0].max()-q[:, 0].min())*W/2*2)
        poly = np.float32(q*1000).reshape(-1, 1, 2); d = [cv2.pointPolygonTest(poly, (x*1000., y*1000.), True)/1000. for x in (-1, 0, 1) for y in (-1, 0, 1)]; m = min(d)
        if m > .12: return 2.
        if m > 0: return 1.+m
        return max(0., 1+max(m, -1.))
    def picture(f, k, M, t, s, deeper, size, dark):
        l = f.lv[k]; st = f.st; img = f.tex('up', l['pic']); a = f.sizes[k]; dep = f.tex('depth', l['pic']); amp = l['amp']; E = f.E[k]; hole = f.holepts(k) if deeper else None; dr = f.dref(k); kw = {}; e_ = l.get('ext', (MARG,)*4); WIN = (-e_[0], -e_[1], 1+e_[2], 1+e_[3])
        small = 1-SM((size-70)/420); tk = dict(tint=GOLD2, tintk=.55*small) if k == 1 else {}
        if k > 1 and f.lv[k-1].get('glow'): tk = dict(tint=f.lv[k-1]['glow'], tintk=.9*small)
        lum = f.stat.get(l['pic'], .25); gain = l.get('gain', 1.)*(1+small*(.9 if k == 1 else 7. if tk else 0.)); gain *= (np.clip(.20/max(lum, .02), .45, 2.2)**dark)
        if l.get('pic2'):
            tw = f.when(k-.30) or 0; up = EASE((t-f.house(k))/1.0); l['_up'] = up; img2, img = img, f.tex('up', l['pic2']); kw = dict(img2=img2, wipe=.375+.345*up, wipebox=l['wipebox']) if up < 1 and t < f.T1 else {}
        if l.get('shutter') and hole is not None:
            o = 1. if t >= f.T1 else EASE((s-(k-.52))/.55); kw.update(shutter=[(h[0], h[1]) for h in hole], openk=float(o))
        nf = .05
        if f.holepts(k) is not None: q = np.clip(f.holepts(k), 0, 1); nf = min(.05, .15*D0*max(np.ptp(q[:, 0])*a/ASP, np.ptp(q[:, 1])))
        common = dict(dep=dep, amp=amp, dref=dr, gain=gain, nearfade=nf, fade=1-f.gone(k, s), **tk)
        fg = f.tex('fg', l['pic']) if l.get('fg') else None; base = f.tex('plate', l['pic']) if fg is not None else None
        st.relief(M, base or img, a, E, grid=None if size > 420 else (40, 70) if size > 130 else (8, 12), win=WIN, poly=hole, rad=l.get('rad', 0.), soft=l.get('soft', 0.), behind=hole is not None and not l.get('shutter'), jamb=l.get('jamb'), **common, **kw)
        for p in ('patch', 'patch2'):
            if l.get(p) and size > 260 and f.tex(p, l['pic']) is not None:
                x0, y0, x1, y1 = [v/100 for v in l[p]]; st.relief(M, f.tex(p, l['pic']), a, E, win=(x0, y0, x1, y1), poly=hole, rad=l.get('rad', 0.), feather=.10, grid=(24, 24), own=True, behind=hole is not None, alpha=float(SM((size-260)/300)), **common)
        if l.get('hang') and deeper: f.print_frame(k, M, gain)
        l['_fg'] = (fg, img, a, E, common); l['_size'] = size
    def front(f, k, M):
        l = f.lv[k]; fg, img, a, E, common = l['_fg']
        if fg is not None and l['_size'] > 60: c = dict(common); c.pop('amp'); c.pop('dref'); f.st.relief(M, img, a, E, msk=fg, amp=l['amp']*.6, dref=f.dref(k)-(1/l['fg']-1)/(l['amp']*.6), **c)
    def print_frame(f, k, M, gain):
        """The photo print hung on the wall: white border, soft shadow, two short strings to the nail."""
        x0, y0, x1, y1 = 40, 33, 95.2, 62.05; b = 1.3; a = f.sizes[k]; o = [(x0-b*1.6, y0-b), (x1+b*1.6, y0-b), (x1+b*1.6, y1+b*2.6), (x0-b*1.6, y1+b*2.6)]
        if 'frame' not in f.tx:
            S = 14; h, w = int(100*S), int(100*S*a); m = np.zeros((h, w), np.float32); p = lambda q: np.int32([(x/100*w, y/100*h) for x, y in q]); sh = m.copy(); cv2.fillPoly(sh, [p([(x+.9, y+1.1) for x, y in o])], 1.); sh = cv2.GaussianBlur(sh, (0, 0), S*.9)*.55; fr = m.copy(); cv2.fillPoly(fr, [p(o)], 1., cv2.LINE_AA); inn = m.copy(); cv2.fillPoly(inn, [p([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])], 1., cv2.LINE_AA)
            al = np.maximum(fr, sh*(1-fr))*(1-inn); rgb = np.zeros((h, w, 3), np.float32); rgb[:] = np.array([246, 241, 232])/255; rgb *= fr[:, :, None]; f.tx['frame'] = f.st.texture((np.dstack([rgb, al])*255).astype(np.uint8)); f.tx['framea'] = f.st.texture((al*255).astype(np.uint8))
        f.st.relief(M, f.tx['frame'], a, f.E[k], msk=f.tx['framea'], gain=gain, nearfade=.05)
    def house(f, k): return (f.when(k-.52) or 0)+.12
    def goldline(f, k, M, t, s):
        l = f.lv[k]; ln = f.lines[k]
        # the head runs ahead of the camera: it reaches this doorway just before the camera does
        la, lb = l.get('lt', (k-.62, min(k+.30, f.n+.4))); a, b = f.when(la) or 0., f.when(lb) or f.T1; h = np.clip((t-a)/max(b-a, .3), 0, 1); h = 1-(1-h)**1.7
        P = np.c_[ln['p'], np.ones(len(ln['p']))]@M.T
        if h > 0: f.st.line(P, ln['L'], h*1.001, 0., width=6.4, headlen=.05/max(ln['whole'], .2)*(1 if h < 1 else .001))
        if l.get('pic2') and 0 < l.get('_up', 0) < 1 and t < f.T1:
            u = l['_up']; y = 1-(.375+.345*u); x = np.linspace(.245, .705, 40); q = np.c_[(x-.5)*f.sizes[k], np.full(40, y-.5), np.zeros(40), np.ones(40)]@M.T; f.st.line(q, np.linspace(0, 1, 40), 2., width=7., power=float(min(1, 8*u, 8*(1-u))), headlen=.001)
    def number(f, M, t, deeper):
        st = f.st; p_ = f.p; p = f.mp; p['M'].write(M.T.astype('f4').tobytes()); f.atlas.use(0); f.sd.use(1); f.idt.use(2); fill, ring, warm = f.number_state(t)
        for k, v in dict(atlas=0, sd=1, ids=2, asp=ASP, jit=st.jit, tile=f.tile, org=f.org, tgt=f.tij if deeper else (-9, -9), n=(f.mos.shape[1], f.mos.shape[0]), time=t % f.T, fill=fill, ring=ring, rc=((f.box[0]+f.box[2])/2, (f.box[1]+f.box[3])/2), g0=lin(GOLD3), g1=lin(GOLD), g2=lin((.86, .50, .09)), bg=lin(NAVY), bg2=lin(ABYSS), box=(f.box[1], f.box[3]), warm=warm).items():
            if k in p: p[k].value = v
        row = float(1-SM((t-p_['hold']-.02)/.30)*(1-SM((t-f.T2-.15)/.5))) if f.n else f.rowk
        if 'row' in p: p['row'].value = (row, NY+121.)
        st.c.disable(moderngl.DEPTH_TEST); f.mq.render(moderngl.TRIANGLE_STRIP)
        # the gold line under the number, with a light running along it
        if not hasattr(f, 'nl'): v = np.linspace(-9, 9, 260); d = 190*np.exp(-(v/2.2)**2); q = np.c_[540+70*v-d*np.sin(v), 1716-d*np.cos(v)]; f.nl = np.stack([(q[:, 0]/W-.5)*ASP, q[:, 1]/H-.5, np.zeros(len(q)), np.ones(len(q))], 1); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; f.nd = d/d[-1]
        P = f.nl@M.T; st.line(P, f.nd, 2., width=6.4, headlen=.001); u = ((t-.35) % 2.4)/1.9
        if 0 < u < 1.1 and .35 < t < f.T-1.: st.line(P, f.nd, u, max(u-.16, 0), width=8.6, c0=GOLD2, c1=(1, 1, 1), headlen=.05)
        if row > .01: f.plane_sprite(M, 'call', f.box[2]-f.meta['call']['w']-4, NY+15, row, (1, 1, 1))
    def plane_sprite(f, M, name, x, y, alpha, col):
        m = f.meta[name]; w, h = m['w']+2*m['m'], m['h']+2*m['m']; x -= m['m']; y -= m['m']; T = np.eye(4); T[0, 0] = w/H; T[1, 1] = h/H; T[0, 3] = ((x+w/2)/W-.5)*ASP; T[1, 3] = (y+h/2)/H-.5
        if 'a_'+name not in f.tx: im = cv2.imread(f'{f.work}/spr/{name}.png', cv2.IMREAD_UNCHANGED)[:, :, 3]; f.tx['a_'+name] = f.st.texture(im); f.tx['w'] = f.st.c.texture((1, 1), 4, b'\xff'*4)
        f.st.relief(M@T, f.tx['w'], 1., (0, 0, -D0), msk=f.tx['a_'+name], alpha=alpha, nearfade=.01)
    def number_state(f, t):
        """fill: 0 solid gold .. 1 photographs.  ring: seconds since the last ring wave.  Ends exactly as it began, so the film loops."""
        T = f.T; end = getattr(f, 'T2', T); fill = SM((t-.7)/1.6)*(1-SM((t-(T-1.9))/1.5)) if f.n else SM((t-.5)/1.2)*(1-SM((t-(T-1.5))/1.2))
        rings = [0.35, 2.35, 4.35]+[end+.15]+([T-4.2] if f.n else []); past = [t-r for r in rings if t >= r]; return float(fill), float(min(past)) if past else 99., 1.
    # ---- words on top, always sharp
    def text(f, name, x, y, alpha=1., col=(1, 1, 1), scale=1.):
        m = f.meta[name]; k = m['m']; w, h = (m['w']+2*k)*scale, (m['h']+2*k)*scale; f.st.sprite(f.sp[name], (x-k*scale, y-k*scale, x-k*scale+w, y-k*scale+h), alpha=float(alpha), col=col, linear=False)
    def phrase(f, name, x, y, t, t0, t1, col=(1, 1, 1)):
        """Words rise one after another from behind a line, and leave together."""
        m = f.meta[name]; k = m['m']; W0, H0 = m['w']+2*k, m['h']+2*k; out = SM((t-t1)/.28)
        for i, (wx, wy0, ww, wh) in enumerate(m['words']):
            row = round((wy0+wh/2)/(92*1.5)-.5); wy = row*96-23
            e = EASE((t-t0-i*.055)/.5); a = float(np.clip((t-t0-i*.055)/.22, 0, 1)*(1-out))
            if a <= 0: continue
            dy = (1-e)*34-out*14; p = 5; u = ((wx+k-p)/W0, (wy0+k)/H0, (wx+ww+k+p)/W0, (wy0+wh+k)/H0); f.st.sprite(f.sp[name], (x+wx-p, y+wy+dy, x+wx+ww+p, y+wy+wh+dy), src=u, alpha=a, col=col, linear=False)
    def overlay(f, t):
        p = f.p; m = f.meta; inn = SM((t-p['dive']+.25)/.45)*(1-SM((t-(f.T2 if f.n else 1e9)+.55)/.5)) if f.n else 0.
        # wordmark: always at the top, larger beside the number
        big = 1-(EASE((t-p['hold']-.2)/1.1)*(1-EASE((t-f.T2+.9)/1.1)) if f.n else 0.); w = m['wm_white']['w']; sc = .74+.26*big; f.text('wm_white', WX+(NX-WX)*big, 204, 1., scale=sc)
        if not f.n: return
        for i, wname in enumerate(f.words):
            t0 = p['dive']+p['per']*i; rows = round(m[wname]['h']/138); f.phrase(wname, WX, 1262-96*rows, t, t0+.42+LATE.get(wname, 0), t0+p['per']-.12)
        a = inn*(1-SM((t-f.T1-.05)/.3)*1.) if t < f.T1+1 else 0.; f.text('tel', WX-3, 1316, a, tuple(GOLD2)); f.text('fine1', WX, 1428, a*.92, tuple(PAPER))
        e0 = f.T2+.35; last = f.T-1.0; y = f.box[3]+30; out = 1-SM((t-last)/.6)
        for nme, dy, dly, c in (('tag', 0, 0, tuple(GOLD3)), ('tel2', 54, .15, (1, 1, 1)), ('web', 54, .3, (1, 1, 1)), ('mail', 95, .45, (1, 1, 1)), ('fine', 142, .6, tuple(PAPER))):
            e = EASE((t-e0-dly)/.6); f.text(nme, NX+(340 if nme == 'web' else 0), y+dy+(1-e)*22, e*out*(.92 if nme == 'fine' else 1), c)
    # ---- the logo must read against any sky: how bright the picture is behind it, and how much to shade the top for that
    SKY = (60, 190, 420, 300)
    def look(f, t): f.draw(t, 1, t)
    LOW = (60, 1130, 930, 1450)     # behind the words and the number: the brighter it is there, the darker the shade
    def sky(f, t, low=False):
        if not hasattr(f, 'sk'):
            from scipy.ndimage import maximum_filter1d; k = f.scale; B = [[int(v*k) for v in q] for q in (f.SKY, f.LOW) if q]; ts = np.arange(0, f.T+.2, .2); b = []
            for x in ts: f.look(min(x, f.T-.01)); b.append([np.percentile(np.frombuffer(f.st.acc.read(viewport=(x0, f.st.H-y1, x1-x0, y1-y0), components=3, dtype='f4'), 'f4').reshape(-1, 3)/f.st.n@np.float32([.21, .72, .07]), 75) for x0, y0, x1, y1 in B])
            b = np.clip((np.array(b)-.16)/.34, 0, 1); f.sk = ts, gaussian_filter1d(maximum_filter1d(b, 3, axis=0), 1.2, axis=0)
        return float(np.interp(t, f.sk[0], f.sk[1][:, int(low)]))
    def shade(f, t, k, base=.62, end=.24): w = f.sky(t); return dict(topscrim=(base+(.88-base)*w)*k, topend=end+(.40-end)*w)
    def grade(f, t):
        if not f.n: return dict(scrim=0., topscrim=0., vig=.0)
        k = SM((t-f.p['dive']+.6)/.8)*(1-SM((t-f.T2+.9)/.7)); k2 = SM((t-f.p['hold']-.1)/.5)*(1-SM((t-f.T2+.35)/.4)); w = f.sky(t, True); return dict(scrim=(.80+.15*w)*k, low0=.44-.10*w, low1=.80-.16*w, vig=.14*k, **f.shade(t, k2))
    def frame(f, t, sub=None, later=False):
        f.sky(t)
        fast = abs(f.s(t+.5/FPS)-f.s(t-.5/FPS)); s = f.s(t); fl = np.interp(s, f.grid, f.fl)*fast if f.n else 0; n = sub or int(np.clip(fl*1920*SHUT/2.8*f.scale, max(SUB, 16*f.pulling(t) if SUB > 4 else 0), 48)); f.draw(t, n, t); f.nsub = n
        return f.st.finish(seed=t*60, overlay=lambda: f.overlay(t), later=later, **f.grade(t))
TIMEV = 10; MARG = .12; SHUT = .62; SUB = int(os.environ.get('SUB', 7))
def proj():
    a = ASP; q = D0/.5; n, fa = .0015, 60.; return np.array([[q/a, 0, 0, 0], [0, -q, 2*SH, 0], [0, 0, (fa+n)/(fa-n), -2*fa*n/(fa-n)], [0, 0, 1, 0]])

MOS_VS = """
#version 330
in vec2 uv; uniform mat4 M; uniform float asp; uniform vec2 jit; out vec2 p; void main(){ vec2 q=(uv-.5)*3.+.5; p=q*vec2(1080.,1920.); vec4 c=M*vec4((q.x-.5)*asp,q.y-.5,0.,1.); c.xy+=jit*c.w; gl_Position=c; }
"""
MOS_FS = """
#version 330
in vec2 p; out vec4 o; uniform sampler2D atlas, sd, ids; uniform vec2 tile, org, tgt, n, rc, box, row; uniform float time, fill, ring, warm; uniform vec3 g0, g1, g2, bg, bg2;
float h1(vec2 c){ return fract(sin(dot(c,vec2(41.3,289.1)))*43758.5453); }
void main(){
  vec2 c=floor((p-org)/tile), f=fract((p-org)/tile); vec2 dx=dFdx(p), dy=dFdy(p); float px=max(length(dx),length(dy));
  float d=texture(sd,clamp(p/vec2(1080.,1920.),0.,1.)).r; if(p.x<0.||p.y<0.||p.x>1080.||p.y>1920.) d=-99.; float in_=smoothstep(-.7*max(px,.35),.7*max(px,.35),d)*(p.y<row.y?row.x:1.);
  vec3 back=mix(bg,bg2,smoothstep(300.,1900.,p.y)*.75+.1*length((p-vec2(540.,760.))/1200.));
  float gy=clamp((p.y-box.x)/(box.y-box.x),0.,1.); vec3 gold=mix(mix(g0,g1,smoothstep(0.,.42,gy)),g2,smoothstep(.5,1.,gy)*.65);
  vec3 col=gold; float a=1.;
  if(in_>0.&&fill>0.){
    float r=h1(c), r2=h1(c+7.7); vec4 four=texelFetch(ids,ivec2(clamp(c,vec2(0.),n-1.)),0); float st=all(equal(c,tgt))?0.:time/3.4+r2*4.; float id=four[int(mod(floor(st),4.))], idb=four[int(mod(floor(st)+1.,4.))], turn=smoothstep(.84,1.,fract(st));
    float wv=length((c+.5)*tile+org-rc)/900.; float k=clamp((fill*1.75-wv*.55-r*.2)*1.6,0.,1.); k=k*k*(3.-2.*k);
    float z=1.22+.17*sin(time*.9*(.6+r)+r2*6.28); vec2 g=(f-.5)/z+.5+vec2(sin(time*.7*(.5+r2)+r*6.28),cos(time*.6*(.5+r)+r2*6.28))*.06; vec2 gc=clamp(g,.012,.988), as=vec2(156.,278.)/vec2(4056.,4448.), uv=(vec2(mod(id,26.),floor(id/26.))+gc)*as, uvb=(vec2(mod(idb,26.),floor(idb/26.))+gc)*as;
    vec2 s=vec2(156.,278.)/vec2(4056.,4448.)/tile/z; vec3 ph=pow(textureGrad(atlas,uv,dx*s,dy*s).rgb,vec3(2.2)); if(turn>0.) ph=mix(ph,pow(textureGrad(atlas,uvb,dx*s,dy*s).rgb,vec3(2.2)),turn); float l=dot(ph,vec3(.2126,.7152,.0722));
    vec3 lit=ph*1.35+.05; vec3 tone=gold*(.36+1.25*pow(l,.6)); vec3 pic=mix(tone,lit,.56)+gold*.12;
    float e=min(min(f.x,1.-f.x)*tile.x,min(f.y,1.-f.y)*tile.y); pic=mix(pic,gold*.55,(1.-smoothstep(.3,.3+max(px,.5),e))*.55);
    float glow=exp(-pow((ring*1150.-length(p-rc))/120.,2.))*exp(-ring*1.5); pic*=1.+.9*glow; pic+=gold*glow*.35;
    col=mix(gold,pic,k);
    if(all(equal(c,tgt))&&k>.5&&px<.9) a=1.-smoothstep(.9,.7,px)*step(0.,1.);
    if(all(equal(c,tgt))) a=1.-k; }
  o=vec4(mix(back,col,in_),in_>.99?a:1.); }
"""

def sheet(f, path, ts, cols=8, cap=True):
    ims = []
    for t in ts:
        a = frame_array(f.st, f.frame(t)).copy(); h = 480; a = cv2.resize(a, (int(h*ASP), h), interpolation=cv2.INTER_AREA)
        if cap: cv2.putText(a, f'{t:.2f}s  s{f.s(t):.2f}  x{f.nsub}', (6, 14), cv2.FONT_HERSHEY_SIMPLEX, .38, (255, 40, 255), 1, cv2.LINE_AA)
        ims.append(cv2.copyMakeBorder(a, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(255, 0, 255)))
    while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
    out = np.vstack([np.hstack(ims[i:i+cols]) for i in range(0, len(ims), cols)]); cv2.imwrite(path, out[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
if __name__ == '__main__':
    work, what = sys.argv[1:3]; A = sys.argv[3:]; sc = float(os.environ.get('SCALE', 1)); t0 = time.time()
    if what == 'events':   # the moments the music follows: every doorway passed, the way back, the landing
        f = Film(work, A[1] if len(A) > 1 else '60'); f.P = proj(); ev = []
        for k in range(f.n):
            for x in np.arange(f.p['hold'], f.T1, .02):
                C, b = f.cam(f.s(x))
                M = f.P@np.linalg.inv(C)@f.rel(b, k); M[[0, 1, 3]] = f.push(k, M, f.s(x))@M[[0, 1, 3]]
                if b >= k-1 and f.cover(k, M) >= .97: ev.append(round(float(x), 2)); break
        json.dump(dict(dur=f.T, doors=ev, T1=getattr(f, 'T1', None), T2=getattr(f, 'T2', None), hold=f.p['hold'], dive=f.p['dive'], worlds=len(f.words)), open(A[0], 'w')); print(ev); sys.exit()
    if what == 'path':
        f = Film(work, A[0] if A else '60')
        for w in range(len(f.words)): print('world', w+1, 's at', [f"{f.p['dive']+f.p['per']*w+d:.1f}:{f.s(f.p['dive']+f.p['per']*w+d):.2f}" for d in np.arange(0, f.p['per'], .5)])
        t, s = f.s_t; v = np.gradient(s, t); a = np.gradient(v, t); print('sheet tilt', f.tilt); print('covers from', [round(c-k, 2) for k, c in enumerate(f.scov)]); print('zoom steps', [round(float(np.log(f.G[k][:3, 0]@f.G[k][:3, 0]))/-2, 2) for k in range(f.n)]); print('fastest', round(v.max(), 2), 'levels/s at', round(t[v.argmax()], 2), ' stops:', [round(x, 2) for x in t[(v < .02) & (t > f.p['hold']+.5) & (t < f.T1-.4)][:3]])
        bad = {}; edge = {}
        for x in np.arange(f.p['hold'], f.T2, .08):
            C, b = f.cam(f.s(x))
            for px in (-1, -.5, 0, .5, 1):
                for py in (-1, -.5, 0, .5, 1):
                    k, u = f.hit(C, b, px, py, True, f.s(x))
                    if k is None: bad.setdefault('hole', []).append(round(x, 2)); continue
                    e_ = f.lv[k].get('ext', (MARG,)*4) if k else 0
                    for a, b_ in (('left', -u[0]), ('right', u[0]-1), ('top', -u[1]), ('bottom', u[1]-1)):
                        if k and b_ > .03 and b_ > edge.setdefault(k, {}).get(a, (0,))[0]: edge[k][a] = (float(b_), round(float(x), 2))
                    if k and not (-e_[0] <= u[0] <= 1+e_[2] and -e_[1] <= u[1] <= 1+e_[3]): bad.setdefault((k, f.lv[k]['pic']), []).append((round(x, 2), px, py, round(u[0], 2), round(u[1], 2)))
        for k, v in sorted(edge.items()): print('past the edge', f.lv[k]['pic'], {a: (round(b[0], 2), b[1]) for a, b in v.items()})
        for k, v in bad.items(): print('uncovered', k, len(v), *[tuple(float(z) for z in q) for q in (v[0], v[len(v)//2], v[-1])] if k != 'hole' else v[:3])
        print('cover ok' if not bad else 'fix these'); sys.exit()
    out = A[0]; cut = A[1] if len(A) > 1 else '60'; f = Film(work, cut, sc); f.load(); print('ready', round(time.time()-t0, 1), 's')
    if what == 'sheet':
        a, b, n = (float(A[2]), float(A[3]), int(A[4])) if len(A) > 4 else (0, f.T-1/60, 32); sheet(f, out, np.linspace(a, b, n), 8)
    elif what == 'frame': cv2.imwrite(out, frame_array(f.st, f.frame(float(A[2])))[:, :, ::-1])
    elif what == 'render':
        a, b = (float(A[2]), float(A[3])) if len(A) > 3 else (0, f.T); fps = int(os.environ.get('FPS', FPS)); n0, n1 = round(a*fps), round(b*fps); e = encoder(out, f.st.W, f.st.H, fps, quality=int(os.environ.get('Q', 19))); t1 = time.time()
        for n in range(n0, n1):
            b = f.frame(n/fps, later=True)
            if b: e.stdin.write(b)
            if (n-n0) % 120 == 119: print(n-n0+1, 'of', n1-n0, f'{(n-n0+1)/(time.time()-t1):.1f} fps', flush=True)
        for b in f.st.rest(): e.stdin.write(b)
        e.stdin.close(); e.wait()
    print('done', round(time.time()-t0, 1), 's')
