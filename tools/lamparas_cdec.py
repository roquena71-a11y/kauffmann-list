#!/usr/bin/env python3
"""v54: lámparas flotantes de víctimas italianas de la Shoah — Fondazione CDEC (CC BY 4.0).
Se guardan en su propio conjunto (data/cdec/), totalmente separado de los datos CC0 de Wikidata (data/lamparas/).
Reglas:
  - Solo víctimas (nunca supervivientes: se excluye shoahSurvivor=true, eventos con «sopravv» y muerte >= 1946).
  - Cruce conservador contra todas las placas (data/stones.json, data/*-added-*.json, data/v38/search.json) y todas
    las lámparas CC0 (data/lamparas/c/*.json) por Q-id de Wikidata y nombre normalizado + año.
  - Colocación idéntica a tools/lamparas_v52.py: residencia (districtOfResidence) primero; si es desconocida o es
    un país/región (p. ej. «Residenza Ignota», «Francia meridionale», «Jugoslavia»), ciudad de nacimiento (birthPlace,
    t = "n"). Sin campos, guetos, países ni regiones.
  - Anillos alrededor del ancla de cada ciudad cada 8 m, a 100 m de altura, >= 60 m en planta de cualquier placa y
    >= 8 m de cualquier lámpara CC0 existente u otra lámpara CDEC. Si la ciudad ya existe en data/lamparas/index.json,
    comparte su misma clave y ancla para unirse en el navegador bajo la misma lámpara de ciudad.
Salida: data/cdec/index.json, data/cdec/c/<ciudad>.json, data/cdec/buscar/<letra>.json y _v54/cdec-informe.json.
"""
import collections
import glob
import json
import math
import os
import re
import shutil
import sys
import time
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lamparas_v50 as V50  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CDEC_VIC = os.environ.get('KL_CDEC_VIC', '/workspace/kl-seis-millones/cdec/cdec-victimas.json')
CDEC_PLACES = os.environ.get('KL_CDEC_PLACES', '/workspace/kl-seis-millones/cdec/cdec-places.json')
CDEC_WD_COORDS = os.environ.get('KL_CDEC_WD_COORDS', '/workspace/kl-seis-millones/cdec/wd-place-coords.json')
OUTD = os.path.join(REPO, 'data', 'cdec')
M_LAT = 111320.0
SP, CLEAR, H, R_IN = 8.0, 60.0, 100.0, 40.0
VERSION = 60

FUENTE = 'Fondazione Centro di Documentazione Ebraica Contemporanea (CDEC) — I nomi della Shoah Italiana'
FUENTE_URL = 'https://digital-library.cdec.it/'
LIC_URL = 'https://creativecommons.org/licenses/by/4.0/'

FORCED = {'dr', 'prof', 'geb', 'verh', 'gesch', 'verw'}
CAMP = re.compile(
    r'judenlager|sammellager|lager\b|lager[- ]|\bkz\b|konzentrationslager|ghetto|getto|altersheim|altenheim|'
    r'siechenheim|wohnheim|pflegeheim|kinderheim|heimanlage|pflegeanstalt|heilanstalt|anstalt|theresienstadt|terez[ií]n|'
    r'milbertshofen|berg am laim|fünfbrunnen|deportation|gefängnis|prison|camp\b|campo\b|tábor v|internační|koncentrační|'
    r'sběrn|zwangs|judenhaus|wohlfahrt|villa buth|trauerhalle|friedhof|krankenhaus|hospital|spital|lazarett|obóz|asyl|'
    r'nemocnice|psychiatr|léčebn|ústav|sanatori|heilstätte|klinik|irrenanstalt|chorobinec|starobinec|domov|'
    r'auschwitz|fossoli|risiera|ferramonti|carcere|birkenau|treblinka|sobibor|majdanek|dachau|buchenwald|bergen-belsen|'
    r'mauthausen|ravensbrück|westerbork',
    re.I,
)

NON_CITY_RES = {'residenza ignota', 'francia meridionale', 'jugoslavia', 'francia'}
RES_ALIAS = {
    'aquila': "L'Aquila",
    'coo': 'Kos',
    'cos': 'Kos',
    'rodi, lucca': 'Rodi',
    'vienna, berlino, milano': 'Milano',
    'rehovot, kibbutz ghivat brenner': 'Rehovot',
}
NON_CITY_BP = {
    'luogo_ignoto', 'italia', 'ungheria', 'jugoslavia', 'polonia', 'germania', 'francia', 'austria',
    'romania', 'russia', 'cecoslovacchia', 'grecia', 'turchia', 'svizzera', 'olanda', 'belgio',
    'egitto', 'libia', 'siria', 'palestina', 'bulgaria', 'croazia', 'serbia', 'bosnia', 'ucraina',
    'lituania', 'lettonia', 'estonia', 'spagna', 'portogallo', 'inghilterra', 'gran_bretagna',
    'stati_uniti', 'argentina', 'brasile', 'tunisia', 'algeria', 'marocco', 'albania', 'slovenia',
    'slovacchia', 'galizia', 'boemia', 'moravia', 'slesia', 'bukovina', 'transilvania', 'dalmazia',
    'istria', 'trentino', 'alto_adige', 'piemonte', 'lombardia', 'veneto', 'toscana', 'lazio',
    'campania', 'sicilia', 'sardegna', 'calabria', 'puglia', 'emilia', 'liguria', 'marche', 'umbria',
    'abruzzo', 'friuli', 'alsazia', 'lorena', 'baviera', 'sassonia', 'prussia', 'austria-ungheria', 'tira',
}

# Coordenadas verificadas en Wikidata (P625, CC0) para ciudades sin coordenadas en cdec-places.json
# o con emparejamiento GeoNames erróneo en el LOD del CDEC (p. ej. Belgrado→Colombia, Leningrado→México, Bagdad→Uzbekistán, Zenta→México).
EXTRA_CITIES = {
    'imola': ('Imola', 'Imola', 'Q50195', 44.353056, 11.714722),
    'frosinone': ('Frosinone', 'Frosinone', 'Q13413', 41.633333, 13.350000),
    'napoli': ('Napoli', 'Naples', 'Q2634', 40.835833, 14.248611),
    'pescara': ('Pescara', 'Pescara', 'Q2704', 42.464278, 14.214189),
    'rimini': ('Rimini', 'Rimini', 'Q13369', 44.059444, 12.568333),
    'lonigo': ('Lonigo', 'Lonigo', 'Q47385', 45.383333, 11.383333),
    'villa biscossi': ('Villa Biscossi', 'Villa Biscossi', 'Q3598', 45.083333, 8.783333),
    'rehovot': ('Rehovot', 'Rehovot', 'Q207350', 31.891389, 34.807778),
    'zagabria': ('Zagreb (Zagabria)', 'Zagreb', 'Q1435', 45.813056, 15.977222),
    'salonicco': ('Thessaloniki (Salonicco)', 'Thessaloniki', 'Q17151', 40.640278, 22.935556),
    'plovdiv': ('Plovdiv', 'Plovdiv', 'Q459', 42.142086, 24.741454),
    'mosca': ('Moskau', 'Moscow', 'Q649', 55.750556, 37.617500),
    'gerusalemme': ('Jerusalem', 'Jerusalem', 'Q1218', 31.776679, 35.234156),
    'riga': ('Riga', 'Riga', 'Q1773', 56.947500, 24.106944),
    'sussak': ('Fiume (Rijeka)', 'Rijeka', 'Q1647', 45.327063, 14.442176),
    'belgrado': ('Belgrad', 'Belgrade', 'Q3711', 44.817778, 20.456944),
    'leningrado': ('Sankt Petersburg', 'Saint Petersburg', 'Q656', 59.950000, 30.316667),
    'bagdad': ('Baghdad', 'Baghdad', 'Q1530', 33.315200, 44.366100),
    'zenta': ('Senta (Zenta)', 'Senta', 'Q372053', 45.931389, 20.090000),
    'praga': ('Praha (Prag)', 'Prague', 'Q1085', 50.087500, 14.421389),
    'odessa': ('Odessa', 'Odesa', 'Q1874', 46.484167, 30.732500),
    'novi_sad': ('Novi Sad', 'Novi Sad', 'Q55630', 45.251667, 19.836944),
    'novi sad': ('Novi Sad', 'Novi Sad', 'Q55630', 45.251667, 19.836944),
}

# Envolventes por país CDEC (min_lat, max_lat, min_lon, max_lon) para descartar coordenadas GeoNames
# en el país equivocado (p. ej. Praga -> Varsovia, Svalana/Ungheria -> Noruega, Kimberley/Germania -> Sudáfrica).
COUNTRY_BBOX = {
    'italia': (35.4, 47.2, 6.5, 18.7), 'italy': (35.4, 47.2, 6.5, 18.7),
    'germania': (47.2, 55.1, 5.8, 15.1),
    'polonia': (48.9, 55.0, 14.0, 26.5),
    'austria': (46.3, 49.1, 9.4, 17.2),
    'francia': (41.3, 51.2, -5.2, 9.7),
    'ungheria': (45.5, 49.0, 16.0, 23.5),
    'croazia': (42.3, 46.6, 13.4, 19.5),
    'grecia': (34.7, 41.8, 19.3, 29.7), 'dodecaneso': (35.3, 37.6, 26.0, 29.7),
    'repubblica ceca': (48.5, 51.1, 12.0, 18.9), 'cecoslovacchia': (47.7, 51.1, 12.0, 22.6),
    'ucraina': (44.3, 52.4, 22.1, 40.3),
    'romania': (43.6, 48.3, 20.2, 29.8),
    'slovacchia': (47.7, 49.7, 16.8, 22.6),
    'turchia': (35.8, 42.2, 25.6, 44.9),
    'russia': (41.1, 77.0, 19.6, 180.0),
    'belgio': (49.4, 51.6, 2.5, 6.5),
    'serbia': (41.8, 46.2, 18.8, 23.1),
    'jugoslavia': (40.8, 46.9, 13.3, 23.1),
    'slovenia': (45.4, 46.9, 13.3, 16.6),
    'bosnia erzegovina': (42.5, 45.3, 15.7, 19.7),
    'macedonia': (40.8, 42.4, 20.4, 23.1),
    'svizzera': (45.8, 47.9, 5.9, 10.6),
    'paesi bassi': (50.7, 53.6, 3.3, 7.3),
    'bielorussia': (51.2, 56.2, 23.1, 32.8),
    'lituania': (53.8, 56.5, 20.9, 26.9),
    'lettonia': (55.6, 58.1, 20.9, 28.3),
    'bulgaria': (41.2, 44.3, 22.3, 28.7),
    'gran bretagna': (49.8, 60.9, -8.7, 1.8), 'inghilterra': (49.8, 55.9, -6.5, 1.8),
    'spagna': (35.9, 43.9, -9.4, 4.4),
    'egitto': (22.0, 31.7, 24.6, 36.9),
    'libia': (19.5, 33.2, 9.3, 25.2),
    'tunisia': (30.2, 37.6, 7.5, 11.7),
    'algeria': (18.9, 37.2, -8.7, 12.0),
    'marocco': (27.6, 36.0, -13.2, -0.9),
    'siria': (32.3, 37.4, 35.6, 42.4),
    'iraq': (29.0, 37.4, 38.7, 48.7),
    'israele': (29.4, 33.4, 34.2, 35.9), 'palestina': (31.2, 33.4, 34.2, 35.9),
    'stati uniti d america': (24.4, 49.5, -125.0, -66.8),
    'canada': (41.6, 83.2, -141.1, -52.6),
    'argentina': (-55.1, -21.7, -73.6, -53.5),
    'uruguay': (-35.0, -30.0, -58.5, -53.0),
    'brasile': (-33.8, 5.3, -74.0, -34.7),
    'svezia': (55.3, 69.1, 10.9, 24.2),
    'cipro': (34.5, 35.8, 32.2, 34.7),
    'lussemburgo': (49.4, 50.2, 5.7, 6.6),
    'repubblica di san marino': (43.8, 44.0, 12.4, 12.6),
    'principato di monaco': (43.7, 43.8, 7.4, 7.46),
    'azerbaijan': (38.3, 41.9, 44.7, 50.9),
    'yemen': (12.1, 19.0, 42.5, 54.6),
}


def coord_in_country(la, lo, country_uris, places):
    "Comprueba que (la, lo) caiga dentro de la envolvente del país indicado por el CDEC."
    if not country_uris:
        return True
    keys = []
    for cu in country_uris:
        sl = cu.rstrip('/').split('/')[-1].replace('_', ' ').lower()
        if sl in COUNTRY_BBOX:
            keys.append(sl)
        elif cu in places:
            for lb in places[cu].get('labels') or []:
                ll = lb.strip().lower()
                if ll in COUNTRY_BBOX:
                    keys.append(ll)
    if not keys:
        return True
    return any(COUNTRY_BBOX[k][0] <= la <= COUNTRY_BBOX[k][1] and COUNTRY_BBOX[k][2] <= lo <= COUNTRY_BBOX[k][3] for k in keys)

EN_NAMES = {
    'Roma': 'Rome', 'Milano': 'Milan', 'Firenze': 'Florence', 'Venezia': 'Venice',
    'Torino': 'Turin', 'Genova': 'Genoa', 'Napoli': 'Naples', 'Padova': 'Padua',
    'Mantova': 'Mantua', 'Rodi': 'Rhodes', 'Fiume': 'Rijeka', 'Pola': 'Pula',
    'Trieste': 'Trieste', 'Livorno': 'Livorno', 'Bolzano': 'Bolzano', 'Trento': 'Trento',
    'Vienna': 'Vienna', 'Varsavia': 'Warsaw', 'Parigi': 'Paris', 'Berlino': 'Berlin',
    'Anversa': 'Antwerp', 'Bruxelles': 'Brussels', 'Amburgo': 'Hamburg', 'Cracovia': 'Kraków',
    'Lipsia': 'Leipzig', 'Leopoli': 'Lviv', 'Francoforte': 'Frankfurt', 'Strasburgo': 'Strasbourg',
    'Monaco di Baviera': 'Munich', 'Marsiglia': 'Marseille', 'Smirne': 'Izmir', 'Belgrado': 'Belgrade',
}


def nrm_js(t):
    t = unicodedata.normalize('NFD', str(t or ''))
    t = re.sub('[\u0300-\u036f]', '', t).lower().replace('ß', 'ss')
    return re.sub(r'[^a-z0-9]+', ' ', t).strip()


def slug(s):
    s = (s or '').replace('ł', 'l').replace('Ł', 'L').replace('ß', 'ss')
    s = s.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue')
    s = V50.strip(s).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'x'


def hav(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(a))


def norms(name):
    s = (name or '').replace('ß', 'ss')
    out = set()
    parts = [s]
    if ',' in s:
        a, _, b = s.partition(',')
        if a.strip() and b.strip():
            parts.append(b.strip() + ' ' + a.strip())
    for t in parts:
        w = [x for x in re.sub(r'[^a-z ]', ' ', V50.strip(t).casefold()).split() if x not in FORCED]
        if not w:
            continue
        out.add(' '.join(w))
        if len(w) >= 2:
            out.add(w[0] + ' ' + w[-1])
    return out


def year(s):
    m = re.search(r'(1[89]\d\d|20\d\d)', str(s or ''))
    return m.group(1) if m else ''


def fmt_date(s):
    s = (s or '').strip().replace('O', '0').replace('o', '0')
    if not s or s == '0':
        return ''
    if re.fullmatch(r'\d{8}', s):
        return f'{s[:4]}-{s[4:6]}-{s[6:]}'
    if re.fullmatch(r'\d{6}', s):
        return f'{s[:4]}-{s[4:6]}'
    if re.fullmatch(r'\d{4}', s):
        return s
    return ''


def fmt_name(p):
    fn = (p.get('fn') or [''])[0].strip()
    ln = (p.get('ln') or [''])[0].strip()
    if fn and ln:
        if 'ignot' in fn.lower():
            return f'{ln} (nome ignoto)'
        return f'{fn} {ln}'
    lab = (p.get('label') or [''])[0].strip()
    if ',' in lab:
        a, _, b = lab.partition(',')
        if a.strip() and b.strip():
            if 'ignot' in b.lower():
                return f'{a.strip()} (nome ignoto)'
            return f'{b.strip()} {a.strip()}'
    return lab


def sort_key(name):
    toks = [t for t in nrm_js(name).split() if t]
    if not toks:
        return ''
    if len(toks) >= 3 and toks[-2:] == ['nome', 'ignoto']:
        return toks[0] + ' ' + ' '.join(toks)
    return toks[-1] + ' ' + ' '.join(toks)



BIRTH_KW = re.compile(r"\b(nat[oaie]|geboren|geb\.?|jg\.?|jahrgang|born|n[ée]e)(?![a-zà-ÿ])[^0-9]{0,12}(?:\d{1,2}[./]\s*\d{1,2}[./]\s*)?((?:18|19|20)\d\d)", re.I)
INSCRIPTIONS = {}
STONES_BY_ID = {}
NOCITY_KM = 5.0


def plaque_birth_years(r):
    """Años de nacimiento posibles de una placa: campo b y, en la inscripción, el año tras «nato/nata/geboren/Jg.».
    Sin año de nacimiento reconocible -> {''} (placa sin año: mismo nombre y misma ciudad = posible duplicado)."""
    ys = set()
    if year(r.get('b')):
        ys.add(year(r.get('b')))
    i = r.get('i') or INSCRIPTIONS.get(r.get('id'), '')
    for m in BIRTH_KW.finditer(i or ''):
        ys.add(m.group(2))
    return ys or {''}


CITY_ALIAS = {'roma': 'roma', 'firenze': 'firenze', 'florence': 'firenze', 'florenz': 'firenze', 'bologna': 'bologna',
              'ferrara': 'ferrara', 'trieste': 'triest', 'triest': 'triest', 'venezia': 'venedig', 'venice': 'venedig',
              'venedig': 'venedig', 'torino': 'torino', 'turin': 'torino', 'milano': 'milano', 'milan': 'milano',
              'mailand': 'milano', 'genova': 'genova', 'genoa': 'genova', 'genua': 'genova', 'fiume': 'rijeka',
              'rijeka': 'rijeka', 'livorno': 'livorno', 'padova': 'padua', 'padua': 'padua', 'verona': 'verona',
              'lucca': 'lucca', 'napoli': 'naples', 'naples': 'naples', 'mantova': 'mantua', 'mantua': 'mantua'}


def city_key(c):
    f = re.sub(r'[^a-z]', '', V50.strip(str(c or '')).casefold())
    return CITY_ALIAS.get(f, f)


def plaque_city_index():
    for r in json.load(open(f'{REPO}/data/stones.json', encoding='utf-8')).get('stones') or []:
        if isinstance(r, dict):
            STONES_BY_ID[r.get('id')] = r
            if r.get('i'):
                INSCRIPTIONS[r.get('id')] = r['i']
    """nombre normalizado -> [(ciudad, año)] de todas las placas (año de b o, si falta, de la inscripción i)."""
    idx = collections.defaultdict(list)
    seen = set()
    for f in [f'{REPO}/data/stones.json'] + sorted(glob.glob(f'{REPO}/data/*-added-*.json')):
        d = json.load(open(f, encoding='utf-8'))
        for k in ('stones', 'items', 'records', 'added'):
            for r in d.get(k) or []:
                if not isinstance(r, dict) or not r.get('n') or r.get('id') in seen:
                    continue
                seen.add(r.get('id'))
                ys = plaque_birth_years(r)
                s0 = STONES_BY_ID.get(r.get('id')) or {}
                la, lo = r.get('la', s0.get('la')), r.get('lo', s0.get('lo'))
                ck = city_key(r.get('c') or s0.get('c'))
                for v in norms(r['n']):
                    for y in ys:
                        idx[v].append((ck, y, la, lo))
    s = json.load(open(f'{REPO}/data/v38/search.json', encoding='utf-8'))
    for k in range(len(s['id'])):
        if s['id'][k] in seen:
            continue
        for v in norms(s['n'][k]):
            idx[v].append((city_key(s['c'][k]), year(s['b'][k]), None, None))
    return idx


def same_city(c, la, lo, cc, cm):
    """Placa con ciudad: misma clave de ciudad. Placa sin ciudad: solo por distancia real (<= 5 km del ancla CDEC)."""
    if c:
        return c in cc
    if isinstance(la, (int, float)) and isinstance(lo, (int, float)):
        return hav(float(la), float(lo), cm['la'], cm['lo']) <= NOCITY_KM * 1000.0
    return False


def year_compatible(y, yb):
    """Posible duplicado: placa sin año, CDEC sin año, mismo año o ±1."""
    if not y or not yb:
        return True
    return abs(int(y) - int(yb)) <= 1


def load_plaques_and_cc0():
    plaque_q, plaque_names, plaque_pts = set(), {}, []
    for f in [f'{REPO}/data/stones.json'] + sorted(glob.glob(f'{REPO}/data/*-added-*.json')):
        d = json.load(open(f, encoding='utf-8'))
        for k in ('stones', 'items', 'records', 'added'):
            for r in d.get(k) or []:
                if not isinstance(r, dict):
                    continue
                for v in r.values():
                    if isinstance(v, str) and re.fullmatch(r'Q\d+', v):
                        plaque_q.add(v)
                if r.get('n'):
                    y = year(r.get('b') or r.get('i'))
                    for v in norms(r['n']):
                        plaque_names.setdefault(v, set()).add(y)
                la, lo = r.get('la'), r.get('lo')
                if isinstance(la, (int, float)) and isinstance(lo, (int, float)):
                    plaque_pts.append((float(la), float(lo)))
    s = json.load(open(f'{REPO}/data/v38/search.json', encoding='utf-8'))
    for k in range(len(s['id'])):
        if re.fullmatch(r'Q\d+', s['id'][k] or ''):
            plaque_q.add(s['id'][k])
        y = year(s['b'][k])
        for v in norms(s['n'][k]):
            plaque_names.setdefault(v, set()).add(y)

    lamp_q, lamp_names, cc0_pts = set(), {}, []
    for f in glob.glob(f'{REPO}/data/lamparas/c/*.json'):
        for x in json.load(open(f, encoding='utf-8'))['lamps']:
            lamp_q.add(x['id'])
            y = (x.get('b') or '')[:4]
            for v in norms(x['n']):
                lamp_names.setdefault(v, []).append((x['id'], y))
            cc0_pts.append((float(x['la']), float(x['lo'])))
    lamp_q |= {x for x in V50.blocked_ids() if x.startswith('Q')}
    for x in V50.quarantined_lamps():
        for v in norms(x['n']):
            lamp_names.setdefault(v, []).append((x['id'], (x.get('b') or '')[:4]))
    return plaque_q, plaque_names, plaque_pts, lamp_q, lamp_names, cc0_pts


def place_ring(la0, lo0, n, near_plaques, near_lamps):
    """Misma colocación en anillos que tools/lamparas_v52.py (SP=8m, CLEAR=60m de placas, >=8m de otras lámparas)."""
    cos0 = math.cos(math.radians(la0))
    px = [(lo - lo0) * M_LAT * cos0 for _, lo in near_plaques]
    py = [(la - la0) * M_LAT for la, _ in near_plaques]
    lx = [(lo - lo0) * M_LAT * cos0 for _, lo in near_lamps]
    ly = [(la - la0) * M_LAT for la, _ in near_lamps]
    c2 = CLEAR * CLEAR
    s2 = (SP - 0.05) ** 2
    pts = []
    r = R_IN
    while len(pts) < n and r <= 1500.0:
        cnt = max(6, int(math.floor(2 * math.pi * r / SP)))
        for i in range(cnt):
            if len(pts) >= n:
                break
            ang = 2 * math.pi * i / cnt
            x, y = r * math.cos(ang), r * math.sin(ang)
            ok = True
            for k in range(len(px)):
                if (x - px[k]) ** 2 + (y - py[k]) ** 2 < c2:
                    ok = False
                    break
            if not ok:
                continue
            for k in range(len(lx)):
                if (x - lx[k]) ** 2 + (y - ly[k]) ** 2 < s2:
                    ok = False
                    break
            if ok:
                pts.append((la0 + y / M_LAT, lo0 + x / (M_LAT * cos0), r))
                lx.append(x)
                ly.append(y)
        r += SP
    return pts


def main():
    vic = json.load(open(CDEC_VIC, encoding='utf-8'))
    places = json.load(open(CDEC_PLACES, encoding='utf-8'))
    wd_coords = json.load(open(CDEC_WD_COORDS, encoding='utf-8')) if os.path.exists(CDEC_WD_COORDS) else {}
    lidx = json.load(open(f'{REPO}/data/lamparas/index.json', encoding='utf-8'))

    plaque_q, plaque_names, plaque_pts, lamp_q, lamp_names, cc0_pts = load_plaques_and_cc0()

    def grid_index(pts):
        g = collections.defaultdict(list)
        for la, lo in pts:
            g[(int(math.floor(la * 20)), int(math.floor(lo * 20)))].append((la, lo))
        return g

    def query_grid(g, la, lo):
        cx, cy = int(math.floor(la * 20)), int(math.floor(lo * 20))
        out = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for pla, plo in g.get((cx + dx, cy + dy), ()):
                    if abs(pla - la) < 0.03 and abs(plo - lo) < 0.05:
                        out.append((pla, plo))
        return out

    p_grid = grid_index(plaque_pts)
    l_grid = grid_index(cc0_pts)

    lidx_by_q = {c['q']: c for c in lidx['ciudades'] if c.get('q')}
    lidx_keys = {c['k'] for c in lidx['ciudades']}
    lidx_list = lidx['ciudades']

    cdec_by_lab = {}
    for u, v in places.items():
        if not v.get('lat') or not v.get('lon'):
            continue
        try:
            la, lo = float(v['lat']), float(v['lon'])
        except ValueError:
            continue
        if abs(la) < 1 and abs(lo) < 1:
            continue
        if any(CAMP.search(lab) for lab in v.get('labels') or []):
            continue
        qids = [re.search(r'Q\d+', s).group(0) for s in v.get('same') or [] if 'wikidata.org' in s and re.search(r'Q\d+', s)]
        q0 = qids[0] if qids else ''
        is_elne = any(lb.lower() == 'elne' for lb in v.get('labels') or [])
        src_anc = 'cdec'
        if q0 and q0 in wd_coords and not is_elne:
            la, lo = wd_coords[q0]['la'], wd_coords[q0]['lo']
            src_anc = 'wikidata'
        if not coord_in_country(la, lo, v.get('country') or [], places):
            continue
        rec = {'uri': u, 'labels': v.get('labels') or [], 'la': la, 'lo': lo, 'q': q0, 'a': src_anc}
        for lab in rec['labels']:
            lk = lab.lower()
            prev = cdec_by_lab.get(lk)
            if prev is None or (rec['q'] and not prev['q']):
                cdec_by_lab[lk] = rec

    def _name_tokens(s_in):
        out = set()
        if not s_in:
            return out
        t = nrm_js(s_in)
        if t:
            out.add(t)
        for part in re.split(r'[()/,-]+', str(s_in)):
            pt = nrm_js(part)
            if len(pt) >= 3:
                out.add(pt)
        return out

    def match_existing_city(name, en, qid, la, lo):
        if qid and qid in lidx_by_q:
            return lidx_by_q[qid]
        # Si la ciudad CDEC tiene su propio Q-id de Wikidata (p. ej. Belgrado Q3711), nunca fusionarla
        # por proximidad con otra ciudad CC0 de distinto Q-id (p. ej. Žarkovo Q2741366).
        if qid:
            return None
        cand_names = _name_tokens(name) | _name_tokens(en) | _name_tokens(EN_NAMES.get(name, ''))
        # Alias habituales sin Q-id en CDEC (p. ej. Bucarest -> Bukarest, Bielsko -> Bielsko-Biała)
        extra_alias = {'bucarest': 'bukarest', 'bielsko': 'bielsko biala', 'mergentheim': 'bad mergentheim',
                       'vienna': 'wien', 'parigi': 'paris', 'berlino': 'berlin', 'varsavia': 'warszawa',
                       'cracovia': 'krakow', 'breslavia': 'wroclaw', 'leopoli': 'lwiw', 'lipsia': 'leipzig',
                       'francoforte': 'frankfurt am main', 'anversa': 'antwerpen', 'strasburgo': 'strassburg',
                       'marsiglia': 'marseille', 'monaco di baviera': 'munchen', 'salisburgo': 'salzburg',
                       'amburgo': 'hamburg', 'tarnopol': 'ternopil', 'cernauti': 'czernowitz', 'odessa': 'odessa'}
        for cn in list(cand_names):
            if cn in extra_alias:
                cand_names.add(extra_alias[cn])
        # 1) Mismo nombre (o alias) a <= 15 km
        best_n, bd_n = None, 15000.0
        for c in lidx_list:
            if abs(c['la'] - la) > 0.18 or abs(c['lo'] - lo) > 0.25:
                continue
            d = hav(la, lo, c['la'], c['lo'])
            if d < bd_n:
                c_names = _name_tokens(c['c']) | _name_tokens(c.get('en', '')) | {nrm_js(c['k'])}
                if cand_names & c_names:
                    best_n, bd_n = c, d
        if best_n:
            return best_n
        # 2) Variante histórica/extranjera sin Q-id del mismo núcleo urbano: solo a < 2 km
        best, bd = None, 2000.0
        for c in lidx_list:
            if abs(c['la'] - la) > 0.03 or abs(c['lo'] - lo) > 0.05:
                continue
            d = hav(la, lo, c['la'], c['lo'])
            if d < bd:
                best, bd = c, d
        return best

    excl = collections.Counter()
    by_city = collections.defaultdict(list)
    city_meta = {}
    used_new_keys = set(lidx_keys)

    def get_city_key(name, en, qid, la, lo, anc_src):
        ex = match_existing_city(name, en, qid, la, lo)
        if ex:
            k = ex['k']
            if k not in city_meta:
                city_meta[k] = {
                    'k': k, 'q': ex.get('q', ''), 'c': ex['c'], 'en': ex.get('en', ''),
                    'la': ex['la'], 'lo': ex['lo'], 'a': ex.get('a', 'wikidata'), 'shared': True,
                }
            return k
        nm_toks = _name_tokens(name) | _name_tokens(en)
        for k, cm in city_meta.items():
            if cm.get('shared'):
                continue
            if qid and cm.get('q'):
                if qid == cm['q']:
                    return k
                continue
            d = hav(la, lo, cm['la'], cm['lo'])
            if d < 5000.0 and (nm_toks & (_name_tokens(cm['c']) | _name_tokens(cm.get('en', '')))):
                return k
            if not qid and not cm.get('q') and d < 1500.0:
                return k
        base = slug(name)
        k = base
        if k in used_new_keys:
            k = base + '-cdec'
        n_suf = 2
        while k in used_new_keys:
            k = f'{base}-cdec-{n_suf}'
            n_suf += 1
        used_new_keys.add(k)
        city_meta[k] = {
            'k': k, 'q': qid, 'c': name, 'en': en if (en and en != name) else '',
            'la': round(la, 6), 'lo': round(lo, 6), 'a': anc_src, 'shared': False,
        }
        return k

    blocked = V50.blocked_ids()
    for uri, p in vic['personas'].items():
        if 'cdec-' + uri.rstrip('/').split('/')[-1] in blocked:
            excl['retirada_cuarentena'] += 1
            continue
        if any(str(x).lower() == 'true' for x in p.get('surv') or []):
            excl['survivor_flag'] += 1
            continue
        if any('sopravv' in str(e).lower() for e in p.get('ev') or []):
            excl['survivor_event'] += 1
            continue
        dd_fmt = fmt_date((p.get('dd') or [''])[0])
        yd = year(dd_fmt)
        if yd and int(yd) >= 1946:
            excl['death_ge_1946'] += 1
            continue

        raw_label = (p.get('label') or [''])[0].strip()
        dn = fmt_name(p)
        if not dn:
            excl['no_name'] += 1
            continue
        bd_fmt = fmt_date((p.get('bd') or [''])[0])
        yb = year(bd_fmt)
        wds = [re.search(r'Q\d+', x).group(0) for x in p.get('same') or [] if 'wikidata.org' in x and re.search(r'Q\d+', x)]

        hit = None
        for q in wds:
            if q in plaque_q:
                hit = 'placa_qid'
                break
            if q in lamp_q:
                hit = 'lampara_qid'
                break
        if not hit:
            all_ns = norms(raw_label) | norms(dn)
            for a in (p.get('alt') or []) + (p.get('married') or []):
                all_ns |= norms(a)
            for v in all_ns:
                if yb and yb in plaque_names.get(v, ()):
                    hit = 'placa_nombre'
                    break
                for _lid, lyb in lamp_names.get(v, ()):
                    if (yb and lyb == yb) or not yb or not lyb:
                        hit = 'lampara_nombre'
                        break
                if hit:
                    break
        if hit:
            excl[hit] += 1
            continue

        rs = [x.strip() for x in (p.get('res') or []) if x.strip()]
        r0 = rs[0] if rs else ''
        r_low = r0.lower()
        cid = None
        lamp_t = ''
        if r0 and r_low not in NON_CITY_RES:
            r_can = RES_ALIAS.get(r_low, r0)
            rl = r_can.lower()
            if rl in EXTRA_CITIES:
                cn, en, q, la, lo = EXTRA_CITIES[rl]
                cid = get_city_key(cn, en, q, la, lo, 'wikidata')
            elif rl in cdec_by_lab:
                rec = cdec_by_lab[rl]
                cid = get_city_key(r_can, EN_NAMES.get(r_can, ''), rec['q'], rec['la'], rec['lo'], rec['a'])
        if cid is None:
            bps = p.get('bp') or []
            bp0 = bps[0] if bps else ''
            bp_slug = bp0.split('/')[-1].lower() if bp0 else ''
            if bp0 and bp_slug not in NON_CITY_BP:
                if bp_slug in EXTRA_CITIES:
                    cn, en, q, la, lo = EXTRA_CITIES[bp_slug]
                    cid = get_city_key(cn, en, q, la, lo, 'wikidata')
                    lamp_t = 'n'
                elif bp0 in places and places[bp0].get('lat') and places[bp0].get('lon'):
                    v = places[bp0]
                    try:
                        la, lo = float(v['lat']), float(v['lon'])
                    except ValueError:
                        la, lo = 0.0, 0.0
                    labs = v.get('labels') or [bp0.split('/')[-1].replace('_', ' ')]
                    lab0 = labs[0]
                    if (abs(la) >= 1 or abs(lo) >= 1) and lab0.lower().replace(' ', '_') not in NON_CITY_BP and not any(CAMP.search(x) for x in labs):
                        qids = [re.search(r'Q\d+', s).group(0) for s in v.get('same') or [] if 'wikidata.org' in s and re.search(r'Q\d+', s)]
                        q0 = qids[0] if qids else ''
                        src_anc = 'cdec'
                        if q0 and q0 in wd_coords and lab0.lower() != 'elne':
                            la, lo = wd_coords[q0]['la'], wd_coords[q0]['lo']
                            src_anc = 'wikidata'
                        if coord_in_country(la, lo, v.get('country') or [], places):
                            cid = get_city_key(lab0, EN_NAMES.get(lab0, ''), q0, la, lo, src_anc)
                            lamp_t = 'n'

        if cid is None:
            excl['no_clean_place'] += 1
            continue

        num = uri.rstrip('/').split('/')[-1]
        rec = {'id': f'cdec-{num}', 'n': dn, 'b': bd_fmt, 'd': dd_fmt}
        if lamp_t:
            rec['t'] = lamp_t
        rec['_names'] = sorted(norms(raw_label) | norms(dn) | set().union(*[norms(a) for a in (p.get('alt') or []) + (p.get('married') or [])]) if ((p.get('alt') or []) + (p.get('married') or [])) else norms(raw_label) | norms(dn))
        rec['_lab'] = ((p.get('label') or [''])[0].strip().lower(), (p.get('bd') or [''])[0].strip())
        by_city[cid].append(rec)

    # v54 (regla de la v51/v52): mismo nombre en la misma ciudad que una placa sin año -> posible duplicado, sin lámpara.
    pcity = plaque_city_index()
    for k in list(by_city):
        cm = city_meta[k]
        cc = {city_key(cm['c']), city_key(cm.get('en') or '')} - {''}
        keep = []
        for rec in by_city[k]:
            yb = year(rec['b'])
            dup = any(same_city(c, la, lo, cc, cm) and year_compatible(y, yb)
                      for v in rec['_names'] for c, y, la, lo in pcity.get(v, ()))
            if dup:
                excl['placa_mismo_nombre_misma_ciudad_sin_ano'] += 1
            else:
                keep.append(rec)
        if keep:
            by_city[k] = keep
        else:
            del by_city[k]
    # duplicados internos del CDEC: mismo nombre y misma fecha de nacimiento (o ambas desconocidas) en la misma ciudad;
    # se conserva el registro con más datos (fecha de muerte), y a igualdad el de id menor.
    groups = collections.defaultdict(list)
    for k, L in by_city.items():
        for rec in L:
            groups[(k,) + rec['_lab']].append(rec)
    drop = set()
    for g, L in groups.items():
        if len(L) < 2:
            continue
        L2 = sorted(L, key=lambda r: (0 if r['d'] else 1, len(r['id']), r['id']))
        for r in L2[1:]:
            drop.add(r['id'])
            excl['duplicado_interno'] += 1
    if drop:
        for k in list(by_city):
            by_city[k] = [r for r in by_city[k] if r['id'] not in drop]
            if not by_city[k]:
                del by_city[k]
    for L in by_city.values():
        for r in L:
            r.pop('_names', None)
            r.pop('_lab', None)

    if os.path.exists(OUTD):
        shutil.rmtree(OUTD)
    os.makedirs(os.path.join(OUTD, 'c'), exist_ok=True)
    os.makedirs(os.path.join(OUTD, 'buscar'), exist_ok=True)

    ciudades_idx = []
    search_shards = collections.defaultdict(list)
    total_lamps, total_born, shared_cities, new_cities = 0, 0, 0, 0

    for k in sorted(by_city, key=lambda x: (-len(by_city[x]), x)):
        cm = city_meta[k]
        people = sorted(by_city[k], key=lambda r: (sort_key(r['n']), r['id']))
        near_p = query_grid(p_grid, cm['la'], cm['lo'])
        near_l = query_grid(l_grid, cm['la'], cm['lo'])
        pts = place_ring(cm['la'], cm['lo'], len(people), near_p, near_l)
        if len(pts) != len(people):
            raise RuntimeError(f'{k}: solo cupieron {len(pts)} de {len(people)} lámparas')

        lamps_out = []
        rmax = 0.0
        for rec, (la, lo, r) in zip(people, pts):
            la, lo = round(la, 6), round(lo, 6)
            item = {'id': rec['id'], 'n': rec['n'], 'b': rec['b'], 'd': rec['d'], 'la': la, 'lo': lo, 'h': H}
            if rec.get('t'):
                item['t'] = rec['t']
            lamps_out.append(item)
            if r > rmax:
                rmax = r
            l_grid[(int(math.floor(la * 20)), int(math.floor(lo * 20)))].append((la, lo))

        nn = sum(1 for x in lamps_out if x.get('t') == 'n')
        total_lamps += len(lamps_out)
        total_born += nn
        if cm['shared']:
            shared_cities += 1
        else:
            new_cities += 1

        ci = len(ciudades_idx)
        entry = {'k': k, 'q': cm['q'], 'c': cm['c'], 'la': cm['la'], 'lo': cm['lo'], 'n': len(lamps_out), 'r': round(rmax, 1), 'a': cm['a']}
        if cm['en']:
            entry['en'] = cm['en']
        if nn:
            entry['nn'] = nn
        ciudades_idx.append(entry)

        anc_lic = '© OpenStreetMap contributors, ODbL 1.0' if cm['a'] == 'osm' else (
            'Wikidata P625 (CC0 1.0)' if cm['a'] == 'wikidata' else f'Fondazione CDEC (CC BY 4.0, {LIC_URL})'
        )
        cfile = {
            'meta': {
                'ciudad': cm['c'], 'ciudad_en': cm['en'] or cm['c'], 'ciudad_qid': cm['q'],
                'n': len(lamps_out), 'nn': nn, 'lat': cm['la'], 'lon': cm['lo'],
                'r_max': round(rmax, 1), 'clear': CLEAR, 'modo': 'todos',
                'fuente': FUENTE, 'fuente_url': FUENTE_URL,
                'licencia': {'personas': f'CC BY 4.0 ({FUENTE}, {LIC_URL})', 'ancla': anc_lic},
            },
            'lamps': lamps_out,
        }
        json.dump(cfile, open(os.path.join(OUTD, 'c', f'{k}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

        for rec in lamps_out:
            row = [rec['id'], rec['n'], ci, rec['b'], rec['d']] + ([1] if rec.get('t') == 'n' else [])
            seen_ch = set()
            for w in nrm_js(rec['n']).split():
                ch = w[0] if ('a' <= w[0] <= 'z') else '0'
                if ch not in seen_ch:
                    seen_ch.add(ch)
                    search_shards[ch].append(row)

    for ch, rows in sorted(search_shards.items()):
        json.dump({'p': rows}, open(os.path.join(OUTD, 'buscar', f'{ch}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

    idx_out = {
        'v': VERSION,
        'generado': time.strftime('%Y-%m-%d'),
        'fuente': FUENTE,
        'fuente_url': FUENTE_URL,
        'n': total_lamps,
        'nn': total_born,
        'ciudades_n': len(ciudades_idx),
        'ciudades_compartidas': shared_cities,
        'ciudades_nuevas': new_cities,
        'buscar': sorted(search_shards.keys()),
        'licencia': {
            'personas': f'CC BY 4.0 ({FUENTE}, {LIC_URL})',
            'anclas': '© OpenStreetMap contributors, ODbL 1.0; Wikidata P625 (CC0 1.0); Fondazione CDEC (CC BY 4.0)',
        },
        'ciudades': ciudades_idx,
    }
    json.dump(idx_out, open(os.path.join(OUTD, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

    os.makedirs(os.path.join(REPO, '_v54'), exist_ok=True)
    report = {
        'generado': time.strftime('%Y-%m-%d %H:%M'),
        'fuente': FUENTE,
        'licencia': LIC_URL,
        'total_cdec_descargadas': vic['n'],
        'excluidas': dict(excl),
        'colocadas': total_lamps,
        'residencia': total_lamps - total_born,
        'nacimiento': total_born,
        'ciudades_cdec': len(ciudades_idx),
        'ciudades_compartidas_con_cc0': shared_cities,
        'ciudades_nuevas': new_cities,
        'total_ciudades_lamparas': lidx['ciudades_n'] + new_cities,
        'total_lamparas_mapa': lidx['n'] + total_lamps,
        'top_ciudades': [(c['k'], c['c'], c['n'], c.get('nn', 0), c['la'], c['lo']) for c in ciudades_idx[:20]],
    }
    json.dump(report, open(os.path.join(REPO, '_v54', 'cdec-informe.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
