"""python masks.py <pictures-dir> <work-dir>   For the big film: things that stand in front of a doorway.
  work/fg/SL-xxx.png     their mask (white = in front)       work/plate/SL-xxx.png   the picture with them painted out, for behind"""
import sys, os, cv2, numpy as np
P, W = sys.argv[1:3]; only = sys.argv[3:]
for d in ('fg', 'plate'): os.makedirs(f'{W}/{d}', exist_ok=True)
def poly(shape, pts, blur=0):
    h, w = shape; m = np.zeros((h*2, w*2), np.uint8); cv2.fillPoly(m, [np.int32([(x/100*w*2, y/100*h*2) for x, y in pts])], 255, cv2.LINE_AA); return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255
def grab(im, region, seed, back=None, it=6):
    """Cuts out what looks like the seed area, inside the region."""
    h, w = im.shape[:2]; r = poly((h, w), region) > .5; s = poly((h, w), seed) > .5; m = np.full((h, w), cv2.GC_BGD, np.uint8); m[r] = cv2.GC_PR_BGD; m[s] = cv2.GC_FGD
    if back: m[poly((h, w), back) > .5] = cv2.GC_BGD
    ys, xs = np.where(r); y0, y1, x0, x1 = max(ys.min()-30, 0), ys.max()+30, max(xs.min()-30, 0), xs.max()+30; c = m[y0:y1, x0:x1].copy(); cv2.grabCut(im[y0:y1, x0:x1], c, None, np.zeros((1, 65)), np.zeros((1, 65)), it, cv2.GC_INIT_WITH_MASK); o = np.zeros((h, w), np.float32); o[y0:y1, x0:x1] = ((c == 1) | (c == 3)); return o
def skin(im, region, lo=(0, 34, 20), hi=(24, 220, 215)):
    h, w = im.shape[:2]; m = cv2.inRange(cv2.cvtColor(im, cv2.COLOR_BGR2HSV), lo, hi).astype(np.float32)/255*(poly((h, w), region) > .5); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3))); return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9)))
def big(m, least=400):
    n, l, st, _ = cv2.connectedComponentsWithStats((m > .5).astype(np.uint8)); keep = np.zeros(n, bool); keep[1:] = st[1:, 4] > least; return m*keep[l]
def matte(i): return cv2.imread(f'{W}/matte/SL-{i:03d}.png', 0).astype(np.float32)/255
def smooth(m, im, r=6, eps=2e-4):
    I = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)/255; b = lambda a: cv2.blur(a, (2*r+1, 2*r+1)); mI, mp = b(I), b(m); a = (b(I*m)-mI*mp)/(b(I*I)-mI*mI+eps); return np.clip(((b(a)*I+b(mp-a*mI))-.12)/.76, 0, 1)
def fill(im, m):
    """Paints the masked area out, coarse to fine, from what surrounds it."""
    k = cv2.dilate((m > .05).astype(np.uint8), np.ones((9, 9))); a = im.astype(np.float32); pyr = [(a*(1-k[:, :, None]), (1-k).astype(np.float32))]
    while min(pyr[-1][1].shape) > 6: c, w = pyr[-1]; s = (max(1, c.shape[1]//2), max(1, c.shape[0]//2)); pyr.append((cv2.resize(c, s, interpolation=cv2.INTER_AREA), cv2.resize(w, s, interpolation=cv2.INTER_AREA)))
    c, w = pyr[-1]; f = c/np.maximum(w, 1e-3)[:, :, None]
    for c, w in reversed(pyr[:-1]): u = cv2.resize(f, (w.shape[1], w.shape[0]), interpolation=cv2.INTER_CUBIC); q = np.clip(w, 0, 1)[:, :, None]; f = np.where(q > .02, c/np.maximum(q, 1e-3), 0)*np.minimum(q*1.0, 1)+u*(1-np.minimum(q, 1))
    e = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 2)[:, :, None]; return np.clip(a*(1-e)+f*e, 0, 255).astype(np.uint8)
def m119(im): s = im.shape[:2]; return np.maximum.reduce([poly(s, [(52.6, 10.5), (54, 8.6), (57, 8.2), (72, 12), (75.6, 13.4), (76.7, 15.5), (76.2, 22), (75, 24.6), (72.5, 25), (66, 23.8), (65.4, 25.4), (63.6, 25.6), (63, 23.6), (55, 21.2), (52.2, 19.6), (51.3, 17)]), poly(s, [(62.8, -1), (69, -1), (66.4, 9.8), (63.6, 9.4)]), poly(s, [(88.8, 66), (88.9, 62.6), (90, 60), (92, 58), (95, 56.2), (97.5, 55.7), (101, 57), (101, 76), (88, 76)])])
def m156(im): return matte(156)*np.maximum(poly(im.shape[:2], [(10, 26), (82.6, 26), (81.4, 101), (11, 101)]), 0)
def cut(im, shapes, out=9, inn=7, it=5):
    """Hand-drawn outlines, pulled onto the real edges."""
    h, w = im.shape[:2]; p = (np.maximum.reduce([poly((h, w), q) for q in shapes]) > .5).astype(np.uint8); e = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*n+1, 2*n+1)); wide, core = cv2.dilate(p, e(out)), cv2.erode(p, e(inn)); m = np.full((h, w), cv2.GC_BGD, np.uint8); m[wide > 0] = cv2.GC_PR_BGD; m[p > 0] = cv2.GC_PR_FGD; m[core > 0] = cv2.GC_FGD
    cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), it, cv2.GC_INIT_WITH_MASK); return big(((m == 1) | (m == 3)).astype(np.float32), 1500)
C130 = lambda q: [(35+x*.0869, 40+y*.0488) for x, y in q]   # outlines were read off a crop of the picture
def m130(im): return np.maximum.reduce([cut(im, [C130([(150, 318), (163, 312), (198, 370), (205, 318), (212, 310), (224, 316), (242, 357), (275, 385), (283, 425), (262, 462), (290, 500), (322, 548), (330, 640), (255, 640), (245, 540), (240, 465), (215, 445), (185, 415), (170, 385), (152, 334)]), C130([(332, 394), (338, 378), (344, 358), (362, 358), (361, 340), (372, 335), (412, 348), (405, 318), (416, 309), (430, 322), (452, 350), (470, 375), (490, 398), (518, 418), (500, 440), (440, 446), (418, 441), (390, 426), (348, 410)])], 5, 5),
    cut(im, [[(54, 76.6), (56.6, 69.8), (58.3, 67.1), (63.5, 66.7), (65, 65.4), (70.4, 62.2), (73.2, 61.7), (75.8, 61), (80, 60), (83.7, 58.7), (90, 56.6), (101, 52), (101, 101), (71, 101), (68.5, 88), (68, 82), (60, 79.6)]], 10, 12), cut(im, [[(81.8, 44.8), (79.8, 47.3), (78.9, 50), (80.2, 52.8), (81.2, 55.9), (83.7, 58.6), (90, 57), (95, 54), (96, 48), (94, 44.6), (90, 42.6), (85, 43.1)]], 14, 12)])
def m386(im): return matte(386)*poly(im.shape[:2], [(60, 46.5), (74, 47.5), (83, 44), (84.5, 34), (89, 34), (89, 57), (60, 57)])
def m187(im): return matte(187)*poly(im.shape[:2], [(56, 34), (82, 34), (82, 40), (56, 40)])
def m370(im): return big(skin(im, [(40, 67), (47, 67.6), (57, 69.4), (57, 77), (40, 77)])+skin(im, [(73, 62.5), (90, 62), (90, 73), (73, 73)]), 300)
for i, fn in ((119, m119), (156, m156), (130, m130), (386, m386), (187, m187), (370, m370)):
    if only and str(i) not in only: continue
    im = cv2.imread(f'{P}/SL-{i:03d}.png'); m = np.clip(fn(im), 0, 1); m = m if i in (119, 156, 386, 187) else smooth(cv2.GaussianBlur(m, (0, 0), .8), im)
    cv2.imwrite(f'{W}/fg/SL-{i:03d}.png', (m*255).astype(np.uint8)); up = cv2.imread(f'{W}/up/SL-{i:03d}.png'); up = im if up is None else up; cv2.imwrite(f'{W}/plate/SL-{i:03d}.png', fill(up, cv2.resize(m, (up.shape[1], up.shape[0]))), [cv2.IMWRITE_PNG_COMPRESSION, 2]); print('mask', i, round(float(m.mean()), 3))
