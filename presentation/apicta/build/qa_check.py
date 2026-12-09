"""Closing self-check for the APICTA deck. Reads the .pptx itself (not the build data) wherever possible.

Checks:
 1. slide count is 80-90
 2. every slide has a non-text element (picture, chart, table, or non-text-box shape)
 3. every required topic maps to at least one slide (build tags, cross-checked by keywords in slide text)
 4. every numeric figure in slide text and chart data is in the claim ledger (global), and in the slide's own cited entries (per-slide warning)
 5. placeholders in the deck == placeholders in the manifest
 6. every repo path cited in the ledger or manifest exists in the working tree or in git history
Usage: python qa_check.py
"""
import json, os, re, subprocess, sys
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
DECK_DIR = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(DECK_DIR, '..', '..'))
DECK = os.path.join(DECK_DIR, 'Nagorik-Shathi-APICTA-2026.pptx')
MANIFEST = os.path.join(DECK_DIR, 'ASSET-AND-PLACEHOLDER-MANIFEST.md')
meta = json.load(open(os.path.join(HERE, 'build_meta.json'), encoding='utf8'))
L = json.load(open(os.path.join(HERE, 'ledger.json'), encoding='utf8'))
prs = Presentation(DECK)
slides = list(prs.slides)
results = []
def report(name, ok, detail=''):
    results.append((name, ok)); print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"\n{detail}" if detail else ''))

# ---------- helpers ----------
PH_RE = re.compile(r'\[[A-Z]+ PLACEHOLDER: [^\]]+\]')
def shape_texts(sl):
    """yield (shape_name, text) for every text-bearing element, tables cell by cell"""
    for sh in sl.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip():
            yield sh.name, sh.text_frame.text
        if getattr(sh, 'has_table', False) and sh.has_table:
            for r in sh.table.rows:
                for c in r.cells:
                    if c.text.strip(): yield 'table', c.text
def chart_values(sl):
    for sh in sl.shapes:
        if getattr(sh, 'has_chart', False) and sh.has_chart:
            for plot in sh.chart.plots:
                for s in plot.series:
                    for v in s.values:
                        if v is not None: yield v
def num(t):
    try: return float(t.replace(',', '').rstrip('%'))
    except ValueError: return None

# ---------- 1 count ----------
n = len(slides)
alts = sorted(int(k) for k, v in meta.get('options', {}).items() if v['option'] == 'B')
primary = n - len(alts)
report('1. Slide count between 80 and 90 (primary deck, one of each A/B pair)', 80 <= primary <= 90, f'   primary slides: {primary}; Option B alternatives: {len(alts)}; total in file: {n}')

# ---------- 2 non-text element ----------
fails = []
for i, sl in enumerate(slides, 1):
    ok = False
    for sh in sl.shapes:
        el = sh._element; tag = el.tag.split('}')[1]
        if tag in ('pic', 'graphicFrame', 'grpSp', 'cxnSp'): ok = True; break
        if tag == 'sp':
            nv = el.find('.//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvSpPr')
            is_tb = nv is not None and nv.get('txBox') == '1'
            if not is_tb: ok = True; break
    if not ok: fails.append(i)
report('2. Every slide has a non-text element', not fails, f'   slides without one: {fails or "none"}')

# ---------- 3 topics ----------
KW = {'problem': r'problem|access chain|link', 'social': r'census|poverty|literacy|BBS', 'solution': r'solution|what we built|theory of change',
      'features': r'feature', 'architecture': r'architecture|runtime|rule engine', 'zoning': r'\bDMZ\b|\bMZ\b|zone', 'playstore': r'Google Play|Play Store|store listing',
      'traction': r'traction|revenue|users', 'tamsamsom': r'\bTAM\b.*\bSAM\b|\bSOM\b', 'business': r'business model|revenue model', 'statistics': r'%'}
tdetail = []; tok = True
for t, rx in KW.items():
    tagged = sorted(set(meta['topics'].get(t, [])))
    kw_hits = [i for i in tagged if re.search(rx, ' '.join(x for _, x in shape_texts(slides[i - 1])), re.I)]
    good = bool(tagged) and bool(kw_hits)
    tok &= good
    tdetail.append(f'   {t:11s} tagged on {len(tagged):2d} slides; keyword-confirmed on {len(kw_hits):2d}: {kw_hits[:12]}{" ..." if len(kw_hits) > 12 else ""}')
report('3. Every required topic maps to at least one slide', tok, '\n'.join(tdetail))

# ---------- 4 numbers ----------
ledger_floats = set(); ledger_versions = set()
for e in L.values():
    for f in e.get('figures', []):
        if re.fullmatch(r'\d+(\.\d+){2,}', f): ledger_versions.add(f)
        v = num(f)
        if v is not None: ledger_floats.add(round(v, 9))
def slide_floats(i):
    out = set(); vers = set()
    for r in meta['slideRefs'].get(str(i), []):
        for f in L.get(r, {}).get('figures', []):
            if re.fullmatch(r'\d+(\.\d+){2,}', f): vers.add(f)
            v = num(f)
            if v is not None: out.add(round(v, 9))
    return out, vers
MONTHS = r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*'
TOKEN = re.compile(r'(?<![A-Za-z@§#/\\._\d−\-])(\d+(?:\.\d+){2,}|\d{1,3}(?:,\d{2,3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![A-Za-z\d_])')
SKIP_SHAPES = ('footer_src', 'num_', 'credit')
xref = set(meta.get('xrefSlides', []))
REFERENCE_SLIDES = {i for i, t in meta['titles'].items() if t.startswith('References')}
orphans = []; warns = []; checked = 0
for i, sl in enumerate(slides, 1):
    if str(i) in REFERENCE_SLIDES: continue
    allowed, vers = slide_floats(i)
    items = [(nm, txt) for nm, txt in shape_texts(sl) if not nm.startswith(SKIP_SHAPES)]
    for nm, txt in items:
        t = PH_RE.sub(' ', txt)
        t = re.sub(r'(?i)\b\d{1,2}(?:–\d{1,2})? ' + MONTHS + r'(?: \d{4})?', ' ', t)          # dates like 1 Dec 2026
        t = re.sub(r'\b(19|20)\d\d(?:[-–]\d\d)?\b', ' ', t)                                  # years and FY ranges
        t = re.sub(r'\(\d{6,}\)', ' ', t)  # image IDs inside file titles
        t = re.sub(r'\bCC(?: BY(?:-SA)?)? \d\.\d\b', ' ', t)                                  # licence versions
        for m in TOKEN.finditer(t):
            tok = m.group(1); checked += 1
            if re.fullmatch(r'0\d', tok): continue                                            # zero-padded step numbering
            if i in xref and re.fullmatch(r'\d{1,3}', tok) and 1 <= int(tok) <= n: continue   # slide cross-references
            if re.fullmatch(r'\d+(\.\d+){2,}', tok):
                if tok not in ledger_versions: orphans.append((i, tok, txt[:60]))
                elif tok not in vers: warns.append((i, tok))
                continue
            v = num(tok)
            if v is None: continue
            if round(v, 9) not in ledger_floats: orphans.append((i, tok, txt[:60]))
            elif round(v, 9) not in allowed: warns.append((i, tok))
    for v in chart_values(sl):
        checked += 1
        if round(float(v), 9) not in ledger_floats: orphans.append((i, f'chart:{v}', ''))
        elif round(float(v), 9) not in allowed: warns.append((i, f'chart:{v}'))
d = f'   numeric tokens checked: {checked} (text and chart data; numbers drawn inside Mermaid images are not machine-checked); reference slides {sorted(map(int, REFERENCE_SLIDES))} excluded (citations, not figures); footers and step numerals excluded\n'
d += '   orphan numbers (not in ledger): ' + ('none' if not orphans else '\n' + '\n'.join(f'     slide {a}: {b}  «{c}»' for a, b, c in orphans))
d += '\n   per-slide warnings (in ledger, but not in that slide\'s cited entries): ' + ('none' if not warns else ', '.join(f'{a}:{b}' for a, b in warns))
report('4. Every numeric figure is in the claim ledger or is a placeholder', not orphans, d)

# ---------- 5 placeholders ----------
deck_ph = []
for i, sl in enumerate(slides, 1):
    for _, txt in shape_texts(sl):
        for m in PH_RE.finditer(txt.replace('\n', ' ')): deck_ph.append((i, m.group(0)))
man = open(MANIFEST, encoding='utf8').read()
sec = man.split('## 1. Placeholders')[1].split('## 2.')[0]
man_ph = [(int(m.group(1)), m.group(2).replace('\\|', '|')) for m in re.finditer(r'^\| \d+ \| (\d+) \| [A-Z]+ \| .*? \| `(.+?)` \|$', sec, re.M)]
a, b = sorted(deck_ph), sorted(man_ph)
missing_in_manifest = [x for x in a if x not in b]; missing_in_deck = [x for x in b if x not in a]
report('5. Placeholders in deck == placeholders in manifest', not missing_in_manifest and not missing_in_deck,
       f'   deck: {len(a)}  manifest: {len(b)}\n   in deck, not manifest: {missing_in_manifest or "none"}\n   in manifest, not deck: {missing_in_deck or "none"}')

# ---------- 6 repo paths ----------
paths = set()
for e in L.values():
    for p in e.get('paths', []): paths.add(p)
for m in re.finditer(r'`((?:src|docs|evaluation|tests|\[Misc\]|presentation|scripts)/[^`]+?|[A-Za-z_\-]+\.(?:md|docx|png|ts|jsonc))`', man):
    p = m.group(1)
    if ' ' in p and not p.startswith('[Misc]'): continue
    paths.add(p)
bad = []
for p in sorted(paths):
    if os.path.exists(os.path.join(REPO, p)): continue
    r = subprocess.run(['git', '-C', REPO, 'log', '--all', '--oneline', '-1', '--', p], capture_output=True, text=True)
    if not r.stdout.strip(): bad.append(p)
report('6. Every cited repo path exists (working tree or git history)', not bad, f'   paths checked: {len(paths)}; missing: {bad or "none"}')

print('\nSUMMARY: ' + ', '.join(f"{nm.split('.')[0]}={'PASS' if ok else 'FAIL'}" for nm, ok in results))
sys.exit(0 if all(ok for _, ok in results) else 1)
