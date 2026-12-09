"""v3.20: two demo slides after the four-screen app slide (v3.19 slide 15).
Usage: python demo_slides_v320.py in.pptx out.pptx
"""
import os, sys
from pptx import Presentation
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import _front_helpers as H
p = Presentation(sys.argv[1])
H.prs, H.BLANK = p, p.slide_layouts[0]

def demo(label, note, dark):
    s = H.new_slide('deepest' if dark else 'paper')
    for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
    c = 'soft' if dark else 'muted'
    H.text(s, 40, 22, 600, 20, [H.R(label, 11, c, True)])
    H.box(s, 40, 52, 880, 450, line=c, lw=1, dash=True)
    H.text(s, 40, 255, 880, 40, [H.R(note, 14, c)], align='c', anchor='m')
    return s

demo('LIVE DEMO · ANDROID APK', 'Blank for the APK demo: screen-share or paste a screen recording here', False)
demo('DEMO VIDEO · USSD', 'Paste the USSD demo video here (Insert > Video), edge to edge', True)
lst = p.slides._sldIdLst; ids = list(lst)
apk, ussd = ids[-2], ids[-1]
lst.remove(apk); lst.remove(ussd)
anchor = ids[14]  # slide 15: four screens, from question to plan
anchor.addnext(apk); apk.addnext(ussd)
p.save(sys.argv[2]); print('saved', len(p.slides))
