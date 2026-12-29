"""python check_films.py files…   Size, speed, length, loudness, peaks, black or frozen pictures, flashes, and whether the last frame meets the first."""
import sys, glob, json, re, os, subprocess as sp, numpy as np
bad = 0
for f in [x for a in sys.argv[1:] for x in (sorted(glob.glob(a)) or [a])]:
    p = json.loads(sp.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True).stdout)
    v = next(s for s in p['streams'] if s['codec_type'] == 'video'); a = next((s for s in p['streams'] if s['codec_type'] == 'audio'), None); n = eval(v['r_frame_rate']); d = float(p['format']['duration'])
    raw = sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-vf', 'fps=30,scale=54:96:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, 96, 54).astype(np.float32); m = g.mean((1, 2)); dif = np.abs(np.diff(g, axis=0)).mean((1, 2))
    still = run = 0
    for x in dif: run = run + 1 if x < .012 else 0; still = max(still, run)
    up = np.diff(m) > 20; flash = max((int(up[k:k+30].sum()) for k in range(max(1, len(up) - 29))), default=0); med = np.array([np.median(dif[max(0, k-6):k+7]) for k in range(len(dif))]); jump = [(round(k/30, 2), round(float(dif[k]), 1)) for k in range(len(dif)) if dif[k] > 14 and dif[k] > 4*med[k]]
    e = sp.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', f, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr if a else ''
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e); lufs = float(I[-1]) if I else None; peak = float(P[-1]) if P else None
    loop = float(np.abs(g[0] - g[-1]).mean()); w = []
    if m.min() < 6: w.append(f'black at {m.argmin()/30:.1f}s')
    if still > 45: w.append(f'still for {still/30:.1f}s')
    if flash > 3: w.append(f'{flash} flashes in a second')
    if jump: w.append(f'jumps {jump[:6]}')
    if lufs is None or abs(lufs + 14) > 1: w.append('loudness')
    if peak is not None and peak > -1: w.append('peak')
    bad += bool(w); print(f"{os.path.basename(f):44} {v['width']}x{v['height']} {n:g}fps {d:6.2f}s {os.path.getsize(f)/1e6:6.1f}MB  {lufs} LUFS {peak} dBTP  light {m.min():.0f}-{m.max():.0f}  ends meet {loop:.1f}  {'OK' if not w else 'LOOK: ' + '; '.join(w)}", flush=True)
sys.exit(bad > 0)
