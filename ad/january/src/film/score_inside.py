"""python score_inside.py events.json out.wav   The soundtrack of the big film: whooshes sit on the doorways, the hit sits on the landing."""
import sys, json, numpy as np
from music import *
e = json.load(open(sys.argv[1])); D, T1, T2 = e['dur'], e['T1'], e['T2']; dv = e['dive']
if not e['worlds']: plan, rings, hits, ris = [(0, 2, 0), (2, 5.2, 1)], (0, 2, 4), (), ()
else:
    n = e['worlds']; plan = ([(0, 2, 0), (2, 4, 1), (4, 6, 2), (6, dv, 1)] if dv == 8 else [(0, 2, 0), (2, dv, 1)]) + ([(dv, dv+8, 2)] if n > 4 else []) + [(dv+(8 if n > 4 else 0), T1-(4 if n > 1 else 0), 3)] + ([(T1-4, T1, 4)] if n > 1 else []) + [(T1, T2, -1), (T2, D-2, 3)]
    rings, hits, ris = (0., 2., 4., D-1.9) if dv == 8 else (0., D-1.9), (T2,), ((dv-1.8, 1.8), (T1-.2, T2-T1+.2))
w = [dict(t=t, d=.9, peak=.6, g=.40, pan=(-.7, .7) if i % 2 else (.7, -.7)) for i, t in enumerate(e['doors'])] + ([dict(t=T2-.05, d=T2-T1+.4, peak=.93, g=.75, hi=7600)] if e['worlds'] else [])
x = score(D, 120., seed=4, plan=plan, whooshes=w, hits=hits, risers=ris, ring_at=rings, prog='A'); save(sys.argv[2], x); print('LUFS', round(lufs(x), 2), 'peak', round(float(20*np.log10(abs(x).max())), 2))
