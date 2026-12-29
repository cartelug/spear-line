"""python deliver.py <rendered films> <Desktop folder>   Checks every short film (check_films.py, plus its length and shape) and copies the good ones under the names POSTING.md uses."""
import sys, os, re, glob, shutil, subprocess as sp
src, D = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from posting import NAME
LONG = {'story': 15, 'change': 8, 'division': 12, 'day': 8}; good = bad = 0
for f in sorted(x for x in glob.glob(f'{src}/*.mp4') if not x.endswith('.tmp.mp4')):
    n = os.path.basename(f)[:-4]; to = f'{D}/Daily/Day {n[4:]} - film.mp4' if n.startswith('day-') else f'{D}/Films/{NAME[n]}.mp4'
    if os.path.exists(to) and os.path.getmtime(to) >= os.path.getmtime(f): good += 1; continue
    look = lambda: (lambda r: (r, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else 'cannot be opened'))(sp.run([sys.executable, f'{HERE}/check_films.py', f], capture_output=True, text=True)); r, line = look()
    for lim in (.78, .70):   # AAC can push a peak past -1 dBTP: hold the peaks a little lower in the original sound and join it to the same picture
        if r.returncode == 0 or not line.endswith('LOOK: peak') or not os.path.exists(f[:-4] + '.wav'): break
        t = f + '.tmp.mp4'; sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f, '-i', f[:-4] + '.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', f'aresample=192000,alimiter=limit={lim}:attack=2:release=60:level=false,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-t', str(LONG[n.split('-')[0]]), '-movflags', '+faststart', t], check=True); os.replace(t, f); r, line = look()
    m = re.search(r'(\d+x\d+) \S+\s+([\d.]+)s', line); ok = r.returncode == 0 and m and m[1] == '1080x1920' and abs(float(m[2]) - LONG[n.split('-')[0]]) < .1
    print('ok ' if ok else 'NO ', line, flush=True); good += bool(ok); bad += not ok
    if ok: shutil.copy2(f, to)
print(f'{good} on the Desktop, {bad} held back'); sys.exit(bad > 0)
