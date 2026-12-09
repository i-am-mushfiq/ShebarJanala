# Patch the user-edited canon deck "Nagorik-Shathi-APICTA-2026 v2.pptx" in place:
#   1. replicate slides 1-6 of docs/Final_Shebar_janala.pptx (cover, human problem, demand/supply,
#      accessibility, access chain, awards) as the new opening,
#   2. add headline + image hero pages at section breaks,
#   3. carry the Shebar Janala headline copy onto matching slides,
#   4. move the whole deck to the green / cream palette (dark slides stay dark, in deep green),
#   5. renumber the static page numbers.
# It always starts from the backup taken on the first run, so it can be re-run safely.
# Usage (from presentation/apicta): python build/patch_v2.py
import copy, io, json, os, re, shutil, zipfile
import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.util import Emu, Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CANON = 'Nagorik-Shathi-APICTA-2026 v2.pptx'
BACKUP = 'Nagorik-Shathi-APICTA-2026 v2 (before green palette).pptx'
SHEBAR = os.path.join('..', '..', 'docs', 'Final_Shebar_janala.pptx')
PAL = json.load(open('build/palette_green.json'))
ILL = 'assets/illustrations/'
ICO = 'assets/icons_green/'

DEEP, GREEN, LEAF, SAGE, MINT = '083F34', '2E7D4F', '4CAB72', '8FAA79', 'DBE8D7'
CREAM, CARD, STONE, LINE, SMOKE = 'F8F6EF', 'FBF8F1', 'E9E5D9', 'DED8CC', '4F5D55'
HEAD, BODY, BN = 'Montserrat', 'Montserrat', 'Nirmala UI'

if not os.path.exists(BACKUP):
    shutil.copy2(CANON, BACKUP)
prs = Presentation(BACKUP)
src = Presentation(SHEBAR)
LAYOUT = prs.slides[0].slide_layout
orig = list(prs.slides)               # original v2 slides, 1-based index = v2 slide number
V2 = lambda n: orig[n - 1]


# ---------- helpers ----------
def rgb(h): return RGBColor.from_string(h)

def new_slide(bg=CREAM):
    s = prs.slides.add_slide(LAYOUT)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(bg)
    return s

def tb(s, x, y, w, h, text, size=14, color=DEEP, bold=False, font=BODY, align=PP_ALIGN.LEFT,
       anchor=MSO_ANCHOR.TOP, spacing=None, italic=False):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(text.split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing: p.line_spacing = spacing
        r = p.add_run(); r.text = line
        f = r.font; f.size = Pt(size); f.bold = bold; f.italic = italic; f.name = font; f.color.rgb = rgb(color)
        if re.search('[ঀ-৿]', line):
            rPr = r._r.get_or_add_rPr(); cs = rPr.makeelement(qn('a:cs'), {'typeface': BN}); rPr.append(cs)
    return box

def shape(s, kind, x, y, w, h, fill, line=None, radius=None, shadow=False):
    sh = s.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(0.75)
    else: sh.line.fill.background()
    if radius is not None and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radius
    spPr = sh._element.spPr
    eff = spPr.makeelement(qn('a:effectLst'), {})
    if shadow:
        sd = eff.makeelement(qn('a:outerShdw'), {'blurRad': '190500', 'dist': '50800', 'dir': '5400000', 'algn': 't', 'rotWithShape': '0'})
        c = sd.makeelement(qn('a:srgbClr'), {'val': '5B6B55'}); a = c.makeelement(qn('a:alpha'), {'val': '22000'}); c.append(a); sd.append(c); eff.append(sd)
    spPr.append(eff)
    sh.text_frame.text = ''
    return sh

def card(s, x, y, w, h, fill=CARD, radius=0.12):
    return shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, line=LINE, radius=radius, shadow=True)

def pic(s, path, x, y, w=None, h=None):
    return s.shapes.add_picture(path, Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)

def icon_disc(s, name, x, y, d, fill=LEAF, color='FFFFFF'):
    shape(s, MSO_SHAPE.OVAL, x, y, d, d, fill, shadow=True)
    pad = d * 0.24
    pic(s, f'{ICO}{name}_{color}.png', x + pad, y + pad, d - 2 * pad, d - 2 * pad)

def bar(s, x, y, w=0.9):
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, 0.07, LEAF, radius=0.5)

def move(slide, index0):
    """Move slide to 0-based position index0 in the deck order."""
    lst = prs.slides._sldIdLst
    for el in lst:
        if el.get(qn('r:id')) and prs.part.related_part(el.get(qn('r:id'))) is slide.part:
            lst.remove(el); lst.insert(index0, el); return
    raise KeyError('slide not found')

def position(slide):
    return list(prs.slides).index(slide)

def hide(slide): slide._element.set('show', '0')

def faded_photo(name, out, w_in, h_in, fade_px=140):
    """Crop a credited photo to the target aspect and fade its left edge into the page."""
    im = Image.open('assets/photos/' + name).convert('RGB')
    W, H = im.size; target = w_in / h_in
    if W / H > target:
        nw = int(H * target); x0 = (W - nw) // 2; im = im.crop((x0, 0, x0 + nw, H))
    else:
        nh = int(W / target); y0 = (H - nh) // 2; im = im.crop((0, y0, W, y0 + nh))
    im = im.resize((int(1500 * target), 1500), Image.LANCZOS)
    a = np.array(im.convert('RGBA')).astype(float)
    r = np.linspace(0, 1, fade_px) ** 1.6
    a[:, :fade_px, 3] *= r[None, :]
    Image.fromarray(a.astype('uint8')).save(ILL + out)
    return ILL + out

CREDITS = {c['file']: c for c in json.load(open('assets/photos/credits.json'))}
def credit(name):
    c = CREDITS[name]
    return f"Photo: {c['artist']}, {c['license']}, Wikimedia Commons"


def copy_shebar_slide(idx, bg=CREAM):
    """Copy a Shebar Janala slide (1-based) with its pictures into a new slide."""
    s_src = src.slides[idx - 1]
    s = new_slide(bg)
    tree = s.shapes._spTree
    for el in s_src.shapes._spTree.iterchildren():
        if el.tag in (qn('p:nvGrpSpPr'), qn('p:grpSpPr')): continue
        el2 = copy.deepcopy(el)
        for blip in el2.iter(qn('a:blip')):
            rid = blip.get(qn('r:embed'))
            blob = s_src.part.related_part(rid).blob
            _, new_rid = s.part.get_or_add_image_part(io.BytesIO(blob))
            blip.set(qn('r:embed'), new_rid)
        tree.append(el2)
    return s

def set_text(shp, text):
    """Replace a shape's text, keeping the first run's formatting."""
    tf = shp.text_frame
    p0 = tf.paragraphs[0]
    for p in tf.paragraphs[1:]: p._p.getparent().remove(p._p)
    runs = p0.runs
    for r in runs[1:]: r._r.getparent().remove(r._r)
    for br in p0._p.findall(qn('a:br')): p0._p.remove(br)
    runs[0].text = text

def by_name(s, suffix):
    for sh in s.shapes:
        if sh.name.split(';')[1] == str(suffix): return sh
    raise KeyError(suffix)


# ---------- 1. Replicated opening (Shebar Janala slides 1-6) ----------
# 1 Cover
cover = new_slide('FCFCFA')
pic(cover, ILL + 'cover_civic_flow.png', 13.333 - 8.86, 0, 8.86, 7.5)
tb(cover, 0.75, 1.05, 5, 0.45, 'নাগরিক সাথী', 20, GREEN, True, BN)
tb(cover, 0.75, 1.5, 5.6, 2.3, 'Nagorik\nShathi', 60, DEEP, True, HEAD, spacing=0.92)
bar(cover, 0.78, 3.72)
tb(cover, 0.75, 3.98, 4.7, 1.3, "A safe civic intelligence layer between a citizen's need and public service", 20, DEEP, False, BODY, spacing=1.12)
card(cover, 0.62, 5.45, 5.45, 0.72, 'FFFFFF', radius=0.3)
icon_disc(cover, 'LuSparkles', 0.78, 5.56, 0.5, fill=LEAF)
tb(cover, 1.42, 5.45, 4.6, 0.72, 'AI handles language. Rules handle rights.', 14, DEEP, False, BODY, anchor=MSO_ANCHOR.MIDDLE)
tb(cover, 0.75, 6.78, 5, 0.3, 'APICTA 2026  |  Bangladesh', 11, SMOKE)

# 2 The human problem
hp = new_slide('F8F4EE')
pic(hp, ILL + 'human_problem.png', 13.333 - 7.95, 0.25, 7.95, 7.23)
tb(hp, 0.75, 1.15, 5, 0.3, '01  |  THE HUMAN PROBLEM', 12, GREEN, True)
tb(hp, 0.75, 1.5, 5.0, 2.5, 'Public services can exist and still remain unreachable', 34, DEEP, True, HEAD, spacing=0.98)
bar(hp, 0.78, 4.05)
tb(hp, 0.75, 4.3, 4.6, 1.1, 'Citizens begin with a life situation, not a programme name.', 18, SMOKE, spacing=1.12)
card(hp, 0.62, 5.75, 4.95, 0.95, CARD, radius=0.25)
icon_disc(hp, 'LuUsers', 0.8, 5.95, 0.55, fill=SAGE)
tb(hp, 1.5, 5.75, 3.95, 0.95, 'The real gap is between human circumstances and administrative structure.', 13, DEEP, anchor=MSO_ANCHOR.MIDDLE)

# 3, 4 Demand / supply and "Accessibility" (copied as built, light wording fixes)
ds = copy_shebar_slide(3)
set_text(by_name(ds, 35), 'So why are people not receiving it?')
acc = copy_shebar_slide(4)
set_text(by_name(acc, 45), 'The answer is:')

# 5 The access gap is a chain
ch = new_slide('FAF9F6')
pic(ch, ILL + 'access_landscape.png', 13.333 - 6.3, 0.1, 6.3, 3.39)
tb(ch, 0.75, 0.62, 5, 0.3, '02  |  THE ACCESS GAP', 12, GREEN, True)
bar(ch, 0.78, 0.98)
tb(ch, 0.75, 1.18, 7, 1.9, 'The access gap\nis a chain', 50, DEEP, True, HEAD, spacing=0.92)
steps = [('LuSearch', 'Discover', 'Find what exists'), ('LuMap', 'Understand', 'Interpret conditions'),
         ('LuClipboardCheck', 'Decide', 'Know what qualifies'), ('LuFolderOpen', 'Act', 'Prepare documents and channel'),
         ('LuShieldCheck', 'Trust & Remedy', 'See source, rule and uncertainty')]
cw, gap, x0, y0 = 2.06, 0.45, 0.62, 3.45
for i, (ic, t, d) in enumerate(steps):
    x = x0 + i * (cw + gap)
    card(ch, x, y0, cw, 2.45, CARD, radius=0.16)
    icon_disc(ch, ic, x + cw / 2 - 0.45, y0 + 0.28, 0.9, fill=MINT, color=GREEN)
    tb(ch, x + 0.05, y0 + 1.32, cw - 0.1, 0.4, t, 15, DEEP, True, align=PP_ALIGN.CENTER)
    tb(ch, x + 0.15, y0 + 1.72, cw - 0.3, 0.6, d, 12, SMOKE, align=PP_ALIGN.CENTER)
    if i < 4:
        shape(ch, MSO_SHAPE.ROUNDED_RECTANGLE, x + cw - 0.08, y0 + 1.05, gap + 0.16, 0.26, SAGE, radius=0.5, shadow=True)
card(ch, 2.6, 6.32, 8.1, 0.72, 'FFFFFF', radius=0.5)
icon_disc(ch, 'LuUser', 2.75, 6.42, 0.52, fill=LEAF)
tb(ch, 3.45, 6.32, 7.1, 0.72, 'Nagorik Shathi is designed to support the whole chain. The appeal path is not built yet.', 13.5, DEEP, True, anchor=MSO_ANCHOR.MIDDLE)

# 6 Recognition (copied, then the facts aligned with the evidence on the participations slide)
aw = copy_shebar_slide(6)
for sfx, t in {60: 'Built, tested, and already recognised.',
               61: 'As Shebar Janala, the earlier version won in Bangladesh and represented the country at APICTA 2025.',
               63: '3', 64: 'AWARDS', 65: 'with proof here',
               81: 'BRONZE MEDAL',
               84: 'Bangladesh ICT & Innovation Awards 2025', 85: 'Champion',
               86: 'Public Sector & Government (BIIN)',
               87: 'Innovation World Cup', 88: 'Bronze Medal', 89: 'SDG category',
               90: 'Represented Bangladesh in Taiwan', 91: 'APICTA Awards 2025 · Kaohsiung', 92: 'Nominee, 24th APICTA',
               93: 'Selected highlights. The team counts seven awards and recognitions; proof for the other four is still to be added.',
               94: 'APICTA 2026  •  NAGORIK SHATHI'}.items():
    set_text(by_name(aw, sfx), t)
by_name(aw, 80).width = by_name(aw, 82).width   # wider pill for "BRONZE MEDAL"
by_name(aw, 81).width = by_name(aw, 83).width

opening = [cover, hp, ds, acc, ch, aw]
for i, s in enumerate(opening):
    move(s, i)
# The original cover and access-chain slides stay in the file, hidden, right after their replacements.
move(V2(1), position(cover) + 1); hide(V2(1))
move(V2(4), position(ch) + 1); hide(V2(4))
# User summary slide (v2 slide 2) follows the "Accessibility" slide; headline reworded so it does not repeat slide 2.
move(V2(2), position(acc) + 1)


# ---------- 2. Hero pages: one headline and an image ----------
def hero_photo(headline, kicker, photo, size=40):
    s = new_slide(CREAM)
    path = faded_photo(photo, 'hero_' + photo.rsplit('.', 1)[0][:24] + '.png', 6.6, 7.5)
    pic(s, path, 13.333 - 6.6, 0, 6.6, 7.5)
    tb(s, 0.8, 1.6, 5.6, 3.4, headline, size, DEEP, True, HEAD, anchor=MSO_ANCHOR.BOTTOM, spacing=0.98)
    bar(s, 0.83, 5.25)
    if kicker: tb(s, 0.8, 5.5, 5.4, 0.9, kicker, 17, SMOKE, spacing=1.12)
    tb(s, 0.8, 7.02, 6, 0.25, credit(photo), 8, '8A948C')
    return s

def hero_ill(headline, kicker, image, w, h, x, y, size=40, text_w=6.0, bg=CREAM):
    s = new_slide(bg)
    pic(s, ILL + image, x, y, w, h)
    tb(s, 0.8, 1.4, text_w, 3.6, headline, size, DEEP, True, HEAD, anchor=MSO_ANCHOR.BOTTOM, spacing=0.98)
    bar(s, 0.83, 5.25)
    if kicker: tb(s, 0.8, 5.5, text_w - 0.4, 0.9, kicker, 17, SMOKE, spacing=1.12)
    return s

heroes = [  # (insert before this original v2 slide, slide)
    (12, hero_photo('Different channels already exist. What is missing is a safe civic reasoning layer.', None,
                    'Rural_people_standing_on_a_road_in_Saria.jpg', 36)),
    (14, hero_ill('AI handles language. Rules handle rights.', 'Sources establish truth. Humans remain accountable.',
                  'river_podium.png', 13.333, 7.5, 0, 0, 44, 5.6, 'F6F3EE')),
    (15, hero_photo('One journey from need to action', 'Need, find, check, explain, act, track.', 'The_koch_lady.jpg', 44)),
    (33, hero_photo('No AI system should become the implicit authority for public-benefit rules.', None,
                    'Harvesting_smiles_The_strength_of_rural_.jpg', 36)),
    (37, hero_photo('AI where language is uncertain. Rules where rights must be exact.', None,
                    'A_pond_and_village_path_in_Badarganj_Ran.jpg', 40)),
    (65, hero_photo('The system wins only if a citizen reaches a correct and usable next step.', None,
                    'Students_of_Kaliganj_Karim_Uddin_Public_.jpg', 36)),
    (72, hero_photo('We measure changed journeys, not AI usage.', 'Did the citizen reach a correct and usable next step more reliably?',
                    'Crop_harvesting_in_rural_Bangladesh.jpg', 42)),
    (79, hero_ill('A large, reachable market for public service discovery', 'Who could use it, who pays, and who we can reach first.',
                  'map_bangladesh.png', 4.35, 6.86, 13.333 - 4.35 - 0.3, 0.3, 40, 6.9)),
    (84, hero_ill("From 'This is what happened to me' to a safe next step", 'Safe help. Clear rules. Trusted answers.',
                  'closing_next_step.png', 6.98, 7.22, 13.333 - 6.98, 0.28, 40, 5.9, 'F6F3EE')),
]
for before, s in heroes:
    move(s, position(V2(before)))


# ---------- 3. Shebar Janala headline copy on matching slides ----------
HEADLINES = {
    2: ('Public Services can exist and still be unreachable', 'Public services exist. Many people still cannot reach them.'),
    12: ('Where each channel falls short', 'Channels exist. A safe civic reasoning layer is missing.'),
    19: ('Three things we do not claim', 'The system is stronger because it says what it cannot do'),
    27: ('Programmes from ten official sources', 'Data quality matters more than model confidence'),
    31: ('Built for cheap phones, bright sun and low literacy', 'Bangla-first. Assisted. Low-connectivity aware.'),
    34: ('Staff approve every scraped programme', 'Who owns the truth? Staff approve every programme.'),
    38: ('Ordinary, well-supported parts', 'Production discipline without unnecessary complexity'),
    41: ('AI understands and explains; rules decide', 'Eligibility is evaluated directly, not predicted by AI'),
    42: ('The model answers questions about the writer', 'From ordinary language to structured civic facts'),
    45: ('Find likely programmes, then rank by verdict first', 'Finding the right programme is a ranking problem, not an eligibility decision'),
    46: ('If any check fails, the citizen gets a plain template', 'A language model is never the source of programme truth'),
    47: ('Every failure has a safe, labelled fallback', 'A civic system needs defined behaviour when dependencies fail'),
    64: ('Each kind of personal data has its own rule', 'Sensitive civic data is protected by minimising what the system needs'),
}
def fit(shp, text):
    """Shrink the run size until the text fits the box (Montserrat bold, ~0.6 em per character)."""
    r = shp.text_frame.paragraphs[0].runs[0]
    size = r.font.size.pt if r.font.size else 32
    wpt, hpt = shp.width / 12700, shp.height / 12700
    lines = lambda s: -(-len(text) * 0.62 * s // wpt)
    avail = max(1, min(2, int(hpt // (size * 1.2))))
    while size > 20 and lines(size) > avail:
        size -= 1
    r.font.size = Pt(size)

for n, (old, new) in HEADLINES.items():
    hit = [sh for sh in V2(n).shapes if sh.has_text_frame and sh.text_frame.text.strip() == old]
    if not hit:
        print('headline not found on v2 slide', n, repr(old)); continue
    set_text(hit[0], new); fit(hit[0], new)


# ---------- 4. Page numbers ----------
num = 0
for s in prs.slides:
    if s._element.get('show') == '0': continue
    num += 1
    for sh in s.shapes:
        if sh.has_text_frame and abs(sh.left - 10744200) < 20000 and abs(sh.top - 6349959) < 20000 \
                and re.fullmatch(r'\d{1,3}', sh.text_frame.text.strip()):
            set_text(sh, f'{num:02d}')

tmp = CANON + '.tmp'
prs.save(tmp)


# ---------- 5. Palette: XML colours, icon PNGs, re-rendered diagrams ----------
MERMAID = json.load(open('assets/mermaid/sizes.json'))
def hx(h): return np.array(list(bytes.fromhex(h)), dtype=float)
def recolor_icon(blob):
    im = Image.open(io.BytesIO(blob))
    if im.mode != 'RGBA' or im.size != (192, 192): return None
    a = np.array(im); m = a[..., 3] > 128
    if not m.any(): return None
    col = a[m][:, :3].mean(0)
    best = min(PAL, key=lambda k: np.abs(hx(k) - col).sum())
    if np.abs(hx(best) - col).sum() > 30: return None
    a[..., :3] = hx(PAL[best])
    out = io.BytesIO(); Image.fromarray(a).save(out, 'PNG'); return out.getvalue()

def recolor_flat(blob):
    """Charts flattened to RGBA images by Google Slides: swap each palette colour for its green twin."""
    im = Image.open(io.BytesIO(blob))
    if im.mode != 'RGBA' or im.size == (192, 192) or max(im.size) > 1600: return None
    a = np.array(im).astype(int); m = a[..., 3] > 0
    keys = np.array([hx(k) for k in PAL]); vals = np.array([hx(PAL[k]) for k in PAL])
    px = a[..., :3][m]
    if len(np.unique(px[::3], axis=0)) > 1500: return None   # photo or illustration, not a flat chart
    d = np.abs(px[:, None, :] - keys[None, :, :]).sum(2)
    near = d.min(1) <= 24
    if near.mean() < 0.6: return None
    px[near] = vals[d.argmin(1)[near]]
    a[..., :3][m] = px
    out = io.BytesIO(); Image.fromarray(a.astype('uint8')).save(out, 'PNG'); return out.getvalue()

def mermaid_for(blob):
    im = Image.open(io.BytesIO(blob))
    if im.mode != 'RGB' or max(im.size) < 1000: return None
    r = im.size[0] / im.size[1]
    name = min(MERMAID, key=lambda k: abs(MERMAID[k]['w'] / MERMAID[k]['h'] - r))
    if abs(MERMAID[name]['w'] / MERMAID[name]['h'] - r) > 0.01: return None
    new = Image.open(f'assets/mermaid/{name}.png').convert('RGBA')
    bg = Image.new('RGBA', new.size, '#' + PAL['F5F2EC']); bg.alpha_composite(new)
    out = io.BytesIO(); bg.convert('RGB').resize(im.size, Image.LANCZOS).save(out, 'PNG'); return out.getvalue()

colre = re.compile(r'((?:srgbClr val|lastClr)=")([0-9A-Fa-f]{6})(")')
zin = zipfile.ZipFile(tmp); zout = zipfile.ZipFile(CANON, 'w', zipfile.ZIP_DEFLATED)
stats = {'xml': 0, 'icons': 0, 'charts': 0, 'diagrams': 0}
for item in zin.infolist():
    data = zin.read(item.filename)
    if item.filename.endswith('.xml') and item.filename.startswith('ppt/'):
        t = data.decode('utf8')
        n = colre.sub(lambda g: g.group(1) + PAL.get(g.group(2).upper(), g.group(2)) + g.group(3), t)
        if n != t: stats['xml'] += 1
        data = n.encode('utf8')
    elif item.filename.startswith('ppt/media/') and item.filename.endswith('.png'):
        new = recolor_icon(data)
        if new: stats['icons'] += 1
        elif (new := recolor_flat(data)): stats['charts'] += 1
        else:
            new = mermaid_for(data)
            if new: stats['diagrams'] += 1
        data = new or data
    zout.writestr(item, data)
zout.close(); zin.close(); os.remove(tmp)
print('saved', CANON, stats, 'slides', len(prs.slides))
