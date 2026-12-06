# v47: Leipzig Stolpersteine.csv (Stadt Leipzig, dl-de/by-2-0) -> solo filas de UNA persona (anzahl_steine=1, "Apellido, Nombre" o "Nombre Apellido"),
# que no estén ya (nombre en el mismo edificio ±30 m / misma dirección). Sin coordenadas en origen: se geocodifica la dirección (Nominatim, OSM/ODbL, 1 consulta/s).
import csv, json, sys, re, time, urllib.request, urllib.parse, os
D = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['x']
exec(open(D + '/match_osm.py').read().split("stats = collections.Counter()")[0])
UA = 'KauffmannList-local-build/0.1 (info@kauffmannlist.com)'
rows = list(csv.DictReader(open(D + '/leipzig.csv', encoding='utf-8-sig')))
BAD = re.compile(r'\b(familie|familien|ehepaar|haus|und|ärzte|geschwister|kinder|schule|gemeinde|/|dr\.|mutter|vater|tochter|sohn)\b|[/&]', re.I)
cache_f = D + '/leipzig-geo.json'; cache = json.load(open(cache_f)) if os.path.exists(cache_f) else {}
def geo(street, hnr, plz):
    k = f'{street} {hnr} {plz}'
    if k in cache: return cache[k]
    q = urllib.parse.urlencode({'street': f'{hnr} {street}', 'postalcode': plz, 'city': 'Leipzig', 'country': 'de', 'format': 'jsonv2', 'limit': 1, 'addressdetails': 0})
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request('https://nominatim.openstreetmap.org/search?' + q, headers={'User-Agent': UA}), timeout=60))
    except Exception as e: print('geo fail', k, e); return None
    time.sleep(1.1)
    v = None
    if r and r[0].get('addresstype') in ('house', 'building', 'place', 'shop', 'amenity', 'office', 'tourism') or (r and r[0].get('category') in ('building', 'place') and r[0].get('type') in ('house', 'yes', 'apartments', 'residential', 'detached', 'terrace')):
        v = [float(r[0]['lat']), float(r[0]['lon']), r[0].get('addresstype'), r[0].get('osm_type', '')[:1] + str(r[0].get('osm_id'))]
    cache[k] = v; json.dump(cache, open(cache_f, 'w')); return v
recs = []; st = {}
def cnt(k): st[k] = st.get(k, 0) + 1
seen = set()
for x in rows:
    t = x['ort_titel'].strip()
    if x['anzahl_steine'] not in ('1', '') or BAD.search(t): cnt('multi/familia/no persona'); continue
    if ',' in t: ap, nom = [p.strip() for p in t.split(',', 1)]; name = f'{nom} {ap}'
    else: name = t
    if len(name.split()) < 2 or len(name.split()) > 5: cnt('nombre raro'); continue
    key = (' '.join(norm(name)), ' '.join(norm(x['str_name'] + ' ' + x['hnr'])))
    if key in seen: cnt('fila repetida'); continue
    seen.add(key)
    nt = toks(name); a = ' '.join(norm(x['str_name'] + ' ' + x['hnr']))
    # ya está? mismo nombre (todas las palabras) cerca del edificio o con la misma dirección
    if any(nt <= (toks(s['n']) | toks(s.get('i'))) and a == ' '.join(norm((s.get('a') or '').split(',')[0])) for s in items if (s.get('c') or '').lower().startswith('leipzig')): cnt('ya (nombre+dirección)'); continue
    g = geo(x['str_name'], x['hnr'], x['plz'])
    if not g: cnt('sin geocodificar'); continue
    if not (51.2 < g[0] < 51.45 and 12.2 < g[1] < 12.55): cnt('fuera de Leipzig'); continue
    if any(nt <= (toks(s['n']) | toks(s.get('i'))) or len(nt & toks(s['n'])) >= max(2, len(nt) - 1) for m, s in near(g[0], g[1], 60)): cnt('ya (nombre+60 m)'); continue
    recs.append({'id': 'le-' + re.search(r'biografie/(\d+)', x['biografie']).group(1) if re.search(r'biografie/(\d+)', x['biografie']) else 'le-' + str(len(recs)), 'la': g[0], 'lo': g[1], 'src': 'leipzig', 'n': name, 'a': f"{x['str_name']} {x['hnr']}, {x['plz']} Leipzig", 'c': 'Leipzig', 'w': [x['biografie']] if x['biografie'].startswith('http') and not x['biografie'].endswith('/-') else [], 'cc': 'DE', 'geo': 'nominatim-address'}); cnt('NUEVO')
print(st, len(recs)); json.dump(recs, open(D + '/leipzig-nuevos.json', 'w'), ensure_ascii=False)
