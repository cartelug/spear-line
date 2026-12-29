"""python make.py <work> <out-dir> [60 30 15 6 whatsapp]   Renders the big film's versions one after another: picture, music, join, check.
Skips a picture or a soundtrack that is already finished (delete work/out/inside-<cut>.v.mp4 to draw it again)."""
import sys, os, subprocess as sp
here = os.path.dirname(os.path.abspath(__file__)); W, OUT = sys.argv[1:3]; CUTS = sys.argv[3:] or ['60', '30', '15', '6', 'whatsapp']; os.makedirs(OUT, exist_ok=True)
NAME = {'60': 'Inside the number - 60 s', '30': 'Inside the number - 30 s', '15': 'Inside the number - 15 s', '6': 'Inside the number - 6 s'}
py = [sys.executable]; ff = ['ffmpeg', '-nostdin', '-v', 'error', '-y']
def run(a, **k): print('·', ' '.join(map(str, a))[-150:], flush=True); sp.run(a, check=True, **k)
for c in CUTS:
    if c == 'whatsapp':
        src = f'{OUT}/{NAME["60"]}.mp4'; log = f'{W}/out/2p'; vf = 'tmix=frames=2,fps=30,scale=720:1280:flags=lanczos'
        v = ['-vf', vf, '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-b:v', '1800k', '-maxrate', '3200k', '-bufsize', '6400k', '-passlogfile', log]
        run(ff + ['-i', src] + v + ['-pass', '1', '-an', '-f', 'null', os.devnull]); run(ff + ['-i', src] + v + ['-pass', '2', '-af', 'volume=-0.5dB', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-movflags', '+faststart', f'{OUT}/Inside the number - WhatsApp.mp4']); continue
    v, e, a = (f'{W}/out/inside-{c}.{x}' for x in ('v.mp4', 'json', 'wav'))
    if not os.path.exists(v): run(py + [f'{here}/inside.py', W, 'render', v + '.part.mp4', c]); os.replace(v + '.part.mp4', v)
    if not os.path.exists(a): run(py + [f'{here}/inside.py', W, 'events', e, c]); run(py + [f'{here}/score_inside.py', e, a])
    run(ff + ['-i', v, '-i', a, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', c, '-movflags', '+faststart', f'{OUT}/{NAME[c]}.mp4'])
