"""New Year poster, the picture without words: python poster.py <work> <out.png>     SCALE=2 for the finished one, SUB: how many times each edge is sampled
The gold 20 / 27 stands on the gold line over the river; the man from SL-056 (green screen) stands beside it and is lit by it. Same tools as the film."""
import sys, os
from film import *
from scipy.ndimage import gaussian_filter1d
work, out = sys.argv[1:3]; SC, SB = float(os.environ.get('SCALE', .5)), int(os.environ.get('SUB', 8)); GROUND = 1088; SH = GROUND/H-.5; up = lambda y: y-SH*H      # up(): a height on the page to the scene
c = Card(SC); rng = np.random.default_rng(7); V = T_(0, 0, D0); M = c.P@V; iV = np.linalg.inv(V); eye = iV[:3, 3]; Rw = np.eye(3); c.shift = SH
# ---- the man: green out, night in
def man():
    a = cv2.imread(f'{work}/up/SL-056.png').astype(np.float32)/255; d = cv2.imread(f'{work}/depth/SL-056.png', -1).astype(np.float32)/65535; h, w = a.shape[:2]; d = cv2.resize(d, (w, h)); b, g, r = a[..., 0], a[..., 1], a[..., 2]
    k = g-np.maximum(r, b); m = 1-np.clip((k-.05)/.20, 0, 1); m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.1); n, lab, st, _ = cv2.connectedComponentsWithStats((m > .5).astype(np.uint8)); keep = cv2.dilate((lab == 1+st[1:, 4].argmax()).astype(np.uint8), np.ones((9, 9), np.uint8)); m = m*keep
    a[..., 1] = np.minimum(g, np.maximum(r, b)*.98+.004); s = (m > .6).astype(np.float32); dm = cv2.GaussianBlur(d*s, (0, 0), 9)/(cv2.GaussianBlur(s, (0, 0), 9)+1e-3); d = d*s+dm*(1-s)      # no cliff at his edge
    dd = cv2.GaussianBlur(d, (0, 0), 5); q = h*.42; nx, ny = -cv2.Sobel(dd, cv2.CV_32F, 1, 0, ksize=3)/8*q, -cv2.Sobel(dd, cv2.CV_32F, 0, 1, ksize=3)/8*q; y = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); t = cv2.GaussianBlur(y, (0, 0), 2.)-cv2.GaussianBlur(y, (0, 0), 12)
    dt = cv2.GaussianBlur(cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5), (0, 0), 4); rd = np.clip(1-dt/46., 0, 1)**1.6; ex, ey = -cv2.Sobel(dt, cv2.CV_32F, 1, 0, ksize=3)/8, -cv2.Sobel(dt, cv2.CV_32F, 0, 1, ksize=3)/8      # rounded towards the outline, so light can wrap him
    nx = nx*.8-cv2.Sobel(t, cv2.CV_32F, 1, 0, ksize=3)*1.6+ex*rd*2.4; ny = ny*.8-cv2.Sobel(t, cv2.CV_32F, 0, 1, ksize=3)*1.6+ey*rd*2.4; z = np.sqrt(nx*nx+ny*ny+1); N = np.stack([d, ny/z*.5+.5, nx/z*.5+.5, np.ones_like(d)], -1)
    ys, xs = np.where(m > .5); u8 = lambda x: (np.clip(x, 0, 1)*255+.5).astype(np.uint8); return u8(a)[..., ::-1].copy(), u8(N)[..., [2, 1, 0, 3]].copy(), u8(m), (xs.min()/w, ys.min()/h, xs.max()/w, ys.max()/h), w/h
img, nrm, mat, bb, asp = man(); img, nrm, mat = c.tex(img), c.tex(nrm), c.tex(mat)
MH, MX, FEET = 828, 772, GROUND+3; hh = MH/(bb[3]-bb[1])/H; mx, my = PXY(MX, up(FEET)); off = np.array([mx-((bb[0]+bb[2])/2-.5)*asp*hh, my-(bb[3]-.5)*hh, -.012]); PM = T_(*off)@S_(hh)
# ---- the gold year, standing on the line
NH, GAP = 322, 92; R_px = 33.; X0 = 334; rows = [('20', GROUND-NH*1.5-GAP-R_px), ('27', GROUND-NH*.5-R_px)]; r = R_px/H; tubes, D, BU = [], [], []
def bent(q, x, cy):
    """A numeral as one bent tube: corners get a real bend, the 0 closes without a seam."""
    P = bezier(NUM[q][0], 22); u = resample(np.c_[P, np.zeros(len(P))], .004); s = 6. if q == '0' else 12.; u = gaussian_filter1d(u, s, axis=0, mode='wrap' if q == '0' else 'nearest'); u = np.vstack([u, u[:14]]) if q == '0' else u
    a, b = PXY((u[:, 0]+x)*NH+X0, up((u[:, 1]-.5)*NH+cy)); return np.c_[a, b, np.linspace(.004, -.004, len(u)) if q != '0' else np.zeros(len(u))]
for tx, cy in rows:
    for q, x in zip(tx, (-.76, .10)):
        S_t = bent(q, x, cy); p = Path(); p.add(S_t, 1, -9., -8., r, step=.0007); 
        if q == '0': p.R[0][:] = r
        tubes.append(p.mesh(c, 48)); D.append(S_t); lp = S_t if q != '0' else S_t[:-13]; L_ = np.linalg.norm(np.diff(lp, axis=0), axis=1).sum(); n_ = int(round(L_/(25./H))); s_ = resample(lp, L_/n_*.999); BU.append(s_[1:-1] if q != '0' else s_[:-1])
BU = np.vstack(BU)+[0, 0, -r*1.02]; bu = np.zeros((len(BU), 14), 'f4'); bu[:, :3] = BU; bu[:, 3] = .02; bu[:, 6] = -.02; bu[:, 7] = 50.; bu[:, 8] = .0030; bu[:, 9] = .5; bu[:, 11] = 1.; bu[:, 13] = 4.2; nb = len(bu); BUL = c.parva(bu)
line = Path(); gy = PXY(0, up(GROUND+3))[1]; line.add(np.array([[-.45, gy, .004], [0, gy, .004], [PXY(985, 0)[0], gy, .004]]), 1, -9., -8., .0042); lva = line.mesh(c, 24); D = np.vstack(D)
# ---- fireworks, stopped at their best moment, and the sparkler at the end of the 7
def fw(x, y, z, size, age, n, blue=0): a, b = PXY(x, up(y)); k = 1+z/D0; return shell(rng, (a*k, b*k, z), -age, n, size, 2.6, blue=bool(blue), size=.0014, bright=2.3, lags=16, dl=.030)
FS = [(612, 322, .9, .47, .62, 190, 0), (975, 330, 1., .40, .60, 130, 1), (70, 610, 1.1, .36, .52, 110, 0), (1010, 690, 1.2, .30, .50, 100, 0), (330, 660, 1.3, .34, .5, 100, 1)]; FW = np.vstack([fw(*q) for q in FS]); nf = len(FW); FW = c.parva(FW)
HD = np.array([PXY(985, 0)[0], gy, -.02]); ph = Path(); ph.add(np.array([HD+[0, .0004, 0], HD, HD-[0, .0004, 0]]), 0, -.7, .02, .002); SP = sparks(rng, ph, -.55, 0., 3000, sp=.36, size=(.0005, .0014), bright=(2., 9.), kick=.12); SP = SP[SP[:, 4] < .12]; np_ = len(SP); SP = c.parva(SP)
inv = lambda p: tuple((np.asarray(p)-off)/hh)
def lights():
    L = []; G = np.array([1., .52, .17])
    for i in np.linspace(0, len(D)-1, 7).astype(int): L.append((inv((D[i, 0], D[i, 1], -.10)), .17/hh, G*.95))
    fx, fy = PXY(MX+10, up(FEET-MH+70)); L += [(inv((fx-.16, fy+.02, -.17)), .15/hh, np.array([1., .70, .42])*2.7), (inv((fx+.17, fy-.02, -.02)), .15/hh, np.array([1., .62, .28])*1.5), (inv((fx+.19, fy+.24, -.02)), .17/hh, np.array([.45, .70, 1.])*1.5), (inv((HD[0], gy-.03, -.06)), .16/hh, G*2.6)]; return L
L = lights(); H_ = np.array([.5, .5])
def air(to):
    c.par(to, M, FW, nf, 0., streak=.030)
    for v in tubes: c.tube(to, M, v, 0., eye, Rw, base=.46, pulse=.16, near=.02)
    c.tube(to, M, lva, 0., eye, Rw, base=1.1, pulse=.5, near=.02); c.par(to, M, BUL, nb, 0., streak=.004)
    c.photo(to, M@PM, img, nrm, eye=(0, 0, -D0/hh), lights=L, mat=mat, amp=0., dref=.5, amb=.62, cool=(.42, .60, .95), fill=.075, feather=(.004, .003), expo=1.10); c.par(to, M, SP, np_, 0., streak=.020); c.glow(to, M, HD, .105, np.array([1., .58, .22])*1.2, 1., 5.)
c.begin()
for j in range(SB):
    c.jit = ((halton(j+1, 2)-.5)*2/c.W, (halton(j+1, 3)-.5)*2/c.H); top = c.above; yh = .5-SH; R = R3(-24, 0, 0)
    c.sky(top, R, warm=.35, tm=3.+j*1e-5, flash=(.030, .020, .012), fpos=(.55, .82)); top.use(); c.mode('a'); c.set('shore', yh=yh, asp=ASP, pan=1.15, sc=1.25); c.va['shore'].render(moderngl.TRIANGLE_STRIP); air(top)
    f = c.sub; f.use(); c.c.disable(moderngl.BLEND); c.c.disable(moderngl.DEPTH_TEST); top.color_attachments[0].use(0); c.set('up', img=0, px=(0., 0.), k=1.); c.va['up'].render(moderngl.TRIANGLE_STRIP); c.mode('a'); c.set('water', img=0, yh=yh, tm=2.+j*.0021, asp=ASP, res=c.sz); c.va['water'].render(moderngl.TRIANGLE_STRIP); air(f); c.add()
c.jit = (0., 0.); a = np.frombuffer(c.finish(bloom=.20, expo=1.08, low=.62, lowy=.655, top=.35, seed=3., ca=.0008, vig=.16), np.uint8).reshape(c.H, c.W, 3)[::-1]; 
f = a.astype(np.float32)/255; l = f@np.float32([.2126, .7152, .0722]); f = l[..., None]+(f-l[..., None])*1.22; f = np.clip(f, 0, 1); f = f+.10*(f*f*(3-2*f)-f)*2; w_ = np.clip(1-l/.45, 0, 1)[..., None]; f = f*(1-w_*np.float32([.10, .03, -.10])); a = (np.clip(f, 0, 1)*255+.5).astype(np.uint8)      # deeper blue in the shadows, warmer gold
cv2.imwrite(out, a[..., ::-1]); print(a.shape)
