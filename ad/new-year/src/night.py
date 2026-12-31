"""python night.py <pictures-dir> <work-dir>   Turns the ten day pictures into parts that can be lit at night (skips what is there).
  work/ny/SL-xxx-n.png   R,G: which way each surface faces (from depth and fine texture), B: how near it is, A: 1 - sky
Needs work/depth from ../../january/src/prep.py."""
import sys, os, numpy as np, cv2
PIC, W = sys.argv[1:3]; os.makedirs(f'{W}/ny', exist_ok=True)
# the horizon, as a part of the height at the left and right edge: nothing under it is sky (far hills, white lorries)
SKY = {73: (.342, .342), 69: (.278, .278), 97: (.435, .200), 365: None, 99: None, 351: None, 16: (.148, .131)}; IN = [382, 124, 206]
def box(a, r): return cv2.blur(a, (2*r+1, 2*r+1), borderType=cv2.BORDER_REFLECT)
def guided(I, p, r, eps):
    mI, mp = box(I, r), box(p, r); a = (box(I*p, r)-mI*mp)/(box(I*I, r)-mI*mI+eps); return box(a, r)*I+box(mp-a*mI, r)
def source(i):
    f = f'{W}/fixed/SL-{i:03d}.png'; return cv2.imread(f if os.path.exists(f) else f'{PIC}/SL-{i:03d}.png')
for i in list(SKY)+IN:
    out = f'{W}/ny/SL-{i:03d}-n.png'
    if os.path.exists(out) and '-f' not in sys.argv: continue
    im = source(i); h, w = im.shape[:2]; d = cv2.resize(cv2.imread(f'{W}/depth/SL-{i:03d}.png', -1).astype(np.float32)/65535, (w, h)); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)/255; f = im.astype(np.float32)/255
    if i in SKY:
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); s, v = hsv[..., 1]/255., hsv[..., 2]/255.; blue = f[..., 0]-f[..., 2]
        soft = cv2.GaussianBlur(np.abs(g-cv2.GaussianBlur(g, (0, 0), 3)), (0, 0), 3)
        c = ((d < .16) & (v > .52) & (blue > -.06) & (s < .55) & (soft < .05)).astype(np.uint8); c = cv2.morphologyEx(c, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, lab = cv2.connectedComponents(c); top = np.unique(lab[:14]); sky = np.isin(lab, top[top > 0]); big = np.isin(lab, [k for k in range(1, n) if (lab == k).sum() > 260 and np.where(lab == k)[0].mean() < h*.42]); m = (sky | big).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); m = cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32); m = np.clip(guided(g, m, 7, 2e-4), 0, 1); m = np.clip((m-.12)/.62, 0, 1)
        if SKY[i]: a, b = SKY[i]; m *= np.clip((np.linspace(a, b, w)[None]*h-np.arange(h)[:, None])/(.012*h)+.5, 0, 1).astype(np.float32)
    else: m = np.zeros((h, w), np.float32)
    dd = cv2.bilateralFilter(d, 9, .06, 5); dd = cv2.GaussianBlur(dd, (0, 0), 2.2); k = h*.55; nx, ny = -cv2.Sobel(dd, cv2.CV_32F, 1, 0, ksize=3)/8*k, -cv2.Sobel(dd, cv2.CV_32F, 0, 1, ksize=3)/8*k
    t = cv2.GaussianBlur(g, (0, 0), 1.1)-cv2.GaussianBlur(g, (0, 0), 7); nx -= cv2.Sobel(t, cv2.CV_32F, 1, 0, ksize=3)*1.5; ny -= cv2.Sobel(t, cv2.CV_32F, 0, 1, ksize=3)*1.5
    q = np.sqrt(nx*nx+ny*ny+1); nx, ny = nx/q, ny/q
    a = np.stack([d, ny*.5+.5, nx*.5+.5, 1-m], -1); cv2.imwrite(out, (np.clip(a, 0, 1)*255+.5).astype(np.uint8)); print(i, f'sky {m.mean():.2f}', flush=True)
