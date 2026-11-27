// Pulls the product catalogue out of the Curacao Products chunk.
// Usage: node tools/extract_catalog.mjs  (writes tools/catalog.raw.json)
import fs from 'fs';
const s = fs.readFileSync(new URL('../audit/source/Products-5pe2CZ76.js', import.meta.url), 'utf8');
const k = s.indexOf('mt={household');
const map = {};
for (const m of s.matchAll(/([A-Za-z_$][\w$]*)=""\+new URL\("([^"]+)"/g)) map[m[1]] = m[2];
let d = 0, j = k + 3;
for (;; j++) { const c = s[j]; if (c == '{') d++; else if (c == '}') { d--; if (d == 0) break; } }
const names = Object.keys(map);
const mt = new Function(...names, 'return ' + s.slice(k + 3, j + 1))(...names.map(n => map[n]));
fs.writeFileSync(new URL('./catalog.raw.json', import.meta.url), JSON.stringify(mt, null, 1));
for (const [c, a] of Object.entries(mt)) console.log(c, a.length);
