# v47: candidatos (osm-nuevos.json + wd-nuevos.json) -> data/osm-added-20261205.json (mismo formato que las otras listas añadidas)
import json, re, os, sys, collections, time
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
sys.argv = [sys.argv[0]]; exec(open(D + '/match_osm.py').read().split("stats = collections.Counter()")[0].split("items = [s for")[0])
def date(v):
    v = (v or '').strip()
    return v if re.fullmatch(r'\d{4}(-\d{2}(-\d{2})?)?', v) else None
def lines(t): return '|'.join(x.strip() for x in re.split(r'[\r\n|]+', t) if x.strip())
def clean_name(t):
    n = t.get('memorial:name') or t.get('name') or t.get('person:name') or ''
    n = re.sub(r'^(stolperstein|stolpersteine|pietra d.inciampo|struikelsteen|pierre d.achoppement|stolpersten|pedra de tropeço|piedra de tropiezo)\s*(für|fur|for|voor|pour|per|til|för|de|do|dla)?[: ]+', '', n.strip(), flags=re.I)
    return n.strip()
recs = []
for x in json.load(open(D + '/osm-nuevos.json')):
    el, cc = x['el'], x['cc']; t = el['tags']
    r = {'id': 'n%d' % el['id'], 'la': el['lat'], 'lo': el['lon'], 'src': 'osm', 'n': clean_name(t)}
    insc = lines(t.get('inscription') or t.get('memorial:text') or '')
    if insc: r['i'] = insc
    street = ' '.join(v for v in (t.get('addr:street'), t.get('addr:housenumber')) if v)
    city = (t.get('addr:city') or t.get('addr:place') or '').strip()
    if street: r['a'] = street + ((', ' + city) if city else '')
    elif t.get('memorial:addr'): r['a'] = t['memorial:addr'].strip()
    if city: r['c'] = city
    b, d = date(t.get('person:date_of_birth') or t.get('birth')), date(t.get('person:date_of_death') or t.get('death'))
    if b: r['b'] = b
    if d: r['d'] = d
    ld = date(t.get('start_date'))
    if ld: r['laid'] = ld
    q = t.get('subject:wikidata')
    if q and re.fullmatch(r'Q\d+', q): r['wd'] = q
    w = t.get('website') or t.get('contact:website')
    if w and w.startswith('http'): r['w'] = [w]
    r['cc'] = cc
    recs.append(r)
nosm = len(recs)
import math
def dm(a,b,c,d): return math.hypot((a-c)*111320,(b-d)*111320*math.cos(math.radians(a)))
def tk(s): return set(t for t in norm(s) if len(t) > 1)
cross = 0
for x in json.load(open(D + '/wd-nuevos.json')):
    if x['cc'] == 'XX':
        if 47.2 <= x['la'] <= 55.1 and 5.8 <= x['lo'] <= 15.1: x['cc'] = 'DE'
        else: continue
    if any(dm(x['la'], x['lo'], r['la'], r['lo']) <= 30 and (tk(x['n']) & (tk(r['n']) | tk(r.get('i', '')))) for r in recs[:nosm]): cross += 1; continue
    r = {'id': x['q'], 'la': x['la'], 'lo': x['lo'], 'src': 'wd', 'wd': x['q'], 'n': x['n']}
    if x['i']: r['i'] = x['i']
    r['cc'] = x['cc']; recs.append(r)
print('wd duplicados con OSM nuevo:', cross)
bycc = collections.Counter((r['src'], r['cc']) for r in recs)
meta = {'snapshot_osm': 'Geofabrik europe/*-latest 2026-12-04 (ODbL)', 'snapshot_wikidata': time.strftime('%Y-%m-%d'), 'records': len(recs),
        'by_source': dict(collections.Counter(r['src'] for r in recs)), 'countries': {f'{s}:{c}': n for (s, c), n in sorted(bycc.items())},
        'method': 'OSM memorial=stolperstein / memorial:type=stolperstein (nodos, ODbL) de los extractos Geofabrik por país; solo las placas que NO estaban ya (por id OSM, ítem Wikidata, nombre+30 m o nombre+dirección), sin las excluidas antes por calidad (v20) y con el mismo criterio de nombre respaldado por la inscripción (>=50 %); y Wikidata P31 Q26703203 (CC0) con P625 propio, mismos filtros. Solo se copian etiquetas presentes en la fuente; no se geocodificó.'}
json.dump({'meta': meta, 'stones': recs}, open(ROOT + '/data/osm-added-20261205.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(recs), meta['by_source'], meta['countries'])
