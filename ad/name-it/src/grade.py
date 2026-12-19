"""The film's grade as a lookup table. spear.cube (python3 mklut.py spear.cube) is expanded once into a full
256^3 RGB table (lut.npy, 48 MB), so grading a frame is one array lookup."""
import os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))

def _expand(cube):
    rows = [l.split() for l in open(cube) if l[:1].isdigit() or l[:1] == '-' or (l[:1] == '0')]
    rows = [r for r in rows if len(r) == 3]
    N = round(len(rows) ** (1 / 3))
    lut = np.array(rows, np.float32).reshape(N, N, N, 3)           # [b][g][r] (r fastest in the file)
    v = np.arange(256, dtype=np.float32) / 255 * (N - 1)
    i0 = np.clip(np.floor(v).astype(int), 0, N - 2); f = v - i0
    out = np.empty((256, 256, 256, 3), np.uint8)                   # indexed [r][g][b]
    R, G = np.meshgrid(np.arange(256), np.arange(256), indexing='ij')
    for b in range(256):
        rb, fb = i0[b], f[b]
        acc = 0
        for db in (0, 1):
            wb = fb if db else 1 - fb
            for dg in (0, 1):
                wg = np.where(dg, f[G], 1 - f[G])
                for dr in (0, 1):
                    wr = np.where(dr, f[R], 1 - f[R])
                    acc = acc + (wb * wg * wr)[..., None] * lut[rb + db, i0[G] + dg, i0[R] + dr]
        out[:, :, b] = np.clip(acc * 255 + 0.5, 0, 255).astype(np.uint8)
    return out

_T = None
def table():
    global _T
    if _T is None:
        p = os.path.join(HERE, 'lut.npy')
        if not os.path.exists(p):
            np.save(p, _expand(os.path.join(HERE, 'spear.cube')))
        _T = np.load(p, mmap_mode='r')
        _T = np.ascontiguousarray(_T)
    return _T

def grade(rgb):
    """uint8 HxWx3 RGB -> graded uint8 RGB."""
    t = table()
    return t[rgb[..., 0], rgb[..., 1], rgb[..., 2]]
