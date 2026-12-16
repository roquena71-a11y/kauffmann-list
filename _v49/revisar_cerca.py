"""Revisión: todas las placas del mapa a ≤60 m de cada alta v49 (para ver duplicados con otra grafía)."""
import json,sys,math,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT+'/tests/v38'); import split
alt=json.load(open(ROOT+'/_v49/altas/v49.json')); ids={x for v in alt.values() for x in v}
items=[s for s,_ in split.load_items()]
new=[s for s in items if s['id'] in ids]; old=[s for s in items if s['id'] not in ids]
def dm(a,b): return math.hypot((a['la']-b['la'])*111320,(a['lo']-b['lo'])*111320*math.cos(math.radians(a['la'])))
only=set(sys.argv[1:])
for c in new:
    if only and not any(c['id'].startswith(o) for o in only): continue
    near=sorted((round(dm(c,s)),s.get('n'),s.get('b')) for s in old if abs(s['la']-c['la'])<0.001 and abs(s['lo']-c['lo'])<0.0015 and dm(c,s)<=60)
    print(c['id'],c['n'],c.get('b'),'|',near[:10])
