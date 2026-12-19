"""Green-screen key for the caller (Mixkit 28286). key(frame uint8 RGB) -> (despilled RGB float 0..1, alpha float 0..1)."""
import numpy as np, cv2

def key(f, t0=0.06, t1=0.20):
    x = f.astype(np.float32) / 255.0
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    gr = g - np.maximum(r, b)                       # how green a pixel is
    a = 1.0 - np.clip((gr - t0) / (t1 - t0), 0, 1)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))   # close pinholes in the screen
    a = cv2.GaussianBlur(a, (3, 3), 0)                                     # and soften the edge by a pixel
    g2 = np.minimum(g, np.maximum(r, b) * 1.02)     # despill: green can't exceed the brighter of red and blue
    return np.stack([r, g2, b], -1), a
