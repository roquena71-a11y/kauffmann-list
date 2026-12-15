#!/usr/bin/env python3
"""v48: quita de data/align-v24.json (solo dibujo) los grupos cuyas placas ya NO están en el mapa (todas retiradas en la limpieza).
Los grupos parciales no se tocan. Los quitados se guardan en _v48/limpieza/align-sin-placas.json. Mismo formato compacto."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
sys.path.insert(0, ROOT + '/tests/v38'); import split
p = ROOT + '/data/align-v24.json'; a = json.load(open(p, encoding='utf-8'))
ids = {str(s['id']) for s, _ in split.load_items()}
keep = [g for g in a['g'] if any(str(x) in ids for x in g[4:])]; drop = [g for g in a['g'] if not any(str(x) in ids for x in g[4:])]
if drop:
    q = D + '/limpieza/align-sin-placas.json'; old = json.load(open(q)) if os.path.exists(q) else []
    json.dump(old + drop, open(q, 'w'), ensure_ascii=False, separators=(',', ':'))
    a['g'] = keep; json.dump(a, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('align: quitados', len(drop), 'quedan', len(keep))
