#!/usr/bin/env python3
"""v48: clasifica los pares de informes/auditoria-b-pares.csv: familia (nombres de pila distintos), grupo (registro de varias
personas que incluye a otra con piedra propia) o duplicado. Escribe triage-b.csv para revisión."""
import csv, json, re, os, sys, difflib, collections
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D); sys.path.insert(0, D)
import dupes
rows = list(csv.DictReader(open(ROOT + '/informes/auditoria-b-pares.csv', encoding='utf-8')))
SUF = {'arbeitsort', 'lernort', 'wohnort', 'schulort', 'studienort', 'wirkungsort', 'letzter', 'freiwilliger'}
GRP = re.compile(r'(?i)\bund\b|&|\ben\b|\bet\b|\be\b|;|\bfamilie\b|\bfamily\b|\bgeschwister\b|\beheleute\b')
def cls(a, b):
    ka, kb = dupes.namekey(a), dupes.namekey(b)
    ta, tb = ka.split(), kb.split()
    if GRP.search(a) or GRP.search(b): return 'grupo'
    if set(ta) - set(tb) <= SUF and set(tb) - set(ta) <= SUF or set(ta) ^ set(tb) <= SUF: return 'dup_sufijo_lugar'
    if not ta or not tb: return 'revisar'
    fa, fb = ta[0], tb[0]
    if fa == fb or dupes.phon(fa) == dupes.phon(fb) or dupes.lev(fa, fb) <= 1 or (len(fa) > 2 and len(fb) > 2 and (fa.startswith(fb) or fb.startswith(fa))):
        return 'dup_mismo_nombre'
    r = difflib.SequenceMatcher(None, fa, fb).ratio()
    if set(ta) <= set(tb) or set(tb) <= set(ta): return 'dup_contenido'
    return 'familia' if r < 0.75 else 'revisar'
out = []
for r in rows:
    c = cls(r['nombre_a'], r['nombre_b']); out.append(dict(r, clase=c))
with open(D + '/triage-b.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print(collections.Counter(o['clase'] for o in out))
for k in ('revisar', 'dup_contenido', 'dup_mismo_nombre', 'dup_sufijo_lugar', 'grupo'):
    print('==', k)
    for o in out:
        if o['clase'] == k: print('  ', o['id_a'], o['id_b'], o['metros'], '|', o['nombre_a'], '|', o['nombre_b'])
