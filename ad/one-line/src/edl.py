"""ONE LINE — edit decision list (single source of truth for frame extraction and the compositor).
Times are film seconds (24 fps, 120 BPM: beat = 0.5 s = 12 frames). src = source in-point (s).
The film opens on a two-second brand intro at film time -2..0. The ad's clock runs two seconds ahead of the
film's until the human beat, which is cut to four seconds (40-44), so from 46 s the two clocks agree again:
ad time = film time + 2 below 44 s, and film time from 46 s. compositor.html and mix.py use the same mapping."""
import json
FPS = 24
IMG = '../../img/'
def S(id, t0, t1, clip, src=0.0, speed=1.0, cx=0.5, rot=0, z=(1.0, 1.0), punch=0.0, line=None, kb=None, freeze=None, role='', dx=0):
    return dict(id=id, t0=t0, t1=t1, clip=clip, src=src, speed=speed, cx=cx, rot=rot, z=list(z), punch=punch, line=line, kb=kb, freeze=freeze, role=role, dx=dx)
shots = [
 # INTRO — the company first: wordmark, what it does, web address and number
 S('in', -2.0, 0.0, '49878', 7.0, z=(1.12, 1.04), role='intro'),
 # HOOK — NEED ...?
 S('h1', 0.0, 0.5, '40069', 1.0, z=(1.10, 1.0), punch=0.0, role='hook'),
 S('h2', 0.5, 1.0, '3980', 1.2, z=(1.08, 1.0), role='hook'),
 S('h3', 1.0, 1.5, '52414', 2.2, z=(1.10, 1.0), role='hook'),
 S('h4', 1.5, 2.0, '100339', 14.1, cx=0.27, z=(1.08, 1.0), role='hook'),
 S('h5', 2.0, 2.5, '49872', 6.5, z=(1.10, 1.0), role='hook'),
 S('h6', 2.5, 3.0, '41173', 1.0, z=(1.08, 1.0), role='hook'),
 S('h7', 3.0, 3.5, '40788', 3.0, z=(1.10, 1.0), role='hook'),
 # ACT 1 — TRADING. SUPPLY. LOGISTICS. / ONE COMPANY. MORE WAYS FORWARD.
 S('a1', 4.0, 5.0, '100223', 26.6, cx=0.48, z=(1.0, 1.06), role='act1'),
 S('a2', 5.0, 6.0, '41361', 5.5, cx=0.572, z=(1.04, 1.0), role='act1'),
 S('a3', 6.0, 7.0, '100220', 25.6, rot=90, z=(1.10, 1.14), dx=50, role='act1'),
 S('a4', 7.0, 8.0, '49853', 6.0, speed=1.6, z=(1.06, 1.0), role='act1'),
 S('a5', 8.0, 10.0, '51792', 10.5, z=(1.0, 1.06), role='act1'),
 S('a6', 10.0, 12.0, '41389', 1.5, cx=0.597, z=(1.0, 1.06), role='act1'),
 # ACT 2 — seven divisions (A 2 s, B 2 s)
 S('d1a', 12.0, 14.0, '3980', 3.2, z=(1.0, 1.06), role='div'),
 S('d1b', 14.0, 16.0, 'img:24-site-materials', cx=0.60, kb=(1.0, 1.10, 0, -20), role='div'),
 S('d2a', 16.0, 18.0, '39930', 2.0, z=(1.0, 1.08), role='div'),
 S('d2b', 18.0, 20.0, '41534', 1.0, cx=0.28, z=(1.04, 1.0), role='div'),
 S('d3a', 20.0, 22.0, '50800', 2.0, z=(1.0, 1.06), role='div'),
 S('d3b', 22.0, 24.0, '10428', 1.0, z=(1.0, 1.05), freeze=23.5, role='div'),
 S('d4a', 24.0, 26.0, 'img:25-track-sunrise', cx=0.58, kb=(1.04, 1.14, -10, 0), role='div'),
 S('d4b', 26.0, 28.0, '32809', 7.0, speed=1.5, z=(1.0, 1.04), role='div'),
 S('d5a', 28.0, 30.0, '41185', 1.4, z=(1.0, 1.06), role='div'),
 S('d5b', 30.0, 32.0, 'img:27-property-visit', cx=0.50, kb=(1.0, 1.10, 0, 10), role='div'),
 S('d6a', 32.0, 34.0, '8709', 1.5, z=(1.0, 1.06), role='div'),
 S('d6b', 34.0, 36.0, 'img:26-rooftop-social', cx=0.56, kb=(1.0, 1.10, 10, 0), role='div'),
 S('d7a', 36.0, 38.0, '41210', 6.3, z=(1.0, 1.06), role='div'),
 S('d7b', 38.0, 40.0, 'img:62-records-desk', cx=0.48, kb=(1.0, 1.08, 0, -10), freeze=39.5, role='div'),
 # ACT 3 — human beat
 S('c1', 40.0, 44.0, '41175', 0.0, z=(1.0, 1.10), role='act3'),
 # strobe recap 46–47 (3 frames each)
 *[S(f's{k}', 46.0 + k * 0.125, 46.0 + (k + 1) * 0.125, c, src, cx=cx, rot=rot, z=(1.12, 1.12), role='strobe')
   for k, (c, src, cx, rot) in enumerate([('40069', 2.0, .5, 0), ('3980', 4.0, .5, 0), ('50800', 4.0, .5, 0), ('39930', 4.0, .5, 0),
                                          ('41185', 2.6, .5, 0), ('8709', 4.0, .5, 0), ('41210', 8.2, .5, 0), ('100339', 14.5, .27, 0)])],
 # ACT 4 — drop montage 48–50 (6 frames each), the line runs through all of it
 *[S(f'm{k}', 48.0 + k * 0.25, 48.0 + (k + 1) * 0.25, c, src, cx=cx, rot=rot, speed=sp, z=(1.14, 1.10), dx=(50 if rot else 0), role='montage')
   for k, (c, src, cx, rot, sp) in enumerate([('42048', 6.0, .5, 0, 1.5), ('100220', 26.6, .5, 90, 1.0), ('52414', 3.0, .5, 0, 1.0), ('39930', 5.5, .5, 0, 1.0),
                                              ('49853', 1.2, .5, 0, 1.5), ('10428', 3.0, .5, 0, 1.0), ('41389', 5.0, .597, 0, 1.0), ('51792', 15.0, .5, 0, 1.5)])],
 # logo background and CTA
 S('lg', 50.0, 54.0, '49878', 2.0, z=(1.06, 1.12), role='logo'),
 S('cta', 54.0, 60.0, '41174', 0.3, z=(1.06, 1.0), role='cta'),
]
if __name__ == '__main__':
    json.dump({'fps': FPS, 'shots': shots}, open('edl.json', 'w'), indent=1)
    print(len(shots), 'shots')
