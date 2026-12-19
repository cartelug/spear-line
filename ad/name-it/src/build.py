"""Build every shot in shots.json into ../assets/frames/<id>/ and write ../assets/frames/meta.json ({id: {n, fps, ext}}).
  python3 build.py [ids...] [--force]
Living stills need ../assets/living/<img>/ from `python3 living.py prep` (see ../README.md). Clips need
../clips/<id>.mp4 from Mixkit (see ../CREDITS.md). Shots already built are skipped unless named or --force."""
import json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'assets', 'frames'); LIV = os.path.join(ROOT, 'assets', 'living')
SHOTS = {k: v for k, v in json.load(open(os.path.join(HERE, 'shots.json'))).items() if not k.startswith('_')}
LUT = os.path.join(HERE, 'spear.cube')
GRADE = f"format=gbrp,lut3d=file={LUT}:interp=tetrahedral,scale=out_color_matrix=bt601:out_range=pc,format=yuvj420p"

def probe(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                        '-of', 'json', p], capture_output=True).stdout
    s = json.loads(o)['streams'][0]; a, b = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(a) / float(b)

def decode(p, t0, dur, w, h):            # RGB frames of a clip at its own rate, BT.709 limited range in
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', p, '-t', f'{dur:.3f}',
           '-vf', f'scale={w}:{h}:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv,format=rgb24',
           '-f', 'rawvideo', '-']
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    while True:
        b = proc.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    proc.wait()

def build_caller(sid, s, out):
    """Key, grade and track the caller. Frames are 1500x1080 RGBA WebP, centred on his (smoothed) head and shoulders."""
    from key import key
    from grade import grade
    p = os.path.join(ROOT, 'clips', s['key'] + '.mp4'); W0, H0, fps = probe(p)
    # pass 1: track the matte's centre over the head and shoulders, at quarter size
    xs = []
    for f in decode(p, s['src'], s['dur'], W0 // 4, H0 // 4):
        _, a = key(f); a = a[:H0 // 4 * 2 // 3]
        col = a.sum(0); xs.append((col * np.arange(len(col))).sum() / max(col.sum(), 1e-3) * 4)
    xs = np.array(xs); sig = fps * 0.5
    k = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2); k /= k.sum()
    pad = len(k) // 2
    sm = np.convolve(np.pad(xs, pad, mode='edge'), k, mode='valid')
    CW = 1500
    for i, f in enumerate(decode(p, s['src'], s['dur'], W0, H0)):
        x0 = int(np.clip(round(sm[min(i, len(sm) - 1)] - CW / 2), 0, W0 - CW))
        fg, a = key(f[:, x0:x0 + CW])
        rgb = grade(np.clip(fg * 255 + 0.5, 0, 255).astype(np.uint8))
        bgra = np.dstack([cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)])
        cv2.imwrite(f'{out}/{i:04d}.webp', bgra, [cv2.IMWRITE_WEBP_QUALITY, 92])
    n = len([f for f in os.listdir(out) if f.endswith('.webp')])
    return {'n': n, 'fps': fps, 'ext': 'webp', 'w': CW, 'h': H0}

def build_clip(sid, s, out):
    p = os.path.join(ROOT, 'clips', s['clip'] + '.mp4'); W0, H0, fps = probe(p)
    cw = int(round(H0 * 9 / 16)); cw -= cw % 2
    x = int(min(max(s.get('cx', 0.5) * W0 - cw / 2, 0), W0 - cw)); x -= x % 2
    vf = f"crop={cw}:{H0}:{x}:0,scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv,{GRADE}"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s["src"]:.3f}', '-i', p, '-t', f'{s["dur"]:.3f}', '-vf', vf,
                    '-q:v', '3', '-start_number', '0', f'{out}/%04d.jpg'], check=True)
    return {'n': len([f for f in os.listdir(out) if f.endswith('.jpg')]), 'fps': fps, 'ext': 'jpg'}

def build_living(sid, s, out):
    from living import render
    d = os.path.join(LIV, s['img'])
    n = render(d, out, dur=s['dur'], move=s.get('move', 'dolly'), amt=s.get('amt', 1.0), cx=s.get('cx', 0.5),
               cy=s.get('cy', 0.5), zoom=s.get('zoom', 1.0), blur=s.get('blur', 0.0), ease=s.get('ease', 'lin'))
    return {'n': n, 'fps': 60, 'ext': 'jpg'}

def job(item):
    sid, s = item
    out = os.path.join(OUT, sid); os.makedirs(out, exist_ok=True)
    done = os.path.join(out, '.done')
    if os.path.exists(done) and not FORCE: return sid, json.load(open(done))
    if 'img' in s and not os.path.exists(os.path.join(LIV, s['img'], 'depth.npy')): return sid, None
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    meta = build_caller(sid, s, out) if 'key' in s else build_clip(sid, s, out) if 'clip' in s else build_living(sid, s, out)
    json.dump(meta, open(done, 'w'))
    return sid, meta

ONLY = [a for a in sys.argv[1:] if not a.startswith('--')]
FORCE = '--force' in sys.argv or bool(ONLY)
if __name__ == '__main__':
    sys.path.insert(0, HERE)
    items = [(k, v) for k, v in SHOTS.items() if not ONLY or k in ONLY]
    mp = os.path.join(OUT, 'meta.json'); os.makedirs(OUT, exist_ok=True)
    allm = json.load(open(mp)) if os.path.exists(mp) else {}
    items.sort(key=lambda kv: 'key' not in kv[1])          # the long caller job first
    with Pool(int(os.environ.get('JOBS', 4))) as pool:
        for sid, meta in pool.imap_unordered(job, items):
            if meta: allm[sid] = meta
            print(sid, meta if meta else 'waiting for prep', flush=True)
            json.dump(allm, open(mp, 'w'), indent=1)
