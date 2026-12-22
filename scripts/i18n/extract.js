// Collect every English/Hindi pair in the app and the API, as { id, en, hi, where }.
//   node scripts/i18n/extract.js > pairs.json
// The id comes from both texts: "Open" (a button) and "Open" (a report's status) differ in Hindi, so
// they stay two entries. If either text changes the id changes, and old translations stop being used.
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const { parse } = require('@babel/parser');
const traverse = require('@babel/traverse').default;
const { pairId } = require('../../src/Components/i18n/pairId');

const ROOT = path.join(__dirname, '../..');
const pairs = new Map();
const problems = [];

function add(en, hi, where) {
  if (typeof en === 'string' && typeof hi === 'string') {
    if (en === hi) return; // a key, file name or number, not words
    const id = pairId(en, hi);
    if (!pairs.has(id)) pairs.set(id, { id, en, hi, where: [] });
    pairs.get(id).where.push(where);
  } else if (Array.isArray(en) && Array.isArray(hi)) {
    if (en.length !== hi.length) problems.push(`${where}: ${en.length} English items but ${hi.length} Hindi items`);
    en.forEach((x, i) => { if (hi[i] !== undefined) add(x, hi[i], `${where}[${i}]`); });
  } else if (en && hi && typeof en === 'object' && typeof hi === 'object') {
    Object.keys({ ...en, ...hi }).forEach((k) => {
      if (en[k] === undefined || hi[k] === undefined) problems.push(`${where}.${k}: missing in ${en[k] === undefined ? 'English' : 'Hindi'}`);
      else add(en[k], hi[k], `${where}.${k}`);
    });
  }
}

// Literal values only; anything computed becomes null and is skipped.
function value(node) {
  if (!node) return null;
  if (node.type === 'StringLiteral') return node.value;
  if (node.type === 'TemplateLiteral' && !node.expressions.length) return node.quasis[0].value.cooked;
  if (node.type === 'ArrayExpression') return node.elements.map(value);
  if (node.type === 'ObjectExpression') {
    return Object.fromEntries(node.properties.filter((p) => p.type === 'ObjectProperty' && !p.computed)
      .map((p) => [p.key.name ?? p.key.value, value(p.value)]));
  }
  return null;
}

const HINDI = /[\u0900-\u097f]/;
function pairOf(nodes, at, file) {
  if (nodes.length !== 2) return;
  const [en, hi] = nodes.map(value);
  const text = (x) => (Array.isArray(x) ? x.join('') : typeof x === 'string' ? x : '');
  if (HINDI.test(text(hi)) && text(en) && !HINDI.test(text(en))) add(en, hi, `${path.relative(ROOT, file)}:${at.loc.start.line}`);
}

function walk(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((f) => {
    const p = path.join(dir, f.name);
    if (f.isDirectory()) return ['tests', 'node_modules'].includes(f.name) ? [] : walk(p);
    return p.endsWith('.js') ? [p] : [];
  });
}

[path.join(ROOT, 'src/App.js'), ...walk(path.join(ROOT, 'src/Components'))].forEach((file) => {
  const ast = parse(fs.readFileSync(file, 'utf8'), { sourceType: 'module', plugins: ['jsx'] });
  traverse(ast, {
    ObjectExpression(p) {
      const get = (k) => p.node.properties.find((x) => x.type === 'ObjectProperty' && !x.computed && (x.key.name ?? x.key.value) === k);
      const en = get('en');
      const hi = get('hi');
      if (en && hi) { add(value(en.value), value(hi.value), `${path.relative(ROOT, file)}:${en.loc.start.line}`); }
    },
    // Also pairs written as S('English', 'हिंदी') or ['English', 'हिंदी'].
    CallExpression(p) { if (p.node.callee.type === 'Identifier') pairOf(p.node.arguments, p.node, file); },
    ArrayExpression(p) { pairOf(p.node.elements, p.node, file); },
  });
});

JSON.parse(execFileSync(process.env.PYTHON || 'python3', [path.join(__dirname, 'extract_api.py')], { encoding: 'utf8' }))
  .forEach(([en, hi, where]) => add(en, hi, where));

if (require.main === module) {
  problems.forEach((p) => console.error(p));
  console.log(JSON.stringify([...pairs.values()], null, 1));
}
module.exports = { pairs: [...pairs.values()], problems };
