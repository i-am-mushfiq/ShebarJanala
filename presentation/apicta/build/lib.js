// Shared drawing helpers for the APICTA deck.
// Coordinates are in points on the design system's 960 x 540 artboard (13.333 x 7.5 in).
// Every helper converts pt -> inches for pptxgenjs.
'use strict';
const path = require('path');
const fs = require('fs');

const P = (pt) => +(pt / 72).toFixed(4);

// Graphite & Brass tokens (design system §02)
const C = {
  dark: '083F34', light: 'F7F4EC', brass: '5CB87E', deepBrass: '2E7D4F',
  slate: '234B42', smoke: '4F5D55', stone: 'E9E5D9', line: 'DED8CC', pewter: '8FAA79',
  ivory: 'F7F4EC', ivoryMuted: 'C5D5CA', darkMuted: '93AE9C',
};
const FONT = 'Montserrat';
const FONT_XB = 'Montserrat ExtraBold';
const FONT_SB = 'Montserrat SemiBold';
const FONT_BN = 'Nirmala UI'; // Bangla script fallback: Montserrat has no Bengali glyphs

const REPO = path.resolve(__dirname, '..', '..', '..');
const ASSETS = path.resolve(__dirname, '..', 'assets');

// ---------- registries filled while building ----------
const REG = { placeholders: [], images: [], slideRefs: {}, slideTitles: {}, topics: {}, criteria: {}, badges: [], options: {} };

const SECTION_ICONS = { 'Opening': 'LuFlag', 'Problem and social reality': 'LuTriangleAlert', 'Solution and impact': 'LuLightbulb', 'Features': 'LuLayoutGrid', 'Architecture': 'LuNetwork', 'Hosting and security on PayNext': 'LuShieldCheck', 'Evidence and quality': 'LuFlaskConical', 'Play Store, traction and business': 'LuTrendingUp', 'Roadmap and close': 'LuMilestone', 'Appendix': 'LuBookOpen' };
const TITLE_ICONS = {
  'Entry details': 'LuIdCard', 'Summary': 'LuSparkles', 'APICTA criteria map': 'LuTrophy', 'Where access breaks': 'LuUnlink', 'Who we are building for': 'LuUsers',
  'Poverty trend': 'LuTrendingDown', 'The state already spends at scale': 'LuLandmark', 'Two allowances, real rules': 'LuScale', 'Targeting errors': 'LuTarget',
  'Connectivity': 'LuSmartphone', 'Digital divide': 'LuWifiOff', 'How people find help today': 'LuSignpost', 'Comparable efforts': 'LuGitCompare', 'What we built': 'LuLightbulb',
  'The journey in the Android app': 'LuRoute', 'One message, traced': 'LuMessageSquare', 'What changes for whom': 'LuArrowRightLeft', 'Theory of change': 'LuWorkflow',
  'What we do not claim': 'LuShieldAlert', 'How success will be measured': 'LuGauge', 'Feature inventory summary': 'LuLayoutGrid', 'Feature inventory 1 of 2': 'LuListChecks',
  'Feature inventory 2 of 2': 'LuListChecks', 'Ask in your own words': 'LuMessageCircle', 'Confirm what was understood': 'LuCircleCheck', 'Eligibility with reasons': 'LuBadgeCheck',
  'Programme catalogue': 'LuLibrary', 'Documents, plans and tracking': 'LuClipboardList', 'Nearby services': 'LuMapPin', 'Voice': 'LuMic', 'Accessibility': 'LuAccessibility',
  'Sign-in and data rights': 'LuKeyRound', 'Verification and trust states': 'LuShieldCheck', 'Government data discovery': 'LuScanSearch', 'Civic layer screens': 'LuLandmark',
  'System architecture': 'LuNetwork', 'Technology stack': 'LuLayers', 'Two codebases by the numbers': 'LuCode', 'One chat turn, step by step': 'LuWorkflow', 'Who decides what': 'LuGavel',
  'Typed evidence contract': 'LuBrainCircuit', 'Acceptance policy': 'LuGauge', 'The rule engine': 'LuScale', 'Retrieval and ranking': 'LuSearch', 'Render gates': 'LuShieldCheck',
  'When parts fail': 'LuLifeBuoy', 'Data model': 'LuDatabase', 'Where personal data goes': 'LuEyeOff', 'Tamper-evident records': 'LuLink', 'What was measured': 'LuFlaskConical',
  'Retrieval results': 'LuSearch', 'Understanding results': 'LuBrainCircuit', 'End-to-end verdicts': 'LuScale', 'Calibration, speed and cost': 'LuGauge', 'Engineering quality': 'LuCode',
  'Limits of the evidence': 'LuTriangleAlert', 'Traction today': 'LuTrendingUp', 'Revenue so far': 'LuWallet', 'Previous participations': 'LuAward', 'Product versions': 'LuHistory',
  'Revenue model': 'LuHandCoins', 'TAM, SAM and SOM: people': 'LuUsers', 'TAM, SAM and SOM: institutions': 'LuBuilding', 'A near-term segment': 'LuTarget', 'Roadmap': 'LuMilestone',
  'Risks and mitigations': 'LuTriangleAlert', 'References: data sources': 'LuBookOpen', 'References: repository evidence': 'LuFolderGit2', 'Where sources disagree': 'LuGitCompare',
  'Credits and placeholders': 'LuImage',
};
const NO_BADGE = new Set(['Cover', 'Problem statement', 'What we ask for', 'Civic accountability layer', 'Android app on Google Play', 'Business model', 'Targeting errors', 'What we built']);

class Deck {
  constructor(pres, ledger) {
    this.pres = pres; this.ledger = ledger; this.n = 0; this.section = null;
  }
  // kind: 'dark' | 'light'
  slide(kind, meta) {
    this.n += 1;
    const s = this.pres.addSlide({ sectionTitle: this.section || undefined });
    s.background = { color: kind === 'dark' ? C.dark : C.light };
    s._kind = kind; s._num = this.n; s._deck = this;
    const refs = meta.refs || [];
    for (const r of refs) if (!this.ledger[r]) throw new Error(`Slide ${this.n}: unknown ledger id ${r}`);
    REG.slideRefs[this.n] = refs;
    REG.slideTitles[this.n] = meta.title;
    for (const t of meta.topics || []) (REG.topics[t] = REG.topics[t] || []).push(this.n);
    for (const c of meta.criteria || []) (REG.criteria[c] = REG.criteria[c] || []).push(this.n);
    if (meta.option) {
      // A/B choice between a table slide and its visual alternative
      REG.options[this.n] = { option: meta.option, pair: meta.pair || meta.title };
      text(s, meta.option === 'A' ? `OPTION A · TABLE  ·  choose A or B` : `OPTION B · VISUAL  ·  choose A or B`, { x: 64, y: 30, w: 400, h: 14, size: 8.5, bold: true, spacing: 1.2, color: kind === 'dark' ? C.brass : C.deepBrass, name: 'option_marker' });
    }
    const icon = meta.icon || TITLE_ICONS[meta.title] || SECTION_ICONS[this.section];
    if (icon && !meta.noBadge && !NO_BADGE.has(meta.title)) REG.badges.push({ s, icon });
    const optNote = meta.option ? `\n\n[${meta.option === 'A' ? 'Option A (table)' : 'Option B (visual)'} for "${meta.pair || meta.title}". Keep one of the pair.]` : '';
    if (meta.notes) s.addNotes(meta.notes + (refs.length ? `\n\nLedger: ${refs.join(', ')}` : '') + optNote);
    else if (refs.length || optNote) s.addNotes((refs.length ? `Ledger: ${refs.join(', ')}` : '') + optNote);
    return s;
  }
  addSection(title) { this.pres.addSection({ title }); this.section = title; }
}

function isDark(s) { return s._kind === 'dark'; }
function fg(s) { return isDark(s) ? C.ivory : C.dark; }
function accent(s) { return isDark(s) ? C.brass : C.deepBrass; }
function muted(s) { return isDark(s) ? C.ivoryMuted : C.smoke; }

// Split a string into runs so Bangla script uses the Bangla font.
function runsFor(text, base) {
  if (Array.isArray(text)) return text.flatMap((r) => (typeof r === 'string' ? runsFor(r, base) : runsFor(r.text, { ...base, ...r.options })));
  // breakLine / bullet belong to the paragraph end / start, not to every script fragment
  const { breakLine, bullet, ...rest } = base;
  const out = []; const re = /([ঀ-৿][ঀ-৿\s।॥,?!.:\-–()০-৯]*)/g;
  let last = 0; let m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push({ text: text.slice(last, m.index), options: { ...rest } });
    out.push({ text: m[1], options: { ...rest, fontFace: FONT_BN } });
    last = m.index + m[1].length;
  }
  if (last < text.length) out.push({ text: text.slice(last), options: { ...rest } });
  if (!out.length) out.push({ text: '', options: { ...rest } });
  if (breakLine) out[out.length - 1].options.breakLine = true;
  if (bullet) out[0].options.bullet = bullet;
  return out;
}

// Generic text box. opts in pt.
function text(s, content, o) {
  const base = {
    fontFace: o.font || FONT, fontSize: o.size || 14, color: o.color || fg(s), bold: !!o.bold,
    italic: !!o.italic, charSpacing: o.spacing || 0,
  };
  let runs;
  if (Array.isArray(content) && content.length && typeof content[0] === 'object' && content[0].para) {
    // paragraphs: [{para:'text'|runs, ...opts}]
    runs = [];
    content.forEach((p, i) => {
      const pr = runsFor(p.para, { ...base, ...(p.opts || {}) });
      if (i < content.length - 1) pr[pr.length - 1].options.breakLine = true;
      if (p.bullet) pr[0].options.bullet = { indent: 12 };
      if (p.space) pr[0].options.paraSpaceBefore = p.space;
      runs.push(...pr);
    });
  } else runs = runsFor(content, base);
  s.addText(runs, {
    x: P(o.x), y: P(o.y), w: P(o.w), h: P(o.h), margin: 0, valign: o.valign || 'top', align: o.align || 'left',
    lineSpacingMultiple: o.lh || 1.12, isTextBox: true, objectName: o.name || undefined, fit: 'none', wrap: true,
    paraSpaceAfter: o.paraAfter || 0,
  });
}

function eyebrow(s, t, o = {}) {
  text(s, t.toUpperCase(), { x: o.x ?? 64, y: o.y ?? 60, w: o.w ?? 770, h: 16, size: 11, bold: true, color: o.color || accent(s), spacing: 1.6, name: 'eyebrow' });
}
// headline: string or runs [{text, options:{color}}]; 'hl' marks the accent run
function headline(s, t, o = {}) {
  const size = o.size || 36;
  const content = typeof t === 'string' ? t : t.map((r) => (typeof r === 'string' ? { text: r } : { text: r.hl, options: { color: accent(s) } }));
  text(s, content, { x: o.x ?? 64, y: o.y ?? 84, w: o.w ?? 780, h: o.h ?? 92, size, bold: true, lh: 1.04, spacing: -0.5, name: 'headline' });
}
function sub(s, t, o = {}) {
  text(s, t, { x: o.x ?? 64, y: o.y ?? 178, w: o.w ?? 760, h: o.h ?? 44, size: o.size || 14, color: o.color || muted(s), lh: 1.35, name: 'sub' });
}
function footer(s, src, o = {}) {
  const num = String(s._num).padStart(2, '0');
  if (src) text(s, src, { x: o.x ?? 64, y: o.y ?? 494, w: o.w ?? 760, h: o.h ?? 30, size: 9.5, color: muted(s), lh: 1.2, name: 'footer_src' });
  text(s, num, { x: 846, y: 500, w: 50, h: 16, size: 11, color: muted(s), align: 'right', name: 'num_page' });
}

function rect(s, o) {
  s.addShape('rect', {
    x: P(o.x), y: P(o.y), w: P(o.w), h: P(o.h),
    fill: o.fill ? { color: o.fill, transparency: o.transparency || 0 } : { type: 'none' },
    line: o.line ? { color: o.line, width: o.lw || 1, dashType: o.dash || 'solid' } : { type: 'none' },
    objectName: o.name || 'shape',
  });
}
function line(s, o) {
  const x = Math.min(o.x1, o.x2); const y = Math.min(o.y1, o.y2);
  s.addShape('line', {
    x: P(x), y: P(y), w: P(Math.abs(o.x2 - o.x1) || 0.01), h: P(Math.abs(o.y2 - o.y1) || 0.01),
    flipH: o.x2 < o.x1, flipV: o.y2 < o.y1,
    line: { color: o.color || C.smoke, width: o.w || 1, dashType: o.dash || 'solid', endArrowType: o.arrow ? 'triangle' : undefined, beginArrowType: o.arrowStart ? 'triangle' : undefined },
    objectName: o.name || 'connector',
  });
}

// Diagram node: flat rectangle, title + optional sub text.
function node(s, o) {
  const dark = isDark(s);
  const styles = {
    solid: { fill: dark ? C.slate : C.dark, line: null, t: C.ivory, st: dark ? C.ivoryMuted : 'C5D5CA' },
    outline: { fill: dark ? C.dark : C.light, line: dark ? C.darkMuted : C.smoke, t: fg(s), st: muted(s) },
    accent: { fill: dark ? C.brass : C.deepBrass, line: null, t: dark ? C.dark : C.ivory, st: dark ? C.dark : 'EADCC6' },
    stone: { fill: dark ? C.slate : C.stone, line: null, t: fg(s), st: muted(s) },
    target: { fill: dark ? C.dark : C.light, line: dark ? C.brass : C.deepBrass, dash: 'dash', t: fg(s), st: muted(s) },
    ext: { fill: dark ? C.dark : C.light, line: dark ? C.darkMuted : C.pewter, dash: 'sysDot', t: muted(s), st: muted(s) },
  };
  const st = styles[o.style || 'outline'];
  rect(s, { x: o.x, y: o.y, w: o.w, h: o.h, fill: st.fill, line: st.line, dash: st.dash, lw: 1, name: o.name || 'node' });
  const pad = o.pad ?? 8;
  const tsize = o.tsize || 12;
  if (o.sub) {
    text(s, [{ para: o.title, opts: { bold: true, fontSize: tsize, color: st.t } }, { para: o.sub, opts: { fontSize: o.ssize || 10, color: st.st, bold: false } }],
      { x: o.x + pad, y: o.y + (o.ty ?? 6), w: o.w - 2 * pad, h: o.h - 8, size: tsize, lh: 1.1, valign: o.valign || 'top', align: o.align || 'left', name: 'node_text' });
  } else {
    text(s, o.title, { x: o.x + pad, y: o.y + 2, w: o.w - 2 * pad, h: o.h - 4, size: tsize, bold: true, color: st.t, valign: 'middle', align: o.align || 'center', lh: 1.05, name: 'node_text' });
  }
}

// Evidence tag: small square label.
const TAGS = {
  VERIFIED: { label: 'VERIFIED IN CODE' }, RUN: { label: 'VERIFIED BY RUN' }, REPORTED: { label: 'REPORTED · NOT CHECKED' },
  DOCS: { label: 'DOCS ONLY' }, TARGET: { label: 'TARGET DESIGN' }, SYNTH: { label: 'SYNTHETIC BENCHMARK' },
  LIVE: { label: 'LIVE' }, PARTIAL: { label: 'PARTIAL' }, PLANNED: { label: 'PLANNED' }, SAMPLE: { label: 'SAMPLE DATA' },
  OFFICIAL: { label: 'OFFICIAL SOURCE' }, PRESS: { label: 'PRESS REPORT' }, DERIVED: { label: 'DERIVED ESTIMATE' }, CONFLICT: { label: 'CONFLICT' },
};
function tag(s, kind, o) {
  // Evidence labels were removed from the deck at the owner's request (1 Dec 2026). Kept as a no-op so callers stay simple.
  if (!module.exports.SHOW_TAGS) return 0;
  const t = TAGS[kind]; const dark = isDark(s);
  const label = o.label || t.label; const w = o.w || Math.max(56, label.length * 6.1 + 14);
  const filled = ['VERIFIED', 'RUN', 'LIVE', 'OFFICIAL'].includes(kind);
  rect(s, { x: o.x, y: o.y, w, h: 15, fill: filled ? (dark ? C.ivory : C.dark) : null, line: filled ? null : accent(s), dash: ['TARGET', 'PLANNED', 'DERIVED'].includes(kind) ? 'dash' : 'solid', lw: 0.75, name: 'tag' });
  text(s, label, { x: o.x + 6, y: o.y + 2.5, w: w - 10, h: 11, size: 7.5, bold: true, spacing: 0.8, color: filled ? (dark ? C.dark : C.ivory) : accent(s), name: 'tag_text' });
  return w;
}

// Placeholder: unmistakable dashed brass box with the [TYPE: description] text.
function placeholder(s, type, desc, o) {
  const label = `[${type} PLACEHOLDER: ${desc}]`;
  REG.placeholders.push({ slide: s._num, type, desc, label });
  const dark = isDark(s);
  rect(s, { x: o.x, y: o.y, w: o.w, h: o.h, fill: dark ? C.slate : C.stone, line: accent(s), dash: 'dash', lw: 1.5, name: 'placeholder_box' });
  text(s, label, { x: o.x + 10, y: o.y + 6, w: o.w - 20, h: o.h - 12, size: o.size || 11, bold: true, color: accent(s), valign: 'middle', align: o.align || 'center', lh: 1.2, name: 'placeholder_text' });
}
// Inline placeholder text (for table cells / KPI values): registers and returns the label.
function ph(s, type, desc) {
  const label = `[${type} PLACEHOLDER: ${desc}]`;
  REG.placeholders.push({ slide: s._num, type, desc, label });
  return label;
}

function image(s, file, o) {
  const abs = path.isAbsolute(file) ? file : path.join(REPO, file);
  if (!fs.existsSync(abs)) throw new Error('missing image ' + abs);
  const opts = { path: abs, x: P(o.x), y: P(o.y), w: P(o.w), h: P(o.h), objectName: o.name || 'picture', altText: o.alt || '' };
  if (o.cover) opts.sizing = { type: 'cover', w: P(o.w), h: P(o.h) };
  if (o.contain) opts.sizing = { type: 'contain', w: P(o.w), h: P(o.h) };
  s.addImage(opts);
  if (o.credit) REG.images.push({ slide: s._num, file: path.relative(REPO, abs).replace(/\\/g, '/'), ...o.credit });
  if (o.frame) rect(s, { x: o.x, y: o.y, w: o.w, h: o.h, line: isDark(s) ? C.slate : C.line, lw: 0.75, name: 'frame' });
}
function imageData(s, data, o) {
  s.addImage({ data, x: P(o.x), y: P(o.y), w: P(o.w), h: P(o.h), objectName: o.name || 'icon', altText: o.alt || '' });
}

// Tables -----------------------------------------------------------------
// A7 matrix: header row with brass underline, horizontal separators only.
function matrix(s, rows, o) {
  const dark = isDark(s);
  const data = rows.map((r, ri) => r.map((c, ci) => {
    const isHead = ri === 0; const isLabel = ci === 0 && !isHead && o.labelCol !== false;
    const cell = typeof c === 'object' && c !== null && !Array.isArray(c) ? c : { text: c };
    return {
      text: runsFor(String(cell.text ?? ''), {}),
      options: {
        fontFace: isHead ? FONT : (isLabel ? FONT : FONT), bold: isHead || isLabel || !!cell.bold,
        fontSize: isHead ? (o.headSize || 13) : isLabel ? (o.labelSize || 10.5) : (o.size || 11),
        color: cell.color || (isLabel ? accent(s) : fg(s)), charSpacing: isLabel ? 0.6 : 0,
        align: cell.align || (o.align && o.align[ci]) || 'left', valign: 'top',
        margin: [4, 6, 4, 0].map((v) => v / 72 * 72 / 72), // inches
        border: [
          { type: 'none' }, { type: 'none' },
          isHead ? { type: 'solid', color: accent(s), pt: 2 } : { type: 'solid', color: dark ? C.slate : C.line, pt: 1 },
          { type: 'none' },
        ],
        fill: { color: dark ? C.dark : C.light },
      },
    };
  }));
  s.addTable(data, { x: P(o.x ?? 64), y: P(o.y), w: P(o.w ?? 832), colW: o.colW.map(P), rowH: o.rowH ? o.rowH.map ? o.rowH.map(P) : P(o.rowH) : undefined, autoPage: false, objectName: 'table' });
}
// A10 grid: tinted header, hairline grid, optional total row.
function grid(s, rows, o) {
  const dark = isDark(s);
  const data = rows.map((r, ri) => r.map((c, ci) => {
    const head = ri === 0; const total = o.totalRow && ri === rows.length - 1;
    const cell = typeof c === 'object' && c !== null && !Array.isArray(c) ? c : { text: c };
    return {
      text: runsFor(String(cell.text ?? ''), {}),
      options: {
        fontFace: FONT, bold: head || total || !!cell.bold || (o.boldFirst && ci === 0), fontSize: head ? (o.headSize || 10.5) : (o.size || 10.5),
        color: cell.color || fg(s), align: cell.align || (o.align && o.align[ci]) || 'left', valign: 'middle',
        margin: [3, 5, 3, 5].map((v) => v / 72),
        border: { type: 'solid', color: dark ? C.slate : 'C9D2C3', pt: 0.75 },
        fill: { color: cell.fill || (head ? (dark ? C.slate : C.stone) : total ? (dark ? C.slate : 'DBE8D7') : (dark ? C.dark : C.light)) },
      },
    };
  }));
  s.addTable(data, { x: P(o.x ?? 64), y: P(o.y), w: P(o.w ?? 832), colW: o.colW.map(P), rowH: o.rowH ? P(o.rowH) : undefined, autoPage: false, objectName: 'table' });
}

// Charts -------------------------------------------------------------------
function chart(s, type, data, o) {
  const dark = isDark(s);
  const lab = dark ? C.ivoryMuted : C.smoke;
  const base = {
    x: P(o.x), y: P(o.y), w: P(o.w), h: P(o.h), objectName: 'chart',
    chartColors: o.colors || [accent(s), dark ? C.pewter : C.dark, C.pewter],
    showLegend: !!o.legend, legendPos: 'b', legendFontFace: FONT, legendFontSize: 10, legendColor: lab,
    catAxisLabelColor: lab, valAxisLabelColor: lab, catAxisLabelFontFace: FONT, valAxisLabelFontFace: FONT,
    catAxisLabelFontSize: o.catSize || 10, valAxisLabelFontSize: 9,
    valGridLine: { color: dark ? '1E4F3C' : 'E4E8DC', size: 0.5 }, catGridLine: { style: 'none' },
    catAxisLineShow: true, catAxisLineColor: dark ? C.darkMuted : 'B3C2AE', valAxisLineShow: false,
    showValue: o.showValue !== false, dataLabelColor: o.labelColor || (dark ? C.ivory : C.dark), dataLabelFontFace: FONT,
    dataLabelFontSize: o.dlSize || 10, dataLabelFontBold: true, dataLabelFormatCode: o.fmt || '0.0',
    dataLabelPosition: o.dlPos || 'outEnd', valAxisHidden: !!o.hideVal, valAxisMaxVal: o.max, valAxisMinVal: o.min ?? 0,
    barDir: o.barDir || 'col', barGapWidthPct: o.gap ?? 60, barGrouping: o.grouping || 'clustered',
    showTitle: !!o.title, title: o.title, titleFontFace: FONT, titleFontSize: 11, titleColor: lab,
    showValAxisTitle: !!o.valTitle, valAxisTitle: o.valTitle, valAxisTitleColor: lab, valAxisTitleFontSize: 9, valAxisTitleFontFace: FONT,
    showCatAxisTitle: !!o.catTitle, catAxisTitle: o.catTitle, catAxisTitleColor: lab, catAxisTitleFontSize: 9, catAxisTitleFontFace: FONT,
    lineSize: 2, lineDataSymbol: 'circle', lineDataSymbolSize: 6,
    valAxisLabelFormatCode: o.axisFmt || '0',
  };
  s.addChart(type, data, { ...base, ...(o.extra || {}) });
}

// Numbered step row (A6 grammar). steps: [{n,title,body}]
function steps(s, items, o) {
  const xs = o.xs || [64, 284, 504, 724]; const w = o.w || 196;
  items.forEach((it, i) => {
    const x = xs[i];
    text(s, it.n, { x, y: o.y - 4, w: 120, h: 48, size: o.numSize || 32, font: FONT_XB, color: accent(s), name: 'num_step' });
    if (i > 0 && o.arrows !== false) line(s, { x1: x - 30, y1: o.y + 21, x2: x - 8, y2: o.y + 21, color: accent(s), w: 2.5, arrow: true, name: 'step_arrow' });
    text(s, it.title, { x, y: o.y + 46, w, h: 20, size: 14, bold: true });
    text(s, it.body, { x, y: o.y + 68, w, h: o.bodyH || 64, size: o.bodySize || 11.5, color: muted(s), lh: 1.3 });
  });
}

// KPI block (A8 grammar)
function kpi(s, o) {
  text(s, o.value, { x: o.x, y: o.y, w: o.w || 270, h: o.vh || 56, size: o.size || 44, font: FONT_XB, color: o.color || accent(s), lh: 1.0 });
  text(s, o.label, { x: o.x, y: o.y + (o.vh || 56) + 4, w: o.w || 270, h: 20, size: 14, bold: true });
  if (o.note) text(s, o.note, { x: o.x, y: o.y + (o.vh || 56) + 26, w: o.w || 260, h: o.nh || 48, size: 11.5, color: muted(s), lh: 1.3 });
}

// Vertical icon cards. items: [{icon, title, body, value?}]. Flat, square, palette fills.
async function cards(s, ic, items, o = {}) {
  const dark = isDark(s); const n = items.length; const gap = o.gap ?? 14;
  const X = o.x ?? 64; const W = o.w ?? 832; const cw = (W - gap * (n - 1)) / n; const y = o.y ?? 150; const h = o.h ?? 300;
  for (let i = 0; i < n; i++) {
    const it = items[i]; const x = X + i * (cw + gap);
    rect(s, { x, y, w: cw, h, fill: dark ? C.slate : (o.fill || 'EEE8DA'), name: 'card' });
    rect(s, { x: x + 14, y: y + 14, w: 34, h: 34, fill: dark ? C.brass : C.dark, name: 'card_icon_bg' });
    imageData(s, await ic.lucide(it.icon, dark ? C.dark : C.brass), { x: x + 21, y: y + 21, w: 20, h: 20 });
    let ty = y + 60;
    if (it.value) { text(s, it.value, { x: x + 14, y: ty, w: cw - 28, h: o.vh || 34, size: o.vsize || 24, font: FONT_XB, color: accent(s), lh: 1 }); ty += (o.vh || 34) + 4; }
    text(s, it.title, { x: x + 14, y: ty, w: cw - 28, h: o.th || 40, size: o.tsize || 13.5, bold: true, lh: 1.15 });
    if (it.body) text(s, it.body, { x: x + 14, y: ty + (o.th || 40) + 2, w: cw - 28, h: h - (ty - y) - (o.th || 40) - 14, size: o.bsize || 11, color: muted(s), lh: 1.3 });
  }
}
// Place a rendered Mermaid diagram (assets/mermaid/<name>.png) scaled to fit a region.
function mermaid(s, name, o = {}) {
  const sizes = JSON.parse(fs.readFileSync(path.join(ASSETS, 'mermaid', 'sizes.json'), 'utf8'));
  const d = sizes[name]; if (!d) throw new Error('no mermaid render for ' + name);
  const R = { x: o.x ?? 40, y: o.y ?? 112, w: o.w ?? 880, h: o.h ?? 378 };
  const sc = Math.min(R.w / d.w, R.h / d.h); const W = d.w * sc; const H = d.h * sc;
  image(s, path.join(ASSETS, 'mermaid', name + '.png'), { x: R.x + (R.w - W) / 2, y: R.y + (o.top ? 0 : (R.h - H) / 2), w: W, h: H, alt: o.alt || `Diagram: ${name}`, credit: { source: `build/mermaid/${name}.mmd`, license: 'Own diagram (Mermaid source in repo)', credit: 'Nagorik Shathi team' } });
  return { scale: sc, w: W, h: H };
}
// Icon badge drawn after all slides exist (icons render asynchronously).
async function drawBadges(ic) {
  for (const { s, icon } of REG.badges) {
    const dark = isDark(s);
    rect(s, { x: 858, y: 52, w: 38, h: 38, fill: dark ? C.brass : C.dark, name: 'badge' });
    imageData(s, await ic.lucide(icon, dark ? C.dark : C.brass), { x: 866, y: 60, w: 22, h: 22, name: 'badge_icon' });
  }
}

module.exports = { cards, mermaid, drawBadges, SHOW_TAGS: false, P, C, FONT, FONT_XB, FONT_SB, FONT_BN, REPO, ASSETS, REG, Deck, text, eyebrow, headline, sub, footer, rect, line, node, tag, placeholder, ph, image, imageData, matrix, grid, chart, steps, kpi, accent, muted, fg, isDark };
