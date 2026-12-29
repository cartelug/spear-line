"""12 WhatsApp stickers, 512 x 512 WebP, clear background, under 100 KB each.
  python stickers.py cut <pictures> <work>      takes the person off the green screen
  node   stickers.mjs <work>                    adds the words and the logo
  python stickers.py finish <work> <out-dir>    white edge, size, and a 96 x 96 tray icon"""
import sys, os, json, numpy as np, cv2
S = [(57, 'Send the list.', (4, 2, 98, 62), 'gold'), (55, 'Eleven tonnes?', (2, 5, 98, 64), 'navy'), (56, 'Still talking.', (14, 2, 82, 47), 'gold'), (53, 'Name it.', (1, 5, 99, 60), 'navy'),
     (58, 'Empty. Again.', (4, 5, 96, 60), 'gold'), (60, 'How many?', (4, 16, 96, 81), 'navy'), (61, 'On my way.', (6, 0, 90, 52), 'gold'), (62, 'This big.', (1, 9, 99, 56), 'navy'),
     (63, 'I will wait.', (17, 0, 83, 47), 'gold'), (64, 'Where to?', (18, 4, 90, 50), 'navy'), (66, 'One more.', (3, 3, 90, 58), 'gold'), (67, 'In writing, please.', (12, 2, 92, 60), 'navy')]
def key(im):
    """Green screen to alpha, with the green taken out of the edges."""
    f = im.astype(np.float32)/255; b, g, r = cv2.split(f); d = g-np.maximum(r, b); a = 1-np.clip((d-.06)/.26, 0, 1); a = cv2.GaussianBlur(a, (0, 0), .8); g2 = np.minimum(g, np.maximum(r, b)*1.02+.0); n, L, st, _ = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8)); big = np.isin(L, [i for i in range(1, n) if st[i, 4] > 4000]); a = a*cv2.dilate(big.astype(np.uint8), np.ones((5, 5)))
    return np.dstack([b, g2, r, np.clip((a-.12)/.80, 0, 1)])
if sys.argv[1] == 'cut':
    pics, work = sys.argv[2:4]; o = f'{work}/stickers'; os.makedirs(o, exist_ok=True); J = []
    for i, w, (x0, y0, x1, y1), tone in S:
        c = key(cv2.imread(f'{pics}/SL-{i:03d}.png')); h, W = c.shape[:2]; c = c[int(y0/100*h):int(y1/100*h), int(x0/100*W):int(x1/100*W)]; m = c[..., 3] > .1; ys, xs = np.where(m); c = c[ys.min():ys.max()+1, xs.min():xs.max()+1]; n = f'{len(J)+1:02d}'; cv2.imwrite(f'{o}/{n}-cut.png', (c*255).astype(np.uint8)); J.append(dict(id=n, words=w, tone=tone, w=c.shape[1], h=c.shape[0]))
    json.dump(J, open(f'{o}/stickers.json', 'w', encoding='utf8'))
else:
    work, out = sys.argv[2:4]; os.makedirs(out, exist_ok=True)
    for s in json.load(open(f'{work}/stickers/stickers.json', encoding='utf8')):
        p = cv2.imread(f'{work}/stickers/{s["id"]}-page.png', cv2.IMREAD_UNCHANGED).astype(np.float32)/255; a = p[..., 3]; r = 17; e = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))); e = np.clip((cv2.GaussianBlur(e, (0, 0), 3)-.35)/.3, 0, 1)
        rgb = p[..., :3]*a[..., None]+(1-a[..., None]); im = np.dstack([rgb*e[..., None], e]); im = cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA); al = im[..., 3:]; im = np.dstack([im[..., :3]/np.maximum(al, 1e-4), al]); im = (np.clip(im, 0, 1)*255+.5).astype(np.uint8)
        name = s['words'].lower().rstrip('.?').replace(',', '').replace('. ', '-').replace(' ', '-'); f = f'{out}/{s["id"]}-{name}.webp'
        for q in range(92, 40, -4):
            cv2.imwrite(f, im, [cv2.IMWRITE_WEBP_QUALITY, q])
            if os.path.getsize(f) < 98000: break
        print(f'{os.path.basename(f):32s} {os.path.getsize(f)//1024} KB  quality {q}')
        if s['id'] == '01': cv2.imwrite(f'{out}/tray-icon-96.png', cv2.resize(im, (96, 96), interpolation=cv2.INTER_AREA))
