"""python short_words.py jobs.json   Every word the short films show, from plan.json, as jobs for sprites.mjs."""
import sys, json, os, re
here = os.path.dirname(os.path.abspath(__file__)); P = json.load(open(f'{here}/../../plan.json', encoding='utf8')); J = []
def say(id, text): J.append(dict(id=id, text=text, size=92, lh=1.5, width=848))
def parts(d):
    if d['division'] == 'bar': return ['A table outside,', 'good music and nowhere to be.', 'Opens in 2027.']
    return re.split(r'(?<=[.]) ', d['headline'])
if __name__ == '__main__':
    for s in P['stories']:
        for k, w in enumerate(s['words']): say(f"s-{s['id']}-{k}", w)
    for i, b in enumerate(P['before_after']):
        for k in (0, 1): J.append(dict(id=f'b-{i+1}-{k}', text=b['words'][k], size=176, lh=1.1, ls='-.035em'))
    for d in P['divisions']:
        for k, w in enumerate(parts(d)): say(f"d-{d['division']}-{k}", w)
        J.append(dict(id=f"l-{d['division']}", text=d['label'], size=38, weight=500, font='Mukta', ls='0'))
    J += [dict(id='wm_white', wordmark='white', width=420), dict(id='wm_gold', wordmark='gold', width=420), dict(id='wm_black', wordmark='black', width=420)]
    J += [dict(id='bead', html='<div style="width:50px;height:50px;border-radius:50%;background:#EB9122;border:6px solid #fff;box-sizing:border-box;box-shadow:0 5px 8px #061f3066"></div>'), dict(id='bead_gold', html='<div style="width:50px;height:50px;border-radius:50%;background:#061F30;border:6px solid #FFD08A;box-sizing:border-box;box-shadow:0 5px 8px #061f3066"></div>')]
    json.dump(J, open(sys.argv[1], 'w', encoding='utf8'), ensure_ascii=False); print(len(J))
