# v2.5 from v2.4 (owner's feedback of 2 Dec 2026; no new canon was supplied, so v2.4 is the input).
#   input : Nagorik-Shathi-APICTA-2026 v2.4.pptx   (never modified)
#   output: Nagorik-Shathi-APICTA-2026 v2.5.pptx
# Slide numbers below are v2.4 positions.
#   4        paradox: same concept, less crowded
#   new x3   before 40: research on low-literacy users (Medhi et al. 2011), Hick's law, Fitts's law and targets to scale
#   41, 42   bigger phones; 33-39 and 43 bigger phone screenshots
#   44-47    cleaned (hero list, pipeline, trust without the screenshot, civic list)
#   67       zone map with the request path drawn as a line
#   78       evaluation: each test set with its result
#   new      before 95: TAM / SAM / SOM from docs/Final_Shebar_janala.pptx slide 27 (illustrative sizing)
# Usage (from presentation/apicta): python build/patch_v25.py
import math, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'patch_v24.py'), encoding='utf8').read().split('# =====')[0]
src = src.replace("SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.3.pptx', 'Nagorik-Shathi-APICTA-2026 v2.4.pptx'",
                  "SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.4.pptx', 'Nagorik-Shathi-APICTA-2026 v2.5.pptx'")
assert 'v2.5.pptx' in src
exec(compile(src, 'patch_v24_helpers', 'exec'))   # tb, shape, card, pic, disc, chip, numdot, icon, connector, phone, browser, note, new_slide ...

COLS = [('03-chat-bn-response.jpg', 'LuMessageCircle', 'Answer in plain Bangla', "Which programme may fit, and why, in the citizen's own terms."),
        ('04-opportunity-eligibility-trace.jpg', 'LuListChecks', 'Shows what it heard', 'Each fact behind the decision, next to what the citizen said.'),
        ('05-opportunity-documents.jpg', 'LuFileCheck', 'What to bring', 'Required and optional documents, each with the office that issues it.'),
        ('20-ussd-entitlement-check.jpg', 'LuPhoneCall', 'No smartphone? Dial in', 'A USSD menu for feature phones. Built and simulated; no live gateway yet.')]
FEAT = [('LuMegaphone', 'Issue reporting', 'Photo and location; moderated; tracked to completion.'),
        ('LuFlag', 'Budget flags', 'Escalates when 2+ residents and 50% of verified residents flag.'),
        ('LuUsers', 'Beneficiaries', 'Enrolment, entitlements and payments in one record.'),
        ('LuLink2', 'Tamper-evident ledger', 'Two SHA-256 hash chains, auditable offline.'),
        ('LuChartBar', 'Leader and officer views', 'Union to upazila roll-up; 5 rule-based anomaly checks.'),
        ('LuGlobe', 'Public page, no login', 'Budget totals without personal data.')]


def clear_where(s, pred):
    for sh in list(s.shapes):
        if not is_chrome(sh) and pred(inch(sh.left), inch(sh.top), inch(sh.width), inch(sh.height), sh): remove(sh)

def vbar_chart(s, x, y, w, h, items, vmax, fmt='{:g}%', label_size=10.5):
    """items: (label, value, colour). Plot area is x..x+w, y..y+h (bars grow up from y+h)."""
    n = len(items); band = w / n; bw = band * 0.56
    connector(s, x, y + h, x + w, y + h, LINE, 1)
    for i, (lab, v, col) in enumerate(items):
        cx = x + band * (i + 0.5); bh = h * v / vmax
        if bh > 0.01: shape(s, MSO_SHAPE.RECTANGLE, cx - bw / 2, y + h - bh, bw, bh, col)
        tb(s, cx - band / 2, y + h - bh - 0.36, band, 0.32, fmt.format(v), 16, DEEP, True, C)
        tb(s, cx - band / 2, y + h + 0.08, band, 0.45, lab, label_size, DEEP, True, C)

def hbar_chart(s, x, y, w, items, vmax, labw=1.55, row=0.5, fmt='{:g}%', size=10.5):
    for i, (lab, v, col) in enumerate(items):
        yy = y + i * row
        tb(s, x, yy, labw - 0.1, row * 0.8, lab, size, DEEP, True, PP_ALIGN.RIGHT, M)
        bw = (w - labw - 0.7) * v / vmax
        shape(s, MSO_SHAPE.RECTANGLE, x + labw, yy + row * 0.15, max(bw, 0.03), row * 0.5, col)
        tb(s, x + labw + bw + 0.08, yy, 0.8, row * 0.8, fmt.format(v), 12, DEEP, True, anchor=M)

def freeform(s, pts, color=GREEN, w=2.5):
    fb = s.shapes.build_freeform(pts[0][0], pts[0][1], scale=914400)
    fb.add_line_segments(pts[1:], close=False)
    f = fb.convert_to_shape(); f.fill.background(); f.line.color.rgb = rgb(color); f.line.width = Pt(w)
    return f


# =====================================================================
# 4  The paradox: same idea, room to breathe
# =====================================================================
s = O[4]
grief, seal = by_id(s, 53), by_id(s, 47)
for sid in (46, 49, 50, 51, 54, 55, 57, 58, 59): remove(by_id(s, sid))
for k in range(2):
    x = 0.6 + k * 6.18
    card(s, x, 0.85, 5.95, 4.5, 'FFFFFF', LINE, radius=0.05)
    chip(s, x + 0.35 if k == 0 else x + 5.95 - 1.5, 1.15, 1.15, 0.34, 'DEMAND' if k == 0 else 'SUPPLY', MINT, None, GREEN, 10, radius=0.5)
# demand: text left, photo right, inside the card
q = by_id(s, 52); q.left, q.top, q.width, q.height = Inches(0.95), Inches(1.75), Inches(2.85), Inches(1.6); set_size(q, 27)
for el in (grief._element, q._element): el.getparent().remove(el); s.shapes._spTree.append(el)
grief.crop_left, grief.crop_top, grief.crop_right, grief.crop_bottom = 0.1, 0.0, 0.0, 0.0
gh = 4.3; gw = gh * (1080 * 0.9) / 1350
grief.left, grief.top, grief.width, grief.height = Inches(6.5 - gw), Inches(1.03), Inches(gw), Inches(gh)
# supply: seal left, text right
seal.crop_left = seal.crop_top = seal.crop_right = seal.crop_bottom = 0.0
seal.left, seal.top, seal.width, seal.height = Inches(7.05), Inches(1.75), Inches(3.3), Inches(3.3)
el = seal._element; el.getparent().remove(el); s.shapes._spTree.append(el)
q2 = by_id(s, 56); q2.left, q2.top, q2.width, q2.height = Inches(10.0), Inches(1.75), Inches(2.45), Inches(2.2); set_size(q2, 27)
el = q2._element; el.getparent().remove(el); s.shapes._spTree.append(el)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.6, 5.6, 12.13, 1.15, DEEP, radius=0.12)
disc(s, 'LuCircleHelp', 0.95, 5.84, 0.68, LEAF)
qq = by_id(s, 60); el = qq._element; el.getparent().remove(el); s.shapes._spTree.append(el)
qq.left, qq.top, qq.width, qq.height = Inches(1.9), Inches(5.6), Inches(10.6), Inches(1.15)
qq.text_frame.vertical_anchor = M; set_size(qq, 30)


# =====================================================================
# UI/UX: three new slides that show, before the constraint map (v2.4 slide 40)
# =====================================================================
anchor40 = O[40]
# ---- R1: research ----
r1 = new_slide(O[39], 'UI/UX FOR LOW DIGITAL LITERACY · WHAT RESEARCH SHOWS', 'Text menus fail people who cannot read easily',
               'Sources: Medhi et al., "Designing Mobile Interfaces for Novice and Low-Literacy Users", ACM TOCHI 18(1), 2011 (Table I; §3.2); '
               'GSMA Mobile Gender Gap Report 2024, as reported by Dhaka Tribune and TBS News.', 'LuBookOpen')
PAN = [(0.89, 4.45), (5.5, 3.35), (9.0, 3.45)]
for x, w in PAN: card(r1, x, 1.92, w, 3.95, 'FFFFFF', LINE, radius=0.04)
tb(r1, 1.08, 2.05, 4.1, 0.6, [[('Finished a mobile-banking task', {'bold': True, 'size': 12.5, 'color': DEEP})],
                             [('58 non-literate and semi-literate users, Bangalore', {'size': 9.5, 'color': SMOKE})]], 10)
vbar_chart(r1, 1.2, 3.0, 3.85, 2.2, [('Text UI', 0, TERRA), ('Spoken dialog', 72, SAGE), ('Graphical UI', 100, GREEN)], 100)
tb(r1, 5.69, 2.05, 3.0, 0.6, [[('Could not use phone menus', {'bold': True, 'size': 12.5, 'color': DEEP})],
                             [('56 of 90 low-literacy users, 4 countries', {'size': 9.5, 'color': SMOKE})]], 10)
for i in range(90):
    r, c = divmod(i, 10)
    shape(r1, MSO_SHAPE.OVAL, 5.78 + c * 0.27, 2.85 + r * 0.27, 0.2, 0.2, TERRA if i < 56 else MINT)
tb(r1, 5.69, 5.35, 3.0, 0.4, [[('56 of 90 ', {'bold': True, 'color': TERRA_INK}), ('could not navigate a hierarchical menu at first', {'color': SMOKE})]], 9.5)
tb(r1, 9.19, 2.05, 3.1, 0.6, [[('Data-entry error rate', {'bold': True, 'size': 12.5, 'color': DEEP})],
                             [('13 literate health workers', {'size': 9.5, 'color': SMOKE})]], 10)
hbar_chart(r1, 9.12, 3.05, 3.25, [('Electronic forms', 4.2, TERRA), ('SMS', 4.5, TERRA), ('Live operator', 0.45, GREEN)], 5, labw=1.3, row=0.62)
tb(r1, 9.19, 5.0, 3.1, 0.7, 'A live operator cut errors by about ten times.', 9.5, SMOKE)
card(r1, 0.89, 6.0, 5.6, 0.72, SAND, None, radius=0.15, shadow=False)
tb(r1, 1.05, 6.0, 5.35, 0.72, [[('In Bangladesh, ', {'color': DEEP}), ('24% of women and 40% of men', {'bold': True, 'color': DEEP}),
                               (' use mobile internet; literacy and digital skills are among the top barriers.', {'color': DEEP})]], 10, anchor=M)
card(r1, 6.62, 6.0, 5.83, 0.72, MINT, None, radius=0.15, shadow=False)
tb(r1, 6.8, 6.0, 5.55, 0.72, [[('What we took from it: ', {'bold': True, 'color': DEEP}),
                              ('voice and pictures first, flat menus, one question at a time, and a human path kept open.', {'color': DEEP})]], 10, anchor=M)

# ---- R2: Hick's law ----
r2 = new_slide(r1, "UI/UX FOR LOW DIGITAL LITERACY · HICK'S LAW", 'Fewer choices, faster decisions',
               "Sources: Hick, W. E. (1952), On the rate of gain of information; Hyman, R. (1953). Choice counts: Nagorik Shathi home screen "
               "(2 main actions), bottom menu (5 items), 95 government programmes (Finance Division, FY2025-26).", 'LuSplit')
card(r2, 0.89, 1.92, 7.35, 4.8, 'FFFFFF', LINE, radius=0.03)
tb(r2, 1.08, 2.02, 7.0, 0.3, 'Decision load as the number of equal choices grows', 12.5, DEEP, True)
PX0, PX1, PY0, PY1, NMAX, BMAX = 1.65, 7.85, 2.65, 5.85, 100, 7
X = lambda n: PX0 + (PX1 - PX0) * n / NMAX
Y = lambda b: PY1 - (PY1 - PY0) * b / BMAX
for b in range(0, 8):
    connector(r2, PX0, Y(b), PX1, Y(b), 'ECE8DE', 0.75)
    tb(r2, PX0 - 0.45, Y(b) - 0.11, 0.35, 0.22, str(b), 9, SMOKE, False, PP_ALIGN.RIGHT)
for n in range(0, 101, 20):
    tb(r2, X(n) - 0.3, PY1 + 0.06, 0.6, 0.22, str(n), 9, SMOKE, False, C)
tb(r2, PX0, PY1 + 0.3, PX1 - PX0, 0.25, 'Number of choices (n)', 9.5, SMOKE, True, C)
tb(r2, 1.0, 2.38, 2.6, 0.22, 'bits = log2(n + 1)', 9.5, SMOKE, True)
_pts = [(X(n), Y(math.log2(n + 1))) for n in [0, 0.25, 0.5, 1, 1.5, 2, 3, 4, 5, 7, 10, 14, 20, 28, 36, 46, 58, 72, 86, 100]]
for a, b in zip(_pts, _pts[1:]): connector(r2, *a, *b, GREEN, 2.75)
for n, lab, col, dx, dy in [(2, 'Home: talk or browse', GREEN, 0.22, -0.08), (5, 'Bottom menu: 5 items', LEAF, 0.25, -0.62),
                            (95, 'Pick 1 of 95 programmes', TERRA, -2.2, -0.62)]:
    b = math.log2(n + 1); cx, cy = X(n), Y(b)
    shape(r2, MSO_SHAPE.OVAL, cx - 0.09, cy - 0.09, 0.18, 0.18, col, 'FFFFFF', lw=1.5)
    tb(r2, cx + dx, cy + dy, 2.2, 0.45, [[(lab, {'bold': True, 'size': 10, 'color': DEEP})], [(f'{b:.1f} bits', {'size': 9.5, 'color': SMOKE})]], 10)
RX = 8.55
card(r2, RX, 1.92, 3.9, 1.15, DEEP, None, radius=0.08)
tb(r2, RX + 0.25, 2.02, 3.5, 0.3, "HICK'S LAW", 9.5, LEAF, True)
tb(r2, RX + 0.25, 2.3, 3.5, 0.6, 'T = a + b · log2(n + 1)', 19, 'FFFFFF', True)
tb(r2, RX, 3.3, 3.9, 0.3, 'Choosing a programme by name', 11, SMOKE, True)
tb(r2, RX, 3.58, 1.5, 0.7, [[('6.6', {'bold': True, 'size': 38, 'color': TERRA_INK})], ], 38)
tb(r2, RX + 1.55, 3.82, 2.3, 0.5, 'bits, from 95 options', 11, SMOKE, anchor=M)
tb(r2, RX, 4.42, 3.9, 0.3, 'Answering one open question', 11, SMOKE, True)
tb(r2, RX, 4.7, 1.5, 0.7, [[('1.6', {'bold': True, 'size': 38, 'color': GREEN})]], 38)
tb(r2, RX + 1.55, 4.94, 2.3, 0.5, 'bits, talk or browse', 11, SMOKE, anchor=M)
note(r2, RX, 5.72, 3.9, 1.0, 'A model, not a measurement of our users: it assumes equally likely options. It is why the app asks what happened instead of listing programmes.',
     'LuInfo', 9.5, MINT, None, DEEP, '2E7D4F')

# ---- R3: Fitts's law and targets to scale ----
r3 = new_slide(r2, "UI/UX FOR LOW DIGITAL LITERACY · FITTS'S LAW", 'Bigger buttons are faster and safer to hit',
               'Sources: Parhi, Karlson and Bederson, Target size study for one-handed thumb use on small touchscreen devices, MobileHCI 2006; '
               'Fitts (1954); MacKenzie (1992) for ID = log2(D/W + 1). Bhorosha Design System v1.0 (48 and 64 dp). 1 dp = 1/160 inch.', 'LuMousePointerClick')
card(r3, 0.89, 1.92, 6.3, 4.8, 'FFFFFF', LINE, radius=0.03)
tb(r3, 1.08, 2.02, 6.0, 0.3, 'Touch targets drawn to scale (4 times real size)', 12.5, DEEP, True)
BASE, K = 5.35, 4 / 25.4            # baseline y, inches per mm on the slide
for x, mm, dp, lab, col, ink in [(1.35, 5.08, 32, 'small icon', 'EDE6D6', SMOKE), (2.75, 7.62, 48, 'our minimum', LEAF, 'FFFFFF'),
                                  (4.6, 10.16, 64, 'our main actions', GREEN, 'FFFFFF')]:
    side = mm * K
    shape(r3, MSO_SHAPE.ROUNDED_RECTANGLE, x, BASE - side, side, side, col, radius=0.12)
    tb(r3, x - 0.3, BASE + 0.1, side + 0.6, 0.5, [[(f'{dp} dp · {mm:.1f} mm', {'bold': True, 'size': 10.5, 'color': DEEP})], [(lab, {'size': 9.5, 'color': SMOKE})]], 10, align=C)
py = BASE - 9.2 * K
ln = connector(r3, 1.15, py, 6.95, py, TERRA, 1.5, dash=True)
tb(r3, 1.15, py - 0.42, 3.4, 0.4, [[('9.2 mm', {'bold': True, 'color': TERRA_INK}), (': large enough for one-handed thumb taps (Parhi et al. 2006)', {'color': SMOKE})]], 9)
tb(r3, 1.08, 6.15, 5.9, 0.5, 'Honest reading: our 48 dp minimum is below 9.2 mm; the main actions, at 64 dp, are above it.', 9.5, TERRA_INK)
card(r3, 7.4, 1.92, 5.05, 4.8, 'FFFFFF', LINE, radius=0.03)
tb(r3, 7.6, 2.02, 4.7, 0.6, [[('Difficulty of one tap, at the same reach', {'bold': True, 'size': 12.5, 'color': DEEP})],
                            [('Fitts index of difficulty, bits; reach D = 60 mm, for illustration', {'size': 9.5, 'color': SMOKE})]], 10)
hbar_chart(r3, 7.55, 2.95, 4.8, [('32 dp', 3.68, 'C9BFAA'), ('48 dp', 3.15, LEAF), ('64 dp', 2.79, GREEN)], 4.2, labw=0.85, row=0.62, fmt='{:.2f}')
card(r3, 7.6, 4.95, 4.65, 0.75, DEEP, None, radius=0.1)
tb(r3, 7.8, 4.95, 4.3, 0.75, [[("FITTS'S LAW  ", {'bold': True, 'size': 9.5, 'color': LEAF}), ('ID = log2(D / W + 1)', {'bold': True, 'size': 16, 'color': 'FFFFFF'})]], 12, anchor=M)
tb(r3, 7.6, 5.85, 4.65, 0.8, 'Fewer bits means a faster, surer tap: what an unsteady hand or a cracked screen needs.', 10.5, SMOKE)


# =====================================================================
# 41, 42  Annotated screens: bigger phones
# =====================================================================
s = O[41]; clear_where(s, lambda x, y, w, h, sh: x < 5.9)
X1, X2, Y0, PH = 0.95, 3.42, 1.88, 4.78
w1 = phone(s, SHOTS + '01-landing-bn.jpg', X1, Y0, PH)
w2 = phone(s, SHOTS + '02-login-bn.jpg', X2, Y0, PH)
for n, (fx, fy) in enumerate([(0.95, 0.20), (0.62, 0.47), (0.95, 0.66), (0.83, 0.875), (0.95, 0.95)], 1):
    numdot(s, X1 + fx * w1, Y0 + fy * PH, n)
numdot(s, X2 + 0.38 * w2, Y0 + 0.335 * PH, 6)

s = O[42]; keep_chrome(s)
PH = 4.1
for i, (f, ic, h, d) in enumerate(COLS):
    cx = 0.89 + i * 2.92; w = PH * 824 / 1830
    phone(s, SHOTS + f, cx + (2.75 - w) / 2, 1.88, PH)
    tb(s, cx, 6.12, 2.8, 0.72, [[(h, {'bold': True, 'size': 12, 'color': DEEP})], [(d, {'size': 9.5, 'color': SMOKE})]], 10, align=C)


# =====================================================================
# 33-39, 43  Feature slides: bigger phone screenshots
# =====================================================================
for n in (33, 34, 35, 36, 37, 38, 39, 43):
    s = O[n]
    phones = sorted([sh for sh in s.shapes if sh.shape_type == 13 and inch(sh.height) > 3 and inch(sh.width) / inch(sh.height) < 0.7],
                    key=lambda p: p.left)
    frames = [sh for sh in s.shapes if sh.shape_type == 1 and any(abs(inch(sh.left) - inch(p.left) + 0.07) < 0.03 and abs(inch(sh.top) - inch(p.top) + 0.07) < 0.03 for p in phones)]
    H = 4.25; widths = [H * inch(p.width) / inch(p.height) for p in phones]
    total = sum(widths) + 0.22 * (len(widths) - 1); x = 10.22 - total / 2
    for p, w in zip(phones, widths):
        fr = next(f for f in frames if abs(inch(f.left) - inch(p.left) + 0.07) < 0.03)
        p.left, p.top, p.width, p.height = Inches(x), Inches(1.92), Inches(w), Inches(H)
        fr.left, fr.top, fr.width, fr.height = Inches(x - 0.07), Inches(1.85), Inches(w + 0.14), Inches(H + 0.14)
        x += w + 0.22
    for sh in s.shapes:
        if sh.has_text_frame and abs(inch(sh.top) - 6.33) < 0.05 and abs(inch(sh.left) - 8.35) < 0.05:
            sh.top = Inches(6.3); sh.left = Inches(8.0); sh.width = Inches(4.45)


# =====================================================================
# 44  Governance hero: shorter, cleaner list
# =====================================================================
s = O[44]
clear_where(s, lambda x, y, w, h, sh: x < 6.6 and y > 4.2 and not (sh.has_text_frame and sh.text_frame.text.startswith('Photo')))
h = by_id(s, 1378); set_size(h, 30)
tb(s, 0.8, 4.4, 5.6, 0.25, 'HOW NAGORIK SHATHI KEEPS IT', 10, GREEN, True)
for k, (ic, t) in enumerate([('LuUserCheck', 'Staff approve every programme.'),
                             ('LuBadgeCheck', 'Only an administrator marks a record verified.'),
                             ('LuHistory', 'Every change is logged: who, and when.')]):
    yy = 4.85 + k * 0.62
    icon(s, ic, 0.8, yy + 0.04, 0.32, '2E7D4F')
    tb(s, 1.3, yy, 5.0, 0.4, t, 13.5, DEEP, anchor=M)
    if k < 2: connector(s, 0.8, yy + 0.52, 6.2, yy + 0.52, LINE, 0.75)


# =====================================================================
# 45  Content pipeline, cleaner
# =====================================================================
s = O[45]; keep_chrome(s)
STEPS2 = [('LuLandmark', 'Source', 'Approved .gov.bd pages'), ('LuDownload', 'Fetch', 'Scraper job in the MZ'),
          ('LuFileText', 'Extract', 'Source sentence kept'), ('LuDatabase', 'Candidate', 'Duplicates flagged'),
          ('LuUserCheck', 'Moderator', 'Edit, reject or snooze'), ('LuBadgeCheck', 'Administrator', 'Approves one revision')]
CW, GAP, X0, YC = 1.5, 0.22, 0.89, 2.75
gx = lambda k: X0 + k * (CW + GAP)
for a, b, lab, col in [(0, 3, 'AUTOMATED', '6F8A5C'), (4, 5, 'PEOPLE', GREEN)]:
    shape(s, MSO_SHAPE.RECTANGLE, gx(a), 2.5, gx(b) + CW - gx(a), 0.04, col)
    tb(s, gx(a), 2.2, 3, 0.25, lab, 9.5, col, True)
for k, (ic, h, d) in enumerate(STEPS2):
    x = gx(k)
    disc(s, ic, x + (CW - 0.7) / 2, YC, 0.7, GREEN if k >= 4 else SAGE)
    tb(s, x - 0.05, YC + 0.85, CW + 0.1, 0.3, h, 13, DEEP, True, C)
    tb(s, x - 0.05, YC + 1.17, CW + 0.1, 0.5, d, 10, SMOKE, False, C)
    if k < 5: connector(s, x + CW / 2 + 0.42, YC + 0.35, x + CW + GAP + CW / 2 - 0.42, YC + 0.35, SAGE if k < 3 else GREEN, 1.5, arrow=True)
ox = gx(6)
connector(s, gx(5) + CW / 2 + 0.42, YC + 0.35, ox, YC + 0.35, GREEN, 1.5, arrow=True)
chip(s, ox, YC - 0.05, 12.45 - ox, 0.8, 'Published to citizens and the AI', DEEP, None, 'FFFFFF', 10.5, radius=0.2)
r = chip(s, ox, YC + 0.9, 12.45 - ox, 0.6, 'Rejected: stays private', 'FFFFFF', TERRA, TERRA_INK, 10, dash=True, radius=0.2)
card(s, 0.89, 5.05, 11.56, 1.0, MINT, None, radius=0.15, shadow=False)
icon(s, 'LuShieldCheck', 1.15, 5.35, 0.4, '083F34')
tb(s, 1.8, 5.05, 10.4, 1.0, 'Nothing the scraper finds reaches a citizen, or the AI, until a person approves it.', 15, DEEP, True, anchor=M)


# =====================================================================
# 46  Trust: no screenshot; text and desk check left, chart right
# =====================================================================
s = O[46]
para_text = next(sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.startswith('Each programme'))
desk = next(sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.startswith('Example desk'))
keep_chrome(s)
tb(s, 0.89, 2.0, 4.9, 2.6, para_text, 14, DEEP, spacing=1.15)
note(s, 0.89, 5.45, 4.9, 1.1, desk.replace('Example desk check: ', 'Desk check: '), 'LuSearchCheck', 10.5)
card(s, 6.2, 1.92, 6.25, 4.75, 'FFFFFF', LINE, radius=0.03)
tb(s, 6.42, 2.05, 5.8, 0.3, 'Highest confidence a citizen can see, by trust state', 12, GREEN, True)
fit_pic(s, 'assets/charts_v21/trust_ceiling.png', 6.35, 2.5, 5.95, 4.05)


# =====================================================================
# 47  Civic layer: features as a clean list
# =====================================================================
s = O[47]
clear_where(s, lambda x, y, w, h, sh: x > 5.5 and not (sh.has_text_frame and sh.text_frame.text.strip() == 'Main features'))
for k, (ic, h, d) in enumerate(FEAT):
    x = 5.94 + (k % 2) * 3.3; y = 1.4 + (k // 2) * 1.2
    icon(s, ic, x, y + 0.03, 0.36, '2E7D4F')
    tb(s, x + 0.52, y, 2.65, 0.3, h, 13, DEEP, True)
    tb(s, x + 0.52, y + 0.33, 2.65, 0.6, d, 10.5, SMOKE)
    if k < 4: connector(s, x, y + 1.05, x + 3.1, y + 1.05, LINE, 0.75)
note(s, 5.94, 5.15, 6.5, 1.1, 'Why it is held back: it needs union partners, legal review and security work first. '
     'Hash chains give tamper evidence; they are not a blockchain.', 'LuTriangleAlert', 11)


# =====================================================================
# 67  Zone map, with the path of one question drawn
# =====================================================================
s = O[67]; keep_chrome(s)
for k, (ic, lab) in enumerate([('LuSmartphone', 'Android app'), ('LuGlobe', 'Citizen web'), ('LuUsers', 'Staff, via VPN')]):
    yy = 2.3 + k * 1.15
    disc(s, ic, 1.2, yy, 0.52, TERRA if k < 2 else SAGE)
    tb(s, 0.75, yy + 0.56, 1.4, 0.25, lab, 9.5, DEEP, True, C)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 2.25, 1.88, 8.75, 4.85, 'EEF3EC', SAGE, lw=1, radius=0.03)
tb(s, 2.42, 1.97, 2.5, 0.22, 'PERIMETER', 10, '6F8A5C', True)
Z = {}
def zchip(key, x, y, w, h, text, fill='FFFFFF', line=LINE, color=DEEP, size=10.5, **kw):
    chip(s, x, y, w, h, text, fill, line, color, size, **kw); Z[key] = (x, y, w, h)
zchip('cf', 2.42, 2.45, 1.5, 0.62, 'Cloudflare edge')
zchip('pa', 2.42, 3.55, 1.5, 0.78, 'Palo Alto perimeter firewalls', size=10)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 4.15, 2.25, 6.7, 4.3, 'DDEBDD', LEAF, lw=1.25, radius=0.03)
tb(s, 4.3, 2.33, 3.5, 0.22, 'DMZ · PUBLIC-FACING, NO DATA', 10, GREEN, True)
zchip('waf', 4.3, 2.75, 1.35, 0.58, 'WAF', line=LEAF)
zchip('api', 4.3, 3.65, 1.35, 0.58, 'API gateway', line=LEAF)
zchip('jump', 4.3, 4.85, 1.35, 0.58, 'Jump server', line=LEAF)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 5.9, 2.8, 4.8, 3.55, 'FFFFFF', DEEP, lw=3, radius=0.03)
chip(s, 6.05, 2.65, 2.4, 0.3, 'Cisco FTD 3105 firewalls', DEEP, None, 'FFFFFF', 9.5, radius=0.5)
tb(s, 9.4, 5.85, 1.2, 0.3, 'MZ · PRIVATE', 10, DEEP, True, PP_ALIGN.RIGHT, M)
tb(s, 6.05, 3.08, 1.6, 0.22, 'WORKLOADS', 9, GREEN, True)
for k, lab in enumerate(['citizen runtime', 'admin runtime', 'worker · jobs', 'AI gateway', 'scraper · no DB']):
    zchip(f'w{k}', 6.05, 3.35 + k * 0.56, 1.55, 0.44, lab, GREEN, None, 'FFFFFF', 9.5)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 7.85, 3.05, 1.5, 3.1, DEEP, radius=0.06)
tb(s, 7.97, 3.12, 1.3, 0.22, 'DATA', 9, LEAF, True)
for k, lab in enumerate(['MySQL InnoDB', 'Redis', 'Vault', 'Kafka', 'Ceph']):
    zchip(f'd{k}', 7.97, 3.4 + k * 0.53, 1.26, 0.42, lab, DARKCARD, DARKLINE, 'FFFFFF', 9.5)
tb(s, 9.5, 3.08, 1.1, 0.22, 'UTILITY', 9, SMOKE, True)
for k, lab in enumerate(['Grafana', 'Prometheus', 'Elastic APM', 'Loki']):
    zchip(f'u{k}', 9.5, 3.35 + k * 0.56, 1.08, 0.44, lab, SAND, LINE, DEEP, 9)
tb(s, 11.2, 1.95, 1.3, 0.45, 'EGRESS ALLOW-LIST', 10, SMOKE, True)
for k, lab in enumerate(['Jev and LLM providers', 'gov.bd sites', 'Firebase, OSM']):
    chip(s, 11.2, 2.55 + k * 0.8, 1.25, 0.62, lab, 'FFFFFF', SAGE, DEEP, 9.5, dash=True)
tb(s, 11.2, 4.95, 1.25, 0.6, 'Out only through egress proxies', 9.5, SMOKE, False, C)
mid = lambda k, side: {'l': (Z[k][0], Z[k][1] + Z[k][3] / 2), 'r': (Z[k][0] + Z[k][2], Z[k][1] + Z[k][3] / 2),
                       't': (Z[k][0] + Z[k][2] / 2, Z[k][1]), 'b': (Z[k][0] + Z[k][2] / 2, Z[k][1] + Z[k][3])}[side]
PATH = [((1.72, 2.56), mid('cf', 'l')), (mid('cf', 'b'), mid('pa', 't')), (mid('pa', 'r'), mid('waf', 'l')),
        (mid('waf', 'b'), mid('api', 't')), (mid('api', 'r'), mid('w0', 'l')), (mid('w0', 'r'), mid('d0', 'l'))]
for a, b in PATH: connector(s, *a, *b, TERRA, 2.25, arrow=True)
connector(s, 1.72, 3.71, mid('cf', 'l')[0], mid('cf', 'l')[1] + 0.1, TERRA, 2.25, arrow=True)
connector(s, 1.72, 4.86, mid('jump', 'l')[0], mid('jump', 'l')[1], SAGE, 1.5, arrow=True, dash=True)
connector(s, 0.9, 6.25, 1.4, 6.25, TERRA, 2.25, arrow=True)
tb(s, 0.9, 6.32, 1.3, 0.4, 'one citizen question', 9, TERRA_INK, True)


# =====================================================================
# 78  Evaluation: each test set with its result
# =====================================================================
s = O[78]; keep_chrome(s)
retitle(s, 'Five synthetic test sets, and what each one found', 28)
STG2 = [('FIND', 'LuSearch', [('86.6%', 'right programme in the top 3', '500 search queries')]),
        ('UNDERSTAND', 'LuMessageCircle', [('91.4%', 'of stated facts found (99.4% precise)', '116 messages, Jev with typed questions')]),
        ('DECIDE', 'LuScale', [('200 / 200', 'profiles: engine agrees with the expected verdict', '10 programmes'),
                               ('1,292 / 1,292', 'generated cases scored correct', 'engine replay')]),
        ('EXPLAIN', 'LuShieldCheck', [('49 / 49', 'prose pairs judged correctly', 'every contradiction caught, incl. 14 held out')])]
for k, (stage, ic, sets) in enumerate(STG2):
    x = 0.89 + k * 2.92
    chip(s, x, 1.95, 2.82, 0.5, f'{k + 1}  {stage}', [SAGE, LEAF, GREEN, DEEP][k], None, 'FFFFFF', 11.5, radius=0.5)
    if k < 3: icon(s, 'LuArrowRight', x + 2.83, 2.07, 0.26, '5CB87E')
    n = len(sets); hh = (3.5 - 0.14 * (n - 1)) / n
    for j, (num, what, base) in enumerate(sets):
        y = 2.65 + j * (hh + 0.14)
        card(s, x, y, 2.82, hh, 'FFFFFF', LINE, radius=0.05)
        icon(s, ic, x + 0.2, y + 0.2, 0.34, '2E7D4F')
        tb(s, x + 0.2, y + (0.75 if n == 1 else 0.55), 2.5, 0.6, num, 30 if n == 1 else 22, GREEN, True)
        tb(s, x + 0.2, y + (1.45 if n == 1 else 0.95), 2.5, 0.5, what, 11.5 if n == 1 else 10.5, DEEP, True)
        tb(s, x + 0.2, y + hh - (0.5 if n == 1 else 0.3), 2.5, 0.42 if n == 1 else 0.25, base, 9.5, SMOKE)
note(s, 0.89, 6.3, 11.56, 0.45, 'Perfect scores on tests we wrote ourselves show consistency, not field accuracy. All data is synthetic and was labelled by one person.',
     'LuTriangleAlert', 10)
set_text(sources(s), 'Sources: evaluation/results/latest.md (retrieval; eligibility 200 profiles); evaluation/results/jev-latest.md §1, §6 (synthetic, 1 annotator); '
         'evaluation/results/synthetic-engine-latest.json (1,294 generated cases, 1,292 scored by the engine).')


# =====================================================================
# New, before 95: TAM / SAM / SOM (from the Shebar Janala deck, slide 27)
# =====================================================================
mk = new_slide(O[94], 'MARKET OPPORTUNITY · ILLUSTRATIVE SIZING', 'A large market, reached in steps',
               'Sources: docs/Final_Shebar_janala.pptx slide 27 (TAM · SAM · SOM), whose footnote reads: "Illustrative sizing based on Bangladesh '
               'population, digital reach, and early channel assumptions." Not a measured market.', 'LuTarget')
move_before(mk, O[95])
CXc, BOT = 3.45, 6.65
for r, fill in [(2.35, MINT), (1.62, LEAF), (0.88, DEEP)]:
    shape(mk, MSO_SHAPE.OVAL, CXc - r, BOT - 2 * r, 2 * r, 2 * r, fill, 'FFFFFF', lw=2)
tb(mk, CXc - 1.5, BOT - 4.55, 3.0, 0.65, [[('TAM', {'bold': True, 'size': 11, 'color': GREEN})], [('115M', {'bold': True, 'size': 20, 'color': DEEP})]], 12, align=C)
tb(mk, CXc - 1.2, BOT - 3.05, 2.4, 0.65, [[('SAM', {'bold': True, 'size': 11, 'color': DEEP})], [('50M', {'bold': True, 'size': 20, 'color': DEEP})]], 12, align=C)
tb(mk, CXc - 0.8, BOT - 1.35, 1.6, 0.65, [[('SOM', {'bold': True, 'size': 11, 'color': LEAF})], [('3M', {'bold': True, 'size': 20, 'color': 'FFFFFF'})]], 12, align=C)
ROWS3 = [('TAM', '115M service-seeking citizens', 'All Bangladeshis who need to discover public and essential services.', 'LuUsers', MINT, '2E7D4F'),
         ('SAM', '50M digitally reachable users', 'Bangla-first mobile, web, voice and assisted-use target users.', 'LuSmartphone', LEAF, 'FFFFFF'),
         ('SOM', '3M early reachable users', 'Initial focus via myGov, 333, UDCs, NGO partners and service-referral journeys.', 'LuUserCheck', DEEP, 'FFFFFF')]
for k, (tag, h, d, ic, fill, icol) in enumerate(ROWS3):
    y = 2.0 + k * 1.12
    card(mk, 6.3, y, 6.15, 0.98, 'FFFFFF', LINE, radius=0.1)
    disc(mk, ic, 6.48, y + 0.21, 0.56, fill, icol)
    tb(mk, 7.25, y + 0.1, 5.05, 0.8, [[(tag + '  ', {'bold': True, 'size': 10, 'color': GREEN}), (h, {'bold': True, 'size': 14, 'color': DEEP})],
                                     [(d, {'size': 10.5, 'color': SMOKE})]], 11, anchor=M)
tb(mk, 6.3, 5.42, 6.15, 0.25, 'HOW IT EARNS', 10, GREEN, True)
for k, (ic, lab) in enumerate([('LuLandmark', 'B2G enablement'), ('LuHeartHandshake', 'NGO partnerships'),
                               ('LuBadgeCheck', 'Verified referrals'), ('LuHandHelping', 'Assisted service marketplace')]):
    x = 6.3 + k * 1.56
    card(mk, x, 5.72, 1.48, 0.95, MINT, None, radius=0.1, shadow=False)
    icon(mk, ic, x + 0.14, 5.85, 0.3, '083F34')
    tb(mk, x + 0.14, 6.18, 1.25, 0.45, lab, 9.5, DEEP, True)


# =====================================================================
# Page numbers
# =====================================================================
for i, s in enumerate(prs.slides, 1):
    for sh in s.shapes:
        if sh.has_text_frame and inch(sh.left) > 11.6 and inch(sh.top) > 6.85 and sh.text_frame.text.strip().isdigit():
            set_text(sh, str(i - 2))
prs.save(OUT)
print('saved', OUT, len(prs.slides), 'slides')
