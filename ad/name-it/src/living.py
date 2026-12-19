"""Living stills: a site photo becomes a moving shot.
  prep:    python3 living.py prep <image> <dir>    -> <dir>/up.png (Real-ESRGAN x2) and depth.npy (Depth Anything V2 small)
  render:  render(dir, frames_dir, ...)            -> graded 1080x1920 JPEG frames at 60 fps (build.py calls it)
The render is a 2.5-D camera move: each pixel is displaced by its inverse depth, so near things move more than far
ones. Models (ONNX, see ../README.md) live in ../models/esrgan/model.onnx and ../models/depth/model.onnx."""
import sys, os
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.environ.get('LIVING_MODELS', os.path.join(HERE, '..', 'models'))
W, H = 1080, 1920

def upscale(img):                         # uint8 HxWx3 RGB -> x2, in overlapping 64 px tiles
    import onnxruntime as ort
    s = ort.InferenceSession(f'{MODELS}/esrgan/model.onnx', providers=['CPUExecutionProvider'])
    T, O = 64, 8
    h, w = img.shape[:2]
    pad = cv2.copyMakeBorder(img, O, O + T, O, O + T, cv2.BORDER_REFLECT)
    out = np.zeros((2 * h, 2 * w, 3), np.float32)
    step = T - 2 * O
    tiles, pos = [], []
    for y in range(0, h, step):
        for x in range(0, w, step):
            tiles.append(pad[y:y + T, x:x + T]); pos.append((y, x))
    for i in range(0, len(tiles), 32):
        b = np.stack(tiles[i:i + 32]).astype(np.float32).transpose(0, 3, 1, 2) / 255.0
        r = s.run(None, {'input': b})[0]
        for (y, x), t in zip(pos[i:i + 32], r):
            core = t[:, 2 * O:2 * (T - O), 2 * O:2 * (T - O)].transpose(1, 2, 0)
            hh = min(2 * step, 2 * h - 2 * y); ww = min(2 * step, 2 * w - 2 * x)
            out[2 * y:2 * y + hh, 2 * x:2 * x + ww] = core[:hh, :ww]
    return np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)

def depth(img):                           # inverse depth (bigger = nearer), 0..1, same size as img
    import onnxruntime as ort
    s = ort.InferenceSession(f'{MODELS}/depth/model.onnx', providers=['CPUExecutionProvider'])
    h, w = img.shape[:2]
    th = 518; tw = int(round(w / h * th / 14)) * 14
    x = cv2.resize(img, (tw, th), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255.0
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    d = s.run(None, {'pixel_values': x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC)
    lo, hi = np.percentile(d, 1), np.percentile(d, 99.5)
    return np.clip((d - lo) / (hi - lo), 0, 1).astype(np.float32)

def prep(src, out):
    os.makedirs(out, exist_ok=True)
    img = cv2.cvtColor(cv2.imread(src, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    up = upscale(img)
    cv2.imwrite(f'{out}/up.png', cv2.cvtColor(up, cv2.COLOR_RGB2BGR))
    d = cv2.resize(depth(img), (up.shape[1], up.shape[0]), interpolation=cv2.INTER_CUBIC)
    d = cv2.bilateralFilter(d, 9, 0.1, 9)          # soften depth edges so silhouettes don't tear
    np.save(f'{out}/depth.npy', d.astype(np.float16))
    cv2.imwrite(f'{out}/depth.png', (d * 255).astype(np.uint8))
    print('prep', src, up.shape)

def graded(d):                            # the upscaled still through the film's grade, cached beside it
    p = f'{d}/graded.png'
    if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(f'{d}/up.png'):
        from grade import grade
        up = cv2.cvtColor(cv2.imread(f'{d}/up.png'), cv2.COLOR_BGR2RGB)
        cv2.imwrite(p, cv2.cvtColor(grade(up), cv2.COLOR_RGB2BGR))
    return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)

def render(d, fr, dur=3.0, fps=60, move='dolly', amt=1.0, cx=0.5, cy=0.5, zoom=1.0, blur=0.0, ease='lin'):
    """Camera moves (amt scales them): dolly (push in), pull, truckL/truckR (sideways with a little push),
    rise/sink (vertical), orbit. ease 'lin' moves at constant speed (a shot cut into the middle of a move),
    'smooth' starts and stops at rest."""
    up = graded(d)
    dep = np.load(f'{d}/depth.npy').astype(np.float32)
    Hs, Ws = up.shape[:2]
    ch = Hs / zoom; cw = ch * W / H
    if cw > Ws: cw = Ws; ch = cw * H / W
    x0 = np.clip(cx * Ws - cw / 2, 0, Ws - cw); y0 = np.clip(cy * Hs - ch / 2, 0, Hs - ch)
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    sx0 = (x0 + gx * (cw / W)).astype(np.float32); sy0 = (y0 + gy * (ch / H)).astype(np.float32)
    ccx, ccy = x0 + cw / 2, y0 + ch / 2
    def cam(p):
        tx = ty = dz = 0.0
        if move == 'dolly': dz = p * 0.10 * amt
        elif move == 'pull': dz = -p * 0.10 * amt
        elif move == 'truckL': tx = p * 0.045 * amt; dz = p * 0.03 * amt
        elif move == 'truckR': tx = -p * 0.045 * amt; dz = p * 0.03 * amt
        elif move == 'rise': ty = p * 0.04 * amt; dz = p * 0.03 * amt
        elif move == 'sink': ty = -p * 0.04 * amt; dz = p * 0.03 * amt
        elif move == 'orbit': tx = p * 0.05 * amt; dz = -abs(p) * 0.02 * amt + p * 0.05 * amt
        return tx, ty, dz
    def warp(p, base):        # backward warp: the sample position depends on the depth there
        tx, ty, dz = cam(p)
        sx, sy = sx0.copy(), sy0.copy()
        for _ in range(3):
            dd = cv2.remap(dep, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            k = 1.0 / (base * (1.0 + dz * (0.35 + 0.65 * dd)))
            par = 0.25 + 0.75 * dd
            sx = (ccx + (sx0 - ccx) * k - tx * cw * par).astype(np.float32)
            sy = (ccy + (sy0 - ccy) * k - ty * ch * par).astype(np.float32)
        return sx, sy
    # push in just enough that the moving window never samples outside the photo
    ax, ay = min(ccx, Ws - ccx) - 1, min(ccy, Hs - ccy) - 1
    base = 1.0
    for p in (-0.5, -0.25, 0.0, 0.25, 0.5):
        sx, sy = warp(p, 1.0)
        base = max(base, np.abs(sx - ccx).max() / ax, np.abs(sy - ccy).max() / ay)
    base *= 1.004
    os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    N = int(round(dur * fps))
    for i in range(N):
        q = i / max(1, N - 1)
        sx, sy = warp((q * q * (3 - 2 * q) if ease == 'smooth' else q) - 0.5, base)
        f = cv2.remap(up, sx, sy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        if blur > 0.3: f = cv2.GaussianBlur(f, (0, 0), blur)
        cv2.imwrite(f'{fr}/{i:04d}.jpg', cv2.cvtColor(f, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
    return N

if __name__ == '__main__':
    if sys.argv[1] == 'prep': prep(sys.argv[2], sys.argv[3])
