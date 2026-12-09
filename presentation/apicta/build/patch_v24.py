# v2.4 from the owner's v2.3 canon (request of 2 Dec 2026, second brief).
#   input : Nagorik-Shathi-APICTA-2026 v2.3.pptx   (received from the owner, never modified)
#   output: Nagorik-Shathi-APICTA-2026 v2.4.pptx
# Slide numbers below are v2.3 positions.
#   40 + two new slides : UI/UX for low digital literacy (constraint -> design answer; annotated screens)
#   42, 43, 45, 46, 47  : redesigned; 44 rebuilt as a native flow and moved before 43 (hero -> process -> trust)
#   49 layered stack, 50 paired comparison, 54 new headline, 63 Dhaka DC / Jashore DR map,
#   65 zone map (DMZ / MZ), 70 depth staircase, 72 removed, 73 radial controls, 74 native roadmap,
#   75 editorial list, 76 hero with test chain, 77 test pipeline.  Page numbers are renumbered at the end.
# No new figures except the straight-line Dhaka-Jashore distance (computed in map_v24.py).
# Usage (from presentation/apicta):
#   python build/map_v24.py && node build/chart_shot.js assets/map && python build/patch_v24.py
import copy, json, os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE
from pptx.oxml.ns import qn
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.dirname(HERE))
SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.3.pptx', 'Nagorik-Shathi-APICTA-2026 v2.4.pptx'

# Reuse the drawing helpers from patch_v21.py (tb, shape, card, pic, fit_pic, disc, bar, set_text, set_two ...).
code = open(os.path.join(HERE, 'patch_v21.py'), encoding='utf8').read()
helpers = code.split('# Images reused from the deck itself')[0].replace("prs = Presentation(BACKUP)", "prs = None").replace(
    "if not os.path.exists(BACKUP):\n    shutil.copy2(CANON, BACKUP)\n", "")
exec(compile(helpers, 'patch_v21_helpers', 'exec'))
prs = Presentation(SRC)
O = {i + 1: s for i, s in enumerate(prs.slides)}          # v2.3 numbering, fixed before any reordering
SHOTS = '../../[Misc]/screenshots/'
STACK = 'assets/logos/stack/'
DARKCARD, DARKLINE = '0E4A3C', '1E5A48'
TERRA_BG, TERRA_LINE, TERRA_INK = 'FBF1EC', 'EBCDBD', 'B8653F'
SAND = 'F1EDE3'
inch = lambda v: v / 914400.0
C, M = PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE


# ---------- utilities ----------
def remove(sh):
    par = sh._element.getparent()
    if par is not None: par.remove(sh._element)

def is_chrome(sh):
    x, y = inch(sh.left), inch(sh.top)
    return (y < 1.3 and x < 1.0) or y >= 6.8 or (x >= 11.85 and y < 1.3)

def keep_chrome(s):
    for sh in list(s.shapes):
        if not is_chrome(sh): remove(sh)

def at(s, y, x=0.89, tol=0.06):
    for sh in s.shapes:
        if sh.has_text_frame and abs(inch(sh.top) - y) < tol and abs(inch(sh.left) - x) < tol: return sh
    raise KeyError((y, x))

def title(s): return at(s, 1.17)
def sources(s): return at(s, 6.86)

def set_size(shp, pt):
    for p in shp.text_frame.paragraphs:
        for r in p.runs: r.font.size = Pt(pt)

def retitle(s, text, pt=None, second=None):
    t = title(s)
    if second: set_two(t, text, second)
    else: set_text(t, text)
    if pt: set_size(t, pt)
    return t

def by_id(s, sid):
    for sh in s.shapes:
        if sh.name.split(';')[1:2] == [str(sid)]: return sh
    raise KeyError(sid)

def chip(s, x, y, w, h, text, fill='FFFFFF', line=LINE, color=DEEP, size=10, bold=True, dash=False, radius=0.18, align=C, shadow=False):
    sh = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line, lw=1, radius=radius, shadow=shadow)
    if dash and line: sh.line.dash_style = MSO_LINE.DASH
    tb(s, x + 0.06, y, w - 0.12, h, text, size, color, bold, align, M)
    return sh

def numdot(s, x, y, n, d=0.3, fill=TERRA, size=10):
    o = shape(s, MSO_SHAPE.OVAL, x - d / 2, y - d / 2, d, d, fill, 'FFFFFF', lw=1.5)
    tb(s, x - d / 2, y - d / 2, d, d, str(n), size, 'FFFFFF', True, C, M)
    return o

def icon(s, name, x, y, d, color=DEEP):
    return pic(s, f'{ICO}{name}_{color}.png', x, y, d, d)

def connector(s, x1, y1, x2, y2, color=SAGE, w=1.25, arrow=False, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(w)
    if dash: c.line.dash_style = MSO_LINE.DASH
    if arrow:
        ln = c.line._get_or_add_ln(); ln.append(ln.makeelement(qn('a:tailEnd'), {'type': 'triangle', 'w': 'med', 'len': 'med'}))
    return c

def phone(s, path, x, y, h, crop_b=0.0):
    im = Image.open(path); ar = im.size[0] / (im.size[1] * (1 - crop_b)); w = h * ar
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x - 0.07, y - 0.07, w + 0.14, h + 0.14, DEEP, radius=0.07, shadow=True)
    p = pic(s, path, x, y, w, h)
    if crop_b: p.crop_bottom = crop_b
    return w

def browser(s, path, x, y, w, crop_b=0.0):
    im = Image.open(path); h = w * im.size[1] * (1 - crop_b) / im.size[0]
    card(s, x, y, w, h + 0.22, 'FFFFFF', LINE, radius=0.03)
    for i, col in enumerate((TERRA, 'E5C07B', LEAF)):
        shape(s, MSO_SHAPE.OVAL, x + 0.1 + i * 0.13, y + 0.075, 0.07, 0.07, col)
    p = pic(s, path, x, y + 0.22, w, h)
    if crop_b: p.crop_bottom = crop_b
    connector(s, x, y + 0.22, x + w, y + 0.22, LINE, 0.75)
    return h + 0.22

def note(s, x, y, w, h, text, ico='LuInfo', size=10.5, fill=TERRA_BG, line=TERRA_LINE, ink=TERRA_INK, icol='D38862'):
    card(s, x, y, w, h, fill, line, radius=0.12, shadow=False)
    icon(s, ico, x + 0.16, y + (h - 0.26) / 2, 0.26, icol)
    tb(s, x + 0.55, y, w - 0.7, h, text, size, ink, False, anchor=M)


# ---------- slide management ----------
LST = prs.slides._sldIdLst
def sid_of(s):
    for e in LST:
        if prs.part.related_part(e.rId) is s.part: return e
def move_after(s, ref): e = sid_of(s); LST.remove(e); sid_of(ref).addnext(e)
def move_before(s, ref): e = sid_of(s); LST.remove(e); sid_of(ref).addprevious(e)
def delete(s): e = sid_of(s); rid = e.rId; LST.remove(e); prs.part.drop_rel(rid)

CHROME_SRC = O[40]
def new_slide(after, eyebrow, head, src, badge, head_pt=28):
    s = prs.slides.add_slide(CHROME_SRC.slide_layout)
    for sh in list(s.shapes): remove(sh)
    s._element.cSld.insert(0, copy.deepcopy(CHROME_SRC._element.cSld.bg))
    tree = s.shapes._spTree
    for sh in CHROME_SRC.shapes:
        if is_chrome(sh) and sh.shape_type != 13: tree.append(copy.deepcopy(sh._element))
    set_text(at(s, 0.83), eyebrow); retitle(s, head, head_pt); set_text(sources(s), src)
    icon(s, badge, 12.03, 0.83, 0.31, 'FFFFFF')
    move_after(s, after)
    return s


# =====================================================================
# UI/UX FOR LOW DIGITAL LITERACY (v2.3 slide 40 + two new slides)
# =====================================================================
s = O[40]; keep_chrome(s)
set_text(at(s, 0.83), 'UI/UX FOR LOW DIGITAL LITERACY')
retitle(s, 'Built for someone who has never used an app like this', 28)
set_text(sources(s), 'Sources: ONBOARDING-REPORT §4 (personas and constraints), §4F (voice 33/33; USSD code present), §6 '
         '(Bhorosha Design System v1.0); tests/a11y. Not yet tested with low-literacy users.')
tb(s, 0.89, 1.93, 3.8, 0.22, 'THEIR REALITY', 10, SMOKE, True)
tb(s, 5.12, 1.93, 7.3, 0.22, 'OUR DESIGN ANSWER', 10, GREEN, True)
ROWS = [
    ('LuBookOpen', 'Reads little, or not at all', 'LuMic', 'Say it, do not type it',
     'Describe what happened in your own words, by chat or by voice. A "Use your voice" button sits on every screen.'),
    ('LuLanguages', 'Thinks in Bangla, texts in Banglish', 'LuLanguages', 'Bangla first, Banglish understood',
     'Bangla type rules and Bangla numerals; Jev reads Bangla, English and Banglish messages.'),
    ('LuHand', 'Cheap Android, cracked screen', 'LuMousePointerClick', 'Big, forgiving targets',
     '17 sp base text; 48 dp minimum touch targets, 64 dp for main actions; OTP digits are never cleared.'),
    ('LuSun', 'Uses the phone outdoors', 'LuSun', 'Readable in sunlight',
     'Sunlight theme with high contrast, text scaling, and contrast checked by automated tests.'),
    ('LuLayoutGrid', 'Little experience with apps', 'LuTag', 'Nothing hidden',
     'Every status is an icon plus a word; labels always visible; no hamburger menu.'),
    ('LuSignal', 'Feature phone or weak signal', 'LuPhoneCall', 'A path without a smartphone',
     'A USSD menu answers "check my benefit". Built and simulated; it needs a telecom gateway to go live.'),
]
y = 2.22
for li, lt, ri, rt, rd in ROWS:
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.89, y, 3.85, 0.62, DEEP, radius=0.2)
    icon(s, li, 1.07, y + 0.16, 0.28, 'FFFFFF')
    tb(s, 1.5, y, 3.15, 0.62, lt, 12.5, 'FFFFFF', True, anchor=M)
    icon(s, 'LuArrowRight', 4.8, y + 0.19, 0.22, '5CB87E')
    card(s, 5.12, y, 7.33, 0.62, 'FFFFFF', LINE, radius=0.2, shadow=False)
    shape(s, MSO_SHAPE.OVAL, 5.24, y + 0.11, 0.38, 0.38, MINT)
    icon(s, ri, 5.32, y + 0.19, 0.22, '2E7D4F')
    tb(s, 5.76, y, 6.6, 0.62, [[(rt, {'bold': True, 'size': 12, 'color': DEEP})], [(rd, {'size': 9.5, 'color': SMOKE})]], 9.5, anchor=M)
    y += 0.68
note(s, 0.89, 6.38, 11.56, 0.36, 'Honest limit: these choices follow design guidance; none has been tested with low-literacy users yet.', 'LuTriangleAlert', 10)

# ---- new slide B: first contact, annotated ----
sB = new_slide(O[40], 'UI/UX FOR LOW DIGITAL LITERACY · FIRST CONTACT', 'Start by talking, not by filling in forms',
               'Sources: [Misc]/screenshots 01-landing-bn, 02-login-bn (web prototype, Bangla, 3 Sep 2026); ONBOARDING-REPORT §4F, §6; '
               'evaluation voice:bangla 33/33.', 'LuMessageCircle')
X1, X2, Y0, PH = 1.0, 3.45, 2.0, 4.55
w1 = phone(sB, SHOTS + '01-landing-bn.jpg', X1, Y0, PH)
w2 = phone(sB, SHOTS + '02-login-bn.jpg', X2, Y0, PH)
tb(sB, X1, Y0 + PH + 0.12, w1, 0.2, 'Home', 9, SMOKE, True, C)
tb(sB, X2, Y0 + PH + 0.12, w2, 0.2, 'Sign-in', 9, SMOKE, True, C)
for n, (fx, fy) in enumerate([(0.95, 0.20), (0.62, 0.47), (0.95, 0.66), (0.83, 0.875), (0.95, 0.95)], 1):
    numdot(sB, X1 + fx * w1, Y0 + fy * PH, n)
numdot(sB, X2 + 0.38 * w2, Y0 + 0.335 * PH, 6)
ITEMS = [
    ('One open question, in Bangla', 'The first screen says: tell us your situation, and we will find your opportunities.'),
    ('Talk, do not fill in forms', 'The main button starts a conversation. Your own words are enough.'),
    ('Plain warnings', 'A boxed note says that this is a prototype and the programme data are samples.'),
    ('Voice on every screen', '"Use your voice" floats above the menu. Bangla and Banglish voice commands passed 33 of 33 checks.'),
    ('Icon plus word', 'The bottom menu is always labelled. No hamburger menu, nothing hidden.'),
    ('Sign-in that forgives', 'An example number, a format hint, a "say it" button and a note on why the number is needed.'),
]
y = 1.98
for n, (h, d) in enumerate(ITEMS, 1):
    numdot(sB, 6.2, y + 0.2, n, 0.36, TERRA, 11)
    tb(sB, 6.55, y + 0.02, 5.9, 0.7, [[(h, {'bold': True, 'size': 13.5, 'color': DEEP})], [(d, {'size': 11, 'color': SMOKE})]], 11)
    if n < 6: connector(sB, 6.55, y + 0.74, 12.45, y + 0.74, LINE, 0.75)
    y += 0.79

# ---- new slide C: the answer, four screens ----
sC = new_slide(sB, 'UI/UX FOR LOW DIGITAL LITERACY · THE ANSWER', 'Answers a citizen can act on',
               'Sources: [Misc]/screenshots 03, 04, 05, 20 (web prototype, sample data, 3 Sep 2026); ONBOARDING-REPORT §4F '
               '(USSD callback and simulator: code present, no live gateway).', 'LuListChecks')
COLS = [('03-chat-bn-response.jpg', 'LuMessageCircle', 'Answer in plain Bangla', 'Which programme may fit, and why, in the citizen\'s own terms.'),
        ('04-opportunity-eligibility-trace.jpg', 'LuListChecks', 'Shows what it heard', 'Each fact behind the decision, next to what the citizen said.'),
        ('05-opportunity-documents.jpg', 'LuFileCheck', 'What to bring', 'Required and optional documents, each with the office that issues it.'),
        ('20-ussd-entitlement-check.jpg', 'LuPhoneCall', 'No smartphone? Dial in', 'A USSD menu for feature phones. Built and simulated; no live gateway yet.')]
PH = 3.5
for i, (f, ic, h, d) in enumerate(COLS):
    cx = 0.89 + i * 2.9
    w = PH * 824 / 1830
    phone(sC, SHOTS + f, cx + (2.75 - w) / 2, 1.98, PH)
    disc(sC, ic, cx + 0.02, 5.72, 0.42, GREEN)
    tb(sC, cx + 0.55, 5.66, 2.25, 0.95, [[(h, {'bold': True, 'size': 12.5, 'color': DEEP})], [(d, {'size': 10, 'color': SMOKE})]], 10)


# =====================================================================
# 42  Governance hero: commitments move off the photo
# =====================================================================
s = O[42]
for sid in range(1382, 1393): remove(by_id(s, sid))
h = by_id(s, 1378); set_size(h, 31); h.top, h.height = Inches(1.6), Inches(2.3)
by_id(s, 1379).top = Inches(4.05)
tb(s, 0.8, 4.35, 5.6, 0.25, 'HOW NAGORIK SHATHI KEEPS IT', 10, GREEN, True)
for k, (ic, t) in enumerate([('LuUserCheck', 'Staff approve every programme before citizens see it.'),
                             ('LuBadgeCheck', 'Only an administrator can mark a record verified, in a separate step from editing.'),
                             ('LuHistory', 'Every change is recorded with who made it and when.')]):
    yy = 4.72 + k * 0.72
    disc(s, ic, 0.8, yy, 0.46, GREEN)
    tb(s, 1.42, yy - 0.04, 4.95, 0.56, t, 12.5, DEEP, anchor=M)


# =====================================================================
# 44  Content pipeline, rebuilt as a native flow (moved before 43)
# =====================================================================
s = O[44]; keep_chrome(s)
STEPS = [('LuLandmark', 'Source', 'Approved .gov.bd pages only'),
         ('LuDownload', 'Fetch', 'Scraper job in the MZ: HTTPS, 15 s, 3 MB limit'),
         ('LuFileText', 'Extract', 'Fields pulled out; the source sentence is kept'),
         ('LuDatabase', 'Candidate', 'Evidence store on Ceph; duplicates flagged'),
         ('LuUserCheck', 'Moderator', 'Edits, rejects or snoozes'),
         ('LuBadgeCheck', 'Administrator', 'Approves one revision')]
CW, GAP, X0, YC, CH = 1.5, 0.22, 0.89, 2.62, 2.3
for k, (ic, h, d) in enumerate(STEPS):
    x = X0 + k * (CW + GAP)
    human = k >= 4
    card(s, x, YC, CW, CH, 'FFFFFF', GREEN if human else LINE, radius=0.08)
    tb(s, x + 0.16, YC + 0.14, 0.6, 0.25, f'{k + 1:02d}', 10, SAGE if not human else GREEN, True)
    disc(s, ic, x + 0.16, YC + 0.45, 0.5, GREEN if human else SAGE)
    tb(s, x + 0.16, YC + 1.08, CW - 0.3, 0.3, h, 12.5, DEEP, True)
    tb(s, x + 0.16, YC + 1.42, CW - 0.28, 0.8, d, 10, SMOKE)
    if k < 5: icon(s, 'LuArrowRight', x + CW + 0.02, YC + CH / 2 - 0.09, 0.18, '8FAA79' if k < 3 else '2E7D4F') if False else \
        pic(s, f'{ICO}LuArrowRight_{"5CB87E" if k < 3 else "2E7D4F"}.png', x + CW + 0.02, YC + CH / 2 - 0.09, 0.18, 0.18)
gx = lambda k: X0 + k * (CW + GAP)
for a, b, lab, col in [(0, 3, 'AUTOMATED · SCRAPER JOB IN THE MZ', SAGE), (4, 5, 'PEOPLE · STAFF REVIEW', GREEN)]:
    x1, x2 = gx(a), gx(b) + CW
    shape(s, MSO_SHAPE.RECTANGLE, x1, 2.38, x2 - x1, 0.05, col)
    tb(s, x1, 2.08, x2 - x1, 0.25, lab, 9.5, col if col == GREEN else '6F8A5C', True)
ox = gx(6) - 0.02; ow = 12.45 - ox
pic(s, f'{ICO}LuArrowRight_2E7D4F.png', ox - 0.2, YC + 0.48, 0.18, 0.18)
pic(s, f'{ICO}LuArrowRight_D38862.png', ox - 0.2, YC + 1.78, 0.18, 0.18)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, ox, YC, ow, 1.08, DEEP, radius=0.1)
tb(s, ox + 0.14, YC + 0.1, ow - 0.25, 0.9, [[('Published', {'bold': True, 'size': 12.5, 'color': 'FFFFFF'})],
                                            [('Citizens and the AI see this version', {'size': 9.5, 'color': IVMUTED})]], 10, anchor=M)
r = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, ox, YC + 1.22, ow, 1.08, 'FFFFFF', TERRA, lw=1.25, radius=0.1); r.line.dash_style = MSO_LINE.DASH
tb(s, ox + 0.14, YC + 1.32, ow - 0.25, 0.9, [[('Rejected', {'bold': True, 'size': 12.5, 'color': TERRA_INK})],
                                             [('Stays private', {'size': 9.5, 'color': SMOKE})]], 10, anchor=M)
card(s, 0.89, 5.3, 11.56, 0.95, MINT, None, radius=0.15, shadow=False)
disc(s, 'LuShieldCheck', 1.1, 5.5, 0.55, DEEP)
tb(s, 1.85, 5.3, 10.4, 0.95, [[('Nothing the scraper finds reaches a citizen, or the AI, until a person approves it.', {'bold': True, 'size': 14, 'color': DEEP})],
                             [('Approval and verification are separate steps, done by different roles.', {'size': 11, 'color': SMOKE})]], 11, anchor=M)


# =====================================================================
# 43  Trust states: chart card with a heading, screenshot in a browser frame, desk check as a callout
# =====================================================================
s = O[43]
para = by_id(s, 1400); set_size(para, 12.5)
for sid in (1401, 1403, 1405, 1410, 1411): remove(by_id(s, sid))
chart = by_id(s, 1402); chart_el = chart._element
card(s, 0.89, 3.2, 5.6, 3.48, 'FFFFFF', LINE, radius=0.04)
tb(s, 1.08, 3.32, 5.2, 0.25, 'Highest confidence a citizen can see, by trust state', 10.5, GREEN, True)
chart_el.getparent().remove(chart_el); s.shapes._spTree.append(chart_el)
chart.left, chart.top, chart.width, chart.height = Inches(1.02), Inches(3.62), Inches(5.34), Inches(3.0)
shot = by_id(s, 1404); blob_ = shot.image.blob; remove(shot)
open('assets/_v24_trust_shot.png', 'wb').write(blob_)
hb = browser(s, 'assets/_v24_trust_shot.png', 6.85, 1.86, 5.6)
note(s, 6.85, 1.86 + hb + 0.14, 5.6, 6.68 - (1.86 + hb + 0.14),
     'Example desk check: Old Age Allowance recorded at Tk 700 (FY2026-27 news, up from 600) and left "pending review" '
     'until checked against the official circular.', 'LuSearchCheck', 9.5)


# =====================================================================
# 45  Civic layer: features as icon cards
# =====================================================================
s = O[45]
for sh in list(s.shapes):
    if sh.name.split(';')[1:2] and 1438 <= int(sh.name.split(';')[1]) <= 1458: remove(sh)
by_id(s, 1437).top = Inches(0.62)
FEAT = [('LuMegaphone', 'Issue reporting', 'Photo and location; moderated; tracked to completion.'),
        ('LuFlag', 'Budget flags', 'Escalates when 2+ residents and 50% of verified residents flag.'),
        ('LuUsers', 'Beneficiaries', 'Enrolment, entitlements and payments in one record.'),
        ('LuLink2', 'Tamper-evident ledger', 'Two SHA-256 hash chains, auditable offline.'),
        ('LuChartBar', 'Leader and officer views', 'Union to upazila roll-up; 5 rule-based anomaly checks.'),
        ('LuGlobe', 'Public page, no login', 'Budget totals without personal data.')]
for k, (ic, h, d) in enumerate(FEAT):
    x = 5.94 + (k % 2) * 3.31; y = 1.3 + (k // 2) * 1.3
    card(s, x, y, 3.18, 1.17, 'FFFFFF', LINE, radius=0.08)
    disc(s, ic, x + 0.18, y + 0.2, 0.5, MINT, '2E7D4F')
    tb(s, x + 0.82, y + 0.17, 2.25, 0.3, h, 12.5, DEEP, True)
    tb(s, x + 0.82, y + 0.48, 2.25, 0.62, d, 10, SMOKE)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 5.94, 5.3, 6.5, 1.25, DEEP, radius=0.08)
disc(s, 'LuTriangleAlert', 6.16, 5.62, 0.6, 'D38862')
tb(s, 6.95, 5.42, 5.3, 0.25, 'WHY IT IS HELD BACK', 10, LEAF, True)
tb(s, 6.95, 5.7, 5.3, 0.75, 'It needs union partners, legal review and security work first. Hash chains give tamper evidence; they are not a blockchain.', 11.5, 'FFFFFF')


# =====================================================================
# 46  Civic screens: 2 x 2 browser windows, numbered captions on the left
# =====================================================================
s = O[46]; keep_chrome(s)
retitle(s, 'Four civic screens, run on sample data', 28)
SCR = [('12-leader-portal-anomalies.jpg', 0.155, 'Leader portal', 'Five rule-based anomaly checks flag unusual budget lines.'),
       ('14-officer-escalation-queue.jpg', 0.0, 'Officer escalation queue', 'A flag escalates when 2+ residents and 50% of verified residents agree.'),
       ('17-admin-ledger-integrity.jpg', 0.0, 'Ledger integrity', 'Two SHA-256 hash chains; anyone can re-check them offline. Chain intact.'),
       ('19-public-transparency-page.jpg', 0.4714, 'Public transparency page', 'Budget totals with no login and no personal data.')]
for k, (f, cb, h, d) in enumerate(SCR):
    x = 5.95 + (k % 2) * 3.3; y = 1.86 + (k // 2) * 2.46
    browser(s, SHOTS + f, x, y, 3.2, cb)
    numdot(s, x + 3.12, y + 0.08, k + 1, 0.34, GREEN, 11)
    yy = 1.95 + k * 0.98
    numdot(s, 1.07, yy + 0.18, k + 1, 0.36, GREEN, 11)
    tb(s, 1.42, yy, 4.25, 0.9, [[(h, {'bold': True, 'size': 13.5, 'color': DEEP})], [(d, {'size': 11, 'color': SMOKE})]], 11)
note(s, 0.89, 5.95, 4.8, 0.72, 'Every alert on these screens fired on seeded sample data in five sample unions. No union uses this module today.', 'LuInfo', 10)


# =====================================================================
# 47  Hero: AI versus rules, as two tiles
# =====================================================================
s = O[47]
h = by_id(s, 1490); set_size(h, 34); h.top, h.height = Inches(1.35), Inches(2.4)
by_id(s, 1491).top = Inches(3.95)
for k, (fill, ink, sub, ic, icol, lab, body) in enumerate([
        ('FFFFFF', DEEP, SMOKE, 'LuSparkles', '2E7D4F', 'AI', 'Reads what the citizen means (Bangla, English, Banglish) and writes the explanation, which is then checked.'),
        (DEEP, 'FFFFFF', IVMUTED, 'LuScale', '5CB87E', 'RULES', 'Decide eligibility from verified programme records. Same facts, same answer, every time.')]):
    x = 0.8 + k * 2.85
    card(s, x, 4.3, 2.7, 1.95, fill, LINE if k == 0 else None, radius=0.07)
    icon(s, ic, x + 0.22, 4.5, 0.4, icol)
    tb(s, x + 0.75, 4.52, 1.8, 0.36, lab, 15, ink, True, anchor=M)
    tb(s, x + 0.22, 5.05, 2.3, 1.5, body, 11, sub)


# =====================================================================
# 49  Technology stack as layers
# =====================================================================
s = O[49]; keep_chrome(s)
retitle(s, 'Mainstream, proven tools at every layer', 28)
LAYERS = [
    ('Apps', 'What citizens and staff use', GREEN,
     [('flutter', 'Flutter', 'Android app'), ('dart', 'Dart', 'App language'), ('google_play', 'Google Play', 'Distribution'),
      ('nextjs_15', 'Next.js 15', 'Web, API, admin'), ('react_19', 'React 19', 'Web UI'), ('tailwind', 'Tailwind', 'Design system')]),
    ('Application core', 'Rules, AI pipeline, sign-in', GREEN,
     [('typescript', 'TypeScript', 'Strict backend'), ('zod', 'Zod', 'Validation'), ('drizzle_orm', 'Drizzle ORM', 'Data access'),
      ('firebase_auth', 'Firebase Auth', 'Email sign-in'), ('openstreetmap', 'OpenStreetMap', 'Maps'), ('vitest', 'Vitest', 'Tests')]),
    ('Data', 'Records, cache, events, files', DEEP,
     [('mysql_innodb', 'MySQL InnoDB', 'On PayNext'), ('redis', 'Redis', 'Cache'), ('kafka', 'Kafka', 'Events'),
      ('ceph', 'Ceph', 'Storage'), ('turso_libsql', 'Turso / libSQL', 'Database today')]),
    ('Platform', 'PayNext DC and DR', DEEP,
     [('cloudflare', 'Cloudflare', 'Edge'), ('kubernetes', 'Kubernetes', 'Runtime'), ('docker', 'Docker', 'Images'), ('vault', 'Vault', 'Secrets')]),
    ('Delivery', 'Every release is checked', DEEP,
     [('gitlab', 'GitLab', 'Source, CI'), ('sonarqube', 'SonarQube', 'Quality gate'), ('argo_cd', 'Argo CD', 'Delivery')]),
    ('Observability', 'Seeing problems early', DEEP,
     [('prometheus', 'Prometheus', 'Metrics'), ('grafana', 'Grafana', 'Dashboards'), ('elastic', 'Elastic', 'APM, logs')]),
]
y = 1.92
for name, purpose, col, tools in LAYERS:
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.89, y, 2.45, 0.7, col, radius=0.14)
    tb(s, 1.05, y, 2.2, 0.7, [[(name, {'bold': True, 'size': 12.5, 'color': 'FFFFFF'})], [(purpose, {'size': 9, 'color': 'DCE9DF'})]], 10, anchor=M)
    card(s, 3.45, y, 9.0, 0.7, 'FFFFFF', LINE, radius=0.14, shadow=False)
    for j, (lg, tn, role) in enumerate(tools):
        x = 3.6 + j * 1.47
        pic(s, f'{STACK}{lg}.png', x, y + 0.21, 0.28, 0.28)
        tb(s, x + 0.34, y + 0.1, 1.12, 0.5, [[(tn, {'bold': True, 'size': 9.5, 'color': DEEP})], [(role, {'size': 8.5, 'color': SMOKE})]], 9, anchor=M)
    y += 0.78


# =====================================================================
# 50  Engineering scale: test count as the hero, paired comparison on the right
# =====================================================================
s = O[50]; keep_chrome(s)
retitle(s, 'The repository and the shipped backend, side by side', 28)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.89, 1.95, 3.7, 4.72, DEEP, radius=0.06)
disc(s, 'LuFlaskConical', 1.15, 2.2, 0.62, LEAF)
tb(s, 1.15, 2.95, 3.3, 1.15, '949', 66, 'FFFFFF', True)
tb(s, 1.15, 4.2, 3.3, 0.4, 'automated tests', 17, 'FFFFFF', True)
tb(s, 1.15, 4.7, 3.2, 1.0, '945 pass. The 4 failures come from one test file that lags the code.', 11.5, IVMUTED)
tb(s, 1.15, 5.75, 3.2, 0.7, 'This repository, vitest run of 1 Nov 2026', 9.5, LEAF, True)
LX = 5.0
for k, (lab, colr) in enumerate([('This repository', SAGE), ('Shipped backend (BE 649548e)', GREEN)]):
    xx = LX + 2.25 + k * 1.95
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, xx, 2.05, 0.18, 0.18, colr, radius=0.3)
    tb(s, xx + 0.26, 1.99, 1.6 if k == 0 else 3.0, 0.3, lab, 10.5, DEEP, True, anchor=M)
PAIRS = [('Service modules', 19, 20), ('Route files', 60, 71), ('Handlers', 86, 102), ('Database tables', 47, 50)]
SCALE = 4.6 / 110
for k, (lab, a, b) in enumerate(PAIRS):
    yy = 2.55 + k * 0.86
    tb(s, LX, yy, 2.1, 0.62, lab, 13, DEEP, True, anchor=M)
    for j, (v, colr) in enumerate([(a, SAGE), (b, GREEN)]):
        by = yy + 0.04 + j * 0.3
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, LX + 2.25, by, v * SCALE, 0.24, colr, radius=0.3)
        tb(s, LX + 2.25 + v * SCALE + 0.1, by - 0.02, 0.8, 0.28, str(v), 11.5, DEEP, True, anchor=M)
    if k < 3: connector(s, LX, yy + 0.75, 12.45, yy + 0.75, LINE, 0.75)
card(s, LX, 6.05, 7.45, 0.6, MINT, None, radius=0.2, shadow=False)
icon(s, 'LuCircleCheck', LX + 0.18, 6.2, 0.3, '2E7D4F')
tb(s, LX + 0.6, 6.05, 6.7, 0.6, [[('The shipped backend also has ', {'color': DEEP}), ('a scraper, and Google and email sign-in.', {'bold': True, 'color': DEEP})]], 11.5, anchor=M)


# =====================================================================
# 54  New headline
# =====================================================================
t = retitle(O[54], 'Sure facts are used. ', second='Unsure ones become a question.')
set_size(t, 28)


# =====================================================================
# 63  Dhaka DC and Jashore DR on a map, hardware alongside
# =====================================================================
s = O[63]; keep_chrome(s)
pins = json.load(open('assets/map/pins.json'))
retitle(s, f'Two sites, {pins["km"]} km apart: Dhaka DC and Jashore DR', 26)
set_text(sources(s), 'Sources: PayNext infrastructure asset summary and DC & DR network diagram (owner-supplied); product owner, 2 Dec 2026 '
         '(DC in Dhaka, DR in Jashore). Map: Natural Earth, public domain. Distance is straight-line.')
MX, MY = 0.89, 1.85
pic(s, 'assets/map/bd_sites.png', MX, MY, *pins['box'])
fr = shape(s, MSO_SHAPE.RECTANGLE, MX, MY, *pins['box'], None, LINE, lw=1)
dcx, dcy = MX + pins['dc'][0], MY + pins['dc'][1]
drx, dry = MX + pins['dr'][0], MY + pins['dr'][1]
card(s, dcx + 0.22, dcy - 0.33, 1.42, 0.62, 'FFFFFF', LINE, radius=0.12)
tb(s, dcx + 0.32, dcy - 0.29, 1.3, 0.55, [[('PRIMARY DC', {'bold': True, 'size': 8.5, 'color': GREEN})], [('Dhaka', {'bold': True, 'size': 13, 'color': DEEP})]], 10)
card(s, drx - 0.25, dry + 0.24, 1.25, 0.62, 'FFFFFF', LINE, radius=0.12)
tb(s, drx - 0.15, dry + 0.28, 1.15, 0.55, [[('DR SITE', {'bold': True, 'size': 8.5, 'color': GREEN})], [('Jashore', {'bold': True, 'size': 13, 'color': DEEP})]], 10)
ax_, ay_ = MX + pins['arc_mid'][0], MY + pins['arc_mid'][1]
tb(s, ax_ - 0.6, ay_ - 0.45, 1.2, 0.22, f'{pins["km"]} km', 10, DEEP, True, C)
RX = 5.2
for k, (fill, ink, sub, tag, city, body) in enumerate([
        (DEEP, 'FFFFFF', IVMUTED, 'PRIMARY DATA CENTRE', 'Dhaka', 'Cloudflare edge, two Palo Alto perimeter firewalls, the DMZ, Kubernetes and the MySQL primary.'),
        ('FFFFFF', DEEP, SMOKE, 'DISASTER RECOVERY', 'Jashore', 'The same layers again. Receives asynchronous replication from Dhaka over a secure tunnel.')]):
    x = RX + k * 3.7
    card(s, x, 1.85, 3.55, 1.9, fill, LINE if k else None, radius=0.07)
    disc(s, 'LuBuilding2' if k == 0 else 'LuRefreshCw', x + 0.22, 2.05, 0.5, LEAF if k == 0 else GREEN)
    tb(s, x + 0.85, 2.03, 2.6, 0.55, [[(tag, {'bold': True, 'size': 9, 'color': LEAF if k == 0 else GREEN})], [(city, {'bold': True, 'size': 17, 'color': ink})]], 10)
    tb(s, x + 0.22, 2.75, 3.15, 0.95, body, 10.5, sub)
tb(s, RX, 3.98, 7.3, 0.25, 'ENTERPRISE HARDWARE (ASSET SUMMARY)', 10, GREEN, True)
HW = [('9', 'core switches', 'Catalyst 9300, Nexus 93180YC'), ('12', 'routers', 'Cisco C8200-1N-4T'),
      ('6', 'firewalls', 'Cisco 3105 NGFW, Palo Alto PA-1410'), ('8', 'servers', 'Cisco UCS C240 M7'),
      ('47+', 'high-speed links', '10G SFP, 40G copper, 25G'), ('3', 'mgmt switches', 'Cisco C1300'),
      ('48+', 'physical cables', 'Backbone power, Cat6'), ('PCI DSS', 'compliant hosting', 'PayNext DC and DR')]
for k, (num, lab, model) in enumerate(HW):
    x = RX + (k % 4) * 1.85; y = 4.3 + (k // 4) * 1.2
    card(s, x, y, 1.73, 1.1, 'FFFFFF' if k < 7 else MINT, LINE if k < 7 else None, radius=0.07, shadow=False)
    tb(s, x + 0.14, y + 0.08, 1.5, 0.4, num, 19 if k < 7 else 15, GREEN, True, anchor=M)
    tb(s, x + 0.14, y + 0.48, 1.5, 0.22, lab, 10, DEEP, True)
    tb(s, x + 0.14, y + 0.7, 1.5, 0.38, model, 8.5, SMOKE)


# =====================================================================
# 65  Zone map: perimeter > DMZ > (FTD wall) > MZ with workloads, utility and the data core
# =====================================================================
s = O[65]; keep_chrome(s)
# users
tb(s, 0.89, 2.0, 1.2, 0.22, 'USERS', 9.5, SMOKE, True)
for k, (ic, lab) in enumerate([('LuSmartphone', 'Android app'), ('LuGlobe', 'Citizen web'), ('LuUsers', 'Staff, via VPN')]):
    yy = 2.45 + k * 1.05
    disc(s, ic, 1.18, yy, 0.5, GREEN)
    tb(s, 0.8, yy + 0.55, 1.26, 0.25, lab, 9, DEEP, True, C)
# perimeter
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 2.2, 1.88, 8.75, 4.85, 'EEF3EC', SAGE, lw=1, radius=0.04)
tb(s, 2.35, 1.96, 2.5, 0.22, 'PERIMETER', 9.5, '6F8A5C', True)
chip(s, 2.35, 2.85, 1.45, 0.62, 'Cloudflare edge', 'FFFFFF', LINE, DEEP, 9.5)
chip(s, 2.35, 3.75, 1.45, 0.78, 'Palo Alto PA-1410 perimeter firewalls', 'FFFFFF', LINE, DEEP, 9)
# DMZ
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 3.95, 2.22, 6.85, 4.33, 'DDEBDD', LEAF, lw=1.25, radius=0.04)
tb(s, 4.1, 2.3, 3.0, 0.22, 'DMZ · PUBLIC-FACING, NO DATA', 9.5, GREEN, True)
for k, lab in enumerate(['WAF', 'API gateway', 'Jump server']):
    chip(s, 4.1, 2.85 + k * 0.82, 1.35, 0.58, lab, 'FFFFFF', LEAF, DEEP, 10)
# MZ behind the server-farm firewall
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 5.65, 2.75, 5.0, 3.62, 'FFFFFF', DEEP, lw=3, radius=0.04)
chip(s, 5.8, 2.6, 2.35, 0.3, 'Cisco FTD 3105 firewalls', DEEP, None, 'FFFFFF', 9, radius=0.5)
tb(s, 7.45, 5.85, 1.45, 0.3, 'MZ · PRIVATE', 9.5, DEEP, True, anchor=M)
tb(s, 5.8, 3.05, 1.5, 0.2, 'WORKLOADS', 8.5, GREEN, True)
for k, lab in enumerate(['citizen runtime', 'admin runtime', 'worker · jobs', 'AI gateway', 'scraper · no DB']):
    chip(s, 5.8, 3.3 + k * 0.58, 1.5, 0.46, lab, GREEN, None, 'FFFFFF', 9)
tb(s, 7.45, 3.05, 1.4, 0.2, 'UTILITY', 8.5, SMOKE, True)
chip(s, 7.45, 3.3, 1.4, 0.6, 'Grafana · Prometheus', SAND, LINE, DEEP, 9)
chip(s, 7.45, 4.02, 1.4, 0.6, 'Elastic APM · Loki', SAND, LINE, DEEP, 9)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 9.0, 3.0, 1.5, 3.2, DEEP, radius=0.07)
tb(s, 9.12, 3.08, 1.3, 0.22, 'DATA', 8.5, LEAF, True)
for k, lab in enumerate(['MySQL InnoDB', 'Redis', 'Vault', 'Kafka', 'Ceph']):
    chip(s, 9.12, 3.35 + k * 0.55, 1.26, 0.44, lab, DARKCARD, DARKLINE, 'FFFFFF', 9)
# egress
tb(s, 11.12, 2.0, 1.35, 0.4, 'EGRESS ALLOW-LIST', 9.5, SMOKE, True)
for k, lab in enumerate(['Jev and LLM providers', 'gov.bd sites', 'Firebase, OSM']):
    chip(s, 11.12, 2.55 + k * 0.78, 1.33, 0.6, lab, 'FFFFFF', SAGE, DEEP, 9, dash=True)
tb(s, 11.12, 4.95, 1.33, 0.6, 'Out only through egress proxies', 9, SMOKE, False, C)
# path of one question
for n, (x, y) in enumerate([(3.75, 2.95), (3.75, 3.85), (5.4, 2.95), (5.4, 3.77), (5.72, 2.75), (7.25, 3.4), (10.5, 3.57)], 1):
    numdot(s, x, y, n, 0.28, TERRA, 9)
tb(s, 0.8, 5.65, 1.35, 0.95, [[('1 → 7', {'bold': True, 'size': 10, 'color': TERRA_INK})], [('the path of one citizen question', {'size': 9, 'color': SMOKE})]], 9, align=C)


# =====================================================================
# 70  Five layers as a staircase: each wall deeper and darker
# =====================================================================
s = O[70]; keep_chrome(s)
LAY5 = [('LuCloud', 'Edge', 'Cloudflare and Palo Alto perimeter firewalls.', 'Internet traffic stops here unless allowed.'),
        ('LuBrickWall', 'DMZ', 'WAF, API gateway and jump server.', 'Public-facing; holds no data.'),
        ('LuShield', 'Server-farm firewall', 'Cisco FTD 3105 between the DMZ and the MZ.', 'Only listed connections pass.'),
        ('LuBoxes', 'MZ workloads', 'Citizen, admin, worker, AI gateway and scraper runtimes on Kubernetes.', 'No public address.'),
        ('LuDatabase', 'MZ data and utility', 'MySQL, Redis, Vault, Kafka, Ceph; monitoring in the utility zone.', 'Reached only by the runtimes.')]
FILLS = [('DBE8D7', DEEP, SMOKE, '2E7D4F'), ('B7D3BC', DEEP, '3F4E46', '083F34'), ('5CB87E', DEEP, '163D30', '083F34'),
         ('2E7D4F', 'FFFFFF', 'E1EEE4', 'FFFFFF'), ('083F34', 'FFFFFF', IVMUTED, '5CB87E')]
disc(s, 'LuSmartphone', 0.89, 5.95, 0.6, TERRA)
tb(s, 0.7, 5.55, 1.0, 0.3, 'Citizen', 10, DEEP, True, C)
for k, ((ic, name, body, stop), (fill, ink, sub, icol)) in enumerate(zip(LAY5, FILLS)):
    x = 1.75 + k * 2.15; top = 3.25 - k * 0.32
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, top, 2.05, 6.68 - top, fill, radius=0.05)
    tb(s, x + 0.18, top + 0.15, 0.8, 0.4, f'{k + 1:02d}', 20, icol, True)
    icon(s, ic, x + 1.5, top + 0.18, 0.36, icol)
    tb(s, x + 0.18, top + 0.68, 1.75, 0.55, name, 14, ink, True)
    tb(s, x + 0.18, top + 1.28, 1.75, 1.3, body, 10.5, sub)
    tb(s, x + 0.18, 6.0, 1.75, 0.55, stop, 10, ink, True)
tb(s, 1.75, 1.92, 6.0, 0.3, 'Each step inward is harder to reach, and closer to the data.', 11, SMOKE)


# =====================================================================
# 72  Hosting move: removed at the owner's request
# =====================================================================
delete(O[72])


# =====================================================================
# 73  Security controls around one core
# =====================================================================
s = O[73]; keep_chrome(s)
CX, CY, R0 = 6.67, 4.3, 1.15
ring = shape(s, MSO_SHAPE.OVAL, CX - 1.45, CY - 1.45, 2.9, 2.9, None, LEAF, lw=1.25); ring.line.dash_style = MSO_LINE.DASH
CTRL = [('LuShieldCheck', 'HOSTING', 'PCI DSS hosting', 'Runs on PayNext\'s PCI DSS-compliant infrastructure.'),
        ('LuBrickWall', 'NETWORK', 'WAF and two firewall layers', 'Palo Alto perimeter, Cisco FTD server farm.'),
        ('LuKeyRound', 'IDENTITY', 'Sign-in and sessions', 'scrypt PINs, lockout, rotating tokens.'),
        ('LuLockKeyhole', 'SECRETS', 'Secrets in Vault', 'No keys in environment files.'),
        ('LuEyeOff', 'DATA', 'Data minimisation', 'Redaction before AI; encrypted health data.'),
        ('LuLink2', 'AUDIT', 'Tamper-evident audit', 'Hash-chained ledger and staff actions.')]
for k, (ic, tag, h, d) in enumerate(CTRL):
    left = k < 3; row = k % 3
    x = 0.89 if left else 8.55; y = 2.0 + row * 1.58
    cy = y + 0.66
    ex = CX - 1.45 if left else CX + 1.45
    dy = (cy - CY) * 0.75
    connector(s, x + 3.9 if left else x, cy, CX + (-1 if left else 1) * (1.45 ** 2 - dy ** 2) ** 0.5, CY + dy, SAGE, 1.25)
    card(s, x, y, 3.9, 1.32, 'FFFFFF', LINE, radius=0.08)
    disc(s, ic, x + 0.2, y + 0.38, 0.56, GREEN)
    tb(s, x + 0.95, y + 0.16, 2.8, 0.2, tag, 8.5, LEAF, True)
    tb(s, x + 0.95, y + 0.38, 2.8, 0.3, h, 13, DEEP, True)
    tb(s, x + 0.95, y + 0.7, 2.8, 0.55, d, 10.5, SMOKE)
shape(s, MSO_SHAPE.OVAL, CX - R0, CY - R0, 2 * R0, 2 * R0, DEEP, shadow=True)
icon(s, 'LuShield', CX - 0.25, CY - 0.75, 0.5, 'FFFFFF')
tb(s, CX - 1.0, CY - 0.15, 2.0, 0.3, 'Nagorik Shathi', 13, 'FFFFFF', True, C)
tb(s, CX - 1.0, CY + 0.17, 2.0, 0.25, 'on PayNext DC and DR', 9.5, IVMUTED, False, C)


# =====================================================================
# 74  Migration roadmap, native
# =====================================================================
s = O[74]; keep_chrome(s)
PH7 = [('Urgent security fixes', 'Backup and restore test'), ('Reliable publishing', 'Verify each live service'),
       ('Containers on PayNext Kubernetes', 'SonarQube and Argo CD'), ('Data to MySQL InnoDB', 'Secrets to Vault'),
       ('Isolated scraper', 'Egress allow-list'), ('AI gateway', 'Provider limits'), ('Launch checks', 'Independent security test')]
CW, G, X0 = 1.56, 0.106, 0.89
cx = lambda k: X0 + k * (CW + G)
for a, b, lab, fill, ink in [(0, 1, 'NOW', DEEP, 'FFFFFF'), (2, 3, 'NEXT', GREEN, 'FFFFFF'), (4, 6, 'LATER', MINT, DEEP)]:
    chip(s, cx(a), 1.98, cx(b) + CW - cx(a), 0.42, lab, fill, None, ink, 11, radius=0.5)
shape(s, MSO_SHAPE.RECTANGLE, cx(0) + CW / 2, 3.14, cx(6) - cx(0), 0.05, SAGE)
for k, (h, d) in enumerate(PH7):
    x = cx(k); mid = x + CW / 2
    col = DEEP if k < 2 else GREEN if k < 4 else LEAF
    shape(s, MSO_SHAPE.OVAL, mid - 0.27, 2.9, 0.54, 0.54, col, 'FFFFFF', lw=2)
    tb(s, mid - 0.27, 2.9, 0.54, 0.54, str(k), 13, 'FFFFFF', True, C, M)
    card(s, x, 3.7, CW, 1.95, 'FFFFFF', LINE, radius=0.07)
    tb(s, x + 0.13, 3.83, CW - 0.24, 0.2, f'PHASE {k}', 8.5, LEAF, True)
    tb(s, x + 0.13, 4.07, CW - 0.24, 0.8, h, 12, DEEP, True)
    connector(s, x + 0.13, 4.88, x + CW - 0.13, 4.88, LINE, 0.75)
    icon(s, 'LuCircleCheck', x + 0.13, 5.02, 0.22, '2E7D4F')
    tb(s, x + 0.42, 4.97, CW - 0.5, 0.65, d, 10, SMOKE)
card(s, 0.89, 5.95, 11.56, 0.62, MINT, None, radius=0.25, shadow=False)
icon(s, 'LuListChecks', 1.08, 6.12, 0.28, '083F34')
tb(s, 1.5, 5.95, 10.8, 0.62, [[('Every phase ends with a check ', {'bold': True}), ('before the next one starts. Phases 0 and 1 fix what runs today; '
                                                                                  'phases 2 to 6 move it onto PayNext.', {})]], 11.5, DEEP, anchor=M)


# =====================================================================
# 75  Privacy by data type: statement panel + editorial list
# =====================================================================
s = O[75]; keep_chrome(s)
retitle(s, 'We protect sensitive data by needing less of it', 28)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.89, 1.95, 3.6, 4.72, DEEP, radius=0.06)
disc(s, 'LuEyeOff', 1.15, 2.2, 0.62, LEAF)
tb(s, 1.15, 3.05, 3.1, 1.9, 'The safest personal data is the data the system never collects.', 19, 'FFFFFF', True, spacing=1.05)
tb(s, 1.15, 4.55, 3.1, 1.3, 'Each data type keeps only what a rule or a service needs, for as long as it needs it.', 11.5, IVMUTED)
PRIV = [('LuUser', 'Accounts', 'Limited staff access; revocable sessions.'),
        ('LuIdCard', 'Profile facts', 'Only what a rule needs; sensitive fields encrypted.'),
        ('LuMessageCircle', 'Chats', 'Retention limits; identifiers removed before AI.'),
        ('LuHistory', 'Eligibility history', 'Only the facts the rule used.'),
        ('LuMic', 'Speech', 'Consent first; not stored by default.'),
        ('LuSmartphone', 'Phone cache', 'Expires; cleared at sign-out; no cloud backup.')]
for k, (ic, h, d) in enumerate(PRIV):
    x = 4.85 + (k % 2) * 3.85; y = 2.0 + (k // 2) * 1.55
    disc(s, ic, x, y + 0.08, 0.6, MINT, '2E7D4F')
    tb(s, x + 0.82, y + 0.05, 2.85, 0.32, h, 14, DEEP, True)
    tb(s, x + 0.82, y + 0.42, 2.85, 0.8, d, 11.5, SMOKE)
    if k < 4: connector(s, x, y + 1.35, x + 3.6, y + 1.35, LINE, 0.75)


# =====================================================================
# 76  Hero: what "winning" is tested against
# =====================================================================
s = O[76]
h = by_id(s, 2126); set_size(h, 31); h.top, h.height = Inches(1.35), Inches(2.25)
by_id(s, 2127).top = Inches(3.75)
tb(s, 0.8, 4.05, 5.6, 0.25, 'SO WE TEST EVERY LINK OF THAT', 10, GREEN, True)
for k, (ic, t) in enumerate([('LuSearch', 'Find the right programme'), ('LuMessageCircle', 'Understand what the citizen said'),
                             ('LuScale', 'Decide eligibility correctly'), ('LuShieldCheck', 'Explain it without contradictions')]):
    yy = 4.42 + k * 0.58
    disc(s, ic, 0.8, yy, 0.42, GREEN)
    tb(s, 1.38, yy - 0.04, 4.9, 0.5, t, 13, DEEP, True, anchor=M)


# =====================================================================
# 77  Evaluation scope as a test pipeline
# =====================================================================
s = O[77]; keep_chrome(s)
STG = [('FIND', 'LuSearch', [('500', 'search queries', 'Is the right programme in the top 1 or top 3?')]),
       ('UNDERSTAND', 'LuMessageCircle', [('116', 'messages', 'Are the facts about the writer read correctly?')]),
       ('DECIDE', 'LuScale', [('200', 'profiles', 'Does the engine agree with the expected verdicts?'),
                              ('1,294', 'generated cases', 'Engine replay on a large corpus.')]),
       ('EXPLAIN', 'LuShieldCheck', [('49', 'prose pairs', 'Does the verifier catch contradictions? 14 held out.')])]
CWD = 2.82
for k, (stage, ic, sets) in enumerate(STG):
    x = 0.89 + k * 2.92
    ch = s.shapes.add_shape(MSO_SHAPE.CHEVRON if k else MSO_SHAPE.PENTAGON, Inches(x), Inches(1.95), Inches(CWD + 0.12), Inches(0.52))
    ch.fill.solid(); ch.fill.fore_color.rgb = rgb([SAGE, LEAF, GREEN, DEEP][k]); ch.line.fill.background()
    tb(s, x + (0.35 if k else 0.18), 1.95, CWD - 0.4, 0.52, f'{k + 1}  {stage}', 11.5, 'FFFFFF', True, anchor=M)
    n = len(sets); hh = (3.55 - 0.12 * (n - 1)) / n
    for j, (num, lab, q) in enumerate(sets):
        y = 2.72 + j * (hh + 0.12)
        card(s, x, y, CWD, hh, 'FFFFFF', LINE, radius=0.06)
        icon(s, ic, x + CWD - 0.52, y + 0.2, 0.32, '5CB87E')
        tb(s, x + 0.22, y + 0.15, 2.2, 0.7, num, 34 if n == 1 else 26, GREEN, True)
        tb(s, x + 0.22, y + (0.95 if n == 1 else 0.68), 2.4, 0.3, lab, 13.5, DEEP, True)
        tb(s, x + 0.22, y + (1.32 if n == 1 else 1.0), 2.4, 0.7, q, 11, SMOKE)
note(s, 0.89, 6.4, 11.56, 0.38, 'All test data is synthetic and was labelled by one person. None of it is field evidence.', 'LuTriangleAlert', 10.5)


# =====================================================================
# Order and page numbers
# =====================================================================
move_before(O[44], O[43])
for i, s in enumerate(prs.slides, 1):
    for sh in s.shapes:
        if sh.has_text_frame and inch(sh.left) > 11.6 and inch(sh.top) > 6.85 and sh.text_frame.text.strip().isdigit():
            set_text(sh, str(i - 2))
prs.save(OUT)
print('saved', OUT, len(prs.slides), 'slides')
