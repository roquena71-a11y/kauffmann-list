# v47: filas de las listas de Wikipedia (wp-filas.json) contra las placas actuales (mismo criterio que match_osm.py:
# id/imagen, nombre + 30 m, nombre + dirección) y, por prudencia, nombre completo a <=300 m o nombre + calle sin coordenadas.
# Escribe wp-nuevos.json (candidatos con coordenadas), wp-sin-coord.json (candidatos sin coordenadas) y wp-stats.json.
import json, sys, os, re, math, unicodedata, collections
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, ROOT + '/tests/v38'); import split
D = os.path.dirname(os.path.abspath(__file__))
def norm(s):
    s = unicodedata.normalize('NFKD', (s or '').lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9 ]+', ' ', s.replace('ß', 'ss')).split()
STOP = {'geb', 'geborene', 'geb.', 'von', 'van', 'der', 'den', 'de', 'und', 'dr', 'prof', 'la', 'di', 'del', 'le', 'du', 'hier', 'wohnte', 'jg'}
def toks(s): return set(t for t in norm(s) if len(t) > 1 and t not in STOP)
def imgk(f): return ' '.join(norm((f or '').rsplit('.', 1)[0]))
def street(a):
    a = re.split(r'[,(]', a or '')[0]
    t = [x for x in norm(a) if not x.isdigit()]
    s = ' '.join(t)
    return re.sub(r'(strasse|str|straat|ulice|utca|via)$', '', s.replace(' ', '')) if s else ''
items = [s for s, _ in split.load_items()]
IMG = set()
for s in items:
    for k in ('img', 'imgx'):
        v = s.get(k)
        for f in (v if isinstance(v, list) else [v]):
            if isinstance(f, str) and f: IMG.add(imgk(f))
G = collections.defaultdict(list); CELL = 0.003
def cell(la, lo): return (int(math.floor(la / CELL)), int(math.floor(lo / (CELL * 1.5))))
def pts(s): return {(s['la'], s['lo'])} | ({(s['sla'], s['slo'])} if s.get('sla') else set()) | ({(s['dla'], s['dlo'])} if s.get('dla') else set())
for s in items:
    for la, lo in pts(s): G[cell(la, lo)].append(s)
def dist(a, b, c, d): return math.hypot((a - c) * 111320, (b - d) * 111320 * math.cos(math.radians(a)))
def near(la, lo, r):
    cx, cy = cell(la, lo); out = []
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for s in G.get((cx + i, cy + j), []):
                m = min(dist(la, lo, x, y) for x, y in pts(s))
                if m <= r: out.append((m, s))
    return out
byaddr = collections.defaultdict(list); bystreet = collections.defaultdict(list)
for s in items:
    if s.get('a'):
        byaddr[(' '.join(norm(s['a']))[:60], frozenset(toks(s['n'])))].append(s)
        st = street(s['a'])
        if st: bystreet[st].append(s)
# país: el de la vecina más cercana (sin cc = DE en stones.json), salvo región explícita en la plantilla
def cc_of(s): return s.get('cc') or 'DE'
def nearest_cc(la, lo):
    for r in (2000, 15000):
        cx, cy = cell(la, lo); best = None
        k = int(r / 300) + 1
        for i in range(-k, k + 1):
            for j in range(-k, k + 1):
                for s in G.get((cx + i, cy + j), []):
                    m = dist(la, lo, s['la'], s['lo'])
                    if best is None or m < best[0]: best = (m, s)
        if best and best[0] <= r: return cc_of(best[1])
    return None
IN = os.environ.get('WP_IN', D + '/wp-filas.json'); SUF = os.environ.get('WP_SUF', '')   # v47: WP_IN/WP_SUF para las filas geocodificadas (wp-geo-*.json)
data = json.load(open(IN))
PAGECC = {}
_pc = collections.defaultdict(collections.Counter)
for r in data['rows']:
    if r.get('rcc'): _pc[r['wp']][r['rcc']] += 1
for k, c in _pc.items(): PAGECC[k] = c.most_common(1)[0][0]
def langcc(r):
    L, t = r['wp'].split(':', 1)
    if L == 'nl': return 'BE' if re.search(r'Vlaanderen|Wallonië|Brussel|België|Antwerpen|Gent|Luik|Leuven', t) else 'NL'
    return {'cs': 'CZ', 'it': 'IT', 'hu': 'HU'}.get(L)
stats = collections.Counter(); new = []; nocoord = []
LANGORDER = {'de': 0, 'nl': 1, 'cs': 2, 'it': 3, 'en': 4, 'fr': 5, 'hu': 6}
rows = sorted(data['rows'], key=lambda r: (LANGORDER.get(r['wp'].split(':')[0], 9), 'la' not in r))
def lang(r): return r['wp'].split(':')[0]
BADW = re.compile(r'(?i)\b(hier|viele|jüdische|juedische|kinder|lager|familie|familien|opfer|zwangsarbeit\w*|stolperstein\w*|stolperschwelle|unbekannt|ermordet|deportiert|gedenk\w*|ehepaar|geschwister|brüder|schwestern|wohnte|lebte|woonde|zde|qui|abitava|ospedale|casa|krankenhaus|hospital|heim|schule|kloster|synagoge|campo|ghetto|befand|psichiatrico|anstalt|here|arrested|lived|was|deported)\b')
def clean_name(n):
    n = re.sub(r'\s*\((?:Jahrgang|Jg\.?|geb\.?|\*)\s*\d{4}\)', '', n)
    n = re.split(r',\s|\s\(|\s[–-]\s|;', n)[0]
    n = re.sub(r'\s+(?:geb\.|geborene|verh\.|verw\.|gesch\.)\s.*$', '', n)
    n = re.split(r'\(|\s/\s', n)[0]
    PART = {'van', 'de', 'der', 'den', 'von', 'zu', 'da', 'di', 'del', 'della', 'la', 'le', 'ten', 'ter', 'op', 'het', "'t", 'du', 'y', 'e', 'dos', 'das', 'vom', 'zum', 'in', 'tot', 'dei', 'des'}
    out = []
    for w in n.split():
        if w[:1].islower() and w.lower() not in PART and not re.fullmatch(r'[a-z]{1,4}\.', w): break
        out.append(w)
    while out and (out[-1].lower() in PART or len(out[-1].strip('.')) <= 1 or re.fullmatch(r'[a-z]{1,4}\.', out[-1])): out.pop()
    n = ' '.join(out)
    n = re.sub(r'\s+', ' ', n).strip(" .,;:'\"*†")
    if n.isupper() and len(n) > 3: n = ' '.join(w.capitalize() if not re.fullmatch(r'[IVX]+\.?', w) else w for w in n.split())
    return n
for r in rows:
    m = re.search(r'\((?:Jahrgang|Jg\.?)\s*(\d{4})\)', r['n'])
    if m and 'b' not in r: r['b'] = m.group(1)
    r['n'] = clean_name(r['n'])
    if len(r['n'].split()) < 2 or BADW.search(r['n']) or not re.match(r'[A-ZÀ-ÞŠŽČŘĽĎŤŇŐŰ]', r['n']) or re.search(r'\d', r['n']):
        stats[lang(r), 'filas'] += 1; stats[lang(r), 'nombre_invalido'] += 1; continue
    L = lang(r); stats[L, 'filas'] += 1
    nt = toks(r['n'])
    if len(nt) < 2 and not (len(nt) == 1 and r.get('i')): stats[L, 'nombre_invalido'] += 1; continue
    if re.search(r'(?i)\b(stolperstein|unbekannt|familie|ehepaar|geschwister|n\.?\s?n\.?)\b', r['n']) and len(nt) < 3: stats[L, 'nombre_invalido'] += 1; continue
    if r.get('img') and imgk(r['img']) in IMG: stats[L, 'dup_imagen'] += 1; continue
    if 'la' in r:
        dup = False
        for m, s in near(r['la'], r['lo'], 300):
            stt = toks(s['n']) | toks(s.get('i'))
            sn = toks(s['n'])
            if m <= 30 and (nt & stt or not nt): dup = 'dup_nombre_30m'; break
            if len(nt & sn) >= 2 or (nt and nt <= sn): dup = 'dup_nombre_300m'; break
        if dup: stats[L, dup] += 1; continue
    if r.get('a') and byaddr.get((' '.join(norm(r['a']))[:60], frozenset(nt))): stats[L, 'dup_dir'] += 1; continue
    st = street(r.get('a'))
    if st and any(len(nt & toks(s['n'])) >= 2 or (nt and nt <= toks(s['n'])) for s in bystreet.get(st, [])): stats[L, 'dup_nombre_calle'] += 1; continue
    if 'la' in r:
        cc = r.get('rcc') or nearest_cc(r['la'], r['lo']) or PAGECC.get(r['wp']) or langcc(r)
        if not cc: stats[L, 'sin_pais'] += 1; continue
        r['cc'] = cc
        new.append(r); stats[L, 'NUEVO'] += 1
    else:
        nocoord.append(r); stats[L, 'nuevo_sin_coord'] += 1
# dedupe interno (misma persona en dos artículos o dos idiomas)
def key(r): return frozenset(toks(r['n']))
kept = []; KG = collections.defaultdict(list)
for r in new:
    k = key(r); c = cell(r['la'], r['lo']); dup = False
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for o in KG.get((c[0] + i, c[1] + j), []):
                if (len(k & key(o)) >= 2 or k == key(o)) and dist(r['la'], r['lo'], o['la'], o['lo']) <= 300: dup = True; break
    if dup: stats[lang(r), 'dup_interno'] += 1; stats[lang(r), 'NUEVO'] -= 1; continue
    KG[c].append(r); kept.append(r)
seen = {(key(r), street(r.get('a'))) for r in kept}; nc = []
for r in nocoord:
    k = (key(r), street(r.get('a')))
    if k in seen: stats[lang(r), 'dup_interno_sin_coord'] += 1; stats[lang(r), 'nuevo_sin_coord'] -= 1; continue
    seen.add(k); nc.append(r)
json.dump(kept, open(D + '/wp-' + SUF + 'nuevos.json', 'w'), ensure_ascii=False)
json.dump(nc, open(D + '/wp-' + SUF + 'sin-coord.json', 'w'), ensure_ascii=False)
tot = collections.defaultdict(dict)
for (L, k), v in stats.items(): tot[L][k] = v
bycc = collections.Counter(r['cc'] for r in kept)
json.dump({'por_idioma': tot, 'nuevos_por_pais': dict(bycc.most_common())}, open(D + '/wp-' + SUF + 'stats.json', 'w'), ensure_ascii=False, indent=1)
for L, d in sorted(tot.items()): print(L, d)
print('nuevos con coord', len(kept), dict(bycc.most_common())); print('sin coord', len(nc))
