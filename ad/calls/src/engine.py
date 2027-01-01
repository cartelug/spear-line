"""The engine of the "is calling" campaign. A photo taken by day becomes night; a line of light is drawn in it, stroke by stroke, and lights what stands near it.
Every frame is a pure function of time: Scene(name, S).frame(t). S is how many dots are drawn for each one shown; the picture is then made 1080 x 1920."""
import sys, os, cv2, numpy as np, moderngl
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../new-year/src'))
from gfx import SRC as OLD, QUAD, HASH
from strokes import chain
PIC, WORK = os.environ['PIC'], os.environ['WORK']; W0, H0 = 1080, 1920; ASP = W0/H0; F = np.float32; DUR = 9.
lin = lambda a: np.power(np.clip(a, 0, 1), F(2.2)); sm = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); col = lambda *c: np.array(c[::-1], F)
V = "#version 330\nin vec2 uv; out vec2 t; void main(){ t=uv; gl_Position=vec4(uv*2.-1.,0.,1.); }"
CAM = """uniform vec4 cam; /* zoom, dolly, sway x, sway y */ uniform float d0; uniform vec2 ctr; vec2 unz(vec2 s){ return (s-.5)/cam.x+ctr; } vec2 par(vec2 p,float d){ float k=d-d0; return p-cam.zw*k-(p-.5)*cam.y*k; }\n"""
LINE = "#version 330\n"+HASH+CAM+"""in vec2 t; out vec4 o; uniform sampler2D cov, tim, occ, dep; uniform float tl, tm, dl, ring, useocc, only, fl; uniform vec2 jit;
vec3 lay(vec2 k,float T){ float age=tl-T; if(T>90.||age<0.||max(k.r,k.g)<.002) return vec3(0.); float hot=1.+1.5*exp(-age*4.)+ring*.55; hot*=1.+fl*(ns(vec2(T*23.,tm*9.))-.5); vec3 g=vec3(1.,.47,.115)*k.g*hot; return only>.5? g : g*.95+vec3(1.,.80,.48)*4.2*k.r*hot; }   // strokes and the ways between them each keep their own time, so that nothing shows before it is drawn
void main(){ vec2 s=vec2(t.x,1.-t.y); vec2 p0=unz(s), p=par(p0,dl)+jit; vec4 k=texture(cov,p); vec2 T=texture(tim,p).rg; float a=1.; if(useocc>.5) a=1.-smoothstep(.25,.75,texture(occ,par(p0,texture(dep,p0).r)).r); o=vec4((lay(k.rg,T.x)+lay(k.ba,T.y))*a,1.); }"""
COMP = "#version 330\n"+HASH+CAM+"""in vec2 t; out vec4 o; uniform sampler2D base, alb, emap, dep, lin, blo; uniform float dl, tm, seed, expo, bloom, asp, black; uniform vec4 refl; /* water line, strength, stretch, ripple */ uniform vec4 fade; /* from, to, amount, top */ uniform float pb, text, sd; /* where the photo ends; how much of the type is there */
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
vec2 scr(vec2 p){ float k=dl-d0; vec2 q=(p+cam.zw*k-.5*cam.y*k)/(1.-cam.y*k); return (q-ctr)*cam.x+.5; }
void main(){ vec2 s=vec2(t.x,1.-t.y), p0=unz(s); float d=texture(dep,p0).r; vec2 p=par(p0,d); vec4 B=texture(base,p); vec3 A=texture(alb,p).rgb; vec3 E=texture(emap,p).rgb; float al=dot(A,vec3(.2126,.7152,.0722)); vec3 c=B.rgb+mix(vec3(al),A,.84)*E;
  c+=texture(lin,t).rgb+texture(blo,t).rgb*bloom;
  if(refl.y>0.&&p.y>refl.x){ float y=p.y-refl.x; float q=.05/(y+.012); float w1=ns(vec2(p.x*asp*q*34.,q*60.+tm*.9))-.5, w2=ns(vec2(p.x*asp*q*80.+9.,q*140.-tm*1.3))-.5; vec3 r=vec3(0.); float sum=0.; float j=h2(gl_FragCoord.xy+floor(tm*60.)*3.1)-.5;
    for(int i=0;i<9;i++){ float e=(float(i)-4.+j)/4.; float g=exp(-e*e*1.7); vec2 m=vec2(p.x+(w1*.7+w2*.4)*refl.w*(.25+2.2*y), refl.x-y*refl.z+(w1+w2*.6)*refl.w*2.2*(.15+y*2.)+e*(.004+.10*y)); vec2 u=scr(m); u.y=1.-u.y; if(u.y<.999&&u.y>0.) r+=(texture(lin,u).rgb*.8+texture(blo,u).rgb*bloom*1.3)*g; sum+=g; } c+=r/sum*refl.y*B.a*(1.-.45*smoothstep(0.,.30,y)); }
  float fy=smoothstep(fade.x,fade.y,s.y); vec3 deep=vec3(.0008,.0070,.0155); c=mix(c,deep,smoothstep(pb-.12,pb-.012,p.y)); c=mix(c,deep,fy*fade.z*text); c=mix(c,deep,smoothstep(fade.y+.03,fade.y+.16,s.y)*text); c=mix(c,deep,fade.w*(1.-smoothstep(.04,.20,s.y)));
  if(s.y>.765&&text>0.){ vec3 k=vec3(0.); for(int i=0;i<52;i++){ float q=float(i)*3.7+sd; float fy2=fract(h1(q+2.)+tm*.010*(.4+h1(q+3.))); vec2 b=vec2(h1(q+1.)+.010*sin(tm*(.5+h1(q+5.))+q), .765+.24*fy2); float r=mix(.0010,.0040,pow(h1(q),3.)), e=length((s-b)*vec2(1.,1./asp)); float br=mix(.10,1.6,pow(h1(q+4.),2.))*(.68+.32*sin(tm*(1.2+2.*h1(q+6.))+q*5.))*smoothstep(0.,.25,fy2)*(1.-smoothstep(.9,1.,fy2)); k+=(vec3(1.,.66,.28)*smoothstep(r,r*.25,e)+vec3(1.,.42,.09)*(.20*exp(-e*e/(r*r*14.))+.045*exp(-e*e/(r*r*130.))))*br; } c+=k*text; }   // embers that fell from the line
  c*=expo; float mx=max(c.r,max(c.g,c.b))+1e-6; vec3 keep=c/mx*aces(vec3(mx*.82)).x, each=aces(c*.82); float u=smoothstep(.7,5.,mx); c=keep*(.62-.45*u)+each*(.38+.45*u); c=pow(clamp(c,0.,1.),vec3(1./2.2));
  float l=dot(c,vec3(.2126,.7152,.0722)); c=vec3(l)+(c-vec3(l))*1.07; c+=clamp(1.-l/.30,0.,1.)*vec3(-.006,.004,.013); c*=1.-.20*smoothstep(.55,1.15,length((s-vec2(.5,.45))*vec2(1.25,1.05)));
  c+=(h2(gl_FragCoord.xy*.91+seed)+h2(gl_FragCoord.yx*1.13+seed*2.)-1.)*.020*(1.-.5*l); o=vec4(c*(1.-black),1.); }"""
TXT = ("#version 330\nin vec2 uv; uniform vec2 off; out vec2 t; out vec2 s; void main(){ t=uv; vec2 p=uv+off; s=p; gl_Position=vec4(p.x*2.-1.,1.-p.y*2.,0.,1.); }", """#version 330
in vec2 t; in vec2 s; out vec4 o; uniform sampler2D img; uniform float alpha, wipe, hot; uniform vec2 clipy; void main(){ vec4 c=texture(img,t); if(s.y<clipy.x||s.y>clipy.y) discard; float a=c.a*alpha; vec3 k=c.rgb/max(c.a,1e-4); if(wipe<1.5){ float e=wipe-t.x; a*=smoothstep(-.004,.004,e); k=mix(k,vec3(1.,.97,.88),exp(-max(e,0.)*14.)*.9); } o=vec4(mix(k,vec3(1.),hot),a); }""")

class Card:
    """The graphics card; one for all scenes."""
    def __init__(s, S):
        c = s.c = moderngl.create_standalone_context(); s.S, s.W, s.H = S, int(W0*S), int(H0*S); s.pr = {k: c.program(vertex_shader=v, fragment_shader=f) for k, (v, f) in dict(line=(V, LINE), comp=(V, COMP), txt=TXT, down=OLD['down'], up=OLD['up'], par=OLD['par'], glow=OLD['glow']).items()}
        q = s.q = c.buffer(np.float32([0, 0, 1, 0, 0, 1, 1, 1]).tobytes()); s.va = {k: c.vertex_array(s.pr[k], [(q, '2f', 'uv')]) for k in s.pr if k != 'par'}; fb = lambda w, h: c.framebuffer([c.texture((w, h), 4, dtype='f2')]); s.L = fb(s.W, s.H); s.G = fb(s.W//2, s.H//2); s.out = c.framebuffer([c.texture((s.W, s.H), 4)]); s.mip = []; w, h = s.W//2, s.H//2
        for _ in range(int(round(6+np.log2(S)))): w, h = max(w//2, 4), max(h//2, 4); s.mip.append(fb(w, h))
        for f in [s.L, s.G, *s.mip]: x = f.color_attachments[0]; x.repeat_x = x.repeat_y = False; x.filter = (moderngl.LINEAR, moderngl.LINEAR)
        s.N = 30000; s.pb = c.buffer(reserve=s.N*56, dynamic=True); s.va['par'] = c.vertex_array(s.pr['par'], [(q, '2f', 'uv'), (s.pb, '3f 3f 4f 4f /i', 'p0', 'v0', 'k', 'q')])
    def set(s, p, **k):
        for a, v in k.items():
            if a in s.pr[p]:
                if isinstance(v, np.ndarray): s.pr[p][a].write(v.T.astype('f4').tobytes())
                else: s.pr[p][a].value = v
    def tex(s, a, dt='f2', near=False):
        a = np.ascontiguousarray(a if a.ndim == 3 else a[..., None]); t = s.c.texture((a.shape[1], a.shape[0]), a.shape[2], a.astype({'f1': 'u1', 'f2': 'f2', 'f4': 'f4'}[dt]).tobytes(), alignment=1, dtype=dt); t.repeat_x = t.repeat_y = False; t.filter = (moderngl.NEAREST,)*2 if near else (moderngl.LINEAR,)*2; return t
    def quad(s, p, fbo, add=False, **k):
        fbo.use(); (s.c.enable if add else s.c.disable)(moderngl.BLEND); s.c.blend_func = (moderngl.ONE, moderngl.ONE); s.set(p, **k); s.va[p].render(moderngl.TRIANGLE_STRIP)

class Scene:
    def __init__(s, name, card, S=None):
        from scenes import SC; s.sc, s.g, s.S = sc, g, S = SC[name], card, S or card.S; s.name = name; W, H = int(W0*S), int(H0*S); k, ox, oy = sc['place']
        nat = cv2.imread(f"{PIC}/SL-{sc['id']:03d}.png"); nw = nat.shape[1]; s.pb = (oy+k*nat.shape[0])/H0; nat = nat[:, ::-1] if sc.get('flip') else nat
        def put(a, border=cv2.BORDER_REPLICATE):
            f = k*S*nw/a.shape[1]; a = cv2.resize(a, None, fx=f, fy=f, interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_CUBIC); return cv2.warpAffine(a, np.float32([[1, 0, ox*S], [0, 1, oy*S]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=border)
        fl = lambda a: a[:, ::-1] if sc.get('flip') else a; a = put(nat).astype(F)/255; u = f"{WORK}/up/SL-{sc['id']:03d}.png"
        if S*k > 1.3 and os.path.exists(u): e = sc.get('up', .34); a = a*(1-e)+put(fl(cv2.imread(u))).astype(F)/255*e
        a = np.clip(a, 0, 1); d = put(fl(cv2.imread(f"{WORK}/depth/SL-{sc['id']:03d}.png", -1))).astype(F)/65535; d = cv2.GaussianBlur(d, (0, 0), 1.5*S); Y, X = np.mgrid[0:H, 0:W].astype(F)/F(S); s.d = d
        A = lin(a); lum = A@col(.2126, .7152, .0722); A = lum[..., None]+(A-lum[..., None])*sc.get('sat', 1.05); A = np.clip(A, 0, 1)/(1+1.1*np.clip(lum-.35, 0, 1))[..., None]
        # ---- night
        k3 = 3*S; gy = cv2.Sobel(cv2.GaussianBlur(d, (0, 0), k3), cv2.CV_32F, 0, 1, ksize=3)/8*S; gx = cv2.Sobel(cv2.GaussianBlur(d, (0, 0), k3), cv2.CV_32F, 1, 0, ksize=3)/8*S; DZ = sc.get('dz', 420.); nx, ny = -gx*DZ, -gy*DZ; q = 1/(1+(np.hypot(nx, ny)/.9)**2); nx, ny = nx*q, ny*q; nz = 1/np.sqrt(nx*nx+ny*ny+1); nx, ny = nx*nz, ny*nz
        amb = sc.get('amb', .10); base = A*col(.36, .54, .86)*amb*(.72+.5*np.clip(-ny, 0, 1))[..., None]
        if sc.get('night'): base = lin(a)*col(1., .96, .92)*sc['night']
        mt = put(fl(cv2.imread(f"{WORK}/matte/SL-{sc['id']:03d}.png", 0)), cv2.BORDER_CONSTANT).astype(F)/255 if sc.get('occ') else None
        if sc.get('fill'): base = base+A*col(1., .80, .60)*sc['fill']*(mt*np.clip(nx*.55-ny*.35+nz*.75, 0, None)*sm(900, 560, Y))[..., None]          # a little lamp for the face
        if 'sky' in sc:
            lo, hi, lim, hz = sc['sky']; m = sm(lo, hi, a[..., 0])*(Y < lim+6*0); m = cv2.GaussianBlur(m, (0, 0), .6*S); m *= sm(lim+1, lim-3, Y); v = np.clip(Y/hz, 0, 1.15); sk = col(.0032, .0125, .0300)*np.clip(1-v[..., None], 0, 1)**1.3+col(.0085, .0400, .0850)*(4*v*(1-v)).clip(0, 1)[..., None]*.55+col(.060, .098, .150)*(v**3.2)[..., None]*sc.get('dusk', 1.); sk = sk+col(.30, .115, .035)*sc.get('warm', .35)*np.exp(-np.clip(hz-Y, 0, None)/95)[..., None]
            cl = cv2.GaussianBlur(lum, (0, 0), 1.2*S); cl = cl/(cv2.GaussianBlur(cv2.resize(cl, (W//8, H//8), interpolation=cv2.INTER_AREA), (0, 0), 26*S).mean()+1e-3); sk = sk*np.clip(.35+.65*np.clip(cl, .4, 2.)**sc.get('cloud', 1.6), .3, 2.)[..., None]
            r = np.random.default_rng(sc['id']); st = np.zeros((H, W), F); n = sc.get('stars', 260)
            for x, y, b in zip(r.uniform(0, W0, n), r.uniform(0, hz*.9, n), r.random(n)**4): cv2.circle(st, (int(x*S*16), int(y*S*16)), int((.55+.9*b)*S*16), float((.10+.9*b)*(1-y/hz)), -1, cv2.LINE_AA, 4)
            sk = sk+st[..., None]*col(.75, .88, 1.)*.55; base = base*(1-m[..., None])+sk*m[..., None]; A = A*(1-.93*m[..., None]); hz_ = np.exp(-d*9)*(1-m); base = base+hz_[..., None]*col(.020, .036, .060)*sc.get('haze', .5)
        for x0, y0, x1, y1, lo, gain, c in sc.get('glow', ()):
            y1 = y1(X) if callable(y1) else y1                                                                     # windows and lamps that are in the photo
            m = sm(x0-6, x0+6, X)*sm(x1+6, x1-6, X)*sm(y0-6, y0+6, Y)*sm(y1+6, y1-6, Y)*sm(lo, min(lo+.25, 1.), a.max(2))*(1 if mt is None else 1-sm(.3, .8, mt)); base = base*(1-.9*m[..., None])+(lin(a)*m[..., None])*col(*c)*gain; A = A*(1-.95*m[..., None])
        if sc.get('dark'): q = cv2.GaussianBlur(np.clip(sc['dark'](X, Y), 0, 1).astype(F), (0, 0), 2*S)[..., None]; base, A = base*q, A*q
        wet = np.ones((H, W), F)
        if sc.get('wet'): wet = np.clip(sc['wet'](a, lum, X, Y), 0, 1).astype(F); wet = cv2.GaussianBlur(wet, (0, 0), 2*S)
        # ---- the line
        s.P, s.v, s.T, s.starts = chain(sc['draw'](), sc.get('start'), sc.get('t', (.35, 4.0)), seed=sc['id']); s.t_done = float(s.T[-1]); lw = sc.get('lw', 1.)
        core, halo, tim = [[np.full((H, W), z, y) for _ in '12'] for z, y in ((0, np.uint8), (0, np.uint8), (99., F))]; q = np.round(s.P*S*16).astype(int); j = range(0, len(q)-1)
        for i in j:
            p0, p1, v = tuple(map(int, q[i])), tuple(map(int, q[i+1])), float(s.v[i]); w = int(v < .5); cv2.line(core[w], p0, p1, int(30+225*v), max(1, int(round((1.5+3.7*v)*lw*S))), cv2.LINE_AA, 4); cv2.line(halo[w], p0, p1, int(15+240*v), max(1, int(round((3+9*v)*lw*S))), cv2.LINE_AA, 4)
        for i in reversed(j): cv2.line(tim[int(s.v[i] < .5)], tuple(map(int, q[i]//16)), tuple(map(int, q[i+1]//16)), float(s.T[i]), int(round((16+14*s.v[i])*lw*S)))
        cov = np.dstack([cv2.GaussianBlur(z, (0, 0), b*S) for w in (0, 1) for z, b in ((core[w], .7), (halo[w], 3.2))]); tim = np.dstack(tim)
        # ---- what the line lights: one lamp for each bit of it
        e = (360, 640); f = lambda z: cv2.resize(z, e, interpolation=cv2.INTER_AREA); NX, NY, NZ, D = f(nx), f(ny), f(nz), f(d)*sc.get('zl', 260.); EY, EX = np.mgrid[0:e[1], 0:e[0]].astype(F)*3+1.5; wgt = np.cumsum(s.v**1.5); K = 26; idx = np.searchsorted(wgt, (np.arange(K)+.5)/K*wgt[-1]); edge = np.searchsorted(wgt, np.arange(K+1)/K*wgt[-1]).clip(0, len(s.P)-1)
        s.Ek, s.t0, s.t1 = np.zeros((K, e[1], e[0]), F), s.T[edge[:-1]], s.T[edge[1:]]; r = sc.get('lr', 190.); lift = sc.get('lift', 70.); total = (wgt[-1]*1.2)/3800
        for i, j_ in enumerate(idx):
            x, y = s.P[j_]; dz = D[int(np.clip(y/3, 0, 639)), int(np.clip(x/3, 0, 359))] if 'plane' not in sc else sc['plane']*sc.get('zl', 260.); qx, qy, qz = x-EX, y-EY, dz+lift-D; t2 = qx*qx+qy*qy+qz*qz; n = 1/np.sqrt(t2+1); s.Ek[i] = np.clip((NX*qx+NY*qy+NZ*qz)*n+.25, 0, None)/1.25*(r*r/(t2+r*r))**1.35
        s.Ek *= sc.get('lg', .46)*1.5*(total/1.5)**.22*34/K; s.bloom = sc.get('bloom', .34)*min(1.05, (6500/(len(s.P)*1.2))**.55); s.lc = np.array([1., .54, .215], F)
        # ---- sparks: thrown by the tip as it writes, and by the line for as long as it burns
        rg = np.random.default_rng(sc['id']+5); hot = s.v**1.5+.012; Lb = hot.sum()*1.2; tr = s.T[-1]-s.T[0]; n1 = int(3000*tr); n2 = int(sc.get('spk', 1.5)*Lb/.26*(DUR+1)); i1 = np.sort(rg.choice(len(s.P), n1, p=np.gradient(s.T).clip(1e-6)/np.gradient(s.T).clip(1e-6).sum())); i2 = rg.choice(len(s.P), n2, p=hot/hot.sum()); b2 = rg.uniform(0, DUR+1, n2); ok = b2 > s.T[i2]; i2, b2 = i2[ok], b2[ok]; n2 = len(i2); I = np.r_[i1, i2]; n = len(I); th = rg.uniform(0, 2*np.pi, n)
        far = np.r_[rg.random(n1) < .45, rg.random(n2) < .10]; sp = np.where(far, rg.gamma(3., .110, n), rg.gamma(2., .046, n)); p = s.P[I]+rg.normal(size=(n, 2))*1.2; B = np.zeros((n, 14), 'f4'); B[:, 0] = (p[:, 0]/W0-.5)*ASP; B[:, 1] = p[:, 1]/H0-.5; B[:, 3] = np.cos(th)*sp; B[:, 4] = np.sin(th)*sp-.02; B[:, 6] = np.r_[s.T[i1], b2]; B[:, 7] = np.where(far, rg.uniform(.22, .60, n), rg.uniform(.14, .40, n)); B[:, 8] = np.where(far, rg.uniform(.00035, .0008, n), rg.uniform(.00024, .00046, n))*lw**.5; B[:, 9] = rg.random(n); B[:, 10] = .55; B[:, 11] = 2.4; B[:, 13] = np.exp(rg.uniform(np.log(1.2), np.log(9.), n))
        for (cx, cy, rx, ry) in sc.get('keep', ()): B[((p[:, 0]-cx)/rx)**2+((p[:, 1]-cy)/ry)**2 < 1, 13] = 0                       # no sparks in a face
        s.B = B[np.argsort(B[:, 6])]; s.pd = float(sc['plane'] if 'plane' in sc else np.median(d[np.clip(s.P[:, 1]*S, 0, H-1).astype(int), np.clip(s.P[:, 0]*S, 0, W-1).astype(int)])); s.d0 = s.pd
        rgb = lambda z: z[..., ::-1]; s.tx = dict(base=g.tex(np.dstack([rgb(base), wet])), alb=g.tex(rgb(A)), dep=g.tex(s.near(d, S)), cov=g.tex(cov, 'f1'), tim=g.tex(tim, 'f4', True)); s.em = g.tex(np.zeros((e[1], e[0], 3), F))
        if mt is not None: s.tx['occ'] = g.tex(mt*(Y < sc.get('occy', 1e9))*255, 'f1')
    def near(s, d, S):
        """What stands in front carries a rim of what is behind it, so that an edge never shows twice when the camera moves."""
        h, w = d.shape; q = cv2.resize(d, (540, 960), interpolation=cv2.INTER_AREA); q = cv2.dilate(q, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))); return cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.6), (w, h), interpolation=cv2.INTER_LINEAR)
    def ring(s, t):
        """The drawing rings like a phone: two short pulls, a rest, two again."""
        z = 0.
        for a in s.rings(): u = t-a; z = max(z, float(sm(0, .03, u)*sm(.30, .22, u)))
        return z
    def camera(s, t):
        """Close on the phone, after the spark, then back to where everything fits."""
        if not hasattr(s, 'cx'):
            from scipy.ndimage import gaussian_filter1d as G
            q = np.arange(-60, int(DUR*60)+120)/60; vx, vy = s.sc.get('view', (.5, .5)); z0, z1 = s.sc.get('end', (1.045, 1.075)); mid = (s.P[s.v > .5].min(0)+s.P[s.v > .5].max(0))/2; x, y = np.interp(q, s.T, s.P[:, 0]), np.interp(q, s.T, s.P[:, 1]); a = s.sc.get('chase', .46); a = a+(.95-a)*(1-sm(s.T[0]+.1, s.T[0]+1.1, q)); k = sm(s.t_done-1.05, s.t_done+.35, q); z = np.exp(np.log(s.sc.get('close', 1.62))*(1-.16*sm(0, s.t_done-.8, q))*(1-k)+np.log(z0+(z1-z0)*sm(s.t_done, DUR, q))*k); z = G(z, 8)
            cx, cy = G(mid[0]+(x-mid[0])*a, 26)/W0*(1-k)+vx*k, G(mid[1]+(y-mid[1])*a, 26)/H0*(1-k)+vy*k; h = .5/z; cy = np.maximum(cy, s.P[s.v > .5][:, 1].max()/H0+.016) if s.sc.get('above') else cy; e = np.minimum(.016, (.5-h)*.9); s.cx, s.cy, s.cz, s.cq = np.clip(cx, h+e, 1-h-e), np.clip(cy, h+e*.6, 1-h), z, q
        return tuple(float(np.interp(t, s.cq, v)) for v in (s.cx, s.cy, s.cz))
    def rings(s): a = s.t_done+.12; return (a, a+.40, a+1.75, a+2.15)
    def frame(s, t, still=False, overlay=None):
        g, c, sc, S = s.g, s.g.c, s.sc, s.S; rg = 0. if still else s.ring(t); tl = 1e3 if still else t; u = t/DUR; cx, cy, z = (*sc.get('view', (.5, .5)), 1.) if still else s.camera(t); cam = (z, 0., 0., 0.) if still else (z, (.11*float(sm(0, 1, u))-.055)*(px := sc.get('px', 1.)), .024*np.cos(u*3.0)*px, .005*np.sin(u*2.)*px); jit = (rg*.0022*np.sin(t*138.), rg*.0006*np.sin(t*97.)); C = dict(cam=cam, d0=s.d0, dl=s.pd, ctr=(cx, cy))
        w = np.clip((t-s.t0)/np.maximum(s.t1-s.t0, 1e-3), 0, 1)*(1+1.6*np.exp(-np.clip(t-s.t1, 0, 9)*3.)) if not still else np.ones(len(s.t0)); w = w*(1+.10*np.sin(t*31+np.arange(len(w))*2.1)*(not still)+.45*rg); E = np.tensordot(w.astype(F), s.Ek, 1); s.em.write((E[..., None]*s.lc).astype(np.float16).tobytes())
        for i, k in enumerate(('cov', 'tim', 'occ', 'dep')): (s.tx[k] if k in s.tx else s.tx['dep']).use(i)
        L = dict(cov=0, tim=1, occ=2, dep=3, tl=tl, tm=t, ring=rg, useocc=float('occ' in s.tx), jit=jit, fl=0. if still else .5, **C)
        for fbo, only in ((g.L, 0.), (g.G, 1.)): fbo.use(); fbo.clear(0, 0, 0, 0); g.quad('line', fbo, only=only, **L)
        a = cam[1]*(s.pd-s.d0); M = np.array([[2*z/ASP, 0, 0, 2*z*(.5-cx)], [0, -2*z, 0, -2*z*(.5-cy)], [0, 0, 0, 0], [0, 0, 0, 1.]]); ts = 7.5 if still else t; i0, i1 = np.searchsorted(s.B[:, 6], (ts-.62, ts)); n = min(i1-i0, g.N)
        if n > 0:
            g.pb.write(s.B[i1-n:i1].tobytes())
            for fbo, br in ((g.L, 1.), (g.G, .8)): fbo.use(); c.enable(moderngl.BLEND); c.blend_func = (moderngl.ONE, moderngl.ONE); g.set('par', M=M, M0=M, tm=ts, asp=ASP, streak=.024, scl=1.15*z**.5, jit=(0., 0.), shift=0.); g.va['par'].render(moderngl.TRIANGLE_STRIP, vertices=4, instances=n)
        if not still and s.T[0] < t < s.t_done+.05:
            i = min(np.searchsorted(s.T, t), len(s.P)-1); x, y = s.P[i]; b = .9+.35*np.sin(t*71); c.enable(moderngl.BLEND); c.blend_func = (moderngl.ONE, moderngl.ONE); g.L.use(); g.set('glow', M=M, pos=((x/W0-.5)*ASP, y/H0-.5, 0.), rad=.030*z**.5, asp=ASP, col=(3.*b, 2.0*b, 1.0*b), rays=1.1, seed=float(int(t*24)), jit=(0., 0.), shift=0.); g.va['glow'].render(moderngl.TRIANGLE_STRIP)
        src = g.G.color_attachments[0]
        for f in g.mip: src.use(0); g.quad('down', f, img=0, px=(1./src.width, 1./src.height), first=0., k=1.); src = f.color_attachments[0]
        for i in range(len(g.mip)-1, 0, -1): x = g.mip[i].color_attachments[0]; x.use(0); g.quad('up', g.mip[i-1], True, img=0, px=(1./x.width, 1./x.height), k=.84)
        for i, q in enumerate((s.tx['base'], s.tx['alb'], s.em, s.tx['dep'], g.L.color_attachments[0], g.mip[0].color_attachments[0])): q.use(i)
        f = sc.get('fade', (.45, .575, .94, 0.)); g.quad('comp', g.out, base=0, alb=1, emap=2, dep=3, lin=4, blo=5, tm=t, seed=float(int(t*60) % 97)+.5, expo=sc.get('expo', 1.3), bloom=s.bloom, asp=ASP, black=0., refl=sc.get('refl', (0., 0., 0., 0.)), fade=f, pb=s.pb, sd=float(sc['id']), text=1. if still or sc.get('text') else float(sm(s.t_done-.75, s.t_done+.25, t)), **C)
        if overlay: overlay(g, t)
        return np.frombuffer(g.out.read(components=3), np.uint8).reshape(g.H, g.W, 3)[::-1]
if __name__ == '__main__':                                                                                                      # python engine.py <S> <out-dir> name ...      the picture of a poster, without type
    S, out = float(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); g = Card(S)
    for n in sys.argv[3:]: cv2.imwrite(f'{out}/{n}.png', cv2.resize(Scene(n, g).frame(DUR, still=True)[..., ::-1], (W0, H0), interpolation=cv2.INTER_AREA)); print(n, flush=True)
