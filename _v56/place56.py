#!/usr/bin/env python3
"""v56: coloca (dla/dlo de DIBUJO) SOLO las altas de Hamburgo (_v48/altas/socios-hamburg.json) con las MISMAS reglas que
_v48/place48.py (fuera de edificios y calzada, ≥1,60 m de otra columna, ≤24,7 m de la coordenada registrada), igual que
_v49/place49.py. No toca la/lo ni ninguna placa anterior (son obstáculos fijos con su posición de dibujo), ni align-v24.json."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
sys.path.insert(0, ROOT + '/_v48')
import place48
V56 = set(json.load(open(ROOT + '/_v48/altas/socios-hamburg.json'))['hamburg'])
place48.ALTAS.clear(); place48.ALTAS.update(V56); place48.NEW_SET.clear()
place48.main()

# Enlazar Q-id de persona verificado (_v56/revision-manual.json «persona_wd») para promover/retirar su lámpara duplicada.
rev = json.load(open(os.path.join(D, 'revision-manual.json'), encoding='utf-8'))
pwd = rev.get('persona_wd') or {}
if pwd:
    hp = os.path.join(ROOT, 'data', 'hamburg-added-20261220.json')
    d = json.load(open(hp, encoding='utf-8'))
    changed = False
    for s in d.get('stones', []):
        q = pwd.get(s.get('id'))
        if q and s.get('p') != q:
            s['p'] = q
            changed = True
    if changed:
        json.dump(d, open(hp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('persona_wd aplicado:', pwd)
