"""The films: python film.py <type-dir> <out-dir> name ...      1080 x 1920, 60 pictures a second, 9 s, no sound (sound.py adds it)
python film.py look <type-dir> <out.jpg> name t t t ...        a strip of moments"""
import sys, os, json, subprocess as sp, cv2, numpy as np, moderngl
from engine import Card, Scene, DUR
FPS = 60; eo = lambda x: 1-(1-min(max(x, 0.), 1.))**4; lin = lambda x: min(max(x, 0.), 1.)
IDS = ('logo', 'h0', 'h1', 'sub', 'num', 'label', 'foot')
def times(td): return dict(h0=td+.10, h1=td+.26, sub=td+1.05, num=td+1.45, label=td+2.15, foot=td+2.35)
def overlay(g, d, name, td):
    tx = {}
    for i in IDS: a = cv2.imread(f'{d}/{name}-{i}.png', -1).astype(np.float32)/255; a = np.dstack([a[..., 2::-1]*a[..., 3:], a[..., 3:]]); tx[i] = g.tex(np.round(a*255), 'f1')
    T = times(td)
    def put(i, alpha=1., dy=0., wipe=2., hot=0., clip=(0., 1.)):
        if alpha < .004: return
        tx[i].use(0); g.c.enable(moderngl.BLEND); g.c.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA); g.set('txt', img=0, off=(0., dy/1920), alpha=alpha, wipe=wipe, hot=hot, clipy=clip); g.va['txt'].render(moderngl.TRIANGLE_STRIP)
    def draw(g, t):
        g.out.use(); put('logo')
        for k, top in (('h0', 958), ('h1', 1076)): e = eo((t-T[k])/.55); put(k, lin((t-T[k])/.06), (1-e)*140, clip=((top-6)/1920, (top+144)/1920))
        e = eo((t-T['sub'])/.6); put('sub', lin((t-T['sub'])/.35), (1-e)*18)
        u = lin((t-T['num'])/.75); u = u*u*(3-2*u); put('num', 1. if t > T['num'] else 0., wipe=.07+.80*u if u < 1 else 2., hot=.0 if u < 1 else .35*np.exp(-(t-T['num']-.75)*6))
        for k in ('label', 'foot'): put(k, lin((t-T[k])/.45))
    return draw
if __name__ == '__main__':
    if sys.argv[1] == 'look':
        d, out, name, *ts = sys.argv[2:]; g = Card(1); s = Scene(name, g, 1.5); ov = overlay(g, d, name, s.t_done); r = [cv2.resize(s.frame(float(t), overlay=ov)[..., ::-1], (540, 960), interpolation=cv2.INTER_AREA) for t in ts]; n = 5; r += [np.zeros_like(r[0])]*(-len(r) % n); cv2.imwrite(out, np.vstack([np.hstack(r[i:i+n]) for i in range(0, len(r), n)]), [1, 90]); sys.exit()
    d, out, *names = sys.argv[1:]; os.makedirs(out, exist_ok=True); g = Card(1)
    for name in names:
        s = Scene(name, g, 1.5); ov = overlay(g, d, name, s.t_done); N = int(DUR*FPS); x = np.interp(s.starts, s.T, s.P[:, 0])/1080
        json.dump(dict(dur=DUR, id=s.sc['id'], starts=s.starts, pan=[round(float(v), 3) for v in x], t0=float(s.T[0]), td=s.t_done, rings=s.rings(), type=times(s.t_done), path=[[round(float(s.T[i]), 3), round(float(s.P[i, 0]/1080), 3)] for i in range(0, len(s.T), 120)]), open(f'{out}/{name}.json', 'w'))
        p = sp.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-maxrate', '12M', '-bufsize', '12M', '-g', '120', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '3', f'{out}/{name}.mp4'], stdin=sp.PIPE)
        for i in range(N): p.stdin.write(s.frame((i+.5)/FPS, overlay=ov).tobytes())
        p.stdin.close(); p.wait(); print(name, N, flush=True)
