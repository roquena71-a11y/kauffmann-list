#!/usr/bin/env python3
"""v49: coloca (dla/dlo de DIBUJO) SOLO las altas de v49 (_v49/altas/v49.json) con las MISMAS reglas que _v48/place48.py
(fuera de edificios y calzada, ≥1,60 m de otra columna, ≤24,7 m de la coordenada registrada). No toca la/lo ni ninguna placa anterior."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
sys.path.insert(0, ROOT + '/_v48')
import place48
V49 = set(x for v in json.load(open(D + '/altas/v49.json')).values() for x in v)
place48.ALTAS.clear(); place48.ALTAS.update(V49); place48.NEW_SET.clear()
place48.main()
