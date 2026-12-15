#!/usr/bin/env python3
"""v48: wp-sin-coord.json + cache/pdok.jsonl + cache/nominatim.jsonl -> wp-geo-filas.json (formato de wp-filas.json).
Acepta solo aciertos a nivel de casa:
- PDOK/BAG (NL): con número de casa y municipio/localidad igual a la ciudad del artículo o de la dirección -> geo 'pdok-bag'.
- Nominatim: house_number o tipo edificio (igual que v47); en listas de región (Kreis, Provinz, Komitat…) la dirección
  debe traer su propia localidad (coma) -> geo 'nominatim-address'.
Y sin atípicos frente a la mediana de su artículo (25 m… 150 km en regiones, como v47)."""
import difflib, json, os, sys, re, statistics, math, collections
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from geoq import query, place
import dupes
rows = json.load(open(D + '/wp-sin-coord.json')); pages = json.load(open(D + '/wp-filas.json'))['pages']
def load(f):
    C = {}
    if os.path.exists(f):
        for l in open(f):
            try: r = json.loads(l); C[r['q']] = r
            except Exception: pass
    return C
PD, NO = load(D + '/cache/pdok.jsonl'), load(D + '/cache/nominatim.jsonl')
HOUSE = {'house', 'building', 'apartments', 'residential', 'detached', 'terrace', 'semidetached_house', 'yes', 'commercial', 'retail', 'public', 'church', 'school', 'synagogue', 'hospital', 'office', 'shop', 'civic', 'industrial', 'dormitory', 'house_number', 'townhall', 'university', 'museum', 'hotel', 'cathedral', 'chapel', 'kindergarten'}
REGION = re.compile(r'(?i)kreis|provin|département|komitat|region|kraj|gewest|vlaanderen|wallon|gardasee|insel|ibiza|menorca|formentera|mallorca|kanton|bezirk|land|gemeente|eiland|comunidad|comarca|españa|andaluc|asturias|baleares|tarragona|valenciana|großraum|metropolitanstadt')
ALIAS = {'Den Haag': "'s-Gravenhage", 'Delfshaven': 'Rotterdam', 'Hillegersberg-Schiebroek': 'Rotterdam', 'Kralingen-Crooswijk': 'Rotterdam', 'Charlois': 'Rotterdam', 'Feijenoord': 'Rotterdam', 'Overschie': 'Rotterdam', 'Prins Alexander': 'Rotterdam', 'IJsselmonde': 'Rotterdam', 'Hoogvliet': 'Rotterdam', 'Rotterdam-Noord': 'Rotterdam', 'Rotterdam Centrum': 'Rotterdam', 'Noord': 'Rotterdam'}
_wf = json.load(open(D + '/wp-filas.json')); _wf = _wf if isinstance(_wf, list) else _wf.get('rows') or next(v for v in _wf.values() if isinstance(v, list))
_cc = collections.defaultdict(collections.Counter)
for _r in _wf:
    if _r.get('rcc') and isinstance(_r, dict): _cc[_r.get('wp')][_r['rcc']] += 1
EXPCC = {k: v.most_common(1)[0][0] for k, v in _cc.items()}
EUROPA = set('AD AL AT BA BE BG BY CH CY CZ DE DK EE ES FI FR GB GR HR HU IE IS IT LI LT LU LV MC MD ME MK MT NL NO PL PT RO RS RU SE SI SK SM TR UA VA XK'.split())
HIST = re.compile(r'(?i)\b(heute|jetzt|today|now|dnes|nyní|nyni|thans|tegenwoordig|oggi|obecnie|actualmente|aujourd.hui)\b')   # la dirección dada es la antigua; la actual va entre paréntesis
st = collections.Counter(); ok = []; _pend = set()
for r in rows:
    if HIST.search(r.get('a') or ''): st['direccion_historica'] += 1; continue
    q = query(r)
    if not q: st['sin_direccion'] += 1; continue
    g = PD.get(q) or NO.get(q)
    if g is None: st['sin_geocodificar'] += 1; _pend.add((r['wp'], r.get('a'))); continue
    if 'la' not in g: st['sin_resultado'] += 1; continue
    if g.get('cat') == 'bag':
        pl = dupes.fold(ALIAS.get(place(r['wp']), place(r['wp'])) or ''); a = dupes.fold(r.get('a') or '')
        locs = {dupes.fold(g.get('wpl') or ''), dupes.fold(g.get('gem') or '')}
        if not g.get('hn'): st['no_es_casa'] += 1; continue
        if not any(x and (x in pl or x in a or (pl and pl in x)) for x in locs): st['otra_localidad'] += 1; continue
        _qs = re.sub(r'[^a-z]', '', dupes.fold(re.split(r'\d', r.get('a') or '')[0])); _gs = re.sub(r'[^a-z]', '', dupes.fold(g.get('str') or ''))
        if not _qs or not _gs or not (_qs == _gs or difflib.SequenceMatcher(None, _qs, _gs).ratio() >= 0.85): st['otra_calle'] += 1; continue
        hn = re.search(r'\b(\d+)', re.sub(r'^\D*', '', r.get('a') or ''))
        if hn and hn.group(1) != str(g['hn']): st['otro_numero'] += 1; continue
        ok.append((r, g, 'pdok-bag')); continue
    if not (g.get('hn') or (g.get('typ') in HOUSE and g.get('cat') in ('building', 'place', 'amenity', 'shop', 'office', 'tourism', 'historic', 'craft', 'man_made', 'leisure'))): st['no_es_casa'] += 1; continue
    if REGION.search(r['wp']) and ',' not in (r.get('a') or ''): st['region_sin_localidad'] += 1; continue
    gcc = (g.get('cc') or '').upper()
    if gcc not in EUROPA or (EXPCC.get(r['wp']) and gcc != EXPCC[r['wp']]): st['otro_pais'] += 1; continue
    dn = dupes.fold(g.get('dn') or '')
    locs = [dupes.fold(x) for x in [place(r['wp']) or '', (r.get('a') or '').split(',')[-1] if ',' in (r.get('a') or '') else '']]
    locs = [re.sub(r'^\d{4,5}\s+', '', x).strip() for x in locs if x]
    if not any(len(x) >= 3 and x in dn for x in locs): st['otra_localidad_nominatim'] += 1; continue
    _par = re.search(r'\(([^)]+)\)', r['wp'])   # «Halle (Westfalen)» no es «Halle (Saale)»
    if _par and dupes.fold(_par.group(1)).split()[0] not in dn: st['otra_localidad_nominatim'] += 1; continue
    _qs = re.sub(r'[^a-z]', '', dupes.fold(re.split(r'\d', (r.get('a') or '').split(',')[0])[0]))
    _qs = re.sub(r'(strasse|str|straat|ulice|ul|via|rue|calle|carrer|gasse|weg|platz|plein|namesti|nam)$', '', _qs) or _qs
    _parts = [re.sub(r'[^a-z]', '', p) for p in dn.split(',')]
    if _qs and not any(_qs[:6] in p or difflib.SequenceMatcher(None, _qs, p[:len(_qs) + 6]).ratio() >= 0.8 for p in _parts): st['otra_calle_nominatim'] += 1; continue
    ok.append((r, g, 'nominatim-address'))
by = collections.defaultdict(list)
for r, g, k in ok: by[r['wp']].append((g['la'], g['lo']))
def dkm(a, b, c, d): return math.hypot((a - c) * 111.32, (b - d) * 111.32 * math.cos(math.radians(a)))
med = {k: (statistics.median(x[0] for x in v), statistics.median(x[1] for x in v)) for k, v in by.items() if len(v) >= 3}
out = []
for r, g, kind in ok:
    m = med.get(r['wp'])
    lim = 150 if REGION.search(r['wp']) else 25
    if m and dkm(g['la'], g['lo'], *m) > lim: st['atipico_vs_articulo'] += 1; continue
    o = dict(r); o['la'] = round(g['la'], 7); o['lo'] = round(g['lo'], 7); o['geo'] = kind
    if g.get('cc'): o['rcc'] = g['cc'].upper()
    out.append(o); st['ACEPTADA_' + kind] += 1
json.dump({'pages': pages, 'rows': out}, open(D + '/wp-geo-filas.json', 'w'), ensure_ascii=False)
_acc = {(o['wp'], o.get('a')) for o in out}
_rej = sorted({(r['wp'], r.get('a')) for r in rows} - _acc - _pend, key=str)
json.dump([list(x) for x in _rej], open(D + '/wp-geo-rechazadas.json', 'w'), ensure_ascii=False)   # (artículo, dirección) evaluadas y NO aceptadas: anular_altas48 las usa
json.dump(dict(st), open(D + '/wp-geo-aplicar-stats.json', 'w'), indent=1)
print(dict(st), 'de', len(rows))
