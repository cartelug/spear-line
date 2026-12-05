import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
V3 = HERE                      # clips/ and frames/ live next to this script
LUT = os.path.join(HERE, 'spear.cube')
IMG = os.path.join(HERE, '..', '..', 'img') + '/'
edl = json.load(open(os.path.join(HERE, 'edl.json')))
def probe(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate', '-of', 'json', p], capture_output=True).stdout
    s = json.loads(o)['streams'][0]; a, b = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(a) / float(b)
TAIL = "scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv,format=gbrp,lut3d=file=%s:interp=tetrahedral,scale=out_color_matrix=bt601:out_range=pc,format=yuvj420p" % LUT
def job(s):
    out = f'{V3}/frames/{s["id"]}'
    os.makedirs(out, exist_ok=True)
    done = os.path.join(out, '.done')
    if os.path.exists(done) and '--force' not in sys.argv:
        return s['id'], json.load(open(done))
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    if s['clip'].startswith('img:'):
        p = IMG + s['clip'][4:] + '.webp'
        from PIL import Image
        W, H = Image.open(p).size
        cw = int(round(H * 9 / 16)); x = int(min(max(s['cx'] * W - cw / 2, 0), W - cw))
        vf = f"crop={cw}:{H}:{x}:0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,format=gbrp,lut3d=file={LUT}:interp=tetrahedral,format=yuvj420p"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-vf', vf, '-q:v', '2', f'{out}/0001.jpg'], check=True)
        meta = {'n': 1, 'fps': 24}
    else:
        p = f'{V3}/clips/{s["clip"]}.mp4'
        W, H, fps = probe(p)
        pre = []
        if s['rot'] == 90:
            pre.append('transpose=1')
        elif W > H:
            cw = int(round(H * 9 / 16)); cw -= cw % 2
            x = int(min(max(s['cx'] * W - cw / 2, 0), W - cw)); x -= x % 2
            pre.append(f'crop={cw}:{H}:{x}:0')
        vf = ','.join(pre + [TAIL])
        dur = (s['t1'] - s['t0']) * s['speed'] + 0.3
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s["src"]:.3f}', '-i', p, '-t', f'{dur:.3f}', '-vf', vf, '-q:v', '2', '-start_number', '1', f'{out}/%04d.jpg'], check=True)
        n = len([f for f in os.listdir(out) if f.endswith('.jpg')])
        meta = {'n': n, 'fps': fps}
    json.dump(meta, open(done, 'w'))
    return s['id'], meta
if __name__ == '__main__':
    shots = edl['shots']
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    if only: shots = [s for s in shots if s['id'] in only]
    res = {}
    with ThreadPoolExecutor(4) as ex:
        for sid, meta in ex.map(job, shots):
            res[sid] = meta; print(sid, meta, flush=True)
    allm = json.load(open(f'{V3}/frames/meta.json')) if os.path.exists(f'{V3}/frames/meta.json') else {}
    allm.update(res)
    json.dump(allm, open(f'{V3}/frames/meta.json', 'w'), indent=1)
