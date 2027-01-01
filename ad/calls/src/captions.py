"""python captions.py <out.txt>: what to post when, with the words to paste."""
import sys, json, os, datetime as D
W = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'words.json'), encoding='utf8')); N = W['number']
C = dict(
  plot="You bought the plot. You point at it every time you pass. 2027 is a good year to give it some walls.\n\nCement, blocks, iron sheets, steel: send us the list and we will put a quotation in writing.",
  gym="First Monday of the year, and 6 a.m. is on the line. It will ring again tomorrow.\n\nAsk us about fitness, health and wellness.",
  money="We opened the piggy bank to see what December left us. One moth. It looked surprised too.\n\nAsk us about macro and micro finance. Everything is explained and agreed in writing first.",
  shelf="One tin and all those empty shelves. It has started talking to itself.\n\nTell us what your shop sells and what is missing. We will quote for it in writing.",
  table="You cooked for ten. Fourteen said \"we are just passing by\".\n\nAsk us about food and beverages, for home, for work or for the whole family.",
  car="You can already see it parked there. So can we.\n\nTell us the car you have in mind. You bring the music.",
  wall="Half a wall is a very good start. It would like the other half.\n\nSend us the list of what your site still needs. We will quote for it in writing.",
  room="Say hello in an empty room and it says hello back. It would like a sofa to talk to.\n\nAsk us about real estate services.",
  road="Somebody has to go the long way. Tell us what has to go, and where, and we will plan it with you.\n\nAsk us about transport and logistics.",
  online="Before people walk in, they look you up. What do they find?\n\nAsk us about digital services: websites, pages and getting found.",
  fish="It is Friday and the fish would like to know how many you are. Be honest. Count the cousins.\n\nAsk us about food and beverages.",
  bar="Saturday night is calling. It says keep a few free in 2027.\n\nThe Spear Line Bar opens in 2027.",
  shop="Arms out, and you can already see the counter. That is how every shop starts.\n\nAsk us about real estate services.",
  cargo="Somewhere out there is a box with your name on it. It would like to come home.\n\nAsk us about transport and logistics.",
  feb="28 days, 4 lines, 7 birds on each. February is ready. Count them.\n\nWhatever you put off in January, call us about it.")
L = ['"IS CALLING": SPEAR LINE, JANUARY 2027', '', 'Each day has three files: a post (feed), a status (WhatsApp, stories) and a 9 second film with sound (status, reels, TikTok).',
  'Put up the film in the morning and the post later in the day. The status picture is for anyone who watches without sound.', 'When you post, switch on the "AI-generated" label. The pictures were made with AI.', 'The only number in these is the South Sudan number, '+N+'.', '']
R = ['-'*60, 'Sunday 3 January: the 30 second reel, One number answers', '', 'Everything is ringing. The plot, the car, the shelves, the fish. One number answers.\n\nWhich one is calling you?', '', f'Call Spear Line: {N}', 'spearline.africa', '', '(One file for reels, TikTok and Facebook, and a smaller one for WhatsApp. Post it again any time this month.)', '']
for k, c in W['calls'].items():
    d = D.date.fromisoformat(c['date']); L += ['-'*60, f"{d.strftime('%A')} {d.day} {d.strftime('%B')}: {' '.join(c['head'])}", '', C[k], '', f'Call Spear Line: {N}', 'spearline.africa', '']
    if k == 'plot': L += R
open(sys.argv[1], 'w', encoding='utf-8-sig', newline='\r\n').write('\n'.join(L))
