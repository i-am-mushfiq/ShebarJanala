'use strict';
// Option B (visual) alternatives for table slides. Each takes the same title and ledger refs as its Option A.
const path = require('path');
const lib = require('./lib');
const { C, text, eyebrow, headline, footer, rect, image, imageData, cards, mermaid, ph, kpi, FONT_XB, REG } = lib;
const PHOTOS = path.join(lib.ASSETS, 'photos');
const credit = (f) => require(path.join(PHOTOS, 'credits.json')).find((c) => c.file === f);

function src(L, refs, extra) {
  const cites = [...new Set(refs.map((r) => L[r].cite))];
  let t = 'Sources: ' + cites.join('; ') + (extra ? '. ' + extra : '');
  if (t.length > 290) t = `Sources: ledger ${refs.join(', ')} (full citations in the appendix and manifest)` + (extra ? '. ' + extra : '');
  return t;
}
function B(D, kind, title, refs, o = {}) {
  return D.slide(kind, { title, refs, option: 'B', pair: title, topics: o.topics || [], criteria: o.criteria || [], icon: o.icon, notes: o.notes });
}
function mermaidAlt(D, L, title, refs, eb, hl, m, o = {}) {
  const s = B(D, 'light', title, refs, o);
  eyebrow(s, eb); headline(s, hl, { size: 28, h: 40 });
  mermaid(s, m, { y: 128, h: 356 });
  footer(s, src(L, refs, o.extra));
  return s;
}
function photo(s, file, box, alt) {
  const c = credit(file);
  image(s, path.join(PHOTOS, file), { ...box, cover: true, alt, credit: { source: c.page, license: c.license, credit: c.artist } });
  text(s, `Photo: ${c.artist.split(',')[0]}, ${c.license}`, { x: box.x + 4, y: box.y + box.h - 24, w: box.w - 8, h: 22, size: 7, color: 'FFFFFF', name: 'credit', valign: 'bottom' });
}

const A = {};
A.entry = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuIdCard' });
  eyebrow(s, 'Entry details'); headline(s, 'Who is entering, and in which category', { size: 32, h: 46 });
  await cards(s, ic, [
    { icon: 'LuSmartphone', title: 'Nagorik Shathi', body: 'নাগরিক সাথী. Android app and web service. Earlier names: Shebar Janala, AccessAI.' },
    { icon: 'LuTrophy', title: 'Category', body: ph(s, 'DATA', 'HC-PSG or HC-IC as nominated') },
    { icon: 'LuFlag', title: 'Economy', body: `Bangladesh. ${ph(s, 'DATA', 'nominating body and economy coordinator')}` },
  ], { y: 132, h: 168 });
  await cards(s, ic, [
    { icon: 'LuUsers', title: 'Team', body: `ImpactFuse Coalition. ${ph(s, 'DATA', 'members and roles')}` },
    { icon: 'LuServer', title: 'Hosting', body: 'PayNext DC and DR: PCI DSS compliant payment infrastructure.' },
    { icon: 'LuAward', title: 'Previous APICTA', body: 'APICTA 2025, Kaohsiung: nominee, as Shebar Janala.' },
  ], { y: 314, h: 168 });
  footer(s, src(L, refs));
};
A.criteria = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuTrophy' });
  ctx.xrefSlides = (ctx.xrefSlides || []).concat([s._num]);
  eyebrow(s, 'APICTA judging criteria'); headline(s, 'Four criteria, and where each is answered', { size: 32, h: 46 });
  const rng = ctx.rng;
  await cards(s, ic, [
    { icon: 'LuSparkles', value: '25%', title: 'Uniqueness', body: `Technology and innovation 60, trend setting 40.\nSlides ${rng('Uniqueness')}` },
    { icon: 'LuTarget', value: '30%', title: 'Proof of Concept / Market Potential', body: `PSG: reach, transparency, quality of life. IC: market share 60, business model 40.\nSlides ${rng('Proof/Market')}` },
    { icon: 'LuLayoutGrid', value: '25%', title: 'Functionalities and Features', body: `User requirements 50, compatibility and interoperability 50.\nSlides ${rng('Features')}` },
    { icon: 'LuShieldCheck', value: '20%', title: 'Quality', body: `Content and standard 60, stability and reliability 40.\nSlides ${rng('Quality')}` },
  ], { y: 132, h: 330, th: 44, bsize: 10.5 });
  footer(s, src(L, refs));
};
A.allowances = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuScale', topics: ['social', 'statistics'] });
  eyebrow(s, 'Lifecycle allowances · FY2025-26'); headline(s, 'Two allowances, four facts that decide them', { size: 30, h: 46 });
  const cols = [
    { x: 64, file: 'Elderly_Man_in_Street_Sylhet_Bangladesh_.jpg', name: 'Old Age Allowance', people: '61 lakh', budget: 'Tk 4,791.31 cr', rules: [['LuCalendar', 'Men 65+, women 62+'], ['LuWallet', 'Yearly income below Tk 10,000'], ['LuHouse', 'Landless and vulnerable first']] },
    { x: 488, file: 'The_koch_lady.jpg', name: 'Allowance for Widow and Deserted Women', people: '29 lakh', budget: 'Tk 2,277.83 cr', rules: [['LuHeartCrack', 'Widowed or husband-deserted'], ['LuWallet', 'Yearly income below Tk 12,000'], ['LuHouse', 'Homeless and landless first']] },
  ];
  for (const c of cols) {
    rect(s, { x: c.x, y: 128, w: 408, h: 350, fill: 'ECE8DF', name: 'card' });
    photo(s, c.file, { x: c.x, y: 128, w: 150, h: 350 }, c.name);
    text(s, c.name, { x: c.x + 166, y: 140, w: 230, h: 40, size: 14, bold: true, lh: 1.15 });
    text(s, 'Tk 650', { x: c.x + 166, y: 184, w: 116, h: 36, size: 24, font: FONT_XB, color: C.deepBrass });
    text(s, 'a month', { x: c.x + 290, y: 196, w: 100, h: 16, size: 10.5, color: C.smoke });
    text(s, `${c.people} people · ${c.budget}`, { x: c.x + 166, y: 222, w: 236, h: 18, size: 11, bold: true });
    for (let i = 0; i < c.rules.length; i++) {
      imageData(s, await ic.lucide(c.rules[i][0], C.deepBrass), { x: c.x + 166, y: 260 + i * 52, w: 18, h: 18 });
      text(s, c.rules[i][1], { x: c.x + 192, y: 258 + i * 52, w: 206, h: 40, size: 11.5, lh: 1.25 });
    }
  }
  text(s, 'Together: 90 lakh people. Nagorik Shathi asks for exactly these facts, and says "unknown" when one is missing.', { x: 64, y: 482, w: 832, h: 14, size: 10.5, bold: true });
  footer(s, src(L, refs), { y: 500, h: 16 });
};
A.channels = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuSignpost', criteria: ['Uniqueness'] });
  eyebrow(s, 'Existing channels'); headline(s, 'Where each channel falls short', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuGlobe', title: 'Portals: myGov, ministries', body: 'Good at: authoritative pages and online applications.\n\nStops: you must already know the service name.\n\nWe add: start from a life event, across ministries and NGOs.' },
    { icon: 'LuHeadset', title: 'Assisted: 333 and 9,500+ Digital Centres', body: 'Good at: a human helps, down to union level.\n\nStops: answers depend on each operator\'s memory.\n\nWe add: the same explanation for the same situation.' },
    { icon: 'LuBot', title: 'General AI chatbots', body: 'Good at: everyday language and follow-up questions.\n\nStops: can invent an income limit or amount.\n\nWe add: rules decide; the model only explains.' },
  ], { y: 132, h: 340, bsize: 11.5 });
  footer(s, src(L, refs));
};
A.comparable = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuGitCompare', criteria: ['Uniqueness'] });
  eyebrow(s, 'Comparable efforts'); headline(s, 'Others close parts of the gap', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuClipboardList', title: 'Haqdarshak (India)', body: 'Field workers screen people for welfare schemes with an offline app.\n\nIn Bangladesh: plans listed, launch not confirmed.' },
    { icon: 'LuCreditCard', title: 'Family Card (Bangladesh)', body: 'One card bringing allowances and subsidised goods together, starting from an existing beneficiary record.\n\nLaunched March 2026.' },
    { icon: 'LuMessageSquare', title: 'Nagorik Shathi', body: 'Starts from what the citizen says happened, applies each programme\'s rules, and explains the result in Bangla.' },
  ], { y: 132, h: 330, bsize: 11.5 });
  footer(s, src(L, refs));
};
A.beforeAfter = (D, L, ic, ctx, title, refs) => mermaidAlt(D, L, title, refs, 'Intended change', 'The same need, two journeys', 'alt_before_after', { icon: 'LuArrowRightLeft', criteria: ['Proof/Market'] });
A.success = (D, L, ic, ctx, title, refs) => mermaidAlt(D, L, title, refs, 'Success measures · proposed', 'Six outcomes we will measure', 'alt_success_mindmap', { icon: 'LuGauge', criteria: ['Proof/Market'] });
A.inventoryLive = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuLayoutGrid', topics: ['features'], criteria: ['Features'] });
  eyebrow(s, 'Feature inventory · live'); headline(s, 'Ten things a citizen or staff member can use today', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuLibrary', title: 'Programme catalogue', body: 'Search and filters' }, { icon: 'LuMessageSquare', title: 'Assistant', body: 'Type or speak' },
    { icon: 'LuCircleCheck', title: 'Fact confirmation', body: 'One tap per fact' }, { icon: 'LuScale', title: 'Eligibility', body: 'Four outcomes, reasons' },
    { icon: 'LuFileText', title: 'Documents', body: 'Papers and office' },
  ], { y: 128, h: 170, th: 40 });
  await cards(s, ic, [
    { icon: 'LuBookmark', title: 'Save and track', body: 'Application steps' }, { icon: 'LuKeyRound', title: 'Sign-in', body: 'Phone, Google, email' },
    { icon: 'LuLanguages', title: 'Bangla and English', body: 'Larger text sizes' }, { icon: 'LuTrash2', title: 'Data rights', body: 'Privacy, deletion' },
    { icon: 'LuShieldCheck', title: 'Admin', body: 'Rules, verify, AI logs' },
  ], { y: 310, h: 170, th: 40 });
  footer(s, src(L, refs));
};
A.inventoryRest = (D, L, ic, ctx, title, refs) => mermaidAlt(D, L, title, refs, 'Feature inventory · partial and planned', 'What is partial, and what comes next', 'alt_inventory_mindmap', { icon: 'LuListChecks', topics: ['features'], criteria: ['Features'] });
A.codebases = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuCode', criteria: ['Quality'] });
  eyebrow(s, 'Engineering scale'); headline(s, 'The repository and the shipped backend', { size: 30, h: 46 });
  text(s, 'THIS REPOSITORY', { x: 64, y: 126, w: 400, h: 14, size: 10, bold: true, spacing: 1.4, color: C.deepBrass });
  await cards(s, ic, [
    { icon: 'LuBoxes', value: '19', title: 'service modules' }, { icon: 'LuRoute', value: '60 / 86', title: 'route files / handlers' },
    { icon: 'LuDatabase', value: '47', title: 'database tables' }, { icon: 'LuFlaskConical', value: '949', title: 'automated tests (945 pass)' },
  ], { y: 144, h: 150, th: 40 });
  text(s, 'SHIPPED BACKEND (BE 649548e)', { x: 64, y: 306, w: 400, h: 14, size: 10, bold: true, spacing: 1.4, color: C.deepBrass });
  await cards(s, ic, [
    { icon: 'LuBoxes', value: '20', title: 'service modules' }, { icon: 'LuRoute', value: '71 / 102', title: 'route files / handlers' },
    { icon: 'LuDatabase', value: '50', title: 'database tables' }, { icon: 'LuScanSearch', value: 'Yes', title: 'scraper, Google and email sign-in' },
  ], { y: 324, h: 150, th: 40 });
  footer(s, src(L, refs));
};
A.whoDecides = (D, L, ic, ctx, title, refs) => mermaidAlt(D, L, title, refs, 'AI and decision components', 'AI understands and explains; rules decide', 'alt_who_decides', { icon: 'LuGavel', criteria: ['Uniqueness', 'Quality'] });
A.failures = (D, L, ic, ctx, title, refs) => mermaidAlt(D, L, title, refs, 'Reliability', 'Every failure has a safe, labelled fallback', 'alt_failures', { icon: 'LuLifeBuoy', criteria: ['Quality'] });
A.assets = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuServer', topics: ['zoning', 'architecture'], criteria: ['Quality'] });
  eyebrow(s, 'PayNext infrastructure'); headline(s, 'Two fully redundant sites, enterprise hardware', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuNetwork', value: '9', title: 'core switches', body: 'Catalyst 9300, Nexus 93180YC' }, { icon: 'LuRouter', value: '12', title: 'routers', body: 'Cisco C8200-1N-4T' },
    { icon: 'LuShieldCheck', value: '6', title: 'firewalls', body: 'Cisco 3105 NGFW, Palo Alto PA-1410' }, { icon: 'LuServer', value: '8', title: 'servers', body: 'Cisco UCS C240 M7' },
  ], { y: 128, h: 170, th: 22, vsize: 26 });
  await cards(s, ic, [
    { icon: 'LuCable', value: '47+', title: 'high-speed links', body: '10G SFP, 40G copper, 25G' }, { icon: 'LuMonitorCog', value: '3', title: 'management switches', body: 'Cisco C1300' },
    { icon: 'LuPlug', value: '48+', title: 'physical cables', body: 'Backbone power, Cat6' }, { icon: 'LuBuilding2', value: '2', title: 'sites', body: 'DC and DR' },
  ], { y: 310, h: 170, th: 22, vsize: 26 });
  footer(s, src(L, refs));
};
A.zones = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuLayers', topics: ['zoning'], criteria: ['Quality'] });
  eyebrow(s, 'Security zoning on PayNext'); headline(s, 'Five layers between a citizen and the data', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuCloud', title: 'Edge', body: 'Cloudflare and Palo Alto perimeter firewalls. Internet traffic stops here unless allowed.' },
    { icon: 'LuBrickWall', title: 'DMZ', body: 'WAF, API gateway and jump server. Public-facing, holds no data.' },
    { icon: 'LuShield', title: 'Server-farm firewall', body: 'Cisco FTD 3105 between the DMZ and the MZ.' },
    { icon: 'LuBoxes', title: 'MZ workloads', body: 'Citizen, admin, worker, AI gateway and scraper runtimes on Kubernetes.' },
    { icon: 'LuDatabase', title: 'MZ data and utility', body: 'MySQL, Redis, Vault, Kafka, Ceph; monitoring in the utility zone.' },
  ], { y: 132, h: 330, bsize: 11.5 });
  footer(s, src(L, refs));
};
A.flows = (D, L, ic, ctx, title, refs) => mermaidAlt(D, L, title, refs, 'Allowed connections', 'Who may talk to whom, and how', 'alt_flows', { icon: 'LuArrowRightLeft', topics: ['zoning'], criteria: ['Quality'] });
A.hosting = (D, L, ic, ctx, title, refs) => mermaidAlt(D, L, title, refs, 'Hosting move', 'From a single cloud runtime to PayNext DC and DR', 'alt_vercel_to_paynext', { icon: 'LuMoveRight', topics: ['zoning', 'architecture'], criteria: ['Quality'] });
A.controls = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuShieldCheck', topics: ['zoning'], criteria: ['Quality'] });
  eyebrow(s, 'Security controls'); headline(s, 'Controls at every layer', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuBadgeCheck', title: 'PCI DSS hosting', body: 'Runs on PayNext\'s PCI DSS-compliant infrastructure.' },
    { icon: 'LuBrickWall', title: 'WAF and two firewall layers', body: 'Palo Alto perimeter, Cisco FTD server farm.' },
    { icon: 'LuKeyRound', title: 'Sign-in and sessions', body: 'scrypt PINs, lockout, rotating tokens.' },
  ], { y: 128, h: 170, th: 40 });
  await cards(s, ic, [
    { icon: 'LuVault', title: 'Secrets in Vault', body: 'No keys in environment files.' },
    { icon: 'LuEyeOff', title: 'Data minimisation', body: 'Redaction before AI; encrypted health data.' },
    { icon: 'LuLink', title: 'Tamper-evident audit', body: 'Hash-chained ledger and staff actions.' },
  ], { y: 310, h: 170, th: 40 });
  footer(s, src(L, refs));
};
A.privacy = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuEyeOff', topics: ['zoning'], criteria: ['Quality'] });
  eyebrow(s, 'Privacy by data type'); headline(s, 'Each kind of personal data has its own rule', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuUser', title: 'Accounts', body: 'Limited staff access; revocable sessions.' }, { icon: 'LuHeartPulse', title: 'Profile facts', body: 'Only what a rule needs; sensitive fields encrypted.' },
    { icon: 'LuMessageSquare', title: 'Chats', body: 'Retention limits; identifiers removed before AI.' },
  ], { y: 128, h: 170, th: 24 });
  await cards(s, ic, [
    { icon: 'LuHistory', title: 'Eligibility history', body: 'Only the facts the rule used.' }, { icon: 'LuMic', title: 'Speech', body: 'Consent first; not stored by default.' },
    { icon: 'LuSmartphone', title: 'Phone cache', body: 'Expires; cleared at sign-out; no cloud backup.' },
  ], { y: 310, h: 170, th: 24 });
  footer(s, src(L, refs));
};
A.testSets = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuFlaskConical', topics: ['statistics'], criteria: ['Quality'] });
  eyebrow(s, 'Evaluation · scope'); headline(s, 'Five synthetic test sets, all reproducible', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuSearch', value: '500', title: 'search queries', body: 'Right programme in the top 1 or top 3?' },
    { icon: 'LuScale', value: '200', title: 'profiles', body: 'Engine agrees with expected verdicts?' },
    { icon: 'LuBrainCircuit', value: '116', title: 'messages', body: 'Facts about the writer read correctly?' },
    { icon: 'LuShieldCheck', value: '49', title: 'prose pairs', body: 'Verifier catches contradictions? 14 held out.' },
    { icon: 'LuDatabase', value: '1,294', title: 'generated cases', body: 'Engine replay on a large corpus.' },
  ], { y: 132, h: 300, th: 22 });
  text(s, 'All test data is synthetic and was labelled by one person. None of it is field evidence.', { x: 64, y: 446, w: 832, h: 18, size: 12, bold: true, color: C.deepBrass });
  footer(s, src(L, refs));
};
A.limits = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuTriangleAlert', topics: ['statistics'], criteria: ['Quality'] });
  eyebrow(s, 'Limits'); headline(s, 'What the evidence cannot show yet', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuUser', title: 'One annotator', body: 'Fix: a second annotator and an independent test split.' },
    { icon: 'LuMessageSquare', title: 'No real messages', body: 'Fix: 10 to 20 consented narratives through a Digital Centre.' },
    { icon: 'LuRefreshCw', title: 'Question set 2.1.0 unmeasured', body: 'Fix: re-run the study before release.' },
    { icon: 'LuScale', title: 'Engine sign-off pending', body: '1.55% of test evaluations moved toward "eligible". Fix: owner review.' },
    { icon: 'LuBadgeX', title: '0 of 59 services verified', body: 'Fix: an institution that owns verification.' },
  ], { y: 132, h: 330, bsize: 11.5 });
  footer(s, src(L, refs));
};
A.moneyFlow = (D, L, ic, ctx, title, refs) => mermaidAlt(D, L, title, refs, 'Revenue model', 'Institutions pay; citizens use it free', 'alt_money_flow', { icon: 'LuHandCoins', topics: ['business'], criteria: ['Proof/Market'] });
A.institutions = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuBuilding', topics: ['tamsamsom', 'business'], criteria: ['Proof/Market'] });
  eyebrow(s, 'Market size · paying institutions'); headline(s, 'The paying market is offices', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuLandmark', value: '4,554', title: 'Union Parishads', body: `Value = count × ${ph(s, 'PRICE', 'per union per month')} × 12` },
    { icon: 'LuStore', value: '9,500+', title: 'Digital Centres', body: `Value = seats × ${ph(s, 'PRICE', 'per seat per month')} × 12` },
    { icon: 'LuFileText', value: '95', title: 'social security programmes', body: `Value = programmes × ${ph(s, 'PRICE', 'per programme per year')}` },
  ], { y: 132, h: 300, th: 24, bsize: 11.5 });
  text(s, 'No price list or willingness-to-pay study exists yet, so no BDT total is shown.', { x: 64, y: 446, w: 832, h: 18, size: 12, bold: true, color: C.deepBrass });
  footer(s, src(L, refs));
};
A.roadmap = (D, L, ic, ctx, title, refs) => mermaidAlt(D, L, title, refs, 'Roadmap · ordered by dependency', 'Trust first, then reach, then scale', 'alt_roadmap_timeline', { icon: 'LuMilestone', criteria: ['Proof/Market', 'Quality'] });
A.risks = async (D, L, ic, ctx, title, refs) => {
  const s = B(D, 'light', title, refs, { icon: 'LuTriangleAlert', criteria: ['Quality'] });
  eyebrow(s, 'Risks'); headline(s, 'What could go wrong, and what we do about it', { size: 30, h: 46 });
  await cards(s, ic, [
    { icon: 'LuGavel', title: 'Read as official', body: 'Preliminary-check notice; office named. Open: appeal path.' },
    { icon: 'LuHand', title: 'Too many taps', body: 'One question at a time. Open: usability study.' },
    { icon: 'LuBadgeX', title: 'Unverified content', body: 'Capped confidence and warnings. Open: verification owner.' },
  ], { y: 128, h: 170, th: 24 });
  await cards(s, ic, [
    { icon: 'LuGlobe', title: 'Data abroad', body: 'Redaction, consent, PayNext hosting. Open: AI provider location.' },
    { icon: 'LuRefreshCw', title: 'Model change', body: 'Pinned model and fallback. Open: re-measure each change.' },
    { icon: 'LuLanguages', title: 'Banglish and dialects', body: 'Uncertain facts are asked. Open: real data.' },
  ], { y: 310, h: 170, th: 24 });
  footer(s, src(L, refs));
};
module.exports = A;
