'use strict';
// Section C: zoning (57-64), evidence (65-72), traction and business (73-82), roadmap and close (83-85), appendix (86-90)
const path = require('path');
const lib = require('./lib');
const ALT = require('./alts');
const { C, P, text, eyebrow, headline, sub, footer, rect, line, node, tag, placeholder, ph, image, imageData, matrix, grid, chart, steps, kpi, FONT_XB, REG } = lib;
const NAME = 'Nagorik Shathi';

function src(L, refs, extra) {
  const cites = [...new Set(refs.map((r) => L[r].cite))];
  let t = 'Sources: ' + cites.join('; ') + (extra ? '. ' + extra : '');
  if (t.length > 290) t = `Sources: ledger ${refs.join(', ')} (full citations in the appendix and manifest)` + (extra ? '. ' + extra : '');
  return t;
}
function heroMotifSmall(s) {
  s.addShape('custGeom', { x: P(960 - 230), y: 0, w: P(230), h: P(290), fill: { color: C.brass }, line: { type: 'none' }, objectName: 'hero_motif', points: [{ x: P(230), y: 0 }, { x: 0, y: P(290) }, { x: P(230), y: P(210), curve: { type: 'cubic', x1: P(66), y1: P(246), x2: P(164), y2: P(204) } }, { close: true }] });
}

module.exports = async function build(D, L, ic, ctx) {
  const T = (s, refs, extra) => footer(s, src(L, refs, extra));
  let s;

  // ================================================================ EVIDENCE
  D.addSection('Evidence and quality');
  // ---------------------------------------------------------------- 65 What we measured
  s = D.slide('light', { title: 'What was measured', option: 'A', refs: ['E01', 'E02', 'E04', 'E07', 'E09'], topics: ['statistics'], criteria: ['Quality'] });
  eyebrow(s, 'Evaluation · scope'); headline(s, 'Five test sets, all synthetic, all reproducible', { size: 30, h: 46 });
  grid(s, [
    ['Test set', 'What it measures', 'Size', 'Labels', 'Baseline'],
    ['Retrieval benchmark', 'Is the right programme in the top 1 / top 3?', '500 queries, 42 programmes', 'Synthetic, author-written', 'Keyword overlap, BM25'],
    ['Eligibility contract', 'Does the engine agree with expected verdicts?', '200 profiles, 10 programmes', 'Synthetic', 'Expected results'],
    ['Semantic extraction', 'Are facts about the writer extracted correctly?', '116 messages', 'One annotator', 'Patterns; free-form LLM'],
    ['Explanation verifier', 'Does it catch prose that contradicts the verdict?', '49 pairs (14 held out)', 'One annotator', 'None'],
    ['Eligibility corpus', 'Engine replay on generated cases', '1,294 cases', 'Synthetic', 'None'],
  ], { y: 130, colW: [150, 262, 160, 130, 130], size: 10.5, rowH: 44, boldFirst: true });
  tag(s, 'SYNTH', { x: 64, y: 410, label: 'SYNTHETIC · NO REAL-USER DATA' });
  text(s, 'Each runs offline from cached responses with one command, and reproduced to the decimal on 1 Nov 2026. None is field evidence.', { x: 64, y: 432, w: 832, h: 34, size: 11.5, color: C.smoke });
  T(s, ['E01', 'E02', 'E04', 'E07', 'E09']);
  await ALT.testSets(D, L, ic, ctx, 'What was measured', ['E01', 'E02', 'E04', 'E07', 'E09']);

  // ---------------------------------------------------------------- 66 Retrieval results
  s = D.slide('light', { title: 'Retrieval results', refs: ['E01'], topics: ['statistics'], criteria: ['Quality'] });
  eyebrow(s, 'Evaluation · retrieval'); headline(s, ['86.6%', { hl: ' in the top 3' }], { w: 320, size: 34, h: 90 });
  text(s, 'Share of 500 synthetic queries where the right programme is among the first three results.', { x: 64, y: 178, w: 300, h: 66, size: 12.5, bold: true, lh: 1.35 });
  text(s, 'Adding metadata (district, life event, deadline) to BM25 lifted top-3 recall from 78.4% to 86.6%. Bangla queries trail English: 80.4% vs 92.8%.', { x: 64, y: 252, w: 300, h: 100, size: 12.5, color: C.smoke, lh: 1.4 });
  text(s, 'Semantic embeddings: not run.', { x: 64, y: 364, w: 300, h: 20, size: 12.5, bold: true, color: C.deepBrass });
  chart(s, 'bar', [{ name: 'Top-1 recall', labels: ['Keyword overlap', 'BM25', 'Full pipeline'], values: [56.0, 62.6, 68.8] }, { name: 'Top-3 recall', labels: ['Keyword overlap', 'BM25', 'Full pipeline'], values: [74.0, 78.4, 86.6] }],
    { x: 384, y: 132, w: 512, h: 330, fmt: '0.0', max: 100, legend: true, valTitle: 'Recall, % of 500 synthetic queries', colors: [C.pewter, C.deepBrass] });
  T(s, ['E01'], 'Synthetic queries over 42 programmes');

  // ---------------------------------------------------------------- 67 Extraction
  s = D.slide('light', { title: 'Understanding results', refs: ['E04'], topics: ['statistics'], criteria: ['Quality', 'Uniqueness'] });
  eyebrow(s, 'Evaluation · understanding the citizen'); headline(s, 'Typed questions beat free extraction', { size: 30, h: 46 });
  chart(s, 'bar', [
    { name: 'Precision', labels: ['Keyword patterns', 'LLM, free extraction', 'LLM, typed questions', 'Jev, typed questions'], values: [69.3, 79.2, 99.3, 99.4] },
    { name: 'Recall', labels: ['Keyword patterns', 'LLM, free extraction', 'LLM, typed questions', 'Jev, typed questions'], values: [59.8, 65.5, 82.6, 91.4] },
  ], { x: 64, y: 130, w: 560, h: 330, fmt: '0.0', max: 100, legend: true, valTitle: '%, 116 synthetic messages', colors: [C.deepBrass, C.dark] });
  text(s, 'What this shows', { x: 650, y: 140, w: 246, h: 20, size: 14, bold: true });
  text(s, [{ para: 'Most of the gain comes from the contract (typed questions with a "not stated" answer): the same LLM rises from 79.2% to 99.3%.' }, { para: 'Jev\'s precision interval is 97.9 to 100%. Jev and the typed LLM cannot be told apart on precision with this sample.', space: 8 }, { para: 'Jev made 1 false assertion in 116 messages (0.06% of facts).', space: 8 }],
    { x: 650, y: 166, w: 246, h: 260, size: 11.5, color: C.smoke, lh: 1.35 });
  T(s, ['E04'], 'Single annotator; 17 cases shaped the question design');

  // ---------------------------------------------------------------- 68 End-to-end
  s = D.slide('dark', { title: 'End-to-end verdicts', refs: ['E05'], topics: ['statistics'], criteria: ['Quality'] });
  eyebrow(s, 'Evaluation · effect on verdicts'); headline(s, ['No false "you may be eligible"', { hl: ' with typed understanding' }]);
  chart(s, 'bar', [{ name: 'False "eligible" rate', labels: ['Keyword patterns', 'LLM, free extraction', 'LLM, typed', 'Jev, typed'], values: [1.21, 0.52, 0, 0] }],
    { x: 64, y: 180, w: 440, h: 280, fmt: '0.00"%"', max: 1.5, valTitle: '% of 1,160 verdicts', axisFmt: '0.0', colors: [C.brass] });
  grid(s, [['Understanding', 'Agreement', 'False "eligible"'], ['Keyword patterns', '93.5%', '14'], ['LLM, free extraction', '94.8%', '6'], ['LLM, typed questions', '97.7%', '0'], ['Jev, typed questions', '99.2%', '0']],
    { x: 540, y: 196, w: 356, colW: [176, 90, 90], size: 11, rowH: 36, align: ['left', 'right', 'right'] });
  text(s, 'Same rule engine and 10 programmes in every arm, so differences come from understanding alone.', { x: 540, y: 392, w: 356, h: 50, size: 11, color: C.ivoryMuted, lh: 1.35 });
  T(s, ['E05'], 'Synthetic, single annotator');

  // ---------------------------------------------------------------- 69 Calibration by language
  s = D.slide('light', { title: 'Calibration, speed and cost', refs: ['E06', 'E08'], topics: ['statistics'], criteria: ['Quality'] });
  eyebrow(s, 'Evaluation · calibration'); headline(s, ['Well calibrated overall.', { hl: ' Banglish is the weak spot.' }], { size: 30, h: 46 });
  chart(s, 'bar', [{ name: 'Accuracy of Jev typed answers', labels: ['English', 'Bangla', 'Banglish'], values: [98.0, 98.6, 87.7] }],
    { x: 64, y: 130, w: 440, h: 320, fmt: '0.0"%"', min: 50, max: 100, valTitle: 'Accuracy, %', colors: [C.dark, C.dark, C.deepBrass], extra: { invertedColors: [C.dark, C.dark, C.deepBrass] } });
  await lib.cards(s, ic, [
    { icon: 'LuGauge', value: '0.012', title: 'calibration error', body: 'Over 1,010 typed answers; accuracy 97.1%.' },
    { icon: 'LuTimer', value: '587 ms', title: 'p95 understanding', body: 'Jev, measured in this app.' },
    { icon: 'LuCoins', value: '$0.000156', title: 'per turn', body: 'Jev at vendor list price.' },
  ], { x: 528, w: 368, y: 132, h: 220, th: 38, vsize: 16, vh: 24, bsize: 10, gap: 10 });
  text(s, 'Banglish (Bangla in Latin letters) is how many people text. Accuracy there is lower; more Banglish data and real messages come next.', { x: 528, y: 362, w: 368, h: 60, size: 11.5, color: C.smoke, lh: 1.35 });
  T(s, ['E06', 'E08'], 'Synthetic, single annotator');

  // ---------------------------------------------------------------- 71 Engineering quality
  s = D.slide('dark', { title: 'Engineering quality', refs: ['P02', 'E03', 'E10'], topics: ['statistics'], criteria: ['Quality'] });
  eyebrow(s, 'Engineering quality'); headline(s, ['Tested, reproducible,', { hl: ' and audited by ourselves' }]);
  kpi(s, { x: 64, y: 290, value: '945 / 949', label: 'automated tests pass', note: 'The 4 failures are in one test file that lags a code change.', size: 38 });
  kpi(s, { x: 353, y: 290, value: '9 / 9', label: 'offline safety checks', note: 'Invented programme, wrong threshold, injection, provider failure and more.' });
  kpi(s, { x: 643, y: 290, value: '8', label: 'defects found and fixed', note: 'In our own adversarial audit, 30 Sep 2026.', w: 253 });
  rect(s, { x: 64, y: 448, w: 832 * 945 / 949, h: 8, fill: C.brass, name: 'bar_tests' }); rect(s, { x: 64 + 832 * 945 / 949, y: 448, w: 832 * 4 / 949, h: 8, fill: C.pewter });
  T(s, ['P02', 'E03', 'E10']);

  // ---------------------------------------------------------------- 72 Limits
  s = D.slide('light', { title: 'Limits of the evidence', option: 'A', refs: ['E04', 'E11', 'E12', 'A04', 'P30'], topics: ['statistics'], criteria: ['Quality'] });
  eyebrow(s, 'Limits'); headline(s, 'What the evidence cannot show yet', { size: 30, h: 46 });
  grid(s, [
    ['Limit', 'Why it matters', 'What would fix it'],
    ['One annotator wrote and labelled the tests', 'Labels encode one person\'s judgement', 'A second annotator and an independent split'],
    ['No real citizen messages', 'Real dialects, spelling and voice are harder', '10 to 20 consented narratives through a Digital Centre'],
    ['Working tree uses an unmeasured question set (2.1.0)', 'Thresholds were set on 2.0.0', 'Re-run the study before the next release'],
    ['Engine 2.0.0 sign-off pending', '1,043 of 67,410 test evaluations (1.55%) moved toward "eligible" in 4 programmes', 'Owner review of those programmes'],
    ['0 of 59 live services verified', 'Every answer carries an "unverified" warning', 'An institution that owns verification'],
  ], { y: 130, colW: [260, 300, 272], size: 10.5, rowH: 50, boldFirst: true });
  T(s, ['E04', 'E12', 'E11', 'A04']);
  await ALT.limits(D, L, ic, ctx, 'Limits of the evidence', ['E04', 'E11', 'E12', 'A04', 'P30']);

  // ================================================================ TRACTION AND BUSINESS
  D.addSection('Play Store, traction and business');
  // ---------------------------------------------------------------- 73 Play Store (A4)
  s = D.slide('light', { title: 'Android app on Google Play', refs: ['P20', 'T01', 'A01'], topics: ['playstore', 'traction'], criteria: ['Proof/Market', 'Features'], notes: 'Store facts are placeholders until the owner supplies them. The repository holds only the draft listing (docs/play-store/listing.md); the architecture review says the current Google Play release status is unknown.' });
  rect(s, { x: 0, y: 0, w: 380, h: 540, fill: C.dark, name: 'sidebar' });
  image(s, 'docs/play-store/icon-512.png', { x: 64, y: 60, w: 52, h: 52, alt: 'App icon' });
  text(s, 'PRODUCT 01', { x: 132, y: 64, w: 200, h: 16, size: 11, bold: true, spacing: 1.6, color: C.brass });
  text(s, NAME, { x: 132, y: 80, w: 240, h: 40, size: 26, bold: true, color: C.ivory });
  text(s, 'নাগরিক সাথী for Android. Find support programmes you may qualify for, and the papers you need.', { x: 64, y: 134, w: 290, h: 76, size: 13, color: C.ivoryMuted, lh: 1.35 });
  text(s, 'WHO USES IT', { x: 64, y: 300, w: 290, h: 16, size: 11, bold: true, spacing: 1.6, color: C.brass });
  text(s, 'Citizens aged 18 and over, in Bangla or English', { x: 64, y: 320, w: 290, h: 40, size: 13, color: C.ivory });
  text(s, 'PRICE', { x: 64, y: 382, w: 290, h: 16, size: 11, bold: true, spacing: 1.6, color: C.brass });
  text(s, 'Free', { x: 64, y: 398, w: 290, h: 54, size: 38, bold: true, color: C.ivory });
  text(s, 'No ads. No fee between a citizen and their entitlement.', { x: 64, y: 456, w: 290, h: 32, size: 11, color: C.ivoryMuted });
  text(s, 'Store listing', { x: 428, y: 62, w: 400, h: 36, size: 23, bold: true });
  const pf = [['LuSearch', 'Browse programmes', 'Allowances, education, health, farming, training.'], ['LuBadgeCheck', 'Likely eligibility', 'A guide with reasons; the office decides.'], ['LuFileText', 'Papers and office', 'What to bring and where to go.'], ['LuMic', 'Type or speak', 'Ask the assistant and hear the answer.'], ['LuBookmark', 'Save and track', 'Keep application steps in one place.'], ['LuLanguages', 'Bangla and English', 'With larger text sizes.']];
  for (let i = 0; i < pf.length; i++) {
    const [icn, t, b] = pf[i]; const x = [428, 676][i % 2]; const y = [112, 172, 232][Math.floor(i / 2)];
    imageData(s, await ic.lucide(icn, C.deepBrass), { x, y: y + 1, w: 16, h: 16 });
    text(s, t, { x: x + 24, y, w: 200, h: 18, size: 13.5, bold: true });
    text(s, b, { x, y: y + 22, w: 212, h: 34, size: 11, color: C.smoke, lh: 1.25 });
  }
  placeholder(s, 'DATA', 'Play Store link, package name, live version and release date', { x: 428, y: 294, w: 228, h: 70, size: 9.5 });
  placeholder(s, 'DATA', 'install count, rating and number of reviews, with the date read', { x: 668, y: 294, w: 228, h: 70, size: 9.5 });
  rect(s, { x: 428, y: 375, w: 468, h: 86, fill: C.dark, name: 'inset' });
  text(s, 'TRUST NOTICE IN THE LISTING', { x: 446, y: 388, w: 430, h: 16, size: 11, bold: true, spacing: 1.6, color: C.brass });
  text(s, '"Not a government app." Each programme names its office or official site. 10 official .gov.bd sources listed.', { x: 446, y: 408, w: 430, h: 46, size: 12, color: C.ivory, lh: 1.3 });
  footer(s, null);

  // ---------------------------------------------------------------- 74 Traction
  s = D.slide('dark', { title: 'Traction today', refs: ['A04', 'T02', 'T01'], topics: ['traction', 'statistics'], criteria: ['Proof/Market'], notes: 'Small numbers, shown as they are. 59 services and 13 users come from an internal status note of 30 Nov 2026 and were not independently checked. Revenue is owner-supplied.' });
  eyebrow(s, 'Traction · early, and small'); headline(s, ['Live, in use, and earning a little.', { hl: ' Early numbers, shown as they are.' }], { h: 100 });
  kpi(s, { x: 64, y: 280, value: '59', label: 'services live', note: 'Reported, 30 Nov 2026. None verified by an official yet.' });
  kpi(s, { x: 353, y: 280, value: '13', label: 'registered users', note: 'Reported, 30 Nov 2026. The note does not say whether test accounts are included.' });
  text(s, 'REVENUE', { x: 643, y: 280, w: 253, h: 16, size: 11, bold: true, spacing: 1.4, color: C.brass });
  placeholder(s, 'DATA', 'revenue amount, period, source and how it is collected', { x: 643, y: 302, w: 253, h: 96, size: 10.5 });
  [[59, 0, 'Verified services: 0 of 59']].forEach(([tot, v, l]) => { rect(s, { x: 64, y: 432, w: 540, h: 12, fill: C.slate, name: 'bar_unverified' }); text(s, l, { x: 64, y: 448, w: 540, h: 16, size: 10.5, color: C.ivoryMuted }); });
  T(s, ['A04', 'T02']);

  // ---------------------------------------------------------------- 75 Revenue detail
  s = D.slide('light', { title: 'Revenue so far', refs: ['T02', 'T03'], topics: ['traction', 'business'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Revenue · shown honestly'); headline(s, 'Revenue so far: small, and real', { size: 30, h: 46 });
  placeholder(s, 'CHART', 'monthly revenue by source (bars), BDT, with the period stated on the axis', { x: 64, y: 130, w: 480, h: 300 });
  grid(s, [['Field', 'Value'], ['Total to date', ph(s, 'DATA', 'BDT amount')], ['Period', ph(s, 'DATA', 'from and to dates')], ['Source (who paid, for what)', ph(s, 'DATA', 'payer type and service')], ['How it is collected', ph(s, 'DATA', 'method, e.g. invoice or mobile payment')], ['Recurring or one-off', ph(s, 'DATA', 'nature of the revenue')]],
    { x: 576, y: 130, w: 320, colW: [130, 190], size: 9.5, rowH: 46, boldFirst: true });
  text(s, 'Revenue is shown as received, with no annualising and no projections. Citizens never pay; any revenue comes from an institution or a service contract.', { x: 64, y: 444, w: 832, h: 34, size: 11, color: C.smoke, italic: true });
  T(s, ['T02', 'T03']);

  // ---------------------------------------------------------------- 76 Previous participations
  s = D.slide('light', { title: 'Previous participations', refs: ['C10', 'C11', 'C12', 'C13', 'C06'], topics: ['traction'], criteria: ['Proof/Market'], notes: 'Photos are the team\'s own, taken from docs/Final_Shebar_janala.pptx slide 6. That deck claims 7 awards; three are backed by an image. The Innovation World Cup photo says Bronze Medal while the deck caption says Runner-Up.' });
  eyebrow(s, 'Previous participations · as Shebar Janala'); headline(s, 'The earlier version has been judged before', { size: 30, h: 46 });
  const aw = [['image2.jpg', 1600 / 900, 'Bangladesh ICT & Innovation Awards 2025', 'Champion, Public Sector and Government (organised by BIIN)', 'DOCS', 'PHOTO EVIDENCE'], ['image3.jpg', 1240 / 1754, 'APICTA Awards 2025, Kaohsiung', 'Nominee, 24th APICTA (Certificate of Participation, 8 Dec 2025)', 'DOCS', 'CERTIFICATE'], ['image4.jpg', 1280 / 853, 'Innovation World Cup', 'Photo shows "Category: SDG, Bronze Medal"; the team deck says "Runner-Up"', 'CONFLICT', 'CONFLICT · CONFIRM']];
  const ap = [[64, 132, 250], [334, 132, 120], [474, 132, 210]];
  const media = path.join(lib.ASSETS, 'awards');
  aw.forEach(([f, r, t, b, k, lab], i) => {
    const [x, y, w] = ap[i]; const h = i === 1 ? 170 : w / r;
    image(s, path.join(media, f), { x, y, w, h, frame: true, alt: t, credit: { source: `docs/Final_Shebar_janala.pptx slide 6 (${f})`, license: 'Own asset (team)', credit: 'ImpactFuse Coalition' } });
  });
  const cap = [[64, 290, 250], [334, 310, 120], [474, 290, 210]];
  aw.forEach(([f, r, t, b, k, lab], i) => { const [x, y, w] = cap[i]; text(s, t, { x, y, w, h: 36, size: 11.5, bold: true, lh: 1.15 }); text(s, b, { x, y: y + 38, w, h: 74, size: 10, color: C.smoke, lh: 1.25 }); tag(s, k, { x, y: y + 116, label: lab }); });
  text(s, 'Not counted here', { x: 710, y: 132, w: 186, h: 18, size: 13, bold: true });
  text(s, 'The same team deck says "7 awards". Only these 3 have an image in the repository.', { x: 710, y: 154, w: 186, h: 60, size: 11, color: C.smoke, lh: 1.3 });
  placeholder(s, 'EVIDENCE', 'certificates or links for the other 4 awards', { x: 710, y: 222, w: 186, h: 76, size: 10 });
  text(s, 'APICTA rule: past winners in the last three years cannot re-enter; nominees can. 2025 was a nomination.', { x: 710, y: 310, w: 186, h: 80, size: 10.5, color: C.deepBrass, bold: true, lh: 1.3 });
  T(s, ['C10', 'C11', 'C12', 'C13', 'C06']);

  // ---------------------------------------------------------------- 77 Version history
  s = D.slide('dark', { title: 'Product versions', refs: ['C10', 'C11', 'C14', 'C15', 'E10', 'A01', 'N01'], topics: ['traction'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Product versions'); headline(s, ['From a complaint channel', { hl: ' to an eligibility assistant' }]);
  const tl = [['2025', 'Shebar Janala, civic complaints', 'National champion (BIIN); APICTA nominee'], ['Jul 2026', 'AccessAI prototype', 'Rule engine, search, bilingual assistant'], ['Aug 2026', 'Civic layer', 'Budgets, issues, ledger, USSD (not launched)'], ['Sep 2026', 'BCOLBD finalist; typed evidence', 'Self-audit: 8 defects fixed'], ['Nov 2026', 'Nagorik Shathi for Android', 'Flutter app; listing v1.0.3']];
  rect(s, { x: 64, y: 260, w: 832, h: 2, fill: C.slate });
  tl.forEach(([d, t, b], i) => { const x = 64 + i * 170; rect(s, { x, y: 252, w: 18, h: 18, fill: i === 4 ? C.brass : C.slate, name: 'tl_marker' }); text(s, d, { x, y: 218, w: 150, h: 22, size: 15, font: FONT_XB, color: C.brass, name: 'num_year' }); text(s, t, { x, y: 286, w: 150, h: 40, size: 13, bold: true, lh: 1.15 }); text(s, b, { x, y: 330, w: 150, h: 60, size: 11, color: C.ivoryMuted, lh: 1.3 }); });
  text(s, [{ text: 'Not used as evidence: ', options: { bold: true, color: C.brass } }, { text: 'a 2025 complaint pilot (2 districts, 33 citizens, 102 complaints) appears in one past document; no records exist and a later document contradicts it.' }], { x: 64, y: 420, w: 832, h: 40, size: 11.5, color: C.ivoryMuted });
  T(s, ['C10', 'C11', 'C14', 'C15', 'E10']);

  // ---------------------------------------------------------------- 78 Business model (A2 binary)
  s = D.slide('light', { title: 'Business model', refs: ['T03'], topics: ['business'], criteria: ['Proof/Market'], notes: 'Model from the Aug 2026 deck. The final whitepaper notes no customer interview or willingness-to-pay study exists. Prices are placeholders.' });
  rect(s, { x: 550, y: 0, w: 410, h: 540, fill: C.dark, name: 'split' });
  eyebrow(s, 'Business model', { w: 460 }); headline(s, ['Citizens use it free.', { hl: ' Institutions pay.' }], { w: 460, size: 34, h: 110 });
  text(s, '01 · CITIZENS', { x: 64, y: 268, w: 440, h: 16, size: 11, bold: true, spacing: 1.4, color: C.deepBrass });
  text(s, 'Free, with no ads', { x: 64, y: 290, w: 440, h: 30, size: 22, bold: true });
  text(s, 'Finding out what you may be owed is always free.', { x: 64, y: 326, w: 430, h: 50, size: 13, color: C.smoke, lh: 1.35 });
  const cw = require(path.join(lib.ASSETS, 'photos', 'credits.json')).find((c) => c.file.startsWith('Harvesting'));
  image(s, path.join(lib.ASSETS, 'photos', cw.file), { x: 64, y: 384, w: 440, h: 92, cover: true, alt: 'Rural women in Bangladesh smiling during a harvest', credit: { source: cw.page, license: cw.license, credit: cw.artist } });
  text(s, `Photo: ${cw.artist}, ${cw.license}, Wikimedia Commons`, { x: 64, y: 478, w: 440, h: 12, size: 8, color: C.smoke, name: 'credit' });
  text(s, '02 · INSTITUTIONS', { x: 598, y: 72, w: 300, h: 16, size: 11, bold: true, spacing: 1.4, color: C.brass });
  const streams = [['Licence to programme owners', 'Ministries or local government use it as the verified front door for their programmes.'], ['Donor-funded verification', 'A development partner pays to verify its programmes; gets the donor portal view.'], ['Union Parishad support fee', 'A light fee for the budget-transparency and issue-tracking module.']];
  streams.forEach(([t, b], i) => { const y = 104 + i * 104; text(s, t, { x: 598, y, w: 300, h: 22, size: 16, bold: true, color: C.ivory }); text(s, b, { x: 598, y: y + 26, w: 298, h: 60, size: 12, color: C.ivoryMuted, lh: 1.3 }); });
  text(s, 'No willingness-to-pay study yet.', { x: 598, y: 430, w: 298, h: 20, size: 12, bold: true, color: C.brass });
  footer(s, src(L, ['T03']), { w: 460, y: 500, h: 16 });

  // ---------------------------------------------------------------- 79 Revenue streams table
  s = D.slide('light', { title: 'Revenue model', option: 'A', refs: ['T03', 'S16', 'S15', 'S06'], topics: ['business'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Revenue model'); headline(s, 'Who would pay, for what, per what unit', { size: 30, h: 46 });
  grid(s, [
    ['Stream', 'Payer', 'Unit', 'Price', 'Status'],
    ['Programme licence', 'Ministry, department or a2i-type programme', 'Per programme per year', ph(s, 'PRICE', 'BDT per programme per year'), 'Idea; no agreement'],
    ['Verification service', 'Development partner or NGO', 'Per programme verified and kept current', ph(s, 'PRICE', 'BDT per programme'), 'Idea; no agreement'],
    ['Union module', 'Union Parishad', 'Per union per month', ph(s, 'PRICE', 'BDT per union per month'), 'Module built, not launched'],
    ['Assisted channel', 'Digital Centre network or NGO', 'Per operator seat per month', ph(s, 'PRICE', 'BDT per seat'), 'Operator mode not built'],
  ], { y: 130, colW: [150, 210, 170, 170, 132], size: 10, rowH: 56, boldFirst: true });
  text(s, 'Units that exist today: about 4,554 Union Parishads, 9,500+ Digital Centres, and 95 social security programmes, each with an owning ministry.', { x: 64, y: 430, w: 832, h: 36, size: 11.5, bold: true });
  T(s, ['T03', 'S16', 'S15', 'S06']);
  await ALT.moneyFlow(D, L, ic, ctx, 'Revenue model', ['T03', 'S16', 'S15', 'S06']);

  // ---------------------------------------------------------------- 80 TAM/SAM/SOM people (A5 ladder)
  s = D.slide('light', { title: 'TAM, SAM and SOM: people', refs: ['S01', 'S04', 'S12', 'M01', 'M02', 'M04'], topics: ['tamsamsom', 'statistics'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Market size · people (estimates)'); headline(s, 'Who could use it, and who we can reach', { size: 30, h: 46 });
  text(s, 'Bottom-up from official counts. Bar lengths are proportional to the figures. SOM needs the team\'s rollout plan.', { x: 64, y: 130, w: 832, h: 18, size: 12, color: C.smoke });
  const lad = [['169.8 M', 'Population', 'Census 2022 (final)', 'Context', 169.8, C.dark], ['31.8 M', 'TAM: people below the poverty line', '169.8 M × 18.7% (2022)', 'Estimate', 31.8, C.slate], ['18.8 M', 'SAM: of those, likely online', '31.8 M × 59.2% internet use; an upper bound', 'Estimate', 18.8, '6F7F86']];
  lad.forEach(([v, t, f, k, n, c], i) => {
    const y = 168 + i * 66; const w = Math.max(96, 290 * n / 169.8);
    rect(s, { x: 64, y, w, h: 50, fill: c, name: 'ladder_bar' }); text(s, v, { x: 76, y: y + 13, w: 180, h: 26, size: 20, bold: true, color: C.ivory, name: 'ladder_val' });
    text(s, t, { x: 372, y: y + 4, w: 360, h: 18, size: 13.5, bold: true }); text(s, f, { x: 372, y: y + 24, w: 380, h: 18, size: 11, color: C.smoke }); text(s, k, { x: 760, y: y + 14, w: 136, h: 18, size: 12, bold: true, align: 'right', color: C.deepBrass });
  });
  rect(s, { x: 64, y: 366, w: 96, h: 50, fill: C.deepBrass, name: 'ladder_bar' }); text(s, 'SOM', { x: 76, y: 379, w: 80, h: 26, size: 20, bold: true, color: C.ivory });
  text(s, 'SOM: people in the unions we roll out to, who adopt', { x: 372, y: 370, w: 380, h: 18, size: 13.5, bold: true });
  text(s, 'Unions in rollout × about 25,500 rural people per union × adoption rate', { x: 372, y: 390, w: 380, h: 32, size: 11, color: C.smoke });
  placeholder(s, 'TARGET', 'year-1 unions, adoption rate', { x: 760, y: 362, w: 136, h: 62, size: 9 });
  T(s, ['S01', 'S04', 'S12', 'M01', 'M02', 'M04']);

  // ---------------------------------------------------------------- 81 Institutional market
  s = D.slide('light', { title: 'TAM, SAM and SOM: institutions', option: 'A', refs: ['S16', 'S15', 'S06', 'M03', 'M05', 'T03'], topics: ['tamsamsom', 'business'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Market size · paying institutions'); headline(s, 'The paying market is offices', { size: 30, h: 46 });
  grid(s, [
    ['Layer', 'Unit', 'Count', 'Price per unit', 'Formula', 'Value (BDT / year)'],
    ['TAM', 'Union Parishads', '4,554', ph(s, 'PRICE', 'per union per month'), 'count × price × 12', ph(s, 'DERIVED', 'computed once price is set')],
    ['TAM', 'Digital Centres (assisted seats)', '9,500+', ph(s, 'PRICE', 'per seat per month'), 'count × price × 12', ph(s, 'DERIVED', 'computed once price is set')],
    ['TAM', 'Social security programmes', '95', ph(s, 'PRICE', 'per programme per year'), 'count × price', ph(s, 'DERIVED', 'computed once price is set')],
    ['SAM', 'Units in the first divisions served', ph(s, 'TARGET', 'divisions and unit counts'), 'as above', 'subset of TAM', ph(s, 'DERIVED', 'computed')],
    ['SOM', 'Contracts signed in the first year', ph(s, 'TARGET', 'number of contracts'), 'as above', 'contracts × price', ph(s, 'DERIVED', 'computed')],
  ], { y: 130, colW: [60, 190, 110, 160, 132, 180], size: 9, rowH: 50, boldFirst: true });
  text(s, 'Why no BDT total: there is no price list and no willingness-to-pay study. A number here would be invented. The formula is ready for the team\'s prices.', { x: 64, y: 444, w: 832, h: 30, size: 11, color: C.deepBrass, bold: true });
  T(s, ['S16', 'S15', 'S06', 'T03']);
  await ALT.institutions(D, L, ic, ctx, 'TAM, SAM and SOM: institutions', ['S16', 'S15', 'S06', 'M03', 'M05', 'T03']);

  // ---------------------------------------------------------------- 82 Existing beneficiaries as a near-term segment
  s = D.slide('dark', { title: 'A near-term segment', refs: ['M03', 'S10', 'S07', 'S08', 'A04'], topics: ['tamsamsom', 'statistics'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Near-term segment · estimates'); headline(s, ['9 million people already receive', { hl: ' the two largest allowances' }]);
  kpi(s, { x: 64, y: 284, value: '90 lakh', label: 'allowance recipients', note: 'Old-age 61 lakh + widow 29 lakh, FY2025-26. They need status checks.' });
  kpi(s, { x: 353, y: 284, value: '35 M+', label: 'people paid through G2P', note: 'Each with a verified NID and phone: the people a status check would serve.' });
  kpi(s, { x: 643, y: 284, value: '13', label: 'users today (reported)', note: 'The honest starting point for any SOM.', w: 253 });
  rect(s, { x: 64, y: 440, w: 832, h: 10, fill: C.slate, name: 'scale_bar' }); rect(s, { x: 64, y: 440, w: 832 * 9.0 / 35, h: 10, fill: C.brass, name: 'scale_part' });
  text(s, 'Allowance recipients as a share of G2P recipients (9.0 M of 35 M+)', { x: 64, y: 454, w: 600, h: 14, size: 10, color: C.ivoryMuted });
  T(s, ['M03', 'S10', 'A04']);

  // ================================================================ ROADMAP AND CLOSE
  D.addSection('Roadmap and close');
  // ---------------------------------------------------------------- 83 Roadmap
  s = D.slide('light', { title: 'Roadmap', option: 'A', refs: ['A08', 'E12', 'P29', 'A04', 'P30', 'X07'], topics: ['business'], criteria: ['Proof/Market', 'Quality'] });
  eyebrow(s, 'Roadmap · ordered by dependency'); headline(s, 'Trust first, then reach, then scale', { size: 30, h: 46 });
  matrix(s, [
    ['', 'Now (phases 0 and 1)', 'Next (phases 2 and 3)', 'Later (phases 4 to 6)'],
    ['CONTENT', 'Verification owner; check each live service against its circular; hide or approve', 'Programme owners update their own entries', 'Scheduled discovery across approved sources'],
    ['PRODUCT', 'Usability study with low-literacy users through a Digital Centre', 'Operator mode for Digital Centre staff; appeal guidance after a "no"', 'iOS; document capture; USSD with an aggregator'],
    ['EVIDENCE', 'Second annotator; re-measure question set 2.1.0', '10 to 20 consented real narratives; independent split', 'Governed pilot measuring completed applications'],
    ['PLATFORM', 'Urgent security fixes; backups and restore test', 'Kubernetes, MySQL InnoDB and monitoring on PayNext', 'Isolated scraper and AI gateway; launch checks'],
  ], { y: 130, colW: [110, 240, 241, 241], rowH: [28, 70, 70, 60, 56], size: 10.5 });
  T(s, ['A08', 'E12', 'P29', 'X07']);
  await ALT.roadmap(D, L, ic, ctx, 'Roadmap', ['A08', 'E12', 'P29', 'A04', 'P30', 'X07']);

  // ---------------------------------------------------------------- 84 Risks
  s = D.slide('light', { title: 'Risks and mitigations', option: 'A', refs: ['A16', 'A04', 'P20', 'A11', 'E06', 'X01'], topics: ['business'], criteria: ['Quality'] });
  eyebrow(s, 'Risks'); headline(s, 'What could go wrong, and what we do about it', { size: 30, h: 46 });
  grid(s, [
    ['Risk', 'Mitigation in place', 'Still open'],
    ['A citizen reads a result as an official decision', '"Preliminary check" notice; office named; not-a-government-app label', 'Appeal or human review path'],
    ['Safety friction excludes low-literacy users', 'One question at a time; one-tap confirmation', 'Usability study'],
    ['Unverified content misleads', 'Confidence caps; warnings on every unverified entry', 'An institution that owns verification'],
    ['Personal data reaches foreign AI providers', 'Redaction; consent for health data; data held on PayNext; template fallback', 'Legal review of AI provider location'],
    ['Vendor or model change breaks calibration', 'Pinned model; thresholds per engine; typed-LLM fallback', 'Re-measure on every change'],
    ['Banglish and dialect speech underperform', 'Uncertain facts become questions', 'Real Banglish and voice data'],
  ], { y: 130, colW: [250, 330, 252], size: 10.5, rowH: 44, boldFirst: true });
  T(s, ['A11', 'A16', 'A04', 'E06', 'X01']);
  await ALT.risks(D, L, ic, ctx, 'Risks and mitigations', ['A16', 'A04', 'P20', 'A11', 'E06', 'X01']);

  // ---------------------------------------------------------------- 85 Close (A11)
  s = D.slide('dark', { title: 'What we ask for', refs: ['A04', 'P29'], topics: [], criteria: ['Proof/Market'] });
  heroMotifSmall(s);
  eyebrow(s, 'Next steps'); headline(s, 'Four things that would change the evidence', { w: 640 });
  const asks = [['01', 'An institution to own verification of programme content.'], ['02', 'A Digital Centre or NGO partner for a consented usability study.'], ['03', 'Guidance on data location for AI and speech providers.'], ['04', 'Introductions to programme owners for rule review.']];
  asks.forEach(([n, t], i) => { const x = [64, 418][i % 2]; const y = [236, 306][Math.floor(i / 2)]; text(s, n, { x, y: y - 2, w: 44, h: 34, size: 22, font: FONT_XB, color: C.brass, name: 'num_ask' }); text(s, t, { x: x + 48, y: y + 2, w: 290, h: 46, size: 13.5, lh: 1.3 }); });
  image(s, 'docs/play-store/icon-512.png', { x: 64, y: 440, w: 40, h: 40, alt: 'App icon' });
  text(s, [{ text: 'নাগরিক সাথী  ', options: { bold: true } }, { text: NAME, options: { bold: true } }], { x: 116, y: 448, w: 400, h: 26, size: 15, color: C.ivory, valign: 'middle' });
  footer(s, null);

  // ================================================================ APPENDIX
  D.addSection('Appendix');
  // ---------------------------------------------------------------- 86 References: external
  s = D.slide('light', { title: 'References: data sources', refs: ['S04', 'S12', 'S14', 'C01'], topics: ['statistics'], criteria: [] });
  eyebrow(s, 'Appendix · references: data sources'); headline(s, 'Data sources', { size: 30, h: 40 });
  const web = Object.values(L).filter((e) => /^[SCX]\d/.test(e.id) && /https?:/.test(e.source)).map((e) => [e.id, e.cite, e.status]);
  grid(s, [['ID', 'Source', 'Status']].concat(web), { y: 130, colW: [50, 662, 120], size: 7.5, headSize: 8, rowH: 13.4 });
  footer(s, 'Full URLs, access dates and claims: ASSET-AND-PLACEHOLDER-MANIFEST.md (claim ledger). Status "press" = official figure reported by the press; primary not read.');

  // ---------------------------------------------------------------- 87 References: repository
  s = D.slide('light', { title: 'References: repository evidence', refs: ['P01', 'A01'], topics: [], criteria: [] });
  eyebrow(s, 'Appendix · references: repository'); headline(s, 'Repository and document evidence', { size: 30, h: 40 });
  const groups = {};
  for (const e of Object.values(L)) { if (!/^[PAETNCX]\d/.test(e.id) || !e.paths) continue; const k = e.paths[0]; (groups[k] = groups[k] || []).push(e.id); }
  const rowsR = Object.entries(groups).map(([p, ids]) => [p, ids.join(', ')]);
  const halfR = Math.ceil(rowsR.length / 2);
  [rowsR.slice(0, halfR), rowsR.slice(halfR)].forEach((rr, k) => grid(s, [['Primary path', 'Ledger IDs']].concat(rr), { x: 64 + k * 424, y: 130, w: 408, colW: [300, 108], size: 7.5, headSize: 8, rowH: 15 }));
  footer(s, 'Paths are relative to the repository root; [Misc]/docs is an untracked folder in the working tree.');

  // ---------------------------------------------------------------- 89 Discrepancies
  s = D.slide('light', { title: 'Where sources disagree', refs: ['N01', 'C12', 'C15', 'A02', 'A03', 'S03', 'P01', 'C13', 'X01', 'X05'], topics: [], criteria: ['Quality'] });
  eyebrow(s, 'Appendix · discrepancy log (summary)'); headline(s, 'Where our own sources disagree', { size: 30, h: 40 });
  grid(s, [
    ['Topic', 'Source A', 'Source B', 'This deck follows'],
    ['Product name', 'Nagorik Sathi (repo, logo, write-ups)', 'Nagorik Shathi (Play listing, live URL); Shebar Janala (architecture docs)', 'Play listing; confirm'],
    ['Codebase', 'This repo: 47 tables, 60 route files', 'Shipped backend: 50 tables, 71 route files', 'Both shown, labelled'],
    ['Hosting', 'Cloudflare Workers, then Vercel (docs, review)', 'PayNext DC and DR (owner, 1 Dec 2026)', 'PayNext; earlier hosts shown as history'],
    ['Database', 'Architecture review: PostgreSQL target', 'PayNext platform: MySQL InnoDB cluster', 'MySQL on PayNext; to confirm'],
    ['Complaint pilot', 'Preliminary whitepaper: 2 districts, 33 citizens, 102 complaints', 'Final whitepaper: no pilot completed; no records', 'Not used as evidence'],
    ['Innovation World Cup', 'Photo: Bronze Medal, SDG category', 'Team deck: Runner-Up', 'Shown as a conflict'],
    ['Awards count', 'Team deck: 7 awards', '3 backed by images', 'Only the 3 shown'],
    ['Literacy', 'Final census report: 74.80%', 'Preliminary: 74.66%', 'Final figure'],
  ], { y: 118, colW: [130, 260, 290, 152], size: 9, headSize: 9, rowH: 36, boldFirst: true });
  footer(s, 'Full log with resolution notes: ASSET-AND-PLACEHOLDER-MANIFEST.md, section "Discrepancy log".');

  // ---------------------------------------------------------------- 90 Credits and placeholders
  s = D.slide('light', { title: 'Credits and placeholders', refs: [], topics: [], criteria: [] });
  eyebrow(s, 'Appendix · image credits and open placeholders'); headline(s, 'Credits, and what is still missing', { size: 30, h: 40 });
  const credits = require(path.join(lib.ASSETS, 'photos', 'credits.json')).filter((c) => REG.images.some((im) => im.file.endsWith(c.file)));
  grid(s, [['Image', 'Author', 'Licence']].concat(credits.map((c) => [c.title.replace('File:', ''), c.artist, c.license])).concat([['Product screenshots, app icon, award photos', 'Team (own assets)', 'Own'], ['PayNext logo', 'PayNext brand book', 'PayNext asset'], ['Architecture diagrams', 'Team (Mermaid)', 'Own'], ['Technology logos', 'Simple Icons collection', 'CC0; trademarks of owners']]),
    { y: 118, w: 500, colW: [270, 120, 110], size: 8.5, headSize: 8.5, rowH: 24 });
  const byType = {}; for (const p of REG.placeholders) byType[p.type] = (byType[p.type] || 0) + 1;
  const phRows = Object.entries(byType).sort().map(([k, v]) => [k, String(v)]);
  const total = REG.placeholders.length;
  ctx.placeholderCounts = { byType, total };
  L.Q00 = { id: 'Q00', claim: 'Placeholder counts by type at build time (excluding this slide)', figures: phRows.map((r) => r[1]).concat([String(total)]), source: 'Computed by build.js from the placeholder registry', status: 'derived', cite: 'Computed at build time' };
  REG.slideRefs[s._num] = ['Q00'];
  grid(s, [['Placeholder type', 'Count']].concat(phRows).concat([[{ text: 'Total', bold: true }, { text: String(total), bold: true }]]), { x: 600, y: 118, w: 296, colW: [200, 96], size: 9.5, rowH: 22, totalRow: true, align: ['left', 'right'] });
  footer(s, 'Every placeholder is listed with its slide number in ASSET-AND-PLACEHOLDER-MANIFEST.md.');
};
