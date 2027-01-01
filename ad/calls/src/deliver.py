"""python deliver.py <films> <pictures> <folder>     Puts everything in one folder, named by day, and checks every file on the way out.
python deliver.py check <folder>                  Only the checks."""
import sys, os, re, json, shutil, subprocess as sp, datetime as D
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(f'{HERE}/words.json', encoding='utf8'))['calls']
def reel(src, out):
    """The reel: full size at about 40 MB, and one under 16 MB for WhatsApp."""
    af = 'aresample=192000,alimiter=limit=%s:attack=2:release=60:level=false,aresample=48000'; big = f'{out}/{REEL}.mp4'; f = ['ffmpeg', '-nostdin', '-y', '-v', 'error']; c = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-pix_fmt', 'yuv420p', '-t', '30', '-movflags', '+faststart']
    sp.run([*f, '-i', f'{src}/reel.mp4', '-i', f'{src}/reel.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-maxrate', '11M', '-bufsize', '14M', '-threads', '3', *c, '-af', af % '.80', '-c:a', 'aac', '-b:a', '256k', big], check=True)
    sp.run([*f, '-i', big, '-vf', 'scale=720:1280:flags=lanczos,fps=30,hqdn3d=1:1:3:3', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '3500k', '-maxrate', '5000k', '-bufsize', '8000k', '-threads', '3', *c, '-c:a', 'aac', '-b:a', '160k', '-af', af % '.75', f'{out}/{REEL} - WhatsApp.mp4'], check=True)
REEL = '03 Jan - One number answers - reel 30 s'
def label(n): d = D.date.fromisoformat(W[n]['date']); return f"{d.day:02d} Jan - {' '.join(W[n]['head']).rstrip('.').replace('’', '')}"
def film(n, src, out):
    """Picture as it is, sound through a limiter that also sees the peaks between samples."""
    af = 'aresample=192000,alimiter=limit=.80:attack=2:release=60:level=false,aresample=48000'
    sp.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', f'{src}/{n}.mp4', '-i', f'{src}/{n}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af, '-c:a', 'aac', '-b:a', '192k', '-t', '9', '-movflags', '+faststart', out], check=True)
def look(f):
    """Size, length, speed, loudness, peak, black or frozen pictures."""
    bad = []; j = json.loads(sp.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True).stdout); v = next(s for s in j['streams'] if s['codec_type'] == 'video'); size = (v['width'], v['height'])
    if f.endswith('.jpg'):
        if size != ((1080, 1350) if 'post' in f else (1080, 1920)): bad.append(f'size {size}')
        return f, bad, ''
    a = [s for s in j['streams'] if s['codec_type'] == 'audio']; d = float(j['format']['duration']); mb = os.path.getsize(f)/1e6
    e = sp.run(['ffmpeg', '-nostdin', '-hide_banner', '-threads', '1', '-i', f, '-vf', 'scale=270:-2,blackdetect=d=0.1:pic_th=0.995:pix_th=0.02,freezedetect=n=0.0004:d=0.5', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr
    i, p = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1])
    wa = 'WhatsApp' in f
    for ok, m in ((size == ((720, 1280) if wa else (1080, 1920)), f'size {size}'), (v['r_frame_rate'] == ('30/1' if wa else '60/1'), v['r_frame_rate']), (abs(d-round(d)) < .06, f'{d:.2f} s'), (v['pix_fmt'] == 'yuv420p', v['pix_fmt']), (len(a) == 1, 'no sound'), (abs(i+14) < 1, f'{i} LUFS'), (p < -1, f'peak {p}'), (mb < 16 or REEL+'.mp4' in f, f'{mb:.1f} MB'), ('black_start' not in e, 'black'), ('freeze_start' not in e, 'frozen')):
        if not ok: bad.append(m)
    return f, bad, f'{d:.2f} s  {mb:.1f} MB  {i} LUFS  peak {p}'
def check(d):
    fs = sorted(f'{d}/{f}' for f in os.listdir(d) if f.endswith(('.jpg', '.mp4')))
    with ThreadPoolExecutor(3) as ex: r = list(ex.map(look, fs))
    for f, b, m in r:
        if b or m: print('BAD ' if b else 'ok  ', os.path.basename(f), m, '; '.join(b))
    print(len(fs), 'files,', sum(bool(b) for _, b, _ in r), 'bad')
if __name__ == '__main__':
    if sys.argv[1] == 'check': check(sys.argv[2]); sys.exit()
    F, J, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
    for n in W:
        film(n, F, f'{out}/{label(n)} - film.mp4')
        for k in ('post', 'status'): shutil.copyfile(f'{J}/{n}-{k}.jpg', f'{out}/{label(n)} - {k}.jpg')
    if os.path.exists(f'{F}/reel.mp4'): reel(F, out)
    sp.run([sys.executable, f'{HERE}/captions.py', f'{out}/00 What to post when.txt'], check=True); check(out)
