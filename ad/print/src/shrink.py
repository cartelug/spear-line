"""uv run --with pymupdf --with opencv-python-headless --with numpy python src/shrink.py
Chromium stores cut-outs uncompressed. This re-saves them as high-quality JPEGs with their original masks."""
import glob, os
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np, pymupdf
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def shrink(f):
    d = pymupdf.open(f); n0 = os.path.getsize(f); seen = set()
    for p in d:
        for x, sm, w, h, *_ in p.get_images(full=True):
            if not sm or x in seen or w < 1000 or 'DCT' in d.xref_get_key(x, 'Filter')[1]: continue
            seen.add(x)
            rgb = np.frombuffer(d.xref_stream(x), np.uint8).reshape(h, w, 3).astype(np.float32); a = np.frombuffer(d.xref_stream(sm), np.uint8).reshape(h, w, 1).astype(np.float32) / 255
            lo = lambda m: cv2.resize(cv2.GaussianBlur(cv2.resize(m, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), 6), (w, h))   # carry edge colours outwards, so the JPEG has no hard black border
            fill = lo(rgb * a) / np.maximum(lo(a), 1e-3)[..., None]; out = np.clip(np.where(a > 0, rgb, fill), 0, 255).astype(np.uint8)
            ok, j = cv2.imencode('.jpg', out[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
            d.update_stream(x, j.tobytes(), new=False, compress=False); d.xref_set_key(x, 'Filter', '/DCTDecode'); d.xref_set_key(x, 'DecodeParms', 'null')
    if seen: d.save(f + '.tmp', garbage=1, deflate=False)
    d.close()                               # Windows will not replace a file that is still open
    if seen: os.replace(f + '.tmp', f)
    return f, n0, os.path.getsize(f)
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex: r = list(ex.map(shrink, sorted(glob.glob('pdf/*.pdf'))))
    print(f'{sum(x[1] for x in r)/1e6:.1f} MB -> {sum(x[2] for x in r)/1e6:.1f} MB')
