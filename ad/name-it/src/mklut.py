import numpy as np, colorsys, sys
N = 33
g = np.linspace(0, 1, N)
# cube order: r fastest
B, G, R = np.meshgrid(g, g, g, indexing='ij')
rgb = np.stack([R, G, B], -1).reshape(-1, 3)
def grade(rgb, strength=1.0):
    x = rgb.copy()
    L = x @ np.array([0.2126, 0.7152, 0.0722])
    # 1) filmic contrast on luminance, applied as ratio (keeps hue), plus per-channel soft S
    def curve(v):
        # smooth S around pivot .45, gentle toe and shoulder
        p = 0.45; k = 1.30
        a = np.where(v < p, p * (v / p) ** k, 1 - (1 - p) * ((1 - v) / (1 - p)) ** k)
        return a
    Lc = curve(np.clip(L, 0, 1))
    ratio = np.where(L > 1e-4, Lc / np.maximum(L, 1e-4), 1.0)
    x = x * ratio[:, None]
    x = 0.7 * x + 0.3 * curve(np.clip(x, 0, 1))
    # 2) hue-selective tweaks in HSV
    hsv = np.array([colorsys.rgb_to_hsv(*np.clip(c, 0, 1)) for c in x])
    h, s, v = hsv[:, 0], hsv[:, 1], hsv[:, 2]
    def band(h, c, w):
        d = np.minimum(np.abs(h - c), 1 - np.abs(h - c))
        return np.clip(1 - d / w, 0, 1)
    # greens -> slightly warmer olive, a touch less saturated
    wg = band(h, 0.30, 0.12)
    h = h + wg * (0.20 - h) * 0.45
    s = s * (1 - 0.32 * wg)
    # cyan/blue -> toward deep teal-navy (#0D3F5C hue ~0.56), slightly less saturated
    wb = band(h, 0.58, 0.10)
    h = h + wb * (0.555 - h) * 0.4
    s = s * (1 - 0.10 * wb)
    # orange/yellow -> toward brand gold (#EB9122 hue ~0.091), richer
    wo = band(h, 0.10, 0.07)
    h = h + wo * (0.092 - h) * 0.35
    s = s * (1 + 0.14 * wo)
    s = s * (1 + 0.06 * np.clip(1 - np.abs(v - 0.5) * 2, 0, 1))
    # reds keep, magenta/purple reduce
    wm = band(h, 0.83, 0.10)
    s = s * (1 - 0.35 * wm)
    h = np.mod(h, 1.0)
    x = np.array([colorsys.hsv_to_rgb(*c) for c in np.stack([h, np.clip(s, 0, 1), v], -1)])
    # 3) split-tone: shadows -> navy, highlights -> warm gold
    L = x @ np.array([0.2126, 0.7152, 0.0722])
    sh = np.clip(1 - L / 0.55, 0, 1) ** 1.6
    hi = np.clip((L - 0.55) / 0.45, 0, 1) ** 1.3
    x = x + sh[:, None] * np.array([-0.030, 0.006, 0.048]) + hi[:, None] * np.array([0.042, 0.016, -0.040])
    # 4) black lift with navy tint, soft highlight cap
    lift = np.array([0.010, 0.022, 0.034])
    x = lift + x * (1 - lift)
    x = np.minimum(x, 0.985 + 0.015 * x)
    out = rgb + (np.clip(x, 0, 1) - rgb) * strength
    return np.clip(out, 0, 1)
out = grade(rgb, float(sys.argv[2]) if len(sys.argv) > 2 else 1.0)
with open(sys.argv[1], 'w') as f:
    f.write('TITLE "SpearLine Gold"\nLUT_3D_SIZE %d\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n' % N)
    for c in out:
        f.write('%.6f %.6f %.6f\n' % tuple(c))
print('wrote', sys.argv[1])
