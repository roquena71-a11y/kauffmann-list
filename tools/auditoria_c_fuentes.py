#!/usr/bin/env python3
"""AUDITORÍA C · comprobación contra la fuente de una muestra aleatoria de placas NUEVAS (≥100; por defecto 120, semilla fija anotada).
Cada fila se vuelve a pedir EN VIVO a su fuente y se compara (no se usa la caché del pipeline):
- OSM (id n…; o ref de una fila corroborada): API de OSM /api/0.6/node/<id>.json -> la etiqueta de nombre/inscripción contiene el
  nombre, y la posición está a ≤5 m.
- Wikidata (Q…): Special:EntityData -> la etiqueta/inscripción contiene el nombre; P625 a ≤5 m; o, si la posición es geocodificada,
  la dirección P6375 coincide.
- Wikipedia (wp-…): la versión exacta del artículo (oldid del enlace lb, action=raw) contiene el nombre y la calle de la fila;
  si la posición viene del artículo, las coordenadas aparecen en él (±0,0001°); si viene de BAG/PDOK o Nominatim, se vuelve a
  geocodificar la dirección y debe caer a ≤40 m.
- Datos abiertos municipales: se vuelve a descargar el archivo oficial y la fila (id) debe existir con el mismo nombre y a ≤5 m.
Ritmo: ≤1 consulta/s por servicio, User-Agent propio. Termina con APROBADO (todas verificadas) o NO APROBADO + motivos.
Uso: python3 tools/auditoria_c_fuentes.py [--n 120] [--seed 20261210] [--out informes/auditoria-c.json]"""
import difflib, json, re, os, sys, glob, math, time, random, argparse, unicodedata, urllib.request, urllib.parse, csv, io, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'KauffmannList-audit/0.1 (info@kauffmannlist.com; source check, 1 req/s)'   # solo ASCII: el geoportal de Duisburg responde 4xx a cabeceras con acentos
ap = argparse.ArgumentParser(); ap.add_argument('--n', type=int, default=120); ap.add_argument('--seed', type=int, default=20261210); ap.add_argument('--out'); a = ap.parse_args()
LAST = collections.defaultdict(float)
def get(url, raw=False, host=None):
    h = host or urllib.parse.urlparse(url).netloc
    w = 1.05 - (time.time() - LAST[h])
    if w > 0: time.sleep(w)
    for k in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=90).read(); LAST[h] = time.time()
            return r if raw else json.loads(r)
        except urllib.error.HTTPError as e:
            if e.code in (404, 410): LAST[h] = time.time(); return None
            time.sleep(5 * (k + 1))
        except Exception: time.sleep(5 * (k + 1))
    raise RuntimeError('sin respuesta: ' + url)
def fold(t):
    t = unicodedata.normalize('NFKD', (t or '').lower().replace('ß', 'ss')); return ''.join(c for c in t if not unicodedata.combining(c))
def words(t): return [w for w in re.sub(r'[^a-z0-9]+', ' ', fold(t)).split() if len(w) > 2 and w not in ('geb', 'dr', 'von', 'van', 'der', 'den', 'het', 'prof')]
def has_name(name, text):
    # palabra igual, o misma raíz (≥4 letras; tolera declinaciones: «Josefa Horáka» = «Josef Horák», «Leeraar» ≈ «Leraar» no)
    name = re.split(r'(?i)\b(geb|geborene|roz|rozená|née|nee|born|z domu|verh|verw)\b\.?', name)[0]   # el apellido de soltera no suele estar en el nodo
    w = words(re.sub(r'\(.*?\)', ' ', name)); t = set(re.sub(r'[^a-z0-9]+', ' ', fold(text)).split())
    def m(x): return x in t or any(len(y) >= 4 and (y.startswith(x[:max(4, len(x) - 2)]) or x.startswith(y[:max(4, len(y) - 2)])) for y in t)
    return bool(w) and sum(m(x) for x in w) >= max(1, math.ceil(len(w) * 0.66))
def dm(la, lo, lb, lob): return math.hypot((la - lb) * 111320, (lo - lob) * 111320 * math.cos(math.radians(la)))
# altas
alt = {}
for f in sorted(glob.glob(ROOT + '/_v48/altas/*.json')):
    for k, v in json.load(open(f)).items():
        if isinstance(v, list):
            for i in v: alt[i] = k
js = open(ROOT + '/app3d.js', encoding='utf-8').read()
files = ['data/stones.json'] + re.findall(r"\[\s*'[^']+'\s*,\s*'([^']+)'\s*\]", re.search(r'const addedFiles = \[(.*?)\];', js, re.S).group(1))
recs = {}
for f in files:
    for s in json.load(open(ROOT + '/' + f, encoding='utf-8'))['stones']:
        if s['id'] in alt: recs[s['id']] = s
ids = sorted(recs)
rng = random.Random(a.seed)
# muestra estratificada: al menos min(10, n) de cada fuente, el resto al azar
by = collections.defaultdict(list)
for i in ids: by[recs[i].get('src')].append(i)
sample = []
for k, v in sorted(by.items()): sample += rng.sample(v, min(10, len(v)))
rest = [i for i in ids if i not in set(sample)]
sample += rng.sample(rest, max(0, min(len(rest), a.n - len(sample))))
OPEN = {}
def opendata(src):
    """Vuelve a descargar el archivo oficial del portal (no la caché) y lo lee con el mismo lector de columnas."""
    if src in OPEN: return OPEN[src]
    import tempfile, subprocess
    reg = {x['key']: x for x in json.load(open(ROOT + '/_v48/opendata_sources.json'))}
    key = src.replace('48', ''); x = reg[key]
    tmp = tempfile.mkdtemp(prefix='audc-'); p = '%s/%s.%s' % (tmp, key, x['fmt'])
    b = subprocess.run(['curl', '-sL', '--fail', '-m', '180'] + (['-k'] if x.get('insecure') else []) + ['-A', UA, x['url']], capture_output=True, check=True).stdout
    open(p, 'wb').write(b)
    sys.path.insert(0, ROOT + '/_v48'); import build_opendata48 as B
    B.RAW = tmp
    OPEN[src] = {r['id']: r for r in B.GEN[key]()}
    return OPEN[src]
def check(s):
    i = s['id']; src = s.get('src'); n = s.get('n') or ''
    if s.get('ref'):   # fila de Wikipedia situada por un nodo/ítem corroborador
        pass
    if re.fullmatch(r'n\d+', i) or (str(s.get('geo')).startswith('osm-node')):
        nid = (str(s['geo']).split(':')[1] if str(s.get('geo')).startswith('osm-node') else i)[1:]
        j = get(f'https://api.openstreetmap.org/api/0.6/node/{nid}.json')
        if not j: return False, 'el nodo OSM %s ya no existe' % nid
        el = j['elements'][0]; t = el.get('tags', {})
        txt = ' '.join(t.get(k, '') for k in ('name', 'memorial:name', 'person:name', 'inscription', 'memorial:text'))
        if not has_name(n, txt): return False, 'nombre «%s» no está en el nodo (%s)' % (n, txt[:80])
        d = dm(s.get('sla', s['la']), s.get('slo', s['lo']), el['lat'], el['lon'])
        if d > 5: return False, 'posición a %.0f m del nodo' % d
        if str(s.get('geo')).startswith('osm-node'): return check_wp(s, coords=False)
        return True, 'OSM nodo %s: nombre y posición (%.1f m)' % (nid, d)
    if re.fullmatch(r'Q\d+', i) or str(s.get('geo')).startswith('wikidata-p625'):
        q = str(s['geo']).split(':')[1] if str(s.get('geo')).startswith('wikidata-p625') else i
        j = get(f'https://www.wikidata.org/wiki/Special:EntityData/{q}.json')
        if not j: return False, 'el ítem %s ya no existe' % q
        e = j['entities'][q]; lab = ' '.join(v['value'] for v in e.get('labels', {}).values())
        c = e.get('claims', {})
        ins = ' '.join(x['mainsnak'].get('datavalue', {}).get('value', {}).get('text', '') for x in c.get('P1684', []))
        if not has_name(n, lab + ' ' + ins): return False, 'nombre «%s» no está en %s' % (n, q)
        if s.get('geo') in ('nominatim-address', 'pdok-bag') and not s.get('ref'):
            adr = ' '.join(x['mainsnak'].get('datavalue', {}).get('value', '') for x in c.get('P6375', []) if isinstance(x['mainsnak'].get('datavalue', {}).get('value'), str))
            st = words(re.split(r'\d', s.get('a') or '')[0])
            if not st or not all(w in words(adr) for w in st): return False, 'la dirección «%s» no coincide con P6375 «%s»' % (s.get('a'), adr)
            return True, 'Wikidata %s: nombre y dirección P6375 (posición geocodificada)' % q
        p = [x['mainsnak']['datavalue']['value'] for x in c.get('P625', []) if 'datavalue' in x['mainsnak']]
        if not p: return False, '%s sin P625' % q
        d = min(dm(s.get('sla', s['la']), s.get('slo', s['lo']), v['latitude'], v['longitude']) for v in p)
        if d > 5: return False, 'posición a %.0f m de P625' % d
        if str(s.get('geo')).startswith('wikidata-p625'): return check_wp(s, coords=False)
        return True, 'Wikidata %s: nombre y P625 (%.1f m)' % (q, d)
    if i.startswith('wp-'): return check_wp(s, coords=not s.get('geo'))
    if src in SOCIOS: return check_socio(s)
    return check_open(s)
# v48: fuentes con PERMISO escrito (_v48/socios/fuentes.json): se vuelve a leer EN VIVO el mapa público del titular
SOCIOS = {c['key']: c for c in json.load(open(ROOT + '/_v48/socios/fuentes.json', encoding='utf-8'))}
SOCROWS = {}
def socio_rows(src):
    if src in SOCROWS: return SOCROWS[src]
    import tempfile
    sys.path.insert(0, ROOT + '/_v48/socios'); tmp = tempfile.mkdtemp(prefix='audc-soc-')
    if src == 'muenchen':
        import fuente_muenchen as F
        F.RAW = tmp; F.FETCH = True
        SOCROWS[src] = {'mu-' + k: dict(n=v['n'], la=v['la'], lo=v['lo'], a=v['a'], estado=v['status']) for k, v in F.markers().items()}
    else:
        raise RuntimeError('fuente con permiso sin comprobación en vivo: ' + src)
    return SOCROWS[src]
def check_socio(s):
    src = s.get('src')
    try: rows = socio_rows(src)
    except Exception as e: return False, 'no se pudo volver a leer %s: %s' % (src, e)
    r = rows.get(s['id'])
    if not r: return False, 'el id %s ya no está en el mapa público de %s' % (s['id'], src)
    if not has_name(s.get('n') or '', r.get('n') or ''): return False, 'nombre distinto en %s: «%s»' % (src, r.get('n'))
    if (SOCIOS[src].get('estado_ok') or [r.get('estado')])[0] != r.get('estado') and r.get('estado') not in (SOCIOS[src].get('estado_ok') or []): return False, 'estado en la fuente: %s' % r.get('estado')
    d = dm(s['la'], s['lo'], r['la'], r['lo'])
    if d > 5: return False, 'posición a %.0f m de la del mapa del titular' % d
    return True, '%s (permiso): %s con el mismo nombre, estado y posición (%.1f m)' % (src, s['id'], d)
def check_wp(s, coords=True):
    m = re.search(r'https://(\w+)\.wikipedia\.org/w/index\.php\?title=([^&]+)&oldid=(\d+)', s.get('lb') or '')
    if not m: return False, 'sin enlace a la versión del artículo'
    txt = get(f'https://{m[1]}.wikipedia.org/w/index.php?title={m[2]}&oldid={m[3]}&action=raw', raw=True).decode('utf-8')
    if not has_name(s.get('n') or '', txt): return False, 'nombre «%s» no aparece en la versión %s' % (s.get('n'), m[3])
    st = words(re.split(r'\d', (s.get('a') or '').split(',')[-1] if re.match(r'^[A-Z][a-z]+ del|^\D+,\s', s.get('a') or '') and False else re.split(r'\d', s.get('a') or '')[0])[0]) if s.get('a') else []
    if st and not all(w in set(re.sub(r'[^a-z0-9]+', ' ', fold(txt)).split()) for w in st): return False, 'la calle «%s» no aparece en la versión %s' % (s.get('a'), m[3])
    if coords:
        la, lo = s.get('sla', s['la']), s.get('slo', s['lo'])
        nums = [float(x) for x in re.findall(r'(?<![\d.])(\d{1,2}\.\d{3,})(?![\d])', txt)]
        ok = any(abs(x - la) <= 0.00011 for x in nums) and any(abs(x - lo) <= 0.00011 for x in nums)
        if not ok:
            # coordenadas en grados/minutos/segundos u otro formato: se acepta si la plantilla {{Coordinate|NS=..|EW=..}} da lo mismo
            dms = re.findall(r'NS\s*=\s*([\d./]+)[^|}]*\|\s*EW\s*=\s*([\d./]+)', txt)
            def dec(v):
                p = [float(x) for x in v.split('/') if x]; return p[0] + (p[1] / 60 if len(p) > 1 else 0) + (p[2] / 3600 if len(p) > 2 else 0)
            ok = any(dm(la, lo, dec(x), dec(y)) <= 15 for x, y in dms)
        if not ok: return False, 'las coordenadas %.5f,%.5f no aparecen en la versión %s' % (la, lo, m[3])
        return True, 'Wikipedia %s oldid %s: nombre, calle y coordenadas' % (m[1], m[3])
    if s.get('geo') == 'pdok-bag':
        q = s.get('a') + ', ' + (s.get('c') or '')
        j = get('https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?' + urllib.parse.urlencode({'q': re.sub(r'(\d+)\s*[-‑]?\s*(?:I{1,3}|IV|hs|huis|bg|boven|zw|rood|bis)\b\.?', r'\1', s.get('a')) + ' ' + (s.get('c') or ''), 'fq': 'type:adres', 'rows': 1, 'fl': 'centroide_ll,weergavenaam'}))
        _m0 = re.match(r'\s*([^\d,()]+?)\s+(\d+)', s.get('a') or '')
        if _m0 and s.get('c'):   # v48: la casa EXACTA (calle + número + localidad) con una consulta limpia; «55-100» no es «100»
            _q2 = '%s %s %s' % (_m0.group(1).strip(), _m0.group(2), s['c'])
            _j2 = get('https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?' + urllib.parse.urlencode({'q': _q2, 'fq': 'type:adres', 'rows': 5, 'fl': 'centroide_ll,weergavenaam'}))
            _ex = [d_ for d_ in (_j2 or {}).get('response', {}).get('docs', []) if re.match(r'%s %s[,\s]' % (re.escape(_m0.group(1).strip()), _m0.group(2)), d_['weergavenaam'], re.I) and fold(d_['weergavenaam']).endswith(fold(s['c']))]
            if _ex: j = {'response': {'docs': _ex}}
        docs = (j or {}).get('response', {}).get('docs', [])
        if not docs: return False, 'PDOK no encuentra «%s»' % q
        mm = re.match(r'POINT\(([-\d.]+) ([-\d.]+)\)', docs[0]['centroide_ll']); d = dm(s['la'] if not s.get('sla') else s['sla'], s['lo'] if not s.get('slo') else s['slo'], float(mm[2]), float(mm[1]))
        if d > 40: return False, 'BAG/PDOK sitúa «%s» a %.0f m' % (docs[0]['weergavenaam'], d)
        _st = lambda t: re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', re.split(r'\d', t or '')[0].lower()).encode('ascii', 'ignore').decode())
        if _st(s.get('a')) and difflib.SequenceMatcher(None, _st(s.get('a')), _st(docs[0]['weergavenaam'])).ratio() < 0.85: return False, 'BAG/PDOK devuelve otra calle: «%s»' % docs[0]['weergavenaam']
        return True, 'Wikipedia %s oldid %s: nombre y calle; posición BAG/PDOK (%.0f m)' % (m[1], m[3], d)
    if s.get('geo') == 'nominatim-address':
        j = get('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': s.get('a') + ((', ' + s['c']) if s.get('c') and s['c'] not in s.get('a', '') else ''), 'format': 'jsonv2', 'limit': 1}))
        if not j: return False, 'Nominatim no encuentra «%s»' % s.get('a')
        d = dm(s.get('sla', s['la']), s.get('slo', s['lo']), float(j[0]['lat']), float(j[0]['lon']))
        if d > 40: return False, 'Nominatim sitúa «%s» a %.0f m' % (s.get('a'), d)
        return True, 'Wikipedia %s oldid %s: nombre y calle; posición Nominatim (%.0f m)' % (m[1], m[3], d)
    return True, 'Wikipedia %s oldid %s: nombre y calle (posición de %s comprobada aparte)' % (m[1], m[3], s.get('geo'))
def check_open(s):
    src = s.get('src')
    try: rows = opendata(src)
    except Exception as e: return False, 'no se pudo volver a descargar %s: %s' % (src, e)
    r = rows.get(s['id'])
    if not r: return False, 'el id %s no está en el archivo oficial de %s' % (s['id'], src)
    if not has_name(s.get('n') or '', r.get('n') or ''): return False, 'nombre distinto en %s: «%s»' % (src, r.get('n'))
    d = dm(s.get('sla', s['la']), s.get('slo', s['lo']), r['la'], r['lo'])
    if d > 5: return False, 'posición a %.0f m de la del archivo oficial' % d
    return True, '%s: fila %s con el mismo nombre y posición (%.1f m)' % (src, s['id'], d)
res = []; FAIL = []
for k, i in enumerate(sample):
    s = recs[i]
    try: ok, why = check(s)
    except Exception as e: ok, why = False, 'error: %s' % e
    res.append({'id': i, 'src': s.get('src'), 'cc': s.get('cc'), 'n': s.get('n'), 'a': s.get('a'), 'geo': s.get('geo'), 'ok': ok, 'detalle': why})
    print('%3d %s %-14s %-10s %s | %s' % (k + 1, '✓' if ok else '✗', i, s.get('src'), s.get('n'), why), flush=True)
    if not ok: FAIL.append('%s (%s): %s' % (i, s.get('n'), why))
v = 'NO APROBADO' if FAIL or len(sample) < 100 else 'APROBADO'
if len(sample) < 100: FAIL.append('muestra de %d < 100' % len(sample))
out = {'semilla': a.seed, 'altas': len(ids), 'muestra': len(sample), 'por_fuente': dict(collections.Counter(r['src'] for r in res)), 'verificadas': sum(r['ok'] for r in res), 'filas': res, 'fallos': FAIL, 'veredicto': v}
if a.out: json.dump(out, open(a.out, 'w'), ensure_ascii=False, indent=1)
print(f'Muestra {len(sample)} de {len(ids)} altas (semilla {a.seed}); verificadas {out["verificadas"]}')
for f in FAIL: print('  ✗', f)
print('AUDITORÍA C (fuentes):', v)
sys.exit(1 if FAIL else 0)
