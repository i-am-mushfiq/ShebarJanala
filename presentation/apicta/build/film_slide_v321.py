"""v3.21: put the 30-second launch film on the APK demo slide (v3.20 slide 16), full-bleed.

Usage: python film_slide_v321.py in.pptx film.mp4 poster.png out.pptx
The slide's dashed placeholder frame and instruction line are removed; the label stays hidden under the video.
"""
import sys
from pptx import Presentation
from pptx.util import Emu

src, film, poster, out = sys.argv[1:5]
p = Presentation(src)
s = p.slides[15]
texts = [sh.text_frame.text for sh in s.shapes if sh.has_text_frame]
assert any('LIVE DEMO' in t for t in texts), texts
for sh in list(s.shapes):
    if sh.has_text_frame and 'LIVE DEMO' in sh.text_frame.text:
        continue
    sh._element.getparent().remove(sh._element)
s.shapes.add_movie(film, 0, 0, p.slide_width, p.slide_height, poster_frame_image=poster, mime_type='video/mp4')
p.save(out)
print('saved', out, len(p.slides), 'slides')
