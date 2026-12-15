#!/usr/bin/env python3
"""v48: tras endurecer apply_geocode48 (calle, localidad, país, direcciones históricas «heute …»), quita de los archivos de datos
las ALTAS de esta rama (altas/*.json) con posición geocodificada (pdok-bag / nominatim-address) que ya NO pasan las reglas.
Las guarda íntegras en limpieza/altas-anuladas-<día>.json con el motivo, las quita de altas/*.json y corrige meta.count.
APPLY=1 para escribir."""
import json, os, glob, datetime, collections
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
ok = {(r['wp'], r.get('a')): (round(r['la'], 5), round(r['lo'], 5)) for r in json.load(open(D + '/wp-geo-filas.json'))['rows']}
REJ = {tuple(x) for x in json.load(open(D + '/wp-geo-rechazadas.json'))}   # solo se anula lo que se evaluó y se rechazó en ESTA pasada
alt = {}
for p in glob.glob(D + '/altas/*.json'):
    for k, v in json.load(open(p)).items():
        if isinstance(v, list): alt.update({i: p for i in v})
out = []; st = collections.Counter()
for f in ['wp47-added-20261206.json', 'wpgeo47-added-20261206.json']:
    fp = ROOT + '/data/' + f; j = json.load(open(fp, encoding='utf-8')); keep = []
    for s in j['stones']:
        if s['id'] in alt and s.get('geo') in ('pdok-bag', 'nominatim-address'):
            k = (s.get('wp'), s.get('a')); g = ok.get(k)
            if k in REJ or (g is not None and g != (round(s['la'], 5), round(s['lo'], 5))):
                out.append({'motivo': 'posición geocodificada que no pasa las reglas endurecidas (calle/localidad/país/dirección histórica)', 'archivo': 'data/' + f, 'registro': s}); st[f] += 1; continue
        keep.append(s)
    if os.environ.get('APPLY') == '1' and len(keep) != len(j['stones']):
        j['stones'] = keep
        if 'count' in j.get('meta', {}): j['meta']['count'] = len(keep)
        json.dump(j, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('anuladas', dict(st), [ (o['registro']['n'], o['registro'].get('a')) for o in out[:12]])
if os.environ.get('APPLY') == '1' and out:
    gone = {o['registro']['id'] for o in out}
    for p in set(alt.values()):
        a = json.load(open(p)); a = {k: ([i for i in v if i not in gone] if isinstance(v, list) else v) for k, v in a.items()}; json.dump(a, open(p, 'w'), ensure_ascii=False, indent=1)
    q = D + '/limpieza/altas-anuladas-%s.json' % datetime.date.today().isoformat()
    old = json.load(open(q)) if os.path.exists(q) else []
    json.dump(old + out, open(q, 'w'), ensure_ascii=False, indent=1)
