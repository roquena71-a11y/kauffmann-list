#!/usr/bin/env python3
"""v47 auditoría 1 (datos): limpia data/wp47-added-20261206.json y data/wpgeo47-added-20261206.json. Idempotente. Quita:
 (a) nombres que no son personas ('Und Arbeitete', 'Außenlager des KZ …', 'Michal/erna …' = dos nombres pegados);
 (b) duplicados exactos: mismo nombre (tokens normalizados) + misma foto de Commons que otra placa (cualquier fuente; entre las de
     Wikipedia gana wp47 sobre wpgeo47, luego la de coordenada plausible, luego el id menor);
 (c) duplicados difusos entre las de Wikipedia: misma foto, mismo apellido e inicial, <=60 m, mismo año de nacimiento y nombre de pila
     casi igual (p. ej. 'Elsa'/'Eliska Loheitová': el mismo hombre/mujer listado en dos artículos con variantes ortográficas).
Coordenada errónea conocida: wp-96131f50d2 (Liborio Baldanza, lista it de Sicilia, 35,857°N = en el mar; la lista de.wikipedia da 37,857°N)."""
import json, re, os, glob, unicodedata, difflib, math, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ['data/wp47-added-20261206.json', 'data/wpgeo47-added-20261206.json']
BAD_COORD = {'wp-96131f50d2'}
def toks(x):
    x = unicodedata.normalize('NFKD', (x or '').lower()); x = ''.join(c for c in x if not unicodedata.combining(c))
    return re.findall(r'[a-z0-9]+', x.replace('ß', 'ss'))
def imgk(f): return ' '.join(toks((f or '').rsplit('.', 1)[0]))
J = {F: json.load(open(os.path.join(R, F), encoding='utf-8')) for F in FILES}
rank = {F: i for i, F in enumerate(FILES)}
others = json.load(open(os.path.join(R, 'data/stones.json'), encoding='utf-8'))['stones']
for f in sorted(glob.glob(os.path.join(R, 'data/*-added-2026*.json'))):
    if 'data/' + os.path.basename(f) in FILES: continue
    others += json.load(open(f, encoding='utf-8')).get('stones') or []
oimg = collections.defaultdict(set)
for s in others:
    v = s.get('img')
    for f in (v if isinstance(v, list) else [v]):
        if isinstance(f, str) and f: oimg[imgk(f)].add(' '.join(sorted(toks(s['n']))))
drop = collections.defaultdict(list)
wp = [(F, s) for F in FILES for s in J[F]['stones']]
for F, s in wp:
    if re.fullmatch(r'(?i)und arbeitete', s['n'].strip()) or re.search(r'(?i)außenlager|aussenlager|\bKZ\b', s['n']) or '/' in s['n']:
        drop[s['id']].append('nombre no válido')
byimg = collections.defaultdict(list)
for F, s in wp:
    if s['id'] in drop or not s.get('img'): continue
    k = imgk(s['img']); nk = ' '.join(sorted(toks(s['n'])))
    if nk in oimg.get(k, ()): drop[s['id']].append('duplicado exacto de una placa existente (foto + nombre)')
    else: byimg[k].append((F, s))
def order(x): F, s = x; return (rank[F], s['id'] in BAD_COORD, s['id'])
for k, L in byimg.items():
    L.sort(key=order); kept = []
    for F, s in L:
        a = toks(s['n']); dup = None
        for F2, t in kept:
            b = toks(t['n'])
            if sorted(a) == sorted(b): dup = t; why = 'duplicado exacto (foto + nombre) entre listas'; break
            if a and b and a[-1] == b[-1] and a[0][0] == b[0][0] and s.get('b') and s.get('b') == t.get('b') \
               and math.hypot((s['la'] - t['la']) * 111320, (s['lo'] - t['lo']) * 111320 * math.cos(math.radians(s['la']))) <= 60 \
               and difflib.SequenceMatcher(None, a[0], b[0]).ratio() >= 0.75:
                dup = t; why = 'duplicado difuso (foto + apellido + año + <=60 m)'; break
        if dup: drop[s['id']].append(why + ' de ' + dup['id'])
        else: kept.append((F, s))
for F in FILES:
    n0 = len(J[F]['stones']); J[F]['stones'] = [s for s in J[F]['stones'] if s['id'] not in drop]
    J[F]['meta']['count'] = len(J[F]['stones'])
    bycc = collections.Counter(s['cc'] for s in J[F]['stones']); J[F]['meta']['countries'] = dict(sorted(bycc.items()))
    J[F]['meta']['by_wikipedia'] = dict(sorted(collections.Counter(s['wp'].split(':')[0] for s in J[F]['stones']).items()))
    J[F]['meta']['articles_used'] = len({s['wp'] for s in J[F]['stones']})
    open(os.path.join(R, F), 'w', encoding='utf-8').write(json.dumps(J[F], ensure_ascii=False, separators=(',', ':')))
    print(F, n0, '->', len(J[F]['stones']))
print('quitadas', len(drop), dict(collections.Counter(w.split(' de ')[0] for v in drop.values() for w in v)))
