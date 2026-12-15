#!/usr/bin/env python3
"""AUDITORÍA B · búsqueda independiente de duplicados (método distinto del de _v48/dupes.py).
- Ids: el mismo id, ítem Wikidata (wd / wdx / id Q…) o nodo OSM (id n…) en dos registros.
- Nombre difuso + lugar: todos los pares a ≤150 m (rejilla propia) cuyo nombre normalizado (minúsculas, sin acentos, sin títulos
  ni «geb./née») tenga parecido difflib ≥ 0,88, o el mismo conjunto de palabras, o uno contenido en el otro con ≥2 palabras;
  descartando los pares con años de nacimiento distintos (campo b o «Jg./geb./nato» de la inscripción) o con
  direcciones de calle+número distintas (la misma persona puede tener dos piedras reales).
- Los pares que quedan son DUPLICADOS salvo que estén en tools/revisados-distintos.csv (id_a,id_b,motivo) tras revisión.
Termina con APROBADO (0 duplicados sin revisar) o NO APROBADO + lista en informes/auditoria-b-pares.csv."""
import json, re, sys, os, math, csv, unicodedata, difflib, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = open(ROOT + '/app3d.js', encoding='utf-8').read()
files = ['data/stones.json'] + re.findall(r"\[\s*'[^']+'\s*,\s*'([^']+)'\s*\]", re.search(r'const addedFiles = \[(.*?)\];', js, re.S).group(1))
S = []
for f in files:
    for s in json.load(open(ROOT + '/' + f, encoding='utf-8'))['stones']: S.append(s)
def low(t):
    t = unicodedata.normalize('NFKD', (t or '').lower().replace('ß', 'ss')); return ''.join(c for c in t if not unicodedata.combining(c))
TIT = re.compile(r'\b(dr|prof|med|jur|phil|ing|mudr|judr|rabbi(ner)?|frau|herr|mr|mrs|sig|signora)\b\.?')
def nm(t):
    t = low(t); t = re.sub(r'^(stolperstein[e]?|struikelsteen|pietra d.inciampo|stumbling stone)\s*(fur|for|voor|per|in memory of)?\s*', '', t)
    t = re.sub(r'\(.*?\)', ' ', t); t = re.split(r'\b(geb|geborene|nee|nata|roz|rozena|verh|verw|gesch|born|alias)\b', t)[0]
    t = TIT.sub(' ', t); t = re.sub(r'[^a-z ]', ' ', t); return ' '.join(w for w in t.split() if len(w) > 1)
YR = re.compile(r'(?i)\b(?:jg\.?|jahrgang|geb\.?|geboren|nato|nata|born|nar\.?|narozen[aá]?)\s*(?:am\s*)?(?:\d{1,2}\s*[./]\s*\d{1,2}\s*[./]\s*)?((?:18|19)\d\d)')
def yr(s):
    m = re.search(r'(18|19)\d\d', str(s.get('b') or ''))
    if m: return m.group(0)
    m = YR.search(s.get('i') or ''); return m.group(1) if m else None
def street(a):
    a = low(a or ''); a = re.split(r'[,(;/]', a)[0]; m = re.search(r'(\d+)', a)
    st = re.sub(r'[^a-z]', '', a[:m.start()] if m else a)
    return (st[:7], m.group(1)) if st and m else None
def d(a, b, c, e): return math.hypot((a - c) * 111320, (b - e) * 111320 * math.cos(math.radians(a)))
FAIL = []; rows = []
# 1) ids
seen = collections.defaultdict(list)
for s in S:
    keys = {s['id']} | ({s['wd']} if s.get('wd') else set())   # wdx (Qid genérico del nodo OSM) no identifica a la persona
    for k in keys: seen[k].append(s['id'])
for k, v in seen.items():
    v = sorted(set(v))
    if len(v) > 1: rows.append(('id', k, v[0], v[1], '', '', 0))
# 2) nombre difuso ≤150 m
G = collections.defaultdict(list); C = 0.0015
for i, s in enumerate(S):
    s['_n'] = nm(s.get('n')); s['_w'] = frozenset(s['_n'].split()); s['_y'] = yr(s); s['_s'] = street(s.get('a'))
    G[(int(s['la'] // C), int(s['lo'] // (C * 1.6)))].append(i)
for (x, y), L in G.items():
    near = [j for dx in (-1, 0, 1) for dy in (-1, 0, 1) for j in G.get((x + dx, y + dy), [])]
    for i in L:
        a = S[i]
        if not a['_w']: continue
        for j in near:
            if j <= i: continue
            b = S[j]
            if not b['_w']: continue
            m = d(a['la'], a['lo'], b['la'], b['lo'])
            if m > 150: continue
            r = difflib.SequenceMatcher(None, a['_n'], b['_n']).ratio()
            if not (r >= 0.88 or a['_w'] == b['_w'] or (len(a['_w'] & b['_w']) >= 2 and (a['_w'] <= b['_w'] or b['_w'] <= a['_w']))): continue
            if a['_y'] and b['_y'] and a['_y'] != b['_y']: continue
            if a['_s'] and b['_s'] and a['_s'] != b['_s']: continue
            rows.append(('nombre', '', a['id'], b['id'], a.get('n'), b.get('n'), round(m)))
# 3) misma fecha de nacimiento completa + mismo apellido, ≤150 m o misma calle y número (≤500 m)
FD = collections.defaultdict(list)
for s in S:
    b = str(s.get('b') or '')
    if re.match(r'\d{4}-\d\d-\d\d$', b) and '-00' not in b and s['_n']: FD[(b, s['_n'].split()[-1])].append(s)
ya = {frozenset((r[2], r[3])) for r in rows}
for k, v in FD.items():
    for i in range(len(v)):
        for j in range(i + 1, len(v)):
            a, b = v[i], v[j]; m = d(a['la'], a['lo'], b['la'], b['lo'])
            if m <= 150 or (m <= 500 and a['_s'] and a['_s'] == b['_s']):
                if frozenset((a['id'], b['id'])) not in ya: rows.append(('fecha', k[0], a['id'], b['id'], a.get('n'), b.get('n'), round(m)))
rev = {}
p = ROOT + '/tools/revisados-distintos.csv'
if os.path.exists(p):
    for r in csv.DictReader(open(p, encoding='utf-8')): rev[frozenset((r['id_a'], r['id_b']))] = r['motivo']
pend = [r for r in rows if frozenset((r[2], r[3])) not in rev]
os.makedirs(ROOT + '/informes', exist_ok=True)
with open(ROOT + '/informes/auditoria-b-pares.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['tipo', 'clave', 'id_a', 'id_b', 'nombre_a', 'nombre_b', 'metros', 'revisado'])
    for r in rows: w.writerow(list(r) + [rev.get(frozenset((r[2], r[3])), '')])
print(f'{len(S)} registros; pares candidatos {len(rows)} (id {sum(r[0]=="id" for r in rows)}, nombre {sum(r[0]=="nombre" for r in rows)}, fecha {sum(r[0]=="fecha" for r in rows)}); revisados como distintos {len(rows)-len(pend)}; SIN REVISAR {len(pend)}')
for r in pend[:40]: print('  ✗', r)
v = 'NO APROBADO' if pend else 'APROBADO'
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
if out: json.dump({'registros': len(S), 'pares_candidatos': len(rows), 'por_tipo': dict(collections.Counter(r[0] for r in rows)), 'revisados_distintos': len(rows) - len(pend), 'sin_revisar': len(pend), 'pendientes': [list(r) for r in pend[:200]], 'veredicto': v}, open(out, 'w'), ensure_ascii=False, indent=1)
print('AUDITORÍA B (duplicados):', v)
sys.exit(1 if pend else 0)
