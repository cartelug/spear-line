"""Film engine. Pictures become relief surfaces in one 3D space and a camera moves through them.
Runs on any graphics card with OpenGL 3.3. Each frame is the average of several sub-frames in linear light: real motion blur, clean edges.

Space: every picture k has its own frame F_k (4x4 similarity). In it the picture is height 1, width = aspect, y down, z away from the viewer.
A point is pushed along the ray from the picture's own viewpoint, so from that viewpoint the photo looks exactly as shot."""
import numpy as np, moderngl, cv2, os, subprocess

GOLD, GOLD2, GOLD3, NAVY, ABYSS, PAPER = [np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)/255 for h in ('EB9122', 'F6AD46', 'FFD08A', '082F47', '061F30', 'FBF8F2')]
D0 = .87          # viewing distance for a picture of height 1 (about a 36 degree wide view on a 9:16 screen)
lin = lambda c: tuple(np.asarray(c, np.float32)**2.2)

RELIEF_VS = """
#version 330
in vec2 uv; uniform mat4 M; uniform vec2 asp; uniform vec3 eye; uniform sampler2D dep; uniform float amp, dref, rfix; uniform vec4 win; uniform vec2 jit; uniform mat3 Hm; uniform float useH;
out vec2 t; out float vz; out vec2 q;
void main(){
  t = win.xy + uv*(win.zw-win.xy); q = uv;
  vec2 tt = t; if(useH>.5){ vec3 h = Hm*vec3(t,1.); tt = h.xy/h.z; }
  vec3 p0 = vec3((tt.x-.5)*asp.x, tt.y-.5, 0.);
  float d = textureLod(dep, clamp(t,.002,.998), 0.).r;
  float r = rfix>0. ? rfix : 1./(1.+amp*(d-dref));
  vec4 c = M*vec4(eye+(p0-eye)*r, 1.); vz = c.w; c.xy += jit*c.w; gl_Position = c; }
"""
RELIEF_FS = """
#version 330
in vec2 t; in float vz; in vec2 q; out vec4 o; uniform sampler2D img, img2, msk; uniform vec2 asp; uniform float fade, gain, nearfade, soft, feather, useM, invert, mixw, wipe, alpha, sat; uniform vec3 tint; uniform float tintk;
uniform int np; uniform vec2 poly[12]; uniform float rad; uniform vec4 shut[2]; uniform float openk; uniform mat3 shH; uniform float shOn; uniform vec4 wipebox; uniform float shade; uniform mat3 Hi; uniform vec3 wrow; uniform vec2 vp, jit2; uniform float behind, useq, flatm; uniform vec4 jamb;
float sdPoly(vec2 p){ float d=1e9, s=1.; for(int i=0,j=np-1;i<np;j=i,i++){ vec2 e=poly[j]-poly[i], w=p-poly[i]; vec2 b=w-e*clamp(dot(w,e)/dot(e,e),0.,1.); d=min(d,dot(b,b));
   bvec3 c=bvec3(p.y>=poly[i].y,p.y<poly[j].y,e.x*w.y>e.y*w.x); if(all(c)||all(not(c))) s*=-1.; } return s*sqrt(d); }
void main(){
  vec2 b0=max(-t,0.)/.12, b1=max(t-1.,0.)/.12; vec2 u = clamp(t,0.,1.)+.12*abs(mod(b0+1.,2.)-1.)*step(t,vec2(0.))-.12*abs(mod(b1+1.,2.)-1.)*step(vec2(1.),t); if(useq>.5) u=q; float a = fade;
  if(np>0){ vec2 p=vec2(t.x*asp.x,t.y); float d=sdPoly(p)-rad; float w=max(fwidth(d)*.7,1e-6)+soft;
    if(shOn>.5){ vec3 h=shH*vec3(t,1.); vec2 s=h.xy/h.z; float e=max(fwidth(s.y),1e-5); float ins=1.-smoothstep(-w,w,d);
      float gone=smoothstep(1.-openk-e,1.-openk+e,s.y); vec2 u2=t;
      if(ins>0.&&gone<1.){ /* the shutter slides up into its box */ mat3 iv=inverse(shH); vec3 k=iv*vec3(s.x,min(s.y+openk,1.),1.); u=mix(t,k.xy/k.z,step(.001,openk)); }
      a = 1.-ins*gone; }
    else a = smoothstep(-w,w,d); }
  if(behind>.5&&np>0){ vec2 nd=gl_FragCoord.xy/vp*2.-1.-jit2; vec3 X=Hi*vec3(nd,1.); vec2 q2=X.xy/X.z; float wp=dot(wrow,vec3(q2,1.)); if(wp>0.&&vz>wp*1.004){ float d=sdPoly(vec2(q2.x+.5*asp.x,q2.y+.5))-rad; a*=smoothstep(-.7,.7,d/max(fwidth(d),1e-6)); } }   // nothing farther than the doorway shows inside it
  if(useM>.5){ float m=texture(msk, flatm>.5?clamp(t,.001,.999):u).r;   // a torn edge simply carries on past the picture; anything else is mirrored with it
     a*= invert>.5?1.-m:m; }
  if(feather>0.){ vec2 f=min(q,1.-q)/feather; a*=smoothstep(0.,1.,min(f.x,1.))*smoothstep(0.,1.,min(f.y,1.)); }
  vec4 c = texture(img,u);
  if(jamb.a>0.&&t.x<0.&&useq<.5){ float e=-t.x; c.rgb=jamb.rgb*(1.-.30*smoothstep(.1,1.1,t.y))*mix(.62,1.,smoothstep(0.,.018,e))*(1.-.18*smoothstep(.02,.4,e)); }   // the end of a wall instead of a mirrored edge
  if(mixw>0.){ float k=1.-smoothstep(wipe-.004,wipe+.004,1.-t.y); float inb=step(wipebox.x,t.x)*step(t.x,wipebox.z)*step(wipebox.y,t.y)*step(t.y,wipebox.w); c=mix(texture(img2,u),c,mix(1.,k,inb)); }
  a *= smoothstep(nearfade*.35,nearfade,vz)*alpha; if(a<.002) discard;
  vec3 l = pow(c.rgb,vec3(2.2)); float g=dot(l,vec3(.2126,.7152,.0722)); l=mix(vec3(g),l,sat); l=mix(l,tint*(g*1.6+.05),tintk)*gain*shade;
  o = vec4(l,a); }
"""
LINE_VS = """
#version 330
in vec4 a; in vec2 b; in vec2 k; uniform vec2 res; uniform float width; uniform vec2 jit; out float side; out float len;
void main(){ vec4 c=a; c.xy += (b*k.x*width/res + jit)*a.w; gl_Position=vec4(c.xy,0.,c.w); side=k.x; len=k.y; }
"""
LINE_FS = """
#version 330
in float side; in float len; out vec4 o; uniform float head, tail, core, glow, power; uniform vec3 c0,c1; uniform float headlen; uniform vec4 keep; uniform float keepk; uniform vec4 kept; uniform float keptk, kepts;
void main(){ vec2 kd=max(keep.xy-gl_FragCoord.xy,gl_FragCoord.xy-keep.zw); float kf=mix(1.,smoothstep(0.,1.,max(kd.x,kd.y)/(keep.w-keep.y)*2.6),keepk); vec2 ke=max(kept.xy-gl_FragCoord.xy,gl_FragCoord.xy-kept.zw); kf*=mix(1.,smoothstep(0.,1.,max(ke.x,ke.y)/kepts),keptk); if(len>head||len<tail) discard; float s=abs(side); float f=smoothstep(core+.05,core-.05,s); float g=exp(-pow(max(s-core,0.)*glow,2.)*3.)*(1.-smoothstep(.8,1.,s));
  float h=exp(-(head-len)/headlen); vec3 col=mix(c0,c1,.35+.45*(side<0.?1.:0.)*f+.6*h); float end=smoothstep(0.,headlen*.15,len-tail);
  o=vec4(col*(1.+1.2*h),max(f,g*.38*(1.+h))*power*end*kf); }
"""
SPRITE_VS = """
#version 330
in vec2 uv; uniform vec4 dst; uniform vec4 src; uniform vec2 res; uniform vec2 jit; out vec2 t; out vec2 q; void main(){ t=mix(src.xy,src.zw,uv); q=uv; vec2 p=mix(dst.xy,dst.zw,uv)/res*2.-1.; gl_Position=vec4(p.x+jit.x,-p.y+jit.y,0.,1.); }
"""
SPRITE_FS = """
#version 330
in vec2 t; in vec2 q; out vec4 o; uniform sampler2D img; uniform float alpha; uniform vec4 clipr; uniform vec2 fadeedge; uniform vec3 col; uniform float usecol, gam;
void main(){ if(t.x<clipr.x||t.x>clipr.z||t.y<clipr.y||t.y>clipr.w) discard; vec4 c=texture(img,t); vec3 k=pow(usecol>.5?col:c.rgb,vec3(gam)); float a=c.a*alpha; if(fadeedge.y>0.) a*=smoothstep(0.,fadeedge.y,fadeedge.x-q.x); o=vec4(k,a); }
"""
FULL_VS = """
#version 330
in vec2 uv; out vec2 t; void main(){ t=uv; gl_Position=vec4(uv*2.-1.,0.,1.); }
"""
FINAL_FS = """
#version 330
in vec2 t; out vec4 o; uniform sampler2D acc; uniform float n, expo, scrim, topscrim, vig, seed, lift; uniform vec3 navy; uniform float roll, topend, low0, low1;
float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233))+seed)*43758.5453); }
void main(){ vec3 c=texture(acc,t).rgb/n*expo; float y=1.-t.y; vec2 d=(t-.5)*vec2(.75,1.); c*=1.-vig*smoothstep(.28,.72,length(d));
  c=mix(c,navy,scrim*smoothstep(low0,low1,y)); c=mix(c,navy,topscrim*(1.-smoothstep(.02,topend,y)));
  c=c/(1.+max(c-.82,0.)*roll); c=pow(max(c,0.),vec3(1./2.2)); c+=(h(gl_FragCoord.xy)-.5+h(gl_FragCoord.yx+7.)-.5)/255.*lift; o=vec4(c,1.); }
"""

def bezier(pts, per=26):
    """Smooth curve through points (Catmull-Rom). A point given as (x,y,'c') is a corner."""
    P = [np.array(p[:2], float) for p in pts]; C = [len(p) > 2 for p in pts]; out = []
    for i in range(len(P)-1):
        a, b = P[i], P[i+1]; m0 = np.zeros(2) if C[i] else ((b-P[i-1])/2 if i else b-a); m1 = np.zeros(2) if C[i+1] else ((P[i+2]-a)/2 if i+2 < len(P) else b-a); L = np.linalg.norm(b-a)
        if C[i] and C[i+1]: m0 = m1 = b-a
        elif C[i]: m0 = (b-a)*.9
        elif C[i+1]: m1 = (b-a)*.9
        for m in (m0, m1):
            n = np.linalg.norm(m); m *= min(1, 1.3*L/max(n, 1e-9))
        t = np.linspace(0, 1, per, endpoint=i == len(P)-2)[:, None]; out.append((2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*m0+(-2*t**3+3*t**2)*b+(t**3-t**2)*m1)
    return np.vstack(out)
def homog(src, dst):
    return cv2.getPerspectiveTransform(np.float32(src), np.float32(dst)).astype(float)

class Stage:
    def __init__(s, W, H, scale=1., shift=0.):
        s.uni, s.last, s.box = {}, {}, None; s.W, s.H = int(W*scale)//2*2, int(H*scale)//2*2; s.res = (W, H); s.k = scale; s.shift = shift
        c = s.c = moderngl.create_standalone_context(); s.acc = c.framebuffer([c.texture((s.W, s.H), 4, dtype='f4')], c.depth_renderbuffer((s.W, s.H))); s.sub = c.framebuffer([c.texture((s.W, s.H), 4, dtype='f2')], c.depth_renderbuffer((s.W, s.H)))
        s.out = c.framebuffer([c.texture((s.W, s.H), 4)]); s.pr = {k: c.program(vertex_shader=v, fragment_shader=f) for k, v, f in (('rel', RELIEF_VS, RELIEF_FS), ('line', LINE_VS, LINE_FS), ('spr', SPRITE_VS, SPRITE_FS), ('fin', FULL_VS, FINAL_FS), ('add', FULL_VS, "#version 330\nin vec2 t; out vec4 o; uniform sampler2D acc; void main(){ o=vec4(texture(acc,t).rgb,1.); }"))}
        q = c.buffer(np.float32([0, 0, 1, 0, 0, 1, 1, 1]).tobytes()); s.quad = {k: c.vertex_array(s.pr[k], [(q, '2f', 'uv')]) for k in ('spr', 'fin', 'add')}; s.grids = {}; s.tex = {}; s.white = c.texture((1, 1), 1, b'\x80'); s.jit = (0., 0.)
        asp = W/H; f = D0/.5; n, fa = .0015, 60.; s.P = np.array([[f/asp, 0, 0, 0], [0, -f, 2*shift, 0], [0, 0, (fa+n)/(fa-n), -2*fa*n/(fa-n)], [0, 0, 1, 0]]); s.asp = asp
    def set(s, p, **k):
        U = s.uni.get(p)
        if U is None: U = s.uni[p] = {n: s.pr[p][n] for n in s.pr[p] if isinstance(s.pr[p][n], moderngl.Uniform)}
        for a, v in k.items():
            u = U.get(a)
            if u is None: continue
            if type(v) is np.ndarray: v = (v.T if v.ndim == 2 else v).astype('f4').tobytes()
            if s.last.get((p, a)) == v: continue      # only what changed goes to the graphics card
            s.last[p, a] = v
            if type(v) is bytes: u.write(v)
            else: u.value = v
    def clip(s, box):
        """Paint only inside this part of the screen (x0, y0, x1, y1 in -1..1, y up). None: everywhere."""
        if box is None: s.box = None; s.sub.scissor = None; return True
        x0, y0, x1, y1 = [np.clip(v, -1, 1) for v in box]; a, b = int((x0+1)/2*s.W)-3, int((y0+1)/2*s.H)-3; c, d = int((x1+1)/2*s.W)+4, int((y1+1)/2*s.H)+4; a, b, c, d = max(a, 0), max(b, 0), min(c, s.W), min(d, s.H)
        if c-a < 1 or d-b < 1: return False
        s.box = s.sub.scissor = (a, b, c-a, d-b); return True
    def grid(s, nx, ny):
        if (nx, ny) not in s.grids:
            x, y = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, ny+1)); v = np.stack([x, y], -1).astype('f4'); i = np.arange((nx+1)*(ny+1)).reshape(ny+1, nx+1); a, b, c, d = i[:-1, :-1], i[:-1, 1:], i[1:, :-1], i[1:, 1:]
            s.grids[nx, ny] = s.c.vertex_array(s.pr['rel'], [(s.c.buffer(v.tobytes()), '2f', 'uv')], index_buffer=s.c.buffer(np.stack([a, b, c, b, d, c], -1).astype('i4').tobytes()))
        return s.grids[nx, ny]
    def texture(s, a, mip=True, aniso=8.):
        a = np.ascontiguousarray(a); n = 1 if a.ndim == 2 else a.shape[2]; t = s.c.texture((a.shape[1], a.shape[0]), n, a.tobytes(), dtype='f4' if a.dtype == np.float32 else 'f1', alignment=1); t.repeat_x = t.repeat_y = False
        if mip: t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = min(aniso, 4.)
        return t
    def begin(s, bg=(0, 0, 0)): s.acc.clear(); s.n = 0; s.bg = lin(bg)
    def begin_sub(s, jitter):
        s.jit = (jitter[0]*2/s.W, jitter[1]*2/s.H); s.clip(None); s.sub.use(); s.c.enable(moderngl.BLEND); s.c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE; s.sub.clear(*s.bg, 1.)
    def end_sub(s, w=1.):
        s.clip(None); s.acc.use(); s.c.disable(moderngl.DEPTH_TEST); s.c.enable(moderngl.BLEND); s.c.blend_func = moderngl.ONE, moderngl.ONE; s.sub.color_attachments[0].use(0); s.set('add', acc=0); s.quad['add'].render(moderngl.TRIANGLE_STRIP); s.n += w; s.flush()
    def relief(s, M, img, asp, eye, dep=None, amp=0., dref=0., rfix=0., win=(0, 0, 1, 1), poly=None, rad=0., soft=0., msk=None, invert=False, gain=1., nearfade=.02, feather=0., img2=None, wipe=0., wipebox=(0, 0, 1, 1), alpha=1., fade=1., shutter=None, openk=0., H=None, tint=(1, 1, 1), tintk=0., sat=1., shade=1., grid=None, behind=False, own=False, jamb=None, flat=False):
        """M: picture space to clip space."""
        c = s.c; c.enable(moderngl.DEPTH_TEST); s.sub.color_mask = (False,)*4; s.sub.clear(depth=1.); s.sub.color_mask = (True,)*4; s.sub.use()  # each surface sorts only against itself; surfaces are painted back to front
        img.use(0); (dep or s.white).use(1); (msk or s.white).use(2); (img2 or img).use(3); n = 0 if poly is None else len(poly); p = np.zeros((12, 2), 'f4')
        if n: p[:n] = np.asarray(poly, 'f4')*[asp, 1.]
        s.set('rel', M=M, asp=(asp, 1.), eye=tuple(eye), img=0, dep=1, msk=2, img2=3, amp=amp, dref=dref, rfix=rfix if dep is None or rfix else 0., win=tuple(win), jit=s.jit, np=n, poly=p.ravel(), rad=rad, soft=soft, useM=float(msk is not None), invert=float(invert), gain=gain, nearfade=nearfade, feather=feather,
              mixw=float(img2 is not None), wipe=wipe, wipebox=tuple(wipebox), alpha=alpha, fade=fade, useq=float(own), flatm=float(flat), jamb=(*(np.array(jamb)/255 if jamb is not None else (0, 0, 0)), float(jamb is not None)), shOn=float(shutter is not None), openk=openk, useH=float(H is not None), tint=lin(tint), tintk=tintk, sat=sat, shade=shade)
        if behind and n: A = M[np.ix_([0, 1, 3], [0, 1, 3])]; s.set('rel', behind=1., Hi=np.linalg.inv(A/np.abs(A).max()), wrow=(M[3, 0], M[3, 1], M[3, 3]), vp=(s.W, s.H), jit2=s.jit)
        else: s.set('rel', behind=0.)
        if dep is None and not rfix: s.set('rel', rfix=1.)
        if shutter is not None: s.set('rel', shH=homog(shutter, [(0, 0), (1, 0), (1, 1), (0, 1)]))
        s.set('rel', Hm=H if H is not None else np.eye(3)); g = grid or ((96, 170) if dep is not None else (1, 1) if H is None else (24, 24)); s.grid(*g).render(moderngl.TRIANGLES)
    def line(s, clip, L, head, tail=0., width=5., power=1., c0=GOLD, c1=GOLD3, headlen=.03):
        """clip: (n,4) clip-space points, L: length along the line (n). Constant thickness on screen."""
        ok = clip[:, 3] > .004; idx = np.flatnonzero(ok)
        if len(idx) < 2: return
        for seg in np.split(idx, np.flatnonzero(np.diff(idx) > 1)+1):
            if len(seg) < 2: continue
            p = clip[seg].astype('f4'); l = L[seg].astype('f4'); q = p[:, :2]/p[:, 3:4]*np.float32(s.res); d = np.diff(q, axis=0); g = np.linalg.norm(d, axis=1); d = d/np.maximum(g, 1e-6)[:, None]; d[g < 1e-4] = (1, 0); n = np.c_[-d[:, 1], d[:, 0]]; a, c = np.vstack([n[:1], n]), np.vstack([n, n[-1:]]); b = a+c; f = np.linalg.norm(b, axis=1, keepdims=True); b = np.where(f < .3, a, b/np.maximum(f, 1e-6)); b = b/np.maximum((b*a).sum(1, keepdims=True), .55); m = len(seg); v = np.zeros((2*m, 8), 'f4'); v[0::2, :4] = v[1::2, :4] = p; v[0::2, 4:6] = v[1::2, 4:6] = b; v[0::2, 6] = 1; v[1::2, 6] = -1; v[0::2, 7] = v[1::2, 7] = l
            buf = s.c.buffer(v.tobytes()); va = s.c.vertex_array(s.pr['line'], [(buf, '4f 2f 2f', 'a', 'b', 'k')]); W = width*4.2; s.c.disable(moderngl.DEPTH_TEST)
            s.set('line', res=s.res, width=W, jit=s.jit, head=head, tail=tail, core=1/4.2, glow=1.9, power=power, c0=lin(c0), c1=lin(c1), headlen=headlen); va.render(moderngl.TRIANGLE_STRIP); va.release(); buf.release()
    def sprite(s, tex, dst, src=(0, 0, 1, 1), alpha=1., clip=(0, 0, 1, 1), fade=(1., 0.), col=None, linear=True):
        if alpha <= .002: return
        s.c.disable(moderngl.DEPTH_TEST); s.c.enable(moderngl.BLEND); tex.use(0); s.set('spr', img=0, dst=tuple(dst), src=tuple(src), res=s.res, jit=s.jit, alpha=alpha, clipr=tuple(clip), fadeedge=tuple(fade), col=tuple(col) if col is not None else (1, 1, 1), usecol=float(col is not None), gam=2.2 if linear else 1.); s.quad['spr'].render(moderngl.TRIANGLE_STRIP)
    def spare(s, box=None, k=1.):
        """The gold line fades out inside this part of the screen (x0, y0, x1, y1 in pixels), so it never runs through the number."""
        if box is None or k <= 0: s.set('line', keep=(0., 0., 1., 1.), keepk=0.); return
        x0, y0, x1, y1 = [v*s.k for v in box]; s.set('line', keep=(x0, s.H-y1, x1, s.H-y0), keepk=float(k))
    def spare2(s, box=None, k=1.):
        """The same for a second part of the screen: the headline."""
        if box is None or k <= 0: s.set('line', kept=(0., 0., 1., 1.), keptk=0., kepts=1.); return
        x0, y0, x1, y1 = [v*s.k for v in box]; s.set('line', kept=(x0, s.H-y1, x1, s.H-y0), keptk=float(k), kepts=46.*s.k)
    def finish(s, expo=1., scrim=0., topscrim=0., vig=.18, seed=0., roll=.75, topend=.24, low0=.44, low1=.80, overlay=None, later=False):
        """Averages the sub-frames, grades, then draws the overlay (sharp words) on top. Returns the frame as RGB bytes."""
        s.out.use(); s.c.disable(moderngl.DEPTH_TEST); s.c.disable(moderngl.BLEND); s.acc.color_attachments[0].use(0); s.set('fin', acc=0, n=float(s.n), expo=expo, scrim=scrim, topscrim=topscrim, vig=vig, seed=seed % 97, lift=1.1, roll=roll, topend=topend, low0=low0, low1=low1, navy=lin(ABYSS)); s.quad['fin'].render(moderngl.TRIANGLE_STRIP); s.jit = (0., 0.)
        if overlay: s.c.enable(moderngl.BLEND); s.c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; overlay()
        if not later: return s.out.read(components=3)
        if not hasattr(s, 'pbo'): s.pbo = [s.c.buffer(reserve=s.W*s.H*3) for _ in range(2)]; s.wait = []
        b = s.pbo[s.frames % 2]; s.frames += 1; s.out.read_into(b, components=3); s.wait.append(b); s.flush(); return s.wait.pop(0).read() if len(s.wait) > 1 else None   # one frame behind, so both chips work at once
    frames = 0
    def rest(s): return [b.read() for b in s.wait]
    def flush(s):
        if not hasattr(s, '_fl'):
            import ctypes; s._fl = ctypes.windll.opengl32.glFlush if os.name == 'nt' else ctypes.CDLL('libGL.so.1').glFlush
        s._fl()
def frame_array(st, raw): return np.frombuffer(raw, np.uint8).reshape(st.H, st.W, 3)[::-1]

def encoder(path, W, H, fps, audio=None, quality=20, extra=()):
    cmd = ['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-'] + (['-i', audio] if audio else []) + \
          ['-vf', 'vflip,scale=out_color_matrix=bt709:out_range=tv,format=nv12', '-c:v', 'h264_qsv', '-preset', 'medium', '-global_quality', str(quality), '-g', str(fps*2), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv'] + \
          (['-c:a', 'aac', '-b:a', '192k', '-shortest'] if audio else []) + ['-movflags', '+faststart', *extra, path]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)
def halton(i, b):
    f, r = 1., 0.
    while i > 0: f /= b; r += f*(i % b); i //= b
    return r
