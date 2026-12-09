"""Preview renderer: rebuild each slide of a .pptx as positioned HTML (960x540 pt artboard).

This replaces LibreOffice for visual QA. It reads the deck with python-pptx and draws
rectangles, lines, custom shapes, pictures (with crops), text (fonts, sizes, weights,
spacing, bullets) and tables. Charts are drawn approximately from their data.
Usage: python render_html.py deck.pptx out_dir
"""
import base64, html, json, os, re, sys
from pptx import Presentation
from pptx.util import Emu
from lxml import etree

NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main', 'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart', 'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
PT = lambda emu: (emu or 0) / 12700.0

THEME = {'tx1': '202A2F', 'bg1': 'F5F2EC', 'tx2': '344249', 'bg2': 'E8E5DC', 'accent1': '87602F', 'accent2': 'D1AB73'}

def color_of(el):
    if el is None: return None
    s = el.find('a:srgbClr', NS)
    if s is not None:
        alpha = s.find('a:alpha', NS)
        return '#' + s.get('val'), (int(alpha.get('val')) / 100000 if alpha is not None else 1)
    s = el.find('a:schemeClr', NS)
    if s is not None: return '#' + THEME.get(s.get('val'), '000000'), 1
    return None

def fill_css(spPr):
    if spPr is None: return 'transparent'
    if spPr.find('a:noFill', NS) is not None: return 'transparent'
    sf = spPr.find('a:solidFill', NS)
    c = color_of(sf)
    if not c: return 'transparent'
    col, a = c
    if a < 1:
        r, g, b = int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16)
        return f'rgba({r},{g},{b},{a})'
    return col

def line_css(spPr):
    if spPr is None: return None
    ln = spPr.find('a:ln', NS)
    if ln is None or ln.find('a:noFill', NS) is not None: return None
    c = color_of(ln.find('a:solidFill', NS))
    if not c: return None
    w = PT(int(ln.get('w', '12700')))
    dash = ln.find('a:prstDash', NS)
    style = 'solid' if dash is None or dash.get('val') == 'solid' else ('dotted' if 'Dot' in dash.get('val') else 'dashed')
    head = ln.find('a:headEnd', NS); tail = ln.find('a:tailEnd', NS)
    return {'color': c[0], 'w': w, 'style': style, 'head': head is not None and head.get('type') not in (None, 'none'), 'tail': tail is not None and tail.get('type') not in (None, 'none')}

FONT_MAP = {'Montserrat ExtraBold': ('Montserrat', 800), 'Montserrat SemiBold': ('Montserrat', 600), 'Montserrat Medium': ('Montserrat', 500)}

def run_css(rPr, defaults):
    st = dict(defaults)
    if rPr is not None:
        if rPr.get('sz'): st['size'] = int(rPr.get('sz')) / 100
        if rPr.get('b') == '1': st['weight'] = max(st.get('weight', 400), 700)
        if rPr.get('b') == '0': st['weight'] = 400
        if rPr.get('i') == '1': st['italic'] = True
        if rPr.get('spc'): st['spc'] = int(rPr.get('spc')) / 100
        c = color_of(rPr.find('a:solidFill', NS))
        if c: st['color'] = c[0]
        lat = rPr.find('a:latin', NS)
        if lat is not None and lat.get('typeface'):
            tf = lat.get('typeface')
            if tf in FONT_MAP:
                st['family'], w = FONT_MAP[tf]; st['weight'] = max(st.get('weight', 400), w)
            elif tf.startswith('+'): st['family'] = 'Montserrat'
            else: st['family'] = tf
    fam = st.get('family', 'Montserrat')
    return (f"font-family:'{fam}','Nirmala UI',sans-serif;font-size:{st.get('size', 18)}pt;font-weight:{st.get('weight', 400)};"
            f"color:{st.get('color', '#000')};{'font-style:italic;' if st.get('italic') else ''}letter-spacing:{st.get('spc', 0)}pt;")

def txbody_html(txBody, default_color='#202A2F'):
    out = []
    bodyPr = txBody.find('a:bodyPr', NS)
    for p in txBody.findall('a:p', NS):
        pPr = p.find('a:pPr', NS)
        align = {'ctr': 'center', 'r': 'right', 'just': 'justify'}.get(pPr.get('algn') if pPr is not None else None, 'left')
        lh = 1.0; mt = 0; bullet = False; indent = 0
        if pPr is not None:
            ls = pPr.find('a:lnSpc/a:spcPct', NS)
            if ls is not None: lh = int(ls.get('val')) / 100000
            sb = pPr.find('a:spcBef/a:spcPts', NS)
            if sb is not None: mt = int(sb.get('val')) / 100
            if pPr.find('a:buChar', NS) is not None: bullet = True; indent = PT(int(pPr.get('marL', '0')))
        runs = []
        first_size = None
        for r in p:
            tag = etree.QName(r).localname
            if tag == 'r':
                rPr = r.find('a:rPr', NS); t = r.find('a:t', NS).text or ''
                css = run_css(rPr, {'color': default_color})
                m = re.search(r'font-size:([\d.]+)pt', css); first_size = first_size or float(m.group(1))
                runs.append(f'<span style="{css}">{html.escape(t)}</span>')
            elif tag == 'br':
                runs.append('<br/>')
        endp = p.find('a:endParaRPr', NS)
        if first_size is None and endp is not None and endp.get('sz'): first_size = int(endp.get('sz')) / 100
        size = first_size or 12
        bl = '<span style="display:inline-block;width:1.0em;margin-left:-1.0em">•</span>' if bullet else ''
        pad = f'padding-left:{max(indent, 12)}pt;' if bullet else ''
        content = ''.join(runs) or '&#8203;'
        out.append(f'<div style="text-align:{align};line-height:{lh * 1.219:.3f};margin-top:{mt}pt;font-size:{size}pt;{pad}">{bl}{content}</div>')
    return ''.join(out)

def render_chart(chart, w, h, dark):
    """Approximate SVG of a bar chart (clustered or single series), with value labels."""
    try:
        plot = chart.plots[0]
        cats = [str(c) for c in plot.categories]
        series = [(s.name, list(s.values)) for s in plot.series]
    except Exception as e:
        return f'<div class="chartfail">chart: {html.escape(str(e))}</div>'
    horiz = 'barDir val="bar"' in etree.tostring(chart._chartSpace).decode()
    cols = ['#87602F', '#202A2F', '#A9B9BA'] if not dark else ['#D1AB73', '#A9B9BA', '#536069']
    xml = etree.tostring(chart._chartSpace).decode()
    m = re.findall(r'<c:ser>.*?</c:ser>', xml, re.S)
    for i, sx in enumerate(m[:3]):
        cc = re.search(r'<c:spPr><a:solidFill><a:srgbClr val="([0-9A-F]{6})"', sx)
        if cc: cols[i] = '#' + cc.group(1)
    vmax = max([v for _, vs in series for v in vs if v is not None] + [1]) * 1.15
    lab = '#C9CCCB' if dark else '#536069'; txt = '#F5F2EC' if dark else '#202A2F'
    parts = [f'<svg width="{w}pt" height="{h}pt" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" style="overflow:visible">']
    ns = len(series); nc = len(cats)
    if not horiz:
        x0, y0, pw, ph = 36, 10, w - 46, h - 48
        gw = pw / nc; bw = gw * 0.62 / ns
        for ci, c in enumerate(cats):
            for si, (_, vs) in enumerate(series):
                v = vs[ci] or 0; bh = ph * v / vmax; x = x0 + ci * gw + gw * 0.19 + si * bw
                parts.append(f'<rect x="{x:.1f}" y="{y0 + ph - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{cols[si % 3]}"/>')
                parts.append(f'<text x="{x + bw / 2:.1f}" y="{y0 + ph - bh - 3:.1f}" font-size="9" font-family="Montserrat" font-weight="700" fill="{txt}" text-anchor="middle">{v:g}</text>')
            parts.append(f'<text x="{x0 + ci * gw + gw / 2:.1f}" y="{y0 + ph + 14:.1f}" font-size="9" font-family="Montserrat" fill="{lab}" text-anchor="middle">{html.escape(c[:28])}</text>')
        parts.append(f'<line x1="{x0}" y1="{y0 + ph}" x2="{x0 + pw}" y2="{y0 + ph}" stroke="{lab}" stroke-width="0.8"/>')
    else:
        x0, y0, pw, ph = min(170, w * 0.4), 6, w - min(170, w * 0.4) - 40, h - 36
        gh = ph / nc; bh = gh * 0.62 / ns
        for ci, c in enumerate(cats):
            for si, (_, vs) in enumerate(series):
                v = vs[ci] or 0; bw = pw * v / vmax; y = y0 + ci * gh + gh * 0.19 + si * bh
                parts.append(f'<rect x="{x0:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{cols[si % 3]}"/>')
                parts.append(f'<text x="{x0 + bw + 4:.1f}" y="{y + bh / 2 + 3:.1f}" font-size="9" font-family="Montserrat" font-weight="700" fill="{txt}">{v:g}</text>')
            parts.append(f'<text x="{x0 - 6:.1f}" y="{y0 + ci * gh + gh / 2 + 3:.1f}" font-size="9" font-family="Montserrat" fill="{lab}" text-anchor="end">{html.escape(c[:34])}</text>')
    parts.append('</svg>')
    return ''.join(parts)

def picture_html(shape, x, y, w, h, media_dir, idx):
    blob = shape.image.blob; ext = shape.image.ext
    name = f'img_{idx}.{ext}'; open(os.path.join(media_dir, name), 'wb').write(blob)
    cl, cr, ct, cb = shape.crop_left, shape.crop_right, shape.crop_top, shape.crop_bottom
    vw = 1 - cl - cr; vh = 1 - ct - cb
    iw = w / vw if vw > 0 else w; ih = h / vh if vh > 0 else h
    return (f'<div class="el pic" style="left:{x}pt;top:{y}pt;width:{w}pt;height:{h}pt;overflow:hidden">'
            f'<img src="media/{name}" style="position:absolute;left:{-cl * iw}pt;top:{-ct * ih}pt;width:{iw}pt;height:{ih}pt"/></div>')

def custgeom_svg(sp, x, y, w, h, fill):
    path = sp.find('.//a:custGeom/a:pathLst/a:path', NS)
    if path is None: return ''
    pw = int(path.get('w', '1')) or 1; phh = int(path.get('h', '1')) or 1
    sx = w / PT(pw); sy = h / PT(phh)
    d = []
    for cmd in path:
        t = etree.QName(cmd).localname; pts = [(PT(int(pt.get('x'))) * sx, PT(int(pt.get('y'))) * sy) for pt in cmd.findall('a:pt', NS)]
        if t == 'moveTo': d.append(f'M{pts[0][0]:.1f},{pts[0][1]:.1f}')
        elif t == 'lnTo': d.append(f'L{pts[0][0]:.1f},{pts[0][1]:.1f}')
        elif t == 'cubicBezTo': d.append('C' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts))
        elif t == 'close': d.append('Z')
    return f'<svg class="el" style="left:{x}pt;top:{y}pt;overflow:visible" width="{w}pt" height="{h}pt" viewBox="0 0 {w} {h}"><path d="{" ".join(d)}" fill="{fill}"/></svg>'

def table_html(shape, x, y, w):
    tbl = shape.table; rows = []
    colw = [PT(c.width) for c in tbl.columns]
    for r in tbl.rows:
        cells = []
        for ci, cell in enumerate(r.cells):
            tc = cell._tc; tcPr = tc.find('a:tcPr', NS)
            bg = fill_css(tcPr) if tcPr is not None else 'transparent'
            borders = []
            for side, tagn in (('left', 'lnL'), ('right', 'lnR'), ('top', 'lnT'), ('bottom', 'lnB')):
                ln = tcPr.find(f'a:{tagn}', NS) if tcPr is not None else None
                if ln is not None and ln.find('a:noFill', NS) is None:
                    c = color_of(ln.find('a:solidFill', NS))
                    if c: borders.append(f'border-{side}:{PT(int(ln.get("w", "12700"))):.2f}pt solid {c[0]};')
            mar = [PT(int(tcPr.get(k, '91440'))) if tcPr is not None else 7.2 for k in ('marL', 'marR', 'marT', 'marB')]
            va = {'ctr': 'middle', 'b': 'bottom'}.get(tcPr.get('anchor') if tcPr is not None else None, 'top')
            cells.append(f'<td style="width:{colw[ci]}pt;background:{bg};{"".join(borders)}padding:{mar[2]}pt {mar[1]}pt {mar[3]}pt {mar[0]}pt;vertical-align:{va};height:{PT(r.height)}pt">{txbody_html(tc.find("a:txBody", NS))}</td>')
        rows.append('<tr>' + ''.join(cells) + '</tr>')
    return f'<table class="el tbl" data-frame-h="{PT(shape.height)}" style="left:{x}pt;top:{y}pt;width:{w}pt">{"".join(rows)}</table>'

def slide_html(slide, n, media_dir, counter):
    bg = '#FFFFFF'
    bgel = slide._element.find('.//p:bg//a:solidFill', NS)
    if bgel is not None and color_of(bgel): bg = color_of(bgel)[0]
    dark = bg.upper() == '#202A2F'
    els = []
    for sh in slide.shapes:
        x, y, w, h = PT(sh.left), PT(sh.top), PT(sh.width), PT(sh.height)
        name = sh.name or ''
        if sh.shape_type == 13 or sh.__class__.__name__ == 'Picture':
            counter[0] += 1; els.append(picture_html(sh, x, y, w, h, media_dir, f'{n}_{counter[0]}')); continue
        if getattr(sh, 'has_table', False) and sh.has_table:
            els.append(table_html(sh, x, y, w)); continue
        if getattr(sh, 'has_chart', False) and sh.has_chart:
            els.append(f'<div class="el chart" style="left:{x}pt;top:{y}pt;width:{w}pt;height:{h}pt">{render_chart(sh.chart, w, h, dark)}</div>'); continue
        sp = sh._element; spPr = sp.find('p:spPr', NS)
        geom = sp.find('.//a:prstGeom', NS)
        prst = geom.get('prst') if geom is not None else None
        if sp.find('.//a:custGeom', NS) is not None:
            els.append(custgeom_svg(sp, x, y, w, h, fill_css(spPr))); continue
        if prst == 'line':
            ln = line_css(spPr) or {'color': '#536069', 'w': 1, 'style': 'solid', 'head': False, 'tail': False}
            xfrm = spPr.find('a:xfrm', NS); fh = xfrm.get('flipH') == '1'; fv = xfrm.get('flipV') == '1'
            x1, x2 = (x + w, x) if fh else (x, x + w); y1, y2 = (y + h, y) if fv else (y, y + h)
            dash = {'dashed': '4,3', 'dotted': '1,2'}.get(ln['style'], '')
            mk = f'marker-end="url(#ah{n})"' if ln['tail'] else ''
            mks = f'marker-start="url(#ah{n})"' if ln['head'] else ''
            els.append(f'<svg class="el" style="left:0;top:0;overflow:visible" width="960pt" height="540pt" viewBox="0 0 960 540"><defs><marker id="ah{n}" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto-start-reverse"><path d="M0,0 L6,3 L0,6 z" fill="{ln["color"]}"/></marker></defs><line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ln["color"]}" stroke-width="{ln["w"]}" stroke-dasharray="{dash}" {mk} {mks}/></svg>')
            continue
        fill = fill_css(spPr); ln = line_css(spPr)
        border = f'border:{ln["w"]}pt {ln["style"]} {ln["color"]};box-sizing:border-box;' if ln else ''
        txb = sp.find('p:txBody', NS)
        has_text = txb is not None and ''.join(t.text or '' for t in txb.iter('{%s}t' % NS['a'])).strip() != ''
        if fill != 'transparent' or ln:
            els.append(f'<div class="el shape" data-name="{html.escape(name)}" style="left:{x}pt;top:{y}pt;width:{w}pt;height:{h}pt;background:{fill};{border}"></div>')
        if has_text:
            bodyPr = txb.find('a:bodyPr', NS)
            anchor = bodyPr.get('anchor', 't') if bodyPr is not None else 't'
            ins = [PT(int(bodyPr.get(k, d))) if bodyPr is not None else PT(int(d)) for k, d in (('lIns', '91440'), ('tIns', '45720'), ('rIns', '91440'), ('bIns', '45720'))]
            jc = {'t': 'flex-start', 'ctr': 'center', 'b': 'flex-end'}.get(anchor, 'flex-start')
            dc = '#F5F2EC' if dark else '#202A2F'
            els.append(f'<div class="el tb" data-name="{html.escape(name)}" style="left:{x}pt;top:{y}pt;width:{w}pt;height:{h}pt;padding:{ins[1]}pt {ins[2]}pt {ins[3]}pt {ins[0]}pt;justify-content:{jc}"><div class="inner">{txbody_html(txb, dc)}</div></div>')
    return f'<section id="s{n}" data-n="{n}" style="background:{bg}">' + ''.join(els) + '</section>'

def main(deck, out_dir):
    os.makedirs(os.path.join(out_dir, 'media'), exist_ok=True)
    prs = Presentation(deck)
    counter = [0]
    css = ("body{margin:0;background:#888} section{position:relative;width:960pt;height:540pt;overflow:hidden;margin:0 0 20pt 0}"
           ".el{position:absolute;box-sizing:border-box} .tb{display:flex;flex-direction:column} .inner{width:100%}"
           "table.tbl{border-collapse:collapse;table-layout:fixed} td{box-sizing:border-box;overflow:hidden}")
    for i, slide in enumerate(prs.slides, start=1):
        doc = f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{slide_html(slide, i, os.path.join(out_dir, "media"), counter)}</body></html>'
        open(os.path.join(out_dir, f'slide-{i:02d}.html'), 'w', encoding='utf-8').write(doc)
    print(f'rendered {len(prs.slides)} slides to {out_dir}')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
