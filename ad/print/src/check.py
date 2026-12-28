"""uv run --with pymupdf --with zxing-cpp --with numpy python src/check.py
Opens every print PDF and reports anything a print shop or a phone camera would trip over."""
import glob, os, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pymupdf, zxingcpp
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
NO_QR = ('banner', 'billboard', 'card-general p1', 'leaflet-a4-trifold p2', 'sticker'); NO_TEL = ('card-general p1', 'sticker')   # sticker digits sit on a curve
mm = lambda v: round(v / 72 * 25.4, 1)
def look(f):
    out = []
    for i, p in enumerate(pymupdf.open(f)):
        name = f'{os.path.basename(f)[:-4]} p{i + 1}'; r, t = p.rect, p.trimbox; bad = []
        if t.x0 < 8: bad.append('no bleed')
        if any(x[2] == 'Type3' or x[1] == 'n/a' for x in p.get_fonts()): bad.append('font not embedded as a real font')
        if '708 735 878' not in re.sub(r'\s+', ' ', p.get_text()) and '735' not in p.get_text() and not name.startswith(NO_TEL): bad.append('number missing')
        z = min(2200 / r.width, 8); pm = p.get_pixmap(matrix=pymupdf.Matrix(z, z))
        q = zxingcpp.read_barcodes(np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[:, :, :3].copy())
        if not q and not name.startswith(NO_QR): bad.append('QR code does not read')
        if any(not x.text.startswith('https://wa.me/256708735878') for x in q): bad.append('QR code goes to the wrong place')
        full = [im['width'] / ((im['bbox'][2] - im['bbox'][0]) / 72) for im in p.get_image_info() if im['width'] > 2000]
        out.append((name, f"{mm(t.width)} x {mm(t.height)} mm", f"photo {min(full):.0f} dpi" if full else '', bad))
    return out
if __name__ == '__main__':
    n = 0
    with ProcessPoolExecutor(4) as ex:
        for rows in ex.map(look, sorted(glob.glob('pdf/*.pdf'))):
            for name, size, dpi, bad in rows: n += bool(bad); print(f'{name:32}{size:20}{dpi:16}{"; ".join(bad) or "ok"}')
    print('all fine' if not n else f'{n} pages need a look'); sys.exit(bool(n))
