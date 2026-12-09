# v3.1 from v3.0: calmer redesign of the slides built in v3.0 (owner feedback "ugly and AI-like", 2 Dec 2026).
# Principles: one strong visual per slide, few or no boxes, no on-screen placeholders (they go to speaker notes).
# Usage (from presentation/apicta): python build/patch_v31.py
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'patch_v24.py'), encoding='utf8').read().split('# =====')[0]
src = src.replace("SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.3.pptx', 'Nagorik-Shathi-APICTA-2026 v2.4.pptx'",
                  "SRC, OUT = os.environ.get('V31_SRC', 'Nagorik-Shathi-APICTA-2026 v3.0.pptx'), os.environ.get('V31_OUT', 'Nagorik-Shathi-APICTA-2026 v3.1.pptx')")
exec(compile(src, 'patch_v24_helpers', 'exec'))

def bare(s, keep_title=True):
    """Keep only eyebrow, title, sources and page number."""
    for sh in list(s.shapes):
        x, y = inch(sh.left), inch(sh.top)
        if (y < 1.3 and x < 1.0) or (y >= 6.8): continue
        remove(sh)
def dark(s):
    s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(DEEP)
    for sh in s.shapes:
        if sh.has_text_frame:
            y = inch(sh.top)
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    r.font.color.rgb = rgb(LEAF if y < 1.0 else ('FFFFFF' if y < 6.8 else IVMUTED))
def photo_right(s, path, x0=7.35):
    im = Image.open(path); W, H = 13.333 - x0, 7.5; ar = im.size[0] / im.size[1]
    p = pic(s, path, x0, 0, W, H)
    if ar > W / H: c = (1 - (W / H) / ar) / 2; p.crop_left = p.crop_right = c
    else: c = (1 - ar / (W / H)) / 2; p.crop_top = p.crop_bottom = c
    return p
def rule(s, x, y, w, col=LINE): connector(s, x, y, x + w, y, col, 1)

# ---- 3 · the gap: three numbers set as type, photo on the right ----
s = O[3]; bare(s)
for sh in s.shapes:
    if sh.has_text_frame and inch(sh.top) > 1.0 and inch(sh.top) < 1.3: sh.width = Inches(6.0)
retitle(s, 'Help exists. Half of poor families never reach it.', 30)
for sh in s.shapes:
    if sh.has_text_frame and inch(sh.top) >= 6.8: sh.width = Inches(6.1)
photo_right(s, 'assets/photos/Rural_people_standing_on_a_road_in_Saria.jpg')
for sh in list(s.shapes):
    if sh.has_text_frame and sh.text_frame.text.strip().isdigit() and inch(sh.left) > 11: remove(sh)
tb(s, 0.89, 6.55, 6.0, 0.25, 'Photo: Afifa Afrin, CC BY-SA 4.0, Wikimedia Commons', 8, SMOKE)
for k, (num, lab) in enumerate([('$9.3 billion', 'spent each year on social security'),
                                ('95 programmes', 'each with its own rules and office'),
                                ('53.9%', 'of poor and vulnerable families receive none of it')]):
    y = 2.55 + k * 1.3
    tb(s, 0.89, y, 6.0, 0.6, num, 32, TERRA_INK if k == 2 else GREEN, True)
    tb(s, 0.89, y + 0.62, 6.0, 0.4, lab, 14, DEEP)
    if k < 2: rule(s, 0.89, y + 1.17, 5.9)
notes(s, 'Sources: Finance Division SS Budget Report FY2025-26; CPD (2023) on HIES 2022 (press report; read the primary before Jakarta).') if 'notes' in dir() else None
s.notes_slide.notes_text_frame.text = 'Say: Bangladesh spends $9.3 billion a year on 95 programmes. Yet half of poor families get nothing. Often they simply never find out what exists or whether they qualify.'

# ---- 6 · the boundary: dark, two columns of type, one big number ----
s = O[6]; bare(s); dark(s)
for k, (head, items) in enumerate([('AI may', ['read Bangla and Banglish', 'ask when it is unsure', 'word the checked reply']),
                                   ('AI may never', ['set an amount', 'apply a rule', 'give a verdict'])]):
    x = 0.89 + k * 4.2
    tb(s, x, 2.15, 3.8, 0.5, head, 22, LEAF if k == 0 else 'F2B8A0', True)
    tb(s, x, 2.8, 3.8, 1.8, '\n'.join(items), 16, 'FFFFFF', spacing=1.35)
connector(s, 4.75, 2.2, 4.75, 4.4, DARKLINE, 1.5)
tb(s, 9.3, 2.0, 3.2, 1.2, '14 → 0', 54, LEAF, True, PP_ALIGN.RIGHT)
tb(s, 9.3, 3.2, 3.2, 1.2, 'false "you may be eligible" verdicts, before and after this rule, in 1,160 tests', 12, IVMUTED, False, PP_ALIGN.RIGHT)
rule(s, 0.89, 4.95, 11.56, DARKLINE)
tb(s, 0.89, 5.15, 11.0, 1.2, 'Jev, our understanding layer, turns what a citizen says into facts with a confidence score. '
   'Below 0.90 it asks instead of guessing. The rules that decide have no text input at all.', 14, IVMUTED, spacing=1.2)

# ---- 9 · evidence: one large chart, one sentence ----
s = O[9]; bare(s)
retitle(s, 'Asking typed questions removed every false "eligible"', 28)
base, top, x0 = 6.0, 2.75, 1.2
for k, (lab, v, col) in enumerate([('Keyword patterns', 14, 'C9BFAA'), ('AI, reading freely', 6, 'C9BFAA'), ('AI, typed questions', 0, GREEN)]):
    cx = x0 + k * 2.3; bh = (base - top) * v / 14
    shape(s, MSO_SHAPE.RECTANGLE, cx, base - max(bh, 0.05), 1.5, max(bh, 0.05), col)
    tb(s, cx - 0.2, base - bh - 0.6, 1.9, 0.5, str(v), 28, DEEP if v else GREEN, True, C)
    tb(s, cx - 0.3, base + 0.12, 2.1, 0.5, lab, 12, DEEP, k == 2, C)
rule(s, 1.0, base, 6.9, SMOKE)
tb(s, 8.6, 2.3, 3.85, 0.3, 'FALSE "YOU MAY BE ELIGIBLE" VERDICTS', 10, GREEN, True)
tb(s, 8.6, 2.75, 3.85, 2.0, 'Same 1,160 test verdicts, same rules. Only the way the AI reads the message changed.', 17, DEEP, spacing=1.15)
tb(s, 8.6, 4.75, 3.85, 1.2, 'The same model\'s precision rose from 79% to 99% when it answered typed questions.', 13, SMOKE, spacing=1.15)
tb(s, 8.6, 5.9, 3.85, 0.6, 'Synthetic test set, labelled by one person.', 10.5, TERRA_INK)

prs.save(OUT); print('saved', OUT)
