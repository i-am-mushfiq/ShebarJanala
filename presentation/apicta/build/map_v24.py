# Bangladesh site map for v2.4 (slide "Dhaka DC, Jashore DR"): Natural Earth 1:10m country outlines
# (public domain, via world-atlas@2.0.2 countries-10m.json in assets/map) drawn as SVG, rasterised by chart_shot.js.
# Pins are drawn here; their labels are native text in patch_v24.py, placed from assets/map/pins.json.
# Usage (from presentation/apicta): python build/map_v24.py && node build/chart_shot.js assets/map
import json, math, os
OUT = 'assets/map'; os.makedirs(OUT + '/html', exist_ok=True)
topo = json.load(open(OUT + '/countries-10m.json'))
sc, tr = topo['transform']['scale'], topo['transform']['translate']
arcs = []
for a in topo['arcs']:
    x = y = 0; pts = []
    for dx, dy in a:
        x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    arcs.append(pts)
def ring(idx):
    pts = []
    for i in idx:
        seg = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts += seg[1:] if pts else seg
    return pts
def polys(g):
    if g['type'] == 'Polygon': return [g['arcs']]
    if g['type'] == 'MultiPolygon': return g['arcs']
    return []

LON0, LON1, LAT0, LAT1 = 87.75, 92.85, 20.55, 26.75
COS = math.cos(math.radians(23.7))
W_IN, H_IN = 4.0, 4.85                      # box on the slide, inches
PX = 96
W, H = W_IN * PX, H_IN * PX
k = min(W / ((LON1 - LON0) * COS), H / (LAT1 - LAT0))
ox = (W - (LON1 - LON0) * COS * k) / 2; oy = (H - (LAT1 - LAT0) * k) / 2
P = lambda lon, lat: (ox + (lon - LON0) * COS * k, oy + (LAT1 - lat) * k)

def path(g):
    d = []
    for poly in polys(g):
        for r in poly:
            pts = [P(*p) for p in ring(r)]
            d.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z')
    return ''.join(d)

geoms = {g.get('properties', {}).get('name'): g for g in topo['objects']['countries']['geometries']}
svg = [f'<rect width="{W}" height="{H}" fill="#E7EFEA"/>']   # sea
for n in ('India', 'Myanmar', 'Bhutan', 'Nepal', 'China'):
    if n in geoms: svg.append(f'<path d="{path(geoms[n])}" fill="#EFEBE1" stroke="#D9D2C2" stroke-width="0.8"/>')
svg.append(f'<path d="{path(geoms["Bangladesh"])}" fill="#DBE8D7" stroke="#2E7D4F" stroke-width="1.6" stroke-linejoin="round"/>')
def lab(lon, lat, t, size=11, col='#8A8F86', italic=False, anchor='middle'):
    x, y = P(lon, lat)
    svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{col}" font-weight="600" letter-spacing="2" text-anchor="{anchor}"'
               + (' font-style="italic" letter-spacing="0.5"' if italic else '') + f'>{t}</text>')
lab(87.85, 22.15, 'INDIA', anchor='start'); lab(91.95, 26.2, 'INDIA'); lab(89.6, 21.05, 'Bay of Bengal', 11, '#7FA493', True)

SITES = {'dc': ('Dhaka', 90.4125, 23.8103), 'dr': ('Jashore', 89.2081, 23.1664)}
(ax, ay), (bx, by) = P(*SITES['dc'][1:]), P(*SITES['dr'][1:])
mx, my = (ax + bx) / 2, (ay + by) / 2 - 38
svg.append(f'<path d="M{ax:.1f},{ay:.1f} Q{mx:.1f},{my:.1f} {bx:.1f},{by:.1f}" fill="none" stroke="#083F34" stroke-width="2.2" stroke-dasharray="6 5" stroke-linecap="round"/>')
pins = {}
for key, (name, lon, lat) in SITES.items():
    x, y = P(lon, lat); col = '#083F34' if key == 'dc' else '#2E7D4F'
    svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="15" fill="{col}" fill-opacity="0.16"/>'
               f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="{col}" stroke="#FFFFFF" stroke-width="2.5"/>')
    pins[key] = [x / PX, y / PX]
pins['arc_mid'] = [mx / PX, (my + 19) / PX]
# great-circle distance, for the label
R = 6371.0; p1, p2 = math.radians(23.8103), math.radians(23.1664); dl = math.radians(90.4125 - 89.2081)
km = R * math.acos(math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(dl))
pins['km'] = round(km); pins['box'] = [W_IN, H_IN]
body = ''.join(svg)
open(OUT + '/html/bd_sites.html', 'w', encoding='utf8').write(
    f'<html><body style="margin:0;background:transparent"><svg id="chart" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
    f'viewBox="0 0 {W} {H}" font-family="Montserrat, sans-serif">{body}</svg></body></html>')
json.dump(pins, open(OUT + '/pins.json', 'w'), indent=1)
print('map written; Dhaka-Jashore', round(km), 'km')
