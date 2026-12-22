// Translate the app into one more language, with a native speaker approving every line.
//   node scripts/i18n/pack.js sheet bn                 -> translations/bn.csv to fill in
//   node scripts/i18n/pack.js build bn                 -> public/lang/bn.json, only if everything is approved
// Safe to run `sheet` again after the app's text changes: approved lines are kept, changed ones come back empty.
const fs = require('fs');
const path = require('path');
const { check } = require('./check');

const COLUMNS = ['id', 'where', 'english', 'hindi', 'translation', 'approved_by', 'note'];

function parseCsv(text) {
  const rows = [[]];
  let cell = '';
  let quoted = false;
  const s = text.replace(/^\uFEFF/, '');
  for (let i = 0; i < s.length; i += 1) {
    const c = s[i];
    if (quoted) {
      if (c !== '"') cell += c;
      else if (s[i + 1] === '"') { cell += '"'; i += 1; } else quoted = false;
    } else if (c === '"') quoted = true;
    else if (c === ',') { rows[rows.length - 1].push(cell); cell = ''; } else if (c === '\n') { rows[rows.length - 1].push(cell); rows.push([]); cell = ''; } else if (c !== '\r') cell += c;
  }
  if (cell || rows[rows.length - 1].length) rows[rows.length - 1].push(cell);
  const [head, ...body] = rows.filter((r) => r.length > 1);
  return (body || []).map((r) => Object.fromEntries(head.map((h, i) => [h, r[i] || ''])));
}
const toCsv = (rows) => `\uFEFF${[COLUMNS, ...rows.map((r) => COLUMNS.map((c) => r[c] || ''))]
  .map((r) => r.map((x) => `"${String(x).replace(/"/g, '""')}"`).join(',')).join('\n')}\n`;

function sheet(pairs, old = []) {
  const kept = new Map(old.map((r) => [r.id, r]));
  return pairs.map((p) => ({ ...kept.get(p.id), id: p.id, where: p.where[0], english: p.en, hindi: p.hi }));
}

// Returns { strings, errors }. Any error means the language is not ready for farmers.
function build(pairs, rows) {
  const byId = new Map(rows.map((r) => [r.id, r]));
  const errors = [];
  const strings = {};
  pairs.forEach((p) => {
    const row = byId.get(p.id);
    const text = (row?.translation || '').trim();
    if (!text) { errors.push(`not translated: ${p.en}`); return; }
    if (!(row.approved_by || '').trim()) { errors.push(`not approved: ${p.en}`); return; }
    const wrong = check(p.en, text);
    // Hindi may write "1st" as a word; a translation may follow either source.
    if (wrong.length && check(p.hi, text).length) { errors.push(`${wrong.join('; ')}: ${p.en}`); return; }
    // Pieces like " and " are joined to other words, so they keep the spaces around them.
    strings[p.id] = p.en.match(/^\s*/)[0] + text + p.en.match(/\s*$/)[0];
  });
  return { strings, errors };
}
module.exports = { parseCsv, toCsv, sheet, build };

if (require.main === module) {
  const [action, code] = process.argv.slice(2);
  if (!['sheet', 'build'].includes(action) || !/^[a-z]{2,3}$/.test(code || '')) {
    console.error('Usage: node scripts/i18n/pack.js sheet|build <language code>'); process.exit(2);
  }
  const { pairs } = require('./extract');
  const root = path.join(__dirname, '../..');
  const file = path.join(root, 'translations', `${code}.csv`);
  const rows = fs.existsSync(file) ? parseCsv(fs.readFileSync(file, 'utf8')) : [];
  if (action === 'sheet') {
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, toCsv(sheet(pairs, rows)));
    console.log(`${file}: ${pairs.length} lines`);
  } else {
    const { strings, errors } = build(pairs, rows);
    if (errors.length) {
      errors.slice(0, 30).forEach((e) => console.error(e));
      console.error(`\n${errors.length} of ${pairs.length} lines are not ready. Nothing was built.`); process.exit(1);
    }
    fs.writeFileSync(path.join(root, 'public/lang', `${code}.json`), `${JSON.stringify({ language: code, strings })}\n`);
    // The API's own texts, for Kisaan AI: { English: translation }.
    const api = Object.fromEntries(pairs.filter((p) => p.where.some((w) => w.startsWith('src/Backend/'))).map((p) => [p.en, strings[p.id]]));
    fs.mkdirSync(path.join(root, 'src/Backend/app/lang'), { recursive: true });
    fs.writeFileSync(path.join(root, 'src/Backend/app/lang', `${code}.json`), `${JSON.stringify(api, null, 1)}\n`);
    console.log(`public/lang/${code}.json: ${pairs.length} lines. Set live: true for ${code} in src/Components/i18n/languages.js.`);
  }
}
