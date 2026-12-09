"""Full deck v3.17 from v3.14: the 7 image front slides become native, editable shapes
(owner's own slides 2 and 9 kept), and every 'citizens use it free' becomes Tk 99.
Usage: python full_deck_v317.py in.pptx out.pptx
"""
import os, sys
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

lst = deck.slides._sldIdLst
old = list(lst)
# Image slides I made, in deck order: 1 field, 3 bangladesh, 4 south_asia, 5 unique, 6 infra, 7 world, 8 asia_pacific.
targets = {1: 'field', 3: 'bangladesh', 4: 'south_asia', 5: 'unique', 6: 'infra', 7: 'world', 8: 'asia_pacific'}
made = {}
for pos, name in targets.items():  # build every new slide first, so part names never collide
    ns[name]()
    s = deck.slides[-1]
    for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
    made[pos] = lst[-1]
for pos, el in made.items():
    lst.remove(el)
    img = old[pos - 1]
    img.addprevious(el)
for pos in made:
    img = old[pos - 1]
    deck.part.drop_rel(img.rId); lst.remove(img)

# Pricing (owner, 8 Dec 2026): citizens pay Tk 99.
def set_text(n, sid, new):
    for sh in deck.slides[n - 1].shapes:
        if sh.shape_id == sid:
            ps = sh.text_frame.paragraphs; r = ps[0].runs
            r[0].text = new
            for x in r[1:]: x._r.getparent().remove(x._r)
            for e in ps[1:]: e._p.getparent().remove(e._p)
            return
    raise KeyError((n, sid))
set_text(32, 865, 'Citizens pay Tk 99. Institutions pay too.')
set_text(32, 867, 'Tk 99, with no ads')
set_text(32, 868, 'A citizen pays Tk 99 to find out what they may be owed and what to do next.')
set_text(35, 1046, 'Citizens pay Tk 99. The larger market is offices.')
set_text(74, 1971, 'Tk 99')
set_text(74, 1972, 'No ads. One price for the citizen: Tk 99.')
set_text(108, 3103, 'Revenue is shown as received, with no annualising and no projections. Citizens pay Tk 99; institutions pay through licences and service contracts.')
set_text(133, 3711, 'Citizens pay Tk 99. Institutions pay more.')
set_text(139, 3813, 'Institutions pay; citizens pay Tk 99')
deck.save(out)
print('saved', out, len(deck.slides), 'slides')
