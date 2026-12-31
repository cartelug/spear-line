"""Everything that runs on the graphics card for the New Year film: night sky, photos lit by the sparkler, metal line, sparks, water, glow, grade.
Space as in ../../january/src/film/engine.py: a frame is 1 high, y down, z away from the viewer; the camera's home is D0 in front of it."""
import numpy as np, moderngl, cv2
W, H = 1080, 1920; ASP = W/H; D0 = .87; F = D0/.5
HASH = "uint uh(uint x){ x^=x>>16; x*=0x7feb352dU; x^=x>>15; x*=0x846ca68bU; x^=x>>16; return x; } float h2(vec2 p){ ivec2 i=ivec2(floor(p*8.+.5)); return float(uh(uint(i.x)*1973U+uh(uint(i.y)*9277U+77U))&0xffffffU)/16777215.; } float h1(float n){ return h2(vec2(n*13.,n)); } float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); } float fbm(vec2 p){ return .5*ns(p)+.27*ns(p*2.1+7.)+.15*ns(p*4.3+3.)+.08*ns(p*8.7+1.); }\n"
QUAD = "#version 330\nin vec2 uv; out vec2 t; void main(){ t=uv; gl_Position=vec4(uv*2.-1.,.9999,1.); }"
SRC = {}
SRC['sky'] = (QUAD, "#version 330\n"+HASH+"""
in vec2 t; out vec4 o; uniform mat3 R; uniform float shift, asp, f, warm, tm; uniform vec3 flash; uniform vec2 fpos;
void main(){ vec2 n=t*2.-1.; vec3 d=normalize(R*vec3(n.x*asp/f, -(n.y+2.*shift)/f, 1.)); float e=-d.y;
  vec3 c=mix(vec3(.0125,.062,.112), vec3(.0022,.0125,.028), smoothstep(-.05,.62,e));
  c+=vec3(.20,.075,.018)*warm*exp(-max(e+.02,0.)*9.)+vec3(.02,.05,.07)*exp(-abs(e)*5.);
  float cl=fbm(vec2(atan(d.x,d.z)*3.2+tm*.004, e*9.)+4.); c*=.82+.42*smoothstep(.35,.75,cl);
  vec2 g=vec2(atan(d.x,d.z),asin(clamp(e,-1.,1.)))*62.; vec2 i=floor(g); float r=h2(i); if(r>.80){ vec2 q=fract(g)-.5-(vec2(h2(i+3.),h2(i+9.))-.5)*.7; float b=pow(h2(i+5.),5.); c+=vec3(.75,.88,1.)*(.05+1.1*b)*exp(-dot(q,q)*(420.-260.*b))*smoothstep(.02,.22,e)*(.8+.2*sin(tm*2.+r*60.)); }
  vec2 fp=(t-fpos)*vec2(asp,1.); c+=flash*(exp(-dot(fp,fp)*9.)*(.35+1.2*cl)+.10*exp(-dot(fp,fp)*2.)); o=vec4(c,1.); }""")
SRC['rel'] = ("""#version 330
in vec2 uv; uniform mat4 M; uniform float asp, amp, dref; uniform vec3 eye; uniform vec4 win; uniform sampler2D nrm; uniform vec2 jit; uniform float shift; out vec2 t; out vec3 p;
void main(){ t=win.xy+uv*(win.zw-win.xy); vec2 m=clamp(t,.002,.998); float d=textureLod(nrm,m,1.).b; vec3 p0=vec3((t.x-.5)*asp,t.y-.5,0.); p=eye+(p0-eye)/(1.+amp*(d-dref)); vec4 c=M*vec4(p,1.); c.xy+=vec2(jit.x,jit.y-2.*shift)*c.w; gl_Position=c; }""", """#version 330
in vec2 t; in vec3 p; out vec4 o; uniform sampler2D img, nrm, mat; uniform float usem, alpha, amb, emis, fillk; uniform vec3 cool; uniform vec4 feather; uniform int nl; uniform vec4 lp[14]; uniform vec3 lc[14]; uniform vec3 eye; uniform float expo;
void main(){ vec2 u=1.-abs(1.-abs(t)); vec4 g=texture(nrm,u); float a=smoothstep(.28,.94,g.a)*alpha; if(usem>.5) a=smoothstep(.12,.82,texture(mat,u).r)*alpha;
  a*=smoothstep(feather.x-feather.y,feather.x+feather.y,t.y)*smoothstep(0.,.10,t.x+.13)*smoothstep(0.,.10,1.13-t.x)*smoothstep(1.13,1.02,t.y); if(a<.003) discard;
  vec3 c=pow(texture(img,u).rgb,vec3(2.2))*mix(.30,1.,smoothstep(.55,1.,g.a)); float l=dot(c,vec3(.2126,.7152,.0722)); vec3 n=normalize(vec3(g.r*2.-1.,g.g*2.-1.,-.62)); vec3 v=normalize(eye-p);
  vec3 al=mix(vec3(l),c,1.15); vec3 night=mix(vec3(l),c,.62)*cool*amb*(.55+.75*max(dot(n,normalize(vec3(-.45,-.8,-.35))),0.));
  vec3 E=vec3(0.); float sp=0.; for(int i=0;i<nl;i++){ vec3 q=lp[i].xyz-p; float d2=dot(q,q); q/=sqrt(d2+1e-6); float w=max((dot(n,q)+.28)/1.28,0.); float at=1./(1.+d2/(lp[i].w*lp[i].w)); at*=at; vec3 hv=normalize(q+v); E+=lc[i]*w*at; sp+=dot(lc[i],vec3(.4))*at*pow(max(dot(n,hv),0.),22.)*.10; }
  vec3 k=night+al*E+vec3(1.,.78,.5)*sp*(.25+l)+al*fillk*vec3(1.,.72,.42)+c*vec3(1.,.72,.42)*emis*smoothstep(.55,.95,l)*3.;
  o=vec4(k*expo,a); }""")
SRC['tube'] = ("""#version 330
in vec3 c, n, b; in vec2 cs; in vec4 r; /* radius, time passed, kind, burn time */ uniform mat4 M; uniform float tm, grow; uniform vec2 jit; uniform float shift; out vec3 N, p; out float tp, kd, bt;
void main(){ tp=r.y; kd=r.z; bt=r.w; float age=tm-r.y; float R=r.x*grow; if(r.z<.5) R*=exp(-max(age,0.)*(r.z<-.5?14.:3.6)); R*=smoothstep(-.001,.02,age)*.25+.75; R*=1.+.55*exp(-max(age,0.)*16.)*step(.5,r.z); N=n*cs.x+b*cs.y; p=c+N*R; vec4 q=M*vec4(p,1.); q.xy+=vec2(jit.x,jit.y-2.*shift)*q.w; gl_Position=q; }""", """#version 330
"""+HASH+"""
in vec3 N, p; in float tp, kd, bt; out vec4 o; uniform float tm, base, pulse, alpha, nearf, dim; uniform vec3 eye; uniform mat3 Rw;
vec3 env(vec3 r){ float u=-r.y; vec3 c=mix(vec3(.02,.05,.09),vec3(.10,.16,.24),smoothstep(-.2,.9,u)); c+=vec3(1.9,1.65,1.3)*smoothstep(.52,.60,u)*smoothstep(.93,.80,u); c+=vec3(.55,.75,1.)*.55*smoothstep(.72,.80,-r.x)*smoothstep(-.5,.1,u); c+=vec3(1.6,.62,.14)*.7*smoothstep(.10,.0,abs(u+.18)); return c; }
void main(){ if(tm<tp||tm>bt) discard; vec3 n=normalize(N), v=normalize(eye-p); vec3 r=Rw*reflect(-v,n); float fr=pow(1.-max(dot(n,v),0.),4.); float age=tm-tp;
  vec3 F0=vec3(.90,.285,.022); vec3 m=mix(F0,vec3(1.,.74,.42),fr)*env(r)*1.35; float core=max(dot(n,v),0.);
  vec3 em=vec3(.98,.235,.008)*(base*(.42+.58*core)+pulse*(.5+.9*core)); em+=vec3(5.2,2.1,.42)*exp(-age*7.)*(.35+.65*core)+vec3(1.5,.45,.05)*exp(-age*2.4); em+=vec3(6.,3.,.8)*exp(-(bt-tm)*16.);
  o=vec4((m*dim+em)*mix(.75,1.,max(kd,0.)),alpha*smoothstep(nearf*.4,nearf,length(eye-p))); }""")
SRC['par'] = ("""#version 330
in vec2 uv; in vec3 p0, v0; in vec4 k; /* birth, life, size, seed */ in vec4 q; /* gravity, drag, lag, bright */ uniform mat4 M, M0; uniform float tm, asp, streak, scl; uniform vec2 jit; uniform float shift; out vec2 s; out vec3 c; flat out float hl;
vec3 at(float a){ float d=q.y; float e=(1.-exp(-d*a))/d; vec3 x=p0+v0*e; x.y+=q.x*(a-e)/d; return x; }
void main(){ float a=tm-k.x-q.z; if(a<0.||a>k.y||tm<k.x){ gl_Position=vec4(9.,9.,9.,1.); return; } float a0=max(a-streak,0.); vec4 A=M*vec4(at(a),1.), B=M0*vec4(at(a0),1.); if(A.w<.02||B.w<.02){ gl_Position=vec4(9.,9.,9.,1.); return; }
  vec2 x=A.xy/A.w*vec2(asp,1.), y=B.xy/B.w*vec2(asp,1.); vec2 d=x-y; float L=length(d); d=L>1e-5?d/L:vec2(1.,0.); vec2 nn=vec2(-d.y,d.x); float u=a/k.y; float sz=k.z*scl*3.48/A.w*(1.-.55*u); vec2 z=mix(y-d*sz,x+d*sz,uv.x)+nn*(uv.y*2.-1.)*sz; s=vec2((uv.x*2.-1.)*(L*.5+sz)/sz,uv.y*2.-1.); hl=L*.5/sz;
  float f=(1.-u); f*=f*(.72+.28*sin(k.w*40.+tm*(18.+20.*k.w))); vec3 hot=mix(vec3(1.,.22,.018),vec3(1.,.62,.22),smoothstep(.15,.95,1.-u)); if(k.w>2.) hot=mix(vec3(.55,.70,1.),vec3(1.),.45); c=hot*f*q.w*clamp(sz*4./max(L+sz*2.,1e-5)*1.2,.05,1.); gl_Position=vec4(z/vec2(asp,1.)+vec2(jit.x,jit.y-2.*shift),0.,1.); }""", """#version 330
in vec2 s; in vec3 c; flat in float hl; out vec4 o; void main(){ vec2 e=vec2(max(abs(s.x)-hl,0.),s.y); float d=dot(e,e); if(d>1.) discard; o=vec4(c*(1.-d)*(1.-d)*3.,1.); }""")
SRC['glow'] = ("""#version 330
in vec2 uv; uniform mat4 M; uniform vec3 pos; uniform float rad, asp, shift; uniform vec2 jit; out vec2 s; void main(){ vec4 c=M*vec4(pos,1.); if(c.w<.02){ gl_Position=vec4(9.); return; } s=uv*2.-1.; vec2 r=s*rad*3.48/c.w; gl_Position=vec4(c.xy/c.w+r/vec2(asp,1.)+vec2(jit.x,jit.y-2.*shift),0.,1.); }""", "#version 330\n"+HASH+"""
in vec2 s; out vec4 o; uniform vec3 col; uniform float rays, seed; void main(){ float d=length(s); if(d>1.) discard; float g=pow(1.-d,3.)*.16+exp(-d*d*180.)*1.6+exp(-d*26.)*.7;
  if(rays>0.){ float a=atan(s.y,s.x); float k=0.; for(int i=0;i<16;i++){ float q=float(i); float x=a-6.2832*h1(q*7.1+seed); x=abs(mod(x+3.1416,6.2832)-3.1416); k+=exp(-x*x*(2600.*d*d+30.*d))*smoothstep(.35+.62*h1(q+seed*3.),0.,d); } g+=k*rays*.34; }
  o=vec4(col*g,1.); }""")
SRC['por'] = ("""#version 330
in vec3 v; in float e; uniform mat4 M; uniform vec2 jit; uniform float shift; out float ed; void main(){ ed=e; vec4 c=M*vec4(v,1.); c.xy+=vec2(jit.x,jit.y-2.*shift)*c.w; gl_Position=c; }""", """#version 330
in float ed; out vec4 o; uniform sampler2D img; uniform vec2 res; uniform float k; void main(){ vec3 c=texture(img,gl_FragCoord.xy/res).rgb; if(k<0.){ o=vec4(c,-k); return; } float a=smoothstep(1.05-1.1*k,1.05-1.1*k+.12,1.-ed+.0001)*step(.001,k); if(k>.999) a=1.; float rim=(1.-abs(a*2.-1.)); o=vec4(c+vec3(3.,1.3,.25)*rim*step(k,.999),a); }""")
SRC['water'] = (QUAD, "#version 330\n"+HASH+"""
in vec2 t; out vec4 o; uniform sampler2D img; uniform float yh, tm, asp; uniform vec2 res;
void main(){ float y=yh-t.y; if(y<0.) discard; float z=.045/(y+.004); vec2 w=vec2((t.x-.5)*asp*z*26., z*30.); float a=ns(w*vec2(1.,1.)+vec2(tm*.5,-tm*1.3))-.5, b=ns(w*vec2(2.7,2.2)+vec2(-tm*.8,-tm*2.))-.5; float am=.010+.10*y; vec3 c=vec3(0.); float s=0.;
  float j1=h2(t*res+floor(tm*977.)*1.7)-.5, j2=h2(t*res*1.31+floor(tm*977.)*2.3+40.)-.5; for(int i=0;i<9;i++){ float q=(float(i)-4.+j1)/4.; float g=exp(-q*q*1.6); vec2 u=vec2(t.x+(a*.6+b*.4)*am*.45+q*.002+j2*(.002+.030*y)*(1.-2.*float(i%2)), yh+y*(1.02)+(a+b*.7)*am*1.7+q*(.008+.10*y)); u.y=min(u.y,.999); c+=texture(img,u).rgb*g; s+=g; }
  c/=s; float fr=mix(.80,.42,smoothstep(0.,.37,y)); c=c*fr*vec3(.86,.94,1.)+vec3(.0012,.006,.011); c*=1.+.5*(a+b)*smoothstep(0.,.1,y); o=vec4(c,smoothstep(0.,.0025,y)); }""")
SRC['shore'] = (QUAD, "#version 330\n"+HASH+"""
in vec2 t; out vec4 o; uniform float yh, asp, pan, sc; void main(){ float x=(t.x-.5)*asp/sc+pan; float y=(t.y-yh)/sc; float h=.010+.016*fbm(vec2(x*9.+20.,2.))+.012*pow(fbm(vec2(x*42.,7.)),1.5)+.030*smoothstep(.62,.95,ns(vec2(x*3.1+3.,1.))); if(y<-.002) discard; float a=smoothstep(h+.0012,h-.0006,y);
  vec3 c=vec3(.0015,.006,.010); vec2 g=vec2(x*74.,y*150.); vec2 i=floor(g); float r=h2(i+11.); vec2 q=fract(g)-.5; if(r>.80&&y<h*.72) c+=mix(vec3(1.2,.55,.14),vec3(.9,.85,.7),step(.95,r))*exp(-dot(q,q)*22.)*(.5+1.3*h2(i)); o=vec4(c,a); if(a<.01) discard; }""")
SRC['down'] = (QUAD, "#version 330\nin vec2 t; out vec4 o; uniform sampler2D img; uniform vec2 px; uniform float first, k; void main(){ vec3 c=vec3(0.); float s=0.; for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){ vec3 q=texture(img,t+vec2(i,j)*px).rgb*k; float w=(2.-abs(float(i)))*(2.-abs(float(j))); if(first>.5) w/=1.+.25*max(q.r,max(q.g,q.b)); c+=q*w; s+=w; } o=vec4(c/s,1.); }")
SRC['up'] = (QUAD, "#version 330\nin vec2 t; out vec4 o; uniform sampler2D img; uniform vec2 px; uniform float k; void main(){ vec3 c=vec3(0.); float s=0.; for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){ float w=(2.-abs(float(i)))*(2.-abs(float(j))); c+=texture(img,t+vec2(i,j)*px).rgb*w; s+=w; } o=vec4(c/s*k,1.); }")
SRC['fin'] = (QUAD, "#version 330\n"+HASH+"""
in vec2 t; out vec4 o; uniform sampler2D acc, blo; uniform float n, expo, bloom, low, lowy, top, seed, vig, ca, dark;
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec2 d=t-.5; vec3 c; if(ca>0.){ c=vec3(texture(acc,t+d*ca).r,texture(acc,t).g,texture(acc,t-d*ca).b)/n; } else c=texture(acc,t).rgb/n; c+=texture(blo,t).rgb*bloom; c*=expo; float y=1.-t.y; vec2 q=d*vec2(.75,1.); c*=1.-vig*smoothstep(.25,.72,length(q)); c*=1.-dark;
  vec3 nv=vec3(.0018,.0115,.0225); c=mix(c,nv,low*smoothstep(lowy-.16,lowy+.05,y)*(1.-.30*smoothstep(.80,1.,y))); c=mix(c,nv,top*(1.-smoothstep(.05,.19,y)));
  { float mx=max(c.r,max(c.g,c.b))+1e-5; vec3 a=aces(c*.80), b=c/mx*aces(vec3(mx*.80)).x; float w=smoothstep(1.2,9.,mx); c=mix(mix(a,b,.62),a,w); } c=pow(c,vec3(1./2.2)); float g=dot(c,vec3(.3,.6,.1)); c+=(h2(gl_FragCoord.xy+seed)-.5+h2(gl_FragCoord.yx*1.3+seed*2.)-.5)*(.012+.012*(1.-g)); o=vec4(c,1.); }""")
SRC['spr'] = ("#version 330\nin vec2 uv; uniform vec4 dst, src; uniform vec2 res; out vec2 t; void main(){ t=mix(src.xy,src.zw,uv); vec2 p=mix(dst.xy,dst.zw,uv)/res*2.-1.; gl_Position=vec4(p.x,-p.y,0.,1.); }", "#version 330\nin vec2 t; out vec4 o; uniform sampler2D img; uniform float alpha; uniform vec4 clipr; void main(){ if(t.x<clipr.x||t.x>clipr.z||t.y<clipr.y||t.y>clipr.w) discard; vec4 c=texture(img,t); o=vec4(c.rgb,c.a*alpha); }")
SRC['gold'] = ("#version 330\nin vec2 uv; uniform vec4 dst; uniform vec2 res; out vec2 t; out vec2 s; void main(){ t=uv; vec2 p=mix(dst.xy,dst.zw,uv); s=p/res; p=p/res*2.-1.; gl_Position=vec4(p.x,-p.y,0.,1.); }", "#version 330\n"+HASH+"""
in vec2 t; in vec2 s; out vec4 o; uniform sampler2D img; /* R,G: slope, B: height, A: shape */ uniform float alpha, wipe, sweep, hot, seed; uniform vec3 fl; uniform vec2 fp;
void main(){ vec4 c=texture(img,t); if(c.a<.004) discard; vec3 n=normalize(vec3((c.rg*2.-1.)*1.35,.62)); float y=t.y; vec3 g=mix(vec3(.98,.50,.115),vec3(.80,.235,.010),smoothstep(.05,1.,y)); vec3 r=reflect(vec3(0.,0.,-1.),n); float u=-r.y; vec3 e=vec3(.84)+vec3(.80,.74,.60)*smoothstep(.30,.75,u)-.34*smoothstep(.15,.8,-u)+vec3(.25,.30,.36)*smoothstep(.4,.9,-r.x);
  vec3 k=g*e; float b=exp(-pow((t.x*.62+t.y*.38-sweep)*9.,2.)); k+=vec3(1.,.80,.46)*b*(.34+.5*max(u,0.)); vec2 q=(fp-s)*vec2(.5625,1.); vec3 l=normalize(vec3(q,.35)); k+=fl*g*1.4*max(dot(n,l),0.)/(1.+dot(q,q)*5.)+fl*pow(max(dot(n,normalize(l+vec3(0.,0.,1.))),0.),30.)*.5;
  float ny=y+(h2(floor(t*vec2(150.,220.)))-.5)*.10; float a=c.a*smoothstep(wipe,wipe-.02,ny); float ed=exp(-pow((ny-wipe+.01)*26.,2.)); k+=vec3(3.,1.7,.6)*ed*step(wipe,1.15)+vec3(1.,.6,.2)*hot; float mx=max(k.r,max(k.g,k.b)); k=mix(k/(1.+max(mx-.86,0.)*.9),vec3(1.),smoothstep(1.3,4.,mx)*.55); o=vec4(pow(clamp(k,0.,1.),vec3(1./2.2)),a*alpha); }""")

class Card:
    def __init__(s, scale=1.):
        c = s.c = moderngl.create_standalone_context(); s.k = scale; s.W, s.H = int(W*scale)//2*2, int(H*scale)//2*2; s.sz = (s.W, s.H); s.uni, s.last = {}, {}
        s.pr = {}
        for k, (v, f) in SRC.items():
            try: s.pr[k] = c.program(vertex_shader=v, fragment_shader=f)
            except Exception as e: raise SystemExit(f'{k}: {e}')
        q = s.q = c.buffer(np.float32([0, 0, 1, 0, 0, 1, 1, 1]).tobytes()); s.va = {k: c.vertex_array(s.pr[k], [(q, '2f', 'uv')]) for k in ('sky', 'water', 'shore', 'down', 'up', 'fin', 'spr', 'gold', 'glow')}
        fb = lambda w, h, dt='f2', depth=False: c.framebuffer([c.texture((w, h), 4, dtype=dt)], c.depth_renderbuffer((w, h)) if depth else None)
        s.acc = fb(s.W, s.H, 'f4'); s.sub = fb(s.W, s.H, 'f2', True); s.sub2 = fb(s.W, s.H, 'f2', True); s.above = fb(s.W, s.H, 'f2', True); s.out = c.framebuffer([c.texture(s.sz, 4)])
        s.mip = []; w, h = s.W, s.H
        for _ in range(6): w, h = max(w//2, 4), max(h//2, 4); s.mip.append(fb(w, h))
        for f in [s.acc, s.sub, s.sub2, s.above]+s.mip: x = f.color_attachments[0]; x.repeat_x = x.repeat_y = False; x.filter = (moderngl.LINEAR, moderngl.LINEAR)
        x, y = np.meshgrid(np.linspace(0, 1, 91), np.linspace(0, 1, 161)); i = np.arange(91*161).reshape(161, 91); a, b, d, e = i[:-1, :-1], i[:-1, 1:], i[1:, :-1], i[1:, 1:]
        s.grid = c.vertex_array(s.pr['rel'], [(c.buffer(np.stack([x, y], -1).astype('f4').tobytes()), '2f', 'uv')], index_buffer=c.buffer(np.stack([a, b, d, b, e, d], -1).astype('i4').tobytes()))
        n, fa = .0015, 60.; s.P = np.array([[F/ASP, 0, 0, 0], [0, -F, 0, 0], [0, 0, (fa+n)/(fa-n), -2*fa*n/(fa-n)], [0, 0, 1, 0]]); s.jit = (0., 0.); s.shift = 0.
    def set(s, p, **k):
        U = s.uni.get(p) or s.uni.setdefault(p, {n: s.pr[p][n] for n in s.pr[p] if isinstance(s.pr[p][n], moderngl.Uniform)})
        for a, v in k.items():
            u = U.get(a)
            if u is None: continue
            if isinstance(v, np.ndarray):
                v = (v.T if v.ndim == 2 and v.shape[0] == v.shape[1] and v.shape[0] > 2 else v).astype('f4').tobytes()
                if s.last.get((p, a)) != v: s.last[p, a] = v; u.write(v+bytes(max(0, 0)))
            elif s.last.get((p, a)) != v: s.last[p, a] = v; u.value = v
    def tex(s, a, mip=True):
        a = np.ascontiguousarray(a); n = 1 if a.ndim == 2 else a.shape[2]; t = s.c.texture((a.shape[1], a.shape[0]), n, a.tobytes(), alignment=1); t.repeat_x = t.repeat_y = False
        if mip: t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 4.
        else: t.filter = (moderngl.LINEAR, moderngl.LINEAR)
        return t
    ALPHA = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE); ADD = (moderngl.ONE, moderngl.ONE)
    def mode(s, blend='a', depth=False):
        s.c.enable(moderngl.BLEND); s.c.blend_func = s.ALPHA if blend == 'a' else s.ADD
        (s.c.enable if depth else s.c.disable)(moderngl.DEPTH_TEST)
    def cleardepth(s, fbo): fbo.color_mask = (False,)*4; fbo.clear(depth=1.); fbo.color_mask = (True,)*4; fbo.use()
    def sky(s, fbo, R, warm=1., tm=0., flash=(0, 0, 0), fpos=(.5, .6)):
        fbo.use(); s.c.disable(moderngl.BLEND); s.c.disable(moderngl.DEPTH_TEST); s.set('sky', R=R, shift=s.shift, asp=ASP, f=F, warm=warm, tm=tm, flash=tuple(flash), fpos=tuple(fpos)); s.va['sky'].render(moderngl.TRIANGLE_STRIP)
    def photo(s, fbo, M, img, nrm, eye, lights=(), mat=None, amp=.35, dref=.5, amb=.3, cool=(.42, .62, 1.), emis=0., fill=0., alpha=1., feather=(-.5, .1), expo=1.):
        fbo.use(); s.mode('a', True); s.cleardepth(fbo); img.use(0); nrm.use(1); (mat or nrm).use(2); e = .13; L = lights[:14]; lp = np.zeros((14, 4), 'f4'); lc = np.zeros((14, 3), 'f4')
        for i, (p, r, c) in enumerate(L): lp[i, :3] = p; lp[i, 3] = r; lc[i] = c
        s.set('rel', M=M, asp=img.width/img.height, amp=amp, dref=dref, eye=tuple(eye), win=(-e, -e, 1+e, 1+e), img=0, nrm=1, mat=2, usem=float(mat is not None), amb=amb, cool=tuple(cool), emis=emis, fillk=fill, alpha=alpha, feather=(*feather, 0., 0.), nl=len(L), lp=lp, lc=lc, expo=expo, jit=s.jit, shift=s.shift); s.grid.render(moderngl.TRIANGLES)
    def tube(s, fbo, M, va, t, eye, Rw, base=.5, pulse=0., alpha=1., near=.05, grow=1., dim=1.):
        fbo.use(); s.mode('a', True); s.cleardepth(fbo); s.set('tube', M=M, tm=t, eye=tuple(eye), Rw=Rw, base=base, pulse=pulse, alpha=alpha, nearf=near, grow=grow, dim=dim, jit=s.jit, shift=s.shift); va.render(moderngl.TRIANGLES)
    def par(s, fbo, M, va, n, t, first=0, streak=.022, scl=1., M0=None):
        if n <= 0: return
        fbo.use(); s.mode('+'); s.set('par', M=M, M0=M if M0 is None else M0, tm=t, asp=ASP, streak=streak, scl=scl, jit=s.jit, shift=s.shift); va.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=n)
    def glow(s, fbo, M, pos, rad, col, rays=0., seed=0.):
        fbo.use(); s.mode('+'); s.set('glow', M=M, pos=tuple(pos), rad=rad, asp=ASP, col=tuple(col), rays=rays, seed=seed, jit=s.jit, shift=s.shift); s.va['glow'].render(moderngl.TRIANGLE_STRIP)
    def portal(s, fbo, M, va, img, k):
        fbo.use(); s.mode('a'); img.use(0); s.set('por', M=M, img=0, res=s.sz, k=k, jit=s.jit, shift=s.shift); va.render(moderngl.TRIANGLES)
    def tubeva(s, a, idx): return s.c.vertex_array(s.pr['tube'], [(s.c.buffer(a.astype('f4').tobytes()), '3f 3f 3f 2f 4f', 'c', 'n', 'b', 'cs', 'r')], index_buffer=s.c.buffer(idx.astype('i4').tobytes()))
    def parva(s, a): return s.c.vertex_array(s.pr['par'], [(s.q, '2f', 'uv'), (s.c.buffer(a.astype('f4').tobytes()), '3f 3f 4f 4f /i', 'p0', 'v0', 'k', 'q')])
    def porva(s, a, idx): return s.c.vertex_array(s.pr['por'], [(s.c.buffer(a.astype('f4').tobytes()), '3f 1f', 'v', 'e')], index_buffer=s.c.buffer(idx.astype('i4').tobytes()))
    def begin(s): s.acc.use(); s.acc.clear(0, 0, 0, 0); s.n = 0
    def add(s):
        s.acc.use(); s.c.enable(moderngl.BLEND); s.c.disable(moderngl.DEPTH_TEST); s.c.blend_func = s.ADD; s.sub.color_attachments[0].use(0); s.set('up', img=0, px=(0., 0.), k=1.); s.va['up'].render(moderngl.TRIANGLE_STRIP); s.n += 1
    def finish(s, bloom=.22, overlay=None, **k):
        c = s.c; c.disable(moderngl.BLEND); c.disable(moderngl.DEPTH_TEST); src = s.acc.color_attachments[0]
        for i, f in enumerate(s.mip): f.use(); src.use(0); s.set('down', img=0, px=(1./src.width, 1./src.height), first=float(i == 0), k=1./s.n if i == 0 else 1.); s.va['down'].render(moderngl.TRIANGLE_STRIP); src = f.color_attachments[0]
        c.enable(moderngl.BLEND); c.blend_func = s.ADD
        for i in range(len(s.mip)-1, 0, -1): s.mip[i-1].use(); x = s.mip[i].color_attachments[0]; x.use(0); s.set('up', img=0, px=(1./x.width, 1./x.height), k=.74); s.va['up'].render(moderngl.TRIANGLE_STRIP)
        c.disable(moderngl.BLEND); s.out.use(); s.acc.color_attachments[0].use(0); s.mip[0].color_attachments[0].use(1); d = dict(expo=1., low=0., lowy=.62, top=0., seed=0., vig=.30, ca=0., dark=0.); d.update(k); s.set('fin', acc=0, blo=1, n=float(s.n), bloom=bloom/3., **d); s.va['fin'].render(moderngl.TRIANGLE_STRIP)
        if overlay: c.enable(moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; overlay()
        return s.out.read(components=3)
    def sprite(s, t, dst, src=(0, 0, 1, 1), alpha=1., clip=(0, 0, 1, 1)):
        if alpha > .003: t.use(0); s.set('spr', img=0, dst=tuple(map(float, dst)), src=tuple(map(float, src)), res=(W, H), alpha=float(alpha), clipr=tuple(map(float, clip))); s.va['spr'].render(moderngl.TRIANGLE_STRIP)
    def gold(s, t, dst, alpha=1., wipe=2., sweep=-1., hot=0., fl=(0, 0, 0), fp=(.5, .2)):
        if alpha > .003: t.use(0); s.set('gold', img=0, dst=tuple(map(float, dst)), res=(W, H), alpha=float(alpha), wipe=float(wipe), sweep=float(sweep), hot=float(hot), fl=tuple(map(float, fl)), fp=tuple(map(float, fp))); s.va['gold'].render(moderngl.TRIANGLE_STRIP)
