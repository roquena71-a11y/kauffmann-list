#!/usr/bin/env python3
"""v50 — comprobación permanente de las lámparas de München y Wien (data/lamparas-*.json). Sin red, determinista.

Implementación INDEPENDIENTE del generador (tools/lamparas_v50.py): otra normalización de nombres, distancias con haversine.
  1. formato: solo id (Q-id), n, b, d, la, lo, h por persona; meta.n = número de lámparas; Q-ids únicos en las dos ciudades
  2. licencias: meta.licencia = CC0 (Wikidata) + ODbL (ancla OSM); ninguna clave de otra fuente
  3. ninguna lámpara a < 60 m (en planta) de cualquier placa del mapa (posición de datos y de dibujo)
  4. ninguna persona con placa: nombre completo normalizado + año de nacimiento contra las 103.599 placas (search.json y datos)
  5. ninguna persona excluida por el generador (campo, incierto, duplicado) aparece en los datos (_v50/lamparas-informe.json)
  6. las lámparas están alrededor de su ayuntamiento (≤ 1 km) y la placa digital dice «Vivió en» / «Wohnte in»
"""
import glob
import json
import math
import os
import re
import sys
import unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
FAIL = []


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


def year(rec):
    m = re.search(r'\b(1[89]\d\d)', str(rec.get('b') or ''))
    if m:
        return m.group(1)
    m = re.search(r'(?:JG|GEB|\*)\.?\s*(?:[\d.\s]+?)?\b(1[89]\d\d)\b', str(rec.get('i') or ''), re.I)
    return m.group(1) if m else ''


def main():
    files = {'muenchen': 'data/lamparas-muenchen.json', 'wien': 'data/lamparas-wien.json'}
    data = {}
    for k, f in files.items():
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            bad('falta ' + f)
            continue
        data[k] = json.load(open(p, encoding='utf-8'))
    if FAIL:
        return 1
    seen = {}
    for k, d in data.items():
        m, L = d['meta'], d['lamps']
        if m.get('n') != len(L):
            bad(f'{k}: meta.n {m.get("n")} ≠ {len(L)} lámparas')
        lic = json.dumps(m.get('licencia', {}), ensure_ascii=False)
        if 'CC0' not in lic or 'ODbL' not in lic:
            bad(f'{k}: meta.licencia sin CC0/ODbL')
        if re.search(r'holocaust\.cz|joods|oorlogsbronnen|ushmm|arolsen', json.dumps(d, ensure_ascii=False), re.I):
            bad(f'{k}: aparece una fuente no permitida')
        for p in L:
            if set(p) != {'id', 'n', 'b', 'd', 'la', 'lo', 'h'}:
                bad(f'{k}: claves inesperadas {sorted(p)}')
                break
            if not re.fullmatch(r'Q\d+', p['id']):
                bad(f'{k}: id no es un Q-id: {p["id"]}')
            if p['id'] in seen:
                bad(f'{k}: {p["id"]} repetido (también en {seen[p["id"]]})')
            seen[p['id']] = k
            if hav(p['la'], p['lo'], m['lat'], m['lon']) > 1000:
                bad(f'{k}: {p["id"]} a más de 1 km del ayuntamiento')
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
    q = pts['q']
    pos += [(pts['pts'][i] / q, pts['pts'][i + 1] / q) for i in range(0, len(pts['pts']), 2)] + [(x[1], x[2]) for x in pts['px']]
    srch = json.load(open(os.path.join(ROOT, 'data/v38/search.json')))
    lite = json.load(open(os.path.join(ROOT, 'data/v38/lite.json')))
    # 3. distancia mínima
    for k, d in data.items():
        m = d['meta']
        near = [(a, b) for a, b in pos if abs(a - m['lat']) < 0.03 and abs(b - m['lon']) < 0.045]
        grid = {}
        for a, b in near:
            grid.setdefault((round(a * 1000), round(b * 1000)), []).append((a, b))
        mind = 1e9
        for p in d['lamps']:
            ga, gb = round(p['la'] * 1000), round(p['lo'] * 1000)
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    for a, b in grid.get((ga + i, gb + j), ()):
                        mind = min(mind, hav(p['la'], p['lo'], a, b))
        if mind < 60.0:
            bad(f'{k}: una lámpara a {mind:.2f} m de una placa (< 60 m)')
        print(f'lamparas-check: {k} {len(d["lamps"])} lámparas, mínima a una placa ' + (f'{mind:.2f} m' if mind < 1e9 else 'más de 110 m') + ' (≥ 60)')
    # 4. duplicados con placas
    idx = set()
    for n, b in zip(srch['n'], srch['b']):
        y = year({'b': b})
        if y:
            idx.add((key(n), y))
    for r in recs:
        y = year(r)
        if r.get('n') and y:
            idx.add((key(r['n']), y))
    dups = [(k, p['id'], p['n']) for k, d in data.items() for p in d['lamps'] if (key(p['n']), (p['b'] or '')[:4]) in idx]
    if dups:
        bad(f'{len(dups)} personas con lámpara ya tienen placa (nombre + año): {dups[:5]}')
    # 5. excluidas por el generador
    inf = os.path.join(ROOT, '_v50', 'lamparas-informe.json')
    if not os.path.exists(inf):
        bad('falta _v50/lamparas-informe.json')
    else:
        I = json.load(open(inf, encoding='utf-8'))
        ex = set()
        for c in I['ciudades'].values():
            for kk in ('excl_campo', 'excl_incierto', 'excl_dup_placa', 'excl_dup_qid'):
                ex |= {x[0] for x in c['detalle'][kk]}
        leak = [q for q in seen if q in ex]
        if leak:
            bad(f'{len(leak)} personas excluidas aparecen en las lámparas: {leak[:5]}')
        if I.get('placas_v49') != lite['ndata']:
            bad(f'el informe se hizo con {I.get("placas_v49")} placas, el mapa tiene {lite["ndata"]}')
        for k, d in data.items():
            if I['ciudades'][k]['lamparas'] != len(d['lamps']):
                bad(f'{k}: el informe dice {I["ciudades"][k]["lamparas"]} lámparas, los datos {len(d["lamps"])}')
    # 6. textos de la placa digital
    js = open(os.path.join(ROOT, 'lamparas.js'), encoding='utf-8').read()
    for t in ("hereLived:'Vivió en'", "hereLived:'Wohnte in'", 'la lámpara marca la ciudad, no la casa', 'Die Lampe markiert die Stadt, nicht das Haus'):
        if t.lower() not in js.lower():
            bad('lamparas.js no dice: ' + t)
    idxh = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    if not re.search(r'src="lamparas\.js\?v=\d+"', idxh):
        bad('index.html no carga lamparas.js')
    if FAIL:
        print(f'lamparas-check: FALLA ({len(FAIL)})')
        return 1
    print(f'lamparas-check: OK — {sum(len(d["lamps"]) for d in data.values())} lámparas ({", ".join(f"{k} {len(d["lamps"])}" for k, d in data.items())}), 0 duplicados con {lite["ndata"]} placas, ≥ 60 m de toda placa')
    return 0


if __name__ == '__main__':
    sys.exit(main())
