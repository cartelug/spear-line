"""Extract graded 1080x1920 JPEG frames for every shot in shots.json into ../assets/frames/<id>/.
Needs ../clips/<id>.mp4 (Mixkit, see CREDITS.md) and spear.cube (python3 mklut.py spear.cube).
Writes ../assets/frames/meta.json: {id: {n, fps}}. Skips shots already done unless --force or named."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LUT = os.path.join(HERE, 'spear.cube')
IMG = os.path.join(ROOT, '..', 'img')
OUT = os.path.join(ROOT, 'assets', 'frames')
shots = {k: v for k, v in json.load(open(os.path.join(HERE, 'shots.json'))).items() if not k.startswith('_')}
def probe(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', p], capture_output=True).stdout
    s = json.loads(o)['streams'][0]; a, b = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(a) / float(b)
GRADE = f"format=gbrp,lut3d=file={LUT}:interp=tetrahedral,scale=out_color_matrix=bt601:out_range=pc,format=yuvj420p"
def job(item):
    sid, s = item
    out = os.path.join(OUT, sid); os.makedirs(out, exist_ok=True)
    done = os.path.join(out, '.done')
    if os.path.exists(done) and '--force' not in sys.argv:
        return sid, json.load(open(done))
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    cx = s.get('cx', 0.5)
    if s['clip'].startswith('img:'):
        p = os.path.join(IMG, s['clip'][4:] + '.webp')
        from PIL import Image
        W, H = Image.open(p).size
        cw = int(round(H * 9 / 16)); x = int(min(max(cx * W - cw / 2, 0), W - cw))
        vf = f"crop={cw}:{H}:{x}:0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,{GRADE}"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-vf', vf, '-q:v', '2', f'{out}/0001.jpg'], check=True)
        meta = {'n': 1, 'fps': 24}
    else:
        p = os.path.join(ROOT, 'clips', s['clip'] + '.mp4')
        W, H, fps = probe(p)
        pre = []
        if s.get('rot') == 90: pre.append('transpose=1')
        elif W > H:
            cw = int(round(H * 9 / 16)); cw -= cw % 2
            x = int(min(max(cx * W - cw / 2, 0), W - cw)); x -= x % 2
            pre.append(f'crop={cw}:{H}:{x}:0')
        pre.append('scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv')
        if s.get('fps'):
            pre.append(f"minterpolate=fps={s['fps']}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
            fps = s['fps']
        vf = ','.join(pre + [GRADE])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s["src"]:.3f}', '-i', p, '-t', f'{s["dur"]:.3f}', '-vf', vf,
                        '-q:v', '3', '-start_number', '0', f'{out}/%04d.jpg'], check=True)
        n = len([f for f in os.listdir(out) if f.endswith('.jpg')])
        meta = {'n': n, 'fps': fps}
    json.dump(meta, open(done, 'w'))
    return sid, meta
if __name__ == '__main__':
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    items = [(k, v) for k, v in shots.items() if not only or k in only]
    mp = os.path.join(OUT, 'meta.json')
    allm = json.load(open(mp)) if os.path.exists(mp) else {}
    with ThreadPoolExecutor(4) as ex:
        for sid, meta in ex.map(job, items):
            allm[sid] = meta; print(sid, meta, flush=True)
    json.dump(allm, open(mp, 'w'), indent=1)
