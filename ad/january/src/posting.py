"""python posting.py <desktop-folder>   Writes POSTING.md and Captions.txt from plan.json + captions.json, and says which files are missing."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); J = os.path.join(HERE, '..'); D = sys.argv[1]; R = lambda n: json.load(open(f'{J}/{n}', encoding='utf8')); P, C = R('plan.json'), R('captions.json')
NAME = dict(C['films']); NAME.update({f"story-{s['id']}": f"Story - {s['id'].replace('-', ' ').capitalize()}" for s in P['stories']}); NAME.update({f'change-{i+1}': f"Before and after {i+1} - {' '.join(b['words']).replace('.', '')}" for i, b in enumerate(P['before_after'])}); NAME.update({f"division-{d['division']}": f"Division - {d['division'].capitalize()}" for d in P['divisions']})
if __name__ == '__main__':
    END = 'Call or WhatsApp +256 708 735 878.'; miss = []
    def need(p):
        if not os.path.exists(f'{D}/{p}'): miss.append(p)
        return p
    o = [open(f'{J}/src/posting_head.md', encoding='utf8').read().rstrip(), '', '## Day by day', '', '| Day | Post and status say | Caption | Also post today |', '| --- | --- | --- | --- |']; t = ['Spear Line, January 2027: captions to copy', '']
    for (n, cap, extra, line), d in zip(C['days'], P['days']):
        assert n == d['day']
        for k in ('post.jpg', 'status.jpg', 'film.mp4'): need(f'Daily/Day {n:02d} - {k}')
        more = 'Nothing. A quiet day.' if not extra else 'The sticker pack (`Stickers`). ' + line if extra == 'stickers' else f'`{NAME[extra]}`. “{line}”'
        if extra and extra != 'stickers': need(f'Films/{NAME[extra]}.mp4')
        o.append(f"| **{n}** {d['weekday'][:3]} | {d['headline']} | {cap} {END} | {more} |"); t += [f"{d['weekday']} {n} January", f'{cap} {END}'] + ([f'Extra film, {NAME[extra]}: {line} {END}'] if extra and extra != 'stickers' else []) + ['']
    open(f'{J}/POSTING.md', 'w', encoding='utf8', newline='\n').write('\n'.join(o)+'\n'); open(f'{D}/Captions.txt', 'w', encoding='utf-8-sig', newline='\r\n').write('\n'.join(t)); open(f'{D}/Posting plan.md', 'w', encoding='utf8').write('\n'.join(o)+'\n')
    used = {c[2] for c in C['days']}; print('films never posted:', sorted(set(NAME)-used)); print(len(miss), 'files missing', miss[:6])
