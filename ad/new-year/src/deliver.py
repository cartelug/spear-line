"""python deliver.py <work> <folder>   Joins the two halves, adds the sound, makes the WhatsApp copy and the still.
  <work>/ny/out/a.mp4, b.mp4: film.py render 0-15 and 15-30     <work>/ny/score.wav: score.py"""
import sys, os, subprocess as sp
W, D = sys.argv[1:3]; O = f'{W}/ny/out'; os.makedirs(D, exist_ok=True); F = ['ffmpeg', '-nostdin', '-y', '-v', 'error']; run = lambda *a: sp.run([*F, *a], check=True)
open(f'{O}/list.txt', 'w').write("file 'a.mp4'\nfile 'b.mp4'\n"); AF = 'aresample=192000,alimiter=limit=.80:attack=2:release=60:level=false,aresample=48000'
big, small = f'{D}/New Year - Ten things for 2027.mp4', f'{D}/New Year - Ten things for 2027 - WhatsApp.mp4'
run('-f', 'concat', '-safe', '0', '-i', f'{O}/list.txt', '-i', f'{W}/ny/score.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', AF, '-c:a', 'aac', '-b:a', '256k', '-t', '30', '-movflags', '+faststart', big)
# under 16 MB: 30 s at about 3.7 Mbit/s
run('-i', big, '-vf', 'scale=720:1280:flags=lanczos,fps=30,hqdn3d=1:1:3:3', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '3500k', '-maxrate', '5000k', '-bufsize', '8000k', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '3', '-c:a', 'aac', '-b:a', '160k', '-af', AF.replace('.80', '.75'), '-t', '30', '-movflags', '+faststart', small)
for f in (big, small): print(os.path.basename(f), f'{os.path.getsize(f)/1e6:.1f} MB')
