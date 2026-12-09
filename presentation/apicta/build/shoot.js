'use strict';
// Screenshot each preview slide and measure layout problems.
// Usage: node shoot.js <html_dir> <png_dir> [slideNumbers comma list]
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright-core');
const CHROME = 'C:/Users/TL-77057/AppData/Local/ms-playwright/chromium-1208/chrome-win64/chrome.exe';

(async () => {
  const [htmlDir, pngDir, only] = process.argv.slice(2);
  fs.mkdirSync(pngDir, { recursive: true });
  const files = fs.readdirSync(htmlDir).filter((f) => /^slide-\d+\.html$/.test(f)).sort();
  const want = only ? new Set(only.split(',').map(Number)) : null;
  const browser = await chromium.launch({ executablePath: CHROME });
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
  const report = [];
  for (const f of files) {
    const n = Number(f.match(/\d+/)[0]); if (want && !want.has(n)) continue;
    await page.goto('file:///' + path.resolve(htmlDir, f).replace(/\\/g, '/'));
    await page.evaluate(() => document.fonts.ready);
    const issues = await page.evaluate(() => {
      const out = []; const sec = document.querySelector('section'); const S = sec.getBoundingClientRect();
      const k = 960 / S.width; // px -> pt
      const tbs = [...document.querySelectorAll('.tb')].map((el) => {
        const inner = el.querySelector('.inner'); const r = el.getBoundingClientRect(); const ir = inner.getBoundingClientRect();
        return { el, name: el.dataset.name, text: inner.innerText.trim().slice(0, 60), box: r, content: ir };
      });
      for (const t of tbs) {
        const over = (t.content.height - t.box.height) * k;
        if (over > 1.5) out.push({ type: 'overflow', name: t.name, text: t.text, by_pt: +over.toFixed(1) });
        const right = (t.content.right - S.left) * k, bottom = (Math.max(t.content.bottom, t.box.bottom) - S.top) * k;
        if (bottom > 541 || right > 961 || (t.box.left - S.left) * k < -1) out.push({ type: 'off-slide', name: t.name, text: t.text, bottom: +bottom.toFixed(1), right: +right.toFixed(1) });
      }
      // text-on-text overlap using rendered content rects
      for (let i = 0; i < tbs.length; i++) for (let j = i + 1; j < tbs.length; j++) {
        const a = tbs[i].content, b = tbs[j].content;
        const ix = Math.min(a.right, b.right) - Math.max(a.left, b.left); const iy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (ix * k > 2 && iy * k > 2) out.push({ type: 'text-overlap', a: tbs[i].text, b: tbs[j].text, area_pt2: Math.round(ix * iy * k * k) });
      }
      // tables taller than their frame or running into the footer zone
      for (const t of document.querySelectorAll('table.tbl')) {
        const r = t.getBoundingClientRect(); const bottom = (r.bottom - S.top) * k;
        if (bottom > 492) out.push({ type: 'table-low', bottom: +bottom.toFixed(1), rows: t.rows.length });
        for (const td of t.querySelectorAll('td')) if (td.scrollHeight > td.clientHeight + 2) { out.push({ type: 'cell-overflow', text: td.innerText.slice(0, 50) }); }
      }
      return out;
    });
    await page.locator('section').screenshot({ path: path.join(pngDir, f.replace('.html', '.png')) });
    report.push({ slide: n, issues });
  }
  await browser.close();
  fs.writeFileSync(path.join(pngDir, 'layout_report.json'), JSON.stringify(report, null, 1));
  const bad = report.filter((r) => r.issues.length);
  console.log(`checked ${report.length} slides; ${bad.length} with issues`);
  for (const r of bad) for (const i of r.issues) console.log(`slide ${r.slide}: ${i.type} ${JSON.stringify(i).slice(0, 200)}`);
})().catch((e) => { console.error(e); process.exit(1); });
