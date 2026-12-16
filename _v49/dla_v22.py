"""Los archivos v22 (Moers, Krefeld) exigen dla/dlo en cada placa (tests/v22-added-test.cjs). place48 no los escribe cuando la
posición de dibujo es la registrada (<1 cm): se ponen iguales a la/lo, como en erk-396 de v22. Solo altas v49."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
alt = json.load(open('_v49/altas/v49.json'))
for key, fn in (('moers', 'data/moers-added-20261121.json'), ('krefeld', 'data/krefeld-added-20261121.json')):
    ids = set(alt[key]); raw = open(fn, encoding='utf-8').read(); j = json.loads(raw); n = 0
    for s in j['stones']:
        if s['id'] in ids and (s.get('dla') is None or s.get('dlo') is None): s['dla'], s['dlo'] = s['la'], s['lo']; n += 1
    open(fn, 'w', encoding='utf-8').write(json.dumps(j, ensure_ascii=False, indent=2) + ('\n' if raw.endswith('\n') else ''))
    print(key, 'dla=la en', n)
