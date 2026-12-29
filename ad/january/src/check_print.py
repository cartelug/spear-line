"""python check_print.py <"Spear Line January" folder>
Opens every finished still: size, bleed, fonts, photo sharpness, and where each QR code really goes.
The look() of ad/print/src/check.py does the PDFs, so both packs are held to the same rules."""
import glob, os, sys, importlib.util
import cv2, zxingcpp
root = os.path.abspath(sys.argv[1]); spec = importlib.util.spec_from_file_location('c', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../print/src/check.py')); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
LINK = 'https://wa.me/256708735878'; bad = n = codes = 0
SIZE = {'post': (1080, 1350), 'status': (1080, 1920)}
WITH_CODE = lambda f: '/Posters/poster' in f or 'screen' in f or 'calendar-2027' in f or 'flyer-campaign-back' in f
c.NO_QR += ('calendar-january', 'flyer-campaign p1')
for f in sorted(glob.glob(root + '/P*/*.pdf')):
    for name, size, dpi, b in c.look(f): n += 1; bad += bool(b); codes += not name.startswith(c.NO_QR); print(f'{name:32}{size:20}{dpi:16}{"; ".join(b) or "ok"}')
for f in sorted(glob.glob(root + '/*/*.jpg')):
    f = f.replace('\\', '/'); im = cv2.imread(f); h, w = im.shape[:2]; b = []; n += 1; k = os.path.basename(f)
    for s, wh in SIZE.items():
        if f' - {s}.' in k and (w, h) != wh: b.append(f'{w}x{h}')
    q = zxingcpp.read_barcodes(im[:, :, ::-1].copy())
    if WITH_CODE(f) and not q: b.append('QR code does not read')
    if any(not x.text.startswith(LINK) for x in q): b.append('QR code goes to the wrong place: ' + q[0].text)
    codes += len(q); bad += bool(b)
    if b or q: print(f'{k:40}{w}x{h}   {"; ".join(b) or "ok, opens " + q[0].text[:46]}')
for f in sorted(glob.glob(root + '/Stickers/*.webp')):
    im = cv2.imread(f, -1); n += 1; b = [x for x, y in (('size', im.shape[:2] != (512, 512)), ('no clear background', im.shape[2] != 4), ('over 100 KB', os.path.getsize(f) > 1e5)) if y]; bad += bool(b)
    if b: print(os.path.basename(f), '; '.join(b))
print(f'{n} pages and pictures, {codes} QR codes,', 'all fine' if not bad else f'{bad} need a look'); sys.exit(bool(bad))
