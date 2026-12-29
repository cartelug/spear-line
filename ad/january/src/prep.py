"""python prep.py <pictures-dir> <work-dir> <models-dir> [up|depth|matte] ids...   Prepares chosen pictures (skips work already done).
  up/SL-xxx.png    enlarged x2 (Real-ESRGAN general-x4v3 on the graphics card, mixed with the original so skin and hair keep their texture)
  depth/SL-xxx.png 16-bit, brighter = nearer (Depth Anything V2 Small), edges refined against the photo
  matte/SL-xxx.png people and main objects, soft edge (BiRefNet lite)"""
import sys, os, time, numpy as np, cv2, onnxruntime as ort
SRC, WORK, MODELS, WHAT = sys.argv[1:5]; IDS = [f'SL-{int(i):03d}' for i in sys.argv[5:]]
for d in ('up', 'depth', 'matte'): os.makedirs(f'{WORK}/{d}', exist_ok=True)
ort.set_default_logger_severity(3)
def session(name, gpu=True):
    o = ort.SessionOptions(); o.enable_mem_pattern = False; o.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL; o.intra_op_num_threads = 2
    return ort.InferenceSession(f'{MODELS}/{name}', o, providers=(['DmlExecutionProvider'] if gpu else []) + ['CPUExecutionProvider'])
def load(i): return cv2.imread(f'{SRC}/{i}.png', cv2.IMREAD_COLOR)
def save(p, a, *k): cv2.imwrite(p + '.tmp.png', a, *k); os.replace(p + '.tmp.png', p)
def enlarge(s, im, T=256, O=12, k=2, keep=.38):
    h, w = im.shape[:2]; st = T - 2*O; pad = cv2.copyMakeBorder(im, O, T, O, T, cv2.BORDER_REFLECT_101); out = np.zeros((h*k, w*k, 3), np.uint8)
    for y in range(0, h, st):
        for x in range(0, w, st):
            t = pad[y:y+T, x:x+T, ::-1].astype(np.float32).transpose(2, 0, 1)[None] / 255
            r = cv2.resize(s.run(None, {'x': t})[0][0].transpose(1, 2, 0), (T*k, T*k), interpolation=cv2.INTER_AREA)[O*k:(T-O)*k, O*k:(T-O)*k, ::-1]
            a, b = min(st, h-y)*k, min(st, w-x)*k; out[y*k:y*k+a, x*k:x*k+b] = np.clip(r[:a, :b]*255 + .5, 0, 255)
    return cv2.addWeighted(out, 1-keep, cv2.resize(im, (w*k, h*k), interpolation=cv2.INTER_CUBIC), keep, 0)
def box(a, r): return cv2.blur(a, (2*r+1, 2*r+1), borderType=cv2.BORDER_REFLECT)
def guided(I, p, r, eps):
    mI, mp = box(I, r), box(p, r); a = (box(I*p, r) - mI*mp) / (box(I*I, r) - mI*mI + eps); return box(a, r)*I + box(mp - a*mI, r)
MEAN, STD = np.array([.485, .456, .406], np.float32), np.array([.229, .224, .225], np.float32)
def depth(s, im):
    h, w = im.shape[:2]; k = 560 / min(h, w); th, tw = round(h*k/14)*14, round(w*k/14)*14
    x = (cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)/255 - MEAN) / STD
    d = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0].squeeze()
    lo, hi = np.percentile(d, .5), np.percentile(d, 99.7); d = np.clip((d - lo) / (hi - lo), 0, 1).astype(np.float32)
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    return np.clip(guided(g, d, 5, 4e-4), 0, 1)
def matte(s, im):
    h, w = im.shape[:2]; x = (cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32)/255 - MEAN) / STD
    m = s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0].squeeze()
    if m.min() < -.01 or m.max() > 1.01: m = 1 / (1 + np.exp(-m))
    m = cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    return np.clip((np.clip(guided(g, m, 4, 1e-4), 0, 1) - .08) / .84, 0, 1)
s = None
for i in IDS:
    p = f'{WORK}/{WHAT}/{i}.png'
    if os.path.exists(p): continue
    s = s or session({'up': 'esrgan-x4v3.onnx', 'depth': 'depth-anything-v2-small.onnx', 'matte': 'birefnet-lite.onnx'}[WHAT], gpu=WHAT == 'up')
    t = time.time(); im = load(i)
    if WHAT == 'up': save(p, enlarge(s, im), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    elif WHAT == 'depth': save(p, (depth(s, im)*65535).astype(np.uint16))
    else: save(p, (matte(s, im)*255 + .5).astype(np.uint8))
    print(WHAT, i, f'{time.time()-t:.1f}s', flush=True)
