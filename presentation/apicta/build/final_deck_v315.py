"""Build the 13-slide final pitch (plus backup) as v3.15 from the v3.14 full deck.

New slides are rebuilt as native, editable shapes with front_slides_v313.py's builders;
existing slides are kept as they are. Usage: python final_deck_v315.py in.pptx out.pptx
"""
import os, sys, re
from pptx import Presentation
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import _front_helpers as H

src, out = sys.argv[1], sys.argv[2]
deck = Presentation(src)
H.prs, H.BLANK = deck, deck.slide_layouts[0]
code = open(os.path.join(HERE, 'front_slides_v313.py'), encoding='utf-8').read()
code = code[:code.index('\nfor f in (field')]
ns = {'__file__': os.path.join(HERE, 'front_slides_v313.py')}
exec(compile(code, 'front_slides_v313.py', 'exec'), ns)

n0 = len(deck.slides)
new = {}
for name in ('field', 'bangladesh', 'south_asia', 'unique', 'infra', 'world', 'asia_pacific'):
    ns[name]()
    s = deck.slides[-1]
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    new[name] = len(deck.slides)  # 1-based index
ns['end']()  # reused as the backup divider
s = deck.slides[-1]
for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
for sh in s.shapes:
    if sh.has_text_frame:
        t = sh.text_frame.text
        r = sh.text_frame.paragraphs[0].runs
        if 'END OF NEW' in t: r[0].text = 'BACKUP'; [x._r.getparent().remove(x._r) for x in r[1:]]
        elif 'v3.9 deck' in t: r[0].text = 'For questions only. Not presented.'; [x._r.getparent().remove(x._r) for x in r[1:]]
new['backup'] = len(deck.slides)

MAIN = [11, new['field'], 15, new['bangladesh'], 22, 24, new['unique'], new['infra'], 107, 118, new['world'], 32, 37]
BACKUP = [new['backup'], 12, 25, 45, new['south_asia'], new['asia_pacific'], 64, 66, 108]
order = MAIN + BACKUP

lst = deck.slides._sldIdLst
ids = list(lst)
keep = [ids[i - 1] for i in order]
for el in ids:
    if el not in keep:
        deck.part.drop_rel(el.rId); lst.remove(el)
for el in keep:
    lst.remove(el); lst.append(el)
# Pricing (owner, 8 Dec 2026): citizens pay Tk 99; the service is not free.
def set_text(slide, sid, new):
    for sh in slide.shapes:
        if sh.shape_id == sid:
            ps = sh.text_frame.paragraphs
            r = ps[0].runs
            r[0].text = new
            for x in r[1:]: x._r.getparent().remove(x._r)
            for extra in ps[1:]: extra._p.getparent().remove(extra._p)
            return
    raise KeyError(sid)
S = deck.slides
set_text(S[11], 865, 'Citizens pay Tk 99. Institutions pay too.')
set_text(S[11], 867, 'Tk 99, with no ads')
set_text(S[11], 868, 'A citizen pays Tk 99 to find out what they may be owed and what to do next.')
set_text(S[21], 3103, 'Revenue is shown as received, with no annualising and no projections. Citizens pay Tk 99; institutions pay through licences and service contracts.')
deck.save(out)
print('saved', out, len(deck.slides), 'slides; main', len(MAIN), 'backup', len(BACKUP) - 1)
