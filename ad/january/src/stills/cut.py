"""python cut.py <pictures> <work> [id …]   Cuts the people out (picture + matte) so the gold line can pass behind them: work/cut/SL-xxx.webp"""
import sys, os, glob, numpy as np, cv2
pics, work = sys.argv[1:3]; ids = [int(x) for x in sys.argv[3:]] or [int(os.path.basename(p)[3:6]) for p in glob.glob(f'{work}/matte/SL-*.png')]; os.makedirs(f'{work}/cut', exist_ok=True)
for i in ids:
    o = f'{work}/cut/SL-{i:03d}.webp'; m = f'{work}/matte/SL-{i:03d}.png'
    if os.path.exists(o) or not os.path.exists(m): continue
    u = f'{work}/up/SL-{i:03d}.png'; im = cv2.imread(u if os.path.exists(u) else f'{pics}/SL-{i:03d}.png'); a = cv2.resize(cv2.imread(m, 0), im.shape[1::-1], interpolation=cv2.INTER_CUBIC); cv2.imwrite(o, np.dstack([im, a]), [cv2.IMWRITE_WEBP_QUALITY, 92]); print(i, end=' ', flush=True)
