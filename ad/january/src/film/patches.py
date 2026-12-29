"""python patches.py <pictures-dir> <work-dir> <models-dir>   Extra-sharp close-ups of the small doorways in the big film (work/patch, work/patch2)."""
import sys, os, cv2, numpy as np, onnxruntime as ort
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)))); from inside import LEVELS
P, W, M = sys.argv[1:4]; ort.set_default_logger_severity(3); o = ort.SessionOptions(); o.enable_mem_pattern = False; o.intra_op_num_threads = 2; s = ort.InferenceSession(f'{M}/esrgan-x4v3.onnx', o, providers=['DmlExecutionProvider', 'CPUExecutionProvider'])
def x4(im, T=256, O=12, keep=.25):
    h, w = im.shape[:2]; st = T-2*O; pad = cv2.copyMakeBorder(im, O, T, O, T, cv2.BORDER_REFLECT_101); out = np.zeros((h*4, w*4, 3), np.uint8)
    for y in range(0, h, st):
        for x in range(0, w, st):
            r = s.run(None, {'x': pad[y:y+T, x:x+T, ::-1].astype(np.float32).transpose(2, 0, 1)[None]/255})[0][0].transpose(1, 2, 0)[O*4:(T-O)*4, O*4:(T-O)*4, ::-1]; a, b = min(st, h-y)*4, min(st, w-x)*4; out[y*4:y*4+a, x*4:x*4+b] = np.clip(r[:a, :b]*255+.5, 0, 255)
    return cv2.addWeighted(out, 1-keep, cv2.resize(im, (w*4, h*4), interpolation=cv2.INTER_CUBIC), keep, 0)
def crop(im, b): h, w = im.shape[:2]; x0, y0, x1, y1 = b; return im[round(y0/100*h):round(y1/100*h), round(x0/100*w):round(x1/100*w)]
for l in LEVELS:
    if not l.get('patch'): continue
    i = l.get('pic2') or l['pic']; im = cv2.imread(f'{P}/SL-{i:03d}.png'); fix = l.get('fix'); os.makedirs(f'{W}/patch', exist_ok=True); os.makedirs(f'{W}/patch2', exist_ok=True)
    p = f"{W}/patch/SL-{l['pic']:03d}.png"
    if not os.path.exists(p): a = x4(crop(im, l['patch'])); cv2.imwrite(p, a); print('patch', i, a.shape, flush=True)
    if l.get('patch2') and not os.path.exists(p.replace('/patch/', '/patch2/')): a = x4(cv2.GaussianBlur(x4(crop(im, l['patch2'])), (0, 0), 1.2), keep=.1); a = cv2.resize(a, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA); cv2.imwrite(p.replace('/patch/', '/patch2/'), a); print('patch2', i, a.shape, flush=True)
