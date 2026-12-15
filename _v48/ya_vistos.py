"""v48: ids que NO se deben volver a añadir: las del mapa (id, wd, wdx), las excluidas antes por calidad (v19/v20/ie/se)
y las retiradas como duplicado o no-persona (limpieza/retiradas-*.json)."""
import json, os, glob, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, ROOT + '/tests/v38'); import split
def cargar():
    items = [s for s, _ in split.load_items()]
    ids = {s['id'] for s in items}; wds = set()
    for s in items:
        if s.get('wd'): wds.add(s['wd'])
        if s['id'][:1] == 'Q': wds.add(s['id'])
        w = s.get('wdx'); wds.update([w] if isinstance(w, str) else (w or []))
    excl = set()
    for f in ('data/v20-added-20261120.json', 'data/v19-added-20261119.json', 'data/ie-added-20261119.json', 'data/se-added-20261119.json'):
        try: excl |= {e['id'] for e in json.load(open(ROOT + '/' + f)).get('excluded', []) or []}
        except Exception: pass
    ret = set()
    for f in glob.glob(ROOT + '/_v48/limpieza/retiradas-*.json') + glob.glob(ROOT + '/limpieza/retiradas-*.json'):
        for r in json.load(open(f)):
            rec = r.get('registro') or r
            ret.add(rec.get('id')); 
            if rec.get('wd'): ret.add(rec['wd'])
    return items, ids, wds, excl, ret
