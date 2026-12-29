"""python sheet.py out.jpg <columns> <width of each> files…   Puts finished pieces side by side for checking."""
import sys, glob
from PIL import Image
out, n, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = [f for a in sys.argv[4:] for f in (sorted(glob.glob(a)) or [a])]
ims = [Image.open(f) for f in fs]; ims = [(i.convert('RGBA') if i.mode in ('RGBA', 'LA', 'P') else i.convert('RGB')).resize((w, round(i.height*w/i.width)), Image.LANCZOS) for i in ims]
rows = [ims[k:k+n] for k in range(0, len(ims), n)]; H = [max(i.height for i in r) + 10 for r in rows]; s = Image.new('RGB', (n*(w+10) - 10, sum(H) - 10), (120, 120, 128)); y = 0
for r, h in zip(rows, H):
    for k, i in enumerate(r): s.paste(i, (k*(w+10), y), i if i.mode == 'RGBA' else None)
    y += h
s.save(out, quality=88)
