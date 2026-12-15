# v47: reparte los nodos de east-raw*.json (Overpass, ODbL, nodos memorial=stolperstein / memorial:type=stolperstein) por país (cajas aproximadas) -> osm/<CC>.json
import json, os, glob, time
D = os.path.dirname(os.path.abspath(__file__))
BOX = {'LT': (53.85, 56.5, 20.9, 26.9), 'LV': (55.6, 58.1, 21, 28.3), 'EE': (57.5, 59.8, 21.7, 28.3), 'BY': (51.2, 56.2, 23.1, 32.8), 'UA': (44.3, 52.4, 22, 40.3), 'MD': (45.4, 48.5, 26.6, 30.2), 'TR': (35.8, 42.2, 26, 45), 'RU': (41, 70, 27, 70)}
ORDER = ['LT', 'LV', 'EE', 'MD', 'UA', 'BY', 'TR', 'RU']
out = {c: {} for c in ORDER}
for f in sorted(glob.glob(D + '/east-raw*.json')):
    for e in json.load(open(f))['elements']:
        if e['type'] != 'node': continue
        la, lo = e['lat'], e['lon']
        for c in ORDER:
            b = BOX[c]
            if b[0] <= la <= b[1] and b[2] <= lo <= b[3]: out[c][e['id']] = e; break
for c, d in out.items():
    p = D + '/osm/' + c + '.json'
    if os.path.exists(p) and json.load(open(p))['_meta'].get('src', '').startswith('https://download.geofabrik'): continue
    json.dump({'_meta': {'cc': c, 'src': 'overpass bbox (east-raw)', 'fetched': time.strftime('%Y-%m-%d'), 'files': sorted(os.path.basename(x) for x in glob.glob(D + '/east-raw*.json'))}, 'elements': list(d.values())}, open(p, 'w'), ensure_ascii=False)
    print(c, len(d))
