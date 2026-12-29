"""python make_plan.py   writes plan.json and checks it. Edit the words here, not in plan.json."""
import datetime, json, os, re
H = os.path.dirname(os.path.abspath(__file__))
shots = {s['id']: s for s in json.load(open(os.path.join(H, '../image-prompts/shots.json'), encoding='utf8'))}
SL = lambda n: f'SL-{n:03d}'
D = {'materials': 'Building materials and equipment', 'motors': 'Motors and automotive', 'food': 'Food and beverages', 'logistics': 'Transport and logistics', 'fitness': 'Fitness, health and wellness', 'property': 'Real estate services', 'finance': 'Macro and micro finance', 'digital': 'Digital services', 'bar': 'Leisure, entertainment and hospitality', 'general': 'Trading, supply and logistics'}
# day, division, headline, best shot, spare shots
DAYS = [
 (1, 'general', 'New year. Same number.', 300, [299, 12]),
 (2, 'materials', 'This is the year the wall gets finished.', 333, [70, 337]),
 (3, 'general', 'Rest. The list will keep.', 243, [107, 332]),
 (4, 'general', 'First Monday. Long list.', 6, [50, 26]),
 (5, 'food', 'The pot is big. The sack is empty.', 18, [353, 8]),
 (6, 'motors', 'A car that fits all of us.', 97, [345, 121]),
 (7, 'fitness', 'One push-up. Then we talk.', 182, [190, 181]),
 (8, 'logistics', 'Heavy, awkward and going upstairs.', 152, [84, 236]),
 (9, 'property', 'A plot I can walk around first.', 205, [10, 22]),
 (10, 'food', 'Lunch for everyone. Yes, everyone.', 141, [382, 80]),
 (11, 'finance', 'December was lovely. We need to talk about it.', 250, [368, 398]),
 (12, 'materials', 'Roofing sheets. It is windy up here.', 73, [27, 85]),
 (13, 'digital', 'My shop is good. My photos are not.', 265, [271, 267]),
 (14, 'motors', 'Something that starts in the morning.', 109, [98, 103]),
 (15, 'general', 'Halfway through January. Still talking.', 23, [16, 41]),
 (16, 'property', 'Empty, please. We will fill it.', 206, [203, 211]),
 (17, 'fitness', 'Slowly is also running.', 200, [365, 183]),
 (18, 'food', 'Term is coming. So are the appetites.', 28, [147, 149]),
 (19, 'logistics', 'Everything we own. Gently.', 220, [211, 159]),
 (20, 'materials', 'Cement. And a dry place to keep it.', 90, [69, 304]),
 (21, 'finance', 'Terms I can explain to my mother.', 40, [247, 257]),
 (22, 'food', 'Flour. A lot of flour.', 137, [128, 129]),
 (23, 'bar', 'Save me a chair.', 244, [316, 232]),
 (24, 'general', 'You can also just say hello.', 223, [42, 397]),
 (25, 'materials', 'Pipes, please. And a towel.', 79, [290, 82]),
 (26, 'fitness', 'The good kind of tired.', 196, [366, 187]),
 (27, 'logistics', 'Kampala to Juba. Then back, please.', 175, [174, 164]),
 (28, 'digital', "The website was my nephew's idea.", 268, [270, 266]),
 (29, 'property', 'A shop with my name on the door.', 213, [248, 258]),
 (30, 'motors', 'A pickup. A slight smell of goat is fine.', 99, [105, 118]),
 (31, 'general', 'That was January. The line goes on.', 309, [297, 313]),
]
# five frames each, three things said
STORIES = [
 ('the-wall', 'materials', 333, ['It stops here.', 'So he called.', 'Somewhere to sit.']),
 ('the-shelf', 'food', 338, ['There was a gap.', 'She had a list.', 'Now there is no room for the list.']),
 ('the-car', 'motors', 343, ['The bus has other plans.', 'He made a call.', 'Same stop. Better seat.']),
 ('the-load', 'logistics', 348, ['That is a lot of sacks.', 'He counted twice.', 'Somebody open the gate.']),
 ('the-kitchen', 'food', 353, ['One cup of rice left.', 'A full house.', 'Now the cook can eat.']),
 ('the-plot', 'property', 358, ['This is the kitchen.', 'The goats disagree.', 'This is breakfast.']),
 ('the-run', 'fitness', 363, ['The shoes are ready. He is not.', 'Wait.', 'Now he waits for someone else.']),
 ('the-ledger', 'finance', 368, ['Somewhere in here is an answer.', 'One page between them.', 'Second stall. Same pencil.']),
]
PAIRS = [('Grass.', 'Home.', 'property'), ('Dust.', 'Stock.', 'food'), ('Room.', 'Living room.', 'property'), ('Quiet.', 'Busy.', 'logistics'), ('Table.', 'Lunch.', 'food'), ('Nobody.', 'Everybody.', 'logistics'), ('Mat.', 'Class.', 'fitness'), ('Guess.', 'Pickup.', 'motors')]
DIVISIONS = [
 ('materials', 'Steel for two floors. Cement for both.', [71, 69, 73, 86, 83, 80]),
 ('motors', 'A pickup that is not afraid of the road.', [117, 102, 100, 108, 116, 96]),
 ('food', 'Rice for three hundred. And the tomatoes.', [130, 123, 125, 143, 138, 149]),
 ('logistics', 'Eleven tonnes. Kampala to Juba.', [151, 155, 153, 165, 176, 352]),
 ('fitness', 'One lap without stopping. Then two.', [181, 184, 185, 188, 202, 367]),
 ('property', 'Two bedrooms. A gate. Somewhere to hang the washing.', [204, 207, 210, 209, 218, 94]),
 ('finance', 'I know what I sell. I want to know what I keep.', [246, 249, 253, 251, 256, 372]),
 ('digital', 'A website that works.', [266, 265, 267, 269, 271, 274]),
 ('bar', 'A table outside, good music and nowhere to be.', [234, 229, 230, 232, 231, 316]),
]
# a frame with a hole in it, and what is seen through the hole
HERO = [
 (308, 88, 'materials', 'A house. It starts as string.'), (119, 117, 'motors', 'Something that likes hills.'), (156, 130, 'food', 'Bananas. All of them.'),
 (303, 351, 'logistics', 'Juba. The long way.'), (330, 94, 'property', 'A roof. Our roof.'), (187, 386, 'fitness', 'Left foot. Other left.'),
 (331, 371, 'finance', 'Numbers that make sense.'), (302, 271, 'digital', 'Our food, but famous.'), (244, 232, 'bar', 'A table for eight. Opens in 2027.')]
POSTERS = [2, 5, 8, 11, 14, 16, 20, 22, 25, 28, 30]

plan = {
 'campaign': 'Long January. Short call.', 'year': 2027,
 'days': [{'day': d, 'date': f'2027-01-{d:02d}', 'weekday': datetime.date(2027, 1, d).strftime('%A'), 'division': v, 'label': D[v], 'headline': h, 'shot': SL(s), 'spares': [SL(x) for x in o], 'ratio': shots[SL(s)]['ratio'], **({'foot': 'The Spear Line Bar opens in 2027.'} if v == 'bar' else {})} for d, v, h, s, o in DAYS],
 'stories': [{'id': i, 'division': v, 'shots': [SL(a + k) for k in range(5)], 'words': w} for i, v, a, w in STORIES],
 'before_after': [{'shots': [SL(373 + 2 * i), SL(374 + 2 * i)], 'words': [a, b], 'division': v} for i, (a, b, v) in enumerate(PAIRS)],
 'divisions': [{'division': v, 'label': D[v], 'headline': h, 'shots': [SL(x) for x in s]} for v, h, s in DIVISIONS],
 'hero': [{'frame': SL(a), 'through_it': SL(b), 'division': v, 'words': w} for a, b, v, w in HERO],
 'posters_from_days': POSTERS}
assert [d['day'] for d in plan['days']] == list(range(1, 32)) and plan['days'][0]['weekday'] == 'Friday'
main = [d['shot'] for d in plan['days']]; assert len(set(main)) == 31, 'a picture is used on two days'
every = set(re.findall(r'SL-\d{3}', json.dumps(plan))); assert every <= set(shots), every - set(shots)
assert len({d['headline'] for d in plan['days']}) == 31
for i, s in enumerate(plan['stories']): assert all(f'STORY {i+1}' in shots[x]['text'] for x in s['shots']), s['id']
for i, s in enumerate(plan['before_after']): assert f'PAIR {i+1}a' in shots[s['shots'][0]]['text'] and f'PAIR {i+1}b' in shots[s['shots'][1]]['text']
json.dump(plan, open(os.path.join(H, 'plan.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print(len(every), 'different pictures used;', max((len(d['headline']), d['headline']) for d in plan['days']))
