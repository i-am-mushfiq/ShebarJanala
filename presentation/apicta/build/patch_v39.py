# v3.9 from v3.8: slides 12, 13, 23 and 25 rebuilt from scratch around one concrete visual each
#   12 the owner's clay "civic flow" illustration · 13 the actual conversation inside a phone
#   23 the budget as 100 squares · 25 the clay Bangladesh map. Same facts as before; detail stays in the notes.
# Usage (from presentation/apicta): python build/patch_v39.py
import os
HERE = os.path.dirname(os.path.abspath(__file__))
v34 = open(os.path.join(HERE, 'patch_v34.py'), encoding='utf8').read().split('# ---------------- 2 ·')[0]
v34 = v34.replace("'Nagorik-Shathi-APICTA-2026 v3.3.pptx', 'Nagorik-Shathi-APICTA-2026 v3.4.pptx'",
                  "'Nagorik-Shathi-APICTA-2026 v3.8.pptx', 'Nagorik-Shathi-APICTA-2026 v3.9.pptx'")
exec(compile(v34, 'patch_v34_helpers', 'exec'))
def has(n, k): return k in ' '.join(sh.text_frame.text for sh in O[n].shapes if sh.has_text_frame)
assert has(12, 'AI never decides') and has(13, 'One message') and has(23, 'better targeting') and has(25, 'paying market')
keep_notes = {n: O[n].notes_slide.notes_text_frame.text for n in (12, 13, 23, 25)}
SRCS = {12: 'Sources: product architecture review, Nov 2026 (request path: models in 2 of 9 steps). Illustration: Nagorik Shathi.',
        13: 'Conversation recreated for the slide from the seeded demo persona; internal evaluation, Sep 2026 (synthetic test sets). '
            'Widow allowance income limit: Tk 12,000 a year (Finance Division, FY2025-26).',
        23: 'Sources: Finance Division, Social Security Budget Report FY2025-26 (Tk 1,16,731 crore; p.56: about 22% of social benefits reach the '
            'richest 20% of households, citing World Bank ASPIRE 2023). Tk 125 = US$1. Arithmetic by the team.',
        25: 'Sources: SNG-WOFI country profile (OECD/UCLG) for 4,554 Union Parishads; UNDP Bangladesh (2025) for 9,500+ Digital Centres; '
            'Finance Division, Social Security Budget Report FY2025-26 (95 programmes).'}
def srcline(s_, n, w, dark=False):
    tb(s_, 0.8, 6.85, w, 0.45, SRCS[n], 7.5, IVMUTED if dark else SMOKE)
BN = 'Nirmala UI'
def bn(s, x, y, w, h, text, size, color, bold=False, align=PP_ALIGN.LEFT):
    b = tb(s, x, y, w, h, text, size, color, bold, align, M)
    for p in b.text_frame.paragraphs:
        for r in p.runs: r.font.name = BN
    return b

# ================= 12 · the solution =================
s = O[12]; reset(s)
pic(s, ILL + 'cover_civic_flow.png', 6.55, 0.7, 6.6, 6.6 * 941 / 1112)
eyebrow(s, '02  |  THE SOLUTION')
headline(s, 'Tell it what happened. ', 'See what you may qualify for, and why.', w=5.6, h=2.4, size=34)
bar(s, 0.83, 3.75)
for k, t_ in enumerate(['AI reads her words, and asks when it is unsure.', "The programme's own rules decide.", 'AI explains, and a checker verifies every word.']):
    y = 4.1 + k * 0.62
    mintsq(s, 0.8, y + 0.04, 0.38, num=k + 1)
    tb(s, 1.35, y, 4.9, 0.46, t_, 13.5, DEEP, anchor=M)
tb(s, 0.8, 6.05, 5.6, 0.4, 'AI never decides who qualifies.', 16, LEAF, True)
place_sources(s, w=5.8)
srcline(s, 12, 5.8)

# ================= 13 · the conversation, in a phone =================
s = O[13]; reset(s, bg=DEEP)
eyebrow(s, '02  |  WHAT JUST HAPPENED', color=LEAF)
headline(s, 'One message. ', 'Four steps before any answer.', w=6.4, h=1.7, size=32, dark=True)
bar(s, 0.83, 3.0)
for k, (h, d) in enumerate([('Understand', 'Jev reads: widowed, three children, income not stated.'),
                            ('Decide', 'The rules need her income, so the answer is "unknown", plus one question.'),
                            ('Reply', 'With "about 800 taka", the widow allowance applies. Every condition is shown.')]):
    y = 3.35 + k * 0.95
    tb(s, 0.8, y, 6.2, 0.35, h, 15, LEAF, True)
    tb(s, 0.8, y + 0.36, 6.2, 0.55, d, 12.5, IVMUTED)
PX, PY, PW, PH = 8.35, 0.4, 3.7, 6.75
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, PX, PY, PW, PH, '06291F', DARKLINE, lw=1.5, radius=0.09, shadow=True)
SX, SY, SW, SH = PX + 0.14, PY + 0.34, PW - 0.28, PH - 0.5
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, SX, SY, SW, SH, 'F7F4EC', radius=0.05)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, PX + PW / 2 - 0.35, PY + 0.13, 0.7, 0.08, DARKLINE, radius=0.5)
tb(s, SX + 0.15, SY + 0.08, SW - 0.3, 0.3, 'নাগরিক সাথী', 10, GREEN, True)
connector(s, SX, SY + 0.42, SX + SW, SY + 0.42, LINE, 0.75)
def bubble(y, text, gloss, mine, h=0.62, w=2.55):
    x = SX + SW - w - 0.12 if mine else SX + 0.12
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, LEAF if mine else 'FFFFFF', None if mine else LINE, lw=0.75, radius=0.25)
    bn(s, x + 0.12, y, w - 0.24, h, text, 10, 'FFFFFF' if mine else DEEP, True)
    tb(s, x, y + h + 0.02, w, 0.22, gloss, 7.5, SMOKE, False, PP_ALIGN.RIGHT if mine else PP_ALIGN.LEFT)
    return y + h + 0.3
y = SY + 0.6
y = bubble(y, 'আমার স্বামী মারা গেছেন, আমার তিনটি সন্তান আছে। আমি কী সহায়তা পেতে পারি?', 'My husband died, three children. What help can I get?', True, h=0.86, w=3.0)
y = bubble(y, 'আপনার মাসিক আয় কত?', 'What is your monthly income?', False, h=0.42, w=2.0)
y = bubble(y, 'প্রায় ৮০০ টাকা', 'About 800 taka', True, h=0.42, w=1.5)
cx, cw, ch = SX + 0.12, SW - 0.24, 1.75
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, cx, y, cw, ch, 'FFFFFF', LEAF, lw=1.5, radius=0.1)
bn(s, cx + 0.15, y + 0.08, cw - 0.3, 0.32, 'বিধবা ও স্বামী নিগৃহীতা মহিলা ভাতা', 9.5, DEEP, True)
shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, cx + 0.15, y + 0.45, 1.85, 0.3, MINT, radius=0.5)
bn(s, cx + 0.15, y + 0.45, 1.85, 0.3, 'আপনি যোগ্য হতে পারেন', 9, GREEN, True, C)
for j, line in enumerate(['Widowed or deserted: met', 'Income under Tk 12,000 a year: met', '2 documents · Union Parishad office']):
    icon(s, 'LuCheck' if j < 2 else 'LuFileCheck', cx + 0.15, y + 0.87 + j * 0.27, 0.18, '2E7D4F')
    tb(s, cx + 0.4, y + 0.83 + j * 0.27, cw - 0.5, 0.26, line, 8.5, DEEP, anchor=M)
place_sources(s, w=6.6)
srcline(s, 13, 7.0, dark=True)
for sh in s.shapes:
    if sh.has_text_frame and inch(sh.top) >= 6.7:
        for p in sh.text_frame.paragraphs:
            for r in p.runs: r.font.color.rgb = rgb(IVMUTED)

# ================= 23 · the budget as 100 squares =================
s = O[23]; reset(s)
eyebrow(s, '04  |  VALUE FOR GOVERNMENT')
headline(s, 'Every 1% better targeted ', 'is Tk 1,167 crore a year.', w=6.0, h=1.8, size=32)
bar(s, 0.83, 3.15)
kicker(s, 'Bangladesh spends Tk 1,16,731 crore a year on social security. About 22% of benefits reach the richest fifth of households.',
       0.8, 3.45, 5.8, 14)
for k, (fill, line_, t_) in enumerate([(GREEN, None, '1 square = 1% of the budget = Tk 1,167 crore (about $93 million)'),
                                      (TERRA, None, 'About 22% of benefits reach the richest fifth')]):
    y = 4.85 + k * 0.5
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 0.8, y + 0.06, 0.28, 0.28, fill, radius=0.15)
    tb(s, 1.25, y, 5.4, 0.4, t_, 12, DEEP, True, anchor=M)
tb(s, 0.8, 6.0, 5.8, 0.4, 'Illustrative arithmetic, not a measured saving.', 11, TERRA_INK)
WX, WY, SQ, GP = 7.25, 1.0, 0.44, 0.085
tb(s, WX, WY - 0.05, 5.4, 0.3, 'SOCIAL SECURITY BUDGET, FY2025-26 · 100 SQUARES', 9.5, GREEN, True)
for i in range(100):
    r, c = divmod(i, 10)
    x = WX + c * (SQ + GP); y = WY + 0.35 + r * (SQ + GP)
    fill = GREEN if i == 0 else (TERRA if i < 22 else MINT)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, SQ, SQ, fill, 'FFFFFF' if i == 0 else None, lw=2, radius=0.15)
place_sources(s, w=6.0)
srcline(s, 23, 6.2)

# ================= 25 · who pays, beside the map =================
s = O[25]; reset(s)
pic(s, ILL + 'map_bangladesh.png', 8.95, 0.3, 6.9 * 435 / 686, 6.9)
eyebrow(s, '04  |  WHO PAYS')
headline(s, 'The paying market is ', 'offices, not citizens.', w=7.8, h=1.5, size=34)
bar(s, 0.83, 2.8)
for k, (ic, num, lab, buys) in enumerate([('LuLandmark', '4,554', 'Union Parishads', 'a budget-transparency module'),
                                          ('LuMonitorSmartphone', '9,500+', 'Digital Centres', 'a licence for each operator seat'),
                                          ('LuFileCheck', '95', 'social security programmes', 'a verified front door to their programme')]):
    y = 3.2 + k * 1.0
    mintsq(s, 0.8, y + 0.12, 0.6, ic)
    tb(s, 1.6, y, 2.2, 0.85, num, 30, GREEN, True, anchor=M)
    tb(s, 3.85, y + 0.05, 4.6, 0.75, [[(lab, {'bold': True, 'size': 14, 'color': DEEP})], [('would buy ' + buys, {'size': 11.5, 'color': SMOKE})]], 12, anchor=M)
    if k < 2: connector(s, 0.8, y + 0.95, 8.3, y + 0.95, LINE, 0.75)
tb(s, 0.8, 6.3, 7.5, 0.35, 'Prices follow a willingness-to-pay study, so no total is claimed yet.', 11, SMOKE)
place_sources(s, w=7.6)
srcline(s, 25, 7.8)

for n, t_ in keep_notes.items(): O[n].notes_slide.notes_text_frame.text = t_
prs.save(OUT); print('saved', OUT, len(prs.slides))
