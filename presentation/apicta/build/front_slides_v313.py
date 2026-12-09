"""Front slides for v3.13, redesigned for eye guidance.

Each slide has one focal element, placed near a rule-of-thirds power point (x 320 / 640, y 180 / 360 on the
960 x 540 pt slide). The reading path is headline, then the focal element, then muted supporting detail, then
sources. One warm accent per slide marks the focal element; everything else stays neutral.
Usage: python front_slides_v313.py out.pptx
"""
import os, sys
from pptx.util import Pt
from pptx.oxml.ns import qn
from lxml import etree
from _front_helpers import C, prs, new_slide, box, line, R, text, shape_text, icon, ASSETS


C['histrong'] = 'B8653F'


def arrow(s, x1, y1, x2, y2, color, w=2.5):
    c = line(s, x1, y1, x2, y2, color, w)
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn('a:tailEnd')); tail.set('type', 'triangle'); tail.set('w', 'med'); tail.set('len', 'med')
    return c


def eyebrow(s, x, y, t, color='accent', w=400):
    text(s, x, y, w, 14, [R(t, 9.5, color, True, 2)])


def foot(s, t, x=64, y=503, w=832, color='muted'):
    text(s, x, y, w, 26, [R(t, 7, color)], lh=1.12)


# 1 ---------------------------------------------------------------- field research: the photo is the focus
def field():
    s = new_slide()
    hero = box(s, 0, 0, 620, 540, fill='tint', line='accent', lw=1.25, dash=True)
    shape_text(hero, [R('PHOTO 1', 10, 'accent', True, 2), R('Rakin at the pharmacy', 22, 'ink', True),
                      R('Paste the photo here, edge to edge, then send it to the back', 9, 'muted')], gap=4)
    X, W = 664, 232
    eyebrow(s, X, 56, 'FIELD RESEARCH')
    text(s, X, 76, W, 96, [R('What we heard at the pharmacy counter', 24, 'ink', True)], lh=1.02)
    text(s, X - 2, 170, 60, 50, [R('“', 54, 'hi', True)])
    text(s, X, 214, W, 72, [R('[QUOTE: one sentence a pharmacist told us]', 14, 'ink', True)], lh=1.12)
    text(s, X, 290, W, 14, [R('[Name, role, place]', 9, 'muted')])
    box(s, X, 318, 40, 2, fill='line')
    text(s, X, 326, W, 46, [R('[N]', 38, 'accent', True)])
    text(s, X, 374, W, 28, [R('pharmacies visited, [month year]', 10, 'muted')])
    for i in range(3):
        b = box(s, X + i * 80, 420, 72, 62, fill='tint', line='accent', lw=0.75, dash=True)
        shape_text(b, [R(f'PHOTO {i + 2}', 7, 'accent', True, 1)], pad=2)
    text(s, X, 488, W, 26, [R('Survey photos and figures from the team. Replace every bracket.', 7, 'muted')])


# 2 ---------------------------------------------------------------- Bangladesh: the broken link is the focus
def bangladesh():
    s = new_slide()
    eyebrow(s, 64, 52, 'BANGLADESH · TODAY’S CHANNELS')
    text(s, 64, 72, 620, 80, [R('No channel today tells you whether you qualify', 30, 'ink', True)], lh=1.0)
    text(s, 64, 152, 600, 18, [R('Five channels a citizen can use, placed on the four steps from need to application.', 11, 'muted')])
    cy = 290
    nodes = [(150, 52, 'DISCOVER', '3 of 5', '333 helpline, Digital Centres if you go in, neighbours by hearsay'),
             (368, 52, 'UNDERSTAND', '2 of 5', '333 and Digital Centres; depends on who answers'),
             (600, 66, 'DECIDE', '0 of 5', 'None. A committee decides after you apply.'),
             (816, 52, 'ACT', '4 of 5', 'Digital Centres, the DSS form in set windows, Family Card if enrolled')]
    line(s, 150 + 52, cy, 368 - 52, cy, 'soft', 3)
    line(s, 368 + 52, cy, 600 - 66, cy, 'hi', 3, dash=True)
    line(s, 600 + 66, cy, 816 - 52, cy, 'hi', 3, dash=True)
    for x, r, step, n, cap in nodes:
        focal = step == 'DECIDE'
        if focal:
            box(s, x - r - 12, cy - r - 12, 2 * r + 24, 2 * r + 24, fill='hi', alpha=0.18, kind='oval')
        c = box(s, x - r, cy - r, 2 * r, 2 * r, fill='hi' if focal else 'card', line=None if focal else 'soft', lw=1.5, kind='oval')
        shape_text(c, [R(step, 7.5 if not focal else 9.5, 'white' if focal else 'accent', True, 1 if not focal else 1.5),
                       R(n, 30 if focal else 17, 'white' if focal else 'ink', True)], gap=1, pad=2)
        cw = 170 if focal else 160
        cx0 = min(max(x - cw / 2, 64), 896 - cw)
        text(s, cx0, cy + r + (22 if focal else 12), cw, 40,
             [R(cap, 10 if focal else 8.5, 'histrong' if focal else 'muted', focal)], align='c', lh=1.08)
    band = box(s, 64, 432, 832, 54, fill='deep', kind='round', r=8)
    for x, _, _, _, _ in nodes:
        d = box(s, x - 10, 422, 20, 20, fill='bright', line='deep', lw=2, kind='oval')
        icon(s, 'LuCheck', '083F34', x - 6, 426, 12)
    text(s, 84, 446, 220, 12, [R('NAGORIK SHATHI', 8.5, 'bright', True, 2)])
    text(s, 84, 460, 800, 18, [R('Covers all four steps, including the missing one: the programme’s own rules decide, and every condition is shown.', 11, 'white', True)])
    foot(s, 'Counts include partial coverage. Coverage judged by the team from each channel’s public description. Sources: UNDP Bangladesh (2025) for 333 and '
            'Digital Centres; DSS online application, dss.bhata.gov.bd (BSS, Aug 2026); Family Card press coverage, March 2026.', y=496)


# 3 ---------------------------------------------------------------- South Asia: the lone point top-right is the focus
def south_asia():
    s = new_slide()
    L, Rr, T, B = 160, 600, 70, 430
    cw, ch = (Rr - L) / 4, (B - T) / 4
    box(s, L + 3 * cw, T, cw, ch, fill='tint')
    for i in range(1, 4):
        line(s, L + i * cw, T, L + i * cw, B, 'line', 0.5, dash=True)
        line(s, L, T + i * ch, Rr, T + i * ch, 'line', 0.5, dash=True)
    line(s, L, B, Rr, B, 'muted', 1); line(s, L, T, L, B, 'muted', 1)
    for i, t in enumerate(['Your ID number', 'A form', 'An interview', 'Your own words']):
        text(s, L + i * cw, B + 6, cw, 12, [R(t, 8.5, 'ink' if i == 3 else 'muted', i == 3)], align='c')
    for j, t in enumerate(['No explanation', 'Lists criteria', 'An agent explains', 'Rule by rule, checked']):
        text(s, 40, B - (j + 1) * ch, L - 48, ch, [R(t, 8.5, 'ink' if j == 3 else 'muted', j == 3)], align='r', anchor='m', lh=1.0)
    text(s, L, B + 22, Rr - L, 12, [R('WHERE IT STARTS  →', 8, 'accent', True, 1.5)], align='c')
    text(s, 40, 46, 400, 12, [R('↑  HOW IT EXPLAINS THE RESULT', 8, 'accent', True, 1.5)])
    cx = lambda i: L + (i + 0.5) * cw
    cy = lambda j: B - (j + 0.5) * ch
    for i, j, dy, name, ctry in [(1, 1, 0, 'myScheme', 'India'), (2, 2, 0, 'Haqdarshak', 'India'), (1, 0, 0, 'Aswesuma', 'Sri Lanka'),
                                 (0, 0, -14, 'BISP 8171', 'Pakistan'), (0, 0, 14, 'Nagarik App', 'Nepal')]:
        x, y = cx(i) - 34, cy(j) + dy
        box(s, x - 6, y - 6, 12, 12, fill='gray', kind='oval')
        text(s, x + 10, y - 7, 100, 14, [[R(name, 8.5, 'ink', True), R('  ' + ctry, 7.5, 'muted')]], anchor='m')
    x, y = cx(3), cy(3) - 8
    box(s, x - 36, y - 36, 72, 72, fill='bright', alpha=0.28, kind='oval')
    d = box(s, x - 20, y - 20, 40, 40, fill='deep', line='bright', lw=2, kind='oval')
    shape_text(d, [R('NS', 10, 'white', True)], pad=0)
    text(s, x - 55, y + 30, 110, 14, [R('Nagorik Shathi', 10, 'ink', True)], align='c')
    X, W = 648, 248
    eyebrow(s, X, 66, 'SOUTH ASIA · NEIGHBOURS')
    text(s, X, 86, W, 110, [R('Only one starts from your story and explains each rule', 24, 'ink', True)], lh=1.02)
    box(s, X, 206, 40, 3, fill='hi')
    text(s, X, 222, W, 130, [R('Our neighbours built a national finder, an agent network, an ID check and a services app. '
                               'Each starts from a form, an ID or an agent. None checks each rule against your facts and shows it.', 10.5, 'muted')], lh=1.2)
    foot(s, 'Positions are the team’s reading of each service’s public pages: an ordered scale, not a measurement. Sources: myscheme.gov.in (PIB, Sep 2022); '
            'MIT Solve listing for Haqdarshak; 8171.bisp.gov.pk; wbb.gov.lk (Welfare Benefits Board, hotline 1924); nagarikapp.gov.np.', y=496)


# 4 ---------------------------------------------------------------- uniqueness: the zero is the focus
def unique():
    s = new_slide('deep')
    eyebrow(s, 64, 52, 'UNIQUENESS', 'bright')
    text(s, 64, 72, 700, 44, [R('Rules decide. AI never does.', 32, 'white', True)])
    base = 372
    bars = [(80, 14, 'Keyword matching'), (210, 6, 'AI reading freely'), (340, 0, 'AI answering typed questions')]
    line(s, 64, base, 470, base, 'deep2', 1.25)
    for x, v, lab in bars:
        h = max(3, v / 14 * 190)
        focal = v == 0
        box(s, x, base - h, 96, h, fill='bright' if focal else 'soft', alpha=None if focal else 0.3)
        if focal:
            text(s, x - 20, base - 132, 136, 120, [R('0', 110, 'bright', True)], align='c', anchor='b')
        else:
            text(s, x, base - h - 30, 96, 26, [R(str(v), 20, 'soft', True)], align='c', anchor='b')
        text(s, x - 10, base + 8, 116, 28, [R(lab, 9, 'white' if focal else 'soft', focal)], align='c', lh=1.05)
    X = 476
    text(s, X, 196, 376, 70, [R('false “you may be eligible” verdicts', 22, 'white', True)], lh=1.05)
    text(s, X, 262, 360, 70, [R('Same rule engine, same 1,160 synthetic verdicts, same ten programmes. Only the way the AI reads the message changed.', 10.5, 'soft')], lh=1.2)
    line(s, 64, 420, 896, 420, 'deep2', 1)
    for i, (n, lab) in enumerate([('91.4%', 'of stated facts found; 99.4% of them right'),
                                  ('49/49', 'wording checks right; every contradiction caught'),
                                  ('75/100', 'the most confidence shown while a programme is unverified')]):
        x = 64 + i * 280
        text(s, x, 430, 110, 30, [R(n, 20, 'bright', True)], anchor='m')
        text(s, x + 108, 430, 160, 30, [R(lab, 8.5, 'soft')], anchor='m', lh=1.1)
    foot(s, 'Internal evaluation, Sep 2026, on synthetic test sets labelled by one person: evaluation/results/jev-latest.md §1, §4, §6. '
            'Confidence cap: src/modules/ai/confidence.ts.', color='soft', y=496)


# 5 ---------------------------------------------------------------- infrastructure: the protected core is the focus
def infra():
    s = new_slide()
    X, W = 64, 270
    eyebrow(s, X, 56, 'INFRASTRUCTURE · TARGET')
    text(s, X, 76, W, 100, [R('Civic AI, hosted like a payment system', 26, 'ink', True)], lh=1.02)
    text(s, X, 190, W, 50, [R('142 km', 42, 'accent', True)])
    text(s, X, 242, 240, 30, [R('between the Dhaka data centre and the Jashore recovery site', 10, 'muted')], lh=1.1)
    for k, t in enumerate(['PCI DSS-certified facility; this app holds no card data',
                           'No data in the public-facing zone',
                           'Identifiers removed before any AI call']):
        y = 300 + k * 44
        box(s, X, y + 5, 7, 7, fill='accent', kind='oval')
        text(s, X + 16, y, 240, 32, [R(t, 10, 'ink', True)], lh=1.1)
    cx, cy = 652, 296
    rings = [(190, 'E9ECE3', 'EDGE', 'Cloudflare, Palo Alto perimeter'), (152, 'D3DDD3', 'DMZ · NO DATA', 'WAF, API gateway'),
             (114, 'B5CDB9', 'FIREWALL', 'Cisco FTD server farm'), (76, '8FC5A2', 'PRIVATE ZONE', 'Kubernetes workloads')]
    for r, f, lab, tag in rings:
        box(s, cx - r, cy - r, 2 * r, 2 * r, fill=f, line='paper', lw=1.5, kind='oval')
        text(s, cx - 60, cy - r + 9, 120, 12, [R(lab, 7.5, 'ink', True, 1.2)], align='c')
        text(s, cx - 70, cy + r - 22, 140, 12, [R(tag, 7, 'muted')], align='c')
    box(s, cx - 52, cy - 52, 104, 104, fill='bright', alpha=0.35, kind='oval')
    core = box(s, cx - 40, cy - 40, 80, 80, fill='deep', kind='oval')
    icon(s, 'LuDatabase', 'FFFFFF', cx - 10, cy - 26, 20)
    text(s, cx - 40, cy - 2, 80, 26, [R('CITIZEN DATA', 7, 'white', True, 1), R('MySQL ×3, Vault', 6.5, 'soft')], align='c', lh=1.1)
    arrow(s, 392, cy, cx - 46, cy, 'hi', 2.5)
    text(s, 370, cy - 30, 100, 26, [R('A citizen’s question', 8.5, 'histrong', True), R('passes five layers', 8, 'muted')], lh=1.05)
    foot(s, 'Target design on PayNext, not yet live: today the app runs on one cloud runtime and moves over in six checked phases. Sources: PayNext DC & DR network '
            'diagram (owner-supplied); product owner, 2 Dec 2026; docs/architecture/01 §1.9, 03 §3.2-3.3, 08 §8.4.', y=496)


# 6 ---------------------------------------------------------------- world: the pattern and Bangladesh are the focus
def world():
    s = new_slide()
    eyebrow(s, 64, 52, 'WHO NEEDS IT · WORLD')
    text(s, 64, 72, 560, 80, [R('Benefit finders cluster in rich countries. Fragile states have none.', 26, 'ink', True)], lh=1.02)
    for i, (n, c, lab) in enumerate([('9', 'green', 'have a benefit finder'), ('148', 'gray', 'have services, no finder'), ('39', 'red', 'fragile, nothing close')]):
        x = 640 + i * 88
        box(s, x, 62, 4, 66, fill=c)
        text(s, x + 12, 58, 70, 40, [R(n, 30, c, True)])
        text(s, x + 12, 98, 72, 30, [R(lab, 8, 'muted', True)], lh=1.05)
    s.shapes.add_picture(os.path.join(ASSETS, 'map', 'world_all.png'), Pt(80), Pt(166), Pt(800), Pt(320))
    foot(s, 'All 196 countries classified, Dec 2026. Red: World Bank list of Fragile and Conflict-affected Situations (FY2025). Green: national benefit finder confirmed: usa.gov/benefit-finder; canada.ca Benefits Finder; gov.uk benefits calculators; '
            'mesdroitssociaux.gouv.fr; myscheme.gov.in; supportgowhere.life.gov.sg; bokjiro.go.kr; servicesaustralia.gov.au; workandincome.govt.nz. Grey: every other country; no national finder found. Map: Natural Earth.', y=496)


# 7 ---------------------------------------------------------------- Asia-Pacific: the 23 of 28 is the focus
def asia_pacific():
    s = new_slide()
    s.shapes.add_picture(os.path.join(ASSETS, 'map', 'ap_all.png'), Pt(30), Pt(36), Pt(520), Pt(455))
    X, W = 600, 296
    eyebrow(s, X, 56, 'WHO NEEDS IT · ASIA-PACIFIC')
    text(s, X, 76, W, 100, [[R('No benefit finder in ', 24, 'ink', True), R('23 of 28', 24, 'hi', True), R(' Asia-Pacific countries', 24, 'ink', True)]], lh=1.02)
    y0, h = 190, 30
    x = X
    for n, c in [(5, 'red'), (18, 'grayfill'), (5, 'green')]:
        w = W * n / 28
        b = box(s, x, y0, w - 2, h, fill=c)
        shape_text(b, [R(str(n), 11, 'white', True)], pad=0)
        x += w
    rows = [('red', 'Nothing close', 'Afghanistan, Myanmar, Timor-Leste, Papua New Guinea, Solomon Islands'),
            ('gray', 'Some services', 'Portals, helplines, one-programme checks: Pakistan, Nepal, Sri Lanka, Indonesia, Laos and 13 more'),
            ('green', 'A finder exists', 'India, Singapore, South Korea, Australia, New Zealand')]
    for k, (c, lab, body) in enumerate(rows):
        y = 238 + k * 52
        box(s, X, y + 3, 8, 8, fill=c, kind='oval')
        text(s, X + 16, y, W - 16, 14, [R(lab, 10, 'ink', True)])
        text(s, X + 16, y + 15, W - 16, 30, [R(body, 8.5, 'muted')], lh=1.08)
    card = box(s, X, 404, W, 74, fill='deep', kind='round', r=8)
    text(s, X + 16, 414, W - 32, 12, [R('BANGLADESH', 8, 'bright', True, 2)])
    text(s, X + 16, 430, W - 32, 44, [R('Nagorik Shathi is live on Android. A new country needs only a rule pack and a language pack.', 10.5, 'white', True)], lh=1.12)
    foot(s, 'Same rules as the world map: red = World Bank fragile list. The 28 are the countries labelled on the map, excluding Bangladesh. Map: Natural Earth.', x=600, w=296, y=490)


def end():
    s = new_slide('black')
    text(s, 0, 200, 960, 80, [R('END OF NEW SLIDES', 60, 'white', True)], align='c', anchor='m')
    text(s, 0, 282, 960, 24, [R('The v3.9 deck starts on the next slide', 18, '9AA39D')], align='c')


for f in (field, bangladesh, south_asia, unique, infra, world, asia_pacific, end):
    f()
prs.save(sys.argv[1])
print('saved', sys.argv[1], len(prs.slides), 'slides')
