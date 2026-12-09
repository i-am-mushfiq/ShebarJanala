# Edits to the owner's canon "Nagorik-Shathi-APICTA-2026 v2.1.pptx" (2 Dec 2026 request):
#   slides 4-5 rebuilt (demand/supply paradox, "Accessibility"), 6 card layout, 7 visible chain links,
#   9 more emotional wording, 13 tidied and in US dollars, 16 plainer language, 19-20 logos with
#   strengths and gaps, and every chart picture replaced by a labelled chart (charts_v21.py).
# Always starts from the untouched copy, so it can be re-run.  Usage (from presentation/apicta):
#   python build/charts_v21.py && node build/chart_shot.js && python build/patch_v21.py
import copy, io, json, os, shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CANON = 'Nagorik-Shathi-APICTA-2026 v2.1.pptx'
BACKUP = 'Nagorik-Shathi-APICTA-2026 v2.1 (as received).pptx'
ICO, LOGO, CH = 'assets/icons_green/', 'assets/logos/', 'assets/charts_v21/'
DEEP, GREEN, LEAF, SAGE, MINT, TERRA = '083F34', '2E7D4F', '5CB87E', '8FAA79', 'DBE8D7', 'D38862'
CREAM, CARD, LINE, SMOKE, IVORY, IVMUTED = 'F8F6EF', 'FBF8F1', 'DED8CC', '4F5D55', 'F8F6EF', 'C5D5CA'
F = 'Montserrat'

if not os.path.exists(BACKUP):
    shutil.copy2(CANON, BACKUP)
prs = Presentation(BACKUP)
S = lambda n: prs.slides[n - 1]


# ---------- helpers ----------
def rgb(h): return RGBColor.from_string(h)

def tb(s, x, y, w, h, text, size=14, color=DEEP, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
       spacing=None, italic=False, space_after=0):
    """Text box; text may be a string (\n = new paragraph) or a list of paragraphs, each a list of (text, overrides)."""
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    paras = text if isinstance(text, list) else [[(line, {})] for line in text.split('\n')]
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing: p.line_spacing = spacing
        if space_after: p.space_after = Pt(space_after)
        for t, o in runs:
            r = p.add_run(); r.text = t; f = r.font
            f.name = F; f.size = Pt(o.get('size', size)); f.bold = o.get('bold', bold); f.italic = o.get('italic', italic)
            f.color.rgb = rgb(o.get('color', color))
    return box

def shape(s, kind, x, y, w, h, fill=None, line=None, lw=0.75, radius=None, shadow=False):
    sh = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    else: sh.fill.background()
    if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
    else: sh.line.fill.background()
    if radius is not None and kind == MSO_SHAPE.ROUNDED_RECTANGLE: sh.adjustments[0] = radius
    spPr = sh._element.spPr; eff = spPr.makeelement(qn('a:effectLst'), {})
    if shadow:
        sd = eff.makeelement(qn('a:outerShdw'), {'blurRad': '152400', 'dist': '38100', 'dir': '5400000', 'algn': 't', 'rotWithShape': '0'})
        c = sd.makeelement(qn('a:srgbClr'), {'val': '3E5246'}); c.append(c.makeelement(qn('a:alpha'), {'val': '20000'})); sd.append(c); eff.append(sd)
    spPr.append(eff)
    return sh

def card(s, x, y, w, h, fill=CARD, line=LINE, radius=0.08, shadow=True):
    return shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line, radius=radius, shadow=shadow)

def pic(s, src, x, y, w=None, h=None):
    src = io.BytesIO(src) if isinstance(src, bytes) else src
    return s.shapes.add_picture(src, Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)

def fit_pic(s, path, x, y, maxw, maxh):
    im = Image.open(path); r = im.size[0] / im.size[1]
    w, h = (maxw, maxw / r) if maxw / r <= maxh else (maxh * r, maxh)
    return pic(s, path, x + (maxw - w) / 2, y + (maxh - h) / 2, w, h)

def disc(s, icon, x, y, d, fill=LEAF, color='FFFFFF'):
    shape(s, MSO_SHAPE.OVAL, x, y, d, d, fill)
    pad = d * 0.23
    pic(s, f'{ICO}{icon}_{color}.png', x + pad, y + pad, d - 2 * pad, d - 2 * pad)

def bar(s, x, y, w=0.9, color=LEAF):
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, 0.07, color, radius=0.5)

def named(s, suffix):
    for sh in s.shapes:
        if sh.name.endswith(f';{suffix};') or sh.name.split(';')[1:2] == [str(suffix)]: return sh
    raise KeyError(suffix)

def clear(s, keep=()):
    keep = {str(k) for k in keep}
    for sh in list(s.shapes):
        if sh.name.split(';')[1:2] and sh.name.split(';')[1] in keep: continue
        sh._element.getparent().remove(sh._element)

def blob(s, suffix): return named(s, suffix).image.blob

def set_text(shp, text):
    tf = shp.text_frame; p0 = tf.paragraphs[0]
    for p in tf.paragraphs[1:]: p._p.getparent().remove(p._p)
    for r in p0.runs[1:]: r._r.getparent().remove(r._r)
    for br in p0._p.findall(qn('a:br')): p0._p.remove(br)
    p0.runs[0].text = text

def set_two(shp, a, b):
    """Headline with a plain part and a highlighted part, reusing the first and last run formats."""
    runs = [r for p in shp.text_frame.paragraphs for r in p.runs]
    first, last = copy.deepcopy(runs[0]._r), copy.deepcopy(runs[-1]._r)
    set_text(shp, a)
    p0 = shp.text_frame.paragraphs[0]._p
    last.find(qn('a:t')).text = b; p0.append(last)

def swap_picture(s, suffix, png):
    """Point a picture at a new image and drop any crop."""
    p = named(s, suffix)
    _, rid = s.part.get_or_add_image_part(png)
    blip = p._element.blipFill.find(qn('a:blip')); blip.set(qn('r:embed'), rid)
    src = p._element.blipFill.find(qn('a:srcRect'))
    if src is not None: p._element.blipFill.remove(src)


# Images reused from the deck itself
GRIEF, SEAL = blob(S(4), 49), blob(S(4), 48)
NS_LOGO = blob(S(1), 20)
open(LOGO + 'nagorik_shathi.png', 'wb').write(NS_LOGO)


# ---------- Slide 4: the paradox ----------
s = S(4); clear(s)
s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(CREAM)
tb(s, 0.75, 0.42, 6, 0.3, 'THE PARADOX', 11, GREEN, True)
for x, tag, head, big, small, kind in [
        (0.6, 'DEMAND', 'If demand for help is there', '18.7%', 'of people still live below the poverty line.', 'grief'),
        (6.78, 'SUPPLY', 'If supply of help is also there', '95', 'programmes, US$9.33 billion a year (Tk 1,16,731 crore).', 'seal')]:
    card(s, x, 0.85, 5.95, 4.45, 'FFFFFF')
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.35, 1.15, 1.15, 0.34, MINT, radius=0.5)
    tb(s, x + 0.35, 1.15, 1.15, 0.34, tag, 10, GREEN, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    tb(s, x + 0.35, 1.68, 3.3, 1.4, head, 27, DEEP, True, spacing=0.98)
    tb(s, x + 0.35, 3.2, 3.0, 0.75, big, 44, GREEN, True)
    tb(s, x + 0.35, 3.98, 2.75, 1.0, small, 13, SMOKE, spacing=1.15)
    if kind == 'grief': pic(s, GRIEF, x + 2.95, 1.3, 3.2, 4.0)
    else: pic(s, SEAL, x + 3.25, 2.05, 2.45, 2.45)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.6, 5.58, 12.13, 1.25, DEEP, radius=0.22, shadow=True)
disc(s, 'LuMessageCircleQuestion', 0.95, 5.85, 0.72, LEAF)
tb(s, 1.95, 5.58, 10.5, 1.25, 'So why are people not receiving it?', 32, IVORY, True, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 0.75, 7.0, 11, 0.25, 'Sources: HIES 2022 (via Finance Division); Finance Division, Social Security Budget Report FY2025-26. US$ at Tk 125 = US$1.', 8, '8A948C')

# ---------- Slide 5: the answer ----------
s = S(5); clear(s)
s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(CREAM)
tb(s, 0, 0.62, 13.333, 0.5, 'The answer is', 22, SMOKE, False, PP_ALIGN.CENTER)
tb(s, 0, 1.1, 13.333, 1.3, 'Accessibility', 74, DEEP, True, PP_ALIGN.CENTER)
bar(s, 6.22, 2.5)
tb(s, 2.2, 2.75, 8.93, 0.8, 'The help exists and the need is real. What breaks is the path between a person and the programme meant for them.',
   16, SMOKE, False, PP_ALIGN.CENTER, spacing=1.15)
pic(s, GRIEF, 0.15, 3.25, 3.4, 4.25)
shape(s, MSO_SHAPE.OVAL, 10.05, 3.75, 2.95, 2.95, 'FFFFFF', LINE, shadow=True)
pic(s, SEAL, 10.2, 3.9, 2.65, 2.65)
tb(s, 3.65, 4.45, 2.6, 0.35, 'A person in need', 13, DEEP, True)
tb(s, 7.3, 4.45, 2.6, 0.35, 'A programme with funds', 13, DEEP, True, PP_ALIGN.RIGHT)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 3.65, 4.92, 2.4, 0.08, LEAF, radius=0.5)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 7.5, 4.92, 2.4, 0.08, LEAF, radius=0.5)
for i in range(3):
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 6.12 + i * 0.16, 4.92, 0.09, 0.08, TERRA, radius=0.5)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 6.98 + i * 0.16, 4.92, 0.09, 0.08, TERRA, radius=0.5)
disc(s, 'LuUnlink', 6.5, 4.6, 0.72, TERRA)
for i, t in enumerate(['What exists?', 'What do the rules mean?', 'Do I qualify?', 'Where do I go?']):
    x = 3.65 + i * 1.58
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, 5.6, 1.48, 0.62, MINT, radius=0.5)
    tb(s, x + 0.06, 5.6, 1.36, 0.62, t, 10.5, DEEP, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
tb(s, 3.65, 6.35, 6.25, 0.4, 'Four questions a citizen has to answer alone today.', 11, SMOKE, False, PP_ALIGN.CENTER, italic=True)

# ---------- Slide 6: summary as four cards ----------
s = S(6)
bodies = {k: named(s, k).text_frame.text.strip() for k in (73, 77, 81, 85)}
bodies[85] = bodies[85].replace(' .', '.')
clear(s, keep=(68, 69, 86, 87, 88))
for i, (icon, n, title, key) in enumerate([('LuHeartCrack', '01', 'The gap', 73), ('LuSmartphone', '02', 'The product', 77),
                                           ('LuFlaskConical', '03', 'The evidence', 81), ('LuRocket', '04', 'Where it stands', 85)]):
    x = 0.89 + (i % 2) * 5.89; y = 2.7 + (i // 2) * 2.0
    card(s, x, y, 5.65, 1.8, '0E4A3C', '1E5A48', shadow=False)
    disc(s, icon, x + 0.28, y + 0.32, 0.72, LEAF)
    tb(s, x + 1.25, y + 0.25, 4.2, 0.4, [[(n + '  ', {'color': LEAF}), (title, {})]], 17, IVORY, True)
    tb(s, x + 1.25, y + 0.7, 4.2, 1.0, bodies[key], 12, IVMUTED, spacing=1.2)

# ---------- Slide 7: a visible chain ----------
s = S(7)
for k in (102, 108, 114, 120):
    e = named(s, k)._element; e.getparent().remove(e)
for i in range(4):
    xr = 0.62 + i * 2.51 + 2.06
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, xr - 0.3, 4.44, 0.66, 0.36, None, GREEN, lw=5, radius=0.5)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, xr + 0.08, 4.44, 0.66, 0.36, None, DEEP, lw=5, radius=0.5)

# ---------- Slide 9: more emotional wording ----------
s = S(9); box = named(s, 164); tf = box.text_frame
tf.clear()
paras = [("A widow does not search for “Allowance for Widow and Deserted Women”.", DEEP, 26, True, 0),
         ("She is asking how her children will eat next month.", GREEN, 26, True, 18),
         ("People live through a death, a lost job, a flood. Government is organised by ministry and programme. Help gets lost in between.", SMOKE, 15, False, 0)]
for i, (t, c, sz, b, after) in enumerate(paras):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.space_after = Pt(after); p.line_spacing = 1.08
    r = p.add_run(); r.text = t; r.font.name = F; r.font.size = Pt(sz); r.font.bold = b; r.font.color.rgb = rgb(c)

# ---------- Slide 13: two programmes, in US dollars ----------
s = S(13); clear(s, keep=(213, 225, 236, 237, 238))
tb(s, 0.89, 0.62, 8, 0.3, 'LIFECYCLE ALLOWANCES · FY2025-26', 11, GREEN, True)
tb(s, 0.89, 0.95, 10, 0.6, 'Two programmes under the microscope', 30, DEEP, True)
progs = [(0.89, 2.46, 'Old Age Allowance', '6.1 million people · $383 million a year',
          [('LuCalendar', 'Men 65+, women 62+'), ('LuWallet', 'Yearly income below $80 (Tk 10,000)'), ('LuHouse', 'Landless and vulnerable people first')]),
         (6.78, 2.17, 'Allowance for Widowed and Deserted Women', '2.9 million people · $182 million a year',
          [('LuHeartCrack', 'Widowed, or deserted by her husband'), ('LuWallet', 'Yearly income below $96 (Tk 12,000)'), ('LuHouse', 'Homeless and landless women first')])]
for x, photo_w, name, reach, rows in progs:
    c = card(s, x, 1.78, 5.67, 4.86, CARD)
    c._element.getparent().remove(c._element); s.shapes._spTree.insert(2, c._element)   # behind the photo
    tx = x + photo_w + 0.25; tw = 5.67 - photo_w - 0.45
    tb(s, tx, 1.98, tw, 0.62, name, 15, DEEP, True, spacing=1.0)
    tb(s, tx, 2.62, tw, 0.6, [[('$5.20', {'size': 34, 'color': GREEN}), ('  a month', {'size': 12, 'color': SMOKE, 'bold': False})]], 34, GREEN, True)
    tb(s, tx, 3.22, tw, 0.28, 'Tk 650 a month', 10.5, SMOKE)
    tb(s, tx, 3.5, tw, 0.5, reach, 12, DEEP, True)
    shape(s, MSO_SHAPE.RECTANGLE, tx, 4.05, tw, 0.015, LINE)
    for j, (icon, t) in enumerate(rows):
        y = 4.25 + j * 0.72
        disc(s, icon, tx, y, 0.42, MINT, GREEN)
        tb(s, tx + 0.55, y - 0.02, tw - 0.55, 0.6, t, 12, DEEP, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 0.89, 6.72, 11, 0.25, [[('Together: 9 million people. ', {'bold': True}), ('Nagorik Shathi asks for exactly these facts, and says “unknown” when one is missing.', {})]], 11, DEEP)
tb(s, 0.89, 7.02, 10.6, 0.25, 'Converted at Tk 125 = US$1, the rate behind the US$9.33 billion on slide 12. Source: Finance Division, Social Security Budget Report FY2025-26, pp. 76-77.', 8, '8A948C')

# ---------- Slide 16: plainer language ----------
s = S(16)
set_two(named(s, 275), 'Nine in ten use a mobile phone.', ' Fewer than six in ten go online.')
set_text(named(s, 277), 'of people aged 5+ did not go online at all from April to June 2026')
set_text(named(s, 278), 'So we design for Bangla text and voice, light pages, and basic phones through USSD (built, not yet live).')

# ---------- Slides 19-20: logos, strengths and gaps ----------
ROW = {'s': ('LuCheck', LEAF, 'STRENGTH', GREEN), 'g': ('LuX', TERRA, 'GAP', 'B8653F'),
       'a': ('LuPlus', DEEP, 'WE ADD', DEEP), 'p': ('LuCircleHelp', TERRA, 'STILL TO PROVE', 'F0B99C')}
def compare(s, keep, items, step):
    clear(s, keep=keep)
    for i, it in enumerate(items):
        x, y, w, h = 0.89 + i * 3.92, 1.92, 3.72, 4.8
        dark = it.get('dark', False)
        card(s, x, y, w, h, DEEP if dark else CARD, DEEP if dark else LINE)
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x + 0.2, y + 0.2, w - 0.4, 1.05, 'FFFFFF', None if dark else LINE, radius=0.12)
        logos = it['logos']
        if len(logos) == 1: fit_pic(s, logos[0], x + 0.45, y + 0.3, w - 0.9, 0.85)
        else:
            fit_pic(s, logos[0], x + 0.4, y + 0.3, 1.2, 0.85)
            tb(s, x + 1.75, y + 0.3, w - 2.15, 0.85, logos[1], 30, DEEP, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
        tb(s, x + 0.25, y + 1.38, w - 0.5, 0.55, it['name'], 14, IVORY if dark else DEEP, True, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)
        for j, (k, t) in enumerate(it['rows']):
            icon, fill, label, lc = ROW[k]
            yy = y + 2.05 + j * step
            disc(s, icon, x + 0.25, yy, 0.36, fill)
            tb(s, x + 0.72, yy - 0.01, w - 0.95, 0.22, label, 9, lc if not dark or k == 'p' else LEAF, True)
            tb(s, x + 0.72, yy + 0.22, w - 0.95, step - 0.25, t, 11.5, IVMUTED if dark else DEEP, spacing=1.12)

compare(S(19), (314, 315, 331, 332, 333, 334), [
    dict(logos=[LOGO + 'mygov.png'], name='Portals: myGov and ministry sites', rows=[
        ('s', 'Official pages and online applications, from the source.'),
        ('g', 'You must already know the service name to find it.'),
        ('a', 'Start from a life event, across ministries and NGOs.')]),
    dict(logos=[LOGO + 'a2i_seal.png', '333'], name='Assisted: 333 helpline and 9,500+ Digital Centres', rows=[
        ('s', 'A real person helps, all the way down to union level.'),
        ('g', "Answers depend on each operator's memory."),
        ('a', 'The same explanation for the same situation, every time.')]),
    dict(logos=[LOGO + 'chatgpt.png'], name='General AI chatbots', rows=[
        ('s', 'Understands everyday language and follow-up questions.'),
        ('g', 'Can invent an income limit or an allowance amount.'),
        ('a', 'Rules decide eligibility; the model only explains.')]),
], 0.95)
set_text(named(S(19), 331), 'Sources: Final whitepaper §02; UNDP Bangladesh (2025). Logos: myGov, a2i and ChatGPT via Wikimedia Commons; shown only to identify each channel.')

compare(S(20), (341, 342, 358, 359, 360, 361), [
    dict(logos=[LOGO + 'haqdarshak_icon.jpg'], name='Haqdarshak (India)', rows=[
        ('s', 'Field workers screen families for welfare schemes with an offline app.'),
        ('g', 'Needs a trained field worker at the door. Bangladesh plans are listed; launch not confirmed.')]),
    dict(logos=[LOGO + 'family_card.png'], name='Family Card (Bangladesh)', rows=[
        ('s', 'One card brings allowances and subsidised goods together. Launched March 2026.'),
        ('g', 'Starts from an existing beneficiary record, so it cannot reach people who are not enrolled yet.')]),
    dict(logos=[LOGO + 'nagorik_shathi.png'], name='Nagorik Shathi', dark=True, rows=[
        ('s', "Starts from what the citizen says happened, applies each programme's rules, and explains the result in Bangla."),
        ('p', 'Early days: 0 of 59 services verified by an official, and no field study yet.')]),
], 1.3)
set_text(named(S(20), 358), 'Sources: MIT Solve listing for Haqdarshak; Wikipedia "Family Card" (not checked against a ministry source). Logos: haqdarshak.com; Family Card sample via Wikimedia Commons.')

# ---------- Labelled charts ----------
for slide, suffix, name in [(16, 279, 'ict_access'), (17, 291, 'digital_divide'), (43, 882, 'trust_ceiling'),
                            (54, 1189, 'evidence_policy'), (78, 1670, 'retrieval'), (79, 1682, 'typed_questions'),
                            (80, 1696, 'false_eligible'), (81, 1710, 'calibration')]:
    swap_picture(S(slide), suffix, CH + name + '.png')

prs.save(CANON)
print('saved', CANON, len(prs.slides), 'slides')
