"""python words.py > jobs.json   Every word in the film, as jobs for ../../january/src/film/sprites.mjs"""
import json, sys
from film import WORLDS
J = [dict(id='wm', wordmark='white', width=330), dict(id='tel', text='+211 920 998 562', size=90, weight=800, color='#F6AD46', ls='-.025em'), dict(id='call_s', text='Call', size=40, weight=650, color='#FBF8F2'),
 dict(id='open', text='Ten things\nfor 2027.', size=104, weight=800, lh=1.0), dict(id='hny', text='Happy\nNew Year.', size=150, weight=800, lh=.98), dict(id='hny2', text='Happy New Year.', size=88, weight=800),
 dict(id='num', html='<div style="font-size:128px;line-height:128px;margin-bottom:10px;letter-spacing:.005em">+211</div><div>920</div><div>998</div><div>562</div>', size=364, weight=800, lh=.70, ls='-.035em', css='#x>div+div{height:250px;line-height:250px}'), dict(id='call', text='Call us', size=60, weight=750),
 dict(id='web', text='spearline.africa', size=34, weight=600, font='Mukta', ls='0'), dict(id='mail', text='enquiries@spearline.africa', size=34, weight=600, font='Mukta', ls='0'),
 dict(id='fine', html='Illustrative image. Scope, pricing and arrangements are<br>confirmed in writing. Spear Line Global Limited.', size=18, weight=500, font='Mukta', ls='0', lh=1.2, color='rgba(251,248,242,.85)'),
 dict(id='fine2', html='Illustrative images. Scope, pricing and arrangements are confirmed in writing. Spear Line Global Limited.', size=18, weight=500, font='Mukta', ls='0', lh=1.2, color='rgba(251,248,242,.85)')]
for i, w in enumerate(WORLDS, 1): J.append(dict(id=f'w{i}', text=w['say'].replace('. ', '.\n') if i != 10 else w['say'], size=94, weight=800, lh=1.0))
json.dump(J, open(sys.argv[1], 'w'))
