#!/usr/bin/env python3
"""v52 — comprobación permanente de las lámparas (data/lamparas/: index.json, c/<ciudad>.json, buscar/<letra>.json). Determinista.

Implementación INDEPENDIENTE del generador (tools/lamparas_v52.py): otra normalización de nombres, distancias con haversine,
rejilla métrica propia. Con los datos del repositorio (siempre):
  1. formato: solo id (Q-id), n, b, d, la, lo, h (+ r = barrio de Wikidata, opcional; + t = 'n' si es lámpara de nacimiento);
     meta.n = lámparas, meta.nn = lámparas de nacimiento; índice = archivos
  2. licencias: personas CC0 (Wikidata); ancla ODbL (OSM) o CC0 (Wikidata P625); ninguna fuente prohibida en ningún archivo
  3. ninguna lámpara a < 60 m (en planta) de cualquier placa del mapa (posición de datos y de dibujo)
  4. cada persona una sola vez: 0 Q-ids repetidos entre ciudades; lámparas de ciudades distintas a ≥ 7,9 m
  5. ninguna persona con placa: Q-id de la placa, o nombre completo normalizado + año de nacimiento (search.json y datos)
  6. ninguna persona excluida por el generador (campo, incierto, duplicado, nacimiento en campo o Westerbork, muerte ≥ 1946…)
     en los datos (_v52/lamparas-informe.json); ninguna lámpara de nacimiento con el mismo nombre y año que otra lámpara
  7. Praga es UNA ciudad (Q1085): ningún distrito de Praga (Praha I…XXII, Prag 1…, Vinohrady…) como ciudad aparte;
     ningún nombre de ciudad repetido
  8. el índice de búsqueda contiene a cada persona en la letra de cada palabra de su nombre, con su ciudad y fechas, y nada más
  9. lámparas alrededor de su ancla (≤ r_max + 1 m, r_max ≤ 1.500 m); tamaños (índice ≤ 600 KB, búsqueda ≤ 1,5 MB por letra)
 10. textos de la placa digital («Vivió en» / «Wohnte in» / «Lived in», «la lámpara marca la ciudad, no la casa»; «Nació en» /
     «Geboren in» / «Born in», «la lámpara marca su ciudad de nacimiento, no su casa»); resultados al final
Si están en la máquina (puerta de calidad local), además, con las fuentes CC0 originales:
 11. cada persona está en la lista CC0 de Wikidata (pool.jsonl o los ítems nuevos de wd-nuevos.sqlite) y ninguna residencia suya
     (P551) es un campo, gueto, lager o asilo; lámpara de nacimiento: sin ninguna residencia, ningún P19 en un campo ni en
     Westerbork, muerte < 1946
 12. ninguna persona marcada «incierto» o «possible_duplicate_of» en audits-kl/inventario/inventario-sin-placa.csv
"""
import csv
import glob
import json
import math
import os
import re
import sqlite3
import sys
import unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
TODO = os.environ.get('KL_WD_TODO', '/workspace/sin-direccion-analisis/todo')
INV = os.environ.get('KL_INVENTARIO', '/workspace/audits-kl/inventario/inventario-sin-placa.csv')
NUEVOS = os.environ.get('KL_WD_NUEVOS', '/workspace/kl-seis-millones/wd-nuevos.sqlite')
V59 = os.environ.get('KL_WD_V59', '/workspace/v59-wikidata-cc0/wd-v59.sqlite')
FAIL = []
FORBID = re.compile(r'holocaust\.cz|holocaustcz|joods|oorlogsbronnen|ushmm|arolsen|yad ?vashem', re.I)


def bad(msg):
    FAIL.append(msg)
    print('FALLA:', msg)


def hav(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(a))


def key(name):
    t = unicodedata.normalize('NFD', (name or '').lower().replace('ß', 'ss'))
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return ' '.join(re.findall(r'[a-z]+', t))


def js_words(name):           # como nrm() de lamparas.js
    t = unicodedata.normalize('NFD', name or '')
    t = ''.join(c for c in t if not ('\u0300' <= c <= '\u036f')).lower().replace('ß', 'ss')
    return re.sub(r'[^a-z0-9]+', ' ', t).split()


def year(rec):
    m = re.search(r'\b(1[89]\d\d)', str(rec.get('b') or ''))
    if m:
        return m.group(1)
    m = re.search(r'(?:JG|GEB|\*)\.?\s*(?:[\d.\s]+?)?\b(1[89]\d\d)\b', str(rec.get('i') or ''), re.I)
    return m.group(1) if m else ''


class Grid:                    # rejilla métrica (celdas de S metros) para buscar vecinos a < S metros
    def __init__(self, S):
        self.S, self.g = S, {}

    def cell(self, la, lo):
        return (math.floor(la * 111320 / self.S), math.floor(lo * 111320 * math.cos(math.radians(la)) / self.S))

    def add(self, la, lo, tag=None):
        self.g.setdefault(self.cell(la, lo), []).append((la, lo, tag))

    def near(self, la, lo):
        i, j = self.cell(la, lo)
        for di in (-1, 0, 1):
            for dj in (-2, -1, 0, 1, 2):          # la celda en longitud cambia algo con la latitud: margen
                yield from self.g.get((i + di, j + dj), ())


def main():
    D = os.path.join(ROOT, 'data', 'lamparas')
    ip = os.path.join(D, 'index.json')
    if not os.path.exists(ip):
        bad('falta data/lamparas/index.json')
        return 1
    if os.path.getsize(ip) > 600_000:
        bad(f'index.json pesa {os.path.getsize(ip)} bytes (> 600 KB)')
    IX = json.load(open(ip, encoding='utf-8'))
    C = IX['ciudades']
    if FORBID.search(open(ip, encoding='utf-8').read()):
        bad('index.json: aparece una fuente no permitida')
    files = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(D, 'c', '*.json')))
    if sorted(e['k'] for e in C) != files:
        bad(f'el índice ({len(C)}) y data/lamparas/c ({len(files)}) no coinciden')
    names = {}
    for e in C:
        names.setdefault(e['c'], []).append(e['k'])
    for n, ks in names.items():
        if len(ks) > 1:
            bad(f'ciudad repetida: {n} {ks}')
    PRAGUE_DIST = re.compile(r'^(praha|prag|prague)\b|vinohrad|žižkov|karlín|smíchov|josefov|libeň|holešovice|nusle|vršovice|bubeneč|dejvice|'
                            r'břevnov|michle|braník|stodůlky|hlubočepy|liboc|suchdol|lysolaje|nebušice|troja|modřany|ruzyně|zbraslav|strašnice', re.I)
    for e in C:
        if e['q'] != 'Q1085' and (PRAGUE_DIST.search(e['c']) or PRAGUE_DIST.search(e.get('en') or '')) and hav(e['la'], e['lo'], 50.0875, 14.4214) < 25000:
            bad(f'distrito de Praga como ciudad aparte: {e["c"]} ({e["q"]})')
    if [e['q'] for e in C].count('Q1085') != 1:
        bad('Praga (Q1085) no es exactamente una ciudad')
    data, seen = {}, {}
    for e in C:
        p = os.path.join(D, 'c', e['k'] + '.json')
        if not os.path.exists(p):
            continue
        raw = open(p, encoding='utf-8').read()
        d = json.loads(raw)
        data[e['k']] = d
        m, L = d['meta'], d['lamps']
        if FORBID.search(raw):
            bad(f'{e["k"]}: aparece una fuente no permitida')
        if m.get('n') != len(L) or e['n'] != len(L):
            bad(f'{e["k"]}: meta.n {m.get("n")} / índice {e["n"]} ≠ {len(L)} lámparas')
        if (m.get('lat'), m.get('lon'), m.get('ciudad_qid')) != (e['la'], e['lo'], e['q']):
            bad(f'{e["k"]}: el ancla del índice no es la de la ciudad')
        lic = m.get('licencia', {})
        if 'CC0' not in lic.get('personas', ''):
            bad(f'{e["k"]}: personas sin licencia CC0')
        anc = lic.get('ancla', '')
        if e.get('a') == 'osm':
            if 'ODbL' not in anc or not re.fullmatch(r'(node|way|relation)/\d+', m.get('ancla', {}).get('osm', '')):
                bad(f'{e["k"]}: ancla OSM sin ODbL u objeto OSM')
        elif 'CC0' not in anc or 'Wikidata' not in anc:
            bad(f'{e["k"]}: ancla de reserva sin Wikidata CC0')
        if m.get('modo') != 'todos' or m.get('clear', 0) < 60:
            bad(f'{e["k"]}: modo o distancia mínima distintos de la v50')
        rmax = m.get('r_max', 0)
        if rmax > 1500:
            bad(f'{e["k"]}: radio {rmax} m > 1.500 m')
        for q in L:
            ks = set(q)
            if not {'id', 'n', 'b', 'd', 'la', 'lo', 'h'} <= ks <= {'id', 'n', 'b', 'd', 'la', 'lo', 'h', 'r', 't'} or q.get('t', 'n') != 'n':
                bad(f'{e["k"]}: claves inesperadas {sorted(q)}')
                break
            if not re.fullmatch(r'Q\d+', q['id']):
                bad(f'{e["k"]}: id no es un Q-id: {q["id"]}')
            if q['id'] in seen:
                bad(f'{e["k"]}: {q["id"]} repetido (también en {seen[q["id"]]})')
            seen[q['id']] = e['k']
            if hav(q['la'], q['lo'], m['lat'], m['lon']) > rmax + 1:
                bad(f'{e["k"]}: {q["id"]} fuera del radio de su ancla')
        nn = sum(1 for q in L if q.get('t') == 'n')
        if m.get('nn', 0) != nn or m.get('nv', len(L)) != len(L) - nn or e.get('nn', 0) != nn:
            bad(f'{e["k"]}: meta.nn/nv o índice nn no coinciden con {nn} lámparas de nacimiento')
    if FAIL:
        return 1
    total = sum(len(d['lamps']) for d in data.values())
    if IX.get('n') != total:
        bad(f'index.n {IX.get("n")} ≠ {total}')
    # placas: posiciones y nombres
    pos, recs = [], []
    for f in ['data/stones.json'] + sorted(glob.glob(os.path.join(ROOT, 'data', '*-added-*.json'))):
        d = json.load(open(os.path.join(ROOT, f) if not os.path.isabs(f) else f, encoding='utf-8'))
        for kk in ('stones', 'items', 'records', 'added'):
            if isinstance(d.get(kk), list):
                recs += [r for r in d[kk] if isinstance(r, dict)]
    for r in recs:
        for a, b in (('la', 'lo'), ('dla', 'dlo')):
            if isinstance(r.get(a), (int, float)) and isinstance(r.get(b), (int, float)):
                pos.append((r[a], r[b]))
    pts = json.load(open(os.path.join(ROOT, 'data/v38/points.json')))
    q0 = pts['q']
    pos += [(pts['pts'][i] / q0, pts['pts'][i + 1] / q0) for i in range(0, len(pts['pts']), 2)] + [(x[1], x[2]) for x in pts['px']]
    srch = json.load(open(os.path.join(ROOT, 'data/v38/search.json')))
    lite = json.load(open(os.path.join(ROOT, 'data/v38/lite.json')))
    # 3. distancia mínima a las placas
    GP = Grid(60.0)
    for a, b in pos:
        GP.add(a, b)
    mind, worst = 1e9, None
    for k, d in data.items():
        for p in d['lamps']:
            for a, b, _ in GP.near(p['la'], p['lo']):
                h = hav(p['la'], p['lo'], a, b)
                if h < mind:
                    mind, worst = h, (k, p['id'])
    if mind < 60:
        bad(f'una lámpara a {mind:.2f} m de una placa ({worst})')
    # 4. lámparas de ciudades distintas
    GL = Grid(8.0)
    for k, d in data.items():
        for p in d['lamps']:
            GL.add(p['la'], p['lo'], k)
    cross = 0
    for k, d in data.items():
        for p in d['lamps']:
            for a, b, t in GL.near(p['la'], p['lo']):
                if t != k and hav(p['la'], p['lo'], a, b) < 7.9:
                    cross += 1
    if cross:
        bad(f'{cross} pares de lámparas de ciudades distintas a < 7,9 m')
    # 5. ninguna persona con placa
    plaque_q = {r['id'] for r in srch_rows(srch) if re.fullmatch(r'Q\d+', r['id'] or '')}
    for r in recs:
        for v in r.values():
            if isinstance(v, str) and re.fullmatch(r'Q\d+', v):
                plaque_q.add(v)
    names = {}
    for r in recs + srch_rows(srch):
        if r.get('n'):
            names.setdefault(key(r['n']), set()).add(year(r))
    dups, qd = [], []
    for k, d in data.items():
        for p in d['lamps']:
            if p['id'] in plaque_q:
                qd.append(p['id'])
            yb = (p['b'] or '')[:4]
            if yb and yb in names.get(key(p['n']), ()):
                dups.append((k, p['id'], p['n'], yb))
    if qd:
        bad(f'{len(qd)} personas con lámpara tienen el Q-id de una placa: {qd[:5]}')
    if dups:
        bad(f'{len(dups)} personas con lámpara ya tienen placa (nombre + año): {dups[:5]}')
    # 5b. lámparas de nacimiento: ninguna otra lámpara con el mismo nombre completo y el mismo año (misma persona, otro Q-id)
    lampnames = {}
    for k, d in data.items():
        for p in d['lamps']:
            lampnames.setdefault((key(p['n']), (p['b'] or '')[:4]), []).append(p['id'])
    twin = [(k, p['id']) for k, d in data.items() for p in d['lamps'] if p.get('t') == 'n' and len(lampnames[(key(p['n']), (p['b'] or '')[:4])]) > 1]
    if twin:
        bad(f'{len(twin)} lámparas de nacimiento con el mismo nombre y año que otra lámpara: {twin[:5]}')
    # 6. excluidas por el generador
    inf = os.path.join(ROOT, '_v52', 'lamparas-informe.json')
    if not os.path.exists(inf):
        bad('falta _v52/lamparas-informe.json')
    else:
        I = json.load(open(inf, encoding='utf-8'))
        ex = set()
        for kk in ('excl_campo', 'excl_incierto', 'excl_dup_placa', 'excl_dup_qid', 'excl_sin_coord', 'excl_nac_campo', 'excl_nac_sin_lugar', 'excl_nac_westerbork',
                   'excl_muerte_1946', 'excl_ya_en_lista', 'excl_sin_nombre', 'excl_no_humano', 'excl_dup_nombre_lampara', 'excl_dup_interno',
                   'excl_nac_fuera_europa', 'excl_res_fuera_europa', 'excl_dup_cdec'):
            ex |= {x[0] for x in I['detalle'][kk]}
        leak = [q for q in seen if q in ex]
        if leak:
            bad(f'{len(leak)} personas excluidas aparecen en las lámparas: {leak[:5]}')
        if I.get('placas_v49') != lite['ndata']:
            bad(f'el informe se hizo con {I.get("placas_v49")} placas, el mapa tiene {lite["ndata"]}')
        if I.get('total_lamparas') != total:
            bad(f'el informe dice {I.get("total_lamparas")} lámparas, los datos {total}')
        for k, d in data.items():
            if I['ciudades'][k]['lamparas'] != len(d['lamps']):
                bad(f'{k}: el informe dice {I["ciudades"][k]["lamparas"]} lámparas, los datos {len(d["lamps"])}')
    # 8. índice de búsqueda
    want = {}
    ci = {e['k']: i for i, e in enumerate(C)}
    for k, d in data.items():
        for p in d['lamps']:
            for w in set(js_words(p['n'])):
                ch = w[0] if 'a' <= w[0] <= 'z' else '0'
                want.setdefault(ch, {})[p['id']] = (p['n'], ci[k], p['b'], p['d'], 1 if p.get('t') == 'n' else None)
    have = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(D, 'buscar', '*.json')))
    if have != sorted(want) or sorted(IX.get('buscar', [])) != sorted(want):
        bad(f'letras del índice de búsqueda {have} ≠ {sorted(want)}')
    for ch in have:
        f = os.path.join(D, 'buscar', ch + '.json')
        if os.path.getsize(f) > 1_500_000:
            bad(f'buscar/{ch}.json pesa {os.path.getsize(f)} bytes (> 1,5 MB)')
        rows = json.load(open(f, encoding='utf-8'))['p']
        got = {r[0]: (r[1], r[2], r[3], r[4], r[5] if len(r) > 5 else None) for r in rows}
        if len(got) != len(rows) or got != want.get(ch, {}) or any(len(r) not in (5, 6) or (len(r) == 6 and r[5] != 1) for r in rows):
            bad(f'buscar/{ch}.json no coincide con las lámparas ({len(rows)} filas, {len(want.get(ch, {}))} esperadas)')
    # 10. textos
    js = open(os.path.join(ROOT, 'lamparas.js'), encoding='utf-8').read()
    for t in ("hereLived:'Vivió en'", "hereLived:'Wohnte in'", "hereLived:'Lived in'", 'la lámpara marca la ciudad, no la casa',
              "hereBorn:'Nació en'", "hereBorn:'Geboren in'", "hereBorn:'Born in'", 'La lámpara marca su ciudad de nacimiento, no su casa',
              'Die Lampe markiert den Geburtsort, nicht das Haus', 'The lamp marks their town of birth, not their house', "l.t === 'n' ? 'hereBorn' : 'hereLived'",
              'Die Lampe markiert die Stadt, nicht das Haus', 'data/lamparas/index.json', "insertAdjacentHTML('beforeend'"):
        if t.lower() not in js.lower():
            bad('lamparas.js no dice: ' + t)
    idxh = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    if not re.search(r'src="lamparas\.js\?v=\d+"', idxh):
        bad('index.html no carga lamparas.js')
    if re.search(r'lamparas/(index|c/|buscar)', idxh):
        bad('index.html precarga datos de lámparas (deben cargarse bajo demanda)')
    # 10b. Fase 0 (A1/H-01/H-07): comprobación INCONDICIONAL de fechas de muerte (< 1933 o >= 1946),
    #      pipeline/suppressed.json en todos los conjuntos de lámparas y ausencia de default_fate.
    supp_path = os.path.join(ROOT, 'pipeline', 'suppressed.json')
    supp_ids = set()
    if not os.path.exists(supp_path):
        bad('falta pipeline/suppressed.json')
    else:
        for sid in (json.load(open(supp_path, encoding='utf-8')).get('ids') or []):
            supp_ids.add(sid)
            if sid.startswith('wd-Q'):
                supp_ids.add(sid[3:])
            elif sid.startswith('Q') and sid[1:].isdigit():
                supp_ids.add('wd-' + sid)
    for cfg_name in ('lamparas_cc0.json', 'cdec_italia.json', 'wo2_personen.json'):
        cfg_p = os.path.join(ROOT, 'pipeline', 'sources', cfg_name)
        if os.path.exists(cfg_p) and 'default_fate' in json.load(open(cfg_p, encoding='utf-8')):
            bad(f'default_fate prohibido sigue presente en pipeline/sources/{cfg_name}')
    for dname in ('lamparas', 'cdec', 'wo2'):
        bad_lt33, bad_ge46, bad_supp = [], [], []
        for fp in sorted(glob.glob(os.path.join(ROOT, 'data', dname, 'c', '*.json'))):
            for p in (json.load(open(fp, encoding='utf-8')).get('lamps') or []):
                pid = str(p.get('id') or '')
                if pid in supp_ids or ('wd-' + pid) in supp_ids:
                    bad_supp.append(pid)
                m = re.search(r'(1[789]\d{2}|20\d{2})', str(p.get('d') or ''))
                if m:
                    dy = int(m.group(1))
                    if dy < 1933:
                        bad_lt33.append((pid, p.get('d')))
                    elif dy >= 1946:
                        bad_ge46.append((pid, p.get('d')))
        if bad_lt33:
            bad(f'data/{dname}: {len(bad_lt33)} lámparas con muerte < 1933: {bad_lt33[:5]}')
        if bad_ge46:
            bad(f'data/{dname}: {len(bad_ge46)} lámparas con muerte >= 1946: {bad_ge46[:5]}')
        if bad_supp:
            bad(f'data/{dname}: {len(bad_supp)} IDs de pipeline/suppressed.json presentes: {bad_supp[:5]}')

    # 11–12. fuentes CC0 originales (OBLIGATORIAS: si faltan wd.sqlite o pool.jsonl, FALLA — nunca OK silencioso)
    extra = []
    if not (os.path.exists(os.path.join(TODO, 'wd.sqlite')) and os.path.exists(os.path.join(TODO, 'pool.jsonl'))):
        bad(f'faltan wd.sqlite o pool.jsonl en {TODO} (control CC0/muertes obligatorio, no puede omitirse)')
    else:
        pool = set()
        for line in open(os.path.join(TODO, 'pool.jsonl'), encoding='utf-8'):
            pool.add(json.loads(line)['qid'])
        pool_old = set(pool)
        ENT = {}
        NPL = {}
        for dbp in (NUEVOS, V59):
            if os.path.exists(dbp):
                cn = sqlite3.connect('file:%s?mode=ro' % dbp, uri=True)
                for q, d in cn.execute('SELECT qid, data FROM ent'):
                    if q in seen and q not in pool:
                        ENT[q] = json.loads(d)['claims']
                pool |= set(ENT)
                for q, d in cn.execute('SELECT qid, data FROM place'):
                    NPL.setdefault(q, json.loads(d))
        notpool = [q for q in seen if q not in pool]
        if notpool:
            bad(f'{len(notpool)} personas fuera de la lista CC0 de Wikidata: {notpool[:5]}')
        con = sqlite3.connect('file:%s?mode=ro' % os.path.join(TODO, 'wd.sqlite'), uri=True)
        PL = {q: json.loads(d) for q, d in con.execute('SELECT qid, data FROM place')}
        for q, d in NPL.items():
            PL.setdefault(q, d)
        CAMPRE = re.compile(r'lager|ghetto|getto|\bkz\b|konzentration|tábor v|internační|koncentrační|sběrn|terez[ií]n|theresienstadt|anstalt|'
                            r'altersheim|altenheim|wohnheim|pflegeheim|zwangs|judenhaus|krankenhaus|hospital|deportation|obóz|asyl|villa buth|fünfbrunnen|'
                            r'nemocnice|psychiatr|léčebn|sanatori|heilstätte|klinik', re.I)
        CAMPT = {'Q152081', 'Q5996900', 'Q328468', 'Q628505', 'Q17362920', 'Q63725623', 'Q847950', 'Q210999', 'Q1143375', 'Q840388', 'Q4830453', 'Q811979'}
        CAMPQ = {'Q478385', 'Q2444197', 'Q3886506', 'Q523489'}
        leak = []
        sq = set(seen)
        for q, d in con.execute('SELECT qid, data FROM ent'):
            if q in sq:
                ENT[q] = json.loads(d)['claims']
        tipo = {p['id']: p.get('t') for d in data.values() for p in d['lamps']}
        death = {p['id']: p['d'] for d in data.values() for p in d['lamps']}
        for q, cl in ENT.items():
            nac = tipo.get(q) == 'n'
            if nac or q not in pool_old:
                if re.match(r'^(19[4-9]\d|20\d\d)', death.get(q) or '') and int(death[q][:4]) >= 1946:
                    leak.append((q, 'muerte ≥ 1946'))
            if nac:
                if [x for x in cl.get('P551', []) if x.get('rank') != 'deprecated' and x.get('v')]:
                    leak.append((q, 'nacimiento pero tiene residencia'))
                for x in cl.get('P19', []):
                    if x.get('rank') == 'deprecated' or not isinstance(x.get('v'), str):
                        continue
                    pl = PL.get(x['v'], {})
                    labs = ' | '.join((pl.get('label') or {}).values())
                    if x['v'] in CAMPQ or set(pl.get('P31', [])) & CAMPT or CAMPRE.search(labs) or re.search('westerbork', labs, re.I):
                        leak.append((q, 'nació en ' + labs[:60]))
            for x in cl.get('P551', []):
                if x.get('rank') == 'deprecated' or not x.get('v'):
                    continue
                pl = PL.get(x['v'], {})
                labs = ' | '.join((pl.get('label') or {}).values())
                if x['v'] in CAMPQ or set(pl.get('P31', [])) & CAMPT or CAMPRE.search(labs):
                    leak.append((q, labs[:60]))
        if leak:
            bad(f'{len(leak)} personas con residencia (o nacimiento) en campo/gueto/lager/asilo, o muertas en 1946 o después: {leak[:5]}')
        extra.append(f'CC0 y campos comprobados con wd.sqlite, wd-nuevos.sqlite y wd-v59.sqlite ({len(ENT)} personas; {sum(1 for v in tipo.values() if v == "n")} de nacimiento)')
    if os.path.exists(INV):
        unsure = set()
        with open(INV, newline='', encoding='utf-8') as fh:
            for row in csv.DictReader(fh):
                if (row.get('already_listed') or '').strip() == 'incierto' or (row.get('possible_duplicate_of') or '').strip():
                    unsure |= set(re.findall(r'Q\d+', row.get('qid') or ''))
        u = [q for q in seen if q in unsure]
        if u:
            bad(f'{len(u)} personas inciertas o posibles duplicados del inventario: {u[:5]}')
        extra.append(f'inventario: {len(unsure)} inciertos/posibles duplicados, 0 en las lámparas')
    if FAIL:
        print(f'lamparas-check: FALLA ({len(FAIL)})')
        return 1
    top = sorted(data.items(), key=lambda kv: -len(kv[1]['lamps']))[:6]
    print(f'lamparas-check: OK — {total} lámparas en {len(data)} ciudades ({", ".join(f"{k} {len(d["lamps"])}" for k, d in top)}…), '
          f'0 duplicados con {lite["ndata"]} placas, 0 repetidos entre ciudades, ≥ 60 m de toda placa (mín. {mind:.2f} m)'
          + ('; ' + '; '.join(extra) if extra else ''))
    return 0


def srch_rows(s):
    return [dict(id=s['id'][k], n=s['n'][k], b=s['b'][k], a=s['a'][k]) for k in range(len(s['id']))]



# v53 — regresión en navegador (móvil táctil 390×844): tras tocar una lámpara de Praga, abrir su placa y cerrarla, al saltar a
# Berlín el tooltip #lampTip no puede seguir mostrando el nombre de Praga (ni visible ni guardado oculto), y el primer toque
# sobre una lámpara «Nació en» de Berlín que se puede tocar muestra a esa persona. Contador y *.workers.dev bloqueados.
def browser_tip_check():
    import socket, subprocess, time
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        bad('regresión tooltip: falta playwright (venv de pruebas)')
        return
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    if port in (8899, 8946, 8947, 9226):
        s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1'], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    blocked = []
    try:
        time.sleep(1.0)
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), headless=True,
                                  args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
            ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, service_workers='block', locale='es-ES', is_mobile=True, has_touch=True)
            def route_fn(route):
                u = route.request.url
                if 'kl-contador' in u or 'workers.dev' in u:
                    blocked.append(u); route.abort()
                else:
                    route.continue_()
            ctx.route('**/*', route_fn)
            ctx.add_init_script("localStorage.setItem('base','night'); localStorage.setItem('kauffmann.introSeen','1');")
            pg = ctx.new_page()
            pg.goto(f'http://127.0.0.1:{port}/?intro=0&lang=es', wait_until='load')
            pg.wait_for_function('window.KLLamps && window.map && map.getLayer("sel-glow")', timeout=180000)
            ix = {c['k']: c for c in pg.evaluate("KLLamps.loadIndex().then(j=>j.ciudades)")}
            head = "k=>{const l=KLLamps.lamps.find(x=>x._k===k); const h=KLLamps.headPx(l), r=map.getContainer().getBoundingClientRect(); return [h.x+r.left, h.y+r.top]}"
            tipst = "()=>{const t=document.getElementById('lampTip'); return t?{hidden:t.hidden, text:t.textContent, display:getComputedStyle(t).display}:null}"
            c = ix['prag']
            pg.evaluate("c=>map.jumpTo(c)", {"center": [c['lo'], c['la']], "zoom": 15.0, "pitch": 50, "bearing": 0})
            pg.wait_for_function("k=>KLLamps.state().includes(k+':done') && map.getLayer('lamp-light')", arg='prag', timeout=180000)
            pg.wait_for_timeout(8000)
            r = min(c['r'] * 0.15, 60)
            pg.evaluate("c=>map.jumpTo(c)", {"center": [c['lo'], c['la'] + r / 111320.0], "zoom": 17.4, "pitch": 52, "bearing": -12})
            pg.wait_for_timeout(8000)
            kk = pg.evaluate("""()=>{const W=map.getContainer().clientWidth,H=map.getContainer().clientHeight;let best=null,bd=1e9;for(const l of KLLamps.inView()){if(!l._sky)continue;const h=KLLamps.headPx(l);if(!(h.w>0))continue;const d=Math.hypot(h.x-W*0.5,h.y-H*0.45);if(d<bd){bd=d;best=l._k}}return best}""")
            hp = pg.evaluate(head, kk)
            pg.touchscreen.tap(hp[0], hp[1]); pg.wait_for_timeout(1200)
            t1 = pg.tipst if hasattr(pg, 'tipst') else pg.evaluate(tipst)
            if not t1 or t1['hidden'] or not t1['text'].strip():
                bad(f'regresión tooltip: el 1.er toque en Praga no mostró el nombre ({t1})')
            prag_name = pg.evaluate("k=>(KLLamps.lamps.find(x=>x._k===k)||{}).n", kk)
            hp = pg.evaluate(head, kk); pg.touchscreen.tap(hp[0], hp[1]); pg.wait_for_timeout(2500)
            if pg.evaluate("KLLamps.openId") != kk:
                bad('regresión tooltip: el 2.º toque en Praga no abrió la placa')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(800)
            cb = ix['berlin']
            pg.evaluate("c=>map.jumpTo(c)", {"center": [cb['lo'], cb['la']], "zoom": 15.0, "pitch": 50, "bearing": 0})
            pg.wait_for_function("KLLamps.state().includes('berlin:done') && map.getLayer('lamp-light')", timeout=180000)
            pg.wait_for_timeout(6000)
            tb = pg.evaluate(tipst)
            if tb and (not tb['hidden']) and tb['display'] != 'none':
                bad(f'regresión tooltip: tras saltar a Berlín sigue visible el tooltip anterior ({tb})')
            if tb and prag_name and prag_name in tb['text']:
                bad(f'regresión tooltip: tras saltar a Berlín #lampTip conserva «{prag_name}» ({tb})')
            # vista del cielo de Berlín y toque en una lámpara «Nació en» tocable
            bl = pg.evaluate("()=>{const L=KLLamps.lamps.filter(l=>l._sky&&l.t==='n'&&l._meta&&l._meta.key==='berlin');const l=L[Math.floor(L.length/3)];return l?{k:l._k,la:l.la,lo:l.lo}:null}")
            pg.evaluate("c=>map.jumpTo(c)", {"center": [bl['lo'], bl['la'] - 90 / 111320.0], "zoom": 17.6, "pitch": 52, "bearing": -12})
            pg.wait_for_timeout(8000)
            ts = pg.evaluate(tipst)
            if ts and (not ts['hidden']) and ts['display'] != 'none':
                bad(f'regresión tooltip: en el cielo de Berlín sigue visible el tooltip anterior ({ts})')
            if ts and prag_name and prag_name in ts['text']:
                bad(f'regresión tooltip: en el cielo de Berlín #lampTip conserva «{prag_name}» ({ts})')
            tgt = pg.evaluate("""()=>{const m=map.getContainer().getBoundingClientRect(), W=map.getContainer().clientWidth, H=map.getContainer().clientHeight; let best=null,bd=1e9;
              for (const l of KLLamps.lamps){ if(!l._sky||l.t!=='n'||!l._meta||l._meta.key!=='berlin') continue; const h=KLLamps.headPx(l); if(!(h.w>0)) continue;
                if(h.x<40||h.x>W-70||h.y<40||h.y>H-60) continue; const e=document.elementFromPoint(h.x+m.left,h.y+m.top); if(!e||e.tagName!=='CANVAS') continue;
                if(KLLamps.hit({x:h.x,y:h.y})!==l._k) continue; const d=Math.hypot(h.x-W/2,h.y-H*0.45); if(d<bd){bd=d;best={k:l._k,n:l.n,x:h.x+m.left,y:h.y+m.top};} }
              return best}""")
            if not tgt:
                bad('regresión tooltip: ninguna lámpara «Nació en» de Berlín tocable en la vista')
            else:
                pg.touchscreen.tap(tgt['x'], tgt['y']); pg.wait_for_timeout(1500)
                tt = pg.evaluate(tipst)
                if not tt or tt['hidden'] or tgt['n'].strip() not in tt['text'] or 'Nació en' not in tt['text']:
                    bad(f'regresión tooltip: el 1.er toque en la lámpara «Nació en» de {tgt["n"]} no mostró su nombre ({tt})')
                pg.touchscreen.tap(tgt['x'], tgt['y']); pg.wait_for_timeout(2500)
                if pg.evaluate("KLLamps.openId") != tgt['k']:
                    bad(f'regresión tooltip: el 2.º toque no abrió la placa de {tgt["n"]}')
            b.close()
    finally:
        srv.terminate()
        try: srv.wait(timeout=10)
        except Exception: srv.kill()

if __name__ == '__main__':
    rc = main()
    browser_tip_check()
    if FAIL and rc == 0:
        print(f'lamparas-check: FALLA ({len(FAIL)})')
        rc = 1
    sys.exit(rc)
