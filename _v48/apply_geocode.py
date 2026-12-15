#!/usr/bin/env python3
"""v47: filas de wp-sin-coord.json + geocache.jsonl -> wp-geo-filas.json (mismo formato que wp-filas.json: {'pages','rows'}), solo aciertos
a nivel de casa (house_number / tipo house|building|apartments…) y sin valores atípicos respecto a la mediana de su artículo.
Después finish_geocode.sh pasa match_wp.py con WP_IN=wp-geo-filas.json WP_SUF=geo- (dedupe con las reglas de siempre)."""
import json, os, sys, re, statistics, math, collections
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from geoq import query
rows = json.load(open(D + '/wp-sin-coord.json')); pages = json.load(open(D + '/wp-filas.json'))['pages']
C = {}
for l in open(D + '/geocache.jsonl'):
    try: r = json.loads(l); C[r['q']] = r
    except Exception: pass
HOUSE = {'house', 'building', 'apartments', 'residential', 'detached', 'terrace', 'semidetached_house', 'yes', 'commercial', 'retail', 'public', 'church', 'school', 'synagogue', 'hospital', 'office', 'shop', 'civic', 'industrial', 'dormitory', 'house_number', 'townhall', 'university', 'museum', 'hotel', 'cathedral', 'chapel', 'kindergarten'}
REGION = re.compile(r'(?i)kreis|provin|département|komitat|region|kraj|gewest|vlaanderen|wallon|gardasee|insel|ibiza|menorca|formentera|mallorca|kanton|bezirk|land|gemeente|eiland')
st = collections.Counter(); ok = []
for r in rows:
    q = query(r)
    if not q: st['sin_direccion'] += 1; continue
    g = C.get(q)
    if g is None: st['sin_geocodificar'] += 1; continue
    if 'la' not in g: st['sin_resultado'] += 1; continue
    if not (g.get('hn') or (g.get('typ') in HOUSE and g.get('cat') in ('building', 'place', 'amenity', 'shop', 'office', 'tourism', 'historic', 'craft', 'man_made', 'leisure'))): st['no_es_casa'] += 1; continue
    ok.append((r, g))
by = collections.defaultdict(list)
for r, g in ok: by[r['wp']].append((g['la'], g['lo']))
def dkm(a, b, c, d): return math.hypot((a - c) * 111.32, (b - d) * 111.32 * math.cos(math.radians(a)))
med = {k: (statistics.median(x[0] for x in v), statistics.median(x[1] for x in v)) for k, v in by.items() if len(v) >= 3}
out = []
for r, g in ok:
    m = med.get(r['wp'])
    lim = 150 if REGION.search(r['wp']) else 25
    if m and dkm(g['la'], g['lo'], *m) > lim: st['atipico_vs_articulo'] += 1; continue
    o = dict(r); o['la'] = round(g['la'], 7); o['lo'] = round(g['lo'], 7); o['geo'] = 'nominatim-address'
    if g.get('cc'): o['rcc'] = g['cc'].upper()
    out.append(o); st['ACEPTADA'] += 1
json.dump({'pages': pages, 'rows': out}, open(D + '/wp-geo-filas.json', 'w'), ensure_ascii=False)
print(dict(st), 'de', len(rows))
