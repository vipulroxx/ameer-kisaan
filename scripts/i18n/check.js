// Facts that must be identical in every language: numbers, doses, phone numbers, placeholders, links, units.
// It cannot judge wording; a native speaker does that. It catches the mistakes that hurt people.
const DIGITS = [0x660, 0x6f0, 0x966, 0x9e6, 0xa66, 0xae6, 0xb66, 0xbe6, 0xc66, 0xce6, 0xd66, 0x1c50];
const latinDigits = (s) => s.replace(/\p{Nd}/gu, (c) => {
  const base = DIGITS.find((b) => c.codePointAt(0) >= b && c.codePointAt(0) <= b + 9);
  return base ? String(c.codePointAt(0) - base) : c;
});
const list = (s, re) => (s.match(re) || []).slice().sort();
const FACTS = {
  placeholder: (s) => list(s, /\{\w+\}/g),
  number: (s) => list(latinDigits(s).replace(/(\d),(?=\d)/g, '$1'), /\d+(?:\.\d+)?/g),
  link: (s) => list(s, /https?:\/\/[^\s)]+|\b[\w-]+\.(?:gov\.in|in|com|org)\b/g),
  symbol: (s) => list(s, /[%₹]|°C/g),
};

function check(source, text) {
  return Object.entries(FACTS).flatMap(([name, get]) => {
    const [a, b] = [get(source), get(text)];
    return a.join('|') === b.join('|') ? [] : [`${name}: [${a.join(', ')}] became [${b.join(', ')}]`];
  });
}
module.exports = { check };

if (require.main === module) {
  const { pairs, problems } = require('./extract');
  problems.forEach((p) => console.log(`STRUCTURE ${p}`));
  let bad = 0;
  pairs.forEach((p) => {
    const found = check(p.en, p.hi);
    if (found.length) { bad += 1; console.log(`\n${p.where[0]}\n  en: ${p.en}\n  hi: ${p.hi}\n  ${found.join('\n  ')}`); }
  });
  console.log(`\n${pairs.length} pairs, ${bad} to look at, ${problems.length} structure problems`);
}
