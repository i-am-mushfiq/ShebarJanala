# v3.6 from the owner's v3.5 (Downloads copy): slides from 27 onwards grouped by topic, each group opened by a
# terracotta divider copied from the owner's slide 27 ("APPENDIX"). Slides 1-26 are untouched.
#   input : Nagorik-Shathi-APICTA-2026 v3.5 (owner).pptx   (never modified)
#   output: Nagorik-Shathi-APICTA-2026 v3.6.pptx
# Usage (from presentation/apicta): python build/patch_v36.py
import copy, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'patch_v24.py'), encoding='utf8').read().split('# =====')[0]
src = src.replace("SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v2.3.pptx', 'Nagorik-Shathi-APICTA-2026 v2.4.pptx'",
                  "SRC, OUT = 'Nagorik-Shathi-APICTA-2026 v3.5 (owner).pptx', 'Nagorik-Shathi-APICTA-2026 v3.6.pptx'")
exec(compile(src, 'patch_v24_helpers', 'exec'))

DIV = O[27]
assert 'APPENDIX' in ' '.join(sh.text_frame.text for sh in DIV.shapes if sh.has_text_frame)

def divider(word):
    s = prs.slides.add_slide(DIV.slide_layout)
    for sh in list(s.shapes): remove(sh)
    s._element.cSld.insert(0, copy.deepcopy(DIV._element.cSld.bg))
    for sh in DIV.shapes: s.shapes._spTree.append(copy.deepcopy(sh._element))
    big = max((sh for sh in s.shapes if sh.has_text_frame), key=lambda x: x.height)
    set_text(big, word)
    return s

SECTIONS = [('EVIDENCE', 'Evidence', [29, 30, 31, 32, 33]),
            ('HOW IT WORKS', 'How it works', [53, 34, 35, 36, 37, 38, 39, 40]),
            ('ARCHITECTURE', 'Architecture', [42, 41]),
            ('SECURITY', 'Security and privacy', [44, 43, 45, 51, 52]),
            ('HOSTING', 'Hosting on PayNext', [47, 48, 49, 50, 46]),
            ('FEATURES', 'Features and UX', [66, 57, 58, 59, 60, 61, 62, 63, 64, 65]),
            ('IMPACT', 'Impact and journey', [54, 55, 56]),
            ('MARKET', 'Market and next steps', [67, 68, 69]),
            ('HISTORY', 'History and risks', [70, 71, 72]),
            ('SOURCES', 'Sources', [73])]
used = sorted(n for _, _, ns in SECTIONS for n in ns)
assert used == list(range(29, 74)), 'every appendix slide 29-73 must be placed once'

# "Removed slides" divider becomes the same terracotta style
rem = divider('REMOVED')
ORDER = [O[i] for i in range(1, 29)]
divs = []
for word, name, ns in SECTIONS:
    d = divider(word); divs.append((name, d, ns))
    ORDER += [d] + [O[n] for n in ns]
ORDER += [rem] + [O[i] for i in range(75, 120)]
dropped = O[74]                                   # the old cream "Removed slides" title slide is replaced by the divider
lst = prs.slides._sldIdLst
els = [sid_of(s) for s in ORDER]
for e in els: lst.remove(e)
for e in els: lst.append(e)
_e = sid_of(dropped); lst.remove(_e); lst.append(_e)   # kept, at the very end, hidden
dropped._element.set('show', '0')

pos = {id(s._element): i for i, s in enumerate(prs.slides, 1)}
# appendix index (slide 28): two columns of section ranges
idx = O[28]
for sh in list(idx.shapes):
    if (sh.has_text_frame and 1.8 < inch(sh.top) < 6.6) or sh.shape_type == 9: remove(sh)
for k, (name, d, ns) in enumerate(divs):
    col, row = divmod(k, 5)
    x = 0.89 + col * 6.0; y = 2.0 + row * 0.82
    a, b = pos[id(d._element)], pos[id(O[ns[-1]]._element)]
    tb(idx, x, y, 4.0, 0.5, name, 18, DEEP, True, anchor=M)
    tb(idx, x + 4.0, y, 1.5, 0.5, f'{a}–{b}', 18, GREEN, True, PP_ALIGN.RIGHT, M)
    connector(idx, x, y + 0.66, x + 5.5, y + 0.66, LINE, 0.75)
set_text(sources(idx), f'Main deck: slides 1 to 26. Appendix: 27 to {pos[id(rem._element)] - 1}. '
                       f'Removed slides (not for presentation): {pos[id(rem._element)]} onwards.')

for i, sl in enumerate(prs.slides, 1):
    for sh in sl.shapes:
        if sh.has_text_frame and inch(sh.left) > 11.6 and inch(sh.top) > 6.85 and sh.text_frame.text.strip().isdigit():
            set_text(sh, str(i))
prs.save(OUT); print('saved', OUT, len(prs.slides))
for name, d, ns in divs: print(f'{pos[id(d._element)]:>4}  {name}')
print(f'{pos[id(rem._element)]:>4}  Removed slides')
