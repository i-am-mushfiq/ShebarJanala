"""Front slides for v3.12: seven bespoke slides plus the end marker, in the green deck style.

Usage: python front_slides_v312.py out.pptx
Coordinates are points on the 960 x 540 pt slide. Every slide is built from its own content:
photo collage, access-chain coverage, positioning chart, proof list, security rings, two maps.
"""
import math, os, sys
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE
from pptx.oxml.ns import qn
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'assets')
C = dict(paper='F7F4EC', ink='083F34', deep='083F34', deep2='1E5A48', deepest='06291F', accent='2E7D4F', bright='5CB87E',
         hi='D38862', tint='DBE8D7', tint2='E4E8DC', line='DED8CC', muted='4F5D55', soft='C5D5CA', card='FFFFFF',
         red='C8483A', gray='8E968B', grayfill='AEB4AA', green='4CAB72', black='000000', white='FFFFFF')
FONT = 'Montserrat'

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
BLANK = prs.slide_layouts[6]


def col(c): return RGBColor.from_string(C.get(c, c))


def new_slide(bg='paper'):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = col(bg)
    return s


def _alpha(shape, a):
    sf = shape.fill._xPr.find(qn('a:solidFill'))
    clr = sf[0]
    el = etree.SubElement(clr, qn('a:alpha'))
    el.set('val', str(int(a * 100000)))


def box(s, x, y, w, h, fill=None, line=None, lw=0.75, dash=False, kind='rect', r=None, alpha=None):
    shp = {'rect': MSO_SHAPE.RECTANGLE, 'round': MSO_SHAPE.ROUNDED_RECTANGLE, 'oval': MSO_SHAPE.OVAL,
           'pent': MSO_SHAPE.PENTAGON, 'chev': MSO_SHAPE.CHEVRON}[kind]
    sh = s.shapes.add_shape(shp, Pt(x), Pt(y), Pt(w), Pt(h))
    sh.shadow.inherit = False
    if fill:
        sh.fill.solid(); sh.fill.fore_color.rgb = col(fill)
        if alpha is not None: _alpha(sh, alpha)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = col(line); sh.line.width = Pt(lw)
        if dash: sh.line.dash_style = MSO_LINE.DASH
    else:
        sh.line.fill.background()
    if kind == 'round':
        sh.adjustments[0] = min(0.5, (r or 6) / min(w, h))
    if kind in ('pent', 'chev'):
        sh.adjustments[0] = 0.28
    return sh


def line(s, x1, y1, x2, y2, color='line', w=0.75, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x1), Pt(y1), Pt(x2), Pt(y2))
    c.line.color.rgb = col(color); c.line.width = Pt(w)
    if dash: c.line.dash_style = MSO_LINE.DASH
    return c


def R(t, size=11, color='ink', bold=False, spc=None, italic=False):
    return dict(t=t, size=size, color=color, bold=bold, spc=spc, italic=italic)


def _fill_tf(tf, paras, align, anchor, lh, gap):
    tf.word_wrap = True
    for side in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'): setattr(tf, side, 0)
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
        if lh: p.line_spacing = lh
        if i and gap: p.space_before = Pt(gap)
        for rd in (runs if isinstance(runs, list) else [runs]):
            r = p.add_run(); r.text = rd['t']
            f = r.font; f.name = FONT; f.size = Pt(rd['size']); f.bold = rd['bold']; f.italic = rd['italic']
            f.color.rgb = col(rd['color'])
            if rd['spc']: r._r.get_or_add_rPr().set('spc', str(int(rd['spc'] * 100)))


def text(s, x, y, w, h, paras, align='l', anchor='t', lh=None, gap=0):
    tb = s.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    _fill_tf(tb.text_frame, paras, align, anchor, lh, gap)
    return tb


def shape_text(sh, paras, align='c', anchor='m', lh=None, gap=0, pad=4):
    _fill_tf(sh.text_frame, paras, align, anchor, lh, gap)
    for side in ('margin_left', 'margin_right'): setattr(sh.text_frame, side, Pt(pad))


def icon(s, name, color, x, y, size):
    p = os.path.join(ASSETS, 'icons_green', f'{name}_{color}.png')
    s.shapes.add_picture(p, Pt(x), Pt(y), Pt(size), Pt(size))


def head(s, eyebrow, title, ic=None, dark=False):
    text(s, 64, 52, 700, 16, [R(eyebrow, 10.5, 'bright' if dark else 'accent', True, 2)])
    text(s, 64, 72, 760, 40, [R(title, 26, 'white' if dark else 'ink', True)], lh=1.0)
    if ic:
        box(s, 858, 52, 38, 38, fill='bright' if dark else 'deep')
        icon(s, ic, 'FFFFFF', 866, 60, 22)


def foot(s, t, dark=False, y=500):
    text(s, 64, y, 832, 28, [R(t, 7.5, 'soft' if dark else 'muted')], lh=1.15)


# ---------------------------------------------------------------- 1 field research
def field():
    s = new_slide()
    head(s, 'FIELD RESEARCH', 'In the field: pharmacies and communities', 'LuUsers')

    def photo(x, y, w, h, n, label, big=False):
        b = box(s, x, y, w, h, fill='tint', line='accent', lw=1, dash=True, kind='round', r=8)
        shape_text(b, [R(f'PHOTO {n}', 9, 'accent', True, 1.5), R(label, 15 if big else 11.5, 'ink', True),
                       R('Paste the photo over this box', 8, 'muted')], gap=3)
    photo(64, 122, 420, 270, 1, 'Rakin at the pharmacy', big=True)
    photo(496, 122, 196, 129, 2, 'Pharmacy survey')
    photo(496, 263, 196, 129, 3, 'Community survey')
    q = box(s, 704, 122, 192, 129, fill='deep', kind='round', r=8)
    text(s, 718, 124, 60, 40, [R('“', 48, 'bright', True)])
    text(s, 718, 160, 166, 60, [R('[QUOTE: one sentence a pharmacist or resident said]', 11, 'white', True)], lh=1.1)
    text(s, 718, 228, 166, 14, [R('[Name, role, place]', 8.5, 'bright')])
    photo(704, 263, 192, 129, 4, 'Field visit')
    band = box(s, 64, 404, 832, 84, fill='card', line='line', kind='round', r=8)
    for i, (n, lab) in enumerate([('[N]', 'pharmacies visited'), ('[N]', 'people interviewed'), ('[N]', 'districts covered'), ('[dates]', 'when we went')]):
        x = 84 + i * 206
        if i: line(s, x - 14, 420, x - 14, 472, 'line')
        text(s, x, 414, 180, 36, [R(n, 26, 'accent', True)])
        text(s, x, 452, 180, 18, [R(lab, 10, 'muted', True)])
    foot(s, 'Photos and figures: team field surveys. Replace every bracket before presenting.', y=500)


# ---------------------------------------------------------------- 2 Bangladesh access chain
def bangladesh():
    s = new_slide()
    head(s, 'BANGLADESH · TODAY’S CHANNELS', 'Every channel breaks somewhere along the chain', 'LuRoute')
    steps = [('DISCOVER', 'Find what exists'), ('UNDERSTAND', 'Read the conditions'), ('DECIDE', 'Know if you qualify'), ('ACT', 'Papers and office')]
    X0, CW = 290, 152
    text(s, 64, 132, 200, 14, [R('CHANNEL', 8.5, 'muted', True, 1.5)])
    for i, (a, b) in enumerate(steps):
        ch = box(s, X0 + i * (CW + 1), 122, CW + 10, 38, fill='deep', kind='pent' if i == 0 else 'chev')
        shape_text(ch, [R(a, 9.5, 'white', True, 1.2), R(b, 7.5, 'bright')], pad=14)
    rows = [
        ('333 National Helpline', 'Call, in Bangla', [('F', 'Ask by phone'), ('P', 'Varies by agent'), ('N', 'No eligibility check'), ('N', 'No application')]),
        ('Union Digital Centres', 'Visit an operator', [('P', 'Only if you go in'), ('P', 'Varies by operator'), ('N', 'No eligibility check'), ('F', 'Operator files it')]),
        ('DSS online application', 'Form with NID', [('N', 'You must already know it'), ('N', 'No explanation'), ('N', 'A committee, later'), ('F', 'Apply in set windows')]),
        ('Family Card', 'Existing record', [('N', 'Only if enrolled'), ('N', 'No explanation'), ('N', 'Enrolment office'), ('P', 'Only if enrolled')]),
        ('Neighbours and brokers', 'Word of mouth', [('P', 'Hearsay'), ('N', 'Not checked'), ('N', 'No one checks'), ('P', 'If you know one')]),
        ('Nagorik Shathi', 'Your own words, or voice', [('F', 'From your story'), ('F', 'Every condition shown'), ('F', 'Programme rules, in code'), ('P', 'Papers and office named')]),
    ]
    y = 170
    for k, (name, desc, cells) in enumerate(rows):
        ns = k == len(rows) - 1
        h = 38
        if ns:
            y += 6
            box(s, 54, y - 6, 852, h + 12, fill='deep', kind='round', r=8)
        text(s, 64, y + 4, 216, 30, [R(name, 11, 'white' if ns else 'ink', True), R(desc, 8, 'bright' if ns else 'muted')], lh=1.05)
        for i, (st, lab) in enumerate(cells):
            x = X0 + 4 + i * (CW + 1)
            if st == 'F':
                b = box(s, x, y, CW - 6, h, fill='bright' if ns else 'accent', kind='round', r=5)
                shape_text(b, [R(lab, 8.5, 'deep' if ns else 'white', True)])
            elif st == 'P':
                b = box(s, x, y, CW - 6, h, fill='deep2' if ns else 'tint', line='bright' if ns else 'accent', lw=0.75, dash=True, kind='round', r=5)
                shape_text(b, [R(lab, 8.5, 'white' if ns else 'ink', True)])
            else:
                b = box(s, x, y, CW - 6, h, line='line', lw=0.75, kind='round', r=5)
                shape_text(b, [R(lab, 8, 'muted')])
        y += h + 7
    ly = y + 8
    for i, (st, lab) in enumerate([('F', 'Covers this step'), ('P', 'Partly'), ('N', 'Not covered')]):
        x = 64 + i * 140
        if st == 'F': box(s, x, ly, 22, 12, fill='accent', kind='round', r=3)
        elif st == 'P': box(s, x, ly, 22, 12, fill='tint', line='accent', dash=True, kind='round', r=3)
        else: box(s, x, ly, 22, 12, line='line', kind='round', r=3)
        text(s, x + 28, ly, 110, 12, [R(lab, 8.5, 'muted', True)], anchor='m')
    text(s, 470, ly, 426, 12, [R('Trust and remedy, the fifth link, is planned for Nagorik Shathi.', 8.5, 'muted', italic=True)], align='r', anchor='m')
    foot(s, 'Sources: UNDP Bangladesh (2025) for 333 and Digital Centres; Department of Social Services online application, dss.bhata.gov.bd '
            '(BSS, Aug 2026: FY2026-27 window closed 31 Aug); Family Card press coverage, March 2026. Coverage judged by the team from each channel’s public description.', y=505)


# ---------------------------------------------------------------- 3 South Asia positioning
def south_asia():
    s = new_slide()
    head(s, 'SOUTH ASIA · HOW OUR NEIGHBOURS COMPARE', 'Only one starts from your story and explains each rule', 'LuGlobe')
    L, Rr, T, B = 168, 584, 132, 432
    cw, chh = (Rr - L) / 4, (B - T) / 4
    box(s, L + 3 * cw, T, cw, chh, fill='tint')
    for i in range(1, 4):
        line(s, L + i * cw, T, L + i * cw, B, 'line', 0.5, dash=True)
        line(s, L, T + i * chh, Rr, T + i * chh, 'line', 0.5, dash=True)
    line(s, L, B, Rr, B, 'muted', 1); line(s, L, T, L, B, 'muted', 1)
    xs = ['Your ID number', 'A form', 'An interview', 'Your own words']
    ys = ['No explanation', 'Lists criteria', 'An agent explains', 'Rule by rule, checked']
    for i, t in enumerate(xs):
        text(s, L + i * cw, B + 6, cw, 14, [R(t, 8.5, 'ink', True)], align='c')
    for j, t in enumerate(ys):
        text(s, 64, B - (j + 1) * chh, L - 72, chh, [R(t, 8.5, 'ink', True)], align='r', anchor='m')
    text(s, L, B + 22, Rr - L, 14, [R('WHERE IT STARTS  →', 8, 'accent', True, 1.5)], align='c')
    text(s, 64, T - 4, 100, 26, [R('HOW IT EXPLAINS', 8, 'accent', True, 1.5), R('THE RESULT  ↑', 8, 'accent', True, 1.5)], align='r')
    cx = lambda i: L + (i + 0.5) * cw
    cy = lambda j: B - (j + 0.5) * chh
    pts = [(1, 1, 1, 0), (2, 2, 2, 0), (3, 0, 0, -18), (4, 1, 0, 0), (5, 0, 0, 18)]
    for n, i, j, dx in pts:
        d = box(s, cx(i) + dx - 13, cy(j) - 13, 26, 26, fill='gray', line='white', lw=1.5, kind='oval')
        shape_text(d, [R(str(n), 10, 'white', True)], pad=0)
    ring = box(s, cx(3) - 26, cy(3) - 26, 52, 52, fill='bright', alpha=0.35, kind='oval')
    d = box(s, cx(3) - 17, cy(3) - 17, 34, 34, fill='deep', line='bright', lw=2, kind='oval')
    shape_text(d, [R('NS', 10, 'white', True)], pad=0)
    entries = [('1', 'myScheme', 'India', 'National scheme finder: fill a profile form, filter schemes, read the criteria.'),
               ('2', 'Haqdarshak', 'India', 'Trained agents interview families with an app and explain the options.'),
               ('3', 'BISP 8171', 'Pakistan', 'Enter a national ID number by SMS or web; checks one programme.'),
               ('4', 'Aswesuma', 'Sri Lanka', 'Apply for welfare; officers verify; lists published; hotline 1924.'),
               ('5', 'Nagarik App', 'Nepal', 'Government services after ID sign-in; not an eligibility tool.')]
    y = 124
    for n, name, ctry, desc in entries:
        d = box(s, 628, y + 2, 22, 22, fill='gray', kind='oval')
        shape_text(d, [R(n, 9, 'white', True)], pad=0)
        text(s, 660, y, 236, 14, [[R(name, 11, 'ink', True), R('   ' + ctry.upper(), 7.5, 'accent', True, 1)]])
        text(s, 660, y + 15, 236, 26, [R(desc, 8.5, 'muted')], lh=1.05)
        y += 52
    c = box(s, 620, y + 2, 276, 66, fill='deep', kind='round', r=8)
    d = box(s, 632, y + 14, 24, 24, fill='deep', line='bright', lw=1.5, kind='oval')
    shape_text(d, [R('NS', 7.5, 'white', True)], pad=0)
    text(s, 664, y + 10, 222, 14, [[R('Nagorik Shathi', 11, 'white', True), R('   BANGLADESH', 7.5, 'bright', True, 1)]])
    text(s, 664, y + 26, 222, 36, [R('Say what happened; the programme’s rules decide; every condition is shown and checked.', 8.5, 'soft')], lh=1.05)
    foot(s, 'Positions are the team’s reading of each service’s public pages: an ordinal scale, not a measurement. Sources: myscheme.gov.in (PIB, Sep 2022); '
            'MIT Solve listing for Haqdarshak; 8171.bisp.gov.pk; wbb.gov.lk (Welfare Benefits Board, hotline 1924); nagarikapp.gov.np.', y=505)


# ---------------------------------------------------------------- 4 uniqueness, dark proof slide
def unique():
    s = new_slide('deep')
    text(s, 64, 64, 330, 16, [R('UNIQUENESS', 10.5, 'bright', True, 2)])
    text(s, 64, 92, 330, 200, [R('Four things no channel we compared does together', 32, 'white', True)], lh=1.02)
    box(s, 64, 300, 64, 4, fill='bright')
    text(s, 64, 316, 300, 60, [R('Measured against the ten services on the last two slides, and backed by our own tests.', 11, 'soft')], lh=1.15)
    rows = [('91.4%', 'Starts from your story', 'of the facts people stated were found, in Bangla, Banglish or English; 99.4% of those found were right.'),
            ('0', 'Rules decide, AI explains', 'false “you may be eligible” verdicts in 1,160, once the AI answers typed questions instead of reading freely.'),
            ('49/49', 'Every sentence checked', 'wording checks judged correctly by the verifier; every contradiction with the rules was caught.'),
            ('75/100', 'Honest when unsure', 'is the most confidence shown for a programme no officer has verified yet.')]
    y = 64
    for k, (num, t, body) in enumerate(rows):
        if k: line(s, 430, y - 1, 896, y - 1, 'deep2', 1)
        text(s, 430, y + 14, 150, 50, [R(num, 34, 'bright', True)], anchor='m')
        text(s, 596, y + 12, 300, 18, [R(t, 14, 'white', True)])
        text(s, 596, y + 32, 300, 40, [R(body, 9.5, 'soft')], lh=1.1)
        y += 96
    foot(s, 'Internal evaluation, Sep 2026, on synthetic test sets labelled by one person (evaluation/results/jev-latest.md §1, §4, §6). '
            'Confidence cap: src/modules/ai/confidence.ts; today no programme is officer-verified.', dark=True, y=500)


# ---------------------------------------------------------------- 5 infrastructure rings
def infra():
    s = new_slide()
    head(s, 'INFRASTRUCTURE · TARGET', 'Civic AI, hosted like a payment system', 'LuShieldCheck')
    cx, cy = 262, 314
    rings = [(172, 'E4E8DC', 'EDGE', 'ink'), (136, 'C5D5CA', 'DMZ · NO DATA', 'ink'), (100, '8FC5A2', 'FIREWALL', 'ink'),
             (64, '2E7D4F', 'PRIVATE', 'white')]
    for r, f, lab, tc in rings:
        box(s, cx - r, cy - r, 2 * r, 2 * r, fill=f, line='paper', lw=1.5, kind='oval')
        text(s, cx - 60, cy - r + 8, 120, 14, [R(lab, 8, tc, True, 1.2)], align='c')
    core = box(s, cx - 30, cy - 30, 60, 60, fill='deep', kind='oval')
    icon(s, 'LuDatabase', 'FFFFFF', cx - 10, cy - 20, 20)
    text(s, cx - 30, cy + 2, 60, 14, [R('DATA', 8, 'white', True, 1.2)], align='c')
    tags = [('Cloudflare + Palo Alto perimeter', 172), ('WAF, API gateway, jump server', 136), ('Cisco FTD 3105 server farm', 100), ('MySQL ×3, Vault', 64)]
    for k, (t, r) in enumerate(tags):
        yy = cy + r - 22 if k < 3 else cy + r - 24
        text(s, cx - 70, yy, 140, 12, [R(t, 7, 'muted' if k < 3 else 'white')], align='c')
    facts = [('142 km', 'Dhaka DC to Jashore DR', 'Two sites, each redundant; data replicated asynchronously over a secure tunnel.'),
             ('5 layers', 'Between a citizen and the data', 'The public-facing zone holds no data; only listed connections pass inward.'),
             ('PCI DSS', 'Certified facility', 'The standard card payments are held to. This app handles no card data.'),
             ('1 way out', 'Egress allow-list', 'Identifiers removed before any AI call; traffic leaves only through egress proxies.')]
    for k, (big, t, body) in enumerate(facts):
        x = 476 + (k % 2) * 214; y = 140 + (k // 2) * 170
        box(s, x, y, 200, 3, fill='accent')
        text(s, x, y + 14, 200, 40, [R(big, 30, 'accent', True)])
        text(s, x, y + 58, 200, 16, [R(t, 11, 'ink', True)])
        text(s, x, y + 78, 196, 52, [R(body, 9, 'muted')], lh=1.12)
    foot(s, 'Target design on PayNext, not yet live: today the app runs on one cloud runtime and moves over in six checked phases. Sources: PayNext DC & DR '
            'network diagram (owner-supplied); product owner, 2 Dec 2026; docs/architecture/01 §1.9, 03 §3.2-3.3, 08 §8.4.', y=500)


# ---------------------------------------------------------------- 6 world map
def world():
    s = new_slide()
    head(s, 'WHO NEEDS IT · WORLD · TEAM ASSESSMENT', 'A reasoning layer for public benefits is still rare', 'LuGlobe')
    s.shapes.add_picture(os.path.join(ASSETS, 'map', 'world_need_map.png'), Pt(64), Pt(118), Pt(832), Pt(360))
    foot(s, 'Team assessment, Dec 2026, from official sites: usa.gov/benefit-finder; canada.ca Benefits Finder; gov.uk benefits calculators; mesdroitssociaux.gouv.fr; '
            'myscheme.gov.in; supportgowhere.life.gov.sg; bokjiro.go.kr; servicesaustralia.gov.au; workandincome.govt.nz. Red: fragile or conflict-affected states with no '
            'citizen-facing finder we could find. Indicative, not exhaustive. Map: Natural Earth via world-atlas.', y=488)


# ---------------------------------------------------------------- 7 Asia-Pacific map
def asia_pacific():
    s = new_slide()
    head(s, 'WHO NEEDS IT · ASIA-PACIFIC · TEAM ASSESSMENT', 'Most of Asia-Pacific has no reasoning layer', 'LuMap')
    s.shapes.add_picture(os.path.join(ASSETS, 'map', 'ap_need_map.png'), Pt(58), Pt(116), Pt(423), Pt(370))
    x, w = 506, 390
    b = box(s, x, 118, w, 50, fill='deep', kind='round', r=8)
    text(s, x + 16, 124, w - 30, 12, [R('BANGLADESH', 8, 'bright', True, 1.5)])
    text(s, x + 16, 138, w - 30, 22, [R('Nagorik Shathi, live on Android in a controlled release', 11.5, 'white', True)])
    groups = [('red', 'NOTHING CLOSE', '6', 'Afghanistan, Myanmar, Laos, Timor-Leste, Papua New Guinea, Solomon Islands',
               'No citizen-facing benefit finder found.'),
              ('grayfill', 'SOME SERVICES', '17', 'Pakistan, Nepal, Sri Lanka, Bhutan, Maldives, Indonesia, Philippines, Malaysia, Thailand, Vietnam, Cambodia, Brunei, China, Japan, Taiwan, Mongolia, Fiji',
               'Portals, helplines or a check for one programme (BISP 8171, Aswesuma). Nothing reasons across programmes.'),
              ('green', 'A FINDER EXISTS', '5', 'India, Singapore, South Korea, Australia, New Zealand',
               'Questionnaire finders (myScheme, SupportGoWhere, Bokjiro). Proof that governments want this.')]
    y = 180
    hs = [78, 96, 72]
    noty = [54, 68, 42]
    for (c, lab, n, ctry, note), h, ny in zip(groups, hs, noty):
        box(s, x, y, w, h, fill='card', line='line', kind='round', r=8)
        box(s, x, y, 6, h, fill=c)
        text(s, x + 18, y + 8, 260, 14, [R(lab, 8.5, 'ink', True, 1.5)])
        text(s, x + w - 64, y + 2, 52, 30, [R(n, 22, c if c != 'grayfill' else 'gray', True)], align='r')
        text(s, x + 18, y + 24, w - 90, 44, [R(ctry, 9.5, 'ink', True)], lh=1.08)
        text(s, x + 18, y + ny, w - 34, 26, [R(note, 8, 'muted')], lh=1.05)
        y += h + 8
    foot(s, 'Team assessment, Dec 2026; indicative, not exhaustive. Elsewhere the engine and evidence contract stay the same: each country adds a rule pack and a language pack.', y=505)


# ---------------------------------------------------------------- 8 end marker
def end():
    s = new_slide('black')
    text(s, 0, 200, 960, 80, [R('END OF NEW SLIDES', 60, 'white', True)], align='c', anchor='m')
    text(s, 0, 282, 960, 24, [R('The v3.9 deck starts on the next slide', 18, '9AA39D')], align='c')


for f in (field, bangladesh, south_asia, unique, infra, world, asia_pacific, end):
    f()
out = sys.argv[1]
prs.save(out)
print('saved', out, len(prs.slides), 'slides')
