"""Quita «i» de las altas v49 de Krefeld ya escritas (sin tocar ninguna otra placa ni el formato)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
alt = set(json.load(open('_v49/altas/v49.json'))['krefeld'])
p = 'data/krefeld-added-20261121.json'; raw = open(p, encoding='utf-8').read(); j = json.loads(raw); n = 0
for s in j['stones']:
    if s['id'] in alt and 'i' in s: s.pop('i'); n += 1
open(p, 'w', encoding='utf-8').write(json.dumps(j, ensure_ascii=False, indent=2) + ('\n' if raw.endswith('\n') else ''))
print('quitadas', n)
