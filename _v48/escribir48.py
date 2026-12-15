#!/usr/bin/env python3
"""v48: escribe las altas aceptadas por nuevos48.py en los archivos de datos (AÑADE; no toca los registros existentes) y anota
la lista de ids en _v48/altas/<fecha>-<fuente>.json (la usan place48.py, las auditorías y el próximo informe).
- OSM -> data/osm47-added-20261206.json (src osm47, ODbL)          - Wikidata (P625) -> data/wd47-added-20261206.json (src wd47, CC0)
- Berlín -> data/berlin-added-20261121.json (src berlin, CC BY)    - Essen / Duisburg / Madrid -> data/<ciudad>-added-20261210.json
- Wikipedia (con coordenadas, BAG/PDOK, Nominatim, corroboradas) -> build_wp48.py (wp47 / wpgeo47)
- Wikidata geocodificada (wdgeo): solo si WDGEO=1 (familia ODbL; ver informe)."""
import json, os, sys, time, collections, subprocess
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
N = D + '/nuevos48'; day = time.strftime('%Y-%m-%d'); os.makedirs(D + '/altas', exist_ok=True)
def lj(f): return json.load(open(N + '/' + f)) if os.path.exists(N + '/' + f) else []
NEWFILES = {
 'essen': ('data/essen-added-20261210.json', 'Datenlizenz Deutschland – Namensnennung – Version 2.0', 'https://www.govdata.de/dl-de/by-2-0', 'Datenquelle: Stadt Essen, Stolpersteine, dl-de/by-2-0, opendata.essen.de (Daten verändert: nur Name, Jahre, Ortsteil, Verlegedatum, Lage)', 'https://opendata.essen.de/dataset/stolpersteine'),
 'duisburg': ('data/duisburg-added-20261210.json', 'Creative Commons Namensnennung 3.0 Deutschland (CC BY 3.0 DE)', 'https://creativecommons.org/licenses/by/3.0/de/', 'Stadt Duisburg, Stolpersteine (Geoportal Duisburg, OpenData, CC BY 3.0 DE)', 'https://geoportal.duisburg.de/'),
 'madrid': ('data/madrid-added-20261210.json', 'Creative Commons Attribution 4.0 International (CC BY 4.0)', 'https://creativecommons.org/licenses/by/4.0/', 'Ayuntamiento de Madrid, «Placas Stolpersteine» (datos.madrid.es, CC BY 4.0)', 'https://datos.madrid.es/dataset/300453-0-placas-stolpersteine'),
}
LIC = {'essen': 'dl-de/by-2-0', 'duisburg': 'CC-BY-3.0-DE', 'madrid': 'CC-BY-4.0'}
def append(fname, recs, newmeta=None):
    p = ROOT + '/' + fname
    j = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'meta': newmeta, 'stones': []}
    have = {s['id'] for s in j['stones']}; add = [r for r in recs if r['id'] not in have]
    j['stones'] += add; m = j['meta']
    if 'count' in m or newmeta: m['count'] = len(j['stones'])
    if 'countries' in m: m['countries'] = dict(sorted(collections.Counter(s.get('cc') or 'DE' for s in j['stones']).items()))
    if add: m.setdefault('added_later', []).append({'date': day, 'records': len(add), 'countries': dict(collections.Counter(r.get('cc') for r in add).most_common()), 'method': '_v48 (tools/actualizar-placas.sh): fuente libre releída; dedupe común _v48/dupes.py (id, Qid, misma dirección+nombre, nombre ≤30 m, nombre/fonético ≤300 m, errata ≤80 m) contra todo el mapa'})
    json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(fname, '+%d = %d' % (len(add), len(j['stones'])))
    return [r['id'] for r in add]
alt = {}
osm = [{k: v for k, v in r.items() if v not in (None, '')} for r in lj('osm.json') + lj('osmrec.json')]
alt['osm47'] = append('data/osm47-added-20261206.json', osm)
wd = lj('wd.json')
if os.environ.get('WDGEO') == '1': wd += lj('wdgeo.json')
alt['wd47'] = append('data/wd47-added-20261206.json', wd)
od = lj('opendata.json')
ber = [dict({k: v for k, v in r.items() if k != 'lic'}, src='berlin', lic='cc-by') for r in od if r['src'] == 'berlin']
alt['berlin'] = append('data/berlin-added-20261121.json', ber)
for key, (fname, lic, lurl, attr, home) in NEWFILES.items():
    recs = [dict({k: v for k, v in r.items() if k not in ('lic',)}, src=key, lic=LIC[key]) for r in od if r['src'] == key]
    if not recs: continue
    meta = {'generated': time.strftime('%Y-%m-%dT%H:%M:%S+01:00'), 'count': 0, 'license': lic, 'license_url': lurl, 'attribution': [attr], 'source_url': home,
            'countries': {}, 'note': 'Placas añadidas en v48 (local, sin publicar). Solo las que no estaban ya en el mapa (dedupe _v48/dupes.py). Solo campos de la fuente; sin biografías.'}
    alt[key] = append(fname, recs, meta)
sin_destino = collections.Counter(r['src'] for r in od if r['src'] not in NEWFILES and r['src'] != 'berlin')
if sin_destino: print('AVISO: altas de portales sin archivo de datos ni cableado en el mapa (no se añaden; cablear la fuente):', dict(sin_destino))
wp = lj('wp.json') + lj('wpgeo.json') + lj('wpcorr.json')
json.dump(wp, open(D + '/wp-final48.json', 'w'), ensure_ascii=False)
r = subprocess.run([sys.executable, D + '/build_wp48.py'], env=dict(os.environ, WP_NUEVOS=D + '/wp-final48.json'), capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-1500:])
wpalt = json.load(open(D + '/altas/wp-%s.json' % day))
os.remove(D + '/altas/wp-%s.json' % day)   # sus ids pasan a <fecha>-otras.json
alt['wp47'] = wpalt['wp47']; alt['wpgeo47'] = wpalt['wpgeo47']
_pf = D + '/altas/%s.json' % day   # si ya hubo una pasada hoy, se SUMAN las altas (no se pisa el archivo)
_prev = json.load(open(_pf)) if os.path.exists(_pf) else {}
for _k, _v in _prev.items():
    if isinstance(_v, list): alt[_k] = list(dict.fromkeys(_v + list(alt.get(_k, []))))
json.dump({k: v for k, v in alt.items()}, open(_pf, 'w'), ensure_ascii=False)
print('altas', {k: len(v) for k, v in alt.items()}, 'total', sum(len(v) for v in alt.values()))
