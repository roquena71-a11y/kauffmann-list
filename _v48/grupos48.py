#!/usr/bin/env python3
"""v48: registros de VARIAS personas («A, B und C», «A & B», «A;B», «Familie X») frente a fichas individuales a ≤60 m.
Si todas las personas del grupo tienen ficha propia -> se propone retirar el grupo; si solo algunas -> el nombre del grupo pasa
a las que faltan. Escribe grupos48-propuesta.json para revisión; con APPLY=1 lo añade a resolver_b_manual.json (DEL:/REN:)."""
import json, re, os, sys, collections
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import dupes, ya_vistos
it = ya_vistos.cargar()[0]
G = collections.defaultdict(list); C = 0.001
for s in it: G[(int(s['la'] // C), int(s['lo'] // C))].append(s)
def near(s, r):
    x, y = int(s['la'] // C), int(s['lo'] // C)
    return [t for i in (-1, 0, 1) for j in (-1, 0, 1) for t in G.get((x + i, y + j), []) if t is not s and dupes.dist(s['la'], s['lo'], t['la'], t['lo']) <= r]
SPLIT = re.compile(r'\s*(?:;|,|&|\bund\b|\band\b|\ben\b|\bet\b|\bu\.)\s*')
PRE = re.compile(r'(?i)^\s*(stolpersteine?|struikelstenen|familie|family|eheleute|geschwister)\b[:,]?\s*(f(ü|u)r)?\s*')
def persons(n):
    n = PRE.sub('', n or ''); n = re.sub(r'(?i)\bund ihre? (töchter|söhne|kinder|tochter|sohn)\b', ',', n)
    n = re.sub(r'(?i)\b(tochter|sohn)\b', '', n)
    parts = [p.strip() for p in SPLIT.split(n) if p and p.strip()]
    if len(parts) < 2: return None
    sur = parts[-1].split()[-1] if len(parts[-1].split()) >= 2 else None
    out = []
    for p in parts:
        w = p.split()
        if len(w) == 1 and sur: p = p + ' ' + sur
        out.append(p)
    return out
prop = {}
for s in it:
    n = s.get('n') or ''
    if not dupes.multi(n) and not re.match(r'(?i)^(stolpersteine?,)', n): continue
    ps = persons(n)
    if not ps or len(ps) > 12: continue
    nb = [t for t in near(s, 60) if not dupes.multi(t.get('n'))]
    cov, miss = [], []
    for p in ps:
        k = dupes.namekey(p); ks = set(k.split()); pk = dupes.phon(k)
        hit = next((t for t in nb if dupes.namekey(t.get('n')) == k or dupes.phon(dupes.namekey(t.get('n'))) == pk or (len(ks) >= 2 and ks <= set(dupes.namekey(t.get('n')).split()))), None)
        (cov if hit else miss).append((p, hit['id'] if hit else None))
    if not cov: continue
    if not miss: prop['DEL:' + s['id']] = 'registro de grupo «%s»: todas sus personas tienen ficha propia a ≤60 m (%s)' % (n, ', '.join(i for _, i in cov))
    else:
        m = [p for p, _ in miss]
        prop['REN:' + s['id']] = m[0] if len(m) == 1 else ', '.join(m[:-1]) + ' & ' + m[-1]
        prop['REN:' + s['id'] + '#motivo'] = '«%s»: %s ya tienen ficha propia' % (n, ', '.join(p for p, _ in cov))
json.dump(prop, open(D + '/grupos48-propuesta.json', 'w'), ensure_ascii=False, indent=1)
for k, v in prop.items():
    if not k.endswith('#motivo'): print(k, '→', v[:150])
print(sum(k.startswith('DEL') for k in prop), 'DEL', sum(k.startswith('REN') and not k.endswith('#motivo') for k in prop), 'REN')
if os.environ.get('APPLY') == '1':
    M = json.load(open(D + '/resolver_b_manual.json'))
    for k, v in prop.items():
        if not k.endswith('#motivo'): M.setdefault(k, v)
    json.dump(M, open(D + '/resolver_b_manual.json', 'w'), ensure_ascii=False, indent=1)
