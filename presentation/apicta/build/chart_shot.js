'use strict';
// Rasterise <dir>/html/*.html (default assets/charts_v21, from charts_v21.py; assets/map from map_v24.py) to transparent PNGs at 3x.
const fs = require('fs'); const path = require('path');
const { chromium } = require('playwright-core');
const CHROME = 'C:/Users/TL-77057/AppData/Local/ms-playwright/chromium-1208/chrome-win64/chrome.exe';
const DIR = process.argv[2] ? path.resolve(process.argv[2]) : path.resolve(__dirname, '..', 'assets', 'charts_v21');
(async () => {
  const browser = await chromium.launch({ executablePath: CHROME });
  const page = await browser.newPage({ deviceScaleFactor: 3 });
  for (const f of fs.readdirSync(path.join(DIR, 'html')).filter((f) => f.endsWith('.html'))) {
    await page.goto('file:///' + path.join(DIR, 'html', f).replace(/\\/g, '/'));
    await page.evaluate(() => document.fonts.ready);
    await page.locator('#chart').screenshot({ path: path.join(DIR, f.replace('.html', '.png')), omitBackground: true });
    console.log('ok', f);
  }
  await browser.close();
})();
