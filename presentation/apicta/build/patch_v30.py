# v3.0 from the owner's v2.5 (Downloads copy, 103 slides), implementing the judge-panel review of 2 Dec 2026.
#   input : Nagorik-Shathi-APICTA-2026 v2.5 (owner).pptx   (copy of the owner's Downloads file; never modified)
#   output: Nagorik-Shathi-APICTA-2026 v3.0.pptx
# Structure: a 17-slide main deck (about 9:20 with a live demo), an appendix divider, then Q&A appendix slides.
# Slides the review said to cut are removed. Slide numbers in comments are v2.5 (owner) positions ("S#").
# Facts still owed by the team are shown as [... PLACEHOLDER] / [... TO CONFIRM].
# Usage (from presentation/apicta): python build/charts_v21.py && node build/chart_shot.js && python build/patch_v30.py
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'patch_v24.py'), encoding='utf8').read().split('# =====')[0]
src = src.replace("SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.3.pptx', 'Nagorik-Shathi-APICTA-2026 v2.4.pptx'",
                  "SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.5 (owner).pptx', 'Nagorik-Shathi-APICTA-2026 v3.0.pptx'")
assert 'v3.0.pptx' in src
exec(compile(src, 'patch_v24_helpers', 'exec'))
TAG = 'AI where language is uncertain. Rules where rights must be exact.'


# ---------- text utilities ----------
def para_replace(s, old, new, whole=False):
    """Replace text inside one paragraph, keeping the first run's formatting. Returns True if found."""
    for sh in s.shapes:
        if not sh.has_text_frame: continue
        for p in sh.text_frame.paragraphs:
            t = ''.join(r.text for r in p.runs)
            if old in t and p.runs:
                p.runs[0].text = new if whole else t.replace(old, new)
                for r in p.runs[1:]: r.text = ''
                return True
    return False

def shape_text(s, old, new):
    """Replace the whole text of the shape whose text contains `old`."""
    for sh in s.shapes:
        if sh.has_text_frame and old in sh.text_frame.text:
            set_text(sh, new); return sh
    return None

def drop_shape(s, contains):
    for sh in list(s.shapes):
        if sh.has_text_frame and contains in sh.text_frame.text: remove(sh)

def eyebrow_add(s, suffix):
    e = at(s, 0.83)
    if suffix not in e.text_frame.text: set_text(e, e.text_frame.text.strip() + suffix)

def notes(s, text):
    s.notes_slide.notes_text_frame.text = text

# Strip internal self-audit phrases from every sources line (review section 4, item 5).
for s in prs.slides:
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().startswith('Sources'):
            for p in sh.text_frame.paragraphs:
                t = ''.join(r.text for r in p.runs)
                t2 = re.sub(r'\s*\((?:not checked)[^)]*\)', '', t)
                t2 = re.sub(r'\(([^()]*?);\s*not checked\)', r'(\1)', t2)
                if t2 != t and p.runs:
                    p.runs[0].text = t2
                    for r in p.runs[1:]: r.text = ''


# =====================================================================
# MAIN DECK
# =====================================================================
MAIN = []

# M1 · Title (S1): concrete tagline, category and entrant line
s = O[1]
set_text(by_id(s, 17), 'Tell us what happened. See which government support you may qualify for, and why.')
set_text(by_id(s, 18), 'HC-IC  |  [ENTRANT ORGANISATION PLACEHOLDER]  |  APICTA 2026  |  Bangladesh')
by_id(s, 18).width = Inches(7.5)
MAIN.append(s)

# M2 · Human hook (S8): dignified photo instead of the distress image
s = O[8]
old = by_id(s, 159); x, y, w, h = old.left, old.top, old.width, old.height; remove(old)
p = s.shapes.add_picture('assets/photos/The_koch_lady.jpg', x, y)
im = Image.open('assets/photos/The_koch_lady.jpg'); ar = im.size[0] / im.size[1]; box = w / h
p.width, p.height = w, h
if ar > box: c = (1 - box / ar) / 2; p.crop_left = p.crop_right = c
else: c = (1 - ar / box) / 2; p.crop_top = p.crop_bottom = c
set_text(by_id(s, 157), 'Photo: Ayman Nakib Badhan, CC BY-SA 4.0, Wikimedia Commons')
MAIN.append(s)

# M3 · Scale of the gap (from S11 and S13)
m3 = new_slide(O[8], 'THE GAP', '$9.3 billion of help a year. Half of poor families get none.',
               'Sources: Finance Division, Social Security Budget Report FY2025-26 (Tk 1,16,731 crore at Tk 125 = US$1; 95 programmes); '
               'CPD (2023) analysis of HIES 2022 data, as reported in the press (53.9% exclusion).', 'LuHandCoins')
for k, (num, lab, sub) in enumerate([('$9.3 B', 'a year for social security', 'Tk 1,16,731 crore, FY2025-26'),
                                     ('95', 'programmes', 'each with its own rules and office'),
                                     ('53.9%', 'of poor and vulnerable families', 'receive no social protection (HIES 2022)')]):
    x = 0.89 + k * 3.9
    card(m3, x, 2.1, 3.7, 3.1, DEEP if k == 2 else 'FFFFFF', None if k == 2 else LINE, radius=0.06)
    tb(m3, x + 0.3, 2.35, 3.2, 1.0, num, 48, LEAF if k == 2 else GREEN, True)
    tb(m3, x + 0.3, 3.45, 3.2, 0.7, lab, 16, 'FFFFFF' if k == 2 else DEEP, True)
    tb(m3, x + 0.3, 4.2, 3.2, 0.8, sub, 12, IVMUTED if k == 2 else SMOKE)
note(m3, 0.89, 5.55, 11.56, 0.85, 'Not knowing a programme exists, or whether you qualify, is one cause. That is the gap Nagorik Shathi closes.',
     'LuInfo', 13, MINT, None, DEEP, '2E7D4F')
MAIN.append(m3)

# M4 · Who must be reached (S9, S15, S16)
m4 = new_slide(m3, 'WHO MUST BE REACHED', 'Built for people who read little and are rarely online',
               'Sources: BBS Census 2022 (final), literacy aged 7+ 74.8%; BBS ICT Access and Use Survey, April to June 2026 (internet use 59.2%); '
               'BBS 2024-25 (households online: urban 61.6%, rural 48.2%; smartphone ownership: men 50.1%, women 40.6%).', 'LuUsers')
for k, (num, lab) in enumerate([('1 in 4', 'people aged 7+ cannot read'), ('4 in 10', 'did not go online in three months'),
                                ('48%', 'of rural households are online (urban 62%)'), ('41%', 'of women own a smartphone (men 50%)')]):
    x = 0.89 + (k % 2) * 3.55; y = 2.0 + (k // 2) * 2.05
    card(m4, x, y, 3.4, 1.85, 'FFFFFF', LINE, radius=0.06)
    tb(m4, x + 0.25, y + 0.2, 3.0, 0.8, num, 36, GREEN, True)
    tb(m4, x + 0.25, y + 1.05, 3.0, 0.7, lab, 13, DEEP, True)
shape(m4, MSO_SHAPE.ROUNDED_RECTANGLE, 8.15, 2.0, 4.3, 3.9, DEEP, radius=0.06)
tb(m4, 8.45, 2.2, 3.8, 0.3, 'SO THE DESIGN IS', 10, LEAF, True)
for k, (ic, t) in enumerate([('LuMic', 'Voice first, in Bangla'), ('LuMessageCircle', 'Say what happened, no forms'),
                             ('LuUsers', 'Works with a helper at a Digital Centre'), ('LuPhoneCall', 'A feature-phone path (USSD, simulated)')]):
    yy = 2.65 + k * 0.78
    disc(m4, ic, 8.45, yy, 0.5, LEAF)
    tb(m4, 9.1, yy, 3.2, 0.5, t, 13, 'FFFFFF', True, anchor=M)
MAIN.append(m4)

# M5 · Comparison (S18, S19): one table, myScheme added
m5 = new_slide(m4, 'WHY EXISTING CHANNELS FALL SHORT', 'Others need a form or a field worker. We start from your story.',
               'Sources: myscheme.gov.in (Government of India); MIT Solve listing for Haqdarshak; Family Card press coverage, March 2026; '
               'UNDP Bangladesh (2025) for 333 and Digital Centres. Comparison by the team.', 'LuScale')
HDR = ['', 'Input', 'Language', 'Who decides eligibility', 'Explains why', 'Works without a field worker']
ROWS5 = [['myScheme (India)', 'Profile form', 'English, Hindi', 'Scheme filters', 'Lists criteria', 'Yes'],
         ['Haqdarshak (India)', 'Agent interview', 'Via the agent', 'Agent with an app', 'Agent explains', 'No'],
         ['Family Card (Bangladesh)', 'Existing record', 'Bangla', 'Enrolment office', 'No', 'Only if enrolled'],
         ['333 / Digital Centres', 'Call or visit', 'Bangla', 'The operator', 'Varies by operator', 'No'],
         ['ChatGPT', 'Free text', 'Bangla, English', 'The model (can invent)', 'Yes, unchecked', 'Yes'],
         ['Nagorik Shathi', 'Your own words, or voice', 'Bangla, Banglish, English', "The programme's rules, in code", 'Rule by rule', 'Yes']]
tbl = m5.shapes.add_table(len(ROWS5) + 1, 6, Inches(0.89), Inches(2.0), Inches(11.56), Inches(4.4)).table
for c, wdt in enumerate([2.3, 1.75, 1.9, 2.2, 1.75, 1.66]): tbl.columns[c].width = Inches(wdt)
for r, row in enumerate([HDR] + ROWS5):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c); cell.text = val
        ours = r == len(ROWS5)
        cell.fill.solid(); cell.fill.fore_color.rgb = rgb(DEEP if r == 0 else (MINT if ours else ('FFFFFF' if r % 2 else CARD)))
        for pp in cell.text_frame.paragraphs:
            for rr in pp.runs:
                rr.font.name = F; rr.font.size = Pt(11 if r else 10.5); rr.font.bold = (r == 0 or c == 0 or ours)
                rr.font.color.rgb = rgb('FFFFFF' if r == 0 else DEEP)
        cell.margin_left = cell.margin_right = Inches(0.08); cell.vertical_anchor = M
MAIN.append(m5)

# M6 · The decision boundary (S20, S21, S50, S55, S56, S54)
m6 = new_slide(m5, 'THE ONE THING WE DO DIFFERENTLY', 'AI reads your story. It never decides your rights.',
               'Sources: src/modules/ai/conversation.service.ts (nine steps; models in two); docs/architecture/04 §4.1, §4.3; '
               'evaluation/results/jev-latest.md §4 (1,160 synthetic verdicts, same rule engine).', 'LuScale')
for k, (fill, ink, sub, head, items, ic) in enumerate([
        ('FFFFFF', DEEP, SMOKE, 'AI MAY', ['Read Bangla, English and Banglish', 'Ask typed questions, with "not stated" allowed', 'Word the reply, which a verifier then checks'], 'LuSparkles'),
        (DEEP, 'FFFFFF', IVMUTED, 'AI MAY NEVER', ['Set an amount or a deadline', 'Apply a programme rule', 'Give a verdict'], 'LuScale')]):
    x = 0.89 + k * 5.85
    card(m6, x, 1.95, 5.7, 2.75, fill, LINE if k == 0 else None, radius=0.06)
    icon(m6, ic, x + 0.3, 2.2, 0.42, '2E7D4F' if k == 0 else '5CB87E')
    tb(m6, x + 0.9, 2.2, 4.5, 0.42, head, 18, ink, True, anchor=M)
    for j, t in enumerate(items):
        icon(m6, 'LuCheck' if k == 0 else 'LuX', x + 0.35, 2.92 + j * 0.55, 0.26, '2E7D4F' if k == 0 else 'D38862')
        tb(m6, x + 0.8, 2.85 + j * 0.55, 4.7, 0.4, t, 13.5, ink, anchor=M)
card(m6, 0.89, 4.9, 11.56, 1.75, MINT, None, radius=0.08, shadow=False)
tb(m6, 1.15, 5.0, 7.6, 1.55, [[('When the AI is unsure, it asks the citizen.', {'bold': True, 'size': 17, 'color': DEEP})],
                             [('Jev, our understanding layer, turns a message into typed facts with a confidence. Below 0.90 it asks; '
                               'the rule engine has no text input. Models touch 2 of the 9 steps.', {'size': 11.5, 'color': SMOKE})]], 12, anchor=M)
tb(m6, 8.9, 5.0, 3.4, 0.9, [[('14 → 0', {'bold': True, 'size': 34, 'color': GREEN})]], 34, align=C, anchor=M)
tb(m6, 8.9, 5.85, 3.4, 0.7, 'false "you may be eligible" verdicts in 1,160 synthetic tests', 10.5, DEEP, True, C)
MAIN.append(m6)

# M7 · Live demo
m7 = new_slide(m6, 'LIVE DEMO · ANDROID APP', 'Rahima, a widow in Rangpur, asks for help',
               'Demo persona from the seeded test data (ONBOARDING-REPORT §3). Plan B: local build. Plan C: recorded video.', 'LuSmartphone')
STEPS7 = [('She speaks', 'In Bangla: "My husband died, I have three children, my income is very low."'),
          ('Jev reads', 'Widowed, three children, low income. Age not stated, so it asks.'),
          ('Rules decide', 'Widow allowance: may be eligible. Each condition shown met or missing.'),
          ('She acts', 'Two documents to bring, the Union office, a saved plan.')]
for k, (h, d) in enumerate(STEPS7):
    x = 0.89 + k * 2.92
    numdot(m7, x + 0.3, 2.3, k + 1, 0.5, GREEN, 14)
    tb(m7, x, 2.75, 2.75, 0.4, h, 16, DEEP, True)
    tb(m7, x, 3.2, 2.7, 1.3, d, 12, SMOKE)
    if k < 3: icon(m7, 'LuArrowRight', x + 2.6, 2.18, 0.26, '5CB87E')
note(m7, 0.89, 5.0, 11.56, 1.1, 'Watch for: the question it asks when a fact is missing, and the reason shown beside every verdict.', 'LuEye', 14,
     MINT, None, DEEP, '2E7D4F')
notes(m7, 'LIVE DEMO, 2:10. Plan A: the Android app on the presenter phone, mirrored. Plan B: local build on the laptop with the seeded '
          'Rahima persona and no network. Plan C: recorded screen video of the same run, kept on the desktop. Switch to C after 20 '
          'seconds of any failure. After the demo, show the worked-example slide as the recap.')
MAIN.append(m7)

# M8 · Demo recap (S24)
MAIN.append(O[24])

# M9 · Evidence (S79, S81, S82, S56)
m9 = new_slide(O[24], 'EVIDENCE', 'The boundary holds: no false "eligible" verdicts',
               'Sources: evaluation/results/jev-latest.md §1 and §4 (116 synthetic messages, 1,160 verdicts, same rule engine and 10 programmes '
               'in every arm); evaluation/results/latest.md (500 queries).', 'LuFlaskConical')
card(m9, 0.89, 1.95, 6.2, 4.3, 'FFFFFF', LINE, radius=0.04)
tb(m9, 1.1, 2.05, 5.8, 0.6, [[('False "you may be eligible" verdicts', {'bold': True, 'size': 13, 'color': DEEP})],
                             [('1,160 synthetic verdicts, same rule engine', {'size': 10, 'color': SMOKE})]], 10)
for k, (lab, v, col) in enumerate([('Keyword patterns', 14, TERRA), ('LLM, free extraction', 6, TERRA), ('Typed questions (Jev)', 0, GREEN)]):
    cx = 1.5 + k * 1.95; bh = 2.0 * v / 14
    if v: shape(m9, MSO_SHAPE.RECTANGLE, cx, 5.25 - bh, 1.1, bh, col)
    else: shape(m9, MSO_SHAPE.RECTANGLE, cx, 5.21, 1.1, 0.04, col)
    tb(m9, cx - 0.3, 5.25 - bh - 0.45, 1.7, 0.4, str(v), 22, DEEP, True, C)
    tb(m9, cx - 0.35, 5.35, 1.8, 0.6, lab, 10, DEEP, True, C)
for k, (num, lab) in enumerate([('79% → 99%', 'precision of the same LLM, once asked typed questions'),
                                ('86.6%', 'right programme in the top 3 (500 queries)'),
                                ('587 ms · $0.00016', 'understanding time (p95) and cost per turn')]):
    y = 1.95 + k * 1.47
    card(m9, 7.3, y, 5.15, 1.32, 'FFFFFF', LINE, radius=0.06)
    tb(m9, 7.55, y + 0.12, 4.7, 0.6, num, 24, GREEN, True)
    tb(m9, 7.55, y + 0.72, 4.7, 0.5, lab, 11.5, DEEP, True)
note(m9, 0.89, 6.35, 11.56, 0.42, 'All test data is synthetic and labelled by one person: it shows consistency, not field accuracy.', 'LuTriangleAlert', 10.5)
MAIN.append(m9)

# M10 · Inclusion (S41), with a screen-reader line
s = O[41]
shape_text(s, 'Honest limit', 'Blind or low-vision: answers read aloud; TalkBack support [STATUS TO CONFIRM]. Not yet tested with low-literacy users.')
MAIN.append(s)

# M11 · Trust (S45 line, S46, S47)
m11 = new_slide(O[41], 'TRUST', 'No AI should be the authority on public-benefit rules',
                'Sources: docs/architecture/01 §1.6, §1.8; src/modules/ai/confidence.ts; internal status note, 30 Nov 2026 (59 services, 0 officer-verified).', 'LuShieldCheck')
for k, (ic, h, d, col) in enumerate([('LuLandmark', 'Sources', 'approved .gov.bd pages', SAGE), ('LuDownload', 'Scraper proposes', 'a candidate record', SAGE),
                                     ('LuUserCheck', 'Moderator edits', 'or rejects', GREEN), ('LuBadgeCheck', 'Administrator', 'verifies, separately', GREEN)]):
    x = 0.89 + k * 1.7
    disc(m11, ic, x + 0.45, 2.1, 0.6, col)
    tb(m11, x, 2.8, 1.5, 0.3, h, 11.5, DEEP, True, C)
    tb(m11, x, 3.1, 1.5, 0.45, d, 10, SMOKE, False, C)
    if k < 3: icon(m11, 'LuArrowRight', x + 1.45, 2.27, 0.24, '5CB87E')
card(m11, 0.89, 3.85, 6.6, 1.05, MINT, None, radius=0.1, shadow=False)
tb(m11, 1.1, 3.85, 6.2, 1.05, 'Nothing the scraper finds reaches a citizen, or the AI, until a person approves it.', 13.5, DEEP, True, anchor=M)
card(m11, 7.75, 1.95, 4.7, 4.75, 'FFFFFF', LINE, radius=0.04)
tb(m11, 7.95, 2.05, 4.3, 0.3, 'Highest confidence a citizen can see', 12, GREEN, True)
fit_pic(m11, 'assets/charts_v21/trust_ceiling.png', 7.85, 2.4, 4.5, 3.2)
tb(m11, 7.95, 5.7, 4.3, 0.9, 'Today no record is officer-verified, so no answer can look more than 75/100 certain. The safeguard is already working.', 10.5, DEEP, True)
note(m11, 0.89, 5.15, 6.6, 1.5, '59 services are listed, each linked to its .gov.bd source. Officer verification has not started; the two largest '
     'allowances, covering 9 million people, are verified first.', 'LuInfo', 11, TERRA_BG, TERRA_LINE, TERRA_INK)
MAIN.append(m11)

# M12 · Architecture: today vs target (S51, S73)
m12 = new_slide(m11, 'ARCHITECTURE AND SECURITY', 'One decision core, today and on PayNext',
                'Sources: docs/architecture/01 §1.1, §1.10; 07 §7.1; 08 §8.4 (migration phases). PayNext DC (Dhaka) and DR (Jashore): product owner, 2 Dec 2026.', 'LuLayers')
for k, (band, badge, d, col) in enumerate([('Understand', 'MODEL', 'Jev: typed facts with confidence; identifiers removed first', LEAF),
                                           ('Decide', 'CODE', 'Rule engine: every rule of every programme; no text input', DEEP),
                                           ('Explain', 'MODEL + CHECK', 'Wording from a fixed plan; a verifier fails closed to a template', GREEN)]):
    y = 2.0 + k * 1.05
    shape(m12, MSO_SHAPE.ROUNDED_RECTANGLE, 0.89, y, 6.3, 0.9, 'FFFFFF', LINE, radius=0.15)
    shape(m12, MSO_SHAPE.ROUNDED_RECTANGLE, 0.89, y, 0.12, 0.9, col)
    tb(m12, 1.15, y + 0.08, 2.0, 0.35, band, 15, DEEP, True)
    chip(m12, 1.15, y + 0.48, 1.45 if k < 2 else 1.75, 0.3, badge, col, None, 'FFFFFF', 8.5, radius=0.5)
    tb(m12, 3.2, y, 3.85, 0.9, d, 11, SMOKE, anchor=M)
for k, (head, items, fill, ink) in enumerate([
        ('TODAY', ['One cloud runtime (web, API, admin)', 'Turso / libSQL database', 'Firebase sign-in, scrypt PINs', 'Hash-chained audit log'], 'FFFFFF', DEEP),
        ('TARGET · PAYNEXT', ['DC Dhaka + DR Jashore, 142 km apart', 'WAF, DMZ, server-farm firewall, private MZ', 'Kubernetes, MySQL InnoDB, Vault', 'Migration: phase [X TO CONFIRM] of 6'], DEEP, 'FFFFFF')]):
    x = 7.4 + k * 2.55
    card(m12, x, 2.0, 2.45, 4.0, fill, LINE if k == 0 else None, radius=0.06)
    tb(m12, x + 0.18, 2.12, 2.1, 0.3, head, 10, GREEN if k == 0 else LEAF, True)
    for j, t in enumerate(items): tb(m12, x + 0.18, 2.55 + j * 0.85, 2.15, 0.8, t, 11, ink)
note(m12, 0.89, 6.15, 11.56, 0.5, 'PayNext\'s facility is PCI DSS certified; that standard covers card data, which this app does not handle. [TEAM–PAYNEXT RELATIONSHIP TO STATE]',
     'LuInfo', 10)
MAIN.append(m12)

# M13 · Status and traction (S28, S87, S88)
m13 = new_slide(m12, 'STATUS AND TRACTION', 'Live on Android, in a controlled release',
                'Sources: docs/play-store/listing.md (v1.0.3); internal status note, 30 Nov 2026; Google Play Console [DATE TO CONFIRM].', 'LuTrendingUp')
card(m13, 0.89, 1.95, 5.6, 2.3, 'FFFFFF', LINE, radius=0.05)
tb(m13, 1.1, 2.05, 5.2, 0.3, 'LIVE ON ANDROID TODAY', 10, GREEN, True)
tb(m13, 1.1, 2.4, 5.2, 1.8, 'Ask in your own words or by voice · check eligibility rule by rule · see why · documents and office · save and track', 14, DEEP, True)
card(m13, 0.89, 4.4, 5.6, 1.9, CARD, LINE, radius=0.05)
tb(m13, 1.1, 4.5, 5.2, 0.3, 'NOT YET', 10, TERRA_INK, True)
tb(m13, 1.1, 4.85, 5.2, 1.4, 'Operator mode for Digital Centres · USSD gateway · officer verification · appeal path after a "no"', 13, DEEP)
for k, (num, lab) in enumerate([('59', 'services listed, each linked to its .gov.bd source'), ('[N]', 'real users since [DATE], team accounts excluded'),
                                ('[N]', 'eligibility checks run'), ('[BDT]', 'revenue to date, and from whom')]):
    x = 6.75 + (k % 2) * 2.88; y = 1.95 + (k // 2) * 2.2
    card(m13, x, y, 2.75, 2.05, 'FFFFFF', LINE, radius=0.06)
    tb(m13, x + 0.2, y + 0.2, 2.4, 0.7, num, 30, GREEN, True)
    tb(m13, x + 0.2, y + 0.95, 2.4, 1.0, lab, 11, DEEP, True)
note(m13, 0.89, 6.42, 11.56, 0.35, 'Open launch follows officer verification of the first programmes. [PLAY CONSOLE FIGURES PLACEHOLDER]', 'LuInfo', 10)
MAIN.append(m13)

# M14 · Business model and paying market (S92, S95, S97, S98)
m14 = new_slide(m13, 'BUSINESS MODEL AND MARKET', 'Citizens never pay. Institutions do.',
                'Sources: SNG-WOFI country profile (OECD/UCLG) for 4,554 Union Parishads; UNDP Bangladesh (2025) for 9,500+ Digital Centres; '
                'Finance Division, SS Budget Report FY2025-26 (95 programmes; 61 lakh old-age and 29 lakh widow allowance recipients).', 'LuWallet')
for k, (num, lab, rev) in enumerate([('95', 'programme owners', 'Licence: a verified front door for their programmes'),
                                     ('4,554', 'Union Parishads', 'Fee for the budget-transparency module'),
                                     ('9,500+', 'Digital Centres', 'Per-seat assisted-use licence')]):
    y = 1.95 + k * 1.2
    card(m14, 0.89, y, 7.0, 1.08, 'FFFFFF', LINE, radius=0.08)
    tb(m14, 1.1, y, 1.9, 1.08, num, 26, GREEN, True, anchor=M)
    tb(m14, 3.05, y + 0.1, 4.7, 0.9, [[(lab, {'bold': True, 'size': 13.5, 'color': DEEP})], [(rev, {'size': 11, 'color': SMOKE})]], 11, anchor=M)
tb(m14, 0.89, 5.6, 7.0, 0.5, 'Also: donor-funded verification of partner programmes. Prices: [PRICE PLACEHOLDER]. No willingness-to-pay study yet.', 10.5, SMOKE)
shape(m14, MSO_SHAPE.ROUNDED_RECTANGLE, 8.15, 1.95, 4.3, 4.7, DEEP, radius=0.06)
tb(m14, 8.4, 2.1, 3.8, 0.3, 'IMPACT REACH', 10, LEAF, True)
tb(m14, 8.4, 2.5, 3.8, 0.9, '9 million', 38, 'FFFFFF', True)
tb(m14, 8.4, 3.45, 3.8, 1.2, 'people receive the two largest allowances, old-age and widow. We verify these two programmes first.', 12, IVMUTED)
tb(m14, 8.4, 4.85, 3.8, 1.6, [[('Free for citizens, no ads. ', {'bold': True, 'color': 'FFFFFF'}),
                              ('No fee between a citizen and their entitlement.', {'color': IVMUTED})]], 12)
MAIN.append(m14)

# M15 · Roadmap and scale (S99 + new)
m15 = new_slide(m14, 'ROADMAP AND SCALE', 'Trust first, then reach, then a second country',
                'Sources: docs/architecture/08 §8.4; ONBOARDING-REPORT §8.3. Quarter targets are proposed and to be confirmed by the team.', 'LuRoute')
for k, (q, h, d) in enumerate([('Q1 2027', 'Verify', 'Old-age and widow allowance officer-verified; operator mode for Digital Centres; [TARGET TO CONFIRM]'),
                               ('Q2 2027', 'Pilot', 'Consented 2-union pilot through a Digital Centre: [N] users, task completion measured'),
                               ('Q3 2027', 'Reach', 'USSD through a telecom gateway; [N] programmes verified'),
                               ('Q4 2027', 'Scale', 'Open launch; first rule pack for [NEXT MARKET PLACEHOLDER]')]):
    x = 0.89 + k * 2.92
    chip(m15, x, 1.98, 2.78, 0.42, q, [DEEP, GREEN, LEAF, SAGE][k], None, 'FFFFFF', 11, radius=0.5)
    card(m15, x, 2.55, 2.78, 2.3, 'FFFFFF', LINE, radius=0.06)
    tb(m15, x + 0.2, 2.68, 2.4, 0.35, h, 16, DEEP, True)
    tb(m15, x + 0.2, 3.1, 2.4, 1.7, d, 11, SMOKE)
card(m15, 0.89, 5.05, 11.56, 1.6, MINT, None, radius=0.08, shadow=False)
tb(m15, 1.15, 5.12, 11.0, 1.45, [[('Beyond Bangladesh: ', {'bold': True, 'size': 14, 'color': DEEP}),
                                  ('the evidence contract and rule engine stay the same; each country adds a rule pack and a language pack. '
                                   'Any APICTA economy with means-tested programmes is a candidate.', {'size': 13, 'color': DEEP})]], 13, anchor=M)
MAIN.append(m15)

# M16 · Team and IP
m16 = new_slide(m15, 'TEAM AND OWNERSHIP', 'Who builds it, and who owns it',
                'Sources: [TEAM TO SUPPLY]. APICTA eligibility: locally registered company, at least 51% local ownership and 51% of development in Bangladesh.', 'LuUsers')
for k in range(4):
    x = 0.89 + k * 2.92
    card(m16, x, 2.0, 2.78, 2.6, 'FFFFFF', LINE, radius=0.06)
    shape(m16, MSO_SHAPE.OVAL, x + 0.94, 2.2, 0.9, 0.9, MINT)
    tb(m16, x + 0.15, 3.25, 2.5, 1.2, '[NAME, ROLE, ONE-LINE BACKGROUND PLACEHOLDER]', 11, DEEP, True, C)
for k, (h, d) in enumerate([('Entrant', '[ENTRANT ORGANISATION PLACEHOLDER]'), ('IP owner', '[IP OWNER PLACEHOLDER]'),
                            ('Relationship to PayNext', '[STATE: e.g. hosting customer, sister company]')]):
    x = 0.89 + k * 3.9
    card(m16, x, 4.85, 3.75, 1.75, CARD, LINE, radius=0.06, shadow=False)
    tb(m16, x + 0.2, 4.95, 3.4, 1.55, [[(h, {'bold': True, 'size': 12, 'color': GREEN})], [(d, {'size': 12, 'color': DEEP})]], 12)
MAIN.append(m16)

# M17 · Close (S101): end on the tagline
s = O[101]
set_text(by_id(s, 3151), TAG)
notes(s, 'Closing line: ' + TAG + ' The illustration cards ("Land record correction", "3 official options") should be regenerated to show '
         '"Widow allowance: may be eligible · 2 documents · Union office".')
MAIN.append(s)


# =====================================================================
# APPENDIX: fixes to kept slides
# =====================================================================
para_replace(O[7], 'Trust & Remedy', 'Trust & Remedy (remedy planned)')
para_replace(O[7], 'Nagorik Shathi is designed to support the whole chain.', 'Nagorik Shathi supports the first four links; the remedy link is planned.', True)
para_replace(O[9], '74.80%', '74.8%')
para_replace(O[11], 'Down from 140 in FY2024-25. Each has its own rules.', 'Each has its own rules.', True)
for s in (O[12],): para_replace(s, 'slide 12', 'the budget slide')
para_replace(O[19], 'STILL TO PROVE', 'TO PROVE')
para_replace(O[19], 'Early days', 'Use in the field', True)
para_replace(O[20], 'Every amount and condition traces to an official source.',
             'Every amount and condition is tied to its official source, and shown as unverified until an officer confirms it.', True)
para_replace(O[26], "Verified programme content, structured rules, a citizen's own words.",
             "Official programme rules (verification in progress), structured rules, a citizen's own words.", True)
para_replace(O[26], 'From verified content to a completed application', 'From official rules to a ready-to-submit application', True)
para_replace(O[37], 'Older phones can use it. Needs a configured provider', 'Voice input live in the app: [YES/NO TO CONFIRM]. Needs a configured provider')
para_replace(O[37], 'checked offline: 33 of 33 recognised.', '33 navigation commands tested offline, all recognised.', True) or \
    para_replace(O[37], '33 of 33', '33 navigation commands tested offline')
para_replace(O[43], 'No smartphone? Dial in', 'Feature-phone path (USSD): simulated', True)
para_replace(O[43], 'A USSD menu for feature phones. Built and simulated; no live gateway yet.', 'Built and simulated; needs a telecom operator gateway.', True)
retitle(O[52], 'Tools today, and on PayNext (target)', 28)
retitle(O[56], 'Typed questions lift the same model from 79.2% to 99.3% precision', 26)
s = O[57]
pics = sorted([sh for sh in s.shapes if sh.shape_type == 13], key=lambda p: -(p.width * p.height))
if pics:
    _, rid = s.part.get_or_add_image_part('assets/charts_v21/evidence_policy_n.png')
    pics[0]._element.blipFill.find(qn('a:blip')).set(qn('r:embed'), rid)
for n in (61, 63, 66, 68, 73, 75, 76): eyebrow_add(O[n], ' · TARGET')
para_replace(O[75], "Runs on PayNext's PCI DSS-compliant infrastructure.", "Target: PayNext's PCI DSS-certified facility (card-data standard).", True)
para_replace(O[76], 'Fix the rules first, then move the infrastructure', 'Fix the rules first, then move the infrastructure: [PHASE DATES TO CONFIRM]', True)
drop_shape(O[80], 'Semantic embeddings: not run.')
# S65 hosting: no PCI logo, no present tense
s = O[65]
remove(by_id(s, 2153))
set_text(by_id(s, 2124), 'WHERE IT WILL RUN · TARGET')
set_text(by_id(s, 2125), "Moving to PayNext's DC and DR, a PCI DSS-certified facility")
set_text(by_id(s, 2129), 'PCI DSS certified facility')
set_text(by_id(s, 2130), 'Covers card data; this app handles none. It shows the facility\'s security standard.')
set_text(by_id(s, 2134), 'Migration status')
set_text(by_id(s, 2135), 'Phase [X TO CONFIRM] of 6. Today the app runs on one cloud runtime.')
set_text(by_id(s, 2140), 'Two redundant sites, Dhaka and Jashore, with asynchronous replication.')
# S90 awards: only what can be shown
s = O[90]
for sid in (2875, 2876, 2878, 2879): remove(by_id(s, sid))
set_text(by_id(s, 2874), 'Bronze Medal, SDG category')
retitle(s, 'The earlier version, Shebar Janala, has been judged before', 26)
drop_shape(O[91], 'Not used as evidence')
retitle(O[98], 'The two largest allowances cover 9 million people. We verify these two first.', 24)
retitle(O[102], 'Next 90 days: owners and dates [TO CONFIRM]', 28)
notes(O[91], 'If asked whether the 2025 award applies: it was won by Shebar Janala, the civic-complaint product this team built '
             'before it became an eligibility assistant. Same team and platform; different product focus.')

# S27 replacement: success measures as a table
mt = new_slide(O[26], 'SUCCESS MEASURES · PROPOSED', 'What we will measure in the pilot',
               'Sources: ONBOARDING-REPORT §2.3 (proposed measures). Targets are proposed and to be confirmed by the team.', 'LuTarget')
MEAS = [['Metric', 'How measured', 'Target in pilot'],
        ['False "you may be eligible" rate', 'Officer review of 200 real cases', '≤ 1% [TO CONFIRM]'],
        ['Task completion, low-literacy users', 'Observed sessions at a Digital Centre', '[TARGET]'],
        ['Time to a usable next step', 'Session logs, median minutes', '[TARGET]'],
        ['Confirmations needed per answer', 'Logged taps per conversation', '≤ 2 [TO CONFIRM]'],
        ['Wasted trips avoided', 'Follow-up call after two weeks', '[TARGET]'],
        ['Officer-verified programmes', 'Count of verified records', '[TARGET]']]
t2 = mt.shapes.add_table(len(MEAS), 3, Inches(0.89), Inches(2.0), Inches(11.56), Inches(4.2)).table
for c, wdt in enumerate([4.2, 4.4, 2.96]): t2.columns[c].width = Inches(wdt)
for r, row in enumerate(MEAS):
    for c, val in enumerate(row):
        cell = t2.cell(r, c); cell.text = val; cell.fill.solid(); cell.fill.fore_color.rgb = rgb(DEEP if r == 0 else ('FFFFFF' if r % 2 else CARD))
        for pp in cell.text_frame.paragraphs:
            for rr in pp.runs: rr.font.name = F; rr.font.size = Pt(12); rr.font.bold = (r == 0 or c == 0); rr.font.color.rgb = rgb('FFFFFF' if r == 0 else DEEP)
        cell.vertical_anchor = M

# Appendix divider
ad = new_slide(O[101], 'APPENDIX', 'For questions: detail behind every claim',
               'Main deck: slides 1 to 17. Everything after this slide is backup for Q&A.', 'LuFolderOpen', 32)

APPX = [24 and None]  # placeholder removed below
APPX = [O[85], O[79], O[80], O[81], O[82], O[83], mt,
        O[54], O[55], O[56], O[57], O[58], O[60], O[59], O[61], O[51], O[52],
        O[63], O[77], O[75], O[76], O[65], O[66], O[73], O[68], O[64], O[44],
        O[21], O[20], O[7], O[25], O[26], O[23], O[29], O[33], O[31], O[32], O[36], O[37], O[38], O[42], O[43], O[46], O[47], O[48],
        O[3], O[9], O[11], O[12], O[13], O[15], O[16], O[18], O[19],
        O[87], O[88], O[28], O[92], O[95], O[97], O[98], O[99], O[102], O[90], O[91], O[100], O[34] if False else None, O[103]]
APPX = [a for a in APPX if a is not None]

ORDER = MAIN + [ad] + APPX
if os.environ.get('KEEP_CUT'):   # v3.2: slides cut in v3.0 return, unchanged, after the appendix
    inorder = {id(x._element) for x in ORDER}
    CUT = [x for x in list(prs.slides) if id(x._element) not in inorder]
    rd = new_slide(O[103], 'REMOVED SLIDES', 'Slides taken out of the main deck in v3.0',
                   'Kept unchanged from v2.5 for reference. Not for presentation.', 'LuArchive', 32)
    ORDER += [rd] + CUT
    OUT = os.environ['KEEP_CUT']
keep = {id(s._element) for s in ORDER}
for s in list(prs.slides):
    if id(s._element) not in keep: delete(s)
lst = prs.slides._sldIdLst
els = [sid_of(s) for s in ORDER]
for e in els: lst.remove(e)
for e in els: lst.append(e)

for i, s in enumerate(prs.slides, 1):
    for sh in s.shapes:
        if sh.has_text_frame and inch(sh.left) > 11.6 and inch(sh.top) > 6.85 and sh.text_frame.text.strip().isdigit():
            set_text(sh, str(i))
prs.save(OUT)
print('saved', OUT, len(prs.slides), 'slides; main', len(MAIN), '; appendix', len(APPX))
