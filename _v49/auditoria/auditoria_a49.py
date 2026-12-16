#!/usr/bin/env python3
"""Auditoría A v49 — datos y licencias. Independiente del código de alta (no importa build49/escribir49): relee las fuentes
crudas, los archivos de datos de HEAD y los de v48 (9195d27bc) y comprueba recuentos, coordenadas, campos, inscripciones,
duplicados (con un emparejador difuso propio, difflib) y licencias. Sale con código 1 si algo falla."""
import json, os, re, sys, subprocess, math, difflib, unicodedata, csv, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(ROOT)
V48 = '9195d27bc'
F = []; OK = []
def ok(c, msg): (OK if c else F).append(msg); print(('OK   ' if c else 'FALLA ') + msg, flush=True)
def git_json(rev, path):
    r = subprocess.run(['git', 'show', '%s:%s' % (rev, path)], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None
def fold(s):
    s = unicodedata.normalize('NFKD', (s or '').lower().replace('ß', 'ss')).encode('ascii', 'ignore').decode()
    return ' '.join(re.sub(r'[^a-z ]', ' ', s).split())
def dm(a, b): return math.hypot((a['la'] - b['la']) * 111320, (a['lo'] - b['lo']) * 111320 * math.cos(math.radians(a['la'])))
alt = json.load(open('_v49/altas/v49.json')); NEW = {x for v in alt.values() for x in v}
FILES = {'kiel': 'data/kiel-added-20261216.json', 'wesel': 'data/wesel-added-20261216.json', 'moers': 'data/moers-added-20261121.json', 'krefeld': 'data/krefeld-added-20261121.json'}
st = json.load(open('_v49/nuevos49/stats.json'))
# 1. balance de cada fuente
for k, v in st.items():
    parts = sum(n for c, n in v.items() if c != 'filas' and not c.startswith('de_ellas'))
    ok(parts == v['filas'], 'balance %s: %d filas = %d clasificadas (nuevas %d)' % (k, v['filas'], parts, v.get('NUEVO', 0)))
ok(sum(len(v) for v in alt.values()) == 72 and sum(v.get('NUEVO', 0) for v in st.values()) == 72, 'altas v49 = 72 = suma de NUEVO')
# 2. archivos de datos: altas presentes una vez, viejas intactas
allnew = {}
for k, f in FILES.items():
    cur = json.load(open(f)); old = git_json(V48, f)
    ids_cur = [s['id'] for s in cur['stones']]
    ok(len(ids_cur) == len(set(ids_cur)), '%s: ids únicos (%d)' % (f, len(ids_cur)))
    ok(cur['meta']['count'] == len(cur['stones']), '%s: meta.count = %d' % (f, len(cur['stones'])))
    oldm = {s['id']: s for s in (old['stones'] if old else [])}
    ch = [s['id'] for s in cur['stones'] if s['id'] in oldm and s != oldm[s['id']]]
    ok(not ch, '%s: 0 placas de v48 modificadas (%d anteriores)' % (f, len(oldm)))
    added = [s for s in cur['stones'] if s['id'] not in oldm]
    ok({s['id'] for s in added} == set(alt[k]), '%s: altas = lista v49 (%d)' % (f, len(added)))
    for s in added: allnew[s['id']] = s
# resto de data/: idéntico a v48
chg = subprocess.run(['git', 'diff', '--name-only', V48, 'HEAD', '--', 'data/stones.json', 'data/*-added-*.json', 'data/align-v24.json'], capture_output=True, text=True).stdout.split()
ok(sorted(chg) == sorted(FILES.values()), 'solo cambian los 4 archivos de datos previstos (stones.json, align-v24 y demás intactos): %s' % chg)
# 3. «???» y «Ł» intactos
def cnt(rev):
    n1 = n2 = 0
    for f in ['data/stones.json'] + sorted(glob.glob('data/*-added-*.json')):
        t = subprocess.run(['git', 'show', '%s:%s' % (rev, f)], capture_output=True, text=True).stdout if rev else open(f, encoding='utf-8').read()
        n1 += t.count('???'); n2 += t.count('Ł')
    return n1, n2
a48, ahead = cnt(V48), cnt(None)
newq = sum(json.dumps(s, ensure_ascii=False).count('???') for s in allnew.values()); newl = sum(json.dumps(s, ensure_ascii=False).count('Ł') for s in allnew.values())
ok(ahead == (a48[0] + newq, a48[1] + newl), '«???» y «Ł» en los datos: v48 %s, ahora %s (altas aportan %d/%d)' % (a48, ahead, newq, newl))
# 4. campos y coordenadas frente a la fuente cruda
ALLOWED = {'id', 'la', 'lo', 'n', 'a', 'c', 'cd', 'cc', 'b', 'd', 'laid', 'lb', 'w', 'ah', 'src', 'lic', 'dla', 'dlo'}
raw = {}
for x in json.load(open('_v49/raw/kiel-wfs-20260720.geojson'))['features']: raw['ki-%s' % x['properties']['OBJECTID']] = x
for k, pre in (('moers', 'mo-'), ('krefeld', 'kr-')):
    for x in json.load(open('_v49/raw/%s-20261216.geojson' % k))['features']: raw[pre + str(x['id']).split('.')[-1]] = x
for x in json.load(open('_v49/raw/wesel-20261216.geojson', encoding='utf-8-sig'))['features']: raw['we-%s' % x['properties']['datensatznummer']] = x
bad_f = [i for i, s in allnew.items() if set(s) - ALLOWED]; ok(not bad_f, 'altas solo con campos permitidos (sin inscripción, biografía ni foto): %s' % bad_f[:5])
bad_c = [i for i, s in allnew.items() if abs(s['la'] - raw[i]['geometry']['coordinates'][1]) > 1e-7 or abs(s['lo'] - raw[i]['geometry']['coordinates'][0]) > 1e-7]
ok(not bad_c, 'la/lo de las 72 altas = coordenada de la fuente (±1e-7°): %s' % bad_c[:5])
mv = max(dm(s, {'la': s.get('dla', s['la']), 'lo': s.get('dlo', s['lo'])}) for s in allnew.values())
ok(mv <= 24.7, 'posición de dibujo a ≤24,7 m de la registrada (máx %.2f m)' % mv)
def src_name(i):
    p = raw[i]['properties']
    if i.startswith('ki-'): return re.sub(r'^Stolperstein für ', '', p['Titel']).strip()
    if i.startswith('we-'):
        a, b = [x.strip() for x in p['name'].split(',', 1)]; return '%s %s' % (b, a)
    return '%s %s' % (p['VORNAMEN'].strip(), p['NACHNAME'].strip())
bad_n = []
for i, s in allnew.items():
    base = fold(re.sub(r'\(\d+\)', '', src_name(i))).split(); got = fold(s['n'].split(', geb.')[0]).split()
    if base != got: bad_n.append((i, s['n'], src_name(i)))
ok(not bad_n, 'nombre de cada alta = nombre de la fuente (solo se quita «(2)» de Wesel y se añade «, geb.» de su campo): %s' % bad_n[:5])
# 5. duplicados: emparejador difuso propio contra el mapa base (sin altas v49) e incluidas las retiradas
sys.path.insert(0, ROOT + '/tests/v38'); import split
base = [s for s, _ in split.load_items() if s['id'] not in NEW]
ret = []
for f in glob.glob('_v48/limpieza/retiradas-*.json'):
    for x in json.load(open(f)):
        r = x.get('registro') or {}
        if 'la' in r: ret.append(r)
man = json.load(open('_v49/revision-manual.json'))
flag = []
for i, s in allnew.items():
    sn = fold(s['n'].split(', geb.')[0]); toks = sn.split(); sur = toks[-1] if toks else ''
    for o in base + ret:
        if abs(o['la'] - s['la']) > 0.002 or abs(o['lo'] - s['lo']) > 0.003: continue
        d = dm(s, o)
        if d > 150: continue
        on = fold((o.get('n') or '').split('geb')[0]); ot = on.split()
        if not ot: continue
        r = difflib.SequenceMatcher(None, sn, on).ratio()
        same_first = toks and ot and toks[0][:3] == ot[0][:3]
        if r >= 0.8 or (sur and sur in ot and same_first):
            flag.append((i, s['n'], o['id'], o.get('n'), round(d), round(r, 2)))
expected = {i for i, v in man.items() if v.get('readmitir')}
unexp = [f for f in flag if f[0] not in expected]
for f in flag: print('     posible:', f)
ok(not unexp, 'emparejador difuso propio: 0 duplicados posibles entre las 72 altas salvo las readmitidas documentadas (%d marcadas: %s)' % (len(flag), sorted({f[0] for f in flag})))
# los duplicados de la revisión manual siguen fuera
ok(not (set(man) - expected) & NEW, 'los %d casos de revisión manual (duplicados/dudosa) no están en el mapa' % len(set(man) - expected))
retid = {r.get('id') for r in ret}
ok(not ((NEW - expected) & retid), 'ninguna alta es un id retirado en la limpieza')
# 6. Kiel: kiel.de (270 filas raspadas) = conjunto oficial
off = {fold(re.sub(r'^Stolperstein für ', '', x['properties']['Titel'])) for x in json.load(open('_v49/raw/kiel-wfs-20260720.geojson'))['features']}
p = '/workspace/stolpersteine-kiel/kiel_de_stolpersteine_scrape.csv'
if os.path.exists(p):
    sc = {fold(r['name']) for r in csv.DictReader(open(p, encoding='utf-8'), delimiter=';')}
    ok(sc == off, 'Kiel: los 270 nombres de kiel.de = los 270 del conjunto oficial (diferencia %d/%d)' % (len(sc - off), len(off - sc)))
# 7. licencias
def lic(f): return ' '.join(re.findall(r'<gmd:otherConstraints>\s*<gco:CharacterString>(.*?)</gco:CharacterString>', open('_v49/raw/' + f, encoding='utf-8').read(), re.S))
for k in ('moers', 'krefeld', 'xanten', 'erkrath', 'wesel'):
    ok('Datenlizenz Deutschland – Zero – Version 2.0' in lic('iso-%s.xml' % k), 'licencia %s en su ISO 19139: dl-de/zero-2-0' % k)
ok('nur nach Rücksprache' in lic('iso-bottrop.xml') and not glob.glob('data/bottrop*'), 'Bottrop: «Nutzung nur nach Rücksprache» → no importado')
ki = json.load(open(FILES['kiel']))['meta']; we = json.load(open(FILES['wesel']))['meta']
ok('CC BY 4.0' in ki['license'] and 'Stadtarchiv Kiel' in ' '.join(ki['attribution']) and ki['license_url'].endswith('/by/4.0/'), 'Kiel: CC BY 4.0 + atribución Stadtarchiv Kiel en meta')
ok('Zero' in we['license'] and 'Stadt Wesel' in ' '.join(we['attribution']), 'Wesel: dl-de/zero-2-0 + atribución en meta')
js = open('app3d.js', encoding='utf-8').read()
ok("kiel: { label: 'Landeshauptstadt Kiel, Stadtarchiv Kiel, Stolpersteine in Kiel (CC BY 4.0)'" in js and "wesel: { label: 'Stadt Wesel" in js, 'ficha del mapa: etiqueta de fuente y licencia para Kiel y Wesel')
L = open('LICENCIAS.md', encoding='utf-8').read(); ok('## Fuentes añadidas en v49' in L and 'Stolpersteine in Kiel' in L and 'Wesel' in L, 'LICENCIAS.md: sección v49')
fam = json.load(open('pipeline/families.json'))['families']
ok(any('Kiel' in a for a in fam['cc-by-4']['attribution']) and any('Wesel' in a for a in fam['dl-de-zero']['attribution']), 'familias de licencia: Kiel en cc-by-4, Wesel en dl-de-zero (no se mezclan familias)')
ok(all(s['lic'] == ('CC-BY-4.0' if i.startswith('ki-') else 'dl-de-zero') for i, s in allnew.items()), 'campo lic correcto en cada alta')
tot = len(split.load_items()); ok(tot == 103599, 'total de registros del mapa: %d (= 103.527 + 72)' % tot)
print('\nRESUMEN A: %d OK, %d FALLAS' % (len(OK), len(F)))
sys.exit(1 if F else 0)
