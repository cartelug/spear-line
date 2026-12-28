// Turns rules.txt and shots-*.txt into the copy-and-paste prompt files. Run: node src/build.mjs (from ad/image-prompts)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const SRC = path.dirname(fileURLToPath(import.meta.url)), OUT = path.join(SRC, '..');
const RATIO = { V: '9:16', S: '4:5', L: '3:2' }, CAMS = ['PHONE', 'DOC', 'LONG', 'NIGHT', 'PLATE', 'CUT'];
const rules = fs.readFileSync(path.join(SRC, 'rules.txt'), 'utf8').trim();
const sections = [];
let n = 0;
for (const f of fs.readdirSync(SRC).filter(f => /^shots-\d+\.txt$/.test(f)).sort()) {
  for (const line of fs.readFileSync(path.join(SRC, f), 'utf8').split('\n')) {
    if (!line.trim()) continue;
    if (line[0] === '#') { const [key, title, note] = line.slice(1).split('|').map(s => s.trim()); sections.push({ key, title, note, shots: [] }); continue; }
    const m = line.match(/^([VSL]) (\w+) (.+)$/);
    if (!m || !CAMS.includes(m[2])) throw new Error(`Bad line in ${f}: ${line}`);
    n += 1;
    sections.at(-1).shots.push({ id: `SL-${String(n).padStart(3, '0')}`, ratio: RATIO[m[1]], camera: m[2], text: m[3][0].toUpperCase() + m[3].slice(1) });
  }
}
const list = secs => secs.map(s => `${s.key}. ${s.title.toUpperCase()}\n${s.note}\n` + s.shots.map(x => `${x.id} | ${x.ratio} | ${x.camera} | ${x.text}`).join('\n')).join('\n\n');
const pack = (secs, note) => {
  const ids = secs.flatMap(s => s.shots);
  return `${rules}\n\nSHOT LIST (${ids.length} images: ${ids[0].id} to ${ids.at(-1).id})${note ? `\n${note}` : ''}\n\n${list(secs)}\n\nStart now with ${ids[0].id}. Do not reply with text first.\n`;
};
const shots = sections.flatMap(s => s.shots.map(x => ({ ...x, section: s.title })));

// checks: every shot once, nothing that contradicts the rules
const seen = new Map();
for (const x of shots) {
  const k = x.text.toLowerCase(); if (seen.has(k)) throw new Error(`${x.id} repeats ${seen.get(k)}`); seen.set(k, x.id);
  const bad = x.text.match(/\b(toyota|land cruiser|hilux|isuzu|mtn|airtel|whatsapp|iphone|samsung|coca|pepsi|fanta|beer|wine|whisky|spear line|golden hour|police|soldier)\b/i);
  if (bad) throw new Error(`${x.id} names "${bad[0]}"`);
  if (x.text.length < 30) throw new Error(`${x.id} is too thin`);
}
fs.writeFileSync(path.join(OUT, 'SPEAR-LINE-IMAGE-PROMPT.txt'), pack(sections));
// the same pack in shorter pieces, each complete on its own
fs.rmSync(path.join(OUT, 'parts'), { recursive: true, force: true }); fs.mkdirSync(path.join(OUT, 'parts'));
const groups = [['A', 'B'], ['C', 'D'], ['E', 'F'], ['G', 'H'], ['I', 'J'], ['K', 'L', 'M'], ['N', 'Q', 'R'], ['P']];
groups.forEach((g, i) => {
  const secs = sections.filter(s => g.includes(s.key));
  const name = secs.map(s => s.title.toLowerCase().replace(/[^a-z]+/g, '-').replace(/^-|-$/g, '')).join('_');
  fs.writeFileSync(path.join(OUT, 'parts', `${i + 1}_${name}.txt`), pack(secs, i ? 'If the pictures of the cast from part 1 are attached to this chat, match those faces and clothes.' : ''));
});
if (groups.flat().length !== sections.length) throw new Error('A section is missing from the parts');
fs.writeFileSync(path.join(OUT, 'shots.json'), JSON.stringify(shots, null, 1) + '\n');
const by = k => Object.entries(shots.reduce((o, x) => ((o[x[k]] = (o[x[k]] || 0) + 1), o), {})).map(([a, b]) => `${a} ${b}`).join(', ');
console.log(`${shots.length} shots | ${by('ratio')} | ${by('camera')}`); console.log(sections.map(s => `${s.key} ${s.title} ${s.shots.length} (${s.shots[0].id}-${s.shots.at(-1).id})`).join('\n'));
const full = pack(sections); console.log(`${full.length} characters, about ${Math.round(full.length / 4.3)} tokens`);
