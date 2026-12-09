"""Build the palette picker: four deck slides redrawn as HTML with every colour as a CSS variable.

Usage: python palette_picker.py deck.pptx out.html
The role map in ROLE_FILL / ROLE_TEXT is the green deck's palette; a chosen palette can be
applied back to the .pptx with the same map (a colour's role depends on fill vs text use).
"""
import base64, html, io, json, re, sys
from PIL import Image
from pptx import Presentation
from lxml import etree

SLIDES = [2, 6, 13, 24]
NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'}
PT = lambda emu: round((emu or 0) / 12700.0, 2)

# source hex -> role, split by how the colour is used
ROLE_FILL = {'083F34': 'deep', '06291F': 'deepest', '1E5A48': 'deep2', '2E7D4F': 'accent', '5CB87E': 'bright',
             'D38862': 'hi', 'B8653F': 'histrong', 'F0B99C': 'hisoft', 'F7F4EC': 'paper', 'F8F6EF': 'paper',
             'FFFFFF': 'card', 'DBE8D7': 'tint', 'E4E8DC': 'tint2', 'DED8CC': 'line', 'C5D5CA': 'ondarkmuted',
             '4F5D55': 'muted', '3E5246': 'muted'}
ROLE_TEXT = dict(ROLE_FILL, **{'083F34': 'ink', '2E7D4F': 'accent', 'FFFFFF': 'ondark', 'F7F4EC': 'ondark', 'F8F6EF': 'ondark'})
unmapped = set()

def var(hexv, table, alpha=1.0):
    hexv = hexv.upper()
    role = table.get(hexv)
    if role is None:
        if hexv != '000000': unmapped.add(hexv)
        base = '#' + hexv
    else:
        base = f'var(--{role})'
    if alpha >= 1: return base
    return f'color-mix(in srgb, {base} {alpha * 100:.1f}%, transparent)'

def color_of(el, table):
    if el is None: return None
    s = el.find('a:srgbClr', NS)
    if s is None: return None
    a = s.find('a:alpha', NS)
    return var(s.get('val'), table, int(a.get('val')) / 100000 if a is not None else 1.0)

FONTS = {'Montserrat ExtraBold': 800, 'Montserrat SemiBold': 600, 'Montserrat Medium': 500}

def run_html(r):
    rPr = r.find('a:rPr', NS); t = r.find('a:t', NS).text or ''
    css = []
    size = 18
    if rPr is not None:
        if rPr.get('sz'): size = int(rPr.get('sz')) / 100
        weight = 700 if rPr.get('b') == '1' else 400
        lat = rPr.find('a:latin', NS)
        fam = lat.get('typeface') if lat is not None else None
        if fam in FONTS: weight = max(weight, FONTS[fam])
        css.append(f'font-weight:{weight}')
        if rPr.get('i') == '1': css.append('font-style:italic')
        if rPr.get('u') not in (None, 'none'): css.append('text-decoration:underline')
        if rPr.get('spc'): css.append(f'letter-spacing:{int(rPr.get("spc")) / 100}pt')
        c = color_of(rPr.find('a:solidFill', NS), ROLE_TEXT)
        css.append(f'color:{c or "var(--ink)"}')
    css.append(f'font-size:{size}pt')
    return f'<span style="{";".join(css)}">{html.escape(t)}</span>', size

def text_html(tx):
    out = []
    for p in tx.findall('a:p', NS):
        pPr = p.find('a:pPr', NS)
        align = {'ctr': 'center', 'r': 'right'}.get(pPr.get('algn') if pPr is not None else None, 'left')
        lh = 1.0; mt = 0; mb = 0
        if pPr is not None:
            ls = pPr.find('a:lnSpc/a:spcPct', NS)
            if ls is not None: lh = int(ls.get('val')) / 100000
            sb = pPr.find('a:spcBef/a:spcPts', NS)
            if sb is not None: mt = int(sb.get('val')) / 100
            sa = pPr.find('a:spcAft/a:spcPts', NS)
            if sa is not None: mb = int(sa.get('val')) / 100
        runs, size = [], None
        for r in p:
            tag = etree.QName(r).localname
            if tag == 'r':
                h, s = run_html(r); runs.append(h); size = max(size or 0, s)
            elif tag == 'br':
                runs.append('<br>')
        if runs and runs[-1] == '<br>': runs.append('&#8203;')
        end = p.find('a:endParaRPr', NS)
        if size is None: size = int(end.get('sz')) / 100 if end is not None and end.get('sz') else 12
        out.append(f'<div style="text-align:{align};line-height:{lh * 1.219:.3f};margin:{mt}pt 0 {mb}pt;font-size:{size}pt">'
                   f'{"".join(runs) or "&#8203;"}</div>')
    return ''.join(out)

images = {}   # class name -> css rule

def add_image(blob, box_w, box_h):
    """Register a picture once; small flat icons become masks so the palette recolours them."""
    key = f'i{len(images)}'
    im = Image.open(io.BytesIO(blob))
    photo = im.format == 'JPEG'
    max_w = int(max(box_w, 1) * 1.8)
    if not photo and max(im.size) <= 400: max_w = im.width
    if im.width > max_w: im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    if photo:
        im.convert('RGB').save(buf, 'JPEG', quality=80)
        url = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
        images[key] = f'.{key}{{background:url({url}) 0 0/100% 100% no-repeat}}'
        return key
    im = im.convert('RGBA')
    im.save(buf, 'PNG', optimize=True)
    url = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    opaque = [p[:3] for p in im.get_flattened_data() if p[3] > 200]
    avg = tuple(sum(c[i] for c in opaque) // len(opaque) for i in range(3))
    mask = f'-webkit-mask:url({url}) 0 0/100% 100% no-repeat;mask:url({url}) 0 0/100% 100% no-repeat'
    if max(im.size) <= 400:
        dist = lambda h: sum((int(h[i * 2:i * 2 + 2], 16) - avg[i]) ** 2 for i in range(3))
        src = min(ROLE_TEXT, key=dist)
        images[key] = f'.{key}{{background:var(--{ROLE_TEXT[src]});{mask}}}'
    else:   # shaded artwork (the map): keep its light and shade, take the hue from the palette
        images[key] = (f'.{key}{{background:var(--deep2);isolation:isolate;{mask}}}'
                       f'.{key}::after{{content:"";position:absolute;inset:0;background:url({url}) 0 0/100% 100% no-repeat;'
                       f'mix-blend-mode:soft-light;filter:grayscale(1)}}')
    return key

def shadow_css(spPr):
    sh = spPr.find('a:effectLst/a:outerShdw', NS)
    if sh is None: return ''
    blur = PT(int(sh.get('blurRad', '0'))); dist = PT(int(sh.get('dist', '0')))
    import math
    ang = math.radians(int(sh.get('dir', '0')) / 60000)
    c = sh.find('a:srgbClr', NS)
    alpha = c.find('a:alpha', NS) if c is not None else None
    a = int(alpha.get('val')) / 100000 if alpha is not None else 0.2
    return f'box-shadow:{dist * math.cos(ang):.1f}pt {dist * math.sin(ang):.1f}pt {blur}pt rgba(0,0,0,{a:.2f});'

def shape_html(sh):
    el = sh._element
    x, y, w, h = PT(sh.left), PT(sh.top), PT(sh.width), PT(sh.height)
    box = f'left:{x}pt;top:{y}pt;width:{w}pt;height:{h}pt'
    spPr = el.find('p:spPr', NS)
    if sh.__class__.__name__ == 'Picture':
        cl, cr, ct, cb = sh.crop_left, sh.crop_right, sh.crop_top, sh.crop_bottom
        iw, ih = w / (1 - cl - cr), h / (1 - ct - cb)
        key = add_image(sh.image.blob, iw * 4 / 3, ih * 4 / 3)
        return (f'<div class="e" style="{box};overflow:hidden"><div class="{key}" style="position:absolute;'
                f'left:{-cl * iw:.1f}pt;top:{-ct * ih:.1f}pt;width:{iw:.1f}pt;height:{ih:.1f}pt"></div></div>')
    geom = spPr.find('a:prstGeom', NS)
    prst = geom.get('prst') if geom is not None else 'rect'
    ln = spPr.find('a:ln', NS)
    line = None
    if ln is not None and ln.find('a:noFill', NS) is None:
        c = color_of(ln.find('a:solidFill', NS), ROLE_FILL)
        if c: line = (c, PT(int(ln.get('w', '12700'))))
    if prst in ('line', 'straightConnector1'):
        if not line: return ''
        return f'<div class="e" style="left:{x}pt;top:{y}pt;width:{max(w, line[1])}pt;height:{max(h, line[1])}pt;background:{line[0]}"></div>'
    fill = None
    if spPr.find('a:noFill', NS) is None: fill = color_of(spPr.find('a:solidFill', NS), ROLE_FILL)
    out = ''
    if fill or line:
        radius = ''
        if prst == 'ellipse': radius = 'border-radius:50%;'
        elif prst == 'roundRect':
            gd = geom.find('a:avLst/a:gd', NS)
            adj = int(gd.get('fmla').split()[1]) if gd is not None else 16667
            radius = f'border-radius:{min(w, h) * adj / 100000:.1f}pt;'
        border = f'border:{line[1]}pt solid {line[0]};' if line else ''
        out += f'<div class="e" style="{box};background:{fill or "transparent"};{radius}{border}{shadow_css(spPr)}"></div>'
    tx = el.find('p:txBody', NS)
    if tx is not None and ''.join(t.text or '' for t in tx.iter('{%s}t' % NS['a'])).strip():
        bp = tx.find('a:bodyPr', NS)
        ins = [PT(int(bp.get(k, d))) for k, d in (('tIns', '45720'), ('rIns', '91440'), ('bIns', '45720'), ('lIns', '91440'))]
        jc = {'ctr': 'center', 'b': 'flex-end'}.get(bp.get('anchor'), 'flex-start')
        nowrap = 'white-space:nowrap;' if bp.get('wrap') == 'none' else ''
        out += (f'<div class="e t" style="{box};padding:{ins[0]}pt {ins[1]}pt {ins[2]}pt {ins[3]}pt;justify-content:{jc};{nowrap}">'
                f'{text_html(tx)}</div>')
    return out

def slide_html(slide):
    bg = slide._element.find('.//p:bg//a:solidFill', NS)
    col = color_of(bg, ROLE_FILL) if bg is not None else 'var(--card)'
    return f'<div class="slide" style="background:{col}">' + ''.join(shape_html(s) for s in slide.shapes) + '</div>'

# name, family, paper, ink, deep, accent, bright, highlight, tint, extras
P = [
 ('Current green', 'Greens', 'F7F4EC', '083F34', '083F34', '2E7D4F', '5CB87E', 'D38862', 'DBE8D7',
  dict(card='FFFFFF', muted='4F5D55', tint2='E4E8DC', line='DED8CC', deep2='1E5A48', deepest='06291F', ondarkmuted='C5D5CA', histrong='B8653F', hisoft='F0B99C')),
 ('Sundarbans', 'Greens', 'F3F5EF', '14321F', '183A25', '3F6B1F', '8DB84A', 'D9822B', 'E0EAD0', {}),
 ('Flag Day', 'Greens', 'FAF8F4', '053B2C', '006A4E', '006A4E', '4FBF96', 'E0374A', 'D9EDE5', {}),
 ('Jute and Leaf', 'Greens', 'F4EFE2', '2E3320', '3A4028', '5F6B2A', 'A9B665', 'B9652F', 'E6E2C6', {}),
 ('Mint Clinic', 'Greens', 'FBFDFC', '0F2E2A', '0F4C45', '0E7C6B', '3FCFB0', 'F07B5A', 'DCF4EE', {}),
 ('Padma River', 'Teals', 'F2F6F6', '0B2F3A', '0B3C49', '11707F', '4FB8C4', 'E08A4B', 'D6EAEC', {}),
 ('Monsoon Teal', 'Teals', 'F5F4F0', '123438', '104246', '1B6F6A', '57B5A6', 'E4A11B', 'DAE9E4', {}),
 ('Civic Navy', 'Blues', 'F6F7F9', '0F1F3D', '12264D', '2456B3', '6E9EF0', 'E8863A', 'DFE7F7', {}),
 ('Bay of Bengal', 'Blues', 'F3F7FB', '07294A', '08365F', '0A67A8', '45B0E6', 'F2765D', 'D8EAF7', {}),
 ('Jamdani Indigo', 'Blues', 'F8F5EE', '1D2150', '232866', '4047A8', '8E95E8', 'D9663C', 'E4E4F4', {}),
 ('Cobalt and Marigold', 'Blues', 'FFFFFF', '10205C', '1A2F8A', '2541C4', '7F97FF', 'F2A900', 'E6EAFD', dict(card='F7F8FD')),
 ('Nordic Slate', 'Neutrals', 'F4F5F6', '1F2A33', '2B3A47', '3D6480', '85B0CC', 'D0764F', 'DFE6EB', {}),
 ('Graphite and Vermilion', 'Neutrals', 'F6F5F3', '1C1C1E', '232326', 'C2381B', 'FF6A45', 'D99A1E', 'EBE7E3', {}),
 ('Newsprint', 'Neutrals', 'FAF9F6', '141414', '1B1B1B', '4A4A4A', 'A8A8A8', 'C8102E', 'E9E8E4', {}),
 ('Shapla Plum', 'Purples', 'F9F5F8', '35163D', '421C4C', '7B3585', 'C486CE', 'E2884F', 'EFE0F1', {}),
 ('Jarul Violet', 'Purples', 'F7F6FC', '231B4D', '2C2160', '5B43B8', 'A48FF2', 'F0975A', 'E7E2FA', {}),
 ('Rickshaw Magenta', 'Purples', 'FFF8F6', '3B0F32', '4A1140', 'B0176A', 'F2619F', '0E9F9A', 'F9DFEA', {}),
 ('Krishnachura', 'Reds and earth', 'FBF6F1', '3F1410', '5A1A14', 'B3331F', 'F0775A', 'E3A018', 'F6E0D8', {}),
 ('Maroon and Brass', 'Reds and earth', 'F8F3EA', '3A1622', '4C1D2C', '8A2F45', 'C9A04E', 'C4622D', 'F0E2D3', {}),
 ('Terracotta Temple', 'Reds and earth', 'F7F0E8', '3B2418', '4E2C1D', 'A04B27', 'E09063', '3F7F74', 'F0DDCD', {}),
 ('Mustard Field', 'Warm', 'FBF8EC', '2F2A0E', '3B3510', '7A6400', 'E3B81C', 'C4552D', 'F4ECC4', {}),
 ('Saffron and Ink', 'Warm', 'FFF9F0', '1B1F3B', '1F2447', 'A85400', 'F59E1B', '2F8F83', 'FCE9C8', {}),
 ('Peach Dawn', 'Warm', 'FFF6F1', '3A2430', '56303F', 'B04A55', 'F29C8B', '4F7CAC', 'FBE2DA', {}),
 ('Midnight Mint', 'Dark', '0E1620', 'EAF2F4', '12383A', '5FD3B0', '3FBF9B', 'F29A6B', '1B3140',
  dict(card='172230', muted='9FB0BC', line='2A3A4B', tint2='1C2A38')),
 ('Charcoal Amber', 'Dark', '17181A', 'F4F1EA', '2B2417', 'F2B441', 'D99A2B', 'E8694A', '33302A',
  dict(card='222326', muted='B0ABA0', line='3A3A3C', tint2='2A2B2D')),
 ('Deep Ocean', 'Dark', '081A2E', 'EDF4FF', '0F3156', '6CC4F5', '3A9FD8', 'FF8A70', '16324F',
  dict(card='102742', muted='9FB6D0', line='23415F', tint2='142D48')),
 ('Forest Night', 'Dark', '0C1B15', 'EFF5EC', '14402C', '8BD98F', '57B96B', 'E99B63', '1C3629',
  dict(card='132619', muted='A3B8A8', line='294435', tint2='183024')),
 ('Aubergine Night', 'Dark', '1A1020', 'F5EEF7', '3A1F4A', 'D79BE8', 'B46FCB', 'F2A65A', '31203C',
  dict(card='25172E', muted='BBA9C2', line='432E50', tint2='2A1B34')),
]

def rgb(h): return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
def mix(a, b, t): return ''.join(f'{round(x + (y - x) * t):02X}' for x, y in zip(rgb(a), rgb(b)))
def lum(h):
    c = [v / 255 for v in rgb(h)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)

def palette(row):
    name, family, paper, ink, deep, accent, bright, hi, tint, extra = row
    dark = lum(paper) < 0.2
    d = dict(paper=paper, ink=ink, deep=deep, accent=accent, bright=bright, hi=hi, tint=tint, ondark='FFFFFF')
    d['card'] = 'FFFFFF'
    d['muted'] = mix(ink, paper, 0.28)
    d['line'] = mix(paper, ink, 0.12)
    d['tint2'] = mix(paper, tint, 0.8)
    d['deep2'] = mix(deep, bright, 0.2)
    d['deepest'] = mix(deep, '000000', 0.35)
    d['ondarkmuted'] = mix('FFFFFF', deep, 0.2)
    d['histrong'] = mix(hi, 'FFFFFF' if dark else '000000', 0.18)
    d['hisoft'] = mix(hi, 'FFFFFF', 0.4)
    d.update(extra)
    return dict(name=name, family=family, dark=dark, c=d)

def main(deck, out):
    prs = Presentation(deck)
    slides = [slide_html(prs.slides[i - 1]) for i in SLIDES]
    pals = [palette(r) for r in P]
    for p in pals:
        c = p['c']
        for fg, bg, need in (('ink', 'paper', 7), ('accent', 'paper', 4), ('ondark', 'deep', 6),
                             ('bright', 'deep', 2.8), ('muted', 'paper', 4.5)):
            r = contrast(c[fg], c[bg])
            if r < need: print(f'  low contrast: {p["name"]} {fg}/{bg} {r:.1f} < {need}')
    here = __file__.replace('\\', '/').rsplit('/', 1)[0]
    page = open(here + '/palette_picker.tpl.html', encoding='utf-8').read()
    page = (page.replace('/*IMAGES*/', ''.join(images.values()))
                .replace('<!--SLIDES-->', ''.join(f'<template data-n="{n}">{s}</template>' for n, s in zip(SLIDES, slides)))
                .replace('/*PALETTES*/[]', json.dumps(pals, separators=(',', ':'))))
    open(out, 'w', encoding='utf-8').write(page)
    print(f'{len(pals)} palettes, {len(page) // 1024} KB, unmapped colours: {sorted(unmapped) or "none"}')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
