"""Every frame of the film, small: looks for jumps, frozen frames and flashes. python check_motion.py <work>"""
import os, sys, numpy as np, time
os.environ['SCALE'] = '.15'; import film as F
f = F.Film(sys.argv[1], .15); a = []; t0 = time.time(); n = int(F.DUR*60)
for j in range(n): a.append(f.img(j/60, 1)[::2, ::2].astype(np.float32).mean(2)/255)
a = np.stack(a); l = a.mean((1, 2)); d = np.abs(np.diff(a, axis=0)).mean((1, 2)); m = np.array([np.median(np.r_[d[max(0, i-4):i], d[i+1:i+5]]) for i in range(len(d))])
j = [i for i in np.argsort(-d/(m+.004))[:14]]; print(f'{time.time()-t0:.0f} s'); print('sharpest one-frame changes (time, change, x its neighbours):', [(round((i+1)/60, 2), round(float(d[i]), 3), round(float(d[i]/(m[i]+.004)), 1)) for i in sorted(j)])
print('frozen frames:', int((d < 1e-4).sum()), ' darkest', round(float(l.min()), 3)); up = []; i = 0      # a flash: brightness up by a tenth and back down inside a second
hi = [k for k in range(3, n) if l[k]-l[max(0, k-12):k].min() > .10]; g = [hi[0]] if hi else []
for k in hi: g.append(k) if k-g[-1] > 12 else None
print('bright rises:', [round(k/60, 2) for k in g])
