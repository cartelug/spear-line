"""python repair.py <pictures> <work>   Two small repairs, saved as work/fixed/SL-xxx.png (the originals are not touched).
  SL-376  brown and yellow bottles on the shelf could be read as alcohol: replaced by the shelf's own sacks, carton and tin
  SL-073  a scuffed patch on the shirt that looks like the rest of a badge"""
import sys, os, numpy as np, cv2
pics, work = sys.argv[1:3]; os.makedirs(f'{work}/fixed', exist_ok=True); rng = np.random.default_rng(3); K = 1672/1500
def fill(im, m, grow=7, s=4, grain=2.6):
    """Smooth colour from the surroundings, plus a little of the wall's own grain."""
    m = cv2.dilate(m, np.ones((2*grow+1,)*2, np.uint8)); h, w = m.shape; q = cv2.resize(im, (w//s, h//s), interpolation=cv2.INTER_AREA); qm = (cv2.resize(m, (w//s, h//s), interpolation=cv2.INTER_AREA) > 0).astype(np.uint8)
    f = cv2.resize(cv2.GaussianBlur(cv2.inpaint(q, qm, 6, cv2.INPAINT_TELEA), (0, 0), 2.2), (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    n = cv2.GaussianBlur(rng.normal(0, 1, (h, w, 1)).astype(np.float32), (0, 0), .8)[..., None]*grain*2.2 + cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 9)[..., None]*22
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5)[..., None]; return np.clip(im*(1-a) + (f+n)*a, 0, 255).astype(np.uint8)
def paste(im, src, poly, x, base, scale=1., flip=False, keep=None):
    """Copy the object inside poly to stand with its left edge at x on the line base."""
    p = (np.array(poly, np.float32)*K); x0, y0 = np.floor(p.min(0)).astype(int)-6; x1, y1 = np.ceil(p.max(0)).astype(int)+6; m = np.zeros((y1-y0, x1-x0), np.float32); cv2.fillPoly(m, [np.int32((p-[x0, y0])*16)], 1., cv2.LINE_AA, 4); m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3))), (0, 0), .9)
    o = src[y0:y1, x0:x1].astype(np.float32); o, m = [cv2.resize(v, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC) for v in (o, m)]
    if flip: o, m = o[:, ::-1], m[:, ::-1]
    h, w = m.shape; X, Y = int(x*K-6*scale), int(base*K-h+6*scale); A = np.zeros(im.shape[:2], np.float32); O = im.astype(np.float32); A[Y:Y+h, X:X+w] = m; O[Y:Y+h, X:X+w] = o
    sh = cv2.GaussianBlur(np.roll(np.roll(A, 5, 0), 5, 1), (0, 0), 7)*.42
    if keep is not None: A = A*(1-keep); sh = sh*(1-keep)
    out = im*(1-sh[..., None]); return np.clip(out*(1-A[..., None]) + O*A[..., None], 0, 255).astype(np.uint8)
def rect(shape, *rs):
    m = np.zeros(shape[:2], np.uint8)
    for r in rs: cv2.fillPoly(m, [np.int32(np.array(r, np.float32)*K)], 1)
    return m
s = cv2.imread(f'{pics}/SL-376.png'); im = s.copy()
bottles = rect(s.shape, [(488, 436), (604, 440), (603, 572), (486, 572)], [(92, 618), (232, 620), (233, 672), (208, 678), (206, 748), (91, 748)], [(311, 788), (452, 784), (453, 922), (322, 922), (303, 885), (302, 850)], [(630, 957), (704, 957), (712, 1102), (645, 1102), (622, 1062)])
im = fill(im, bottles, 5)
sharp = cv2.GaussianBlur(cv2.dilate(rect(s.shape, [(476, 440), (483, 440), (483, 571), (476, 571)], [(604, 455), (612, 455), (612, 571), (604, 571)]), np.ones((1, 1), np.uint8)).astype(np.float32), (0, 0), 1)[..., None]; im = np.clip(im*(1-sharp) + s*sharp, 0, 255).astype(np.uint8)
carton = [(207, 677), (229, 675), (312, 682), (315, 690), (311, 747), (209, 749), (206, 700)]
sackB = [(362, 1200), (366, 1175), (385, 1155), (412, 1148), (424, 1140), (458, 1138), (462, 1148), (500, 1152), (524, 1172), (534, 1200), (532, 1226), (512, 1246), (470, 1252), (410, 1252), (376, 1240), (364, 1222)]
sackC = [(188, 540), (192, 520), (208, 508), (240, 500), (280, 497), (310, 498), (326, 510), (334, 528), (346, 534), (357, 552), (350, 562), (336, 560), (330, 569), (290, 571), (220, 571), (194, 566)]
tin = [(487, 862), (500, 857), (530, 857), (543, 862), (543, 918), (530, 923), (500, 923), (487, 918)]
im = paste(im, s, carton, 487, 571, 1.08, True)
im = paste(im, s, sackB, 88, 749, .72, False, rect(s.shape, [(207, 677), (229, 675), (312, 682), (311, 749), (209, 749)]).astype(np.float32))
im = paste(im, s, sackC, 314, 924, .86, True)
im = paste(im, s, tin, 648, 1101, 1.12, True)
cv2.imwrite(f'{work}/fixed/SL-376.png', im)
s = cv2.imread(f'{pics}/SL-073.png'); h, w = s.shape[:2]; x0, y0, k = .70*w, .40*h, .25*w/700; m = np.zeros((h, w), np.uint8); cv2.ellipse(m, (int(x0+350*k), int(y0+335*k)), (int(44*k), int(32*k)), 15, 0, 360, 1, -1); cv2.imwrite(f'{work}/fixed/SL-073.png', fill(s, m, 1, 2, 1.0))
