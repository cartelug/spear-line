"""python make_picks.py   Writes ../picks.json: which file shows which shot, what was turned down, and where each picture is used.
Every picture was matched by eye on contact sheets against ../../image-prompts/shots.json. All 400 file numbers match their shot."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); J = lambda p: json.load(open(os.path.join(H, p), encoding='utf-8'))
shots, plan = J('../../image-prompts/shots.json'), J('../plan.json')
SKIP = {  # not used in any piece
  'SL-120': 'possible car badges and plates', 'SL-183': 'odd leg anatomy', 'SL-241': 'shirt stripes look like a sports brand',
  'SL-376': 'bottles on the shelf look like beer. Used only as SL-376-fixed, with the bottles covered'}
CARE = {  # used, with a condition
  'SL-119': 'the oncoming van has a maker-style badge: only used with the road view replaced through the windscreen',
  'SL-073': 'tiny emblem on the polo shirt: painted out', 'SL-229': 'dark red drink: crop it out or use a spare',
  'SL-232': 'juice, coffee and cola only: no alcohol', 'SL-243': 'juice, coffee and cola only: no alcohol'}
HERO = [308, 373, 374, 119, 117, 156, 130, 303, 351, 330, 94, 187, 386, 331, 370, 302, 271, 244, 232]
use = {}
def add(i, what): use.setdefault(i, []); what in use[i] or use[i].append(what)
for i in HERO: add(f'SL-{i:03d}', 'big film')
for d in plan['days']: add(d['shot'], f"day {d['day']}")
for n in plan['posters_from_days']: add(next(d['shot'] for d in plan['days'] if d['day'] == n), f'poster {n}')
for s in plan['stories']: [add(x, f"story {s['id']}") for x in s['shots']]
for i, b in enumerate(plan['before_after'], 1): [add(x, f'before-after {i}') for x in b['shots']]
for d in plan['divisions']: [add(x, f"division {d['division']}") for x in d['shots']]
out = []
for s in shots:
    i = s['id']; r = {'id': i, 'file': f'{i}.png', 'ratio': s['ratio'], 'matches': True, 'verdict': 'skip' if i in SKIP else 'care' if i in CARE else 'ok'}
    if i in SKIP or i in CARE: r['note'] = SKIP.get(i) or CARE[i]
    if i in use: r['used'] = use[i]
    out.append(r)
with open(os.path.join(H, '../picks.json'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('{\n"source": "Spear-Line-SL-001-to-400.zip (kept outside git)",\n"how": "all 400 viewed on contact sheets and matched by eye to shots.json",\n"pictures": [\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in out) + '\n]}\n')
print(len(out), 'pictures,', len(use), 'used,', [x['id'] for x in out if x['verdict'] != 'ok'])
print('skipped but still planned:', [i for i in use if i in SKIP])
