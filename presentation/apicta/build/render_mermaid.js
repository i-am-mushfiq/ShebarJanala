'use strict';
// Render every build/mermaid/*.mmd to assets/mermaid/<name>.png (3x) and .svg, in the green and cream theme (palette_green.json).
// Icon packs: logos (brand marks) and lucide (line icons), usable in flowcharts as  id@{ icon: "logos:kubernetes", ... }
// Usage: node render_mermaid.js [name ...]
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright-core');
const CHROME = 'C:/Users/TL-77057/AppData/Local/ms-playwright/chromium-1208/chrome-win64/chrome.exe';
const SRC = path.join(__dirname, 'mermaid');
const OUT = path.resolve(__dirname, '..', 'assets', 'mermaid');

const THEME = {
  light: { cScale0: '#DBE8D7', cScale1: '#C5DCC9', cScale2: '#B9CFA8', cScale3: '#A8D3B4', cScale4: '#D5E3C8', cScale5: '#C2D6C9', cScale6: '#DBE8D7', cScale7: '#C5DCC9', cScale8: '#B9CFA8', cScale9: '#A8D3B4', cScale10: '#D5E3C8', cScale11: '#C2D6C9', cScaleLabel0: '#083F34', cScaleLabel1: '#083F34', cScaleLabel2: '#083F34', cScaleLabel3: '#083F34', cScaleLabel4: '#083F34', cScaleLabel5: '#083F34', cScaleLabel6: '#083F34', cScaleLabel7: '#083F34', cScaleLabel8: '#083F34', cScaleLabel9: '#083F34', cScaleLabel10: '#083F34', cScaleLabel11: '#083F34', bg: '#F7F4EC', primaryColor: '#FFFFFF', primaryTextColor: '#083F34', primaryBorderColor: '#083F34', lineColor: '#2E7D4F', secondaryColor: '#E9E5D9', tertiaryColor: '#F1EEE4', clusterBkg: '#F1EEE4', clusterBorder: '#9CB08F', edgeLabelBackground: '#F7F4EC', textColor: '#083F34', titleColor: '#2E7D4F', noteBkgColor: '#E9E5D9', noteTextColor: '#083F34', noteBorderColor: '#2E7D4F', actorBkg: '#083F34', actorTextColor: '#F7F4EC', actorBorder: '#083F34', actorLineColor: '#2E7D4F', signalColor: '#083F34', signalTextColor: '#083F34', labelBoxBkgColor: '#E9E5D9', labelBoxBorderColor: '#2E7D4F', labelTextColor: '#083F34', loopTextColor: '#083F34', activationBkgColor: '#5CB87E', sequenceNumberColor: '#F7F4EC' },
};

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const only = process.argv.slice(2);
  const files = fs.readdirSync(SRC).filter((f) => f.endsWith('.mmd') && (!only.length || only.includes(f.replace('.mmd', ''))));
  const logos = JSON.parse(fs.readFileSync(require.resolve('@iconify-json/logos/icons.json')));
  const lucide = JSON.parse(fs.readFileSync(require.resolve('@iconify-json/lucide/icons.json')));
  const browser = await chromium.launch({ executablePath: CHROME });
  const page = await browser.newPage({ deviceScaleFactor: 3, viewport: { width: 1800, height: 1200 } });
  await page.setContent('<html><head><style>body{margin:0;background:#F7F4EC} #mmdhost{display:inline-block;padding:14px;background:#F7F4EC}</style></head><body><div id="mmdhost"></div></body></html>');
  await page.addScriptTag({ path: require.resolve('mermaid/dist/mermaid.min.js') });
  await page.evaluate(async ({ logos, lucide, t }) => {
    window.mermaid.registerIconPacks([{ name: 'logos', icons: logos }, { name: 'lucide', icons: lucide }]);
    window.mermaid.initialize({
      startOnLoad: false, theme: 'base', securityLevel: 'loose', fontFamily: 'Montserrat, "Nirmala UI", sans-serif',
      themeVariables: { ...t, fontFamily: 'Montserrat, "Nirmala UI", sans-serif', fontSize: '17px' },
      flowchart: { curve: 'basis', htmlLabels: true, nodeSpacing: 22, rankSpacing: 38, padding: 10, wrappingWidth: 220 },
      sequence: { actorFontWeight: 700, messageMargin: 20, noteMargin: 6, actorHeight: 46, height: 46, messageFontSize: 15, noteFontSize: 13, actorFontSize: 15, actorMargin: 28, width: 140, mirrorActors: false, showSequenceNumbers: true, boxMargin: 8 },
      timeline: { disableMulticolor: true }, mindmap: { padding: 12 },
    });
    await document.fonts.ready;
  }, { logos, lucide, t: THEME.light });
  const sizes = {};
  for (const f of files) {
    const code = fs.readFileSync(path.join(SRC, f), 'utf8');
    const name = f.replace('.mmd', '');
    try {
      const svg = await page.evaluate(async ({ code, id }) => { const { svg } = await window.mermaid.render(id, code); const out = document.getElementById('mmdhost'); out.innerHTML = svg;
        const el = out.querySelector('svg'); const vb = el.viewBox.baseVal; el.style.maxWidth = 'none'; el.setAttribute('width', vb.width); el.setAttribute('height', vb.height); el.style.width = vb.width + 'px'; el.style.height = vb.height + 'px';
        return el.outerHTML; }, { code, id: 'm_' + name.replace(/\W/g, '_') });
      fs.writeFileSync(path.join(OUT, name + '.svg'), svg);
      const el = page.locator('#mmdhost');
      const box = await el.boundingBox();
      await el.screenshot({ path: path.join(OUT, name + '.png') });
      sizes[name] = { w: Math.round(box.width), h: Math.round(box.height) };
      console.log('ok', name, sizes[name]);
    } catch (e) { console.error('FAIL', name, e.message.split('\n').slice(0, 4).join(' | ')); process.exitCode = 1; }
  }
  const sizesFile = path.join(OUT, 'sizes.json');
  const prev = fs.existsSync(sizesFile) ? JSON.parse(fs.readFileSync(sizesFile)) : {};
  fs.writeFileSync(sizesFile, JSON.stringify({ ...prev, ...sizes }, null, 1));
  await browser.close();
})();
