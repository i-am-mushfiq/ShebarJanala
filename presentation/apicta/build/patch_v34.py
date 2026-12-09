# v3.4 from v3.3: main deck (slides 1-17) restyled in the owner's own visual language (v2.x / Shebar Janala):
# cream page, big dark-green headline whose second phrase is green, a short green bar, one grey kicker line,
# a clay illustration or faded photo on the right, outlined chips with mint icon squares, dark slides for emphasis.
# Slides 1, 2, 8 and 17 are the owner's own and keep their layout. Usage: python build/patch_v34.py
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'patch_v24.py'), encoding='utf8').read().split('# =====')[0]
src = src.replace("SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.3.pptx', 'Nagorik-Shathi-APICTA-2026 v2.4.pptx'",
                  "SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v3.3.pptx', 'Nagorik-Shathi-APICTA-2026 v3.4.pptx'")
exec(compile(src, 'patch_v24_helpers', 'exec'))
ILL = 'assets/illustrations/'
PAGE = 'F7F4EC'

def reset(s, bg=PAGE):
    """Keep only the sources line and page number; page colour set."""
    keep = []
    for sh in list(s.shapes):
        x, y = inch(sh.left), inch(sh.top)
        if sh.has_text_frame and y >= 6.8 and (sh.text_frame.text.strip().startswith('Sources') or sh.text_frame.text.strip().isdigit()
                                               or x < 1.0): continue
        remove(sh)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(bg)
    src_ = [sh for sh in s.shapes if sh.has_text_frame and not sh.text_frame.text.strip().isdigit()]
    return src_[0] if src_ else None

def place_sources(s, x=0.8, y=6.78, w=6.0, size=7.5):
    for sh in s.shapes:
        if sh.has_text_frame and inch(sh.top) >= 6.7 and not sh.text_frame.text.strip().isdigit():
            sh.left, sh.top, sh.width, sh.height = Inches(x), Inches(y), Inches(w), Inches(0.55); set_size(sh, size)

def eyebrow(s, text, x=0.8, y=0.9, color=GREEN):
    b = tb(s, x, y, 5.6, 0.25, text, 10.5, color, True)
    for r in b.text_frame.paragraphs[0].runs: r.font._element.set('spc', '150')
    return b

def headline(s, a, b, x=0.8, y=1.25, w=6.0, h=2.0, size=34, dark=False, italic=False, hl=LEAF):
    return tb(s, x, y, w, h, [[(a, {'color': 'FFFFFF' if dark else DEEP}), (b, {'color': hl, 'italic': italic})]], size, DEEP, True, spacing=0.98)

def kicker(s, text, x, y, w, size=14, color=SMOKE):
    return tb(s, x, y, w, 1.0, text, size, color, spacing=1.12)

def mintsq(s, x, y, d, ic=None, num=None, fill=MINT, col='2E7D4F'):
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, d, d, fill, radius=0.18)
    if ic: icon(s, ic, x + d * 0.22, y + d * 0.22, d * 0.56, col)
    if num is not None: tb(s, x, y, d, d, str(num), 12, DEEP, True, C, M)

def chip_row(s, x, y, w, h, ic, label, line=LINE, ink=DEEP, fill='FFFFFF', size=10.5):
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line, lw=1, radius=0.2)
    mintsq(s, x + 0.08, y + (h - 0.32) / 2, 0.32, ic, fill=MINT if line == LINE else TERRA_BG, col='2E7D4F' if line == LINE else 'D38862')
    tb(s, x + 0.5, y, w - 0.58, h, label, size, ink, True, anchor=M)

def chainlink(s, x, y):
    for dx in (0, 0.16):
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x + dx, y, 0.22, 0.14, None, LEAF, lw=1.75, radius=0.5)

def notes(s, text, add=True):
    tf = s.notes_slide.notes_text_frame; tf.text = (tf.text + '\n\n' if add and tf.text else '') + text

def two_tone_title(s, eb, a, b, dark=False):
    """Restyle an existing slide's eyebrow and title in place."""
    set_text(at(s, 0.83), eb)
    t = title(s); set_two(t, a, b)
    runs = [r for p in t.text_frame.paragraphs for r in p.runs]
    runs[0].font.color.rgb = rgb('FFFFFF' if dark else DEEP); runs[-1].font.color.rgb = rgb(LEAF)

# ---------------- 2 · problem (owner's slide): section number only ----------------
set_text(at(O[2], 0.83), '01  |  THE PROBLEM')

# ---------------- 3 · the gap ----------------
s = O[3]; reset(s)
pic(s, ILL + 'hero_Rural_people_standing_on.png', 13.333 - 6.6, 0, 6.6, 7.5)
eyebrow(s, '01  |  THE GAP')
headline(s, 'Help exists. ', 'Half of poor families get none of it.', w=5.7, h=2.0, size=34)
bar(s, 0.83, 3.3)
for k, (num, lab, col) in enumerate([('$9.3 B', 'a year on social security', GREEN), ('95', 'programmes, each with its own rules', GREEN),
                                     ('53.9%', 'of poor families get none', TERRA_INK)]):
    x = 0.8 + k * 1.95
    tb(s, x, 3.65, 1.85, 0.55, num, 26, col, True)
    tb(s, x, 4.25, 1.75, 0.8, lab, 11, SMOKE)
kicker(s, 'Many never learn that a programme exists, or whether they qualify.', 0.8, 5.35, 5.6, 15)
place_sources(s, w=5.7)
for sh in s.shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith('Sources'):
        set_text(sh, sh.text_frame.text.strip() + ' Photo: Afifa Afrin, CC BY-SA 4.0, Wikimedia Commons.'); set_size(sh, 7.5)
notes(s, 'Say: Bangladesh spends $9.3 billion a year on 95 programmes. Yet half of poor families get nothing. Often they simply never find out.')

# ---------------- 4 · who must be reached ----------------
s = O[4]; reset(s)
pic(s, ILL + 'map_bangladesh.png', 8.75, 0.35, 6.8 * 435 / 686, 6.8)
eyebrow(s, '01  |  WHO WE MUST REACH')
headline(s, 'Built for people who ', 'read little and are rarely online.', w=7.4, h=1.6, size=32)
bar(s, 0.83, 2.85)
for k, (num, lab) in enumerate([('1 in 4', 'people aged 7+ cannot read'), ('4 in 10', 'did not go online in three months'),
                                ('48%', 'of rural households are online (urban 62%)'), ('41%', 'of women own a smartphone (men 50%)')]):
    x = 0.8 + (k % 2) * 3.6; y = 3.2 + (k // 2) * 1.15
    tb(s, x, y, 3.4, 0.55, num, 28, GREEN, True)
    tb(s, x, y + 0.58, 3.3, 0.45, lab, 11.5, SMOKE)
connector(s, 0.8, 4.28, 7.6, 4.28, LINE, 0.75)
kicker(s, 'So the design is voice first, needs no forms, welcomes a helper, and has a feature-phone path.', 0.8, 5.65, 7.0, 14, DEEP)
place_sources(s, w=7.6)

# ---------------- 5 · comparison ----------------
s = O[5]
tbl_el = next(sh for sh in s.shapes if sh.has_table)
reset_keep = tbl_el._element; tbl_el._element.getparent().remove(reset_keep)
reset(s); s.shapes._spTree.append(reset_keep)
tbl = next(sh for sh in s.shapes if sh.has_table)
tbl.left, tbl.top, tbl.width = Inches(0.8), Inches(2.6), Inches(11.73)
for i_, row_ in enumerate(tbl.table.rows): row_.height = Inches(0.42 if i_ == 0 else 0.5)
pic(s, ILL + 'access_landscape.png', 8.95, 0.15, 4.25, 4.25 * 396 / 736)
eyebrow(s, '01  |  WHY EXISTING CHANNELS FALL SHORT')
headline(s, 'Others need a form or a field worker. ', 'We start from your story.', w=8.0, h=1.4, size=28)
t = tbl.table
for r in range(len(t.rows)):
    for c in range(len(t.columns)):
        cell = t.cell(r, c); ours = r == len(t.rows) - 1
        cell.fill.solid(); cell.fill.fore_color.rgb = rgb(PAGE if r == 0 else (MINT if ours else 'FFFFFF'))
        for p in cell.text_frame.paragraphs:
            for run in p.runs:
                run.font.color.rgb = rgb(GREEN if r == 0 else DEEP); run.font.size = Pt(10 if r == 0 else 11)
                run.font.bold = r == 0 or c == 0 or ours
place_sources(s, w=10.5)

# ---------------- 6 · decision boundary (dark, owner keeps dark slides dark) ----------------
two_tone_title(O[6], '02  |  OUR ANSWER', 'AI reads your story. ', 'It never decides your rights.', dark=True)
for r in at(O[6], 0.83).text_frame.paragraphs[0].runs: r.font.color.rgb = rgb(LEAF)

# ---------------- 7 · live demo ----------------
s = O[7]; reset(s)
pic(s, ILL + 'human_problem.png', 6.95, 0.75, 6.1, 6.1 * 913 / 1004)
eyebrow(s, '02  |  LIVE DEMO · ANDROID APP')
headline(s, 'Rahima asks for help. ', 'Watch what it does.', w=6.0, h=1.7, size=32)
bar(s, 0.83, 3.0)
for k, t_ in enumerate(['She says: “My husband died. I have three children. What help can I get?”',
                        'The app asks: “What is your monthly income?”',
                        'She says “about 800 taka”: under Tk 12,000 a year',
                        'Widow allowance: may be eligible · 2 documents · Union office']):
    y = 3.35 + k * 0.76
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.8, y, 5.9, 0.64, 'FFFFFF', LINE, lw=1, radius=0.22)
    mintsq(s, 0.9, y + 0.12, 0.4, num=k + 1)
    tb(s, 1.42, y, 5.2, 0.64, t_, 11.5, DEEP, k == 3, anchor=M)
place_sources(s, w=6.0)

# ---------------- 8 · recap (owner's dark slide) ----------------
set_text(at(O[8], 0.83), '02  |  WHAT JUST HAPPENED')

# ---------------- 9 · evidence ----------------
two_tone_title(O[9], '02  |  EVIDENCE', 'Typed questions removed ', 'every false “eligible”.')

# ---------------- 10 · inclusion ----------------
two_tone_title(O[10], '03  |  INCLUSION', 'Built for someone who has ', 'never used an app like this')
set_size(title(O[10]), 26)

# ---------------- 11 · trust ----------------
s = O[11]; reset(s)
eyebrow(s, '03  |  TRUST')
headline(s, 'No AI should be the authority ', 'on public-benefit rules.', w=6.6, h=1.7, size=30)
bar(s, 0.83, 2.95)
kicker(s, 'A person approves every programme before a citizen, or the AI, ever sees it.', 0.8, 3.2, 6.4, 14)
for k, (ic, h, d) in enumerate([('LuLandmark', 'Source', 'approved .gov.bd pages'), ('LuDownload', 'Scraper', 'proposes a record'),
                                ('LuUserCheck', 'Moderator', 'edits or rejects'), ('LuBadgeCheck', 'Administrator', 'verifies, separately')]):
    x = 0.8 + k * 1.66
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, 4.35, 1.45, 1.6, 'FFFFFF', LINE, lw=1, radius=0.1)
    mintsq(s, x + 0.47, 4.52, 0.5, ic)
    tb(s, x + 0.05, 5.12, 1.35, 0.3, h, 11, DEEP, True, C)
    tb(s, x + 0.05, 5.42, 1.35, 0.45, d, 9.5, SMOKE, False, C)
    if k < 3: chainlink(s, x + 1.43, 5.08)
tb(s, 7.75, 1.2, 5.0, 0.3, 'Highest confidence a citizen can see', 11, GREEN, True)
fit_pic(s, 'assets/charts_v21/trust_ceiling.png', 7.6, 1.55, 5.4, 3.3)
tb(s, 7.75, 5.05, 5.0, 1.4, [[('Today nothing is officer-verified, so no answer can look more than 75/100 certain.', {'bold': True, 'color': DEEP, 'size': 13})],
                            [('The two largest allowances will be verified first (Q1 2027).', {'color': SMOKE, 'size': 11.5})]], 12, spacing=1.1)
place_sources(s, w=10.5)

# ---------------- 12 · architecture ----------------
s = O[12]; reset(s)
eyebrow(s, '03  |  ARCHITECTURE AND SECURITY')
headline(s, 'One decision core, ', 'today and on PayNext.', w=11.0, h=0.8, size=30)
bar(s, 0.83, 2.0)
for k, (ic, h, tag, d) in enumerate([('LuSparkles', 'Understand', 'MODEL', 'Jev turns words into typed facts; identifiers removed first'),
                                     ('LuScale', 'Decide', 'CODE', 'Every approved rule, run in code. No text input.'),
                                     ('LuShieldCheck', 'Explain', 'MODEL + CHECK', 'Wording from a fixed plan; a verifier fails closed')]):
    x = 0.8 + k * 4.0
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, 2.35, 3.55, 1.95, 'FFFFFF', LINE, lw=1, radius=0.08)
    mintsq(s, x + 0.22, 2.55, 0.55, ic)
    tb(s, x + 0.92, 2.52, 2.5, 0.35, h, 15, DEEP, True)
    tb(s, x + 0.92, 2.86, 2.5, 0.25, tag, 9, GREEN, True)
    tb(s, x + 0.22, 3.3, 3.15, 0.9, d, 11, SMOKE)
    if k < 2: chainlink(s, x + 3.54, 3.25)
for k, (lab, txt, col) in enumerate([('TODAY', 'One cloud runtime · Turso / libSQL database · Firebase sign-in, scrypt PINs · hash-chained audit log', GREEN),
                                     ('TARGET · PAYNEXT', 'DC Dhaka + DR Jashore, 142 km apart · WAF, DMZ, server-farm firewall, private MZ · Kubernetes, MySQL InnoDB, Vault', GREEN)]):
    x = 0.8 + k * 6.0
    tb(s, x, 4.65, 5.5, 0.25, lab, 10, col, True)
    tb(s, x, 4.95, 5.5, 1.0, txt, 12.5, DEEP, spacing=1.15)
connector(s, 6.55, 4.65, 6.55, 5.95, LINE, 1)
tb(s, 0.8, 6.15, 11.5, 0.4, 'PayNext\'s facility is PCI DSS certified; that standard covers card data, which this app does not handle.', 10, SMOKE)
place_sources(s, w=10.5)
notes(s, 'Migration phase: [X of 6, TO CONFIRM]. Team–PayNext relationship: [TO STATE].')

# ---------------- 13 · status ----------------
shot = None
for sl in prs.slides:
    if any(sh.has_text_frame and sh.text_frame.text.strip() == 'Four screens, from question to plan' for sh in sl.shapes):
        ph = sorted([sh for sh in sl.shapes if sh.shape_type == 13 and inch(sh.height) > 1.5], key=lambda p: p.left)
        if len(ph) >= 3: shot = ph[2].image.blob
s = O[13]; reset(s)
eyebrow(s, '04  |  STATUS')
headline(s, 'Live on Android, ', 'in a controlled release.', w=9.0, h=0.8, size=28)
bar(s, 0.83, 2.0)
tb(s, 0.8, 2.35, 4.0, 0.25, 'LIVE TODAY', 10, GREEN, True)
for k, (ic, lab) in enumerate([('LuMic', 'Ask by voice'), ('LuMessageCircle', 'Say what happened'), ('LuScale', 'Check rule by rule'),
                               ('LuInfo', 'See why'), ('LuFileCheck', 'Documents and office'), ('LuBookOpen', 'Save and track')]):
    chip_row(s, 0.8 + (k % 3) * 2.62, 2.7 + (k // 3) * 0.62, 2.5, 0.5, ic, lab)
tb(s, 0.8, 4.1, 4.0, 0.25, 'NOT YET', 10, TERRA_INK, True)
for k, (ic, lab) in enumerate([('LuUsers', 'Operator mode'), ('LuPhoneCall', 'USSD gateway'), ('LuBadgeCheck', 'Officer verification'), ('LuUndo2', 'Appeal path')]):
    chip_row(s, 0.8 + (k % 2) * 2.62, 4.45 + (k // 2) * 0.62, 2.5, 0.5, ic, lab, line=TERRA_LINE)
tb(s, 6.35, 4.35, 2.6, 0.7, '59', 40, GREEN, True)
tb(s, 6.35, 5.1, 2.6, 0.9, 'services listed, each linked to its .gov.bd source', 11.5, DEEP)
if shot:
    open('assets/_v34_android.png', 'wb').write(shot)
    im = Image.open('assets/_v34_android.png'); H = 5.6; W = H * im.size[0] / im.size[1]
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 10.05 - 0.08, 0.95 - 0.08, W + 0.16, H + 0.16, DEEP, radius=0.07, shadow=True)
    pic(s, 'assets/_v34_android.png', 10.05, 0.95, W, H)
place_sources(s, w=8.8)
notes(s, 'Fill from Play Console before Jakarta: real users since [DATE] (team accounts excluded), eligibility checks run, revenue to date '
         'and from whom. Confirm the Play release track matches "controlled release". Open launch follows officer verification.')

# ---------------- 14 · business model ----------------
s = O[14]; reset(s)
pic(s, ILL + 'access_landscape.png', 7.9, 4.25, 5.43, 5.43 * 396 / 736)
eyebrow(s, '04  |  BUSINESS MODEL')
headline(s, 'Citizens never pay. ', 'Institutions do.', w=6.8, h=1.6, size=34)
bar(s, 0.83, 2.75)
for k, (num, lab, rev) in enumerate([('95', 'programmes, run by several ministries', 'Licence: a verified front door to their programmes'),
                                     ('9,500+', 'Digital Centres', 'Per-seat licence for assisted use'),
                                     ('4,554', 'Union Parishads', 'Budget-transparency module (built, not launched)')]):
    y = 3.1 + k * 0.95
    tb(s, 0.8, y, 1.8, 0.8, num, 26, GREEN, True, anchor=M)
    tb(s, 2.65, y + 0.05, 4.9, 0.75, [[(lab, {'bold': True, 'size': 13, 'color': DEEP})], [(rev, {'size': 11, 'color': SMOKE})]], 11, anchor=M)
    if k < 2: connector(s, 0.8, y + 0.88, 7.4, y + 0.88, LINE, 0.75)
kicker(s, 'Also: donor-funded verification. No willingness-to-pay study yet.', 0.8, 6.0, 6.6, 11)
tb(s, 8.3, 1.3, 4.6, 0.85, '9 million', 44, GREEN, True)
tb(s, 8.3, 2.2, 4.4, 1.2, 'people receive the two largest allowances, old-age and widow. We verify these two first.', 13, DEEP, spacing=1.12)
place_sources(s, w=7.0)
notes(s, 'Number of ministries and divisions running the 95 programmes: [N, TO CONFIRM]. Once prices exist, say one total: "Paying market at list price: Tk [X] a year."')

# ---------------- 15 · roadmap ----------------
s = O[15]; reset(s)
pic(s, ILL + 'river_podium_soft.png', 7.6, 4.2, 5.7, 5.7 * 941 / 1672)
eyebrow(s, '04  |  ROADMAP AND SCALE')
headline(s, 'Trust first, then reach, ', 'then a second country.', w=11.0, h=0.8, size=30)
bar(s, 0.83, 2.0)
connector(s, 1.0, 3.12, 12.3, 3.12, LEAF, 2)
for k, (q, h, d, col) in enumerate([('Q1 2027', 'Verify', 'Old-age and widow allowance verified by officers; operator mode for Digital Centres.', DEEP),
                                    ('Q2 2027', 'Pilot', 'A consented two-union pilot through a Digital Centre; task completion measured.', GREEN),
                                    ('Q3 2027', 'Reach', 'USSD through a telecom gateway; more programmes verified.', LEAF),
                                    ('Q4 2027', 'Scale', 'Open launch; a first rule pack for a second, Bangla-speaking market.', SAGE)]):
    x = 1.0 + k * 3.0
    tb(s, x - 0.05, 2.5, 2.6, 0.3, q, 12, GREEN, True)
    shape(s, MSO_SHAPE.OVAL, x, 2.96, 0.32, 0.32, col, 'FFFFFF', lw=2)
    tb(s, x - 0.05, 3.45, 2.7, 0.35, h, 15, DEEP, True)
    tb(s, x - 0.05, 3.85, 2.7, 1.0, d, 11, SMOKE)
kicker(s, 'Beyond Bangladesh, the evidence contract and the rule engine stay the same. Each country adds a rule pack and a language pack.',
       0.8, 5.25, 6.9, 14, DEEP)
place_sources(s, w=7.0)
notes(s, 'Targets to confirm: number of programmes verified each quarter, pilot users, and the named second market.')

# ---------------- 16 · team ----------------
s = O[16]; reset(s)
eyebrow(s, '05  |  TEAM')
headline(s, 'Who builds it, ', 'and who owns it.', w=11.0, h=0.8, size=30)
bar(s, 0.83, 2.0)
for k in range(4):
    x = 1.0 + k * 3.0
    shape(s, MSO_SHAPE.OVAL, x + 0.55, 2.45, 1.4, 1.4, MINT)
    icon(s, 'LuUser', x + 0.95, 2.85, 0.6, '2E7D4F')
    tb(s, x, 4.0, 2.5, 0.35, '[Name]', 14, DEEP, True, C)
    tb(s, x, 4.35, 2.5, 0.35, '[Role]', 11, SMOKE, False, C)
for k, lab in enumerate(['Entrant', 'IP owner', 'Relationship to PayNext']):
    x = 0.8 + k * 4.0
    connector(s, x, 5.2, x + 3.6, 5.2, LINE, 0.75)
    tb(s, x, 5.3, 3.6, 0.3, lab, 10, GREEN, True)
    tb(s, x, 5.62, 3.6, 0.4, '[to add]', 13, SMOKE)
place_sources(s, w=10.5)

prs.save(OUT); print('saved', OUT, len(prs.slides))
