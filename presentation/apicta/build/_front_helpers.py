"""Front slides for v3.12: seven bespoke slides plus the end marker, in the green deck style.

Usage: python front_slides_v312.py out.pptx
Coordinates are points on the 960 x 540 pt slide. Every slide is built from its own content:
photo collage, access-chain coverage, positioning chart, proof list, security rings, two maps.
"""
import math, os, sys
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE
from pptx.oxml.ns import qn
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'assets')
C = dict(paper='F7F4EC', ink='083F34', deep='083F34', deep2='1E5A48', deepest='06291F', accent='2E7D4F', bright='5CB87E',
         hi='D38862', tint='DBE8D7', tint2='E4E8DC', line='DED8CC', muted='4F5D55', soft='C5D5CA', card='FFFFFF',
         red='C8483A', gray='8E968B', grayfill='AEB4AA', green='4CAB72', black='000000', white='FFFFFF')
FONT = 'Montserrat'

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
BLANK = prs.slide_layouts[6]


def col(c): return RGBColor.from_string(C.get(c, c))


def new_slide(bg='paper'):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = col(bg)
    return s


def _alpha(shape, a):
    sf = shape.fill._xPr.find(qn('a:solidFill'))
    clr = sf[0]
    el = etree.SubElement(clr, qn('a:alpha'))
    el.set('val', str(int(a * 100000)))


def box(s, x, y, w, h, fill=None, line=None, lw=0.75, dash=False, kind='rect', r=None, alpha=None):
    shp = {'rect': MSO_SHAPE.RECTANGLE, 'round': MSO_SHAPE.ROUNDED_RECTANGLE, 'oval': MSO_SHAPE.OVAL,
           'pent': MSO_SHAPE.PENTAGON, 'chev': MSO_SHAPE.CHEVRON}[kind]
    sh = s.shapes.add_shape(shp, Pt(x), Pt(y), Pt(w), Pt(h))
    sh.shadow.inherit = False
    if fill:
        sh.fill.solid(); sh.fill.fore_color.rgb = col(fill)
        if alpha is not None: _alpha(sh, alpha)
    else:
        sh.fill.background()
    if line:
        sh.line.color.rgb = col(line); sh.line.width = Pt(lw)
        if dash: sh.line.dash_style = MSO_LINE.DASH
    else:
        sh.line.fill.background()
    if kind == 'round':
        sh.adjustments[0] = min(0.5, (r or 6) / min(w, h))
    if kind in ('pent', 'chev'):
        sh.adjustments[0] = 0.28
    return sh


def line(s, x1, y1, x2, y2, color='line', w=0.75, dash=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x1), Pt(y1), Pt(x2), Pt(y2))
    c.line.color.rgb = col(color); c.line.width = Pt(w)
    if dash: c.line.dash_style = MSO_LINE.DASH
    return c


def R(t, size=11, color='ink', bold=False, spc=None, italic=False):
    return dict(t=t, size=size, color=color, bold=bold, spc=spc, italic=italic)


def _fill_tf(tf, paras, align, anchor, lh, gap):
    tf.word_wrap = True
    for side in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'): setattr(tf, side, 0)
    tf.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]
        if lh: p.line_spacing = lh
        if i and gap: p.space_before = Pt(gap)
        for rd in (runs if isinstance(runs, list) else [runs]):
            r = p.add_run(); r.text = rd['t']
            f = r.font; f.name = FONT; f.size = Pt(rd['size']); f.bold = rd['bold']; f.italic = rd['italic']
            f.color.rgb = col(rd['color'])
            if rd['spc']: r._r.get_or_add_rPr().set('spc', str(int(rd['spc'] * 100)))


def text(s, x, y, w, h, paras, align='l', anchor='t', lh=None, gap=0):
    tb = s.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    _fill_tf(tb.text_frame, paras, align, anchor, lh, gap)
    return tb


def shape_text(sh, paras, align='c', anchor='m', lh=None, gap=0, pad=4):
    _fill_tf(sh.text_frame, paras, align, anchor, lh, gap)
    for side in ('margin_left', 'margin_right'): setattr(sh.text_frame, side, Pt(pad))


def icon(s, name, color, x, y, size):
    p = os.path.join(ASSETS, 'icons_green', f'{name}_{color}.png')
    s.shapes.add_picture(p, Pt(x), Pt(y), Pt(size), Pt(size))


def head(s, eyebrow, title, ic=None, dark=False):
    text(s, 64, 52, 700, 16, [R(eyebrow, 10.5, 'bright' if dark else 'accent', True, 2)])
    text(s, 64, 72, 760, 40, [R(title, 26, 'white' if dark else 'ink', True)], lh=1.0)
    if ic:
        box(s, 858, 52, 38, 38, fill='bright' if dark else 'deep')
        icon(s, ic, 'FFFFFF', 866, 60, 22)


def foot(s, t, dark=False, y=500):
    text(s, 64, y, 832, 28, [R(t, 7.5, 'soft' if dark else 'muted')], lh=1.15)


