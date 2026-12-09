'use strict';
// Builds presentation/apicta/Nagorik-Shathi-APICTA-2026.pptx
// Usage: node build.js
const fs = require('fs');
const path = require('path');
const pptxgen = require('pptxgenjs');
const lib = require('./lib');
const ic = require('./icons');

const OUT_DIR = path.resolve(__dirname, '..');
const OUT = path.join(OUT_DIR, 'Nagorik-Shathi-APICTA-2026.pptx');
const SKILL = 'C:/Users/TL-77057/.claude/skills/synced/7741ef09-218e-46f6-a3ae-cc499dddde6c_eac2fc59-fd8c-4e09-97cd-b235a50b843d/pptx';
const THEME = {
  name: 'Graphite and Brass', headFontFace: 'Montserrat', bodyFontFace: 'Montserrat',
  colors: { dk1: '202A2F', lt1: 'F5F2EC', dk2: '344249', lt2: 'E8E5DC', accent1: '87602F', accent2: 'D1AB73', accent3: '536069', accent4: 'A9B9BA', accent5: '344249', accent6: 'D9D6CF', hlink: '87602F', folHlink: '536069' },
};

async function run(pass, ctx) {
  for (const k of Object.keys(lib.REG)) lib.REG[k] = Array.isArray(lib.REG[k]) ? [] : {};
  delete require.cache[require.resolve('./ledger')];
  const L = require('./ledger');
  const pres = new pptxgen();
  pres.defineLayout({ name: 'GB960', width: 13.3333, height: 7.5 });
  pres.layout = 'GB960';
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  pres.title = 'Nagorik Shathi: APICTA 2026 entry deck';
  pres.author = 'Nagorik Shathi team';
  pres.company = 'ImpactFuse Coalition';
  const D = new lib.Deck(pres, L);
  await require('./slides_a')(D, L, ic, ctx);
  await require('./slides_b')(D, L, ic, ctx);
  await require('./slides_p')(D, L, ic, ctx);
  await require('./slides_c')(D, L, ic, ctx);
  await lib.drawBadges(ic);
  return { pres, L, D };
}

(async () => {
  const ctx = {};
  // pass 1: collect slide numbers for cross-reference slides
  const p1 = await run(1, ctx);
  ctx.prevCriteria = JSON.parse(JSON.stringify(lib.REG.criteria));
  ctx.prevTitles = JSON.parse(JSON.stringify(lib.REG.slideTitles));
  ctx.xrefSlides = [];
  ctx.rng = null;
  // pass 2: final
  const { pres, L, D } = await run(2, ctx);
  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require(path.join(SKILL, 'scripts', 'apply_theme.js'));
  await applyTheme(OUT, THEME);

  const meta = {
    built: new Date().toISOString(), out: path.relative(lib.REPO, OUT).replace(/\\/g, '/'), slideCount: D.n,
    titles: lib.REG.slideTitles, slideRefs: lib.REG.slideRefs, topics: lib.REG.topics, criteria: lib.REG.criteria,
    placeholders: lib.REG.placeholders, images: lib.REG.images, xrefSlides: ctx.xrefSlides || [],
    placeholderCounts: ctx.placeholderCounts, options: lib.REG.options,
  };
  fs.writeFileSync(path.join(__dirname, 'build_meta.json'), JSON.stringify(meta, null, 1));
  fs.writeFileSync(path.join(__dirname, 'ledger.json'), JSON.stringify(L, null, 1));
  await ic.close();
  console.log(`Wrote ${OUT}: ${D.n} slides, ${lib.REG.placeholders.length} placeholders, ${lib.REG.images.length} image credits`);
})().catch((e) => { console.error(e); process.exit(1); });
