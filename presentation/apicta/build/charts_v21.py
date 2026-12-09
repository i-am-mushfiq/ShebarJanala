# Labelled bar charts for the v2.1 deck, drawn as SVG and rasterised by chart_shot.js (Chromium).
# Google Slides flattened the original pptx charts to pictures and lost their category labels;
# these replace those pictures with the same data (build/slides_a.js, slides_b.js, slides_c.js).
# Usage (from presentation/apicta): python build/charts_v21.py && node build/chart_shot.js
import json, os, html

OUT = 'assets/charts_v21'
os.makedirs(OUT + '/html', exist_ok=True)
DEEP, GREEN, LEAF, SAGE, MINT, SMOKE, CREAM = '#083F34', '#2E7D4F', '#5CB87E', '#8FAA79', '#DBE8D7', '#4F5D55', '#F8F6EF'

def wrap(t, n):
    words, lines, cur = t.split(), [], ''
    for w in words:
        if len(cur) + len(w) + 1 > n and cur: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return lines + [cur]

def fmt(v, f): return f.format(v)

def hbar(spec, W, H, dark):
    ink, sub, grid = ('#F8F6EF', '#C5D5CA', '#1E5A48') if dark else (DEEP, SMOKE, '#E4E8DC')
    cats, series = spec['cats'], spec['series']
    labw = spec.get('labw', 0.36) * W; top = 18; bot = (54 if spec.get('legend') else 34) + (26 if spec.get('axis') else 0)
    x0, x1 = labw + 14, W - 70
    vmax = spec['max']; n = len(cats); k = len(series)
    band = (H - top - bot) / n; bh = min(band * 0.62 / k, 46)
    s = []
    for g in range(0, int(vmax) + 1, spec.get('step', 20)):
        x = x0 + (x1 - x0) * g / vmax
        s.append(f'<line x1="{x}" y1="{top}" x2="{x}" y2="{H-bot+4}" stroke="{grid}" stroke-width="1"/>'
                 f'<text x="{x}" y="{H-bot+20}" fill="{sub}" font-size="13" text-anchor="middle">{g}</text>')
    for i, c in enumerate(cats):
        cy = top + band * (i + 0.5)
        lines = wrap(c, spec.get('wrap', 22))
        for j, ln in enumerate(lines):
            y = cy + (j - (len(lines) - 1) / 2) * 18 + 5
            s.append(f'<text x="{labw}" y="{y}" fill="{ink}" font-size="15" font-weight="600" text-anchor="end">{html.escape(ln)}</text>')
        for si, se in enumerate(series):
            v = se['values'][i]; col = (se.get('colors') or [se['color']] * n)[i]
            y = cy - k * bh / 2 + si * bh
            w = (x1 - x0) * v / vmax
            s.append(f'<rect x="{x0}" y="{y+2}" width="{max(w,0)}" height="{bh-4}" rx="5" fill="{col}"/>'
                     f'<text x="{x0+w+8}" y="{y+bh/2+5}" fill="{ink}" font-size="15" font-weight="700">{fmt(v, spec["fmt"])}</text>')
    if spec.get('axis'):
        s.append(f'<text x="{(x0+x1)/2}" y="{H-bot+44}" fill="{sub}" font-size="13" text-anchor="middle">{html.escape(spec["axis"])}</text>')
    if spec.get('legend'):
        lx = x0
        for se in series:
            s.append(f'<rect x="{lx}" y="{H-16}" width="14" height="14" rx="3" fill="{se["color"]}"/>'
                     f'<text x="{lx+20}" y="{H-4}" fill="{ink}" font-size="14" font-weight="600">{html.escape(se["name"])}</text>')
            lx += 40 + 9 * len(se['name'])
    return s

def col(spec, W, H, dark):
    ink, sub, grid = ('#F8F6EF', '#C5D5CA', '#1E5A48') if dark else (DEEP, SMOKE, '#E4E8DC')
    cats, series = spec['cats'], spec['series']
    left, top = 56, 26; bot = 96 if spec.get('legend') else 76
    x0, x1, y0, y1 = left, W - 10, top, H - bot
    vmin, vmax = spec.get('min', 0), spec['max']; n = len(cats); k = len(series)
    band = (x1 - x0) / n; bw = min(band * 0.66 / k, 90)
    Y = lambda v: y1 - (y1 - y0) * (v - vmin) / (vmax - vmin)
    s = []
    g = vmin
    while g <= vmax + 1e-9:
        s.append(f'<line x1="{x0}" y1="{Y(g)}" x2="{x1}" y2="{Y(g)}" stroke="{grid}" stroke-width="1"/>'
                 f'<text x="{x0-8}" y="{Y(g)+5}" fill="{sub}" font-size="13" text-anchor="end">{spec.get("tick","{:g}").format(g)}</text>')
        g += spec.get('step', 20)
    for i, c in enumerate(cats):
        cx = x0 + band * (i + 0.5)
        for j, ln in enumerate(wrap(c, spec.get('wrap', 14))):
            s.append(f'<text x="{cx}" y="{y1+22+j*18}" fill="{ink}" font-size="15" font-weight="600" text-anchor="middle">{html.escape(ln)}</text>')
        for si, se in enumerate(series):
            v = se['values'][i]; colr = (se.get('colors') or [se['color']] * n)[i]
            x = cx - k * bw / 2 + si * bw
            s.append(f'<rect x="{x+3}" y="{Y(v)}" width="{bw-6}" height="{max(y1-Y(v),0)}" rx="5" fill="{colr}"/>'
                     f'<text x="{x+bw/2}" y="{Y(v)-8}" fill="{ink}" font-size="15" font-weight="700" text-anchor="middle">{fmt(v, spec["fmt"])}</text>')
    if spec.get('axis'):
        s.append(f'<text transform="translate(14,{(y0+y1)/2}) rotate(-90)" fill="{sub}" font-size="13" text-anchor="middle">{html.escape(spec["axis"])}</text>')
    if spec.get('legend'):
        lx = x0
        for se in series:
            s.append(f'<rect x="{lx}" y="{H-18}" width="14" height="14" rx="3" fill="{se["color"]}"/>'
                     f'<text x="{lx+20}" y="{H-6}" fill="{ink}" font-size="14" font-weight="600">{html.escape(se["name"])}</text>')
            lx += 40 + 9 * len(se['name'])
    return s

# name: (box width in, box height in, dark, kind, spec)
CHARTS = {
    'ict_access': (7.22, 4.58, False, hbar, dict(
        cats=['Used a mobile phone', 'Household has smartphone access', 'Owns a mobile phone', 'Used the internet'],
        series=[dict(name='Share', color=GREEN, colors=[GREEN, GREEN, GREEN, '#D38862'], values=[89.6, 75.1, 65.6, 59.2])],
        max=100, fmt='{:.1f}%', axis='People aged 5+ (households for smartphone access), %, April to June 2026')),
    'digital_divide': (7.5, 4.03, False, hbar, dict(
        cats=['Urban households online', 'Rural households online', 'Men who own a smartphone', 'Women who own a smartphone'],
        series=[dict(name='Share', color=GREEN, colors=[DEEP, LEAF, DEEP, LEAF], values=[61.6, 48.2, 50.1, 40.6])],
        max=80, fmt='{:.1f}%', axis='%, BBS 2024-25')),
    'trust_ceiling': (5.56, 3.19, False, hbar, dict(
        cats=['Verified', 'Pending review', 'Unverified sample', 'Outdated', 'Disputed'],
        series=[dict(name='Ceiling', color=GREEN, colors=[DEEP, GREEN, LEAF, SAGE, '#D38862'], values=[100, 75, 65, 45, 25])],
        max=100, fmt='{:.0f}', labw=0.3, axis='Maximum confidence shown to the citizen, out of 100')),
    'evidence_policy': (5.92, 4.44, True, col, dict(
        cats=['0.5 to 0.6', '0.6 to 0.7', '0.7 to 0.8', '0.8 to 0.9', '0.9 to 1.0'],
        series=[dict(name='Observed accuracy', color=SAGE, colors=[SAGE, SAGE, SAGE, SAGE, LEAF], values=[20.0, 14.3, 25.0, 57.1, 99.4])],
        max=100, fmt='{:.1f}%', axis='Observed accuracy, %', wrap=12)),
    'evidence_policy_n': (5.92, 4.44, True, col, dict(
        cats=['0.5-0.6 n=5', '0.6-0.7 n=14', '0.7-0.8 n=4', '0.8-0.9 n=7', '0.9-1.0 n=163'],
        series=[dict(name='Observed accuracy', color=SAGE, colors=[SAGE, SAGE, SAGE, SAGE, LEAF], values=[20.0, 14.3, 25.0, 57.1, 99.4])],
        max=100, fmt='{:.1f}%', axis='Observed accuracy, %', wrap=8)),
    'retrieval': (7.11, 4.58, False, col, dict(
        cats=['Keyword overlap', 'BM25', 'Full pipeline'],
        series=[dict(name='Top-1 recall', color=SAGE, values=[56.0, 62.6, 68.8]), dict(name='Top-3 recall', color=DEEP, values=[74.0, 78.4, 86.6])],
        max=100, fmt='{:.1f}%', legend=True, axis='Recall, % of 500 synthetic queries')),
    'typed_questions': (7.78, 4.58, False, col, dict(
        cats=['Keyword patterns', 'LLM, free extraction', 'LLM, typed questions', 'Jev, typed questions'],
        series=[dict(name='Precision', color=GREEN, values=[69.3, 79.2, 99.3, 99.4]), dict(name='Recall', color=DEEP, values=[59.8, 65.5, 82.6, 91.4])],
        max=100, fmt='{:.1f}', legend=True, axis='%, 116 synthetic messages')),
    'false_eligible': (6.11, 3.89, True, col, dict(
        cats=['Keyword patterns', 'LLM, free extraction', 'LLM, typed', 'Jev, typed'],
        series=[dict(name='False "eligible" rate', color=LEAF, colors=['#D38862', '#D38862', LEAF, LEAF], values=[1.21, 0.52, 0, 0])],
        max=1.5, step=0.5, tick='{:.1f}', fmt='{:.2f}%', axis='% of 1,160 verdicts')),
    'calibration': (6.11, 4.44, False, col, dict(
        cats=['English', 'Bangla', 'Banglish'],
        series=[dict(name='Accuracy', color=DEEP, colors=[DEEP, DEEP, '#D38862'], values=[98.0, 98.6, 87.7])],
        min=50, max=100, step=10, fmt='{:.1f}%', axis='Accuracy of Jev typed answers, %')),
}

meta = {}
for name, (w, h, dark, kind, spec) in CHARTS.items():
    W, H = round(w * 96), round(h * 96)
    body = ''.join(kind(spec, W, H, dark))
    svg = f'<svg id="chart" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Montserrat, sans-serif">{body}</svg>'
    open(f'{OUT}/html/{name}.html', 'w', encoding='utf8').write(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
    meta[name] = [W, H]
json.dump(meta, open(f'{OUT}/sizes.json', 'w'), indent=1)
print('wrote', len(meta), 'charts')
