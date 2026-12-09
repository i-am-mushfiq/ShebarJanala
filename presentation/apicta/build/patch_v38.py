# v3.8 from v3.7: slides 12, 13, 23 and 25 redone with less on screen (one headline, one visual idea, detail in notes),
# in the owner's style. No new facts. Usage (from presentation/apicta): python build/patch_v38.py
import os
HERE = os.path.dirname(os.path.abspath(__file__))
v34 = open(os.path.join(HERE, 'patch_v34.py'), encoding='utf8').read().split('# ---------------- 2 ·')[0]
v34 = v34.replace("'Nagorik-Shathi-APICTA-2026 v3.3.pptx', 'Nagorik-Shathi-APICTA-2026 v3.4.pptx'",
                  "'Nagorik-Shathi-APICTA-2026 v3.7.pptx', 'Nagorik-Shathi-APICTA-2026 v3.8.pptx'")
exec(compile(v34, 'patch_v34_helpers', 'exec'))   # reset, eyebrow, headline, kicker, mintsq, chainlink, place_sources, notes ...
def has(n, k): return k in ' '.join(sh.text_frame.text for sh in O[n].shapes if sh.has_text_frame)
assert has(12, 'HOW AN ANSWER IS BUILT') and has(13, 'What happens to one message') and has(23, 'better targeting') and has(25, 'The paying market is offices')
def setnotes(s, text): s.notes_slide.notes_text_frame.text = text

# ---------------- 12 · the solution: one headline, three steps, one line ----------------
s = O[12]; reset(s)
eyebrow(s, '02  |  THE SOLUTION')
headline(s, 'Tell it what happened. ', 'See what you may qualify for, and why.', w=10.5, h=1.5, size=34)
bar(s, 0.83, 2.75)
for k, (ic, h, d) in enumerate([('LuMessageCircle', 'AI reads', 'Your words become facts. If unsure, it asks.'),
                                ('LuScale', 'Rules decide', 'Each programme\'s own rules, run in code.'),
                                ('LuShieldCheck', 'AI explains', 'Wording is checked against the fixed answer.')]):
    x = 0.8 + k * 4.05
    mintsq(s, x, 3.55, 0.72, ic)
    tb(s, x, 4.45, 3.5, 0.45, h, 20, DEEP, True)
    tb(s, x, 4.95, 3.4, 0.8, d, 13, SMOKE, spacing=1.12)
    if k < 2: chainlink(s, x + 3.35, 3.84)
tb(s, 0.8, 6.0, 11.5, 0.5, 'AI never decides who qualifies.', 20, LEAF, True)
place_sources(s, w=10.5)
setnotes(s, 'What the citizen gets: the programmes that may apply (filtered by district); a verdict for each, with every condition '
            'met or missing; the one question that settles an unknown; the papers to bring, the steps and the office.')

# ---------------- 13 · what just happened: the quote, then four short beats (dark) ----------------
s = O[13]; reset(s, bg=DEEP)
eyebrow(s, '02  |  WHAT JUST HAPPENED', color=LEAF)
headline(s, 'One message, ', 'before anyone answers it.', w=11.5, h=0.9, size=32, dark=True)
tb(s, 0.8, 2.25, 11.7, 0.6, '"আমার স্বামী মারা গেছেন, আমার তিনটি সন্তান আছে। আমি কী সহায়তা পেতে পারি?"', 18, 'FFFFFF', True)
tb(s, 0.8, 3.0, 11.7, 0.4, '"My husband has died and I have three children. What help can I get?"  Rahima, Rangpur (demo persona)', 13, IVMUTED)
connector(s, 1.0, 4.08, 12.2, 4.08, DARKLINE, 2)
for k, (h, d) in enumerate([('Understand', 'Widowed, three children. Income not stated.'),
                            ('Check', 'Sure facts kept. Unsure ones confirmed.'),
                            ('Decide', 'Income missing, so the answer is "unknown".'),
                            ('Reply', 'Asks her income. "About 800 taka": may be eligible.')]):
    x = 1.0 + k * 2.95
    shape(s, MSO_SHAPE.OVAL, x, 3.92, 0.32, 0.32, LEAF if k == 2 else DARKCARD, LEAF, lw=1.5)
    tb(s, x, 4.45, 2.7, 0.4, h, 17, LEAF if k == 2 else 'FFFFFF', True)
    tb(s, x, 4.9, 2.65, 0.9, d, 12.5, IVMUTED, spacing=1.12)
place_sources(s, w=10.5)
for sh in s.shapes:
    if sh.has_text_frame and inch(sh.top) >= 6.7:
        for p in sh.text_frame.paragraphs:
            for r in p.runs: r.font.color.rgb = rgb(IVMUTED)
setnotes(s, 'A model never sees the rules or produces the verdict. It answers typed questions about the writer, and code reads the numbers. '
            'Confident facts (0.90 or above) are accepted; uncertain ones come back for one tap to confirm.')

# ---------------- 23 · savings: one sentence, three bars ----------------
s = O[23]; reset(s)
eyebrow(s, '04  |  VALUE FOR GOVERNMENT')
headline(s, 'Every 1% better targeting ', 'is worth Tk 1,167 crore a year.', w=6.3, h=2.0, size=32)
bar(s, 0.83, 3.35)
kicker(s, 'About 22% of social benefits reach the richest fifth. Coded rules at approval make those cases visible before payment.', 0.8, 3.7, 5.9, 14)
tb(s, 0.8, 5.6, 5.9, 0.6, 'Illustrative arithmetic, not a measured saving.', 11, TERRA_INK)
for k, (pct, crore, usd) in enumerate([(1, '1,167', '93'), (2, '2,335', '187'), (5, '5,837', '467')]):
    y = 1.75 + k * 1.45
    tb(s, 7.4, y, 1.0, 0.55, f'{pct}%', 24, DEEP, True)
    shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, 8.4, y + 0.1, 4.3 * pct / 5, 0.38, [SAGE, GREEN, DEEP][k], radius=0.3)
    tb(s, 8.4, y + 0.6, 4.4, 0.4, [[(f'Tk {crore} crore', {'bold': True, 'size': 15, 'color': DEEP}), (f'   ≈ ${usd} M', {'size': 12, 'color': SMOKE})]], 13)
place_sources(s, w=10.5)
setnotes(s, 'Say: Bangladesh spends Tk 1,16,731 crore a year on social security. The Finance Division says about 22% of benefits reach the richest '
            'fifth. Every 1% of that budget moved to the right families is Tk 1,167 crore, about $93 million, a year.\n\n'
            'Where the saving comes from: ineligible applications flagged before payment; complete files reach the office the first time; '
            'fewer repeat visits and calls to 333. It depends on officers using the coded rules at approval.\n\n'
            'Administrative saving, once data exist: applications avoided × officer cost per application [TO MEASURE IN PILOT].')

# ---------------- 25 · paying market: three numbers, one line each ----------------
s = O[25]; reset(s)
pic(s, ILL + 'access_landscape.png', 7.9, 4.25, 5.43, 5.43 * 396 / 736)
eyebrow(s, '04  |  WHO PAYS')
headline(s, 'The paying market is offices, ', 'not citizens.', w=11.0, h=0.9, size=32)
bar(s, 0.83, 2.2)
for k, (num, lab, buys) in enumerate([('4,554', 'Union Parishads', 'a budget-transparency module'),
                                      ('9,500+', 'Digital Centres', 'a licence per operator seat'),
                                      ('95', 'social security programmes', 'a verified front door')]):
    x = 0.8 + k * 3.7
    tb(s, x, 2.75, 3.5, 0.8, num, 40, GREEN, True)
    tb(s, x, 3.6, 3.4, 0.4, lab, 15, DEEP, True)
    tb(s, x, 4.0, 3.3, 0.5, 'would buy ' + buys, 12, SMOKE)
kicker(s, 'Prices follow a willingness-to-pay study, so no total is claimed yet.', 0.8, 5.4, 6.8, 13)
place_sources(s, w=7.0)
setnotes(s, 'Value = Union Parishads × [PRICE per union per month] × 12; Digital Centres: seats × [PRICE per seat per month] × 12; '
            'programmes × [PRICE per programme per year]. The budget-transparency module is built, not launched.')

prs.save(OUT); print('saved', OUT, len(prs.slides))
