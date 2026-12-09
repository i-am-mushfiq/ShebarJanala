"""v3.22: both films, with music, full-bleed on the two demo slides of v3.20.
Slide 16 (LIVE DEMO · ANDROID APK) gets the app launch film; slide 17 (DEMO VIDEO · USSD) gets the USSD film.
Usage: python film_slides_v322.py v3.20.pptx app.mp4 app_poster.png ussd.mp4 ussd_poster.png out.pptx
"""
import sys
from pptx import Presentation

src, app, app_p, ussd, ussd_p, out = sys.argv[1:7]
p = Presentation(src)
for idx, label, film, poster in ((15, 'LIVE DEMO', app, app_p), (16, 'DEMO VIDEO', ussd, ussd_p)):
    s = p.slides[idx]
    assert any(sh.has_text_frame and label in sh.text_frame.text for sh in s.shapes), (idx, label)
    for sh in list(s.shapes):
        if not (sh.has_text_frame and label in sh.text_frame.text):
            sh._element.getparent().remove(sh._element)
    s.shapes.add_movie(film, 0, 0, p.slide_width, p.slide_height, poster_frame_image=poster, mime_type='video/mp4')
p.save(out)
print('saved', out, len(p.slides), 'slides')
