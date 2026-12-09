# Second round of edits to "Nagorik-Shathi-APICTA-2026 v2.1.pptx" (2 Dec 2026):
#   12 budget in US$ with stat cards, 14 targeting with 100-square grids, 18 channels diagram,
#   21-23 reworded and redesigned, 24-28 rebuilt as one product-journey set, 33-41 feature slides
#   as icon cards beside framed screenshots, 42-43 governance hero and trust slide polished.
# Runs patch_v21.py first (which starts from the untouched copy), so the chain stays repeatable.
# Usage (from presentation/apicta): python build/patch_v21b.py
import os, runpy
from pptx.enum.dml import MSO_LINE

HERE = os.path.dirname(os.path.abspath(__file__))
g = runpy.run_path(os.path.join(HERE, 'patch_v21.py'))
from pptx import Presentation
globals().update({k: v for k, v in g.items() if not k.startswith('__') and k not in ('prs', 'S')})
prs = Presentation(CANON)
S = lambda n: prs.slides[n - 1]
DARKCARD, DARKLINE = '0E4A3C', '1E5A48'
TERRA_BG, TERRA_LINE, TERRA_INK = 'FBF1EC', 'EBCDBD', 'B8653F'


def arrow(s, kind, x, y, w, h, fill=SAGE):
    return shape(s, kind, x, y, w, h, fill)

def behind(s, el, ref):
    """Move element el just before ref in the shape tree (so it draws behind)."""
    el.getparent().remove(el); ref.addprevious(el)

def frame(s, picture, pad=0.07):
    c = card(s, picture.left / 914400 - pad, picture.top / 914400 - pad,
             picture.width / 914400 + 2 * pad, picture.height / 914400 + 2 * pad, 'FFFFFF', LINE, radius=0.06)
    behind(s, c._element, picture._element)

def headline2(s, x, y, w, h, a, b, size, dark=False, anchor=MSO_ANCHOR.TOP):
    return tb(s, x, y, w, h, [[(a, {}), (b, {'color': LEAF if dark else GREEN})]], size, IVORY if dark else DEEP, True,
              anchor=anchor, spacing=0.98)

def light_bg(s): s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(CREAM)


# ---------- 12: the budget, in US$ ----------
s = S(12); clear(s, keep=(203, 204))
tb(s, 0.89, 0.62, 8, 0.3, 'SOCIAL SECURITY BUDGET · FY2025-26', 11, LEAF, True)
headline2(s, 0.89, 0.98, 11.5, 1.3, 'US$9.33 billion a year,', ' spread across 95 programmes', 34, True)
tb(s, 0.89, 2.28, 9, 0.35, 'Tk 1,16,731 crore. Each programme has its own rules, forms and office.', 13, IVMUTED)
pic_ = named(s, 204); pic_.left, pic_.top = Inches(0.75), Inches(3.35)
for i, (big, small) in enumerate([('14.78%', 'of the national budget'), ('1.87%', 'of GDP'),
                                  ('140 → 95', 'programmes, merged since FY2024-25'), ('35M+', 'people paid directly (G2P), verified by NID and phone')]):
    x = 8.05 + (i % 2) * 2.25; y = 3.05 + (i // 2) * 1.72
    card(s, x, y, 2.1, 1.57, DARKCARD, DARKLINE, shadow=False)
    tb(s, x + 0.2, y + 0.2, 1.8, 0.55, big, 24 if len(big) < 7 else 20, LEAF, True)
    tb(s, x + 0.2, y + 0.78, 1.75, 0.75, small, 11, IVMUTED, spacing=1.12)
tb(s, 0.89, 6.86, 10.5, 0.4, 'Sources: Finance Division, Social Security Budget Report FY2025-26, pp. 15, 45, 69. US$ at Tk 125 = US$1.', 9, IVMUTED)

# ---------- 14: targeting, as 100-square grids ----------
s = S(14); note = named(s, 257).text_frame.text.strip()
clear(s, keep=(258,)); light_bg(s)
tb(s, 0.89, 0.62, 6, 0.3, 'TARGETING', 11, GREEN, True)
headline2(s, 0.89, 0.92, 11.5, 1.05, 'Help goes to the wrong people,', ' and misses the right ones', 28)
for x, dark, tag, big, text, filled, cap in [
        (0.89, False, '01 · INCLUSION ERROR', '22%', 'of social benefits reach the richest 20% of households.', 22, 'Each square is 1% of all social benefits.'),
        (6.78, True, '02 · EXCLUSION ERROR', '53.9%', 'of poor and vulnerable families receive no social protection.', 54, 'Each square is 1% of poor and vulnerable families.')]:
    card(s, x, 2.15, 5.65, 4.45, DEEP if dark else 'FFFFFF', DEEP if dark else LINE)
    tb(s, x + 0.35, 2.35, 5, 0.3, tag, 11, 'F0B99C' if dark else TERRA_INK, True)
    tb(s, x + 0.35, 2.62, 2.35, 0.85, big, 46, LEAF if dark else DEEP, True)
    tb(s, x + 2.75, 2.72, 2.6, 0.8, text, 13, IVORY if dark else DEEP, True, anchor=MSO_ANCHOR.MIDDLE, spacing=1.1)
    for k in range(100):
        cx = x + 0.38 + (k % 20) * 0.245; cy = 3.8 + (k // 20) * 0.35
        on = k < filled
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, 0.19, 0.27, TERRA if on else (DARKLINE if dark else 'E4E8DC'), radius=0.25)
    tb(s, x + 0.35, 5.68, 5, 0.3, cap, 10, IVMUTED if dark else SMOKE, italic=True)
tb(s, 0.89, 6.72, 10.6, 0.5, note + ' Sources: Finance Division SS Budget Report FY2025-26, p.56 (ASPIRE 2023); HIES 2022 analysis via The Daily Star.', 9, SMOKE)

# ---------- 18: channels exist; the reasoning layer is missing ----------
s = S(18); clear(s); light_bg(s)
tb(s, 0.8, 0.9, 5.6, 0.3, 'THE MISSING LAYER', 11, GREEN, True)
tb(s, 0.8, 1.3, 5.6, 3.0, [[('Different channels already exist. ', {}), ('What is missing is a safe civic reasoning layer.', {'color': GREEN})]],
   34, DEEP, True, spacing=0.98)
bar(s, 0.83, 4.5)
tb(s, 0.8, 4.75, 5.3, 1.4, 'Portals, helplines and chatbots each solve part of the problem. None of them reasons safely from what happened to a person to what the rules say.',
   15, SMOKE, spacing=1.18)
X0, W = 7.0, 5.6
card(s, X0, 0.55, W, 0.95, 'FFFFFF')
disc(s, 'LuUser', X0 + 0.2, 0.7, 0.62, LEAF)
tb(s, X0 + 1.0, 0.55, W - 1.2, 0.95, [[('A citizen: ', {'bold': True}), ('“My husband died. What help can I get?”', {'italic': True})]], 13, DEEP, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, MSO_SHAPE.DOWN_ARROW, X0 + W / 2 - 0.17, 1.58, 0.34, 0.36)
miss = shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, X0, 2.02, W, 1.0, TERRA_BG, TERRA, lw=2, radius=0.15)
miss.line.dash_style = MSO_LINE.DASH
disc(s, 'LuCircleHelp', X0 + 0.2, 2.2, 0.62, TERRA)
tb(s, X0 + 1.0, 2.02, W - 1.2, 1.0, [[('Safe civic reasoning layer', {'bold': True, 'size': 15})], [('Missing today', {'color': TERRA_INK, 'size': 11})]],
   13, DEEP, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, MSO_SHAPE.DOWN_ARROW, X0 + W / 2 - 0.17, 3.1, 0.34, 0.36)
for i, (logo, extra, label) in enumerate([(LOGO + 'mygov.png', None, 'Portals'), (LOGO + 'a2i_seal.png', '333', 'Helpline and Digital Centres'),
                                          (LOGO + 'chatgpt.png', None, 'AI chatbots')]):
    x = X0 + i * (W / 3)
    w = W / 3 - 0.12
    card(s, x, 3.55, w, 1.55, 'FFFFFF')
    if extra:
        fit_pic(s, logo, x + 0.12, 3.68, 0.75, 0.8)
        tb(s, x + 0.85, 3.68, w - 0.95, 0.8, extra, 22, DEEP, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    else:
        fit_pic(s, logo, x + 0.2, 3.7, w - 0.4, 0.78)
    tb(s, x + 0.08, 4.55, w - 0.16, 0.5, label, 11, DEEP, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
arrow(s, MSO_SHAPE.DOWN_ARROW, X0 + W / 2 - 0.17, 5.18, 0.34, 0.36)
card(s, X0, 5.62, W, 0.95, DEEP, DEEP)
disc(s, 'LuLandmark', X0 + 0.2, 5.78, 0.62, LEAF)
tb(s, X0 + 1.0, 5.62, W - 1.2, 0.95, [[('95 programmes', {'bold': True, 'color': LEAF}), (', each with its own rules, forms and office', {})]], 13, IVORY, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 21: four rules we never break ----------
s = S(21); clear(s, keep=(366,))
tb(s, 0.8, 0.75, 6, 0.3, 'DESIGN PRINCIPLES', 11, GREEN, True)
tb(s, 0.8, 1.15, 7.2, 0.8, 'Four rules we never break', 32, DEEP, True)
bar(s, 0.83, 2.2)
for i, (icon, t, b) in enumerate([('LuMessageCircle', 'AI handles language', 'It reads Bangla, English and Banglish, and words the reply.'),
                                  ('LuScale', 'Rules handle rights', "Eligibility comes from each programme's rules, run in code."),
                                  ('LuLandmark', 'Sources establish truth', 'Every amount and condition traces to an official source.'),
                                  ('LuUsers', 'Humans stay accountable', 'The responsible office makes the final decision.')]):
    x = 0.8 + (i % 2) * 2.95; y = 2.6 + (i // 2) * 2.0
    card(s, x, y, 2.8, 1.85, 'FFFFFF')
    disc(s, icon, x + 0.22, y + 0.22, 0.6, LEAF)
    tb(s, x + 0.22, y + 0.9, 2.5, 0.35, t, 12.5, DEEP, True)
    tb(s, x + 0.22, y + 1.25, 2.45, 0.6, b, 10.5, SMOKE, spacing=1.12)

# ---------- 22: the solution ----------
s = S(22); src = named(s, 389).text_frame.text.strip()
clear(s, keep=(375, 390))
tb(s, 0.89, 0.75, 6, 0.3, 'THE SOLUTION', 11, GREEN, True)
headline2(s, 0.89, 1.1, 6.4, 1.6, 'Tell it what happened.', ' See what you may qualify for, and why.', 28)
tb(s, 0.89, 2.75, 6.3, 0.35, "Nagorik Shathi turns a citizen's own words into four things:", 13, SMOKE)
for i, (icon, t) in enumerate([('LuListChecks', 'The programmes that may apply, filtered by district'),
                               ('LuClipboardCheck', 'A verdict for each, with every condition met or missing'),
                               ('LuMessageCircleQuestion', 'The one question that settles an unknown'),
                               ('LuFolderOpen', 'The papers to bring, the steps, and the office')]):
    y = 3.25 + i * 0.85
    card(s, 0.89, y, 6.3, 0.72, 'FFFFFF')
    disc(s, icon, 1.02, y + 0.11, 0.5, MINT, GREEN)
    tb(s, 1.7, y, 5.35, 0.72, t, 13, DEEP, True, anchor=MSO_ANCHOR.MIDDLE)
tb(s, 0.89, 6.86, 6.4, 0.4, src, 9, SMOKE)
tb(s, 8.2, 0.95, 4.4, 0.3, 'HOW AN ANSWER IS BUILT', 11, LEAF, True)
shape(s, MSO_SHAPE.RECTANGLE, 8.5, 1.9, 0.04, 3.6, DARKLINE)
for i, (t, b) in enumerate([('AI reads the message', "Turns the citizen's words into typed facts, and asks when unsure."),
                            ('Rules decide', "Each programme's rules run in code. No model is involved."),
                            ('AI explains the fixed plan', 'Verdicts, amounts and citations are fixed first. A verifier checks the wording.')]):
    y = 1.55 + i * 1.75
    shape(s, MSO_SHAPE.OVAL, 8.2, y, 0.62, 0.62, LEAF if i != 1 else IVORY)
    tb(s, 8.2, y, 0.62, 0.62, str(i + 1), 16, DEEP, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    tb(s, 9.05, y - 0.02, 3.6, 0.4, t, 16, IVORY, True)
    tb(s, 9.05, y + 0.4, 3.5, 1.0, b, 12, IVMUTED, spacing=1.18)
card(s, 8.2, 6.05, 4.4, 0.7, DARKCARD, DARKLINE, shadow=False)
tb(s, 8.4, 6.05, 4.1, 0.7, 'AI never decides who qualifies.', 13, LEAF, True, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 23: one journey ----------
s = S(23); clear(s, keep=(395, 399))
tb(s, 0.8, 0.95, 5.6, 0.3, 'THE JOURNEY', 11, GREEN, True)
tb(s, 0.8, 1.3, 5.7, 2.0, 'One journey, from need to action', 42, DEEP, True, spacing=0.95)
bar(s, 0.83, 3.42)
tb(s, 0.8, 3.65, 5.6, 0.7, 'From the first question to a submitted application, in Bangla, in one app.', 15, SMOKE, spacing=1.15)
for i, (icon, t) in enumerate([('LuHeartCrack', 'Need'), ('LuSearch', 'Find'), ('LuClipboardCheck', 'Check'),
                               ('LuMessageCircle', 'Explain'), ('LuFolderOpen', 'Act'), ('LuCalendar', 'Track')]):
    x = 0.8 + (i % 3) * 1.92; y = 4.6 + (i // 3) * 0.82
    card(s, x, y, 1.8, 0.66, 'FFFFFF', radius=0.5)
    disc(s, icon, x + 0.09, y + 0.09, 0.48, LEAF)
    tb(s, x + 0.66, y, 1.1, 0.66, [[(f'{i + 1}  ', {'color': GREEN}), (t, {})]], 13, DEEP, True, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 24: four screens ----------
s = S(24)
caps = [(named(s, k1).text_frame.text.strip(), named(s, k2).text_frame.text.strip()) for k1, k2 in ((410, 411), (415, 416), (420, 421), (425, 426))]
clear(s, keep=(405, 406, 427, 428, 429, 430, 407, 412, 417, 422))
set_text(named(s, 406), 'Four screens, from question to plan'); named(s, 406).height = Inches(0.7)
for i, k in enumerate((407, 412, 417, 422)):
    p = named(s, k); h = 3.45; w = h * p.width / p.height
    cx = 0.89 + i * 3.0 + 1.35
    p.left, p.top, p.width, p.height = Inches(cx - w / 2), Inches(2.05), Inches(w), Inches(h)
    frame(s, p)
    shape(s, MSO_SHAPE.OVAL, cx - w / 2 - 0.3, 1.8, 0.58, 0.58, LEAF)
    tb(s, cx - w / 2 - 0.3, 1.8, 0.58, 0.58, str(i + 1), 16, 'FFFFFF', True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    tb(s, cx - 1.35, 5.68, 2.7, 0.35, caps[i][0], 16, DEEP, True, PP_ALIGN.CENTER)
    tb(s, cx - 1.3, 6.02, 2.6, 0.6, caps[i][1], 11, SMOKE, align=PP_ALIGN.CENTER, spacing=1.1)
    if i < 3:
        arrow(s, MSO_SHAPE.CHEVRON, cx + w / 2 + 0.32, 3.55, 0.3, 0.45, SAGE)

# ---------- 25: worked example ----------
s = S(25); quote = named(s, 440).text_frame.text.strip().split('\n')
model_line = named(s, 452).text_frame.text.strip()
clear(s, keep=(436, 437, 453, 454, 455, 456))
card(s, 0.89, 2.45, 11.56, 1.15, DARKCARD, DARKLINE, shadow=False)
disc(s, 'LuUser', 1.1, 2.7, 0.65, LEAF)
tb(s, 2.0, 2.45, 10.3, 1.15, [[(quote[0], {'bold': True, 'size': 16, 'color': IVORY})], [(quote[-1], {'size': 11, 'color': IVMUTED})]], 14, IVORY, anchor=MSO_ANCHOR.MIDDLE)
stages = [('LuUser', 'UNDERSTAND', 'About the writer', 'Widowed: yes (herself). Children: yes. Income: not stated.'),
          ('LuShieldCheck', 'CHECK', 'Policy', 'Confident facts are accepted. Uncertain ones come back for one tap to confirm.'),
          ('LuClipboardCheck', 'DECIDE', 'Rule engine', 'Widow allowance: income is missing, so the result is “unknown”.'),
          ('LuMessageCircleQuestion', 'REPLY', 'One question', 'Asks “What is your monthly income?”, then decides.')]
for i, (icon, tag, t, b) in enumerate(stages):
    x = 0.89 + i * 2.97; hi = i == 2
    card(s, x, 3.95, 2.68, 2.1, LEAF if hi else DARKCARD, LEAF if hi else DARKLINE, shadow=False)
    disc(s, icon, x + 0.2, 4.15, 0.55, DEEP if hi else LEAF)
    tb(s, x + 0.9, 4.2, 1.7, 0.25, f'{i + 1} · {tag}', 10, DEEP if hi else LEAF, True)
    tb(s, x + 0.9, 4.42, 1.75, 0.35, t, 12.5, DEEP if hi else IVORY, True)
    tb(s, x + 0.2, 4.92, 2.3, 1.05, b, 11.5, DEEP if hi else IVMUTED, spacing=1.15)
    if i < 3: arrow(s, MSO_SHAPE.CHEVRON, x + 2.73, 4.8, 0.2, 0.4, LEAF)
disc(s, 'LuBot', 0.89, 6.22, 0.45, DARKCARD, 'FFFFFF')
tb(s, 1.5, 6.18, 10.9, 0.55, model_line, 12, IVORY, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 26: the same need, two journeys ----------
s = S(26); clear(s, keep=(463, 464, 466, 467, 468, 469))
for row, (y, label, fill, line, dfill, ink, steps) in enumerate([
        (1.95, 'TODAY', TERRA_BG, TERRA_LINE, TERRA, TERRA_INK,
         [('LuUsers', 'Asks a neighbour or a broker'), ('LuLandmark', 'Travels to the wrong office'),
          ('LuFileX', 'Missing paper, sent home'), ('LuUndo2', 'Another day lost, or gives up')]),
        (4.2, 'WITH NAGORIK SHATHI', 'EEF4EA', 'C9DCC4', LEAF, GREEN,
         [('LuMic', 'Says what happened, in Bangla'), ('LuListChecks', 'Sees programmes and the reasons'),
          ('LuFileText', 'Collects the right papers'), ('LuMapPin', 'Goes to the right office, once')])]):
    card(s, 0.89, y, 11.56, 2.0, fill, line, shadow=False)
    tb(s, 1.15, y + 0.25, 2.0, 1.5, label, 13, ink, True, anchor=MSO_ANCHOR.MIDDLE)
    for i, (icon, t) in enumerate(steps):
        x = 3.2 + i * 2.33
        disc(s, icon, x + 0.7, y + 0.3, 0.68, dfill)
        tb(s, x, y + 1.08, 2.08, 0.75, t, 12, DEEP, True, PP_ALIGN.CENTER, spacing=1.1)
        if i < 3: arrow(s, MSO_SHAPE.CHEVRON, x + 2.0, y + 0.5, 0.2, 0.32, dfill)
tb(s, 0.89, 6.3, 11.5, 0.35, 'Intended change, drawn from the design. Not yet measured with real users.', 11, SMOKE, italic=True)

# ---------- 27: theory of change ----------
s = S(27)
stages = [(named(s, a).text_frame.text.strip(), named(s, b).text_frame.text.strip()) for a, b in ((478, 479), (482, 483), (486, 487), (490, 491))]
clear(s, keep=(475, 476, 492, 493, 494, 495, 496))
for i, ((t, b), icon) in enumerate(zip(stages, ['LuFolderOpen', 'LuListChecks', 'LuMapPin', 'LuHeartHandshake'])):
    x = 0.89 + i * 2.97; hyp = i == 3
    c = card(s, x, 2.75, 2.68, 3.0, DARKCARD, TERRA if hyp else DARKLINE, shadow=False)
    if hyp: c.line.dash_style = MSO_LINE.DASH; c.line.width = Pt(1.5)
    disc(s, icon, x + 0.25, 3.0, 0.7, LEAF)
    tb(s, x + 1.1, 3.1, 1.5, 0.5, f'0{i + 1}', 24, LEAF, True)
    tb(s, x + 0.25, 3.9, 2.3, 0.4, t, 17, IVORY, True)
    tb(s, x + 0.25, 4.35, 2.25, 1.3, b, 12, IVMUTED, spacing=1.18)
    if hyp:
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, x + 1.25, 2.6, 1.25, 0.3, TERRA, radius=0.5)
        tb(s, x + 1.25, 2.6, 1.25, 0.3, 'HYPOTHESIS', 9, 'FFFFFF', True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    if i < 3: arrow(s, MSO_SHAPE.CHEVRON, x + 2.73, 4.05, 0.2, 0.4, LEAF)
named(s, 492).top = Inches(6.0)

# ---------- 28: honest limits ----------
s = S(28)
items = [(named(s, ic).image.blob, named(s, l).text_frame.text.strip(), named(s, b).text_frame.text.strip())
         for ic, l, b in ((504, 505, 506), (507, 508, 509), (510, 511, 512))]
clear(s, keep=(502, 503, 513, 514, 515, 516, 517))
for i, (icon, label, body) in enumerate(items):
    x = 0.89 + i * 3.92
    card(s, x, 2.6, 3.72, 3.0, 'FFFFFF')
    shape(s, MSO_SHAPE.OVAL, x + 0.3, 2.85, 0.75, 0.75, TERRA_BG, TERRA_LINE)
    pic(s, icon, x + 0.47, 3.02, 0.41, 0.41)
    disc(s, 'LuX', x + 0.82, 2.8, 0.3, TERRA)
    tb(s, x + 1.25, 2.85, 2.3, 0.75, label, 11, TERRA_INK, True, anchor=MSO_ANCHOR.MIDDLE)
    tb(s, x + 0.3, 3.85, 3.15, 1.7, body, 14, DEEP, True, spacing=1.15)
n513 = named(s, 513); n513.top = Inches(5.82); n513.width = Inches(11.5)

# ---------- 33-41: feature slides as icon cards beside framed screenshots ----------
EMU = 914400.0
def inch(v): return v / EMU
def feature(n):
    s = S(n); shapes = list(s.shapes)
    texts = [sh for sh in shapes if sh.has_text_frame and sh.text_frame.text.strip()]
    def first_run(sh):
        r = sh.text_frame.paragraphs[0].runs
        return r[0] if r else None
    keep = set()
    for sh in shapes:
        if inch(sh.left) > 11.7 or (sh.has_text_frame and (abs(inch(sh.top) - 0.83) < 0.05 or abs(inch(sh.top) - 1.17) < 0.05
                                                             or sh.text_frame.text.strip().startswith('Sources'))):
            keep.add(sh.shape_id)
    icons = [sh for sh in shapes if sh.shape_type == 13 and inch(sh.width) < 0.4 and inch(sh.left) < 8 and sh.shape_id not in keep]
    items = []
    for ic in icons:
        def score(t):
            dt, dl = inch(t.top) - inch(ic.top), inch(t.left) - inch(ic.left)
            if abs(dt) < 0.1 and 0 < dl < 0.6: return abs(dt)
            if abs(dl) < 0.05 and 0.2 < dt < 0.6: return dt
            return 9
        cands = [t for t in texts if first_run(t) and first_run(t).font.bold and t.shape_id not in keep]
        title = min(cands, key=score)
        body = min([t for t in texts if t is not title and abs(inch(t.left) - inch(title.left)) < 0.05 and 0.1 < inch(t.top) - inch(title.top) < 0.6],
                   key=lambda t: inch(t.top))
        items.append((ic.image.blob, title.text_frame.text.strip(), body.text_frame.text.strip()))
    used = {t.text_frame.text.strip() for _, a, b in items for t in texts if t.text_frame.text.strip() in (a, b)}
    shots = [sh for sh in shapes if sh.shape_type == 13 and inch(sh.width) > 1.0]
    captions = [t for t in texts if t.shape_id not in keep and t.text_frame.text.strip() not in used and inch(t.left) > 6]
    extra = [sh for sh in shapes if sh.shape_id not in keep and sh not in shots and sh not in icons and sh.shape_type != 1
             and not (sh.has_text_frame and sh.text_frame.text.strip() in used) and sh not in captions]
    cap = ' '.join(c.text_frame.text.strip() for c in captions) if shots else None
    keep_ids = keep | {sh.shape_id for sh in shots} | ({sh.shape_id for sh in shapes if 8 < inch(sh.left) < 11.8} if not shots else set())
    for sh in shapes:
        if sh.shape_id not in keep_ids: sh._element.getparent().remove(sh._element)
    # cards, 2 x 2
    for i, (icon, t, b) in enumerate(items):
        x = 0.89 + (i % 2) * 3.6; y = 2.45 + (i // 2) * 2.12
        card(s, x, y, 3.45, 1.98, 'FFFFFF')
        shape(s, MSO_SHAPE.OVAL, x + 0.22, y + 0.22, 0.56, 0.56, MINT)
        pic(s, icon, x + 0.35, y + 0.35, 0.3, 0.3)
        tb(s, x + 0.92, y + 0.2, 2.4, 0.6, t, 13.5 if len(t) <= 24 else 12, DEEP, True, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)
        tb(s, x + 0.22, y + 0.92, 3.05, 1.0, b, 11, SMOKE, spacing=1.15)
    if shots:
        ratios = [sh.width / sh.height for sh in shots]
        H = min(3.7, (4.0 - 0.25 * (len(shots) - 1)) / sum(ratios))
        x = 8.4 + (4.05 - (sum(ratios) * H + 0.25 * (len(shots) - 1))) / 2
        for sh, r in zip(shots, ratios):
            sh.left, sh.top, sh.width, sh.height = Inches(x), Inches(2.45), Inches(r * H), Inches(H)
            frame(s, sh); x += r * H + 0.25
        if cap: tb(s, 8.35, 2.45 + H + 0.18, 4.1, 0.55, cap, 9.5, SMOKE, align=PP_ALIGN.CENTER, spacing=1.1)
    return s

for n in range(33, 42):
    s = feature(n)
    if n == 40:   # touch-target swatches sit on their own card
        sw = [sh for sh in s.shapes if inch(sh.left) > 8 and inch(sh.left) < 11.8 and inch(sh.top) > 2.3 and inch(sh.top) < 6.5]
        c = card(s, 8.15, 2.3, 4.35, 4.25, 'FFFFFF')
        behind(s, c._element, sw[0]._element)

# ---------- 42: governance hero ----------
s = S(42)
tb(s, 0.8, 1.2, 5.6, 0.3, 'GOVERNANCE', 11, GREEN, True)
card(s, 7.25, 4.35, 5.75, 2.55, 'FFFFFF')
tb(s, 7.5, 4.5, 5.3, 0.3, 'HOW NAGORIK SHATHI KEEPS IT', 10, GREEN, True)
for i, (icon, t) in enumerate([('LuShieldCheck', 'Staff approve every programme before citizens see it.'),
                               ('LuUser', 'Only an administrator can mark a record verified, in a separate step from editing.'),
                               ('LuClipboardCheck', 'Every change is recorded with who made it and when.')]):
    y = 4.88 + i * 0.66
    disc(s, icon, 7.5, y, 0.46, LEAF)
    tb(s, 8.1, y - 0.06, 4.75, 0.6, t, 11.5, DEEP, anchor=MSO_ANCHOR.MIDDLE, spacing=1.08)

# ---------- 43: trust ----------
s = S(43)
ch = named(s, 882); c = card(s, 0.75, 3.15, 5.85, 3.45, 'FFFFFF'); behind(s, c._element, ch._element)
e = named(s, 884)._element; e.getparent().remove(e)
frame(s, named(s, 883))
cap = named(s, 885); cap.left = Inches(7.3); cap.width = Inches(5.15)
disc(s, 'LuCircleHelp', 6.89, 5.75, 0.32, TERRA)

prs.save(CANON)
print('saved', CANON, len(prs.slides), 'slides')
