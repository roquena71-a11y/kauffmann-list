#!/usr/bin/env python3
"""v48: filas de listas de Wikipedia SIN coordenadas (y sin geocodificación aceptada) que una SEGUNDA fuente libre sitúa:
un nodo OSM (ODbL) o un ítem Wikidata con P625 (CC0) que v20 dejó fuera por calidad (p. ej. «sin dirección ni inscripción»,
etiqueta checa en genitivo, varias personas en un nodo «A;B») y que NO está en el mapa.
Regla (las dos a la vez):
  1) mismo nombre: clave igual, o fonética igual (Josefa Horáka = Josef Horák), o ≥2 palabras en común y una contenida en la otra;
     con años de nacimiento iguales si los dos lo traen;
  2) mismo lugar: la calle de la fila aparece en la dirección/inscripción del nodo, o el nodo está a ≤15 km de la mediana de su artículo.
  y el nombre de la fila solo encaja con UN nodo/ítem.
Resultado: wp-corr-filas.json (formato wp-filas: la/lo del nodo, geo = osm-node | wikidata-p625, ref = id del nodo/ítem)."""
import json, os, sys, re, glob, math, statistics, collections
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import dupes
from geoq import place
excl = {}
for e in json.load(open(D + '/../data/v20-added-20261120.json'))['excluded']: excl[e['id']] = e['reason']
PREF = re.compile(r'(?i)^\s*(?:stolperstein[e]?|stumbling stone|kámen zmizel\w*|kameny zmizel\w*|pietra d.inciampo|struikelsteen|snublesten|pierre d.achoppement)\s*(?:für|for|in memory of|voor|to|pro|per|til|pour|of)?\s*')
def anchors():
    out = []
    for f in sorted(glob.glob(D + '/osm/*.json')):
        for el in json.load(open(f))['elements']:
            oid = 'n%d' % el['id']
            if oid not in excl: continue
            t = el['tags']; nm = t.get('memorial:name') or t.get('name') or t.get('person:name') or ''
            if not nm.strip(): continue
            ctx = ' '.join(v for k, v in t.items() if k.startswith('addr:') or k in ('inscription', 'memorial:text', 'description', 'image', 'wikimedia_commons'))
            for p in [x.strip() for x in nm.split(';') if x.strip()]:
                out.append({'ref': oid, 'kind': 'osm-node', 'n': PREF.sub('', p), 'la': el['lat'], 'lo': el['lon'], 'ctx': ctx, 'b': t.get('person:date_of_birth') or ''})
    wd = json.load(open(D + '/wd-stolpersteine.json'))
    for q, o in wd.items():
        if q not in excl or not o.get('coord'): continue
        m = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', o['coord'])
        if not m: continue
        nm = PREF.sub('', o.get('lab') or ''); nm = re.sub(r'\s+v\s+[A-ZČŘŠŽ]\w+.*$', '', nm)
        out.append({'ref': q, 'kind': 'wikidata-p625', 'n': nm, 'la': float(m[2]), 'lo': float(m[1]), 'ctx': (o.get('inst') or ''), 'b': ''})
    return out
def keys(n):
    k = dupes.namekey(n); return k, frozenset(k.split()), dupes.phon(k)
def same_name(a, b):
    (k1, s1, p1), (k2, s2, p2) = a, b
    if not s1 or not s2: return False
    if k1 == k2 or (p1 == p2 and len(s1) >= 2): return True
    return len(s1 & s2) >= 2 and (s1 <= s2 or s2 <= s1)
if __name__ == '__main__':
    A = anchors(); print('nodos/ítems excluidos con nombre:', len(A), collections.Counter(a['kind'] for a in A))
    byph = collections.defaultdict(list)
    for a in A:
        a['K'] = keys(a['n'])
        for w in a['K'][1]: byph[w].append(a)
        for w in a['K'][2].split(): byph['~' + w].append(a)
    fil = json.load(open(D + '/wp-filas.json')); rows = json.load(open(D + '/wp-sin-coord.json'))
    geo = {(r['wp'], r['n'], r.get('a')) for r in json.load(open(D + '/wp-geo-filas.json'))['rows']}
    pts = collections.defaultdict(list)
    for r in fil['rows'] + json.load(open(D + '/wp-geo-filas.json'))['rows']:
        if r.get('la'): pts[r['wp']].append((r['la'], r['lo']))
    med = {k: (statistics.median(x[0] for x in v), statistics.median(x[1] for x in v)) for k, v in pts.items() if len(v) >= 3}
    st = collections.Counter(); out = []; used = collections.Counter()
    for r in rows:
        if (r['wp'], r['n'], r.get('a')) in geo: st['ya_geocodificada'] += 1; continue
        K = keys(r['n'])
        if not K[1]: st['sin_nombre'] += 1; continue
        cand = {id(a): a for w in list(K[1]) + ['~' + x for x in K[2].split()] for a in byph.get(w, [])}.values()
        hits = []
        for a in cand:
            if not same_name(K, a['K']): continue
            y1, y2 = dupes.byear(r), dupes.byear({'b': a['b'], 'i': a['ctx']})
            if y1 and y2 and y1 != y2: continue
            ak = dupes.addrkey(r.get('a'))
            street = ak and len(ak[0]) >= 4 and ak[0][:8] in re.sub(r'[^a-z]', '', dupes.fold(a['ctx']))
            m = med.get(r['wp']); near = m and dupes.dist(a['la'], a['lo'], *m) <= 15000
            if street or near: hits.append((a, 'calle' if street else 'cerca_15km'))
        refs = {a['ref'] for a, _ in hits}
        if not hits: st['sin_segunda_fuente'] += 1; continue
        if len(refs) > 1 and len({(round(a['la'], 4), round(a['lo'], 4)) for a, _ in hits}) > 1: st['ambigua'] += 1; continue
        a, how = hits[0]; used[a['ref'], a['n']] += 1
        o = dict(r); o.update(la=round(a['la'], 7), lo=round(a['lo'], 7), geo=a['kind'] + ':' + a['ref'], ref=a['ref'], corr=how); out.append(o); st['CORROBORADA_' + a['kind'] + '_' + how] += 1
    # un mismo nodo/persona no puede dar dos filas
    dupl = {k for k, v in used.items() if v > 1}
    out2 = [o for o in out if (o['ref'], next(a['n'] for a in A if a['ref'] == o['ref'] and same_name(keys(o['n']), a['K']))) not in dupl] if dupl else out
    st['descartada_nodo_repetido'] = len(out) - len(out2)
    json.dump({'pages': fil['pages'], 'rows': out2}, open(D + '/wp-corr-filas.json', 'w'), ensure_ascii=False)
    print(dict(st)); print(collections.Counter(o.get('rcc') or o['wp'][:2] for o in out2))
