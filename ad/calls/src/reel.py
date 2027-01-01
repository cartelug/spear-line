"""The reel, 30 s: ten calls and the telephone itself. The world goes by; the logo and the number never move.
python reel.py look <type-dir> <out.jpg> t t ...     python reel.py film <type-dir> <out.mp4>     python reel.py sound <out.wav>"""
import sys, os, subprocess as sp, cv2, numpy as np, moderngl
HERE = os.path.dirname(os.path.abspath(__file__))
import scenes; from strokes import C, L, O, J, even, chain
FPS, BAR = 60, 2.1; ORDER = ['plot', 'car', 'gym', 'fish', 'wall', 'money', 'cargo', 'shelf', 'road', 'online', 'end']; DUR = 30.; AT = [i*BAR for i in range(len(ORDER))]+[DUR]; W = .15                 # W: half of the swipe from one place to the next
def telephone():
    """An old telephone on a table; the handset jumps."""
    hx, hy, a = 540, 440, np.radians(-7); tip = lambda q: np.c_[hx+(q[:, 0]-hx)*np.cos(a)-(q[:, 1]-hy)*np.sin(a), hy+(q[:, 0]-hx)*np.sin(a)+(q[:, 1]-hy)*np.cos(a)]
    hand = tip(J(C((302, 520), (284, 462), (322, 404), (430, 372), (540, 364), (650, 372), (758, 404), (796, 462), (778, 520)), L((778, 520), (668, 520), (668, 470), r=14), C((668, 470), (610, 440), (540, 432), (470, 440), (412, 470)), L((412, 470), (412, 520), (302, 520), r=14)))
    th = np.linspace(0, 2*np.pi*9.5, 1300); u = th/th[-1]; x0, y0 = hand[-1]; path = C((x0+30, y0+8), (236, 640), (190, 760), (262, 842), (356, 818)); i = (u*(len(path)-1)).astype(int); w = np.sin(np.pi*np.clip(u*1.06, 0, 1))**.4; cord = even(np.c_[path[i, 0]+22*np.cos(th)*w, path[i, 1]+20*np.sin(th)*w])
    return [C((146, 336), (114, 424), (130, 512)), C((198, 486), (186, 428), (208, 370)), hand, cord, L((356, 820), (340, 790), (430, 610), (456, 560), (624, 560), (650, 610), (740, 790), (724, 836), (356, 836), (356, 820), r=26), L((470, 558), (462, 520), (498, 536), (582, 536), (618, 520), (610, 558), r=10), O(540, 702, 84), *[O(540+56*np.cos(q), 702+56*np.sin(q), 11) for q in np.radians(np.arange(-60, 241, 37.5))], O(540, 702, 24),
      C((846, 330), (880, 388), (876, 452)), C((940, 492), (948, 410), (912, 336))]
END = dict(id=381, place=(1.3, -72, 0), start=[(-20, 250), (60, 262), (120, 300)], draw=telephone, amb=.085, lw=.95, lg=.24, zl=500., spk=1.3, t=(.10, 1.75), text=True, end=(1.03, 1.075), close=1.22, above=True)
def scene(n, g):
    from engine import Scene
    if n == 'end': scenes.SC['end'] = END
    elif not scenes.SC[n].get('fast'): scenes.SC[n] = dict(scenes.SC[n], t=(.08, 1.45), text=True, fast=True, above=True, close=1.08 if n == 'fish' else 1.26)
    s = Scene(n, g, 1.5); td = s.t_done; r = (td+.10, td+.34) if n != 'end' else tuple(td+.10+k+z for k in (0, 1.05*2, 2.1*2, 2.1*2+1.05*0) for z in (0, .40))[:6]; s.rings = lambda: r; return s
def sheet(d, n, i): a = cv2.imread(f'{d}/{n}-{i}.png', -1); return np.ascontiguousarray(a[..., [2, 1, 0, 3]])
lin = lambda x: min(max(x, 0.), 1.); eo = lambda x: 1-(1-lin(x))**4
class Reel:
    def __init__(s, d): from engine import Card; s.d, s.g, s.sc, s.tx = d, Card(1), {}, {}; q = [sheet(d, 'plot', i) for i in ('num', 'foot')]; s.fix = q; s.logo = sheet(d, 'wall', 'logo')
    def get(s, i):
        for k in [k for k in s.sc if k < i-1]:
            for t in [*s.sc[k].tx.values(), s.sc[k].em, *s.tx[k].values()]: t.release()
            del s.sc[k], s.tx[k]
        if i not in s.sc: n = ORDER[i]; s.sc[i] = scene(n, s.g); s.tx[i] = {k: s.g.tex(sheet(s.d, n, k), 'f1') for k in (('h0', 'h1', 'label')+(('sub',) if n == 'end' else ()))}
        return s.sc[i]
    def one(s, i, t):
        """Place i at its own time t, with its own headline."""
        sc = s.get(i); tx = s.tx[i]; end = ORDER[i] == 'end'; T0 = (.20, .33, .46) if not end else (1.95, 2.10, 2.9)
        def over(g, t):
            def put(k, alpha, dy=0., clip=(0., 1.)):
                if alpha < .004: return
                tx[k].use(0); g.c.enable(moderngl.BLEND); g.c.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA); g.set('txt', img=0, off=(0., dy/1920), alpha=alpha, wipe=2., hot=0., clipy=clip); g.va['txt'].render(moderngl.TRIANGLE_STRIP)
            g.out.use()
            for k, top, a in (('h0', 958, T0[0]), ('h1', 1076, T0[1])): e = eo((t-a)/.45); put(k, lin((t-a)/.05), (1-e)*140, ((top-6)/1920, (top+144)/1920))
            put('label', lin((t-T0[2])/.25))
            if end: e = eo((t-2.5)/.5); put('sub', lin((t-2.5)/.3), (1-e)*18)
        return sc.frame(t, overlay=over)
    def frame(s, t):
        i = min(int(np.searchsorted(AT, t, side='right'))-1, len(ORDER)-1); u = t-AT[i]
        j = i if u > AT[i+1]-AT[i]-W and i+1 < len(ORDER) else i-1 if u < W and i > 0 else None
        if j is None: a = s.one(i, u).copy()
        else:                                                                                                                  # the swipe: both places on one long strip, blurred by its own speed
            f = lambda z: (lambda x: x*x*x*(x*(6*x-15)+10))(lin(z)); z = (t-AT[j+1]+W)/(2*W); x = f(z)*1080; v = (f(z+.45/(FPS*2*W))-f(z-.45/(FPS*2*W)))*1080
            A = np.hstack([s.one(j, t-AT[j]), s.one(j+1, max(t-AT[j+1], 0.))]); k = int(v)|1; A = cv2.blur(A, (k, 1), borderType=cv2.BORDER_REPLICATE) if k > 2 else A; a = cv2.warpAffine(A, np.float32([[1, 0, -x], [0, 1, 0]]), (1080, 1920), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        q = a.astype(np.float32); te = t-AT[-2]; beat = .55*np.exp(-max((t % BAR), 0.)*5)*(t < AT[-2])+sum(.55*np.exp(-(te-r)*6)*(te > r) for r in (1.85, 2.25, 3.95, 4.35, 6.05, 6.45))
        for b, hot in ((s.logo, 0.), (s.fix[0], beat), (s.fix[1], 0.)):
            ys = s.box(b); c = b[ys].astype(np.float32); al = c[..., 3:]/255; rgb = c[..., :3]+(255-c[..., :3])*min(hot, .8); q[ys] = q[ys]*(1-al)+rgb*al
        return np.clip(q+.5, 0, 255).astype(np.uint8)
    def box(s, b):
        s.bx = getattr(s, 'bx', {})
        if id(b) not in s.bx: y = np.flatnonzero(b[..., 3].max(1)); s.bx[id(b)] = slice(int(y[0]), int(y[-1])+1)
        return s.bx[id(b)]
def sound(out):
    sys.path.insert(0, os.path.join(HERE, '../../january/src/film'))
    from music import SR, T, filt, Mix, kalimba, ring, noise, boom, verb, score, master, save, whoosh
    rng = np.random.default_rng(27); M = Mix(DUR); PENT = [0, 2, 4, 7, 9]; tones = [69, 76, 72, 81, 74, 79, 71, 83, 76, 78, 69]
    for i, n in enumerate(ORDER):
        q = END if n == 'end' else dict(scenes.SC[n], t=(.08, 1.45)); P, v, Ts, st = chain(q['draw'](), q.get('start'), q['t'], seed=q['id']); td = float(Ts[-1]); a = AT[i]; last = -1; m = len(st)
        h = filt(noise(rng, td), 'bandpass', [3200, 9500])*.05; e = np.minimum(1, np.arange(len(h))/2000); h = h*e*e[::-1]; pan = np.interp(np.arange(len(h))/SR, Ts, P[:, 0]/1080*1.5-.75); M.add('spk', a, np.stack([h*np.cos((pan+1)*np.pi/4), h*np.sin((pan+1)*np.pi/4)], 1), 1.3)
        for k, s in enumerate(st):
            if s-last < .085: continue
            last = s; z = int(round(k/max(m-1, 1)*7)); M.add('kal', a+s, kalimba(69+12*(z//5)+PENT[z % 5], 1.), .24, float(np.clip(np.interp(s, Ts, P[:, 0])/1080*1.4-.7, -.8, .8)))
        for r in ((td+.10, td+.34) if n != 'end' else tuple(td+.10+x+y for x in (0, 2.1, 4.2) for y in (0, .40))): M.add('ring', a+r, ring(.20 if n != 'end' else .30, tones[i]+19, tones[i]+23), .46 if n != 'end' else .60, .05)
        if i: M.add('whoosh', a-.34, whoosh(rng, .6, .55), .34)
        if n in ('plot', 'end'): M.add('hit', a+(td if n == 'end' else .02), boom(rng), .42 if n == 'end' else .25)
    bed = score(DUR, bpm=240/BAR, seed=5, plan=[(0, BAR-.001, 1), (BAR-.001, 5*BAR-.001, 2), (5*BAR-.001, 9*BAR-.001, 3), (9*BAR-.001, 10*BAR-.001, 2), (10*BAR-.001, 11*BAR-.3, 4), (11*BAR-.3, DUR+1, 3)], ring_at=(), risers=(), target=-17.)
    n = M.n; B = lambda k: M.b.get(k, np.zeros((n, 2), np.float32)); wet = verb(B('kal')*.7+B('ring')*.45+B('hit')*.3, rng, d=1.8); x = filt(bed[:n]*.88+(B('kal')+B('ring')+B('hit')+B('spk')*.5+B('whoosh')+wet*.5)*.60, 'highpass', 30); f = int(1.1*SR); x[-f:] *= (np.linspace(1, 0, f)**1.4)[:, None]; save(out, master(x, -14.))
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'sound': sound(sys.argv[2]); sys.exit()
    R = Reel(sys.argv[2]); out = sys.argv[3]
    if m == 'look':
        r = [cv2.resize(R.frame(float(t))[..., ::-1], (405, 720), interpolation=cv2.INTER_AREA) for t in sys.argv[4:]]; n = 6; r += [r[0]*0]*(-len(r) % n); cv2.imwrite(out, np.vstack([np.hstack(r[i:i+n]) for i in range(0, len(r), n)]), [1, 90])
    else:
        p = sp.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-g', '120', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '3', out], stdin=sp.PIPE)
        for i in range(int(DUR*FPS)): p.stdin.write(R.frame((i+.5)/FPS).tobytes())
        p.stdin.close(); p.wait(); print('reel', i+1)
