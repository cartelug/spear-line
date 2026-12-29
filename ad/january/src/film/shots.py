"""python shots.py <work> <cut> <out.jpg> <columns> t t t ...   Full-size frames side by side, for a close look."""
import sys, numpy as np, cv2; import inside as I
w, cut, out, cols = sys.argv[1:5]; f = I.Film(w, cut, 1.); f.load(); ims = []
for t in map(float, sys.argv[5:]):
    a = I.frame_array(f.st, f.frame(t))[:, :, ::-1].copy(); cv2.putText(a, f'{t:.2f}', (900, 60), 0, 1.2, (255, 0, 255), 3); ims.append(a)
c = int(cols); r = np.vstack([np.hstack(ims[i:i+c]) for i in range(0, len(ims), c)]); k = min(1, 2000/r.shape[1]); cv2.imwrite(out, cv2.resize(r, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
