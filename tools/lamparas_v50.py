#!/usr/bin/env python3
"""v50: lámparas flotantes de München y Wien (modo «todos»), solo datos CC0 de Wikidata + ancla OSM (ODbL).

Personas = lista CC0 de Wikidata (pool.jsonl, api/v1/cc0 menos las ya enlazadas a una placa) con residencia (P551, rango no
«deprecated») = München (Q1726) o Wien (Q1741). De cada persona se publica SOLO: Q-id, nombre, fecha de nacimiento y de muerte
(Wikidata, CC0). Ninguna otra fuente (ni holocaust.cz, ni Joods Monument/WO2, ni USHMM, ni Arolsen) entra en los datos ni decide nada.

Exclusiones (todas conservadoras: ante la duda, sin lámpara):
  1. residencia en campo/gueto/residencia forzosa/asilo además de la ciudad (p. ej. Judenlager Milbertshofen, Eglfing-Haar);
  2. «already_listed = incierto» o «possible_duplicate_of» en audits-kl/inventario/inventario-sin-placa.csv;
  3. ya tiene placa en el mapa v49 (103.599): mismo nombre (normalizado, con variantes: sin acentos, ß=ss, ä=ae…, sin
     «Israel/Sara», nombre+apellido) y mismo año de nacimiento; o mismo nombre en la misma ciudad (≤ 30 km) y la placa sin año;
     o su Q-id aparece en los datos de las placas;
  4. la misma persona en las dos ciudades: una sola lámpara (la de la primera P551 de Wikidata).
Colocación «todos»: anillos concéntricos alrededor del ayuntamiento (OSM), 8 m entre anillos y entre lámparas, a 100 m de altura,
por apellido (cada inicial empieza anillo), ningún hueco a < 60 m (en planta) de cualquier placa (posición de datos y de dibujo).
Uso: python3 tools/lamparas_v50.py   (escribe data/lamparas-muenchen.json, data/lamparas-wien.json y _v50/lamparas-informe.json)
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

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(REPO)
from pipeline.quarantine import blocked_ids, quarantined_lamps  # noqa: E402,F401  (retiradas y cuarentena: nunca se publican)
TODO = os.environ.get('KL_WD_TODO', '/workspace/sin-direccion-analisis/todo')
INV = os.environ.get('KL_INVENTARIO', '/workspace/audits-kl/inventario/inventario-sin-placa.csv')
M_LAT = 111320.0
SP, CLEAR, H, R_IN = 8.0, 60.0, 100.0, 40.0
CITIES = [
    dict(key='muenchen', qid='Q1726', ciudad='München', ciudad_en='Munich', nom='nominatim-neues-rathaus.json', rel=147095,
         ancla={"osm": "relation/147095", "name": "Neues Rathaus", "amenity": "townhall", "addr": "Marienplatz 8", "wikidata": "Q152979"}),
    dict(key='wien', qid='Q1741', ciudad='Wien', ciudad_en='Vienna', nom='nominatim-wiener-rathaus.json', rel=11101,
         ancla={"osm": "relation/11101", "name": "Rathaus (Wiener Rathaus)", "name_en": "Vienna City Hall", "amenity": "townhall", "addr": "Rathausplatz 1", "wikidata": "Q686468"}),
]
CAMP = re.compile(r'judenlager|sammellager|lager\b|\bkz\b|konzentrationslager|ghetto|getto|altersheim|altenheim|siechenheim|'
                  r'heimanlage|pflegeanstalt|heilanstalt|anstalt|theresienstadt|terez[ií]n|milbertshofen|berg am laim|fünfbrunnen|'
                  r'deportation|gefängnis|prison|camp\b', re.I)
FORCED = {'israel', 'sara', 'sarah'}


def strip(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()


def norm_variants(name):
    s = (name or '').replace('ß', 'ss').replace('ẞ', 'SS')
    if ',' in s:                                         # «Apellido, Nombre»
        a, _, b = s.partition(',')
        s2 = b.strip() + ' ' + a.strip()
    else:
        s2 = None
    out = set()
    for t in filter(None, [s, s2]):
        for u in (t, t.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue')):
            w = re.sub(r'[^a-z ]', ' ', strip(u).casefold())
            w = [x for x in w.split() if x not in {'dr', 'prof', 'geb', 'verh', 'gesch', 'verw'}]
            if not w:
                continue
            out.add(' '.join(w))
            ww = [x for x in w if x not in FORCED] or w
            out.add(' '.join(ww))
            if len(ww) >= 2:
                out.add(ww[0] + ' ' + ww[-1])
    return out


def birth_year(rec):
    b = str(rec.get('b') or '')
    m = re.search(r'(18|19)\d\d', b)
    if m:
        return m.group(0)
    i = str(rec.get('i') or '')
    m = re.search(r'(?:JG\.?|JAHRGANG|GEB\.?|GEBOREN|\*|NATO IL|NATA IL|NATO NEL|NATA NEL|NATO|NATA|BORN|GEBOREN AM)\s*(?:\d{1,2}\.\s*\d{1,2}\.\s*|\d{1,2}\.?\s*[A-ZÄÖÜ]+\.?\s*)?((?:18|19)\d\d)', i, re.I)
    return m.group(1) if m else ''


def load_plaques():
    recs = []
    for s in json.load(open(f'{REPO}/data/stones.json'))['stones']:
        recs.append(s)
    for f in sorted(glob.glob(f'{REPO}/data/*-added-*.json')):
        d = json.load(open(f))
        for k in ('stones', 'items', 'records', 'added'):
            L = d.get(k)
            if isinstance(L, list):
                recs += [x for x in L if isinstance(x, dict)]
    s = json.load(open(f'{REPO}/data/v38/search.json'))
    srch = [dict(id=s['id'][k], n=s['n'][k], b=s['b'][k], a=s['a'][k]) for k in range(len(s['id']))]
    pts = json.load(open(f'{REPO}/data/v38/points.json'))
    q = pts['q']
    pos = [(pts['pts'][k] / q, pts['pts'][k + 1] / q) for k in range(0, len(pts['pts']), 2)]
    pos += [(p[1], p[2]) for p in pts['px']]
    for r in recs:
        for a, b in (('la', 'lo'), ('dla', 'dlo')):
            if isinstance(r.get(a), (int, float)) and isinstance(r.get(b), (int, float)):
                pos.append((r[a], r[b]))
    return recs, srch, pos, json.load(open(f'{REPO}/data/v38/lite.json'))['ndata']


def main():
    blocked = blocked_ids()
    recs, srch, pos, n_live = load_plaques()
    by_id = {r.get('id'): r for r in recs if r.get('id')}
    # índice de nombres de placas -> lista de (año de nacimiento, lat, lon, id)
    idx = {}
    for r in recs + srch:
        if not r.get('n'):
            continue
        rr = by_id.get(r.get('id'), {}) if 'la' not in r else r
        yb = birth_year(r) or birth_year(rr)
        ent = (yb, rr.get('la'), rr.get('lo'), r.get('id'))
        for v in norm_variants(r['n']):
            idx.setdefault(v, []).append(ent)
    plaque_qids = set()
    for r in recs:
        for v in r.values():
            if isinstance(v, str) and re.fullmatch(r'Q\d+', v):
                plaque_qids.add(v)
    plaque_qids |= {r['id'] for r in srch if re.fullmatch(r'Q\d+', r['id'] or '')}
    inc, pdup = set(), set()
    with open(INV, newline='') as fh:
        for row in csv.DictReader(fh):
            for qq in re.findall(r'Q\d+', row.get('qid') or ''):
                if (row.get('already_listed') or '').strip() == 'incierto':
                    inc.add(qq)
                if (row.get('possible_duplicate_of') or '').strip():
                    pdup.add(qq)
    pool = {}
    for line in open(f'{TODO}/pool.jsonl'):
        x = json.loads(line)
        pool[x['qid']] = x
    con = sqlite3.connect(f'file:{TODO}/wd.sqlite?mode=ro', uri=True)
    places = {q: json.loads(d) for q, d in con.execute('SELECT qid, data FROM place')}

    def label(q):
        lab = (places.get(q) or {}).get('label') or {}
        return lab.get('de') or lab.get('en') or ''
    for c in CITIES:
        anc = [e for e in json.load(open(f'{TODO}/townhalls/{c["nom"]}')) if e['osm_type'] == 'relation' and e['osm_id'] == c['rel']][0]
        c['lat'], c['lon'] = float(anc['lat']), float(anc['lon'])
    city_q = {c['qid']: c for c in CITIES}
    cand = {c['key']: [] for c in CITIES}
    rep = {c['key']: dict(wikidata_residencia=0, excl_campo=[], excl_incierto=[], excl_dup_placa=[], excl_dup_qid=[], excl_otra_ciudad=[]) for c in CITIES}
    for q, d in con.execute('SELECT qid, data FROM ent'):
        if q not in pool:
            continue
        cl = [x for x in json.loads(d)['claims'].get('P551', []) if x.get('rank') != 'deprecated' and x.get('v')]
        mine = [x['v'] for x in cl if x['v'] in city_q]
        if not mine:
            continue
        first = mine[0]
        for cq in dict.fromkeys(mine):
            c = city_q[cq]
            R = rep[c['key']]
            R['wikidata_residencia'] += 1
            p = pool[q]
            person = {'id': q, 'n': p['name'].strip(), 'b': p.get('birth_date') or '', 'd': p.get('death_date') or ''}
            if cq != first:
                R['excl_otra_ciudad'].append(q)
                continue
            camp = [label(x['v']) for x in cl if x['v'] not in city_q and CAMP.search(label(x['v']))]
            if camp:
                R['excl_campo'].append([q, person['n'], camp])
                continue
            if q in inc or q in pdup:
                R['excl_incierto'].append([q, person['n']])
                continue
            if q in blocked:
                R.setdefault('excl_retirada_cuarentena', []).append(q)
                continue
            if q in plaque_qids:
                R['excl_dup_qid'].append([q, person['n']])
                continue
            yb = person['b'][:4]
            hit = None
            for v in norm_variants(person['n']):
                for (pyb, la, lo, pid) in idx.get(v, ()):
                    if yb and pyb == yb:
                        hit = (pid, 'nombre+año')
                    elif not pyb and isinstance(la, (int, float)) and abs(la - c['lat']) < 0.27 and abs(lo - c['lon']) < 0.4:
                        hit = (pid, 'nombre, misma ciudad, placa sin año')
                    elif not yb and not pyb:
                        hit = (pid, 'nombre, ninguno con año')
                    if hit:
                        break
                if hit:
                    break
            if hit:
                R['excl_dup_placa'].append([q, person['n'], person['b'], hit[0], hit[1]])
                continue
            cand[c['key']].append(person)
    informe = {'placas_v49': n_live, 'posiciones_placa': len(pos), 'qids_inciertos_inventario': len(inc), 'ciudades': {}}
    for c in CITIES:
        L = cand[c['key']]
        LA0, LO0 = c['lat'], c['lon']
        COS = math.cos(math.radians(LA0))
        near = [((lo - LO0) * M_LAT * COS, (la - LA0) * M_LAT) for la, lo in pos if abs(la - LA0) < 0.06 and abs(lo - LO0) < 0.09]
        B = {}
        for x, y in near:
            B.setdefault((math.floor(x / CLEAR), math.floor(y / CLEAR)), []).append((x, y))

        def clear(e, n):
            i, j = math.floor(e / CLEAR), math.floor(n / CLEAR)
            return all(math.hypot(e - x, n - y) > CLEAR + 0.5 for di in (-1, 0, 1) for dj in (-1, 0, 1) for x, y in B.get((i + di, j + dj), ()))

        def surname_key(n):
            w = n.split()
            return strip(w[-1]).casefold() + ' ' + strip(' '.join(w[:-1])).casefold() if w else ''

        def initial(n):
            ch = strip(n.split()[-1])[:1].upper() if n.split() else '#'
            return ch if 'A' <= ch <= 'Z' else '#'
        L.sort(key=lambda p: (initial(p['n']), surname_key(p['n']), p['id']))

        def ring_pts(rr, ri):
            k = max(8, int(2 * math.pi * rr / SP))
            return [(rr * math.sin(a), rr * math.cos(a)) for a in ((t + 0.5 * (ri % 2)) / k * 2 * math.pi for t in range(k))]
        ring, r, pts, pi_, prev, skipped, out, letters = 0, R_IN, ring_pts(R_IN, 0), 0, None, 0, [], []
        for p in L:
            ini = initial(p['n'])
            if prev is not None and ini != prev and pi_ > 0:
                ring += 1
                r += SP
                pts, pi_ = ring_pts(r, ring), 0
            if ini != prev:
                letters.append({'k': ini, 'ring': ring, 'r': round(r, 1)})
            prev = ini
            while True:
                if pi_ >= len(pts):
                    ring += 1
                    r += SP
                    pts, pi_ = ring_pts(r, ring), 0
                e, n = pts[pi_]
                pi_ += 1
                if clear(e, n):
                    break
                skipped += 1
            out.append(dict(p, la=round(LA0 + n / M_LAT, 7), lo=round(LO0 + e / (M_LAT * COS), 7), h=H))
        xs = [((q['lo'] - LO0) * M_LAT * COS, (q['la'] - LA0) * M_LAT) for q in out]
        md = min((math.hypot(a - x, b - y) for a, b in xs for x, y in near if len(near) < 3000 or (abs(a - x) < 150 and abs(b - y) < 150)), default=1e9)
        rmax = max(math.hypot(a, b) for a, b in xs)
        meta = {"ciudad": c['ciudad'], "ciudad_en": c['ciudad_en'], "ciudad_qid": c['qid'], "lat": LA0, "lon": LO0,
                "ancla": dict(c['ancla'], coord_fuente=f"Nominatim (centroide de OSM relation {c['rel']}), © OpenStreetMap contributors (ODbL 1.0)"),
                "fuente": f"Wikidata (CC0 1.0): personas de la lista CC0 sin placa en el mapa, con residencia (P551) = {c['ciudad']} ({c['qid']}). Solo nombre, fechas y Q-id.",
                "licencia": {"personas": "CC0 1.0 (Wikidata)", "ancla": "© OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright)"},
                "posicion": f"La lámpara marca la ciudad, no la casa: Wikidata no da la calle. {ring + 1} anillos cada {SP:g} m alrededor del ayuntamiento (OSM), de {R_IN:g} a {rmax:.0f} m, a {H:g} m de altura; por apellido; ningún hueco a menos de {CLEAR:g} m de una placa.",
                "modo": "todos", "sp": SP, "h": H, "r_in": R_IN, "r_max": round(rmax, 1), "rings": ring + 1, "clear": CLEAR, "letras": letters,
                "generado": "2026-12-16", "version": 50, "n": len(out)}
        json.dump({"meta": meta, "lamps": out}, open(f'{REPO}/data/lamparas-{c["key"]}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        R = rep[c['key']]
        informe['ciudades'][c['key']] = dict(lamparas=len(out), ids_unicos=len({q['id'] for q in out}), huecos_saltados=skipped, min_a_placa_m=round(md, 2),
                                             r_max_m=round(rmax, 1), anillos=ring + 1, **{k: (v if isinstance(v, int) else len(v)) for k, v in R.items()}, detalle=R)
        print(c['ciudad'], len(out), 'lámparas; residencia', R['wikidata_residencia'], '; excl campo', len(R['excl_campo']), 'incierto', len(R['excl_incierto']),
              'placa', len(R['excl_dup_placa']), 'qid', len(R['excl_dup_qid']), 'otra ciudad', len(R['excl_otra_ciudad']), f'; mín. a placa {md:.2f} m; radio {rmax:.0f} m; saltados {skipped}')
    os.makedirs(f'{REPO}/_v50', exist_ok=True)
    json.dump(informe, open(f'{REPO}/_v50/lamparas-informe.json', 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
