// Scope-aware rename of bindings in the reader JS (developer tool, track T package 3, 26.12.2026).
// The reader pieces toolkit/reader/js/reader/01-start … 17-page-end are one function when joined (chapter_template.py
// //@include order); this tool parses them together (espree, eslint-scope), renames each binding of the main function
// with all its references (a shorthand property {a} becomes {a: b}), and refuses when a new name is already taken.
// The result must parse again with the same number of scopes and references and the same free variables.
//   node toolkit/tools/rename.js toolkit map.json [pieces] [--dry] [--all]
//   map.json  {"old": "new"};  pieces  comma list of toolkit-relative files (default: 01 … 17);
//   --all     rename the binding in every scope, not only the main function.
// Needs espree and eslint-scope: NODE_PATH or NODE_TOOLS (default /opt/node-tools/node_modules).
// Used once for package 3 (219 + 70 names); kept so a later rename runs the same way.
const fs = require('fs'), path = require('path');
const NT = process.env.NODE_TOOLS || '/opt/node-tools/node_modules';
const need = m => { try { return require(m); } catch (e) { return require(path.join(NT, m)); } };
const espree = need('espree'), scope = need('eslint-scope');
const [tk, mapFile, groupArg] = process.argv.slice(2), DRY = process.argv.includes('--dry'), ALL = process.argv.includes('--all');
const map = JSON.parse(fs.readFileSync(mapFile, 'utf8'));
const tpl = fs.readFileSync(path.join(tk, 'chapter_template.py'), 'utf8');
const pieces = groupArg && !groupArg.startsWith('--') ? groupArg.split(',') :
  [...tpl.matchAll(/^\/\/@include (reader\/js\/reader\/(\d\d)-[\w.-]+\.js)$/mg)].map(m => m[1]).filter(p => !/00-selection|18-margin/.test(p));
const texts = pieces.map(p => fs.readFileSync(path.join(tk, p), 'utf8'));
const src = texts.join('');
const ast = espree.parse(src, { ecmaVersion: 2022, range: true });
const sm = scope.analyze(ast, { ecmaVersion: 2022 });
let fn = null; for (const st of ast.body) if (st.type === 'ExpressionStatement' && st.expression.type === 'CallExpression') { fn = st.expression.callee; break; }
const main = fn ? sm.acquire(fn) : sm.scopes[0];
// every name that exists anywhere as a binding or a (resolved or free) reference
const taken = new Set();
for (const s of sm.scopes) { for (const v of s.variables) taken.add(v.name); for (const r of s.references) taken.add(r.identifier.name); }
// parents, to find shorthand properties
const parent = new Map();
(function walk(n, p) { if (!n || typeof n.type !== 'string') return; parent.set(n, p);
  for (const k in n) { if (k === 'range') continue; const v = n[k]; if (Array.isArray(v)) v.forEach(c => walk(c, n)); else if (v && typeof v.type === 'string') walk(v, n); } })(ast, null);
const edits = [], problems = [];
const newNames = new Set();
for (const [oldN, newN] of Object.entries(map)) {
  const vs = ALL ? sm.scopes.flatMap(s => s.variables.filter(x => x.name === oldN && x.defs.length)) : [main.set.get(oldN)].filter(Boolean);
  if (!vs.length) { problems.push('no binding: ' + oldN); continue; }
  if (taken.has(newN) || newNames.has(newN)) { problems.push('name taken: ' + oldN + ' -> ' + newN); continue; }
  if (!/^[A-Za-z_$][\w$]*$/.test(newN)) { problems.push('bad name ' + newN); continue; }
  newNames.add(newN);
  const ids = new Set(); vs.forEach(v => { v.identifiers.forEach(i => ids.add(i)); v.references.forEach(r => ids.add(r.identifier)); });
  for (const id of ids) {
    const p = parent.get(id);
    if (p && p.type === 'Property' && p.shorthand && p.value === id) edits.push([id.range[0], id.range[1], oldN + ': ' + newN]);
    else edits.push([id.range[0], id.range[1], newN]);
  }
}
if (problems.length) { console.log(problems.join('\n')); process.exit(1); }
edits.sort((a, b) => a[0] - b[0]);
for (let i = 1; i < edits.length; i++) if (edits[i][0] < edits[i - 1][1]) { console.log('overlap'); process.exit(1); }
let at = 0, changed = 0;
pieces.forEach((p, i) => {
  const a = at, b = at + texts[i].length; let t = texts[i];
  const mine = edits.filter(e => e[0] >= a && e[1] <= b).sort((x, y) => y[0] - x[0]);
  for (const [s, e, n] of mine) t = t.slice(0, s - a) + n + t.slice(e - a);
  if (!DRY && mine.length) fs.writeFileSync(path.join(tk, p), t);
  changed += mine.length; at = b;
});
// the result must parse and keep the same number of scopes and references
const out = pieces.map(p => fs.readFileSync(path.join(tk, p), 'utf8')).join('');
if (!DRY) { const a2 = espree.parse(out, { ecmaVersion: 2022, range: true }); const s2 = scope.analyze(a2, { ecmaVersion: 2022 });
  const refs = x => x.scopes.reduce((n, s) => n + s.references.length, 0);
  if (refs(s2) !== refs(sm) || s2.scopes.length !== sm.scopes.length) { console.log('scope check failed'); process.exit(1); }
  const through = x => x.scopes[0].through.map(r => r.identifier.name).sort().join(',');
  if (through(s2) !== through(sm)) { console.log('free variables changed'); process.exit(1); } }
console.log('renamed', Object.keys(map).length, 'bindings,', changed, 'identifiers', DRY ? '(dry)' : '');
