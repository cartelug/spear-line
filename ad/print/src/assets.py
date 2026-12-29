"""Prepares the photographs for print: x2 upscaled JPEGs, and people cut out with soft edges.
  uv run --with opencv-python-headless --with numpy python src/assets.py <upscaled-dir> <matte-dir> [stem ...]
Upscaling is ../name-it/src/living.py (Real-ESRGAN x2); mattes are BiRefNet-lite (MIT). Both run outside this folder."""
import sys, os, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'assets')
UP, MATTE = sys.argv[1:3]
EXTEND = {'26-rooftop-social': 1500, '43-dust-pickup': 400, '27-property-visit': 400, '200-lake-run': 400, '244-night-terrace': 640, '264-workshop': 260}        # px of extra sky above the photo (at x2)
SKY = {'26-rooftop-social': (116, 84, 78), '244-night-terrace': (38, 24, 12), '264-workshop': (24, 26, 27)}     # BGR the sky settles to at the top
FEATHER = {'26-rooftop-social': 220, '244-night-terrace': 300}
LIFT = {'244-night-terrace': .74}        # gamma: opens up a dark picture for print
CUTS = {'59-city-call', '32-cargo-strapping', '24-site-materials', '36-market-vendor', '43-dust-pickup', '60-market-laugh', '62-records-desk', '25-track-sunrise', '26-rooftop-social', '200-lake-run', '264-workshop'}

FRONT = {'264-workshop': [(0, 0, 650, 1024), (925, 566, 1165, 1024)]}      # only these parts stand in front of the line (pixels of the 1536 x 1024 original)

def box(a, r): return cv2.boxFilter(a, -1, (2*r+1, 2*r+1), borderType=cv2.BORDER_REFLECT)
def guided(I, p, r, eps):                   # edge-aware refinement of the matte against the photo
    mI, mp = box(I, r), box(p, r)
    a = (box(I*p, r) - mI*mp) / (box(I*I, r) - mI*mI + eps); b = mp - a*mI
    return box(a, r)*I + box(b, r)
def foreground(img, a, r):                  # blur-fusion estimate, so no background colour rides on the edge
    a3 = a[..., None]
    F = box(img*a3, r) / (box(a, r)[..., None] + 1e-5); B = box(img*(1-a3), r) / (box(1-a, r)[..., None] + 1e-5)
    return np.clip(F + a3*(img - a3*F - (1-a3)*B), 0, 1)

def one(stem):
    im = cv2.imread(f'{UP}/{stem}.png')
    if stem in LIFT: im = cv2.LUT(im, (255*(np.arange(256)/255)**LIFT[stem] + .5).astype(np.uint8))
    ext = EXTEND.get(stem, 0)
    out = im
    if ext:                                 # grow the sky: a smooth wash of the top edge's own colour, feathered into the photo
        w = im.shape[1]; row = im[:60].astype(np.float32).mean(0)
        row = cv2.GaussianBlur(np.hstack([row[::-1].T, row.T, row[::-1].T]).reshape(3, -1).T[None], (0, 0), w / 5)[0, w:2*w]
        out = np.repeat(row[None], ext + im.shape[0], 0); f = FEATHER.get(stem, 150)
        up = np.clip((ext - np.arange(ext)) / (0.8*ext), 0, 1)[:, None, None]; up = up*up*(3 - 2*up)
        out[:ext] = out[:ext]*(1 - up) + np.array(SKY.get(stem, row.mean(0)), np.float32)*up
        ramp = np.clip(np.arange(im.shape[0]) / f, 0, 1); ramp = (ramp*ramp*(3 - 2*ramp))[:, None, None]
        out[ext:] = out[ext:]*(1 - ramp) + im*ramp
        out = np.clip(out + np.random.default_rng(1).normal(0, 1.6, out.shape[:2] + (1,)), 0, 255).astype(np.uint8)
    cv2.imwrite(f'{OUT}/photos/{stem}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 86, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
    mp = f'{MATTE}/{stem}.png'
    if stem in CUTS and os.path.exists(mp):
        img = im.astype(np.float32) / 255
        a = cv2.resize(cv2.imread(mp, 0), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        if stem in FRONT:
            keep = np.zeros_like(a)
            for x0, y0, x1, y1 in FRONT[stem]: keep[2*y0:2*y1, 2*x0:2*x1] = 1
            a = a*cv2.GaussianBlur(keep, (0, 0), 6)
        a = cv2.GaussianBlur(a, (0, 0), 2.0)
        a = np.clip(guided(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), a, 6, 1e-4), 0, 1)
        a = np.clip((a - 0.12) / 0.76, 0, 1)
        fg = foreground(img, a, 24)
        rgba = np.dstack([fg, a]); rgba[a == 0] = 0
        if ext: rgba = np.vstack([np.zeros((ext, im.shape[1], 4), np.float32), rgba])
        cv2.imwrite(f'{OUT}/cuts/{stem}.webp', (rgba*255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 90])
    return stem, out.shape

if __name__ == '__main__':
    stems = sys.argv[3:] or sorted(f[:-4] for f in os.listdir(UP) if f.endswith('.png') and f != 't04.png')
    with ProcessPoolExecutor(4) as ex:
        for s in ex.map(one, stems): print(*s)
