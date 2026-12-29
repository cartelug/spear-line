"""python retouch.py <work-dir>   Small repairs on the enlarged pictures of the big film (run once after prep.py and patches.py):
SL-117: the badge shape on the car's tailgate is painted out, and the bank behind the car is softened in the closest view."""
import sys, os, cv2, numpy as np
W = sys.argv[1]
def spot(im, box, at, r):
    """Paints out a spot. box: what part of the picture im shows, at and r: in % of the picture."""
    h, w = im.shape[:2]; x0, y0, x1, y1 = box; c = (int((at[0]-x0)/(x1-x0)*w), int((at[1]-y0)/(y1-y0)*h)); ax = (max(2, int(r[0]/(x1-x0)*w)), max(2, int(r[1]/(y1-y0)*h))); m = np.zeros((h, w), np.uint8); cv2.ellipse(m, c, ax, 0, 0, 360, 255, -1)
    p = max(ax)*4; Y, X = slice(max(c[1]-p, 0), c[1]+p), slice(max(c[0]-p, 0), c[0]+p); im[Y, X] = cv2.inpaint(im[Y, X], m[Y, X], max(3, ax[1]//2), cv2.INPAINT_TELEA); return im
done = f'{W}/retouch.txt'
if os.path.exists(done): print('already done'); sys.exit()
for p, box in ((f'{W}/up/SL-117.png', (0, 0, 100, 100)), (f'{W}/patch/SL-117.png', (60, 43, 82, 66)), (f'{W}/patch2/SL-117.png', (66, 48.5, 78, 59))):
    im = spot(cv2.imread(p), box, (71.66, 55.78), (.36, .30))
    if 'patch2' in p:
        h, w = im.shape[:2]; q = np.float32([(0, .305), (.105, .185), (.24, .195), (.55, .245), (.645, .28), (.70, .33), (.805, .73), (.805, 1), (0, 1)])*[w, h]; m = np.zeros((h, w), np.float32); cv2.fillPoly(m, [np.int32(q)], 1.); m = cv2.GaussianBlur(m, (0, 0), 3)[:, :, None]; im = (im*m+cv2.GaussianBlur(im, (0, 0), 7)*(1-m)).astype(np.uint8)
    cv2.imwrite(p, im, [cv2.IMWRITE_PNG_COMPRESSION, 2])
open(done, 'w').write('ok')
