"""python mosaic_prep.py <pictures-dir> <work-dir>   Makes work/mosaic/: atlas.jpg (all 400 pictures as 156x278 tiles), and digits.npy (distance to the edge of the number, 1080x1920)."""
import sys, os, json, numpy as np, cv2, subprocess
from PIL import Image, ImageOps
P, W = sys.argv[1:3]; O = f'{W}/mosaic'; os.makedirs(O, exist_ok=True); H = os.path.dirname(os.path.abspath(__file__))
TW, TH, COLS = 156, 278, 26
def keyed(im):
    """The green-screen people get a warm gold background."""
    a = np.asarray(im, np.float32); g = a[:, :, 1]-np.maximum(a[:, :, 0], a[:, :, 2]); k = np.clip((g-18)/60, 0, 1)[:, :, None]; b = a.copy(); b[:, :, 1] = np.minimum(b[:, :, 1], np.maximum(b[:, :, 0], b[:, :, 2])*1.04)
    y = np.linspace(0, 1, a.shape[0])[:, None, None]; bg = np.array([250, 190, 96])*(1-y)+np.array([226, 132, 26])*y; return Image.fromarray((b*(1-k)+bg*k).astype(np.uint8))
if not os.path.exists(f'{O}/atlas.jpg'):
    A = Image.new('RGB', (COLS*TW, 16*TH))
    for i in range(400):
        im = Image.open(f'{P}/SL-{i+1:03d}.png').convert('RGB'); im.draft('RGB', (TW*3, TH*3)); w, h = im.size; k = 'ok'
        im = ImageOps.fit(im, (TW, TH), Image.LANCZOS, centering=(.5, .42))
        if 52 <= i <= 67: im = keyed(im)
        A.paste(im, ((i % COLS)*TW, i//COLS*TH))
    A.save(f'{O}/atlas.jpg', quality=93); print('atlas', A.size)
S = 4; a = cv2.imread(f'{W}/spr/digits.png', cv2.IMREAD_UNCHANGED)[:, :, 3]; m = json.load(open(f'{W}/spr/sprites.json'))['digits']; k = m['k']; X, Y = 148-m['m'], 322-m['m']   # the digits sprite's place on screen
big = np.zeros((1920*S, 1080*S), np.uint8); b = cv2.resize(a, None, fx=S/k, fy=S/k, interpolation=cv2.INTER_CUBIC); big[Y*S:Y*S+b.shape[0], X*S:X*S+b.shape[1]] = b
ins = big > 127; q = ins.astype(np.uint8); d = (cv2.distanceTransform(q, cv2.DIST_L2, 5)-cv2.distanceTransform(1-q, cv2.DIST_L2, 5))/S; np.save(f'{O}/digits.npy', cv2.resize(d, (1080, 1920), interpolation=cv2.INTER_AREA).astype(np.float32)); y, x = np.where(ins); print('number box', x.min()/S, y.min()/S, x.max()/S, y.max()/S)
