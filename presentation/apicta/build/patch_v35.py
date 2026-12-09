# v3.5 from v3.4: the main deck uses only the owner's own version-2 slides (v2.5), in the judge's running order.
# Slides built in v3.x move, unchanged, to the "Removed slides" section. Nothing is deleted.
# Usage (from presentation/apicta): python build/patch_v35.py
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'patch_v24.py'), encoding='utf8').read().split('# =====')[0]
src = src.replace("SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.3.pptx', 'Nagorik-Shathi-APICTA-2026 v2.4.pptx'",
                  "SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v3.4.pptx', 'Nagorik-Shathi-APICTA-2026 v3.5.pptx'")
exec(compile(src, 'patch_v24_helpers', 'exec'))

def alltext(s): return ' '.join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)
def find(*needles):
    hits = [s for s in prs.slides if all(n in alltext(s) for n in needles)]
    assert len(hits) >= 1, needles
    return hits[0]

MAIN = [find('Shathi', 'Tell us what happened. See which government support'),
        find('A widow does not search'),
        find('Tk 1,16,731 crore a year'),
        find('INCLUSION ERROR', '53.9%'),
        find('Rural families and women are the least connected'),
        find('Channels exist. A safe civic reasoning layer is missing.'),
        find('Others close parts of the gap'),
        find('AI where language is uncertain', 'Nature of Mostakim'),
        find('Tell it what happened. See what you may qualify for, and why.'),
        find('What happens to one message'),
        find('Four screens, from question to plan'),
        find('No false "you may be eligible" with typed understanding'),
        find('Typed questions beat free extraction'),
        find('Built for someone who has', 'THEIR REALITY'),
        find('Who owns the truth? Staff approve every programme.'),
        find('Unverified content cannot look certain'),
        find('One modular backend, a deterministic decision core'),
        find('28 features, labelled by status'),
        find('Citizens use it free. Institutions pay.'),
        find('The paying market is offices'),
        find('Trust first, then reach, then scale'),
        find("From 'This is what happened to me'")]
assert len({id(s._element) for s in MAIN}) == len(MAIN)

# v3.0-v3.4 built slides (main deck positions 3-7, 9, 11-16 of v3.4) leave the main deck
OLD = list(prs.slides)
V3_BUILT = [OLD[i - 1] for i in (3, 4, 5, 6, 7, 9, 11, 12, 13, 14, 15, 16)]
appx_div = OLD[17]                       # v3.4 slide 18, the appendix index
removed_div = find('REMOVED SLIDES')
mainset = {id(s._element) for s in MAIN}
pos = {id(s._element): i for i, s in enumerate(OLD)}
appendix = [s for s in OLD[18:pos[id(removed_div._element)]] if id(s._element) not in mainset]
removed = [s for s in OLD[pos[id(removed_div._element)] + 1:] if id(s._element) not in mainset]
ORDER = MAIN + [appx_div] + appendix + [removed_div] + V3_BUILT + removed
assert len(ORDER) == len(OLD), (len(ORDER), len(OLD))
lst = prs.slides._sldIdLst; els = [sid_of(s) for s in ORDER]
for e in els: lst.remove(e)
for e in els: lst.append(e)

# appendix index: rebuild the ranges from the slides' new positions
newpos = {id(s._element): i for i, s in enumerate(prs.slides, 1)}
s = appx_div
for sh in list(s.shapes):
    if sh.has_text_frame and 1.8 < inch(sh.top) < 6.6: remove(sh)
    elif sh.shape_type == 9: remove(sh)          # old hairlines
start, end = newpos[id(appendix[0]._element)], newpos[id(appendix[-1]._element)]
GROUPS = [('Evidence', 'EVALUATION', 'LIMITS', 'SUCCESS MEASURES'), ('How it works', 'REQUEST PATH', 'AI AND DECISION', 'UNDERSTANDING', 'EVIDENCE POLICY',
          'RULE ENGINE', 'OUTPUT SAFETY', 'SEARCH AND RANKING', 'RELIABILITY', 'ARCHITECTURE', 'TECHNOLOGY'),
          ('Security and hosting', 'PRIVACY', 'SECURITY', 'MIGRATION', 'WHERE IT WILL RUN', 'PAYNEXT', 'INTEGRITY', 'ACCOUNT'),
          ('Features and UX', 'FEATURE', 'UI/UX', 'THE JOURNEY', 'DESIGN PRINCIPLES', 'THEORY OF CHANGE', 'INTENDED CHANGE', 'CIVIC', 'MODULE', 'THE SOLUTION', 'ACCESS GAP'),
          ('Market and business', 'PRODUCT 01', 'TRACTION', 'MARKET', 'NEAR-TERM', 'NEXT STEPS'),
          ('History and risks', 'PREVIOUS', 'PRODUCT VERSIONS', 'RISKS', 'APPENDIX · REFERENCES')]
rows = []
for name, *keys in GROUPS:
    ns = [newpos[id(x._element)] for x in appendix if any(k in alltext(x)[:400] for k in keys)]
    if ns: rows.append((name, f'{min(ns)}–{max(ns)}' if min(ns) != max(ns) else str(ns[0])))
for k, (name, rng) in enumerate(rows):
    y = 2.0 + k * 0.72
    tb(s, 0.89, y, 6.0, 0.5, name, 20, DEEP, True, anchor=M)
    tb(s, 7.0, y, 2.5, 0.5, rng, 20, GREEN, True, PP_ALIGN.RIGHT, M)
    connector(s, 0.89, y + 0.62, 9.5, y + 0.62, LINE, 0.75)
set_text(sources(s), f'Main deck: slides 1 to {len(MAIN)}. Appendix: {start} to {end}. Removed slides (not for presentation): '
                     f'{newpos[id(removed_div._element)]} onwards.')
for i, sl in enumerate(prs.slides, 1):
    for sh in sl.shapes:
        if sh.has_text_frame and inch(sh.left) > 11.6 and inch(sh.top) > 6.85 and sh.text_frame.text.strip().isdigit():
            set_text(sh, str(i))
prs.save(OUT); print('saved', OUT, len(prs.slides), 'main', len(MAIN), rows)
