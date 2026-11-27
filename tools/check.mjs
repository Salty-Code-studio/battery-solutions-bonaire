// Link + render checker. Run with the site served on :8871.
// Usage: node tools/check.mjs   (needs playwright-core; set PW to its package.json path if not found)
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const root = path.resolve(new URL('..', import.meta.url).pathname);
const require = createRequire(process.env.PW || '/Users/saltycodestudio/Desktop/SaltyCode/06-Toolkits/salty-crm/package.json');
const { chromium } = require('playwright-core');
const BASE = 'http://localhost:8871/';
const walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? (['node_modules', '.git', 'audit', 'tools'].includes(e.name) ? [] : walk(path.join(d, e.name))) : [path.join(d, e.name)]);
const pages = walk(root).filter(f => f.endsWith('.html')).map(f => path.relative(root, f)).sort();
let fail = 0; const bad = m => { fail++; console.log('FAIL', m); };
const b = await chromium.launch({ channel: 'chrome' });
for (const w of [375, 1440]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 800 } });
  for (const pg of pages) {
    const p = await ctx.newPage(); const errs = [];
    p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    p.on('pageerror', e => errs.push(String(e)));
    p.on('response', r => { if (r.status() >= 400) errs.push(r.status() + ' ' + r.url()); });
    p.on('requestfailed', r => { if (!r.url().includes('fonts.g')) errs.push('reqfail ' + r.url()); });
    await p.goto(BASE + pg, { waitUntil: 'networkidle' });
    await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 700) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); } window.scrollTo(0, 0); });
    await p.waitForTimeout(300);
    const info = await p.evaluate(() => ({
      sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
      robots: document.querySelector('meta[name=robots]')?.content, h1: document.querySelectorAll('h1').length,
      title: document.title, desc: !!document.querySelector('meta[name=description]')?.content,
      broken: [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.src),
      links: [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href')),
      ids: [...document.querySelectorAll('[id]')].map(e => e.id),
    }));
    if (info.sw > info.cw) bad(`${pg}@${w} horizontal overflow ${info.sw}>${info.cw}`);
    if (info.robots !== 'noindex, nofollow') bad(`${pg} robots meta ${info.robots}`);
    if (info.h1 !== 1) bad(`${pg} h1 count ${info.h1}`);
    if (!info.desc) bad(`${pg} no description`);
    if (info.broken.length) bad(`${pg}@${w} broken images ${info.broken.join(',')}`);
    for (const e of errs) bad(`${pg}@${w} ${e}`);
    if (w === 1440) for (const h of info.links) {
      if (/^(https?:|mailto:|tel:)/.test(h)) continue;
      const [file, hash] = h.split('#'); const target = file === '' ? pg : path.normalize(path.join(path.dirname(pg), file.split('?')[0]));
      if (!fs.existsSync(path.join(root, target))) { bad(`${pg} dead link ${h}`); continue; }
      if (hash && target === pg && !info.ids.includes(hash)) bad(`${pg} missing anchor #${hash}`);
      if (hash && target !== pg && target.endsWith('.html')) { const t = fs.readFileSync(path.join(root, target), 'utf8'); if (!t.includes(`id="${hash}"`)) bad(`${pg} anchor ${h} not in ${target}`); }
    }
    await p.close();
  }
  await ctx.close();
}
await b.close();
console.log(pages.length, 'pages x 2 widths checked,', fail, 'failures');
process.exit(fail ? 1 : 0);
