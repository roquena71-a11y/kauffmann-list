# v47 pasos 1 y 2: índice «Este día» (cumpleaños: nacimientos con fecha exacta) y rutas a pie de Hamburgo. Datos de data/v38/tiles (los mismos del mapa).
import json, os, re, math, unicodedata, collections
ROOT = '/workspace/kl-v47-mejoras/data'
rows = {}
for f in sorted(os.listdir(ROOT + '/v38/tiles')):
    for r in json.load(open(ROOT + '/v38/tiles/' + f))['stones']: rows.setdefault(r['id'], r)
conf = json.load(open(ROOT + '/date-conflicts-v25.json'))['conflicts']
fold = lambda t: unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().lower()
PREFIX = re.compile(r'^(?:stolperstein|stoperstein)e?\s*(?:[:,\-–]\s*|\s(?:f[üu]r|dedicated\s+to|for)\s+|\s+)(?=\S)', re.I)
COLL = re.compile(r'\bunbekannt|\banonym|\bnamenlos|^\s*n\.?\s*n\.?\s*$|\bunknown\b|^(familie|family|ehepaar|eheleute|geschwister)\b|\b(und|and|sowie)\b|&|\d', re.I)
def name(r):
    n = PREFIX.sub('', re.sub(r'\s+', ' ', r.get('n') or '').strip())
    return '' if (len(n) < 3 or COLL.search(n)) else n
def city(r):
    c = r.get('c') or ''
    if c and not re.match(r'^\d', c): return c
    a = [x.strip() for x in (r.get('a') or '').split(',') if x.strip()]
    t = re.sub(r'^\d{4,5}\s*', '', a[-1]) if a else ''
    return re.sub(r'^\d+[a-z]?\s+', '', t) if not re.fullmatch(r'\d+[a-z]?', t) else (a[0] if a else '')
lo = lambda r: r.get('dlo', r['lo']); la = lambda r: r.get('dla', r['la'])
# ---------- paso 2: «Este día» (cumpleaños) ----------
days = collections.defaultdict(list); seen = set(); skipped = collections.Counter()
for r in rows.values():
    d = r.get('b') or ''
    m = re.match(r'^(\d{4})-(\d\d)-(\d\d)$', d)
    if not m or m.group(2) == '00' or m.group(3) == '00': continue
    if (conf.get(r['id']) or {}).get('birth'): skipped['conflicto'] += 1; continue   # fecha de nacimiento discutida entre fuentes: fuera
    n = name(r)
    if not n: skipped['sin nombre'] += 1; continue
    k = (fold(n), d)
    if k in seen: skipped['duplicado'] += 1; continue
    seen.add(k)
    days[m.group(2) + '-' + m.group(3)].append([r['id'], n, int(m.group(1)), city(r)[:40], round(lo(r), 6), round(la(r), 6)])
os.makedirs(ROOT + '/v47/dias', exist_ok=True)
tot = 0
for mm in range(1, 13):
    pack = {k[3:]: sorted(v, key=lambda x: (x[2], x[1])) for k, v in days.items() if k[:2] == '%02d' % mm}
    tot += sum(len(v) for v in pack.values())
    json.dump({'v': 47, 'kind': 'birth', 'm': mm, 'd': pack}, open(ROOT + '/v47/dias/%02d.json' % mm, 'w'), ensure_ascii=False, separators=(',', ':'))
print('este dia (nacimientos)', tot, dict(skipped), '5.12:', len(days.get('12-05', [])))
# ---------- paso 1: rutas a pie (Hamburgo) ----------
def dist(a, b):
    mid = math.radians((a[1] + b[1]) / 2)
    return math.hypot((a[1] - b[1]) * 111320, (a[0] - b[0]) * 111320 * math.cos(mid))
hh = [r for r in rows.values() if 53.35 < r['la'] < 53.75 and 9.7 < r['lo'] < 10.35 and re.search(r'Hamburg', (r.get('c') or '') + (r.get('a') or ''))]
houses = {}
for r in hh:
    n = name(r)
    if not n: continue
    a = re.sub(r',?\s*\d{5}.*$', '', (r.get('a') or '').split(',')[0] if re.search(r'\d', (r.get('a') or '').split(',')[0]) else ','.join((r.get('a') or '').split(',')[:2])).strip()
    k = fold(a) or (round(r['la'], 4), round(r['lo'], 4))
    h = houses.setdefault(k, {'a': a, 'pts': [], 'ids': [], 'names': [], 'dist': collections.Counter()})
    h['pts'].append((lo(r), la(r))); h['ids'].append(r['id']); h['names'].append(n)
    m = re.search(r'in Hamburg-(St\. ?[A-ZÄÖÜ][\wäöüß]+|[A-ZÄÖÜ][\wäöüß\-]+)', r.get('img') or '')
    if m: h['dist'][m.group(1)] += 1
H = []
for h in houses.values():
    h['p'] = (sum(p[0] for p in h['pts']) / len(h['pts']), sum(p[1] for p in h['pts']) / len(h['pts']))
    H.append(h)
print('hamburg', len(hh), 'casas', len(H))
routes, used, seeds = [], set(), []
LEG_MAX, STOPS, LEN_MAX = 420, 11, 2400
for _ in range(40):
    if len(routes) >= 6: break
    best = None
    for i, h in enumerate(H):
        if i in used or any(dist(h['p'], s) < 1500 for s in seeds): continue
        sc = sum(len(g['ids']) for j, g in enumerate(H) if j not in used and dist(h['p'], g['p']) < 350)
        if not best or sc > best[0]: best = (sc, i)
    if not best: break
    cur = best[1]; path = [cur]; L = 0
    while len(path) < STOPS:
        c = H[cur]['p']
        cand = [(dist(c, g['p']) / (1 + 0.15 * min(len(g['ids']), 6)), j) for j, g in enumerate(H) if j not in used and j not in path and 90 < dist(c, g['p']) < LEG_MAX]
        if not cand: break
        _, nx = min(cand)
        d = dist(c, H[nx]['p'])
        if L + d > LEN_MAX: break
        L += d; path.append(nx); cur = nx
    seeds.append(H[best[1]]['p'])
    if len(path) < 5: continue
    used.update(path)
    dc = collections.Counter()
    for j in path: dc.update(H[j]['dist'])
    stops = []
    for k, j in enumerate(path):
        h = H[j]
        stops.append({'a': h['a'], 'lo': round(h['p'][0], 6), 'la': round(h['p'][1], 6), 'ids': h['ids'], 'n': h['names'],
                      'm': 0 if k == 0 else round(dist(H[path[k - 1]]['p'], h['p']))})
    straight = sum(s['m'] for s in stops)
    routes.append({'id': 'hh%d' % (len(routes) + 1), 'barrio': dc.most_common(1)[0][0] if dc else '', 'calle': stops[0]['a'],
                   'm': straight, 'pie': round(straight * 1.3), 'min': round(straight * 1.3 / 75), 'p': sum(len(s['ids']) for s in stops), 'stops': stops})
json.dump({'v': 47, 'ciudad': 'Hamburg', 'nota': 'Distancia: en línea recta entre placas ×1,3 (aprox. a pie); tiempo a 4,5 km/h, sin contar las paradas.', 'rutas': routes},
          open(ROOT + '/v47/rutas-hamburg.json', 'w'), ensure_ascii=False, separators=(',', ':'))
for r in routes: print(r['id'], r['barrio'], r['calle'], len(r['stops']), 'paradas', r['p'], 'personas', r['pie'], 'm', r['min'], 'min')
