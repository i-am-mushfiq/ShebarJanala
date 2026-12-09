# v3.7 from v3.6:
#  1. Removed slides that are not duplicates move into the matching appendix section; duplicates stay in REMOVED.
#  2. Appendix sections reordered: HOW IT WORKS, ARCHITECTURE, SECURITY, HOSTING, FEATURES, IMPACT, MARKET, EVIDENCE,
#     HISTORY (with the data-sources slide at its end), REMOVED. The SOURCES divider is hidden at the very end.
#  3. Main deck: a new "what better targeting is worth" slide after the business model.
# Usage (from presentation/apicta): python build/patch_v37.py
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'patch_v24.py'), encoding='utf8').read().split('# =====')[0]
src = src.replace("SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.3.pptx', 'Nagorik-Shathi-APICTA-2026 v2.4.pptx'",
                  "SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v3.6.pptx', 'Nagorik-Shathi-APICTA-2026 v3.7.pptx'")
exec(compile(src, 'patch_v24_helpers', 'exec'))
def txt(n): return ' '.join(sh.text_frame.text for sh in O[n].shapes if sh.has_text_frame)
EXPECT = {96: 'TEAM', 97: 'Civic layer', 98: 'THE HUMAN PROBLEM', 99: 'mostly rural', 100: 'under the microscope', 101: 'Nine in ten',
          102: 'TRACTION', 105: 'poverty line', 107: 'One journey', 109: 'PARTIAL AND PLANNED', 110: 'CATALOGUE', 111: 'FEATURE · ACT',
          112: "HICK'S LAW", 113: "FITTS'S LAW", 114: 'implicit authority', 115: 'civic screens', 116: 'ENGINEERING SCALE', 117: 'CORE ENTITIES',
          118: 'PAYNEXT NETWORK', 119: 'travels through the zones', 120: 'KUBERNETES', 121: 'CI/CD', 122: 'MYSQL', 123: 'ALLOWED CONNECTIONS',
          124: 'The system wins only', 125: 'ENGINEERING QUALITY', 126: 'changed journeys', 127: 'REVENUE · SHOWN', 129: 'reachable market',
          35: 'HOW IT WORKS', 44: 'ARCHITECTURE', 47: 'SECURITY', 53: 'HOSTING', 59: 'FEATURES', 70: 'IMPACT', 74: 'MARKET', 29: 'EVIDENCE',
          78: 'HISTORY', 82: 'SOURCES', 84: 'REMOVED', 83: 'Data sources', 22: 'Institutions pay'}
for n, k in EXPECT.items(): assert k in txt(n), (n, k, txt(n)[:80])

SECT = [('How it works', 35, [114] + list(range(36, 44))),
        ('Architecture', 44, [45, 46, 116, 117]),
        ('Security and privacy', 47, list(range(48, 53)) + [123]),
        ('Hosting on PayNext', 53, list(range(54, 59)) + [118, 119, 120, 121, 122]),
        ('Features and UX', 59, list(range(60, 70)) + [109, 110, 111, 97, 115, 112, 113]),
        ('Impact and journey', 70, [98, 107, 126] + [71, 72, 73] + [99, 101, 105]),
        ('Market and next steps', 74, [129, 75, 76, 77, 100, 102, 127]),
        ('Evidence', 29, [124] + list(range(30, 35)) + [125]),
        ('History and risks', 78, [79, 80, 81, 96, 83])]
STAY = [85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 103, 104, 106, 108, 128, 130]
placed = sorted([d for _, d, _ in SECT] + [n for _, _, ns in SECT for n in ns] + STAY + [84, 82])
assert placed == list(range(29, 131)), sorted(set(range(29, 131)) - set(placed))

# ---- new main-deck slide: what better targeting is worth to government ----
s = new_slide(O[22], 'MARKET VALUE · FOR GOVERNMENT', '', 'Sources: Finance Division, Social Security Budget Report FY2025-26 (Tk 1,16,731 crore; '
              'p.56: about 22% of social benefits reach the richest 20% of households, citing World Bank ASPIRE 2023). Tk 125 = US$1. '
              'Arithmetic by the team.', 'LuHandCoins')
for sh in list(s.shapes):
    if sh.shape_type in (1, 13) and inch(sh.left) > 11.8: remove(sh)
s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb('F7F4EC')
t = title(s); t.width = Inches(6.6); t.height = Inches(1.5)
set_text(t, 'x'); set_two(t, 'Every 1% better targeting ', 'is worth Tk 1,167 crore a year.')
runs = [r for p in t.text_frame.paragraphs for r in p.runs]
for r in runs: r.font.size = Pt(32); r.font.bold = True
runs[0].font.color.rgb = rgb(DEEP); runs[-1].font.color.rgb = rgb(LEAF)
bar(s, 0.92, 2.85)
for sh in s.shapes:
    if sh.has_text_frame and inch(sh.top) >= 6.8:
        for p_ in sh.text_frame.paragraphs:
            for r_ in p_.runs: r_.font.color.rgb = rgb(SMOKE)
tb(s, 0.89, 3.15, 6.4, 1.6, 'Bangladesh spends Tk 1,16,731 crore a year on social security, yet about 22% of benefits reach the richest 20% '
   'of households. When officers check each application against the same coded rules, ineligible approvals become visible before payment.',
   13, SMOKE, spacing=1.15)
tb(s, 0.89, 4.85, 6.4, 0.25, 'WHERE THE SAVING COMES FROM', 10, GREEN, True)
for k, (ic, line) in enumerate([('LuBadgeCheck', 'Ineligible applications flagged before payment'),
                                ('LuFileCheck', 'Complete files reach the office the first time'),
                                ('LuPhoneCall', 'Fewer repeat visits and calls to the 333 helpline')]):
    y = 5.2 + k * 0.45
    icon(s, ic, 0.92, y + 0.04, 0.28, '2E7D4F')
    tb(s, 1.35, y, 5.9, 0.36, line, 12.5, DEEP, anchor=M)
tb(s, 7.75, 1.35, 5.0, 0.3, 'IF THIS SHARE OF THE BUDGET IS BETTER TARGETED', 10, GREEN, True)
for k, (pct, crore, usd) in enumerate([(1, '1,167', '93'), (2, '2,335', '187'), (5, '5,837', '467')]):
    y = 1.85 + k * 1.3
    tb(s, 7.75, y, 1.0, 0.5, f'{pct}%', 22, DEEP, True)
    w = 4.2 * pct / 5
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 8.75, y + 0.08, w, 0.36, [SAGE, GREEN, DEEP][k], radius=0.3)
    tb(s, 8.75, y + 0.52, 4.3, 0.4, [[(f'Tk {crore} crore', {'bold': True, 'size': 14, 'color': DEEP}),
                                      (f'   about US${usd} million a year', {'size': 11, 'color': SMOKE})]], 12)
tb(s, 7.75, 5.85, 5.0, 0.8, 'Illustrative arithmetic, not a measured saving. It depends on officers using the coded rules at approval.',
   10.5, TERRA_INK, spacing=1.1)
s.notes_slide.notes_text_frame.text = (
    'Say: Bangladesh spends Tk 1,16,731 crore a year on social security. The Finance Division says about 22% of benefits reach the richest '
    'fifth. Every 1% of that budget moved to the right families is Tk 1,167 crore, about $93 million, a year.\n\n'
    'Administrative saving, once data exist: ineligible or incomplete applications avoided × officer cost per application '
    '[TO MEASURE IN PILOT] + 333 calls avoided × cost per call [TO MEASURE].')
NEW = s

# ---- order ----
ORDER = [O[i] for i in range(1, 23)] + [NEW] + [O[i] for i in range(23, 29)]
for name, d, ns in SECT: ORDER += [O[d]] + [O[n] for n in ns]
ORDER += [O[84]] + [O[n] for n in STAY] + [O[82]]
assert len(ORDER) == len(prs.slides), (len(ORDER), len(prs.slides))
lst = prs.slides._sldIdLst; els = [sid_of(x) for x in ORDER]
for e in els: lst.remove(e)
for e in els: lst.append(e)
O[82]._element.set('show', '0')

pos = {id(x._element): i for i, x in enumerate(prs.slides, 1)}
idx = O[28]
for sh in list(idx.shapes):
    if (sh.has_text_frame and 1.8 < inch(sh.top) < 6.6) or sh.shape_type == 9: remove(sh)
for k, (name, d, ns) in enumerate(SECT):
    col, row = divmod(k, 5)
    x = 0.89 + col * 6.0; y = 2.0 + row * 0.82
    a, b = pos[id(O[d]._element)], pos[id(O[ns[-1]]._element)]
    tb(idx, x, y, 4.0, 0.5, name, 18, DEEP, True, anchor=M)
    tb(idx, x + 4.0, y, 1.5, 0.5, f'{a}–{b}', 18, GREEN, True, PP_ALIGN.RIGHT, M)
    connector(idx, x, y + 0.66, x + 5.5, y + 0.66, LINE, 0.75)
rp = pos[id(O[84]._element)]
set_text(sources(idx), f'Main deck: slides 1 to 27. Appendix: 28 to {rp - 1}. Removed slides (duplicates, not for presentation): {rp} onwards.')
for i, sl in enumerate(prs.slides, 1):
    for sh in sl.shapes:
        if sh.has_text_frame and inch(sh.left) > 11.6 and inch(sh.top) > 6.85 and sh.text_frame.text.strip().isdigit():
            set_text(sh, str(i))
prs.save(OUT); print('saved', OUT, len(prs.slides))
for name, d, ns in SECT: print(f'{pos[id(O[d]._element)]:>4}-{pos[id(O[ns[-1]]._element)]:<4} {name} ({len(ns)} slides)')
print(f'{rp:>4}      Removed ({len(STAY)} slides)')
