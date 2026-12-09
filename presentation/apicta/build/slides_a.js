'use strict';
// Section A: opening, problem and social reality, solution (slides 1-24)
const lib = require('./lib');
const ALT = require('./alts');
const { C, P, text, eyebrow, headline, sub, footer, rect, line, node, tag, placeholder, ph, image, imageData, matrix, grid, chart, steps, kpi, accent, muted, fg, FONT_XB, FONT_SB } = lib;
const NAME = 'Nagorik Shathi'; const NAME_BN = 'নাগরিক সাথী';
const PHOTOS = require('path').join(lib.ASSETS, 'photos');
const photoCredit = (f) => require(require('path').join(PHOTOS, 'credits.json')).find((c) => c.file === f);

function src(L, refs, extra) {
  const cites = [...new Set(refs.map((r) => L[r].cite))];
  let t = 'Sources: ' + cites.join('; ') + (extra ? '. ' + extra : '');
  if (t.length > 290) t = `Sources: ledger ${refs.join(', ')} (full citations in the appendix and manifest)` + (extra ? '. ' + extra : '');
  return t;
}
function heroMotif(s, small) {
  // Brass diagonal wedge with concave arc (cover/close only), plus tonal triangle.
  const k = small ? 0.62 : 1;
  const x0 = 960 - 282 * k; const H = 352 * k;
  s.addShape('custGeom', {
    x: P(x0), y: 0, w: P(282 * k), h: P(H), fill: { color: C.brass }, line: { type: 'none' }, objectName: 'hero_motif',
    points: [
      { x: P(282 * k), y: 0 }, { x: 0, y: P(H) },
      { x: P(282 * k), y: P(258 * k), curve: { type: 'cubic', x1: P(80 * k), y1: P(300 * k), x2: P(200 * k), y2: P(250 * k) } },
      { close: true },
    ],
  });
  if (!small) s.addShape('custGeom', { x: P(740), y: P(320), w: P(220), h: P(220), fill: { color: C.slate }, line: { type: 'none' }, objectName: 'hero_tonal', points: [{ x: P(220), y: 0 }, { x: 0, y: P(220) }, { x: P(220), y: P(220) }, { close: true }] });
}

module.exports = async function build(D, L, ic, ctx) {
  const T = (s, refs, extra) => footer(s, src(L, refs, extra));

  // ---------------------------------------------------------------- 1 Cover
  D.addSection('Opening');
  let s = D.slide('dark', { title: 'Cover', refs: ['N01', 'C05'], topics: [], notes: 'Cover. Name follows the Play Store listing (Nagorik Shathi). Confirm the final English spelling before printing.' });
  heroMotif(s);
  image(s, 'docs/play-store/icon-512.png', { x: 64, y: 56, w: 44, h: 44, alt: 'Nagorik Shathi app icon', credit: { source: 'docs/play-store/icon-512.png', license: 'Own asset (team)', credit: 'Nagorik Shathi team' } });
  text(s, [{ text: NAME_BN + '  ', options: { bold: true } }, { text: NAME, options: { bold: true } }], { x: 120, y: 64, w: 400, h: 30, size: 16, color: C.ivory, valign: 'middle' });
  eyebrow(s, 'APICTA Awards 2026 · Jakarta · Entry deck', { y: 168 });
  text(s, [{ text: 'Say what happened.', options: { breakLine: true } }, { text: 'See what help fits.', options: { color: C.brass } }], { x: 64, y: 190, w: 640, h: 144, size: 54, font: FONT_XB, lh: 1.04, spacing: -1 });
  text(s, `${NAME} is a Bangla-first Android app and web service. A citizen describes their situation in their own words. Programme rules decide eligibility; AI only interprets and explains. Hosted on PayNext's PCI DSS-compliant DC and DR.`, { x: 64, y: 342, w: 560, h: 100, size: 14, color: C.ivoryMuted, lh: 1.4 });
  text(s, [{ text: 'Category: ' }, { text: ph(s, 'DATA', 'APICTA 2026 category as nominated (HC-PSG or HC-IC)'), options: { color: C.brass, bold: true } }, { text: ' · Version of 1 December 2026' }], { x: 64, y: 452, w: 620, h: 32, size: 11, color: C.darkMuted });

  // ---------------------------------------------------------------- 2 Entry details
  s = D.slide('light', { title: 'Entry details', option: 'A', refs: ['C04', 'C05', 'C11', 'N01', 'A01', 'A05', 'X01'], topics: [], notes: 'Fill every placeholder before submission. The PSG category text requires government-owned/controlled or government-led delivery; check eligibility with the economy coordinator.' });
  eyebrow(s, 'Entry details'); headline(s, 'Who is entering, and in which category');
  grid(s, [
    ['Field', 'Entry', 'Evidence'],
    ['Product name', `${NAME} (${NAME_BN}). Earlier names: Shebar Janala, AccessAI`, 'Play listing; name history in appendix'],
    ['APICTA category', ph(s, 'DATA', 'HC-PSG or HC-IC as nominated'), 'PSG requires government-owned or government-led delivery'],
    ['Economy and nominating body', `Bangladesh · ${ph(s, 'DATA', 'national nominating body and economy coordinator')}`, 'Nomination closed 7 Nov 2026'],
    ['Team / organisation', `ImpactFuse Coalition (name on the APICTA 2025 certificate) · ${ph(s, 'DATA', 'legal entity and registration')}`, 'APICTA 2025 certificate'],
    ['Team members and roles', ph(s, 'DATA', 'names, roles, one-line bio each'), 'Repository history shows 3 contributors'],
    ['Product status', 'Android app (Flutter) and web service; hosted on PayNext DC and DR', 'Architecture review; owner, 1 Dec 2026'],
    ['Previous APICTA entry', 'APICTA 2025, Kaohsiung: nominee (as Shebar Janala)', 'Certificate of Participation'],
  ], { y: 150, colW: [170, 392, 270], size: 10.5, rowH: 36, boldFirst: true });
  T(s, ['C04', 'C05', 'C11', 'A05', 'A01', 'X01']);
  await ALT.entry(D, L, ic, ctx, 'Entry details', ['C04', 'C05', 'C11', 'N01', 'A01', 'A05', 'X01']);

  // ---------------------------------------------------------------- 4 Executive summary
  s = D.slide('dark', { title: 'Summary', refs: ['S05', 'S06', 'S11', 'E04', 'E05', 'A04', 'P03'], topics: ['problem', 'solution', 'traction'], criteria: ['Uniqueness', 'Proof/Market', 'Features', 'Quality'], notes: 'Four points a judge should leave with. The verification gap and the reported user count are shown deliberately.' });
  eyebrow(s, 'Summary'); headline(s, ['Bangladesh funds the help.', { hl: ' People need a safe way to find it.' }], { h: 100 });
  const sum = [
    ['01', 'The gap', 'Bangladesh funds 95 social security programmes (Tk 1,16,731 crore). A reported 53.9% of poor and vulnerable families receive none.'],
    ['02', 'The product', `${NAME}: citizens describe their life in Bangla or English. Rules decide eligibility. AI interprets and explains, and cannot change a verdict.`],
    ['03', 'The evidence', 'On 116 synthetic test messages: 99.4% precision, no false "eligible". Not yet tested with real users.'],
    ['04', 'Where it stands', 'Android app and web live with 59 services (reported). 0 of 59 verified by an official. 13 users reported.'],
  ];
  const sumIcons = ['LuUnlink', 'LuMessageSquare', 'LuFlaskConical', 'LuMapPin'];
  for (let i = 0; i < sum.length; i++) {
    const [n, t, b] = sum[i];
    const x = 64 + (i % 2) * 424; const y = 214 + Math.floor(i / 2) * 136;
    text(s, n, { x, y: y - 3, w: 50, h: 36, size: 24, font: FONT_XB, color: C.brass, name: 'num_sum' });
    imageData(s, await ic.lucide(sumIcons[i], C.brass), { x: x + 52, y: y + 3, w: 16, h: 16 });
    text(s, t, { x: x + 76, y: y + 2, w: 306, h: 22, size: 15, bold: true });
    text(s, b, { x: x + 52, y: y + 26, w: 340, h: 80, size: 12, color: C.ivoryMuted, lh: 1.35 });
  }
  T(s, ['S06', 'S05', 'S11', 'E04', 'A04']);

  // ---------------------------------------------------------------- 5 Criteria map (filled on pass 2)
  s = D.slide('light', { title: 'APICTA criteria map', option: 'A', refs: ['C01', 'C02', 'C03'], topics: [], notes: 'Weights from apicta.org (fetched 1 Dec 2026). Slide numbers are generated from the deck build. The live pitch is 10 minutes plus 10 minutes Q&A; this deck is the full evidence pack, and slide 88 lists the 30-slide cut.' });
  eyebrow(s, 'APICTA judging criteria'); headline(s, 'Where each criterion is answered');
  const cm = ctx.prevCriteria || {};
  const rng = (k) => { const a = (cm[k] || []).slice().sort((x, y) => x - y); if (!a.length) return '—'; const out = []; let st = a[0]; let pv = a[0]; for (const v of a.slice(1).concat([null])) { if (v === pv + 1) { pv = v; continue; } out.push(st === pv ? `${st}` : `${st}–${pv}`); st = pv = v; } return out.join(', '); };
  ctx.rng = rng;
  ctx.xrefSlides = (ctx.xrefSlides || []).concat([s._num]);
  const rows = [
    ['Criterion', 'PSG weight', 'IC weight', 'What the judges score', 'Slides'],
    ['Uniqueness', '25%', '25%', 'Technology and innovation (60); trend setting, creativity (40)', rng('Uniqueness')],
    ['Proof of Concept (PSG) / Market Potential (IC)', '30%', '30%', 'PSG: accessibility and reach; transparency and impact on quality of life. IC: market share and potential (60); business and financial model (40)', rng('Proof/Market')],
    ['Functionalities and Features', '25%', '25%', 'User requirements (50); compatibility and interoperability (50)', rng('Features')],
    ['Quality (PSG) / Quality and Application of Technology (IC)', '20%', '20%', 'Content and standard (60); product stability and reliability (40)', rng('Quality')],
  ];
  grid(s, rows, { y: 148, colW: [190, 62, 62, 368, 150], size: 10.5, rowH: 58, boldFirst: true, align: ['left', 'center', 'center', 'left', 'left'], cellName: 'xref' });
  text(s, 'Format: 10 minutes presentation and demo, then 10 minutes Q&A, in English, before 3 or 4 judges.', { x: 64, y: 448, w: 832, h: 20, size: 12, color: C.smoke });
  T(s, ['C01', 'C02', 'C03']);
  await ALT.criteria(D, L, ic, ctx, 'APICTA criteria map', ['C01', 'C02', 'C03']);

  // ================================================================ PROBLEM
  D.addSection('Problem and social reality');
  // ---------------------------------------------------------------- 6 Problem statement (split with photo)
  s = D.slide('light', { title: 'Problem statement', refs: ['P26', 'S06', 'S20'], topics: ['problem'], criteria: ['Proof/Market'], notes: 'Problem framing from the final whitepaper §01 and PRD. Photo: rural Bogra, CC BY-SA 4.0 (Afifa Afrin).' });
  const ph1 = 'Rural_people_standing_on_a_road_in_Saria.jpg'; const c1 = photoCredit(ph1);
  image(s, require('path').join(PHOTOS, ph1), { x: 550, y: 0, w: 410, h: 540, cover: true, alt: 'Rural people standing on a road in Sariakandi, Bogra', credit: { source: c1.page, license: c1.license, credit: c1.artist } });
  eyebrow(s, 'Problem statement', { w: 460 });
  headline(s, ['People think in life events.', { hl: ' Government is organised by programme.' }], { w: 460, h: 160, size: 34 });
  const probs = [
    ['A widow does not search for "Allowance for Widow and Deserted Women".', 'She knows her husband died and the family income stopped.'],
    ['95 programmes sit with different ministries and offices.', 'Each has its own conditions, papers and deadlines.'],
    ['When a link breaks, the cost is a lost day or a lost benefit.', 'Unawareness of programmes and eligibility is one cause CPD names for poor targeting.'],
  ];
  probs.forEach(([a, b], i) => {
    const y = 248 + i * 78;
    text(s, `0${i + 1}`, { x: 64, y, w: 30, h: 18, size: 12, bold: true, color: C.deepBrass, name: 'num_p' });
    text(s, a, { x: 96, y, w: 420, h: 40, size: 12.5, bold: true, lh: 1.2 });
    text(s, b, { x: 96, y: y + 40, w: 420, h: 36, size: 11, color: C.smoke, lh: 1.25 });
  });
  text(s, `Photo: ${c1.artist}, ${c1.license}, Wikimedia Commons`, { x: 560, y: 518, w: 390, h: 14, size: 8, color: 'FFFFFF', name: 'credit' });
  footer(s, src(L, ['P26', 'S06', 'S20']), { w: 460 });

  // ---------------------------------------------------------------- 7 Access chain
  s = D.slide('dark', { title: 'Where access breaks', refs: ['P26'], topics: ['problem'], criteria: ['Proof/Market'], notes: 'The chain used across the project documents. Trust and remedy (what happens after a "no") is the fifth link; the product does not yet have an appeal path.' });
  eyebrow(s, 'The access chain'); headline(s, ['Any one link can fail,', { hl: ' and the citizen loses the benefit.' }]);
  steps(s, [
    { n: '01', title: 'Discover', body: 'Which programme exists for what happened to me?' },
    { n: '02', title: 'Understand', body: 'What do the conditions mean, in plain Bangla?' },
    { n: '03', title: 'Decide', body: 'Do I qualify? What is still unknown?' },
    { n: '04', title: 'Act', body: 'Which papers, which office, which deadline?' },
  ], { y: 268 });
  rect(s, { x: 64, y: 420, w: 832, h: 1, fill: C.slate });
  text(s, [{ text: 'Fifth link, trust and remedy: ', options: { bold: true, color: C.brass } }, { text: 'what happens after a "no". The product shows the reason; an appeal path is not built yet.' }], { x: 64, y: 430, w: 832, h: 36, size: 12, color: C.ivoryMuted });
  T(s, ['P26']);

  // ---------------------------------------------------------------- 8 Social reality KPIs
  s = D.slide('dark', { title: 'Who we are building for', refs: ['S01', 'S02', 'S03'], topics: ['social', 'statistics'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Bangladesh · Census 2022'); headline(s, ['A large, mostly rural country where', { hl: ' one in four people aged 7+ cannot read.' }], { h: 100 });
  kpi(s, { x: 64, y: 300, value: '169.8 M', label: 'people', note: 'Population and Housing Census 2022, final figures.' });
  kpi(s, { x: 353, y: 300, value: '68.34%', label: 'live in rural areas', note: '31.66% urban. Most programmes are delivered through union offices.' });
  kpi(s, { x: 643, y: 300, value: '74.80%', label: 'literacy, age 7 and above', note: 'Final report. The preliminary report said 74.66%.', w: 253 });
  [[353, 68.34, 'Rural share'], [643, 74.80, 'Literate share, age 7+']].forEach(([x, v, l]) => { rect(s, { x, y: 442, w: 230, h: 10, fill: C.slate, name: 'bar_bg' }); rect(s, { x, y: 442, w: 230 * v / 100, h: 10, fill: C.brass, name: 'bar_val' }); text(s, l, { x, y: 456, w: 230, h: 14, size: 9.5, color: C.ivoryMuted }); });
  T(s, ['S01', 'S02', 'S03'], '"One in four" is a rounding of 100% minus 74.80%');

  // ---------------------------------------------------------------- 9 Poverty chart
  s = D.slide('light', { title: 'Poverty trend', refs: ['S04'], topics: ['social', 'statistics'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Poverty · HIES'); headline(s, ['18.7%', { hl: ' still below the poverty line' }], { w: 300, h: 130, size: 36 });
  text(s, 'Poverty fell sharply between 2000 and 2022, but nearly one in five people still lives below the upper poverty line, and 5.6% below the lower (extreme) line.', { x: 64, y: 226, w: 290, h: 110, size: 13, color: C.smoke, lh: 1.4 });
  [['Poverty (upper line)', C.deepBrass], ['Extreme poverty (lower line)', C.dark]].forEach(([l, c], i) => { rect(s, { x: 64, y: 372 + i * 24, w: 12, h: 12, fill: c }); text(s, l, { x: 84, y: 370 + i * 24, w: 260, h: 16, size: 12, bold: true }); });
  chart(s, 'bar', [
    { name: 'Poverty (upper line)', labels: ['2000', '2010', '2022'], values: [48.9, 31.5, 18.7] },
    { name: 'Extreme poverty (lower line)', labels: ['2000', '2010', '2022'], values: [34.3, 17.6, 5.6] },
  ], { x: 376, y: 132, w: 520, h: 340, valTitle: 'Share of population, %', fmt: '0.0', max: 60 });
  T(s, ['S04']);

  // ---------------------------------------------------------------- 10 Spending scale
  s = D.slide('dark', { title: 'The state already spends at scale', refs: ['S05', 'S06', 'S10'], topics: ['social', 'statistics'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Social security budget · FY2025-26'); headline(s, ['Tk 1,16,731 crore a year,', { hl: ' spread across 95 programmes' }]);
  kpi(s, { x: 64, y: 290, value: 'Tk 1,16,731 cr', size: 36, label: 'social security budget', note: '14.78% of the national budget and 1.87% of GDP.', w: 380 });
  kpi(s, { x: 500, y: 290, value: '95', label: 'programmes', note: 'Down from 140 in FY2024-25. Each has its own rules.', w: 180 });
  kpi(s, { x: 716, y: 290, value: '35 M+', label: 'paid directly (G2P)', note: 'Verified by NID and registered phone.', w: 180 });
  rect(s, { x: 64, y: 440, w: 380, h: 10, fill: C.slate, name: 'bar_bg' }); rect(s, { x: 64, y: 440, w: 380 * 14.78 / 100, h: 10, fill: C.brass, name: 'bar_val' });
  text(s, 'Share of the national budget: 14.78%', { x: 64, y: 454, w: 380, h: 14, size: 9.5, color: C.ivoryMuted });
  T(s, ['S05', 'S06', 'S10']);

  // ---------------------------------------------------------------- 11 Lifecycle allowances
  s = D.slide('light', { title: 'Two allowances, real rules', option: 'A', refs: ['S07', 'S08', 'M03'], topics: ['social', 'statistics'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Lifecycle allowances · FY2025-26'); headline(s, 'The rules a citizen must understand first');
  grid(s, [
    ['Programme', 'Who qualifies (official summary)', 'Monthly', 'People', 'Budget'],
    ['Old Age Allowance', 'Men 65+, women 62+; yearly income below Tk 10,000; landless and vulnerable prioritised', 'Tk 650', '61 lakh', 'Tk 4,791.31 cr'],
    ['Allowance for Widow and Deserted Women', 'Widowed or husband-deserted women; yearly income below Tk 12,000', 'Tk 650', '29 lakh', 'Tk 2,277.83 cr'],
    [{ text: 'Both programmes', bold: true }, 'Derived total', '', { text: '90 lakh', bold: true }, ''],
  ], { y: 160, colW: [190, 352, 80, 90, 120], size: 11.5, rowH: 52, totalRow: true, boldFirst: true, align: ['left', 'left', 'right', 'right', 'right'] });
  text(s, 'Age, sex, marital status and income: four facts decide most of it. Nagorik Shathi asks for exactly these, and says "unknown" when one is missing.', { x: 64, y: 400, w: 832, h: 40, size: 13, bold: true });
  T(s, ['S07', 'S08', 'M03']);
  await ALT.allowances(D, L, ic, ctx, 'Two allowances, real rules', ['S07', 'S08', 'M03']);

  // ---------------------------------------------------------------- 12 Targeting errors (binary)
  s = D.slide('light', { title: 'Targeting errors', refs: ['S09', 'S11', 'S20'], topics: ['social', 'statistics', 'problem'], criteria: ['Proof/Market'] });
  rect(s, { x: 550, y: 0, w: 410, h: 540, fill: C.dark, name: 'split' });
  eyebrow(s, 'Targeting', { w: 460 }); headline(s, 'Help goes to the wrong people, and misses the right ones', { w: 460, size: 30, h: 140 });
  text(s, '01 · INCLUSION ERROR', { x: 64, y: 268, w: 440, h: 16, size: 11, bold: true, spacing: 1.4, color: C.deepBrass });
  text(s, '22% of social benefits reach the richest 20% of households.', { x: 64, y: 290, w: 440, h: 54, size: 19, bold: true, lh: 1.12 });
  rect(s, { x: 64, y: 360, w: 440, h: 18, fill: C.stone }); rect(s, { x: 64, y: 360, w: 440 * 0.22, h: 18, fill: C.deepBrass });
  text(s, 'Share of benefits going to the top quintile', { x: 64, y: 382, w: 440, h: 16, size: 10, color: C.smoke });
  tag(s, 'OFFICIAL', { x: 64, y: 410 });
  text(s, '02 · EXCLUSION ERROR', { x: 598, y: 268, w: 320, h: 16, size: 11, bold: true, spacing: 1.4, color: C.brass });
  text(s, [{ text: '53.9% of poor and vulnerable families receive no social protection.', options: { color: C.ivory } }], { x: 598, y: 290, w: 310, h: 78, size: 19, bold: true, lh: 1.12 });
  rect(s, { x: 598, y: 384, w: 298, h: 18, fill: C.slate }); rect(s, { x: 598, y: 384, w: 298 * 0.539, h: 18, fill: C.brass });
  text(s, 'Share of poor and vulnerable families excluded', { x: 598, y: 406, w: 298, h: 16, size: 10, color: C.ivoryMuted });
  tag(s, 'PRESS', { x: 598, y: 430, label: 'PRESS REPORT · PRIMARY NOT READ' });
  text(s, 'Sources: Finance Division SS Budget Report FY2025-26 p.56 (ASPIRE 2023); HIES 2022 analysis reported by The Daily Star.', { x: 598, y: 470, w: 298, h: 36, size: 9, color: C.ivoryMuted, name: 'footer_src' });
  footer(s, 'Not knowing a programme exists, or whether you qualify, is one cause CPD (2023) names.', { w: 460 });

  // ---------------------------------------------------------------- 13 Connectivity
  s = D.slide('light', { title: 'Connectivity', refs: ['S12', 'S17'], topics: ['social', 'statistics'], criteria: ['Proof/Market'] });
  eyebrow(s, 'ICT access · April to June 2026'); headline(s, ['Almost everyone has a phone.', { hl: ' Fewer than six in ten go online.' }], { w: 300, h: 170, size: 30 });
  text(s, '40.8%', { x: 64, y: 260, w: 290, h: 66, size: 44, font: FONT_XB, color: C.deepBrass });
  text(s, 'of people aged 5+ did not use the internet in the quarter', { x: 64, y: 326, w: 280, h: 40, size: 13, bold: true });
  tag(s, 'DERIVED', { x: 64, y: 374, label: 'DERIVED · 100% − 59.2%' });
  text(s, 'Design response: Bangla text and voice, light pages, and a feature-phone route (USSD) that is built but not yet connected.', { x: 64, y: 400, w: 290, h: 60, size: 11, color: C.smoke, lh: 1.3 });
  chart(s, 'bar', [{ name: 'Share', labels: ['Used a mobile phone', 'Household has smartphone access', 'Owns a mobile phone', 'Used the internet'], values: [89.6, 75.1, 65.6, 59.2] }],
    { x: 376, y: 140, w: 520, h: 330, barDir: 'bar', fmt: '0.0"%"', max: 100, catSize: 11, valTitle: 'People aged 5+ (households for smartphone), %', gap: 45 });
  T(s, ['S12', 'S17'], 'Sample: 61,632 households, 2,568 areas, all 64 districts');

  // ---------------------------------------------------------------- 14 Digital divide
  s = D.slide('light', { title: 'Digital divide', refs: ['S13'], topics: ['social', 'statistics'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Digital divide · BBS 2024-25'); headline(s, ['Rural families and women', { hl: ' are the least connected' }]);
  chart(s, 'bar', [{ name: 'Share', labels: ['Urban households online', 'Rural households online', 'Men owning a smartphone', 'Women owning a smartphone'], values: [61.6, 48.2, 50.1, 40.6] }],
    { x: 64, y: 176, w: 540, h: 290, fmt: '0.0"%"', max: 80, catSize: 10, valTitle: '%', colors: [C.dark, C.deepBrass, C.dark, C.deepBrass], extra: { invertedColors: [C.dark, C.deepBrass, C.dark, C.deepBrass] } });
  { const mc = require(require('path').join(PHOTOS, 'credits.json')).find((c) => c.file.startsWith('Market_in_village')); image(s, require('path').join(PHOTOS, mc.file), { x: 640, y: 132, w: 256, h: 118, cover: true, alt: 'Village market in Bogra', credit: { source: mc.page, license: mc.license, credit: mc.artist } }); text(s, `Photo: ${mc.artist}, ${mc.license}`, { x: 644, y: 238, w: 248, h: 10, size: 7, color: 'FFFFFF', name: 'credit' }); }
  text(s, 'What this means for the design', { x: 640, y: 262, w: 256, h: 20, size: 14, bold: true });
  text(s, [
    { para: 'The people most likely to qualify for widow and old-age allowances are the least likely to own the phone.', opts: {} },
    { para: 'So the product must also work through someone else: a Union Digital Centre operator, an NGO caseworker or a family member.', space: 8 },
    { para: 'An operator mode is not built yet. It is on the roadmap.', space: 8, opts: { bold: true, color: C.deepBrass } },
  ], { x: 640, y: 286, w: 256, h: 190, size: 11, color: C.smoke, lh: 1.3 });
  T(s, ['S13']);

  // ---------------------------------------------------------------- 16 Channels today
  s = D.slide('light', { title: 'How people find help today', option: 'A', refs: ['S21', 'S15'], topics: ['problem'], criteria: ['Uniqueness'] });
  eyebrow(s, 'Existing channels'); headline(s, 'Channels work once you know what to ask', { size: 32, h: 46 });
  matrix(s, [
    ['', 'Portals: myGov, ministries', 'Assisted: 333, Digital Centres', 'General AI chatbots'],
    ['STRENGTH', 'Authoritative information and online applications per service', 'A human helps; 9,500+ Digital Centres reach the union level', 'Understands everyday language and follow-up questions'],
    ['LIMIT', 'Organised by service name: you must already know what you need', 'Answers depend on each operator\'s memory of many rule sets', 'Can sound certain while inventing an income limit or amount'],
    ['WHAT WE ADD', 'Start from a life event, across ministries and NGOs', 'The same explanation for the same situation, with reasons', 'Rules decide; the model can only explain a fixed result'],
  ], { y: 180, colW: [120, 236, 238, 238], rowH: [34, 78, 78, 78], size: 12 });
  T(s, ['S21', 'S15']);
  await ALT.channels(D, L, ic, ctx, 'How people find help today', ['S21', 'S15']);

  // ---------------------------------------------------------------- 17 Analogues / competition
  s = D.slide('light', { title: 'Comparable efforts', option: 'A', refs: ['S18', 'S19'], topics: ['problem', 'business'], criteria: ['Uniqueness'], notes: 'Competitor scan is thin: one web search on 1 Dec 2026. Treat "none found" as "none found in that search".' });
  eyebrow(s, 'Comparable efforts'); headline(s, 'Others close parts of the gap');
  matrix(s, [
    ['', 'Haqdarshak (India)', 'Family Card (Bangladesh)', NAME],
    ['WHAT IT IS', 'Scheme-screening app used by trained field workers; works offline', 'Ministry of Social Welfare card bringing allowances and subsidised goods together', 'Citizen-facing assistant that applies programme rules to the citizen\'s own words'],
    ['STARTS FROM', 'A field worker\'s questionnaire', 'An existing beneficiary record', 'What the citizen says happened'],
    ['STATUS HERE', 'Plans for Bangladesh listed; launch not confirmed', 'Launched March 2026 (Wikipedia; not checked with the ministry)', 'Android and web live; content not yet verified'],
  ], { y: 154, colW: [120, 236, 238, 238], rowH: [34, 70, 50, 62], size: 12 });
  text(s, 'In one web search (1 Dec 2026) we found no Bangladeshi citizen-facing service that applies programme rules to free-text descriptions. One search cannot rule out services we did not find.', { x: 64, y: 430, w: 832, h: 40, size: 11.5, color: C.smoke, italic: true });
  T(s, ['S18', 'S19']);
  await ALT.comparable(D, L, ic, ctx, 'Comparable efforts', ['S18', 'S19']);

  // ================================================================ SOLUTION
  D.addSection('Solution and impact');
  // ---------------------------------------------------------------- 18 Solution principle (binary)
  s = D.slide('light', { title: 'What we built', refs: ['P09', 'A11', 'P10'], topics: ['solution'], criteria: ['Uniqueness'] });
  rect(s, { x: 550, y: 0, w: 410, h: 540, fill: C.dark, name: 'split' });
  eyebrow(s, 'The solution', { w: 460 }); headline(s, ['One question in Bangla.', { hl: ' An answer with reasons.' }], { w: 460, size: 30, h: 110 });
  text(s, [
    { para: `${NAME} turns a citizen's own description of a life situation into:` },
    { para: 'the programmes that may apply, filtered by district', bullet: true, space: 8 },
    { para: 'a verdict per programme, with every condition met or missing', bullet: true, space: 4 },
    { para: 'the single most useful question when a fact is unknown', bullet: true, space: 4 },
    { para: 'the papers to bring, the steps and the office', bullet: true, space: 4 },
  ], { x: 64, y: 216, w: 440, h: 220, size: 13.5, lh: 1.3 });
  text(s, 'DESIGN RULE', { x: 598, y: 72, w: 320, h: 16, size: 11, bold: true, spacing: 1.4, color: C.brass });
  [['01', 'AI understands language'], ['02', 'Rules decide eligibility'], ['03', 'Sources establish truth'], ['04', 'People own accountability']].forEach(([n, t], i) => {
    const y = 120 + i * 78;
    text(s, n, { x: 598, y: y - 3, w: 50, h: 40, size: 26, font: FONT_XB, color: C.brass, name: 'num_rule' });
    text(s, t, { x: 652, y: y + 4, w: 250, h: 30, size: 17, bold: true, color: C.ivory });
  });
  text(s, 'The plan (verdicts, reasons, amounts, citations) is fixed in code before any model writes a word.', { x: 598, y: 436, w: 298, h: 40, size: 11, color: C.ivoryMuted, name: 'footer_src' });
  footer(s, src(L, ['P09', 'A11']), { w: 460 });

  // ---------------------------------------------------------------- 19 Journey with real screenshots
  s = D.slide('light', { title: 'The journey in the Android app', refs: ['P20', 'P25'], topics: ['solution', 'features', 'playstore'], criteria: ['Features', 'Proof/Market'], notes: 'Screenshots from docs/play-store/screenshots (profile build v1.0.3, local demo account, sample data). Bangla UI as citizens see it.' });
  eyebrow(s, 'The journey · Android app'); headline(s, 'Four screens from question to plan');
  const shots = [['4-assistant', '01', 'Ask', 'Type or speak the situation'], ['2-programmes', '02', 'Browse', 'Programmes filtered by fit'], ['3-programme-page', '03', 'Check', 'Each condition shown with the result'], ['1-home', '04', 'Plan', 'Saved programmes and next steps']];
  shots.forEach(([f, n, t, b], i) => {
    const x = 64 + i * 212;
    image(s, `docs/play-store/screenshots/${f}.png`, { x, y: 150, w: 132, h: 264, frame: true, alt: `Android app screen: ${t}`, credit: { source: `docs/play-store/screenshots/${f}.png`, license: 'Own asset (team)', credit: 'Nagorik Shathi team, v1.0.3 profile build, sample data' } });
    text(s, n, { x: x + 140, y: 148, w: 60, h: 36, size: 24, font: FONT_XB, color: C.deepBrass, name: 'num_j' });
    text(s, t, { x: x + 140, y: 184, w: 66, h: 20, size: 13, bold: true });
    text(s, b, { x: x + 140, y: 206, w: 66, h: 80, size: 10, color: C.smoke, lh: 1.25 });
  });
  tag(s, 'SAMPLE', { x: 64, y: 428, label: 'SAMPLE DATA · DEMO ACCOUNT · v1.0.3' });
  T(s, ['P20', 'P25']);

  // ---------------------------------------------------------------- 20 Rahima's message
  s = D.slide('dark', { title: 'One message, traced', refs: ['P25', 'P09', 'P08', 'P04'], topics: ['solution', 'architecture'], criteria: ['Uniqueness', 'Features'], notes: 'Rahima is a seeded demo persona, not a real user.' });
  eyebrow(s, 'Worked example · demo persona'); headline(s, ['What happens to one message', { hl: ' before anyone answers it' }]);
  rect(s, { x: 64, y: 180, w: 640, h: 66, fill: C.slate });
  { const rc = require(require('path').join(PHOTOS, 'credits.json')).find((c) => c.file.startsWith('A_pond')); image(s, require('path').join(PHOTOS, rc.file), { x: 716, y: 180, w: 180, h: 66, cover: true, alt: 'Village path in Badarganj, Rangpur', credit: { source: rc.page, license: rc.license, credit: rc.artist } }); }
  text(s, [{ text: '"আমার স্বামী মারা গেছেন, আমার তিনটি সন্তান আছে। আমি কী সহায়তা পেতে পারি?"', options: { fontSize: 15, bold: true, color: C.ivory, breakLine: true } }, { text: '"My husband has died and I have three children. What help can I get?" · Rahima, Rangpur (demo persona)', options: { fontSize: 11, color: C.ivoryMuted } }], { x: 80, y: 188, w: 616, h: 54, lh: 1.25 });
  const fl = [
    { t: 'Facts about the writer', b: 'Widowed: yes (herself). Has children: yes. Income: not stated.' },
    { t: 'Policy', b: 'Confident facts accepted. Uncertain ones go back for one tap to confirm.' },
    { t: 'Rule engine', b: 'Widow allowance: income is missing, so the result is "unknown".' },
    { t: 'Reply', b: 'Asks one question: "What is your monthly income?" Then decides.' },
  ];
  fl.forEach((f, i) => {
    const x = 64 + i * 212;
    node(s, { x, y: 272, w: 192, h: 132, style: i === 2 ? 'accent' : 'solid', title: f.t, sub: f.b, tsize: 13, ssize: 11.5, ty: 10 });
    if (i > 0) line(s, { x1: x - 18, y1: 338, x2: x - 2, y2: 338, color: C.brass, w: 2, arrow: true });
  });
  text(s, 'A model never sees the rules or produces the verdict. It answers typed questions about the writer, and code reads the numbers.', { x: 64, y: 424, w: 832, h: 36, size: 12, color: C.ivoryMuted });
  T(s, ['P25', 'P09', 'P08']);

  // ---------------------------------------------------------------- 21 Before / after
  s = D.slide('light', { title: 'What changes for whom', option: 'A', refs: ['P27', 'S21', 'P29'], topics: ['solution'], criteria: ['Proof/Market'], notes: 'Intended value, from the team\'s competition write-up. None of it is measured yet.' });
  eyebrow(s, 'Intended change · not yet measured'); headline(s, 'What should change, and for whom');
  matrix(s, [
    ['', 'Citizen', 'Frontline operator (UDC, NGO, 333)', 'Programme owner'],
    ['TODAY', 'Asks a neighbour or broker; travels to the wrong office; gives up after a missing paper', 'Answers the same questions from memory across dozens of rule sets', 'Under-used programmes, mis-targeting, little signal on demand'],
    ['WITH NAGORIK SHATHI', 'Knows what may apply, why, which papers, and which office before setting out', 'Gives the same explanation for the same situation, with the rule shown', 'Rules written once and applied the same way; each decision replayable'],
    ['HOW WE WILL KNOW', 'Task completion and time to next step in a usability study', 'Minutes per enquiry before and after, in a UDC pilot', 'Share of programmes verified; time to reflect a rule change'],
  ], { y: 150, colW: [140, 230, 232, 230], rowH: [34, 82, 82, 70], size: 11.5 });
  tag(s, 'DOCS', { x: 64, y: 456, label: 'INTENDED VALUE · NOT MEASURED' });
  T(s, ['P27', 'P29']);
  await ALT.beforeAfter(D, L, ic, ctx, 'What changes for whom', ['P27', 'S21', 'P29']);

  // ---------------------------------------------------------------- 22 Theory of change
  s = D.slide('dark', { title: 'Theory of change', refs: ['P28'], topics: ['solution'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Theory of change'); headline(s, ['From verified content', { hl: ' to a completed application' }]);
  steps(s, [
    { n: '01', title: 'Inputs', body: 'Verified programme content, structured rules, a citizen\'s own words.' },
    { n: '02', title: 'Outputs', body: 'Relevant programmes, visible uncertainty and a rule trace.' },
    { n: '03', title: 'Outcomes', body: 'A clearer next step; fewer wasted trips and avoidable rejections.' },
    { n: '04', title: 'Impact', body: 'More eligible people complete applications. To be measured in a governed pilot.' },
  ], { y: 270 });
  text(s, 'No pilot or field outcome has been completed for this product. Step 04 is a hypothesis.', { x: 64, y: 438, w: 832, h: 20, size: 12, bold: true, color: C.brass });
  T(s, ['P28']);

  // ---------------------------------------------------------------- 23 What we do not claim
  s = D.slide('light', { title: 'What we do not claim', refs: ['P20', 'A11', 'C15', 'E04', 'A04'], topics: ['solution'], criteria: ['Quality'] });
  eyebrow(s, 'Honest limits'); headline(s, 'Three things we do not claim');
  const nc = [
    ['LuLandmark', 'Not a government app', 'The store listing says so in both languages. Each programme page sends the citizen to the official office or website to confirm.'],
    ['LuScale', 'Not a decision', 'Every result is a preliminary check. The responsible office makes the final decision.'],
    ['LuFlaskConical', 'Not field-validated', 'All benchmarks are synthetic, labelled by one person. No real-user study yet. 0 of 59 live services are verified by an official.'],
  ];
  for (let i = 0; i < nc.length; i++) {
    const [icn, t, b] = nc[i]; const x = 64 + i * 289.33;
    imageData(s, await ic.lucide(icn, C.deepBrass), { x, y: 176, w: 30, h: 30 });
    text(s, t.toUpperCase(), { x, y: 222, w: 260, h: 16, size: 11, bold: true, spacing: 1.4, color: C.deepBrass });
    text(s, b, { x, y: 246, w: 260, h: 150, size: 15, bold: true, lh: 1.25 });
  }
  text(s, 'An earlier pilot of the complaint-only version (2 districts, 33 citizens, 102 complaints) appears in one past document, has no records behind it, and is not used as evidence here.', { x: 64, y: 420, w: 832, h: 40, size: 11, color: C.smoke, italic: true });
  T(s, ['P20', 'A11', 'E04', 'A04', 'C15']);

  // ---------------------------------------------------------------- 24 Success measures
  s = D.slide('light', { title: 'How success will be measured', option: 'A', refs: ['P29', 'A04'], topics: ['solution', 'statistics'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Success measures · proposed'); headline(s, 'What we will measure, and have not yet');
  grid(s, [
    ['Outcome', 'Measure', 'Status'],
    ['Right programme found', 'Share of real narratives where the top 3 includes the caseworker\'s choice (independent labels)', 'Not measured'],
    ['Safe certainty', 'Rate of "eligible" shown when an expert says not eligible', 'Synthetic only'],
    ['Usable by low-literacy users', 'Task completion, time to next step, drop-off at confirmation taps', 'Not measured'],
    ['Action taken', 'Saved plans; applications started and completed (needs office data)', 'Not measured'],
    ['Content health', 'Share of programmes verified; days since last check', '0 of 59 verified (reported)'],
    ['Operator value', 'UDC operator minutes per enquiry, before and after', 'Not measured'],
  ], { y: 150, colW: [200, 462, 170], size: 11, rowH: 40, boldFirst: true });
  T(s, ['P29', 'A04']);
  await ALT.success(D, L, ic, ctx, 'How success will be measured', ['P29', 'A04']);
};
