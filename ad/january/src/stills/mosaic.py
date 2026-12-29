"""python mosaic.py <pictures> <work>   The 400 pictures as one gold sheet, to fill the number with: work/mosaic/sheet-big.jpg (print) and sheet-small.jpg (screen)."""
import sys, os, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
pics, work = sys.argv[1:3]; SKIP = (120, 183, 241, 376, *range(53, 69)); rng = np.random.default_rng(2027); ids = [i for i in rng.permutation(np.arange(1, 401)) if i not in SKIP]
def tile(i, w, h):
    im = cv2.imread(f'{pics}/SL-{i:03d}.png', cv2.IMREAD_REDUCED_COLOR_2); H, W = im.shape[:2]; c = min(W, H*w/h); r = c*h/w; x, y = (W-c)/2, (H-r)*.35; im = cv2.resize(im[int(y):int(y+r), int(x):int(x+c)], (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    g = im@np.float32([.11, .59, .30]); lo, hi = np.percentile(g, (3, 97)); t = np.clip((g-lo)/max(hi-lo, .1), 0, 1)[..., None]; dark, mid, light = [np.float32(c)[::-1]/255 for c in ((150, 84, 16), (240, 158, 52), (255, 224, 170))]
    gold = np.where(t < .5, dark+(mid-dark)*t*2, mid+(light-mid)*(t*2-1)); return np.clip(gold*.74+im*.26*1.15, 0, 1)      # bright enough everywhere to read as one gold number
def sheet(name, w, h, nx, ny):
    with ThreadPoolExecutor(3) as ex: T = list(ex.map(lambda i: tile(i, w, h), ids[:min(len(ids), nx*ny)]))
    S = np.vstack([np.hstack([T[(j*nx+i) % len(T)] for i in range(nx)]) for j in range(ny)]); cv2.imwrite(f'{work}/mosaic/{name}.jpg', (S*255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(name, S.shape)
sheet('sheet-big', 108, 192, 33, 14); sheet('sheet-small', 40, 71, 33, 14)
import json      # the 31 pictures of the January calendar, small enough for its circles: work/mosaic/SL-….jpg
for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../plan.json'), encoding='utf8'))['days']:
    im = cv2.imread(f"{pics}/{d['shot']}.png"); k = 640/min(im.shape[:2]); cv2.imwrite(f"{work}/mosaic/{d['shot']}.jpg", cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
