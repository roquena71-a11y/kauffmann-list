# v47: compara los nodos OSM (osm/*.json) con las placas actuales (stones.json + listas añadidas). Escribe osm-nuevos.json (candidatos) y osm-stats.json.
import json, sys, os, re, glob, math, unicodedata, collections
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, ROOT + '/tests/v38'); import split
D = os.path.dirname(os.path.abspath(__file__))
def norm(s):
    s = unicodedata.normalize('NFKD', (s or '').lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9 ]+', ' ', s.replace('ß', 'ss')).split()
def toks(s): return set(t for t in norm(s) if len(t) > 1)
items = [s for s, _ in split.load_items()]
ids = set(s['id'] for s in items)
wds = set(s['wd'] for s in items if s.get('wd')) | set(s['id'] for s in items if s['id'][0] == 'Q')
excl = set(); 
for f in ('data/v20-added-20261120.json', 'data/v19-added-20261119.json', 'data/ie-added-20261119.json', 'data/se-added-20261119.json'):
    try:
        j = json.load(open(ROOT + '/' + f))
        for e in j.get('excluded', []) or []: excl.add(e['id'])
    except Exception as e: print('excl', f, e)
# alias de ids fusionados (duplicates)
for s in items:
    for k in ('wdx',):
        v = s.get(k)
        if isinstance(v, list): wds.update(v)
G = collections.defaultdict(list); CELL = 0.0006
def cell(la, lo): return (int(math.floor(la / CELL)), int(math.floor(lo / (CELL * 1.4))))
for s in items:
    for la, lo in {(s['la'], s['lo'])} | ({(s['sla'], s['slo'])} if s.get('sla') else set()) | ({(s['dla'], s['dlo'])} if s.get('dla') else set()):
        G[cell(la, lo)].append(s)
def dist(a, b, c, d): return math.hypot((a - c) * 111320, (b - d) * 111320 * math.cos(math.radians(a)))
def near(la, lo, r=30):
    cx, cy = cell(la, lo); out = []
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for s in G.get((cx + i, cy + j), []):
                m = min(dist(la, lo, x, y) for x, y in {(s['la'], s['lo'])} | ({(s['sla'], s['slo'])} if s.get('sla') else set()) | ({(s['dla'], s['dlo'])} if s.get('dla') else set()))
                if m <= r: out.append((m, s))
    return out
byaddr = collections.defaultdict(list)
for s in items:
    if s.get('a'): byaddr[(' '.join(norm(s['a']))[:60], frozenset(toks(s['n'])))].append(s)
def clean_name(t):
    n = t.get('memorial:name') or t.get('name') or t.get('person:name') or ''
    n = re.sub(r'^(stolperstein|stolpersteine|pietra d.inciampo|struikelsteen|pierre d.achoppement|stolpersten|pedra de tropeço|piedra de tropiezo)\s*(für|fur|for|voor|pour|per|til|för|de|do|dla)?[: ]+', '', n.strip(), flags=re.I)
    return n.strip()
stats = collections.Counter(); new = []; GSEEN = set(); reasons = collections.Counter()
for f in sorted(glob.glob(D + '/osm/*.json')):
    j = json.load(open(f)); cc = j['_meta']['cc']
    for el in j['elements']:
        if el['id'] in GSEEN: stats[cc, 'repetido_en_otro_extracto'] += 1; continue
        GSEEN.add(el['id'])
        t = el['tags']; oid = 'n' + str(el['id']); stats[cc, 'osm'] += 1
        if oid in ids: stats[cc, 'ya_id'] += 1; continue
        if oid in excl: stats[cc, 'excluido_antes'] += 1; continue
        q = t.get('subject:wikidata') or t.get('wikidata')
        if q and q in wds and q.startswith('Q'): stats[cc, 'ya_wd'] += 1; continue
        name = clean_name(t); insc = t.get('inscription') or t.get('memorial:text') or ''
        if not name or el.get('lat') is None: stats[cc, 'sin_nombre'] += 1; continue
        nt = toks(name); dup = False
        for m, s in near(el['lat'], el['lon']):
            st = toks(s['n']) | toks(s.get('i'))
            if nt & st or not nt: dup = True; break
        if dup: stats[cc, 'dup_nombre_coord'] += 1; continue
        street = ' '.join(x for x in (t.get('addr:street'), t.get('addr:housenumber')) if x)
        if street and byaddr.get((' '.join(norm(street))[:60], frozenset(nt))): stats[cc, 'dup_dir'] += 1; continue
        # nombre debe estar respaldado por la inscripción si la hay (misma regla que v20: >=50 % de palabras)
        if insc and nt and len(nt & toks(insc)) / len(nt) < 0.5: stats[cc, 'nombre_no_coincide_inscripcion'] += 1; continue
        if not insc and not street and not (t.get('person:date_of_birth') or t.get('addr:city')): stats[cc, 'sin_datos'] += 1; continue
        new.append({'el': el, 'cc': cc}); stats[cc, 'NUEVO'] += 1
json.dump(new, open(D + '/osm-nuevos.json', 'w'), ensure_ascii=False)
tot = collections.defaultdict(dict)
for (cc, k), v in stats.items(): tot[cc][k] = v
json.dump(tot, open(D + '/osm-stats.json', 'w'), ensure_ascii=False, indent=1)
for cc, d in sorted(tot.items()): print(cc, d)
print('candidatos', len(new))
