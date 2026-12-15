#!/usr/bin/env python3
"""v48: limpieza de duplicados y entradas que no son una persona. NUNCA borra en silencio:
- escribe limpieza/duplicados.csv (cada par, regla, decisión), limpieza/no-persona.csv (categoría, decisión),
  limpieza/retiradas-<fecha>.json (registro COMPLETO de cada placa quitada, para poder restaurarla).
- APPLY=1 reescribe data/stones.json y data/*-added-*.json sin las retiradas (mismo formato compacto, meta.count al día).
Decisiones:
  duplicado seguro/id (dupes.py) → se queda la de mayor prioridad (osm+wd > osm > wd > listas municipales > wp47 > wpgeo47; con foto; con inscripción);
  un registro con varias personas (;, «und», «and», «en», coma) nunca se quita por duplicado (va a dudoso);
  «Familie X» / «Stolpersteine für Familie X» de OSM con placas individuales del apellido X a ≤50 m → se quita (marcador de grupo repetido);
  sin nombre ni inscripción y otra placa a ≤10 m → se quita (nodo vacío repetido); si no, se queda y se marca;
  Stolperschwellen, placas colectivas, «Unbekannt» → se quedan, marcadas como «no es una placa de una persona» o revisión."""
import json, os, sys, re, csv, collections, datetime
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
sys.path.insert(0, ROOT + '/tests/v38'); sys.path.insert(0, D)
import split, dupes
FILES = [('stones', 'data/stones.json')] + split.added_files()
data = {f: json.load(open(ROOT + '/' + f)) for _, f in FILES}
items = []; where = {}
for _, f in FILES:
    for s in data[f]['stones']: items.append(s); where[id(s)] = f
def multi(s): return dupes.multi(s.get('n'))
P = dupes.pairs(items, fuzzy=True)
par = {}
def find(x):
    while par.get(x, x) != x: x = par[x]
    return x
rows_d = []; byid = {s['id']: s for s in items}
for typ, a, b, m in P:
    if typ in ('seguro', 'id') and (multi(a) or multi(b)): typ = 'dudoso-varias-personas'
    dec = 'fusionar' if typ in ('seguro', 'id') else 'revisar (no se toca)'
    rows_d.append([typ, round(m, 1), a['id'], a['src'], a.get('n'), dupes.byear(a), a.get('a'), b['id'], b['src'], b.get('n'), dupes.byear(b), b.get('a'), dec])
    if dec == 'fusionar':
        ra, rb = find(a['id']), find(b['id'])
        if ra != rb: par[rb] = ra
groups = collections.defaultdict(list)
for i in par: groups[find(i)].append(i)
remove = {}; KEEP_OF = {}
for r, l in groups.items():
    mem = sorted({r, *l}, key=lambda i: dupes.prio(byid[i]))
    keep = mem[0]
    for i in mem[1:]:
        remove[i] = 'duplicado de ' + keep; KEEP_OF[i] = keep
# no-persona
rows_n = []
FAM = re.compile(r'(?i)^(?:stolpersteine?\s+f(?:ü|u)r\s+(?:die\s+)?)?famili[ea]\s+(?:von\s+)?([A-ZÄÖÜ][\w\-]+)')
COLL = re.compile(r'(?i)gedenk|außenlager|aussenlager|häftlinge|missionshaus|hochschule|opfer des|juden werden|gedenkstätte|\bkz\b|konzentrationslager|\blager\b|anstalt|zwangsarbeit|homosexuell|euthanasie-opfer|die namenlosen')
import math
CELL = 0.001; G = collections.defaultdict(list)
for s in items: G[(int(s['la'] // CELL), int(s['lo'] // CELL))].append(s)
def near(s, r):
    cx, cy = int(s['la'] // CELL), int(s['lo'] // CELL); out = []
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for t in G.get((cx + i, cy + j), []):
                if t is not s and dupes.dist(s['la'], s['lo'], t['la'], t['lo']) <= r: out.append(t)
    return out
for s in items:
    n = (s.get('n') or '').strip(); cat = None; dec = 'se queda (marcada)'
    if s.get('kind') == 'stolperschwelle' or re.search(r'(?i)stolperschwelle', n): cat = 'stolperschwelle'
    elif not n and not (s.get('i') or '').strip():
        cat = 'sin nombre ni inscripción'
        if near(s, 10) and s['id'] not in remove: remove[s['id']] = 'nodo vacío junto a otra placa (≤10 m)'; dec = 'se quita (retirada documentada)'
    elif not n: cat = 'sin nombre (con inscripción)'
    elif FAM.match(n):
        cat = 'marcador de familia'
        sur = dupes.fold(FAM.match(n).group(1))
        ind = [t for t in near(s, 50) if sur in dupes.namekey(t.get('n')).split() and not FAM.match(t.get('n') or '')]
        if ind and s['id'] not in remove: remove[s['id']] = 'marcador «Familie %s» con %d placas individuales a ≤50 m' % (FAM.match(n).group(1), len(ind)); dec = 'se quita (retirada documentada)'
    elif dupes.multi(n) and not COLL.search(n):
        cat = 'registro con varias personas'
        toks = set(dupes.namekey(re.sub(r'(?i)stolpersteine?\s*(f(ü|u)r)?|famili[ea]|\bund\b|\bu\.|&|;|,', ' ', n)).split())
        ind = [t for t in near(s, 30) if not dupes.multi(t.get('n')) and len(dupes.namekey(t.get('n')).split()) >= 2]
        cov = set(w for t in ind for w in dupes.namekey(t.get('n')).split())
        if toks and len(ind) >= 2 and toks <= cov and s['id'] not in remove:
            remove[s['id']] = 'registro de grupo cuyas %d personas ya tienen su placa individual a ≤30 m' % len(ind); dec = 'se quita (retirada documentada)'
    elif COLL.search(n) or len(n) > 90: cat = 'placa colectiva / texto'
    elif re.match(r'(?i)^(unbekannt|unknown|n\.\s?n\.)', n): cat = 'persona desconocida (sí es persona)'
    if cat:
        if s['id'] in remove and dec.startswith('se queda'): dec = 'se quita: ' + remove[s['id']]
        rows_n.append([cat, s['id'], s['src'], n, (s.get('i') or '')[:160], s.get('a'), dec])
os.makedirs(D + '/limpieza', exist_ok=True)
with open(D + '/limpieza/duplicados.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['tipo', 'metros', 'id_a', 'fuente_a', 'nombre_a', 'año_a', 'dirección_a', 'id_b', 'fuente_b', 'nombre_b', 'año_b', 'dirección_b', 'decisión']); w.writerows(rows_d)
with open(D + '/limpieza/no-persona.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['categoría', 'id', 'fuente', 'nombre', 'inscripción', 'dirección', 'decisión']); w.writerows(rows_n)
st = collections.Counter(r[0] for r in rows_d); sn = collections.Counter((r[0], r[-1][:9]) for r in rows_n)
print('pares', dict(st)); print('no-persona', dict(sn)); print('retiradas', len(remove), collections.Counter(byid[i]['src'] for i in remove))
if os.environ.get('APPLY') == '1':
    day = datetime.date.today().isoformat()
    ret = [{'motivo': remove[i], 'archivo': where[id(byid[i])], 'registro': byid[i]} for i in sorted(remove)]
    old = []
    pf = D + '/limpieza/retiradas-%s.json' % day
    if os.path.exists(pf): old = json.load(open(pf))
    json.dump(old + ret, open(pf, 'w'), ensure_ascii=False, indent=0)
    # v48: NO se añaden campos a los registros que se quedan (esquema intacto); el alias queda en duplicados.csv y retiradas-*.json,
    # y _v48/ya_vistos.py lo lee para no volver a añadir el id retirado.
    for _, f in FILES:
        d = data[f]; n0 = len(d['stones'])
        d['stones'] = [s for s in d['stones'] if s['id'] not in remove]
        if n0 != len(d['stones']) or any(s['id'] in set(KEEP_OF.values()) for s in d['stones']):
            if isinstance(d.get('meta'), dict) and 'count' in d['meta']: d['meta']['count'] = len(d['stones'])
            json.dump(d, open(ROOT + '/' + f, 'w'), ensure_ascii=False, separators=(',', ':'))
            print(f, n0, '→', len(d['stones']))
