#!/usr/bin/env python3
"""v48 (2026-12-13): RESTAURA placas retiradas por error como «duplicado» en la limpieza del 2026-12-10.
tests/dedupe-test.cjs (v12) fija que estos pares son PERSONAS DISTINTAS (otra persona de la familia, otro apellido de
soltera, o inscripción con otro nombre). Se devuelven a su archivo en su posición original (orden de origin/main), se
quitan de retiradas-2026-12-10.json, se anotan en limpieza/restauradas-2026-12-13.json y el par va a
tools/revisados-distintos.csv para que la auditoría B no vuelva a retirarlas. No toca ningún otro registro."""
import json, os, subprocess, csv, collections
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
IDS = {'n4870354522': 'apellido de soltera distinto (geb. Herzberg / geb. Hammerschlag): dos mujeres',
       'Q139006760': 'v12: dos ítems de Wikidata con su propia placa (Hilde Lewin)',
       'Q111685633': 'la inscripción es de Sara Delmonte geb. Delmonte, no de Moses Delmonte',
       'Q131287946': 'Alfred Birnbaum (1924), no Grete Birnbaum (1922)',
       'n830095182': 'Sophie Morgenthau geb. Bender (1864), no Simon Morgenthau (1850)',
       'n3310495440': 'la inscripción es de Wilhelm Simson, no de Auguste Simson'}
pf = D + '/limpieza/retiradas-2026-12-10.json'; R = json.load(open(pf, encoding='utf-8'))
back = [x for x in R if x['registro']['id'] in IDS]; keep = [x for x in R if x['registro']['id'] not in IDS]
assert len(back) == len(IDS), len(back)
base = json.loads(subprocess.run(['git', '-C', ROOT, 'show', 'origin/main:data/stones.json'], capture_output=True, check=True).stdout)
order = {s['id']: k for k, s in enumerate(base['stones'])}
byfile = collections.defaultdict(list)
for x in back: byfile[x['archivo']].append(x['registro'])
for f, recs in byfile.items():
    p = ROOT + '/' + f; d = json.load(open(p, encoding='utf-8'))
    have = {s['id'] for s in d['stones']}
    for r in recs:
        if r['id'] in have: continue
        d['stones'].append(r)
    d['stones'].sort(key=lambda s: order.get(s['id'], 10 ** 9))   # orden original; lo que no estaba en la base, al final y estable
    if 'count' in d['meta']: d['meta']['count'] = len(d['stones'])
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(keep, open(pf, 'w'), ensure_ascii=False, indent=0)
q = D + '/limpieza/restauradas-2026-12-13.json'
json.dump([dict(x, restaurada='2026-12-13', motivo_restauracion=IDS[x['registro']['id']]) for x in back], open(q, 'w'), ensure_ascii=False, indent=0)
with open(ROOT + '/tools/revisados-distintos.csv', 'a', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh)
    for x in back:
        other = x['motivo'].split('duplicado de ')[-1].split(' ')[0]
        w.writerow([x['registro']['id'], other, x['registro'].get('n'), '', 'v12 dedupe-test: ' + IDS[x['registro']['id']]])
print('restauradas', [x['registro']['id'] for x in back])
