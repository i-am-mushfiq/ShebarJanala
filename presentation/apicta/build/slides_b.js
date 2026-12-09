'use strict';
// Section B: features (25-41) and architecture (42-56)
const path = require('path');
const lib = require('./lib');
const ALT = require('./alts');
const { mermaid, C, P, text, eyebrow, headline, sub, footer, rect, line, node, tag, placeholder, ph, image, imageData, matrix, grid, chart, steps, kpi, accent, muted, fg, FONT_XB, REG } = lib;
const NAME = 'Nagorik Shathi';

// ---------- feature inventory (status: LIVE | PARTIAL | PLANNED) ----------
const INVENTORY = [
  ['Programme catalogue with search and filters', 'LIVE', 'App, web', 'Play listing; 59 services (reported); seed in src/lib/db/seed'],
  ['Assistant: type or speak in Bangla, English or Banglish', 'LIVE', 'App, web', 'Play listing; src/modules/ai/conversation.service.ts'],
  ['One-tap confirmation of each understood fact', 'LIVE', 'App, web', 'src/modules/ai/evidence.ts; architecture doc 01 §1.7'],
  ['Rule-based eligibility with four outcomes and reasons', 'LIVE', 'App, web', 'src/modules/eligibility/engine.ts'],
  ['Required documents, steps and responsible office', 'LIVE', 'App, web', 'Play listing; requiredDocuments table'],
  ['Save programmes and track application steps', 'LIVE', 'App, web', 'Play listing; actionPlans tables'],
  ['Sign-in: phone and PIN, Google, email', 'LIVE', 'App, web', 'Architecture doc 01 §1.5; release notes'],
  ['Bangla and English, larger text sizes', 'LIVE', 'App, web', 'Play listing; src/messages/catalog.ts'],
  ['Privacy policy and account deletion pages', 'LIVE', 'Web', 'Play listing ("both pages are live")'],
  ['Admin: programmes, rule versions, separate verify step, AI logs', 'LIVE', 'Web (staff)', 'Architecture doc 01 §1.6; src/modules/admin'],
  ['Government-site discovery with staff review', 'PARTIAL', 'Web (staff)', 'One automated source, started by staff (doc 01 §1.8)'],
  ['Voice: speech-to-text and read-aloud', 'PARTIAL', 'App, web', 'Needs a speech provider; voice commands 33/33 offline'],
  ['Nearby offices on a map', 'PARTIAL', 'Web', 'OpenStreetMap places plus 327 sample locations'],
  ['Notifications and deadline reminders', 'PARTIAL', 'App, web', '7 notification types; no SMS provider configured'],
  ['Semantic (embedding) search', 'PARTIAL', 'Server', 'Code present; never run in a benchmark'],
  ['Official verification of programme content', 'PARTIAL', 'Web (staff)', 'Workflow built; 0 of 59 verified (reported)'],
  ['Personal timeline and calendar', 'PARTIAL', 'Web', 'Code present in this repository; app status unknown'],
  ['Civic issues, budget flags and escalation', 'PARTIAL', 'Web', 'Built, not launched (needs partners and review)'],
  ['Beneficiary records with tamper-evident ledger', 'PARTIAL', 'Web', 'Built, not launched; ledger audit run locally'],
  ['Leader, officer, donor and public portals', 'PARTIAL', 'Web', 'Built, not launched; screenshots on sample data'],
  ['USSD for basic phones', 'PARTIAL', 'Gateway', 'Simulator only; no aggregator contracted'],
  ['National ID check', 'PARTIAL', 'Server', 'Simulated: number format only'],
  ['Assisted mode for Digital Centre operators', 'PLANNED', 'Not built', 'Gap noted in project review'],
  ['Appeal or human review after a "no"', 'PLANNED', 'Not built', 'Open question Q5 in product docs'],
  ['Document capture and PDF notice extraction', 'PLANNED', 'Not built', 'Not identified in code'],
  ['iOS app', 'PLANNED', 'Not built', 'Project scaffold only'],
  ['AI Gateway, scheduler and worker runtimes', 'PLANNED', 'Not built', 'Target architecture (doc 02)'],
  ['PostgreSQL with pgvector; private network zones', 'PLANNED', 'Not built', 'Target architecture (docs 02, 03)'],
];
const counts = INVENTORY.reduce((a, r) => ((a[r[1]] = (a[r[1]] || 0) + 1), a), {});

function src(L, refs, extra) {
  const cites = [...new Set(refs.map((r) => L[r].cite))];
  let t = 'Sources: ' + cites.join('; ') + (extra ? '. ' + extra : '');
  if (t.length > 290) t = `Sources: ledger ${refs.join(', ')} (full citations in the appendix and manifest)` + (extra ? '. ' + extra : '');
  return t;
}

// Feature slide: text column with icon rows on the left, framed screenshots on the right.
async function featureSlide(D, L, ic, o) {
  const s = D.slide('light', { title: o.title, refs: o.refs, topics: ['features'].concat(o.topics || []), criteria: o.criteria || ['Features'], notes: o.notes });
  eyebrow(s, o.eb); headline(s, o.hl, { h: 80, size: o.hsize || 34 });
  const colW = o.textW || 470;
  for (let i = 0; i < o.items.length; i++) {
    const [icn, t, b] = o.items[i]; const y = 172 + i * (o.rowH || 66);
    imageData(s, await ic.lucide(icn, C.deepBrass), { x: 64, y: y + 1, w: 18, h: 18 });
    text(s, t, { x: 92, y, w: colW - 28, h: 20, size: 13.5, bold: true });
    text(s, b, { x: 92, y: y + 21, w: colW - 28, h: (o.rowH || 66) - 24, size: 11.5, color: C.smoke, lh: 1.3 });
  }
  let tx = 64; for (const [k, label] of o.tags || []) tx += tag(s, k, { x: tx, y: 460, label }) + 8;
  // screenshots
  const shots = o.shots || []; const areaX = o.areaX || 560; const areaW = 896 - areaX; const top = 164; const maxH = 268;
  const ratios = shots.map((sh) => sh.r);
  let h = maxH; let totalW = ratios.reduce((a, r) => a + h * r, 0) + (shots.length - 1) * 14;
  if (totalW > areaW) { h = (areaW - (shots.length - 1) * 14) / ratios.reduce((a, r) => a + r, 0); totalW = areaW; }
  let x = 896 - totalW;
  for (const sh of shots) {
    const w = h * sh.r;
    image(s, sh.f, { x, y: top, w, h, frame: true, alt: sh.alt, credit: { source: sh.f, license: 'Own asset (team)', credit: sh.credit } });
    x += w + 14;
  }
  const capW = Math.max(totalW, 236);
  if (o.caption) text(s, o.caption, { x: 896 - capW, y: top + h + 6, w: capW, h: 44, size: 9.5, color: C.smoke, lh: 1.2 });
  footer(s, src(L, o.refs, o.extra));
  return s;
}
const APP = (f) => ({ f: `docs/play-store/screenshots/${f}.png`, r: 0.5, alt: `Android app screen ${f}`, credit: 'Nagorik Shathi team, Android v1.0.3 profile build, sample data' });
const WEB = (f, r) => ({ f: `[Misc]/screenshots/${f}`, r, alt: `Web prototype screen ${f}`, credit: 'Nagorik Sathi web prototype, 3 Sep 2026, sample data' });

function arch(D, L, o) {
  const s = D.slide('light', { title: o.title, refs: o.refs, topics: o.topics || ['architecture'], criteria: o.criteria || ['Quality'], icon: o.icon, notes: o.notes });
  eyebrow(s, o.eb); headline(s, o.hl, { size: 28, h: 40 });
  mermaid(s, o.m, { y: 128, h: 358 });
  footer(s, src(L, o.refs, o.extra));
  return s;
}

module.exports = async function build(D, L, ic, ctx) {
  // dynamic ledger entry for inventory counts
  L.F00 = { id: 'F00', claim: `Feature inventory of ${INVENTORY.length} items: ${counts.LIVE} live, ${counts.PARTIAL} partial (including built but not launched), ${counts.PLANNED} planned`, figures: [String(INVENTORY.length), String(counts.LIVE), String(counts.PARTIAL), String(counts.PLANNED)], source: 'Compiled for this deck from docs/play-store/listing.md, docs/architecture/01-existing-architecture.md, ONBOARDING-REPORT.md §4 and src/ (inventory table on the following slides)', paths: ['docs/play-store/listing.md', 'docs/architecture/01-existing-architecture.md', 'ONBOARDING-REPORT.md'], status: 'derived', cite: 'Feature inventory compiled for this deck (next two slides)' };
  const T = (s, refs, extra) => footer(s, src(L, refs, extra));

  D.addSection('Features');
  // ---------------------------------------------------------------- 25 Inventory summary
  let s = D.slide('dark', { title: 'Feature inventory summary', refs: ['F00', 'A01', 'A04'], topics: ['features'], criteria: ['Features'], notes: 'Status definitions: LIVE = in the shipped Android app or web service per the Play listing and the 30 Nov architecture review (we could not inspect the app repository); PARTIAL = works with limits, or built but not launched; PLANNED = not built.' });
  eyebrow(s, 'Feature inventory'); headline(s, [`${INVENTORY.length} features, labelled by status.`, { hl: ' Some are built but not launched yet.' }], { h: 100 });
  kpi(s, { x: 64, y: 254, value: String(counts.LIVE), label: 'live', note: 'In the Android app or web service today' });
  kpi(s, { x: 353, y: 254, value: String(counts.PARTIAL), label: 'partial', note: 'Works with limits, or built and held back' });
  kpi(s, { x: 643, y: 254, value: String(counts.PLANNED), label: 'planned', note: 'Not built yet', w: 253 });
  const tot = INVENTORY.length; let bx = 64;
  [['LIVE', C.brass], ['PARTIAL', C.pewter], ['PLANNED', C.slate]].forEach(([k, c]) => { const w = 832 * counts[k] / tot; rect(s, { x: bx, y: 418, w: w - 2, h: 22, fill: c, name: 'bar_' + k }); bx += w; });
  text(s, 'Share of the inventory by status', { x: 64, y: 446, w: 400, h: 16, size: 10.5, color: C.ivoryMuted });
  T(s, ['F00', 'A01']);

  // ---------------------------------------------------------------- 26-27 Inventory tables
  const half = Math.ceil(INVENTORY.length / 2);
  const invParts = [INVENTORY.slice(0, half), INVENTORY.slice(half)];
  for (let k = 0; k < 2; k++) {
    const rows = invParts[k];
    s = D.slide('light', { option: 'A', title: `Feature inventory ${k + 1} of 2`, refs: ['F00', 'A01', 'A04', 'P03', 'A14', 'P14', 'P15'], topics: ['features'], criteria: ['Features'] });
    eyebrow(s, k === 0 ? 'Feature inventory · live and partial' : 'Feature inventory · partial and planned'); headline(s, k === 0 ? 'What the citizen and staff can use today' : 'What is partial, held back or planned', { size: 30, h: 50 });
    const statusLabel = { LIVE: 'Live', PARTIAL: 'Partial', PLANNED: 'Planned' };
    grid(s, [['Feature', 'Status', 'Where', 'Evidence']].concat(rows.map((r) => [r[0], { text: statusLabel[r[1]], bold: true, color: r[1] === 'LIVE' ? C.dark : C.deepBrass, fill: r[1] === 'LIVE' ? 'E6E1D6' : undefined }, r[2], r[3]])),
      { y: 136, colW: [300, 70, 92, 370], size: 9.5, headSize: 9.5, rowH: 23 });
    T(s, ['F00', 'A01', 'A14']);
    if (k === 0) await ALT.inventoryLive(D, L, ic, ctx, 'Feature inventory 1 of 2', ['F00', 'A01', 'A04', 'P03', 'A14', 'P14', 'P15']);
    else await ALT.inventoryRest(D, L, ic, ctx, 'Feature inventory 2 of 2', ['F00', 'A01', 'A04', 'P03', 'A14', 'P14', 'P15']);
  }

  // ---------------------------------------------------------------- 28 Assistant
  await featureSlide(D, L, ic, {
    title: 'Ask in your own words', refs: ['P09', 'A01', 'P20'], eb: 'Feature · Assistant', hl: 'Ask in your own words, in Bangla',
    items: [['LuMessageSquare', 'Start from a life event', '"My husband died", "I lost my job", "our house flooded". The citizen does not need to know which ministry runs what.'],
      ['LuLanguages', 'Bangla, English and Banglish', 'Understands mixed spelling and Bangla numerals; code reads every number and place name.'],
      ['LuMic', 'Speak instead of type', 'Microphone on every screen; read-aloud of the answer when a speech provider is set.'],
      ['LuListChecks', 'One question at a time', 'If one missing fact would settle the answer, it asks for that fact.']],
    tags: [['LIVE', 'LIVE · APP AND WEB'], ['DOCS', 'APP CODE NOT INSPECTED']], shots: [APP('4-assistant'), WEB('03-chat-bn-response.jpg', 824 / 1830)],
    caption: 'Left: Android app v1.0.3. Right: web prototype, 3 Sep 2026; its caution line wrongly says "verified sample" (logged defect).',
  });

  // ---------------------------------------------------------------- 29 Confirmation
  await featureSlide(D, L, ic, {
    title: 'Confirm what was understood', refs: ['P08', 'P09', 'P22'], eb: 'Feature · Fact confirmation', hl: 'The citizen confirms each fact with one tap',
    items: [['LuCircleCheck', 'Shown back, fact by fact', 'Each fact the system took from the message is listed with what the citizen said.'],
      ['LuCircleHelp', 'Uncertain facts get a question', 'Facts between 0.50 and 0.90 confidence wait for a tap. Below 0.50 they are not facts.'],
      ['LuLock', 'Chat never edits the profile', 'Facts from chat live in a per-conversation ledger. The saved profile changes only when the citizen edits it.'],
      ['LuShuffle', 'Contradictions become questions', 'If chat and profile disagree, the fact becomes "unknown" and the assistant asks.']],
    tags: [['VERIFIED', 'VERIFIED IN CODE']], shots: [WEB('04-opportunity-eligibility-trace.jpg', 824 / 1830)], areaX: 640,
    caption: 'Web prototype, 3 Sep 2026, sample data: each condition with "You provided".',
  });

  // ---------------------------------------------------------------- 30 Eligibility
  s = await featureSlide(D, L, ic, {
    title: 'Eligibility with reasons', refs: ['P04', 'P05', 'A11', 'P20'], eb: 'Feature · Eligibility', hl: 'Four outcomes, each with its reasons',
    items: [['LuBadgeCheck', 'You may be eligible', 'Every hard rule is met by known facts.'], ['LuBadgeInfo', 'You may be eligible, with a note', 'Hard rules met, a preference is not.'], ['LuCircleHelp', 'More information needed', 'A required fact is missing, or the programme has no approved rules yet.'], ['LuBadgeX', 'You do not appear eligible', 'At least one hard rule fails; the reason is shown.']],
    rowH: 62, tags: [['VERIFIED', 'VERIFIED IN CODE'], ['SAMPLE', 'SCREEN: SAMPLE DATA']], shots: [APP('3-programme-page')], areaX: 640,
    caption: 'Android app: widow allowance, conditions listed, "awaiting government verification" banner.', extra: 'Every result says the responsible office makes the final decision',
  });

  // ---------------------------------------------------------------- 31 Catalogue
  await featureSlide(D, L, ic, {
    title: 'Programme catalogue', refs: ['A04', 'P03', 'P20', 'S06'], eb: 'Feature · Catalogue', hl: 'Programmes from ten official sources',
    items: [['LuLibrary', '59 services live, 0 verified', 'Reported by the team\'s status note (30 Nov 2026). Unverified entries carry a warning and a capped confidence.'],
      ['LuLayers', '11 categories, 15 life events', 'Allowances, education, health, farming, training, legal aid and more (repository seed of 42 programmes).'],
      ['LuLink', 'Official sources listed', 'dss, dwa, dghs, dyd, nlaso, pmeat, wewb, pkb, upension and socialprotection .gov.bd, as named in the store listing.'],
      ['LuMapPin', 'District filter and deadlines', 'Programmes outside the citizen\'s district or past their deadline drop out before ranking.']],
    tags: [['REPORTED', 'COUNT REPORTED · NOT CHECKED']], shots: [APP('2-programmes')], areaX: 640,
    caption: 'Android app: "সব · 59" (all 59 programmes).', extra: 'Government runs 95 social security programmes; coverage of them is partial',
  });

  // ---------------------------------------------------------------- 32 Documents and plans
  await featureSlide(D, L, ic, {
    title: 'Documents, plans and tracking', refs: ['P15'], eb: 'Feature · Act', hl: 'From "I may qualify" to "what I do next"',
    items: [['LuFileText', 'Document checklist', 'The papers each programme asks for, and where to get them.'], ['LuClipboardList', 'Action plan from real steps', 'Built from the programme\'s own application steps, not generated by a model.'],
      ['LuBookmark', 'Track the application', 'An 8-status tracker for each saved programme, with history.'], ['LuBell', 'Reminders before deadlines', '7 notification types in the product. SMS needs a provider (not configured).']],
    tags: [['PARTIAL', 'APP: SAVE AND STEPS LIVE · TIMELINE WEB ONLY']], shots: [WEB('05-opportunity-documents.jpg', 824 / 1830), WEB('06-saved-programmes.jpg', 824 / 1978)],
    caption: 'Web prototype, 3 Sep 2026, sample data.',
  });

  // ---------------------------------------------------------------- 33 Nearby
  await featureSlide(D, L, ic, {
    title: 'Nearby services', refs: ['P03', 'P22'], eb: 'Feature · Nearby', hl: 'The nearest office, sorted by distance',
    items: [['LuMap', 'A light map for slow networks', 'Map tiles come through the app server; no heavy map SDK.'], ['LuBuilding2', 'Offices, hospitals, police, courts, banks', 'Real places from OpenStreetMap, badged separately from the 327 sample locations.'],
      ['LuNavigation', 'Sorted by distance', 'From the citizen\'s location, if they allow it, or their district.'], ['LuWifiOff', 'Works if OpenStreetMap is down', 'Falls back to the sample corpus and says so.']],
    tags: [['PARTIAL', 'PARTIAL · WEB']], shots: [WEB('07-nearby-services-map.jpg', 824 / 1830)], areaX: 640, caption: 'Web prototype, 3 Sep 2026.',
  });

  // ---------------------------------------------------------------- 34 Voice
  await featureSlide(D, L, ic, {
    title: 'Voice', refs: ['P14', 'A14', 'A16'], eb: 'Feature · Voice', hl: 'Speak in Bangla; hear the answer',
    items: [['LuMic', 'Speech to text on the server', 'Older phones can use it. Needs a configured provider (ElevenLabs or OpenAI-compatible).'], ['LuVolume2', 'Read-aloud', 'Answers and screens can be read out for people who cannot read them.'],
      ['LuCommand', 'Voice commands without AI', 'Bangla and Banglish navigation commands, checked offline: 33 of 33 recognised.'], ['LuShieldAlert', 'Privacy trade-off, stated', 'The speech provider receives the original audio. Typing remains available.']],
    tags: [['PARTIAL', 'PARTIAL · NEEDS PROVIDER'], ['RUN', 'COMMANDS: VERIFIED BY RUN']], shots: [APP('1-home')], areaX: 640, caption: 'Android app home: microphone at the top and centre.',
  });

  // ---------------------------------------------------------------- 35 Accessibility
  s = D.slide('light', { title: 'Accessibility', refs: ['P16', 'P15'], topics: ['features'], criteria: ['Features', 'Proof/Market'] });
  eyebrow(s, 'Feature · Designed for the hardest user'); headline(s, 'Built for cheap phones, bright sun and low literacy', { size: 32 });
  const ac = [['LuType', '17 sp base text', 'Larger than typical app body text; Bangla type rules applied.'], ['LuPointer', '48 to 64 dp touch targets', 'Big buttons for unsteady hands and cracked screens.'], ['LuSun', 'Sunlight theme', '3 themes, including a high-contrast mode for outdoors.'], ['LuTag', 'Labels always visible', 'Icon plus word for every status; no hidden menus.']];
  for (let i = 0; i < ac.length; i++) {
    const [icn, t, b] = ac[i]; const x = 64 + (i % 2) * 260; const y = 178 + Math.floor(i / 2) * 120;
    imageData(s, await ic.lucide(icn, C.deepBrass), { x, y, w: 22, h: 22 });
    text(s, t, { x, y: y + 30, w: 230, h: 20, size: 14, bold: true });
    text(s, b, { x, y: y + 52, w: 230, h: 50, size: 11.5, color: C.smoke, lh: 1.3 });
  }
  // touch target scale diagram (proportional: 1 dp = 1.6 pt)
  text(s, 'Touch targets to scale', { x: 600, y: 176, w: 296, h: 16, size: 10.5, bold: true, color: C.deepBrass });
  [[48, 'Minimum, 48 dp'], [64, 'Primary actions, 64 dp']].forEach(([dp, l], i) => {
    const sz = dp * 1.6; const x = 600 + i * 120;
    rect(s, { x, y: 200, w: sz, h: sz, fill: i ? C.deepBrass : C.dark, name: 'target_' + dp });
    text(s, l, { x, y: 200 + sz + 6, w: 110, h: 30, size: 10, color: C.smoke });
  });
  tag(s, 'DOCS', { x: 600, y: 360, label: 'DESIGN SYSTEM DOC · CONTRAST TESTED IN CODE' });
  text(s, 'Accessibility has automated contrast checks in the test suite. It has not been tested with low-literacy users.', { x: 600, y: 384, w: 296, h: 60, size: 11, color: C.smoke, lh: 1.3 });
  T(s, ['P16', 'P15']);

  // ---------------------------------------------------------------- 36 Sign-in and data rights
  await featureSlide(D, L, ic, {
    title: 'Sign-in and data rights', refs: ['P17', 'P20', 'P11'], eb: 'Feature · Account', hl: 'Simple sign-in; the citizen can leave',
    items: [['LuSmartphone', 'Phone, Google or email', 'Phone: one-time code then a 4 to 6 digit PIN. Google and Firebase email sign-in in the app.'], ['LuKeyRound', 'Protected sessions', 'PINs hashed with scrypt; 5 wrong tries lock for 10 minutes; rotating refresh tokens.'],
      ['LuDownload', 'Export or delete your data', 'In the app and on the web. Deletion page linked from the store listing.'], ['LuEyeOff', 'Health data only with consent', 'Optional, encrypted field by field (AES-256-GCM).']],
    tags: [['DOCS', 'DOCS · ARCHITECTURE REVIEW']], shots: [APP('5-sign-in')], areaX: 640, caption: 'Android app sign-in: Google, or phone/email with PIN.',
  });

  // ---------------------------------------------------------------- 37 Verification workflow
  s = D.slide('light', { title: 'Verification and trust states', refs: ['P05', 'P19', 'A12', 'A04'], topics: ['features', 'architecture'], criteria: ['Quality', 'Uniqueness'] });
  eyebrow(s, 'Feature · Trust'); headline(s, ['Unverified content cannot look certain', { hl: '' }], { size: 32, h: 50 });
  text(s, 'Each programme has a trust state. The state caps the confidence shown to the citizen, whatever the match score. Only an administrator can mark a record verified, in a separate step from editing it, and the system records who and when.', { x: 64, y: 134, w: 400, h: 100, size: 12.5, color: C.smoke, lh: 1.4 });
  chart(s, 'bar', [{ name: 'Confidence ceiling', labels: ['Verified', 'Pending review', 'Unverified sample', 'Outdated', 'Disputed'], values: [100, 75, 65, 45, 25] }],
    { x: 64, y: 236, w: 400, h: 230, barDir: 'bar', fmt: '0', max: 100, valTitle: 'Maximum confidence shown, out of 100', catSize: 10.5 });
  image(s, '[Misc]/screenshots/18-admin-programme-verification.jpg', { x: 496, y: 134, w: 400, h: 269, frame: true, alt: 'Admin programme verification screen', credit: { source: '[Misc]/screenshots/18-admin-programme-verification.jpg', license: 'Own asset (team)', credit: 'Web prototype, 3 Sep 2026, sample data' } });
  text(s, 'Example desk check: Old Age Allowance recorded at Tk 700 (FY2026-27 news, up from 600) and left "pending review" until checked against the official circular.', { x: 496, y: 410, w: 400, h: 60, size: 10.5, color: C.smoke, lh: 1.3 });
  T(s, ['P05', 'P19', 'A04']);

  arch(D, L, { title: 'Government data discovery', refs: ['A06', 'A12'], topics: ['features', 'architecture'], criteria: ['Features', 'Quality'], icon: 'LuScanSearch', eb: 'Feature · keeping content current', hl: 'Staff approve every scraped programme', m: 'discovery', notes: 'Today: dss.gov.bd is the only automated source and staff start the job. On PayNext the scraper runs as an isolated job in the MZ with no database access.' });

  // ---------------------------------------------------------------- 39 Civic layer (A4 product sheet)
  s = D.slide('light', { title: 'Civic accountability layer', refs: ['P18', 'P13', 'A08', 'P22'], topics: ['features'], criteria: ['Features', 'Uniqueness'], notes: 'Built in Aug 2026 (phases 0-5). The internal review recommends keeping civic, identity and payment features hidden until partners, legal review and security fixes are in place.' });
  rect(s, { x: 0, y: 0, w: 380, h: 540, fill: C.dark, name: 'sidebar' });
  text(s, 'MODULE 02', { x: 64, y: 64, w: 290, h: 16, size: 11, bold: true, spacing: 1.6, color: C.brass });
  text(s, 'Civic layer', { x: 64, y: 84, w: 300, h: 52, size: 36, bold: true, color: C.ivory });
  text(s, 'Union budgets residents can see and question, with records that show if anyone edits them later.', { x: 64, y: 142, w: 290, h: 76, size: 13, color: C.ivoryMuted, lh: 1.35 });
  text(s, 'WHO USES IT', { x: 64, y: 300, w: 290, h: 16, size: 11, bold: true, spacing: 1.6, color: C.brass });
  text(s, 'Union Parishads, upazila officers, donors and the public', { x: 64, y: 320, w: 290, h: 40, size: 13, color: C.ivory });
  text(s, 'STATUS', { x: 64, y: 382, w: 290, h: 16, size: 11, bold: true, spacing: 1.6, color: C.brass });
  text(s, 'Built, not launched', { x: 64, y: 400, w: 300, h: 76, size: 28, bold: true, color: C.ivory, lh: 1.05 });
  text(s, 'Main features', { x: 428, y: 62, w: 400, h: 36, size: 23, bold: true });
  const cf = [['LuTriangleAlert', 'Issue reporting', 'Photo and location; moderated; tracked to completion.'], ['LuFlag', 'Budget flags', 'Escalates when 2+ residents and 50% of verified residents flag.'], ['LuUsers', 'Beneficiaries', 'Enrolment, entitlements and payments in one record.'], ['LuLink2', 'Tamper-evident ledger', 'Two SHA-256 hash chains, auditable offline.'], ['LuChartColumn', 'Leader and officer views', 'Union to upazila roll-up; 5 rule-based anomaly checks.'], ['LuEye', 'Public page, no login', 'Budget totals without personal data.']];
  for (let i = 0; i < cf.length; i++) {
    const [icn, t, b] = cf[i]; const x = [428, 676][i % 2]; const y = [118, 198, 278][Math.floor(i / 2)];
    imageData(s, await ic.lucide(icn, C.deepBrass), { x, y: y + 1, w: 16, h: 16 });
    text(s, t, { x: x + 24, y, w: 200, h: 18, size: 14, bold: true });
    text(s, b, { x, y: y + 24, w: 212, h: 44, size: 11, color: C.smoke, lh: 1.3 });
  }
  rect(s, { x: 428, y: 375, w: 468, h: 86, fill: C.dark, name: 'inset' });
  text(s, 'WHY IT IS HELD BACK', { x: 446, y: 388, w: 430, h: 16, size: 11, bold: true, spacing: 1.6, color: C.brass });
  text(s, 'It needs union partners, legal review and security work first. Hash chains give tamper evidence; they are not a blockchain.', { x: 446, y: 408, w: 430, h: 46, size: 12.5, color: C.ivory, lh: 1.3 });
  footer(s, src(L, ['P18', 'P13', 'A08']), { x: 428, w: 400 });

  // ---------------------------------------------------------------- 40 Civic screenshots
  s = D.slide('light', { title: 'Civic layer screens', refs: ['P22', 'P13'], topics: ['features'], criteria: ['Features'] });
  eyebrow(s, 'Civic layer · web prototype, sample data'); headline(s, 'Four of the civic screens', { size: 32, h: 50 });
  const cs = [['12-leader-portal-anomalies.jpg', 1280 / 1018, 'Leader portal: rule-based alerts'], ['14-officer-escalation-queue.jpg', 1280 / 860, 'Officer escalation queue'], ['17-admin-ledger-integrity.jpg', 1280 / 860, 'Ledger integrity: chain intact'], ['19-public-transparency-page.jpg', 1280 / 1627, 'Public transparency page']];
  const pos = [[64, 136, 150], [300, 136, 150], [64, 318, 132], [660, 136, 300]];
  cs.forEach(([f, r, cap], i) => {
    const [x, y, h] = pos[i]; const ww = h * r;
    image(s, `[Misc]/screenshots/${f}`, { x, y, w: ww, h, frame: true, alt: cap, credit: { source: `[Misc]/screenshots/${f}`, license: 'Own asset (team)', credit: 'Web prototype, 3 Sep 2026, sample data' } });
    text(s, cap, { x, y: y + h + 4, w: ww, h: 16, size: 10, bold: true });
  });
  text(s, 'Every alert on these screens fired on seeded sample data in five sample unions. No union uses this module today.', { x: 300, y: 330, w: 330, h: 80, size: 12, color: C.smoke, lh: 1.35 });
  tag(s, 'SAMPLE', { x: 300, y: 414, label: 'SAMPLE DATA · NOT LAUNCHED' });
  T(s, ['P22', 'P03']);

  D.addSection('Architecture');
  arch(D, L, { title: 'System architecture', refs: ['A01', 'A02', 'A14', 'P09'], criteria: ['Quality', 'Features'], icon: 'LuNetwork', eb: 'Architecture · application', hl: 'One modular backend, a deterministic decision core', m: 'app_arch', notes: 'Logical architecture of the shipped backend (BE 649548e, per docs/architecture/01) and this repository. USSD exists as a simulator only and is not shown.' });

  // ---------------------------------------------------------------- 43 Technology stack (application + PayNext platform)
  s = D.slide('light', { title: 'Technology stack', refs: ['A01', 'A03', 'X04'], topics: ['architecture'], criteria: ['Quality'], notes: 'Logos from Simple Icons (CC0 collection), in one neutral colour. Trademarks belong to their owners; no partnership or endorsement is implied.' });
  eyebrow(s, 'Technology stack'); headline(s, 'Ordinary, well-supported parts', { size: 32, h: 46 });
  const groups = [
    ['APPLICATION', 128, [['siFlutter', 'Flutter', 'Android app'], ['siDart', 'Dart', 'App language'], ['siGoogleplay', 'Google Play', 'Distribution'], ['siNextdotjs', 'Next.js 15', 'Web, API, admin'], ['siReact', 'React 19', 'Web UI'], ['siTypescript', 'TypeScript', 'Strict backend'], ['siTailwindcss', 'Tailwind', 'Design system'],
      ['siZod', 'Zod', 'Validation'], ['siDrizzle', 'Drizzle ORM', 'Data access'], ['siTurso', 'Turso / libSQL', 'Current database'], ['siFirebase', 'Firebase Auth', 'Email sign-in'], ['siOpenstreetmap', 'OpenStreetMap', 'Maps'], ['siVitest', 'Vitest', 'Tests'], ['siVercel', 'Vercel', 'Earlier host']]],
    ['PAYNEXT PLATFORM', 310, [['siCloudflare', 'Cloudflare', 'Edge'], ['siKubernetes', 'Kubernetes', 'Runtime'], ['siDocker', 'Docker', 'Images'], ['siGitlab', 'GitLab', 'Source, CI'], ['siSonarqube', 'SonarQube', 'Quality gate'], ['siArgo', 'Argo CD', 'Delivery'], ['siMysql', 'MySQL InnoDB', 'Database'],
      ['siRedis', 'Redis', 'Cache'], ['siApachekafka', 'Kafka', 'Events'], ['siVault', 'Vault', 'Secrets'], ['siCeph', 'Ceph', 'Storage'], ['siGrafana', 'Grafana', 'Dashboards'], ['siPrometheus', 'Prometheus', 'Metrics'], ['siElasticsearch', 'Elastic', 'APM, logs']]],
  ];
  for (const [label, gy, items] of groups) {
    text(s, label, { x: 64, y: gy, w: 300, h: 14, size: 10, bold: true, spacing: 1.4, color: C.deepBrass });
    for (let i = 0; i < items.length; i++) {
      const [slug, t, b] = items[i]; const x = 64 + (i % 7) * 119; const y = gy + 20 + Math.floor(i / 7) * 80;
      const br = await ic.brand(slug, C.dark);
      imageData(s, br.data, { x, y, w: 24, h: 24, alt: br.title });
      text(s, t, { x, y: y + 30, w: 114, h: 16, size: 11, bold: true });
      text(s, b, { x, y: y + 47, w: 114, h: 14, size: 9.5, color: C.smoke });
      REG.images.push({ slide: s._num, file: `simple-icons:${slug}`, source: 'https://simpleicons.org (simple-icons npm 13.21.0)', license: 'CC0-1.0 (icon collection); trademark of its owner', credit: br.title });
    }
  }
  T(s, ['A01', 'A03', 'X04']);

  // ---------------------------------------------------------------- 44 By the numbers
  s = D.slide('light', { title: 'Two codebases by the numbers', option: 'A', refs: ['P01', 'P02', 'A02', 'E10'], topics: ['architecture', 'statistics'], criteria: ['Quality'], notes: 'The submitted competition repository and the shipped backend have diverged. Both are shown so a judge cloning either is not surprised.' });
  eyebrow(s, 'Engineering scale'); headline(s, 'The repository and the shipped backend differ', { size: 32, h: 50 });
  grid(s, [
    ['Measure', 'This repository (competition code, 1 Dec 2026 count)', 'Shipped backend BE 649548e (review, 30 Nov 2026)'],
    ['Service modules', '19', '20'], ['API route files / handlers', '60 / 86', '71 / 102'], ['Database tables', '47', '50 (saved migration creates 47)'],
    ['Pages', '40', 'Not reported'], ['TypeScript lines', 'about 48,061', 'Not reported'], ['Automated tests', '949 (945 pass, 4 fail in one file)', 'Not run in the review'],
    ['Discovery scraper and Google/email sign-in', 'Not in this repository', 'Present'],
  ], { y: 140, colW: [250, 291, 291], size: 11, rowH: 34, boldFirst: true, align: ['left', 'right', 'right'] });
  text(s, 'A self-audit on 30 Sep 2026 found 8 defects in this repository; all were fixed in commit 37cd059.', { x: 64, y: 432, w: 832, h: 20, size: 12, bold: true });
  T(s, ['P01', 'P02', 'A02', 'E10']);
  await ALT.codebases(D, L, ic, ctx, 'Two codebases by the numbers', ['P01', 'P02', 'A02', 'E10']);

  arch(D, L, { title: 'One chat turn, step by step', refs: ['P09', 'P10', 'P11'], criteria: ['Uniqueness', 'Quality'], icon: 'LuWorkflow', eb: 'Request path · runTurn', hl: 'Nine steps; models touch only two of them', m: 'runturn' });

  // ---------------------------------------------------------------- 46 Who decides what
  s = D.slide('light', { title: 'Who decides what', option: 'A', refs: ['A11', 'P04', 'P07', 'P10'], topics: ['architecture'], criteria: ['Uniqueness', 'Quality'] });
  eyebrow(s, 'AI and decision components'); headline(s, 'Only the rule engine can decide eligibility', { size: 32, h: 50 });
  grid(s, [
    ['Task', 'Method, as implemented', 'Can it decide eligibility?', 'Code'],
    ['Understand the message', 'Jev typed questions; then LLM on the same questions; then keyword patterns (held for confirmation)', 'No', 'modules/ai/decision/, candidates.ts'],
    ['Find services', 'Status, deadline and district filter, then BM25; optional embeddings with rank fusion', 'No', 'modules/knowledge/'],
    [{ text: 'Check eligibility', bold: true }, { text: 'Deterministic engine over versioned rules; unknown when a fact is missing', bold: true }, { text: 'Yes, as a preliminary result', bold: true, color: C.deepBrass }, 'modules/eligibility/engine.ts'],
    ['Rank services', 'By outcome band, then a fixed weighted score', 'No', 'modules/recommendation/ranker.ts'],
    ['Write the explanation', 'LLM from a fixed plan, or a template', 'No', 'modules/ai/render.ts'],
    ['Check the explanation', 'Numeric check plus a verifier model; any failure shows the template', 'No', 'grounding.ts, verifier.ts'],
    ['Approve a benefit', 'The responsible government office', 'Final decision', 'Outside the product'],
  ], { y: 132, colW: [170, 340, 140, 182], size: 10, rowH: 38, boldFirst: true });
  T(s, ['A11', 'P04', 'P10']);
  await ALT.whoDecides(D, L, ic, ctx, 'Who decides what', ['A11', 'P04', 'P07', 'P10']);

  arch(D, L, { title: 'Typed evidence contract', refs: ['P24', 'P08', 'E04', 'P09'], criteria: ['Uniqueness', 'Quality'], icon: 'LuBrainCircuit', eb: 'Understanding · the evidence contract', hl: 'The model answers questions about the writer', m: 'evidence_contract', extra: 'Same LLM: 79.2% precision extracting freely, 99.3% on typed questions (116 synthetic cases)', notes: 'Asking a model to extract facts freely lets it attribute a sister\'s widowhood to the writer. Typed questions with a "not stated" option lifted the same LLM from 79.2% to 99.3% precision on 116 synthetic cases.' });

  // ---------------------------------------------------------------- 48 Acceptance policy
  s = D.slide('dark', { title: 'Acceptance policy', refs: ['P08', 'E06'], topics: ['architecture', 'statistics'], criteria: ['Quality'] });
  eyebrow(s, 'Evidence policy · provisional thresholds'); headline(s, ['Accept at 0.90.', { hl: ' Below that, ask.' }], { w: 420 });
  const bandX = 64; const bandW = 360;
  [[0, 0.5, C.slate, 'Not a fact'], [0.5, 0.9, C.pewter, 'Ask to confirm'], [0.9, 1, C.brass, 'Accept']].forEach(([a, b, c, l]) => { rect(s, { x: bandX + a * bandW, y: 230, w: (b - a) * bandW - 2, h: 28, fill: c, name: 'band' }); text(s, l, { x: bandX + a * bandW + 4, y: 262, w: Math.max(80, (b - a) * bandW), h: 30, size: 11, bold: true, color: C.ivory }); });
  text(s, '0', { x: bandX, y: 212, w: 20, h: 14, size: 9, color: C.ivoryMuted, name: 'num_axis' }); text(s, '0.50', { x: bandX + 0.5 * bandW - 12, y: 212, w: 30, h: 14, size: 9, color: C.ivoryMuted }); text(s, '0.90', { x: bandX + 0.9 * bandW - 14, y: 212, w: 30, h: 14, size: 9, color: C.ivoryMuted }); text(s, '1', { x: bandX + bandW - 6, y: 212, w: 20, h: 14, size: 9, color: C.ivoryMuted, name: 'num_axis' });
  text(s, 'Why 0.90: when Jev reports 0.9 or more, it was right 99.4% of the time (163 facts). Between 0.8 and 0.9 it was right only 57.1% of the time. The thresholds are marked provisional until an independent test set exists.', { x: 64, y: 312, w: 360, h: 120, size: 12, color: C.ivoryMuted, lh: 1.4 });
  chart(s, 'bar', [{ name: 'Observed accuracy', labels: ['0.5 to 0.6', '0.6 to 0.7', '0.7 to 0.8', '0.8 to 0.9', '0.9 to 1.0'], values: [20.0, 14.3, 25.0, 57.1, 99.4] }],
    { x: 470, y: 150, w: 426, h: 320, fmt: '0.0"%"', max: 100, catTitle: 'Jev probability for an asserted fact', valTitle: 'Observed accuracy, %', colors: [C.pewter, C.pewter, C.pewter, C.pewter, C.brass], extra: { invertedColors: [C.pewter, C.pewter, C.pewter, C.pewter, C.brass] } });
  T(s, ['P08', 'E06'], 'Synthetic, single-annotator test set');

  arch(D, L, { title: 'The rule engine', refs: ['P04', 'A11', 'E02'], criteria: ['Uniqueness', 'Quality'], icon: 'LuScale', eb: 'Rule engine · eligibility-engine@2.0.0', hl: 'A missing fact gives "unknown" and a question', m: 'rule_engine', extra: '13 operators; 200 synthetic profiles, 100% agreement' });
  arch(D, L, { title: 'Retrieval and ranking', refs: ['P06', 'P07', 'E01'], criteria: ['Quality'], icon: 'LuSearch', eb: 'Search and ranking', hl: 'Find likely programmes, then rank by verdict first', m: 'retrieval' });
  arch(D, L, { title: 'Render gates', refs: ['P10', 'E07', 'P21'], criteria: ['Uniqueness', 'Quality'], icon: 'LuShieldCheck', eb: 'Output safety · fails closed', hl: 'If any check fails, the citizen gets a plain template', m: 'render_gates', extra: 'Verifier: 49 labelled pairs, 100% of contradictions caught (synthetic)' });

  // ---------------------------------------------------------------- 52 Failure modes
  s = D.slide('light', { title: 'When parts fail', option: 'A', refs: ['P21', 'P23'], topics: ['architecture'], criteria: ['Quality'] });
  eyebrow(s, 'Reliability'); headline(s, 'Every failure has a safe, labelled fallback', { size: 32, h: 50 });
  grid(s, [
    ['Failure', 'What the citizen gets'],
    ['No AI keys at all', 'Keyword understanding with every fact held for confirmation; template replies; "simulated" label'],
    ['Jev fails or times out', 'Typed LLM on the same questions, then patterns; the turn is marked degraded'],
    ['Writing model fails', 'Template reply, labelled'], ['Verifier unavailable', 'Template reply (fails closed)'],
    ['Search finds nothing', 'The model is not called; the reply says nothing matched'],
    ['OpenStreetMap down', 'Sample locations only, labelled'], ['SMS not configured', 'One-time code written to a demo outbox in development only'],
  ], { y: 132, colW: [230, 602], size: 11, rowH: 36, boldFirst: true });
  text(s, 'Known gap: the chat time limits conflict (host 30 s, pipeline 32 s, request 45 s), so the host may cut a request before the template is ready. Fix planned.', { x: 64, y: 436, w: 832, h: 34, size: 11, color: C.deepBrass, bold: true });
  T(s, ['P21', 'P23']);
  await ALT.failures(D, L, ic, ctx, 'When parts fail', ['P21', 'P23', 'X05']);

  arch(D, L, { title: 'Data model', refs: ['P01', 'A02', 'P11'], criteria: ['Quality'], icon: 'LuDatabase', eb: 'Data · core entities', hl: 'Every decision is stored with what it was based on', m: 'data_model', notes: '47 tables in this repository, 50 in the shipped backend; the diagram shows the core entities only.' });
  arch(D, L, { title: 'Where personal data goes', refs: ['P11', 'P12', 'A16', 'X07'], topics: ['architecture', 'zoning'], criteria: ['Quality'], icon: 'LuEyeOff', eb: 'Privacy · data flows on PayNext', hl: 'What personal data leaves the MZ', m: 'data_flows', extra: 'Redacted does not mean anonymous; provider data location needs legal review' });
  arch(D, L, { title: 'Tamper-evident records', refs: ['P13'], criteria: ['Quality', 'Uniqueness'], icon: 'LuLink', eb: 'Integrity · hash chains', hl: 'Later edits to the record can be detected', m: 'hash_chain', extra: 'Local run: both chains intact (8 and 5 rows). Tamper evidence, not a blockchain' });
};
module.exports.INVENTORY = INVENTORY;
