#!/usr/bin/env python3
"""v51: lámparas flotantes (modo «todos») para TODAS las ciudades de residencia CC0 de Wikidata — solo datos CC0 de Wikidata
+ ancla OSM del ayuntamiento (ODbL, atribuida), con las coordenadas de la ciudad en Wikidata (CC0) como reserva.

Escala el sistema de la v50 (tools/lamparas_v50.py, München y Wien) a todas las ciudades:
  * personas = lista CC0 de Wikidata sin placa (pool.jsonl) con residencia (P551, rango no «deprecated»);
  * cada residencia se consolida en su ciudad subiendo por P131 (≤ 5 niveles, solo hasta un lugar de tipo ciudad/municipio,
    ≤ 25 km): Praha I…XX, Vinohrady, Karlín… → Praha (Prag); Wilmersdorf, Kreuzberg… → Berlin; Mährisch Ostrau → Ostrava…;
  * de cada persona se publica SOLO: Q-id, nombre, fechas (Wikidata, CC0) y, si se consolidó, la etiqueta de su barrio (r);
  * ninguna otra fuente (ni holocaust.cz, ni Joods Monument/WO2, ni USHMM, ni Arolsen) entra en los datos ni decide nada.
Exclusiones (conservadoras, como la v50: ante la duda, sin lámpara):
  1. alguna residencia es un campo/gueto/lager/residencia forzosa/asilo/residencia de ancianos/hospital (etiqueta, tipo P31
     o lista fija: Judenlager Grüssau = Krzeszów, Tormersdorf, Riebnig = Rybna, Terezín…);
  2. «already_listed = incierto» o «possible_duplicate_of» en audits-kl/inventario/inventario-sin-placa.csv;
  3. ya tiene placa en el mapa (103.599): Q-id en los datos de las placas, o mismo nombre normalizado y mismo año de
     nacimiento, o mismo nombre en la misma ciudad y la placa sin año (igual que la v50);
  4. la misma persona en varias ciudades: una sola lámpara (la de su primera residencia P551 de Wikidata);
  5. ciudad sin coordenadas (ni OSM ni Wikidata).
Colocación «todos» (idéntica a la v50): anillos alrededor del ayuntamiento, 8 m entre anillos y entre lámparas, a 100 m de
altura, por apellido (cada inicial empieza anillo), ningún hueco a < 60 m (en planta) de cualquier placa ni a < 8 m de una
lámpara de otra ciudad.
Salida: data/lamparas/index.json (índice compacto de ciudades), data/lamparas/c/<ciudad>.json (lámparas de cada ciudad, se
cargan al acercarse), data/lamparas/buscar/<letra>.json (índice de búsqueda por inicial de palabra) y _v51/lamparas-informe.json.
Uso: python3 tools/lamparas_v51.py [--anclas]   (--anclas: vuelve a pedir los ayuntamientos a Overpass y guarda _v51/anclas-osm.json)
"""
import csv
import glob
import json
import math
import os
import re
import shutil
import sqlite3
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lamparas_v50 as V50  # noqa: E402  (mismas reglas de nombres y de placas que la v50)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODO = os.environ.get('KL_WD_TODO', '/workspace/sin-direccion-analisis/todo')
INV = os.environ.get('KL_INVENTARIO', '/workspace/audits-kl/inventario/inventario-sin-placa.csv')
ANCLAS = os.path.join(REPO, '_v51', 'anclas-osm.json')
V50_ASIG = os.path.join(REPO, '_v51', 'v50-asignacion.json')   # {Q-id: ciudad} de las 12.529 lámparas de la v50 (estabilidad)
OUTD = os.path.join(REPO, 'data', 'lamparas')
OVERPASS = os.environ.get('KL_OVERPASS', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter')
M_LAT = 111320.0
SP, CLEAR, H, R_IN = 8.0, 60.0, 100.0, 40.0
VERSION = 51
# tipos de Wikidata (P31) que cuentan como ciudad o municipio al consolidar barrios y distritos
CITYT = {'Q515', 'Q1549591', 'Q200250', 'Q15978299', 'Q5153359', 'Q42744322', 'Q262166', 'Q1637706', 'Q22865', 'Q707813',
         'Q1187811', 'Q253030', 'Q57318', 'Q257391', 'Q925381', 'Q1180262', 'Q85635630', 'Q2202509', 'Q3957', 'Q1066984', 'Q2983893'}
# tipos de lugar que son campo, gueto, lager, cárcel o institución (no son un hogar)
CAMP_T = {'Q152081', 'Q5996900', 'Q328468', 'Q628505', 'Q17362920', 'Q63725623', 'Q847950', 'Q210999', 'Q1143375', 'Q840388',
          'Q4830453', 'Q811979'}
# lugares de residencia que en Wikidata nombran un pueblo pero fueron lager de judíos (residencia forzosa): sin lámpara
CAMP_Q = {'Q478385': 'Krzeszów (Judenlager Grüssau)', 'Q2444197': 'Tormersdorf (Judenlager)', 'Q3886506': 'Rybna (Judenlager Riebnig)',
          'Q523489': 'Terezín (Ghetto Theresienstadt)'}
CAMP = re.compile(r'judenlager|sammellager|lager\b|lager[- ]|\bkz\b|konzentrationslager|ghetto|getto|altersheim|altenheim|'
                  r'siechenheim|wohnheim|pflegeheim|kinderheim|heimanlage|pflegeanstalt|heilanstalt|anstalt|theresienstadt|terez[ií]n|'
                  r'milbertshofen|berg am laim|fünfbrunnen|deportation|gefängnis|prison|camp\b|tábor v|internační|koncentrační|'
                  r'sběrn|zwangs|judenhaus|wohlfahrt|villa buth|trauerhalle|friedhof|krankenhaus|hospital|spital|lazarett|obóz|asyl|'
                  r'nemocnice|psychiatr|léčebn|ústav|sanatori|heilstätte|klinik|irrenanstalt|chorobinec|starobinec|domov', re.I)
# ancla preferida (nombre del objeto OSM amenity=townhall) para las ciudades grandes
PREF = {'Q1085': r'magistrát hlavního města prahy', 'Q64': r'rotes rathaus|berliner rathaus', 'Q1055': r'^(hamburger )?rathaus$',
        'Q1794': r'^römer$|rathaus römer|^rathaus$', 'Q365': r'historisches rathaus|^rathaus$', 'Q14960': r'nová radnice',
        'Q43453': r'radnice', 'Q8385': r'nová radnice', 'Q1799': r'stary ratusz|ratusz', 'Q2090': r'^(altes |wolffscher )?rathaus',
        'Q1731': r'neues rathaus', 'Q2079': r'neues rathaus'}
# München y Wien: la misma ancla que en la v50 (Nominatim, centroide de la relación OSM del ayuntamiento)
V50_CITY = {c['qid']: c for c in V50.CITIES}


def nrm_js(t):
    """Misma normalización que lamparas.js (nrm): NFD, sin U+0300–U+036F, minúsculas, ß→ss, [^a-z0-9]+ → espacio."""
    t = unicodedata.normalize('NFD', str(t or ''))
    t = re.sub('[\u0300-\u036f]', '', t).lower().replace('ß', 'ss')
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()


def slug(s):
    s = (s or '').replace('ł', 'l').replace('Ł', 'L').replace('ß', 'ss').replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue')
    s = V50.strip(s).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'x'


def hav(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(a))


class Places:
    def __init__(self, con):
        self.P = {q: json.loads(d) for q, d in con.execute('SELECT qid, data FROM place')}

    def lab(self, q, *langs):
        lab = (self.P.get(q) or {}).get('label') or {}
        for l in langs or ('de', 'en', 'cs', 'pl'):
            if lab.get(l):
                return lab[l]
        return next(iter(lab.values()), '')

    def coord(self, q):
        c = (self.P.get(q) or {}).get('P625')
        return (float(c[0]), float(c[1])) if c else None

    def citylike(self, q):
        p = self.P.get(q) or {}
        return bool(set(p.get('P31', [])) & CITYT) and bool(p.get('P625'))

    def is_camp(self, q):
        p = self.P.get(q) or {}
        if q in CAMP_Q or set(p.get('P31', [])) & CAMP_T:
            return True
        return any(CAMP.search(v or '') for v in (p.get('label') or {}).values())

    def country(self, q):
        p = self.P.get(q) or {}
        for x in p.get('P17_detail') or []:
            if x[1] == 'preferred':
                return x[0]
        return (p.get('P17') or [None])[0]

    def up(self, q):
        cur = q
        for _ in range(5):
            ps = (self.P.get(cur) or {}).get('P131', [])
            if not ps:
                return None
            cur = ps[0]
            if self.citylike(cur):
                a, b = self.coord(q), self.coord(cur)
                if a and b and hav(a[0], a[1], b[0], b[1]) > 25000:
                    return None
                return cur
        return None

    def part_rule(self, q):
        """Barrios de Praga y Brno cuyo P131 es un distrito moderno (Praha 6, Brno-střed…) sin enlace P131 a la ciudad."""
        cur = q
        for lvl in range(4):
            for lab in ((self.P.get(cur) or {}).get('label') or {}).values():
                for rx0, rx1, city in PART_OF:
                    if (rx0 if lvl == 0 else rx1).search(lab or ''):
                        return city
            ps = (self.P.get(cur) or {}).get('P131', [])
            if not ps:
                return None
            cur = ps[0]
        return None

    def city_of(self, q):
        pr = self.part_rule(q)
        if pr and pr != q:
            return pr
        cur, seen = q, {q}
        while True:
            a = self.up(cur)
            if not a or a in seen:
                return cur
            seen.add(a)
            cur = a


# (regex para la etiqueta del propio lugar, regex para las de sus distritos P131, ciudad); Praha-západ/-východ y Brno-venkov son
# distritos rurales (otros pueblos), no la ciudad
PART_OF = [(re.compile(r'^(praha|prag|prague)([ -]+(\d+|[ivxl]+)$|-(?!západ|východ|west|east|ost\b))', re.I),
            re.compile(r'^(praha|prag|prague)([ -]+(\d+|[ivxl]+)$|-(?!západ|východ|west|east|ost\b))|\((praha|prag|prague) \d+\)$', re.I), 'Q1085'),
           (re.compile(r'^brno-(?!venkov|country|land)', re.I), re.compile(r'^(okres |bezirk )?brno-(?!venkov|country|land)', re.I), 'Q14960')]
LOCAL = {'Q213': 'cs', 'Q36': 'pl', 'Q214': 'sk', 'Q28': 'hu', 'Q55': 'nl', 'Q142': 'fr', 'Q38': 'it'}


def city_names(PL, q):
    de, en = PL.lab(q, 'de', 'en', 'cs', 'pl'), PL.lab(q, 'en', 'de', 'cs', 'pl')
    loc = LOCAL.get(PL.country(q))
    lo = PL.lab(q, loc) if loc else ''
    if q in V50_CITY:
        return V50_CITY[q]['ciudad'], V50_CITY[q]['ciudad_en']
    if lo and lo != de and loc in ('cs', 'pl', 'sk', 'hu'):
        return f'{lo} ({de})', en
    return de, en


# ---------- anclas: OSM amenity=townhall (ODbL) ----------
DISTRICT = re.compile(r'bezirk|ortsamt|ortsverwaltung|stadtteil|městsk[áé] část|úřad městské části|\bmč\b|bürgeramt|bürgerbüro|'
                      r'verwaltungsstelle|nebenstelle|dienstgebäude|technisches|standesamt|polizei|sozial|jobcenter|finanz|'
                      r'stavební|matrika|kancelář|ortschaft|dorfgemeinschaft|mehrzweck|bürgerhaus|dorfgemeinschaftshaus|prahy d|praha d|'
                      r'městského obvodu|obvodu|dzielnic|stadtbezirk|ortsbeirat|ortsteil|жкх|управление', re.I)
TOWNHALL = re.compile(r'rathaus|radnice|town ?hall|city ?hall|ratusz|urz[aą]d (miasta|miejski|gminy)|hôtel de ville|stadhuis|'
                      r'gemeindeamt|gemeindeverwaltung|stadtverwaltung|obecní úřad|městský úřad|magistrát|magistrat|römer|municipio|'
                      r'mairie|városháza|polgármesteri|stadthaus|rådhus|radnica|obecný úrad|mestský úrad|gemeinde|администрац|мэри|ратуш|'
                      r'city council|municipal|stadtamt|rathuis|gemeentehuis', re.I)


def fetch_anclas(cities, save=None):
    """cities: [(qid, lat, lon, radio_m)] → {qid: [candidatos OSM]} (Overpass, por lotes; save(out) guarda tras cada lote)."""
    import threading
    from concurrent.futures import ThreadPoolExecutor
    out, lock, B = {}, threading.Lock(), 25

    def one(i):
        part = cities[i:i + B]
        q = '[out:json][timeout:240];(' + ''.join(f'nwr(around:{r},{la:.6f},{lo:.6f})[amenity=townhall];' for _, la, lo, r in part) + ');out center tags;'
        for attempt in range(10):
            try:
                req = urllib.request.Request(OVERPASS, data=urllib.parse.urlencode({'data': q}).encode(),
                                             headers={'User-Agent': 'KauffmannList/51 (info@kauffmannlist.com)'})
                els = json.load(urllib.request.urlopen(req, timeout=300))['elements']
                break
            except Exception as e:
                print('overpass', i, attempt, e, flush=True)
                time.sleep(10 * (attempt + 1))
        else:
            print('Overpass no responde para el lote', i, flush=True)
            return
        cand = []
        for e in els:
            c = e.get('center') or e
            if 'lat' in c:
                t = e.get('tags', {})
                cand.append({'osm': f"{e['type']}/{e['id']}", 'lat': c['lat'], 'lon': c['lon'], 'tags': {k: t[k] for k in t if k in (
                    'name', 'name:de', 'name:en', 'townhall:type', 'wikidata', 'addr:street', 'addr:housenumber', 'addr:place', 'admin_level', 'official_name')}})
        with lock:
            for qid, la, lo, r in part:
                out[qid] = [x for x in cand if hav(la, lo, x['lat'], x['lon']) <= r]
            if save:
                save(out)
            print('anclas', len(out), '/', len(cities), flush=True)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(one, range(0, len(cities), B)))
    return out


def pick_anchor(qid, la, lo, cands):
    best = None
    for x in cands:
        t = x['tags']
        nm = ' '.join(filter(None, (t.get('name'), t.get('name:de'), t.get('official_name'))))
        tt = (t.get('townhall:type') or '').lower()
        if DISTRICT.search(nm) or tt in ('district', 'quarter', 'sub_municipal', 'borough', 'suburb', 'neighbourhood'):
            continue
        d = hav(la, lo, x['lat'], x['lon'])
        s = 0
        if qid in PREF and re.search(PREF[qid], nm, re.I):
            s += 100
        if t.get('wikidata'):
            s += 5
        if tt in ('city', 'municipality', 'town', 'municipal', 'village'):
            s += 20
        if TOWNHALL.search(nm):
            s += 10
        if not nm:
            s -= 5
        if d <= 500:                                         # ayuntamiento OSM (sin nombre típico) junto al centro de Wikidata
            s += 10
        if s < 10:                                           # sin nombre ni tipo de ayuntamiento de la ciudad: no sirve de ancla
            continue
        k = (-s, d)
        if best is None or k < best[0]:
            best = (k, x, d)
    return (best[1], best[2]) if best else (None, None)


def main():
    blocked = V50.blocked_ids()
    t0 = time.time()
    recs, srch, pos, n_live = V50.load_plaques()
    by_id = {r.get('id'): r for r in recs if r.get('id')}
    idx = {}
    for r in recs + srch:
        if not r.get('n'):
            continue
        rr = by_id.get(r.get('id'), {}) if 'la' not in r else r
        yb = V50.birth_year(r) or V50.birth_year(rr)
        ent = (yb, rr.get('la'), rr.get('lo'), r.get('id'))
        for v in V50.norm_variants(r['n']):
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
    PL = Places(con)
    v50_asig = json.load(open(V50_ASIG)) if os.path.exists(V50_ASIG) else {}
    # 1) personas → ciudad
    people = []          # (q, city_qid, person, residence_qid)
    rep_glob = dict(wikidata_residencia=0, excl_campo=[], excl_incierto=[], excl_dup_placa=[], excl_dup_qid=[], excl_sin_coord=[], varias_ciudades=0)
    cityres = {}
    for q, d in con.execute('SELECT qid, data FROM ent'):
        if q not in pool:
            continue
        cl = [x['v'] for x in json.loads(d)['claims'].get('P551', []) if x.get('rank') != 'deprecated' and x.get('v')]
        cl = list(dict.fromkeys(cl))
        if not cl:
            continue
        rep_glob['wikidata_residencia'] += 1
        p = pool[q]
        person = {'id': q, 'n': p['name'].strip(), 'b': p.get('birth_date') or '', 'd': p.get('death_date') or ''}
        camp = [PL.lab(x) for x in cl if PL.is_camp(x)]
        cities = list(dict.fromkeys(PL.city_of(x) for x in cl if not PL.is_camp(x)))
        if camp:
            rep_glob['excl_campo'].append([q, person['n'], camp, cities[0] if cities else None])
            continue
        if len(cities) > 1:
            rep_glob['varias_ciudades'] += 1
        cq = cities[0]
        if v50_asig.get(q) in cities:                  # quien ya tenía lámpara en la v50 sigue en la misma ciudad
            cq = v50_asig[q]
        res0 = next(x for x in cl if PL.city_of(x) == cq)
        if q in inc or q in pdup:
            rep_glob['excl_incierto'].append([q, person['n'], cq])
            continue
        if q in blocked:
            rep_glob.setdefault('excl_retirada_cuarentena', []).append([q, cq])
            continue
        if q in plaque_qids:
            rep_glob['excl_dup_qid'].append([q, person['n'], cq])
            continue
        people.append((q, cq, person, res0))
        cityres.setdefault(cq, 0)
        cityres[cq] += 1
    # 1b) dos elementos de Wikidata para la misma ciudad (mismo nombre, < 10 km): una sola ciudad, la de más personas
    merged = {}
    byname = {}
    for cq in sorted(cityres, key=lambda k: -cityres[k]):
        nm, c = slug(PL.lab(cq)), PL.coord(cq)
        tgt = next((o for o in byname.get(nm, []) if c and PL.coord(o) and hav(c[0], c[1], *PL.coord(o)) < 10000), None)
        if tgt:
            merged[cq] = tgt
        else:
            byname.setdefault(nm, []).append(cq)
    if merged:
        people = [(q, merged.get(cq, cq), person, res0) for q, cq, person, res0 in people]
        for a, b in merged.items():
            cityres[b] += cityres.pop(a)
    rep_glob['ciudades_fusionadas'] = [[a, PL.lab(a), b] for a, b in merged.items()]
    # 2) anclas
    need = []
    for cq in cityres:
        c = PL.coord(cq)
        if cq in V50_CITY or not c:
            continue
        need.append((cq, c[0], c[1], 2500 if cityres[cq] >= 300 else 1500))
    cache = json.load(open(ANCLAS)) if os.path.exists(ANCLAS) else {'cand': {}}
    if '--anclas' in sys.argv:
        miss = sorted((x for x in need if x[0] not in cache['cand']), key=lambda x: -cityres[x[0]])   # las grandes primero
        cache['fuente'] = 'OpenStreetMap (amenity=townhall) vía Overpass API; © OpenStreetMap contributors, ODbL 1.0'
        cache['consulta'] = time.strftime('%Y-%m-%d')
        os.makedirs(os.path.dirname(ANCLAS), exist_ok=True)

        def save(got):
            cache['cand'].update(got)
            json.dump(cache, open(ANCLAS, 'w'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
        fetch_anclas(miss, save)
    anchors = {}
    for c in V50.CITIES:
        anc = [e for e in json.load(open(f'{TODO}/townhalls/{c["nom"]}')) if e['osm_type'] == 'relation' and e['osm_id'] == c['rel']][0]
        anchors[c['qid']] = (float(anc['lat']), float(anc['lon']), dict(c['ancla'], coord_fuente=f"Nominatim (centroide de OSM relation {c['rel']}), © OpenStreetMap contributors (ODbL 1.0)"), 'osm')
    for cq, la, lo, r in need:
        x, d = pick_anchor(cq, la, lo, cache['cand'].get(cq, []))
        if x:
            t = x['tags']
            a = {'osm': x['osm'], 'name': t.get('name') or t.get('name:de') or '', 'amenity': 'townhall'}
            if t.get('wikidata'):
                a['wikidata'] = t['wikidata']
            if t.get('addr:street') or t.get('addr:place'):
                a['addr'] = ((t.get('addr:street') or t.get('addr:place')) + ' ' + (t.get('addr:housenumber') or '')).strip()
            a['coord_fuente'] = f"OSM {x['osm']} (amenity=townhall), © OpenStreetMap contributors (ODbL 1.0); a {d:.0f} m de la coordenada de Wikidata"
            anchors[cq] = (round(x['lat'], 7), round(x['lon'], 7), a, 'osm')
        else:
            anchors[cq] = (la, lo, {'wikidata_coord': cq, 'coord_fuente': f'Wikidata P625 de {cq} (CC0): no hay ayuntamiento en OSM a menos de {r} m'}, 'wikidata')
    # 3) duplicados con placas (con la ciudad ya resuelta)
    cand = {}
    rep = {}
    for q, cq, person, res0 in people:
        R = rep.setdefault(cq, dict(wikidata_residencia=0, excl_dup_placa=[]))
        R['wikidata_residencia'] += 1
        if cq not in anchors:
            rep_glob['excl_sin_coord'].append([q, person['n'], cq])
            continue
        la0, lo0 = anchors[cq][0], anchors[cq][1]
        yb = person['b'][:4]
        hit = None
        for v in V50.norm_variants(person['n']):
            for (pyb, la, lo, pid) in idx.get(v, ()):
                if yb and pyb == yb:
                    hit = (pid, 'nombre+año')
                elif not pyb and isinstance(la, (int, float)) and abs(la - la0) < 0.27 and abs(lo - lo0) < 0.4:
                    hit = (pid, 'nombre, misma ciudad, placa sin año')
                elif not yb and not pyb:
                    hit = (pid, 'nombre, ninguno con año')
                if hit:
                    break
            if hit:
                break
        if hit:
            R['excl_dup_placa'].append([q, person['n'], person['b'], hit[0], hit[1]])
            rep_glob['excl_dup_placa'].append([q, person['n'], cq, hit[0], hit[1]])
            continue
        if res0 != cq:                                     # barrio o distrito, con su nombre local (Praha XIX, no «Prag XiX»)
            loc = LOCAL.get(PL.country(cq))
            person['r'] = PL.lab(res0, *([loc] if loc else []), 'de', 'en', 'cs', 'pl')
        cand.setdefault(cq, []).append(person)
    # 4) colocación, ciudad por ciudad (de mayor a menor); las ciudades ya colocadas son obstáculo para las siguientes
    G = 0.02                                                    # rejilla global de placas (grados)
    grid = {}
    for la, lo in pos:
        grid.setdefault((math.floor(la / G), math.floor(lo / G)), []).append((la, lo))
    placed_lamps = {}                                           # rejilla de lámparas ya colocadas (otras ciudades)

    def near_pts(src, la0, lo0, rad_m):
        dla = rad_m / M_LAT
        dlo = rad_m / (M_LAT * math.cos(math.radians(la0)))
        out = []
        for i in range(math.floor((la0 - dla) / G), math.floor((la0 + dla) / G) + 1):
            for j in range(math.floor((lo0 - dlo) / G), math.floor((lo0 + dlo) / G) + 1):
                out += src.get((i, j), ())
        return out
    order = sorted(cand, key=lambda k: (-len(cand[k]), k))
    keys, used = {}, set()
    dispn = {}
    for cq in order:
        dispn.setdefault(city_names(PL, cq)[0], []).append(cq)
    homon = {cq for v in dispn.values() if len(v) > 1 for cq in v}
    for cq in order:
        nm = city_names(PL, cq)[0]
        k = V50_CITY[cq]['key'] if cq in V50_CITY else slug(PL.lab(cq, 'de', 'en', 'cs', 'pl'))
        if k in used:
            k = f'{k}-{cq.lower()}'
        used.add(k)
        keys[cq] = k
    if os.path.isdir(OUTD):
        shutil.rmtree(OUTD)
    os.makedirs(f'{OUTD}/c')
    os.makedirs(f'{OUTD}/buscar')
    informe = {'version': VERSION, 'placas_v49': n_live, 'posiciones_placa': len(pos), 'qids_inciertos_inventario': len(inc) + len(pdup - inc),
               'global': {k: (v if isinstance(v, int) else len(v)) for k, v in rep_glob.items()}, 'ciudades': {}}
    index = []

    def surname_key(n):
        w = n.split()
        return V50.strip(w[-1]).casefold() + ' ' + V50.strip(' '.join(w[:-1])).casefold() if w else ''

    def initial(n):
        ch = V50.strip(n.split()[-1])[:1].upper() if n.split() else '#'
        return ch if 'A' <= ch <= 'Z' else '#'
    for cq in order:
        L = cand[cq]
        LA0, LO0, ancla, afuente = anchors[cq]
        COS = math.cos(math.radians(LA0))
        r_est = math.sqrt(len(L) * SP * SP / math.pi) * 1.6 + R_IN + 200
        nearP = [((lo - LO0) * M_LAT * COS, (la - LA0) * M_LAT) for la, lo in near_pts(grid, LA0, LO0, r_est + CLEAR + 50)]
        nearL = [((lo - LO0) * M_LAT * COS, (la - LA0) * M_LAT) for la, lo in near_pts(placed_lamps, LA0, LO0, r_est + SP + 50)]
        B, BL = {}, {}
        for x, y in nearP:
            B.setdefault((math.floor(x / CLEAR), math.floor(y / CLEAR)), []).append((x, y))
        for x, y in nearL:
            BL.setdefault((math.floor(x / CLEAR), math.floor(y / CLEAR)), []).append((x, y))

        def clear(e, n):
            i, j = math.floor(e / CLEAR), math.floor(n / CLEAR)
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    for x, y in B.get((i + di, j + dj), ()):
                        if math.hypot(e - x, n - y) <= CLEAR + 0.5:
                            return False
                    for x, y in BL.get((i + di, j + dj), ()):
                        if math.hypot(e - x, n - y) <= SP:
                            return False
            return True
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
            row = {'id': p['id'], 'n': p['n'], 'b': p['b'], 'd': p['d'], 'la': round(LA0 + n / M_LAT, 7), 'lo': round(LO0 + e / (M_LAT * COS), 7), 'h': H}
            if p.get('r'):
                row['r'] = p['r']
            out.append(row)
        if r > r_est:
            raise SystemExit(f'{cq}: radio {r:.0f} m > ventana {r_est:.0f} m')
        for q_ in out:
            placed_lamps.setdefault((math.floor(q_['la'] / G), math.floor(q_['lo'] / G)), []).append((q_['la'], q_['lo']))
        # distancia mínima real a una placa (rejilla)
        md = 1e9
        for q_ in out:
            e, n = (q_['lo'] - LO0) * M_LAT * COS, (q_['la'] - LA0) * M_LAT
            i, j = math.floor(e / CLEAR), math.floor(n / CLEAR)
            for di in (-2, -1, 0, 1, 2):
                for dj in (-2, -1, 0, 1, 2):
                    for x, y in B.get((i + di, j + dj), ()):
                        md = min(md, math.hypot(e - x, n - y))
        if md >= 1e9 and nearP and len(out) * len(nearP) < 3e7:     # ninguna placa a < 120 m: mínimo exacto por fuerza bruta
            md = min(math.hypot((q_['lo'] - LO0) * M_LAT * COS - x, (q_['la'] - LA0) * M_LAT - y) for q_ in out for x, y in nearP)
        rmax = max(math.hypot((q_['lo'] - LO0) * M_LAT * COS, (q_['la'] - LA0) * M_LAT) for q_ in out)
        ciudad, ciudad_en = city_names(PL, cq)
        if cq in homon:                                     # pueblos homónimos: «Brumovice (okres Opava)»
            par = next((PL.lab(x, 'cs', 'pl', 'de', 'en') for x in (PL.P.get(cq) or {}).get('P131', []) if PL.lab(x, 'cs', 'pl', 'de', 'en')), cq)
            ciudad, ciudad_en = f'{ciudad} ({par})', f'{ciudad_en} ({par})'
        key = keys[cq]
        lic_anc = '© OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright)' if afuente == 'osm' else 'Wikidata P625 (CC0 1.0): sin ayuntamiento en OSM cerca'
        meta = {"ciudad": ciudad, "ciudad_en": ciudad_en, "ciudad_qid": cq, "lat": LA0, "lon": LO0, "ancla": ancla,
                "fuente": f"Wikidata (CC0 1.0): personas de la lista CC0 sin placa en el mapa, con residencia (P551) = {ciudad} ({cq}) o un barrio o distrito suyo (P131). Solo nombre, fechas y Q-id.",
                "licencia": {"personas": "CC0 1.0 (Wikidata)", "ancla": lic_anc},
                "posicion": f"La lámpara marca la ciudad, no la casa: Wikidata no da la calle. {ring + 1} anillos cada {SP:g} m alrededor del ayuntamiento, de {R_IN:g} a {rmax:.0f} m, a {H:g} m de altura; por apellido; ningún hueco a menos de {CLEAR:g} m de una placa.",
                "modo": "todos", "sp": SP, "h": H, "r_in": R_IN, "r_max": round(rmax, 1), "rings": ring + 1, "clear": CLEAR, "letras": letters,
                "generado": "2026-12-17", "version": VERSION, "n": len(out), "key": key}
        json.dump({"meta": meta, "lamps": out}, open(f'{OUTD}/c/{key}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
        index.append({'k': key, 'q': cq, 'c': ciudad, **({'en': ciudad_en} if ciudad_en and ciudad_en != ciudad else {}), 'la': LA0, 'lo': LO0, 'n': len(out), 'r': round(rmax, 1), 'a': afuente})
        R = rep[cq]
        informe['ciudades'][key] = dict(qid=cq, ciudad=ciudad, lamparas=len(out), ids_unicos=len({q_['id'] for q_ in out}), huecos_saltados=skipped,
                                        min_a_placa_m=round(md, 2), r_max_m=round(rmax, 1), anillos=ring + 1, ancla=afuente,
                                        wikidata_residencia=R['wikidata_residencia'], excl_dup_placa=len(R['excl_dup_placa']))
    # 5) índice de búsqueda por inicial de palabra (normalización de lamparas.js)
    ci = {e['k']: i for i, e in enumerate(index)}
    shards = {}
    for e in index:
        for p in json.load(open(f'{OUTD}/c/{e["k"]}.json'))['lamps']:
            row = [p['id'], p['n'], ci[e['k']], p['b'], p['d']]
            for ch in sorted({w[0] for w in nrm_js(p['n']).split()}):
                shards.setdefault(ch if ch.isalpha() else '0', []).append(row)
    for ch, rows in shards.items():
        json.dump({'v': VERSION, 'p': rows}, open(f'{OUTD}/buscar/{ch}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    total = sum(e['n'] for e in index)
    json.dump({'v': VERSION, 'generado': '2026-12-17', 'n': total, 'ciudades_n': len(index), 'buscar': sorted(shards),
               'licencia': {'personas': 'CC0 1.0 (Wikidata)', 'anclas': '© OpenStreetMap contributors, ODbL 1.0; reserva: Wikidata P625 (CC0 1.0)'},
               'campos': {'k': 'clave (data/lamparas/c/<k>.json)', 'q': 'Q-id de la ciudad', 'c': 'nombre', 'en': 'nombre en inglés (si es distinto)', 'la': 'lat ancla',
                          'lo': 'lon ancla', 'n': 'lámparas', 'r': 'radio máximo (m)', 'a': 'ancla: osm o wikidata'},
               'ciudades': index}, open(f'{OUTD}/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    informe['total_lamparas'] = total
    informe['ciudades_n'] = len(index)
    informe['detalle'] = {k: v for k, v in rep_glob.items() if isinstance(v, list)}
    os.makedirs(f'{REPO}/_v51', exist_ok=True)
    json.dump(informe, open(f'{REPO}/_v51/lamparas-informe.json', 'w'), ensure_ascii=False, indent=0)
    g = informe['global']
    print(f'{total} lámparas en {len(index)} ciudades; residencia {g["wikidata_residencia"]}; excl campo {g["excl_campo"]}, incierto {g["excl_incierto"]}, '
          f'qid {g["excl_dup_qid"]}, placa {g["excl_dup_placa"]}, sin coord {g["excl_sin_coord"]}; varias ciudades {g["varias_ciudades"]}; '
          f'anclas osm {sum(1 for e in index if e["a"] == "osm")}, wikidata {sum(1 for e in index if e["a"] != "osm")}; {time.time() - t0:.0f} s')
    for e in index[:15]:
        I = informe['ciudades'][e['k']]
        print(' ', e['k'], e['c'], e['n'], 'r', e['r'], 'mín', I['min_a_placa_m'], e['a'], I['huecos_saltados'])


if __name__ == '__main__':
    main()
