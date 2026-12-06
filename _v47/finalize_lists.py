# v47: separa data/osm-added-20261205.json (OSM+WD) y leipzig-nuevos.json en 3 archivos con su propia licencia/atribución.
import json, os, time, collections
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(D)
j = json.load(open(R + '/data/osm-added-20261205.json')); today = '2026-12-06'
lz = json.load(open(D + '/leipzig-nuevos.json'))
SPEC = {
 'osm47': dict(file='osm47-added-20261206.json', lic='ODbL-1.0', license='Open Data Commons Open Database License (ODbL) 1.0', license_url='https://opendatacommons.org/licenses/odbl/1-0/',
   attribution=['© OpenStreetMap contributors (ODbL 1.0), extractos Geofabrik y Overpass del 2026-12-04/06'], source_url='https://www.openstreetmap.org/copyright'),
 'wd47': dict(file='wd47-added-20261206.json', lic='CC0-1.0', license='Creative Commons CC0 1.0 Universal', license_url='https://creativecommons.org/publicdomain/zero/1.0/',
   attribution=['Wikidata (CC0 1.0), ítems «Stolperstein» (P31 Q26703203) con coordenadas propias'], source_url='https://www.wikidata.org/'),
 'leipzig47': dict(file='leipzig-added-20261206.json', lic='dl-de-by-2.0', license='Datenlizenz Deutschland – Namensnennung – Version 2.0', license_url='https://www.govdata.de/dl-de/by-2-0',
   attribution=['Datenquelle: Stadt Leipzig, Stolpersteine (Datenlizenz Deutschland – Namensnennung 2.0, https://opendata.leipzig.de/); datos modificados: una persona por fila, posición geocodificada por dirección con Nominatim (© OpenStreetMap contributors, ODbL)'], source_url='https://opendata.leipzig.de/')}
groups = {'osm47': [], 'wd47': [], 'leipzig47': []}
for r in j['stones']:
    k = 'osm47' if r['src'] == 'osm' else 'wd47'; r = dict(r); r['src'] = k; r['lic'] = SPEC[k]['lic']; groups[k].append(r)
for r in lz:
    r = dict(r); r['src'] = 'leipzig47'; r['lic'] = SPEC['leipzig47']['lic']; r.pop('geo', None); r['geo_note'] = 'dirección geocodificada (Nominatim)'; groups['leipzig47'].append(r)
for k, recs in groups.items():
    s = SPEC[k]; seen = set(); out = []
    for r in recs:
        if r['id'] in seen: continue
        seen.add(r['id']); out.append(r)
    meta = {'generated': time.strftime('%Y-%m-%dT%H:%M:%S+01:00'), 'count': len(out), 'license': s['license'], 'license_url': s['license_url'], 'attribution': s['attribution'], 'source_url': s['source_url'],
            'countries': dict(collections.Counter(r['cc'] for r in out)), 'note': 'Placas añadidas en v47 (local, sin publicar). Solo etiquetas presentes en la fuente; sin biografías. Deduplicadas contra las 75.122 placas anteriores por id, ítem Wikidata, nombre + 30 m y nombre + dirección.', 'method': j['meta']['method'] if k != 'leipzig47' else 'Filas de una persona de Stolpersteine.csv (anzahl_steine=1, sin «Familie/Ehepaar/Haus/und»); nombre «Apellido, Nombre» → «Nombre Apellido»; no ya presente (nombre+dirección o nombre+60 m).'}
    json.dump({'meta': meta, 'stones': out}, open(R + '/data/' + s['file'], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(k, len(out), meta['countries'])
os.remove(R + '/data/osm-added-20261205.json')
