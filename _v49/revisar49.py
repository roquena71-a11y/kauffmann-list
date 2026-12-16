"""Revisión humana asistida: para cada alta nueva, placas del mapa a ≤400 m que comparten apellido o nombre (tokens ≥4 letras)."""
import json,sys,math,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT+'/tests/v38'); sys.path.insert(0,ROOT+'/_v48')
import split, dupes
items=[s for s,_ in split.load_items()]
def dm(a,b): return math.hypot((a['la']-b['la'])*111320,(a['lo']-b['lo'])*111320*math.cos(math.radians(a['la'])))
for f in sys.argv[1:]:
    for c in json.load(open(f)):
        toks=[dupes.fold(t) for t in c['n'].replace(',',' ').split() if len(t)>3 and t!='geb.']
        sur=dupes.fold(c['n'].split(',')[0].split()[-1])
        near=sorted((round(dm(c,s)),s['id'],s.get('n'),s.get('a'),s.get('b')) for s in items if abs(s.get('la',0)-c['la'])<0.01 and abs(s.get('lo',0)-c['lo'])<0.015 and dm(c,s)<400 and any(t in dupes.fold(s.get('n') or '') for t in toks))
        flag = 'REVISAR' if any(sur in dupes.fold(x[2] or '') or dupes.fold(c['n'].split()[0]) in dupes.fold(x[2] or '') and x[0]<40 for x in near) else 'ok'
        print(flag, c['id'],'|',c['n'],'|',c.get('a'),c.get('b'))
        if flag=='REVISAR':
            for x in near[:8]: print('     ',x)
