"""The short films: 31 daily (8 s), 8 stories (15 s), 8 before-and-after (8 s), 9 divisions (12 s).
Every one ends the same way: the whole picture turns out to be one tile inside the number.
  python shorts.py <work> <pictures> list
  python shorts.py <work> <pictures> sheet  <film> out.jpg [n]            n frames of one film (film: day-02, story-the-wall, change-1, division-food)
  python shorts.py <work> <pictures> render <out-dir> <film> [film …]     finished films with music (all: every film)
SCALE=.5 draws small. FPS=30."""
import sys, os, json, time, hashlib, subprocess, numpy as np, cv2
import inside; from inside import *
from short_words import parts
HERE = os.path.dirname(os.path.abspath(__file__)); PLAN = json.load(open(f'{HERE}/../../plan.json', encoding='utf8')); SPEC = json.load(open(f'{HERE}/shorts.json', encoding='utf8'))
FPS = int(os.environ.get('FPS', 30)); SHUT = .5; CREAM = GOLD3
num = lambda s: int(s[3:])
P0 = (lambda a, q, n, fa: np.array([[q/a, 0, 0, 0], [0, -q, 0, 0], [0, 0, (fa+n)/(fa-n), -2*fa*n/(fa-n)], [0, 0, 1, 0]]))(ASP, D0/.5, .0015, 60.)
def T_(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = x, y, z; return M
def S_(k): return np.diag([k, k, k, 1.])
def R_(x=0, y=0, z=0): M = np.eye(4); M[:3, :3] = rot((0, 0, z))@rot((0, y, 0))@rot((x, 0, 0)); return M
def shear(kx, ky): M = np.eye(4); M[0, 2] = kx; M[1, 2] = ky; return M      # moves near and far things apart while the picture's plane stays put: a window
def px(x, y): return (x/W-.5)*ASP, y/H-.5                                      # screen pixels to the frame's plane (height 1, middle 0)
def ramp(t, a, d): return float(EASE((t-a)/d))
def soft(t, a, d): return float(SM((t-a)/d))
FULL = P0@T_(0, 0, D0)

class Short(Film):
    dp = 1.35       # seconds the camera takes to come out of the tile
    def __init__(f, work, pics, name, scale=1.):
        f.pics, f.name = pics, name; seed = int(hashlib.md5(name.encode()).hexdigest()[:6], 16); f.rng = np.random.default_rng(seed); f.seed = seed
        f.at = f.choose(work); super().__init__(work, '6', scale); f.kind, _, f.id = name.partition('-'); getattr(f, 'plan_'+f.kind)(); f.T = f.D; f.T2 = f.tp+f.dp
    def choose(f, work):
        """A tile that lies whole inside a digit, somewhere in the three big rows; another one for every film."""
        d = np.load(f'{work}/mosaic/digits.npy'); a, b = 14.1, 25.; ok = []
        for y in range(NY+110, d.shape[0]-60, 9):
            for x in range(20, W-20, 7):
                if y < 1919-30 and d[y, x] > 0 and min(d[int(y+v), int(np.clip(x+u, 0, 1079))] for u in np.linspace(-a, a, 5) for v in np.linspace(-b, b, 7)) > 3.: ok.append((float(x), float(y)))
        return ok[f.rng.integers(len(ok))]
    def load(f):
        super().load(); f.st.P = P0; o = f'{f.work}/spr2'; f.meta.update(json.load(open(f'{o}/sprites.json'))); f.spr2 = o; f.st.c.gc_mode = 'auto'
    def sprite_(f, name):
        if name not in f.sp: f.sp[name] = f.st.texture(cv2.imread(f'{f.spr2}/{name}.png', cv2.IMREAD_UNCHANGED)[:, :, [2, 1, 0, 3]])
        return f.sp[name]
    def tex(f, kind, pic):
        """The enlarged picture if there is one, else the original, enlarged a little and sharpened."""
        k = (kind, pic)
        if k in f.tx: return f.tx[k]
        if kind == 'up' and not os.path.exists(f'{f.work}/up/SL-{pic:03d}.png'):
            fx = f'{f.work}/fixed/SL-{pic:03d}.png'; im = cv2.imread(fx if os.path.exists(fx) else f'{f.pics}/SL-{pic:03d}.png'); im = cv2.resize(im, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.5, cv2.GaussianBlur(im, (0, 0), 1.6), -.5, 0); f.tx[k] = f.st.texture(im[:, :, ::-1]); return f.tx[k]
        return super().tex(kind, pic)
    # ---- one picture standing in the frame
    def place(f, pic, ih=1920., cx=None, cy=50, z=1.):
        """Fills the frame's height; cx, cy: the picture's point (in %) that stands in the middle."""
        a = {'9:16': 941/1672, '4:5': 1122/1402, '3:2': 1.5}[RATIO[pic]]; h = ih/H*z; w = h*a; cx = SPEC['at'].get(str(pic), 50) if cx is None else cx
        x = float(np.clip(-(cx/100-.5)*w, ASP/2-w/2, w/2-ASP/2)) if w > ASP else 0.; y = float(np.clip(-(cy/100-.5)*h, .5-h/2, h/2-.5)) if h > 1 else 0.; return dict(pic=pic, asp=a, h=h, c=(x, y))
    def mat(f, p): return T_(*p['c'])@S_(p['h'])
    def eyeof(f, p): return ((0-p['c'][0])/p['h'], (0-p['c'][1])/p['h'], -D0/p['h'])
    def middle(f, pic):
        d = f.tex('depth', pic); return .5 if d is None else float(np.median(d.d[::8, ::8]))
    def show(f, M, p, amp=.4, gain=1., grid=None, k=1., **kw):
        e = .14; f.st.relief(M@f.mat(p), f.tex('up', p['pic']), p['asp'], f.eyeof(p), dep=f.tex('depth', p['pic']), amp=amp, dref=f.middle(p['pic']), gain=gain, win=kw.pop('win', (-e, -e, 1+e, 1+e)), grid=(12, 20) if k < .2 else grid, nearfade=.02, **kw)
    def rise(f, p, pts, amp=.4, s=5.):
        """Points of a line in % of the picture, lifted onto the picture's relief: (n,4) in the picture's own space, and the length along it."""
        q = np.asarray(pts, float)/100; d = f.tex('depth', p['pic']); a = p['asp']; P = np.c_[(q[:, 0]-.5)*a, q[:, 1]-.5]
        if d is None: Z = np.ones(len(q))
        else:
            hh, ww = d.d.shape; v = d.d[np.clip(q[:, 1]*hh, 0, hh-1).astype(int), np.clip(q[:, 0]*ww, 0, ww-1).astype(int)]; v = gaussian_filter1d(v, s, mode='nearest'); Z = 1/(1+amp*(v-f.middle(p['pic'])))
        E = np.array(f.eyeof(p)); X = E+(np.c_[P, np.zeros(len(P))]-E)*Z[:, None]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; return np.c_[X, np.ones(len(X))], L/L[-1]
    def draw_line(f, M, p, line, head, k=1., tail=0., width=7.5, c0=GOLD, c1=GOLD3, power=1.):
        X, L = line
        if head > tail and k > .035: f.st.line(X@(M@f.mat(p)).T, L, head*1.002, tail, width=max(width*k, 1.1), power=power, c0=c0, c1=c1, headlen=.04 if head < 1 else .0005)
    def quad(f, M, tex, x0, y0, x1, y1, alpha=1., win=(0, 0, 1, 1)):
        """A flat, sharp picture (words, panel, bead) lying in the frame's plane; x, y in pixels of the frame."""
        w, h = (x1-x0)/(win[2]-win[0]), (y1-y0)/(win[3]-win[1]); x0, y0 = x0-win[0]*w, y0-win[1]*h; (a, b), (c, d) = px(x0, y0), px(x0+w, y0+h); m = T_((a+c)/2, (b+d)/2)@np.diag([c-a, d-b, 1, 1.]); f.st.relief(M@m, tex, 1., (0, 0, -D0), alpha=alpha, win=win, nearfade=.001, **({'msk': f.alpha(tex)} if tex.components == 4 else {}))
    def alpha(f, tex):
        if not hasattr(f, 'al'): f.al = {}
        if tex.glo not in f.al: a = np.frombuffer(tex.read(alignment=1), np.uint8).reshape(tex.height, tex.width, 4)[:, :, 3]; f.al[tex.glo] = f.st.texture(a.copy())
        return f.al[tex.glo]
    # ---- coming out of the tile
    def out(f, t): return ramp(t, f.tp, f.dp)
    def matrices(f, t):
        """The number's plane and the frame's plane, both to the screen. At the start of the way out the tile is exactly the screen."""
        th = 50/H; e = f.out(t)
        if t <= f.tp: return None, FULL, 1.
        S = (1/th)**(1-e); c = np.array(px((f.tgt[0]+f.tgt[2])/2, (f.tgt[1]+f.tgt[3])/2)); F = c/th/(1/th-1); u = (t-f.tp)/f.dp; b = np.sin(np.pi*np.clip(u, 0, 1))**2; card = FULL@R_(.05*b*f.lean[1], .09*b*f.lean[0], .035*b*f.lean[0])@T_(*F)@S_(S)@T_(*-F)
        return card, card@T_(*c)@S_(th), S*th
    lean = (1, 1)
    def number_state(f, t):
        fill = 1-SM((t-f.T2-.15)/1.0); past = [t-r for r in (f.T2,) if t >= r]; return float(fill), float(min(past)) if past else 99., 1.
    def scene(f, t):
        card, frame, k = f.matrices(t); st = f.st; st.spare((WX-20, 1296, 952, 1450), 0. if f.kind == 'day' else 1-soft(t, f.tp-.05, .3))
        now = [(n, soft(t, a-.08, .22)*(1-soft(t, b, .25))) for n, a, b in getattr(f, 'say', []) if a-.1 < t < b+.3]
        if now: n, v = max(now, key=lambda q: q[1]); r = max(1, round(f.meta[n]['h']/138)); st.spare2((WX-16, 1262-96*r+12, WX+f.meta[n]['w']+16, 1262), v)
        if t < f.T2+1.2: f.content(frame, t, k)
        st.spare(); st.spare2(); f.rowk = soft(t, f.T2-.02, .35)
        if card is not None: f.number(card, t, True)
    def speed(f, t):
        """Roughly how many pixels the picture moves in one frame."""
        if f.tp < t < f.T2+.05: a, b = f.out(t-.5/FPS), f.out(t+.5/FPS); return abs(b-a)*np.log(H/50)*620
        return f.motion(t)
    def frame(f, t, sub=None, later=False):
        f.sky(t)
        n = sub or int(np.clip(f.speed(t)*SHUT*f.scale/3.2, 5, 26)); st = f.st; st.begin(ABYSS)
        for j in range(n): st.begin_sub((halton(j+1, 2)-.5, halton(j+1, 3)-.5)); f.scene(t+((j+.5)/n-.5)*SHUT/FPS); st.end_sub()
        f.nsub = n; return st.finish(seed=t*60, overlay=lambda: f.overlay(t), later=later, **f.grade(t))
    def s(f, t): return t
    def wordmark(f, t, col='white', x=72., y=204., w=311.):
        """Always there: small at the top of the picture, larger beside the number at the end."""
        e = f.out(t) if t > f.tp else 0.; m = f.meta['wm_white']['w']; sc = (w+(420-w)*e)/m; X = x+(NX-x)*e; Y = y+(204-y)*e; k = soft(t, f.tp, .35) if col != 'white' else 1.
        for c, a in ((col, 1-k), ('white', k)):
            if a > 0: f.sprite_('wm_'+c); f.text('wm_'+c, X, Y, a, {'white': (1, 1, 1), 'black': (0, 0, 0), 'gold': tuple(GOLD)}[c], scale=sc)
    def ending(f, t):
        e0 = f.T2-.25; y = f.box[3]+30
        for nme, dy, dly, c in (('tag', 0, 0, tuple(GOLD3)), ('tel2', 54, .1, (1, 1, 1)), ('web', 54, .2, (1, 1, 1)), ('mail', 95, .3, (1, 1, 1)), ('fine', 142, .4, tuple(PAPER))):
            e = EASE((t-e0-dly)/.5)
            if e > 0: f.text(nme, NX+(340 if nme == 'web' else 0), y+dy+(1-e)*22, e*(.92 if nme == 'fine' else 1), c)
    def lower(f, t):
        a = 1-soft(t, f.tp-.05, .3); f.text('tel', WX-3, 1316, a, tuple(GOLD2)); f.text('fine1', WX, 1428, a*.92, tuple(PAPER))
    def grade(f, t): k = 1-soft(t, f.tp-.1, .55); w = f.sky(t, True); return dict(scrim=(.80+.15*w)*k, low0=.44-.10*w, low1=.80-.16*w, vig=.14*k, **f.shade(t, max(k, 0. if t < f.tp else 1-soft(t, f.T2-.45, .4)), *((.80, .30) if f.kind == 'division' else (.86, .30) if t > f.tp+.1 else (.62, .24))))
    def look(f, t): f.st.begin(ABYSS); f.st.begin_sub((0., 0.)); f.scene(t); f.st.end_sub()
    def overlay(f, t): f.lower(t); f.lines_(t); f.wordmark(t); f.ending(t)
    def lines_(f, t):
        for name, a, b in f.say:
            if a-.1 < t < b+.4: f.sprite_(name); f.phrase(name, WX, 1262-96*max(1, round(f.meta[name]['h']/138)), t, a, b)
    def motion(f, t): return 4.
    # ================================================================ 31 days
    def plan_day(f):
        d = f.d = PLAN['days'][int(f.id)-1]; f.D, f.tp = 8., 3.5; f.geo = json.load(open(f'{f.work}/layers/{f.id}.json')); f.moves = [(-1, 1), (1, 1), (-1, -1), (1, -1)][d['day'] % 4]; f.lean = f.moves; f.beat = [104, 108, 112, 116, 120][d['day'] % 5]; f.fx = dict(hits=[f.T2_()], risers=[(f.T2_()-.1, 1.2)], whooshes=[dict(t=f.T2_()-.35, d=1.2, peak=.75, g=.55, hi=7000)])
        g = f.geo; ix, iy, iw, ih = g['img']; a = iw/ih; f.p = {**f.p, 'hold': 9}; f.pic = dict(pic=num(d['shot']), asp=a, h=ih/H, c=px(ix+iw/2, iy+ih/2)); f.gold = g['tone'] == 'gold'
        P = np.array(g['line']); f.path = np.c_[(P[:, 0]-ix)/iw*100, (P[:, 1]-iy)/ih*100]; i = int(np.argmin(np.hypot(P[:, 0]-g['bead'][0], P[:, 1]-g['bead'][1]))); f.ib = i; f.keep = (P[:, 0] > -30) & (P[:, 0] < W+30)
    def T2_(f): return f.tp+f.dp
    def content(f, M, t, k): return getattr(f, 'content_'+f.kind)(M, t, k)
    def content_day(f, M, t, k):
        g = f.geo; p = f.pic; st = f.st; amp = .42; mx, my = f.moves; u = float(np.clip(t/(f.tp+f.dp), 0, 1)); w = u*u*(3-2*u)*.6+u*.4; c = SPEC['calm'].get(str(p['pic']), 1.); sh = shear(mx*.25*c*(.5-w), my*.08*c*(.5-w)); z = 1+.055*w
        if not hasattr(f, 'ln'):
            f.ln = f.rise(p, f.path, amp); f.pan_ = f.st.texture(cv2.imread(f'{f.work}/layers/{f.id}-panel.png')[:, :, ::-1]); f.hd = f.st.texture(cv2.imread(f'{f.work}/layers/{f.id}-head.png', cv2.IMREAD_UNCHANGED)[:, :, [2, 1, 0, 3]]); c = np.array([int(g['bg'][i:i+2], 16) for i in (1, 3, 5)], np.uint8); f.flat = f.st.texture(np.tile(c, (4, 4, 1)))
            f.br = f.rise(p, [((x-g['img'][0])/g['img'][2]*100, (y-g['img'][1])/g['img'][3]*100) for x, y in bezier([tuple(q) for q in g['branch']])], amp) if g['branch'] else None
        fc = np.array(px(540, 1400)); Q = M@T_(*fc)@S_(z)@T_(*-fc)@sh; f.show(Q, p, amp, k=k)
        X, L = f.ln; head = ramp(t, .15, 2.5); lb = L[f.ib]; cc = dict(c0=GOLD3, c1=(1, .93, .8)) if f.gold else {}
        f.draw_line(Q, p, f.ln, head, k, **cc)
        if f.br is not None: f.draw_line(Q, p, f.br, ramp(t, 1.1, 1.6), k, width=9.5)
        def bead(alpha):   # rides the head of the line and stops at today
            if k <= .05 or alpha <= 0: return
            lh = min(head, lb); i = min(int(np.searchsorted(L, lh)), len(L)-1); B = X[i]@f.mat(p).T; B = (Q@B); nd = B[:2]/B[3]; r = 31*k; x, y = (nd[0]+1)/2*W, (1-nd[1])/2*H; nm = 'bead_gold' if f.gold else 'bead'; pop = ramp(t, .1, .35); m = f.meta[nm]; h = (m['w']/2+m['m'])*k*pop
            tx = f.sprite_(nm); st.sprite(tx, (x-h, y-h, x+h, y+h), alpha=alpha)
        bead(1.)
        if g['behind'] and f.tex('matte', p['pic']) is not None and k > .06:
            for a, b in g['behind']: f.show(Q, p, amp, k=k, msk=f.tex('matte', p['pic']), win=(max(a/100, 0) if a > 0 else -.0, 0, min(b/100, 1), 1))
        bead(float(np.clip((head-lb)/.03+1, 0, 1)))       # on its way it passes behind people, like the line
        f.quad(M, f.flat, -400, -500, 1480, 760); f.quad(M, f.pan_, 0, 0, 1080, 790)
        x0, y0, hw, hh = g['head']
        for i, (wx, wy, ww, wh) in enumerate(g['words']):
            e = ramp(t, .12+.07*i, .55); a = float(np.clip((t-.12-.07*i)/.2, 0, 1)); q = 8
            if a > 0: f.quad(M, f.hd, wx-q, wy+(1-e)*30, wx+ww+q, wy+wh+(1-e)*30, a, ((wx-q-x0)/hw, (wy-y0)/hh, (wx+ww+q-x0)/hw, (wy+wh-y0)/hh))
    def overlay_day(f, t): f.wordmark(t, f.geo['wm'], 60, 200, 330); f.ending(t)
    # ================================================================ 8 stories
    def plan_story(f):
        s = f.d = next(x for x in PLAN['stories'] if x['id'] == f.id); f.D, f.per = 15., 2.1; f.tp = 10.5; f.beat = 240/f.per; f.shots = [num(x) for x in s['shots']]; f.pl = [f.place(q, z=1.07) for q in f.shots]; c = SPEC['say'][f.id]; f.cuts = [f.per*(i+1) for i in range(4)]
        ends = [min(c[1], c[0]+2), min(c[2], c[1]+2), 5]; f.say = [(f's-{f.id}-{i}', f.per*c[i]+(.25 if i == 0 else .45), min(f.per*ends[i]-.05, f.tp-.05)) for i in range(3)]; f.lean = (1 if f.seed % 2 else -1, 1)
        f.fx = dict(hits=[f.T2_()], risers=[(f.T2_()-.1, 1.4)], whooshes=[dict(t=c+.25, d=.9, peak=.6, g=.42, pan=(-.7, .7) if i % 2 else (.7, -.7)) for i, c in enumerate(f.cuts)]+[dict(t=f.T2_()-.35, d=1.3, peak=.75, g=.6, hi=7000)])
    OPEN = .85      # seconds a picture takes to part along the gold line
    def curve(f, pic): return bezier([(x, y) for x, y in SPEC['line'][str(pic)]], 30)
    def parts_(f, i):
        """The picture's two halves, above and below the line."""
        if not hasattr(f, 'pt'): f.pt = {}
        if i not in f.pt:
            p = f.pl[i]; c = f.curve(p['pic']); h, w = 1400, int(1400*p['asp']); xs = np.maximum.accumulate(c[:, 0]+np.arange(len(c))*1e-6); y = np.interp((np.arange(w)+.5)/w*100, xs, c[:, 1])/100*h; g = np.arange(h)[:, None]+.5; up = np.clip(y[None]-g+.5, 0, 1); f.pt[i] = (f.st.texture((up*255).astype(np.uint8)), f.st.texture(((1-up)*255).astype(np.uint8)), f.rise(p, c, .36, 2.), float(np.mean(y)/h))
        return f.pt[i]
    def content_story(f, M, t, k):
        i = int(np.clip(t//f.per, 0, 4)); amp = .36
        # the picture that is parting lies in front of the next one
        now = i; prev = i-1 if i and t < f.cuts[i-1]+f.OPEN else None
        def cam(j, t):
            t0 = 0 if j == 0 else f.cuts[j-1]; u = (t-t0)/(f.per+f.OPEN+(1.2 if j == 4 else 0)); s = 1 if (j+f.seed) % 2 else -1; e = ramp(t, t0-.05, 1.0) if j else 1.; c = SPEC['calm'].get(str(f.shots[j]), 1.); return shear(s*.26*c*(.5-u), .08*c*(.5-u)), 1+.045*u+.10*(1-e), s
        sh, z, s = cam(now, t); Q = M@S_(z)@sh; f.show(Q, f.pl[now], amp, k=k, gain=1. if prev is None else .55+.45*soft(t, f.cuts[now-1], .6)); _, _, ln, ym = f.parts_(now); t0 = 0.1 if now == 0 else f.cuts[now-1]+.45; f.draw_line(Q, f.pl[now], ln, ramp(t, t0, .95), k)
        if prev is not None:
            u = (t-f.cuts[prev])/f.OPEN; e = float(np.clip(u, 0, 1)); e = e*e*(2.2-1.2*e); up, lo, ln, ym = f.parts_(prev); sh, z, s = cam(prev, t); z *= 1+.16*e; y = f.pl[prev]['c'][1]+(ym-.5)*f.pl[prev]['h']
            for m, sg in ((up, -1), (lo, 1)):
                far = (ym if sg < 0 else 1-ym)*1.12+.10; Q = M@T_(0, sg*e*far, -.10*e)@T_(0, y)@R_(sg*.30*e, 0, sg*s*.05*e)@T_(0, -y)@S_(z)@sh; f.show(Q, f.pl[prev], amp, k=k, msk=m, flat=True); f.draw_line(Q, f.pl[prev], ln, 1., k, width=8.5)
    # ================================================================ 8 before-and-after
    def plan_change(f):
        d = f.d = PLAN['before_after'][int(f.id)-1]; f.D, f.tp = 8., 3.65; f.beat = 116; f.a, f.b = [num(x) for x in d['shots']]; f.dir = SPEC['sweep'][f.id]; f.sw = (1.15, 1.25); f.say = []; f.lean = (1 if f.dir in ('right', 'up') else -1, 1); pan = SPEC['pan'].get(f.id); f.pan = pan or (None, None)
        f.fx = dict(hits=[(f.sw[0]+.62, .35), f.T2_()], risers=[(f.T2_()-.1, 1.2)], whooshes=[dict(t=f.sw[0]+.62, d=1.2, peak=.55, g=.6, pan={'right': (-.8, .8), 'left': (.8, -.8)}.get(f.dir, (0, 0))), dict(t=f.T2_()-.35, d=1.2, peak=.75, g=.55, hi=7000)])
    def cross(f, t):
        """How far the line has crossed the screen, a little past both edges."""
        return -.10+1.20*ramp(t, *f.sw)
    def content_change(f, M, t, k):
        u = float(np.clip(t/(f.tp+f.dp), 0, 1)); w = u*u*(3-2*u); z = 1.05+.05*w; cx = None if f.pan[0] is None else f.pan[0]+(f.pan[1]-f.pan[0])*(.12*w+.88*ramp(t, f.sw[0]-.25, f.sw[1]+.6)); zb = SPEC['zoom'].get(f.id, 1.); A = f.place(f.a, cx=cx, z=zb); B = f.place(f.b, cx=cx, z=zb); s = 1 if f.dir in ('right', 'down') else -1; sh = shear(s*.16*(.5-u), .05*(.5-u)); Q = M@S_(z)@sh; q = f.cross(t); amp = .25
        if q < 1.09: f.show(Q, A, amp, k=k)
        if q > -.09:
            v = np.linspace(-.06, 1.06, 9); sp = (f.cross(t+.02)-f.cross(t-.02))/.04; bow = .055*sp*np.sin(np.pi*np.clip(v, 0, 1)); g = q+(v-.5)*.10+bow      # the line leans, and bends with its own speed
            if f.dir in ('right', 'left'): X = g if f.dir == 'right' else 1-g; S = np.c_[X, v]
            else: X = 1-g if f.dir == 'up' else g; S = np.c_[v, X]
            P = np.c_[(S[:, 0]-.5)*ASP, S[:, 1]-.5]/z; far = {'right': (3, 0), 'left': (-3, 0), 'down': (0, 3), 'up': (0, -3)}[f.dir]; hid = np.vstack([P, P[::-1][:1]+far, P[:1]+far]); p = B; uv = lambda P: np.c_[(P[:, 0]-p['c'][0])/p['h']/p['asp']+.5, (P[:, 1]-p['c'][1])/p['h']+.5]
            f.show(Q, B, amp, k=k, poly=uv(hid) if q < 1.09 else None)
            if q < 1.09 and k > .5:
                Y = np.c_[P, np.zeros(len(P)), np.ones(len(P))]; c = np.vstack([np.interp(np.linspace(0, 8, 90), np.arange(9), Y[:, i]) for i in range(4)]).T; f.st.line(c@(M@S_(z)).T, np.linspace(0, 1, 90), 2., width=10., c0=GOLD, c1=GOLD3, headlen=.001)
        f.zz = z
    def overlay_change(f, t):
        f.lower(t); y = 1078; q = f.cross(t); v = (y+95)/H; sp = (f.cross(t+.02)-f.cross(t-.02))/.04
        z = min(1., 852/max(f.meta[f'b-{f.id}-{i}']['w'] for i in (0, 1)))      # a long pair of words is set smaller, so it stays clear of the app's buttons
        for i in (0, 1):
            nm = f'b-{f.id}-{i}'; f.sprite_(nm); m = f.meta[nm]; mg = m['m']*z; w, h = m['w']*z+2*mg, m['h']*z+2*mg; a = 1-soft(t, f.tp-.05, .3); x0, y0 = WX-8*z-mg, y+(1-z)*m['h']*.8-mg
            if f.dir in ('right', 'left'): g = q+(v-.5)*.10+.055*sp*np.sin(np.pi*v); X = (g if f.dir == 'right' else 1-g)*W; c = (X-x0)/w; new = (0, 0, c, 1) if f.dir == 'right' else (c, 0, 1, 1); old = (c, 0, 1, 1) if f.dir == 'right' else (0, 0, c, 1)
            else: g = q+(.25-.5)*.10+.055*sp*.7; Y = (1-g if f.dir == 'up' else g)*H; c = (Y-y0)/h; new = (0, c, 1, 1) if f.dir == 'up' else (0, 0, 1, c); old = (0, 0, 1, c) if f.dir == 'up' else (0, c, 1, 1)
            e = ramp(t, .05, .5) if i == 0 else 1.; f.st.sprite(f.sp[nm], (x0, y0+(1-e)*30, x0+w, y0+h+(1-e)*30), alpha=a*min(1, e*1.5 if i == 0 else 1), clip=old if i == 0 else new, linear=False)
        f.wordmark(t); f.ending(t)
    # ================================================================ 9 divisions
    CARD = (.315, .56)      # half the width and height of a picture as it hangs; the screen is .281 x .5
    ROADS = {   # where the six pictures hang: x, y, z (away), turn left-right, tilt. Counted from the last one, which ends up as the frame itself.
        'stairs': [(-.70*i, .46*i, .10*(i % 2), .14*(-1)**i*(i > 0), -.03*(i > 0)) for i in range(6)], 'steps': [(.70*i, .40*i, .12*(i % 2), -.12*(i > 0), .03*(i > 0)) for i in range(6)],
        'bend': [(-1.42*np.sin(i*.50), .05*i, 1.42*(1-np.cos(i*.50)), .50*i, 0) for i in range(6)], 'ring': [(1.18*np.sin(i*.62), -.09*i, 1.18*(1-np.cos(i*.62)), -.62*i, 0) for i in range(6)],
        'wave': [(-.70*i, .30*np.sin(i*1.5), .16*np.cos(i*1.9)*(i > 0), .18*np.cos(i*1.5)*(i > 0), 0) for i in range(6)], 'tunnel': [((.52 if i % 2 else -.52)*(i > 0), -.08*i, -1.05*i, (-.22 if i % 2 else .22)*(i > 0), 0) for i in range(6)],
        'zigzag': [((.70 if i % 2 else 0.), .60*i, .14*(i % 2), (-.16 if i % 2 else .1)*(i > 0), .04*(i % 2)) for i in range(6)], 'tower': [(.10*np.sin(i*2), -1.19*i, .12*(i % 2), .10*np.sin(i*2.4), .10*(i > 0)) for i in range(6)], 'arc': [(-.69*i, -.075*i*i, .06*i, .10*i, .0) for i in range(6)]}
    def plan_division(f):
        d = f.d = next(x for x in PLAN['divisions'] if x['division'] == f.id); f.D, f.per, f.tp = 12., 1.25, 7.45; f.beat = 96; f.shots = [num(x) for x in d['shots']]; f.pl = [f.place(q, z=1.12) for q in f.shots]; road = f.ROADS[SPEC['road'][f.id]][::-1]; f.lean = (1 if road[4][0] < 0 else -1, 1)
        from scipy.spatial.transform import Rotation, RotationSpline; from scipy.interpolate import CubicSpline
        n = len(parts(d)); each = 6/n; f.say = [(f'd-{f.id}-{i}', max(.12, f.per*each*i+.12), min(f.per*each*(i+1)-.02, f.tp-.05)) for i in range(n)]; f.F = [T_(*r[:3])@R_(r[4], r[3], 0) for r in road]
        s = []; pos = []; rt = []
        for i, F in enumerate(f.F):
            s.append(i); C = F@T_(0, 0, -D0); pos.append(C[:3, 3]); rt.append(F[:3, :3])
            if i < 5: a, b = F, f.F[i+1]; m = (a[:3, 3]+b[:3, 3])/2; q = Rotation.from_matrix([a[:3, :3], b[:3, :3]]).mean().as_matrix(); s.append(i+.5); pos.append(m-q[:, 2]*D0*1.22); rt.append(q)     # between two pictures the camera drops back
        f.cp, f.cr = CubicSpline(s, np.array(pos), bc_type='clamped'), RotationSpline(s, Rotation.from_matrix(rt)); f.go = [f.per*(i+1) for i in range(5)]
        f.fx = dict(hits=[f.T2_()], risers=[(f.T2_()-.1, 1.4)], whooshes=[dict(t=c, d=.7, peak=.55, g=.30, pan=(-.6, .6) if i % 2 else (.6, -.6)) for i, c in enumerate(f.go)]+[dict(t=f.T2_()-.35, d=1.3, peak=.75, g=.6, hi=7000)])
    def along(f, t):
        """Which picture the camera stands before: it drifts, then glides to the next one on the beat."""
        s = 0.
        for c in f.go: u = np.clip((t-(c-.42))/.84, 0, 1); s += float(EASE(u))
        x = t/f.per % 1.; return min(s, 5.)
    def cam(f, t):
        s = f.along(t); C = np.eye(4); C[:3, :3] = f.cr(s).as_matrix(); C[:3, 3] = f.cp(s); i = round(s); q = s-i; near = np.exp(-(q/.22)**2); v = t-(i+.5)*f.per if i < 5 else t-5.5*f.per; drift = near*.030*(1 if i % 2 else -1); push = near*.028*np.clip(v/f.per+.5, 0, 1.4)*D0*1.6; end = 1-soft(t, f.tp-.7, .7) if i == 5 else 1.; return C@T_(drift*v*end*1.4, 0, push*end)
    def content_division(f, M, t, k):
        if k < 1: f.show(M, f.pl[5], .38, k=k); f.draw_line(M, f.pl[5], f.hang()[5][:2], 1., k); return
        C = f.cam(t); V = P0@np.linalg.inv(C); s = f.along(t); st = f.st; order = sorted(range(6), key=lambda i: -np.linalg.norm(f.F[i][:3, 3]-C[:3, 3])); H_ = f.hang(); amp = .38
        for i in order:
            if abs(i-s) > 2.6: continue
            F = f.F[i]; to = (np.linalg.inv(F)@C)[:3, 3]; X = V@F; p = f.pl[i]; q = X@f.mat(p)@np.array([[sx*p['asp']/2, sy/2, 0, 1] for sx in (-1, 1) for sy in (-1, 1)]).T
            if to[2] > -.10 or (q[3] < .02).all(): continue
            n = q[:2]/np.maximum(q[3], .02)
            if n[0].max() < -1.1 or n[0].min() > 1.1 or n[1].max() < -1.1 or n[1].min() > 1.1: continue
            st.relief(X@f.mat(p), f.tex('up', p['pic']), p['asp'], f.eyeof(p), dep=f.tex('depth', p['pic']), amp=amp, dref=f.middle(p['pic']), nearfade=.12, win=f.crop(p))
        # one line through all six, drawn a little ahead of the camera
        L = f.whole; h = float(np.interp(min(t+.55, 9), [0.]+[c+.10 for c in f.go]+[f.tp], f.marks)); st.line(f.wire@V.T, L, h if t < f.tp-.2 else 2., 0., width=7.5, headlen=.012)
    def crop(f, p):
        a, b = f.CARD; x, y = p['c']; w, h = p['asp']*p['h'], p['h']; return (-a-x)/w+.5, (-b-y)/h+.5, (a-x)/w+.5, (b-y)/h+.5
    def hang(f):
        if hasattr(f, 'hg'): return f.hg
        f.hg = []; W_ = []
        for i, p in enumerate(f.pl):
            c = f.curve(p['pic']); w = f.crop(p); c = c[(c[:, 0] > w[0]*100-1) & (c[:, 0] < w[2]*100+1)]; X, L = f.rise(p, c, .38, 3.); f.hg.append((X, L, i)); W_.append(X@f.mat(p).T@f.F[i].T)
        out = [W_[0]]; ends = []
        for i in range(1, 6):
            a, b = out[-1], W_[i]; b = b if np.linalg.norm(b[0, :3]-a[-1, :3]) <= np.linalg.norm(b[-1, :3]-a[-1, :3]) else b[::-1]
            if i == 1 and np.linalg.norm(a[0, :3]-b[0, :3]) < np.linalg.norm(a[-1, :3]-b[0, :3]): out[0] = a = a[::-1]
            d = np.linalg.norm(b[0, :3]-a[-1, :3]); m0, m1 = a[-1, :3]-a[-4, :3], b[3, :3]-b[0, :3]; m0, m1 = [m/max(np.linalg.norm(m), 1e-9)*d*1.1 for m in (m0, m1)]; u = np.linspace(0, 1, 40)[1:-1, None]; q = (2*u**3-3*u**2+1)*a[-1, :3]+(u**3-2*u**2+u)*m0+(-2*u**3+3*u**2)*b[0, :3]+(u**3-u**2)*m1; out += [np.c_[q, np.ones(len(q))], b]
        f.wire = np.vstack(out); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f.wire[:, :3], axis=0), axis=1))]; f.whole = d/d[-1]; n = np.cumsum([len(o) for o in out])-1; f.marks = [0.]+[float(f.whole[n[2*i]]) for i in range(6)]; return f.hg
    def overlay_division(f, t):
        f.lower(t); f.lines_(t); n = f'l-{f.id}'; f.sprite_(n); f.text(n, WX, 204+84, .95*(1-soft(t, f.tp-.05, .3)), tuple(PAPER)); f.wordmark(t); f.ending(t)
def motion_day(f, t): return 5.
def motion_story(f, t): return 60. if any(c < t < c+f.OPEN for c in f.cuts) else 6.
def motion_change(f, t): return 55. if f.sw[0] < t < sum(f.sw) else 6.
def motion_division(f, t): return 6+900/FPS*abs(f.along(t+.02)-f.along(t-.02))/.04
Short.motion = lambda f, t: globals()['motion_'+f.kind](f, t)
Short.overlay = lambda f, t: getattr(f, 'overlay_'+f.kind)(t) if hasattr(f, 'overlay_'+f.kind) else (f.lower(t), f.lines_(t), f.wordmark(t), f.ending(t))
_g = Short.grade; Short.grade = lambda f, t: dict(scrim=0., topscrim=0., vig=0., roll=0. if t < f.tp else .75*soft(t, f.tp, .5)) if f.kind == 'day' else _g(f, t)

def names(): return [f'day-{d["day"]:02d}' for d in PLAN['days']]+[f'story-{s["id"]}' for s in PLAN['stories']]+[f'change-{i+1}' for i in range(len(PLAN['before_after']))]+[f'division-{d["division"]}' for d in PLAN['divisions']]
def music(f, path):
    """The same phone-ring rhythm as the big film; key, tempo, tune and level change with the film."""
    from music import score, save
    bar = 240/f.beat; n = max(1, int(round(f.tp/bar))); lv = {'day': [1, 3], 'change': [1, 3], 'story': [1, 2, 3, 3, 3], 'division': [2, 3, 3]}[f.kind]; plan = [(i*bar, (i+1)*bar if i < n-1 else f.tp, lv[min(i, len(lv)-1)]) for i in range(n)]+[(f.T2, f.D-1.0, 3)]
    x = score(f.D, f.beat, seed=f.seed % 9973, plan=plan, ring_at=(0., f.D-1.15), root=[0, 2, -2, 3, -3][f.seed % 5], **f.fx); save(path, x)
if __name__ == '__main__':
    work, pics, what = sys.argv[1:4]; A = sys.argv[4:]; sc = float(os.environ.get('SCALE', 1)); Q = os.environ.get('Q', '22')
    if what == 'list': print(*names(), sep='\n'); sys.exit()
    if what == 'sheet':
        f = Short(work, pics, A[0], sc); f.load(); n = int(A[2]) if len(A) > 2 else 24; ts = [float(x) for x in A[3:]] or np.linspace(0, f.D-1/FPS, n); t0 = time.time(); sheet(f, A[1], ts, min(8, len(ts))); print(A[0], f'{(time.time()-t0)/len(ts):.2f} s a frame')
    if what == 'render':
        out = A[0]; os.makedirs(out, exist_ok=True); todo = names() if A[1:] == ['all'] else [n for a in A[1:] for n in names() if n == a or (a.endswith('*') and n.startswith(a[:-1]))]; tmp = f'{work}/out/shorts'; os.makedirs(tmp, exist_ok=True)
        for n in todo:
            o = f'{out}/{n}.mp4'
            if os.path.exists(o): continue
            t0 = time.time(); f = Short(work, pics, n, sc); f.load(); music(f, f'{tmp}/{n}.wav'); e = encoder(f'{tmp}/{n}.mp4', f.st.W, f.st.H, FPS, audio=f'{tmp}/{n}.wav', quality=int(Q), extra=['-t', str(f.D)])
            for i in range(round(f.D*FPS)):
                b = f.frame(i/FPS, later=True)
                if b: e.stdin.write(b)
            for b in f.st.rest(): e.stdin.write(b)
            e.stdin.close(); e.wait(); os.replace(f'{tmp}/{n}.mp4', o); f.st.c.release(); print(n, f'{time.time()-t0:.0f} s', flush=True)
