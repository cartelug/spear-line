"""The poster "2027 is calling", the picture without type: python calling.py <pictures> <work> <out.png>     SCALE=2.5 for the finished one
SL-057 (green screen) is lit by the line she stands behind; the night behind her is SL-244 thrown far out of focus. All sums are done in linear light."""
import sys, os, cv2, numpy as np
from light import year, chain
PIC, WORK, OUT = sys.argv[1:4]; S = float(os.environ.get('SCALE', 1)); W0, H0 = 1080, 1920; W, H = int(W0*S), int(H0*S); F = np.float32; rng = np.random.default_rng(27)
lin = lambda a: np.power(a, F(2.2)); blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), max(s*S, .3)); smooth = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); col = lambda *c: np.array(c[::-1], F)       # colours are given as R, G, B; pictures are B, G, R
def soft(a, s):
    """A very wide blur, done small."""
    k = max(int(s*S/6), 1); h, w = a.shape[:2]; return cv2.resize(cv2.GaussianBlur(cv2.resize(a, (w//k, h//k), interpolation=cv2.INTER_AREA), (0, 0), s*S/k), (w, h), interpolation=cv2.INTER_CUBIC)
Y, X = np.mgrid[0:H, 0:W].astype(F)/F(S)
# ---- the line of light
X0, Y0, HN = 88, 736, 284; K, OX, OY = .80, 227, 197; PHONE = (OX+298*K, OY+500*K)                 # K, OX, OY: the photo's size and place (art px per photo px)
pts, slow = chain(year(X0, Y0, HN, start=[PHONE, (PHONE[0]-58, PHONE[1]+70), (PHONE[0]-190, PHONE[1]+92), (58, 710)])); wob = np.cumsum(rng.normal(size=len(pts))); hot = np.clip(slow, 0, 1)
core = np.zeros((H, W), np.uint8); halo = np.zeros((H, W), np.uint8)
for a, b, v in zip(pts[:-1], pts[1:], hot):
    q = [tuple(int(round(z*S*16)) for z in p) for p in (a, b)]; cv2.line(core, *q, int(48+207*v), max(1, int(round((1.5+3.7*v)*S))), cv2.LINE_AA, 4); cv2.line(halo, *q, int(26+229*v), max(1, int(round((3+9*v)*S))), cv2.LINE_AA, 4)
core, halo = blur(core.astype(F)/255, .7), blur(halo.astype(F)/255, 3.5)
def sparks():
    """Thousands of short streaks thrown off the line, drawn on the graphics card."""
    from gfx import Card, D0, W as w, H as h, ASP; import moderngl
    c = Card(S); n = 9000; i = rng.choice(len(pts), n, p=(hot**1.5+.012)/(hot**1.5+.012).sum()); p = pts[i]+rng.normal(size=(n, 2))*1.2; far = rng.random(n) < .13; sp = np.where(far, rng.gamma(3., .110, n), rng.gamma(2., .046, n)); th = rng.uniform(0, 2*np.pi, n); a = np.zeros((n, 14), 'f4')
    a[:, 0] = (p[:, 0]/w-.5)*ASP; a[:, 1] = p[:, 1]/h-.5; a[:, 3] = np.cos(th)*sp; a[:, 4] = np.sin(th)*sp-.02; a[:, 5] = rng.normal(size=n)*sp*.5; life = rng.uniform(.14, .42, n); a[:, 7] = life; a[:, 6] = -rng.random(n)*life*.96; a[:, 8] = np.where(far, rng.uniform(.00035, .0008, n), rng.uniform(.00024, .00046, n)); a[:, 9] = rng.random(n); a[:, 10] = .55; a[:, 11] = 2.4; a[:, 13] = np.exp(rng.uniform(np.log(1.2), np.log(9.), n))
    V = np.eye(4); V[2, 3] = D0; c.sub.use(); c.sub.clear(0, 0, 0, 0); c.c.enable(moderngl.BLEND); c.par(c.sub, c.P@V, c.parva(a), n, 0., streak=.024); r = np.frombuffer(c.sub.read(components=3, dtype='f2'), np.float16).reshape(c.H, c.W, 3)[::-1, :, ::-1].astype(F); return cv2.resize(r, (W, H)) if r.shape[:2] != (H, W) else r
SPK = sparks()*np.clip(smooth(.80, 1.12, np.sqrt(((X-582)/165)**2+((Y-440)/235)**2))+(Y > 735), 0, 1)[..., None]*(1-(X < 60)*(Y < 740))[..., None]     # none in front of her face
# ---- the night: string lights on a terrace, far out of focus
def night():
    a = lin(cv2.imread(f'{PIC}/SL-244.png').astype(F)/255); h, w = a.shape[:2]; k = 1080*2.05/w; a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); l = a.max(2); a = a*(1+13*smooth(.62, .97, l))[..., None]; r = 25; yy, xx = np.mgrid[-r:r+1, -r:r+1]; d = np.hypot(xx, yy); ker = np.clip(r+.5-d, 0, 1)*(1+.35*smooth(r*.75, r, d)); ker /= ker.sum()
    b = cv2.filter2D(a, -1, ker.astype(F), borderType=cv2.BORDER_REFLECT); x0 = 949; b = b[:, x0:x0+1080]; c = np.zeros((1920, 1080, 3), F); top = 20; n = min(len(b), 1920-top); c[top:top+n] = b[:n]; c[:top] = b[:top][::-1]*.6 if len(b) >= top else 0; c[top+n:] = c[top+n-1]; return cv2.resize(cv2.GaussianBlur(c, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_CUBIC)
bg = np.maximum(night(), 0); bg = bg*col(1.0, .72, .46)*.66+col(.0030, .0105, .0185)*(1.15-.5*np.abs(Y/H0-.42))[..., None]; deep = col(.0007, .0066, .0150); u_ = smooth(780, 1070, Y)[..., None]; bg = bg*(1-u_)+deep*u_
# ---- her
def her():
    a = cv2.imread(f'{WORK}/up/SL-057.png').astype(F)/255; k = K*S/(a.shape[1]/941); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); h, w = a.shape[:2]; a = np.clip(a*.28+cv2.resize(cv2.imread(f'{PIC}/SL-057.png').astype(F)/255, (w, h), interpolation=cv2.INTER_AREA if K*S < 1 else cv2.INTER_CUBIC)*.72, 0, 1); d = cv2.resize(cv2.imread(f'{WORK}/depth/SL-057.png', -1).astype(F)/65535, (w, h), interpolation=cv2.INTER_CUBIC)
    b, g, r = cv2.split(a); e = g-np.maximum(r, b); m = 1-np.clip((e-.04)/.24, 0, 1); m = np.clip((blur(m, .35)-.10)/.84, 0, 1); a[..., 1] = np.minimum(g, np.maximum(r, b)*.97+.003); s = (m > .6).astype(F); d = d*s+(blur(d*s, 8)/(blur(s, 8)+1e-3))*(1-s); return a, m, d
a, m, d = her(); h, w = a.shape[:2]; ox, oy = int(round(OX*S)), int(round(OY*S)); y1 = min(oy+h, H); a, m, d = a[:y1-oy], m[:y1-oy], d[:y1-oy]; h = y1-oy; ys, xs = slice(oy, y1), slice(ox, ox+w); px, py = X[ys, xs], Y[ys, xs]
DZ = 300.; dd = blur(d, 4.5); lum = lin(a)@col(.2126, .7152, .0722); lg = np.log(lum+.02); de = blur(lg, 2.4)-blur(lg, 9.); gx = lambda q: cv2.Sobel(q, cv2.CV_32F, 1, 0, ksize=3)/8*F(S); gy = lambda q: cv2.Sobel(q, cv2.CV_32F, 0, 1, ksize=3)/8*F(S)
dt = blur(cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5)/F(S), 2.5); rd = np.clip(1-dt/34, 0, 1)**1.5; nx = -gx(dd)*DZ+gx(de)*-1.1-gx(dt)*rd*2.6; ny = -gy(dd)*DZ+gy(de)*-1.1-gy(dt)*rd*2.6; q = 1/np.sqrt(nx*nx+ny*ny+1); nx, ny, nz = nx*q, ny*q, q; pz = dd*DZ*.62
A = lin(a); gl = lum[..., None]; A = gl+(A-gl)*1.12; A = A/(1+2.6*np.clip(gl-.30, 0, 1))                                                   # the white shirt is held back so the line can shine on it
E = np.zeros_like(A)+col(.30, .44, .66)*.165*(.62+.38*np.clip(-ny*.8+nz*.5, 0, 1))[..., None]                                          # night
def lamp(p, r, c, wrap=.22):
    qx, qy, qz = p[0]-px, p[1]-py, p[2]-pz; t = qx*qx+qy*qy+qz*qz; i = 1/np.sqrt(t+1); return (np.clip((nx*qx+ny*qy+nz*qz)*i+wrap, 0, None)/(1+wrap)*(r*r/(t+r*r))**1.35)[..., None]*c
sel = np.where(hot > .5)[0]; sel = sel[np.linspace(0, len(sel)-1, 34).astype(int)]; front = float(np.percentile(pz[m > .5], 97))
for i in sel: E += lamp((*pts[i], front+70), 118., col(1., .58, .27)*.34)
E += lamp((PHONE[0]-60, PHONE[1]+40, front+60), 105., col(1., .58, .24)*.55)
way = lambda v, c, wr=.0: (np.clip((nx*v[0]+ny*v[1]+nz*v[2])/np.linalg.norm(v)+wr, 0, None)/(1+wr))[..., None]*c
E += way((-.50, -.42, .76), col(1., .83, .66)*.70, .12)*(1-.55*smooth(560, 840, py))[..., None]                                          # the terrace lamps, on her face
edge = np.clip(1-dt/11, 0, 1)**1.6; R = way((.92, -.30, .12), col(1., .64, .30)*.95)*edge[..., None]+way((-.92, -.20, .10), col(.40, .62, .95)*.45)*edge[..., None]
body = A*E+(A*.72+.030)*R; fade = (1-smooth(870, 1110, py))[..., None]; mf = m[..., None]*fade
img = bg.copy(); back = soft(bg, 9)[ys, xs]; mm = mf; wrapl = np.clip(1-dt/7, 0, 1)[..., None]*back*.35; img[ys, xs] = img[ys, xs]*(1-mm)+(body+wrapl)*mm
# ---- the line over everything, its glow in the air, the sparks
gold, ember = col(1., .47, .115), col(1., .30, .035); L = core[..., None]*col(1., .80, .48)*4.4+halo[..., None]*gold*1.0; G = halo[..., None]*gold; img += L+soft(G, 13)*.62+soft(G, 44)*.62+soft(G, 140)*.34*ember/gold+SPK*1.15+blur(SPK, 3.)*.7
for i in range(15):                                                                                                                      # sparks falling close to the lens, far out of focus
    bx, by, br = rng.uniform(-30, 1110), 1560+390*rng.random()**.7, rng.uniform(16, 74); y0, y1_ = max(int((by-br*1.6)*S), 0), min(int((by+br*1.6)*S), H)
    if y1_ > y0: q = np.hypot(X[y0:y1_]-bx, Y[y0:y1_]-by); img[y0:y1_] += (smooth(br*1.3, br*.55, q)*rng.uniform(.012, .050))[..., None]*col(1., .50, .13)
hl = np.clip(img-.9, 0, 6); img += soft(hl, 7)*.16+soft(hl, 30)*.10
# ---- film: shoulder, colour, grain
img *= 1.30; mx = img.max(2, keepdims=True)+1e-6; t = lambda x: np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14), 0, 1); keep = img/mx*t(mx*.82); each = t(img*.82); u = smooth(.7, 5., mx[..., 0])[..., None]; img = keep*(.62-.45*u)+each*(.38+.45*u); img = np.power(np.clip(img, 0, 1), F(1/2.2))
l = img@col(.2126, .7152, .0722); img = l[..., None]+(img-l[..., None])*1.06; img = img+np.clip(1-l/.30, 0, 1)[..., None]*col(-.006, .004, .013); vg = 1-.22*smooth(.55, 1.15, np.hypot((X/W0-.5)*1.25, (Y/H0-.45)*1.05)); img *= vg[..., None]
g = rng.normal(size=(H, W)).astype(F); g = cv2.GaussianBlur(g, (0, 0), .55*max(S, 1))*1.4*max(S, 1)**.5; img += (g*.011*(1-.5*l))[..., None]; cv2.imwrite(OUT, (np.clip(img, 0, 1)*255+.5).astype(np.uint8)); print(img.shape)
