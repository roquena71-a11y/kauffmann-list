#!/usr/bin/env python3
"""v54 — comprobación permanente del conjunto CDEC Italia (data/cdec/, CC BY 4.0). Determinista.
Comprueba separación del conjunto CC0 (data/lamparas/), licencia CC BY 4.0, integridad de índice/ciudades/búsqueda,
sin supervivientes ni muerte >= 1946, distancia >= 60 m a placas y >= 8 m a lámparas CC0 y CDEC, y atribución en UI/créditos."""
import collections
import glob
import json
import math
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(REPO, 'data', 'cdec')
M_LAT = 111320.0
BAD = []


def bad(msg):
    BAD.append(msg)


def hav(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(a))


def main():
    idx_path = os.path.join(D, 'index.json')
    if not os.path.isfile(idx_path):
        print('FALLO: falta data/cdec/index.json')
        sys.exit(1)
    idx = json.load(open(idx_path, encoding='utf-8'))
    lic_p = (idx.get('licencia') or {}).get('personas', '')
    if 'CC BY 4.0' not in lic_p or 'CDEC' not in lic_p:
        bad('index.json: falta licencia CC BY 4.0 / CDEC')

    C = idx.get('ciudades') or []
    files = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(D, 'c', '*.json')))
    keys = sorted(c['k'] for c in C)
    if keys != files:
        bad(f'índice ({len(keys)}) y data/cdec/c ({len(files)}) no coinciden')

    # Check separation from data/lamparas/
    lidx = json.load(open(os.path.join(REPO, 'data', 'lamparas', 'index.json'), encoding='utf-8'))
    if 'CDEC' in json.dumps(lidx):
        bad('data/lamparas/index.json no debe mezclar CDEC (CC BY 4.0) con CC0')

    # Load plaques and CC0 lamps into spatial grid for clearance checks
    def grid(pts):
        g = collections.defaultdict(list)
        for la, lo in pts:
            g[(int(math.floor(la * 20)), int(math.floor(lo * 20)))].append((la, lo))
        return g

    p_pts = []
    for f in [f'{REPO}/data/stones.json'] + sorted(glob.glob(f'{REPO}/data/*-added-*.json')):
        d = json.load(open(f, encoding='utf-8'))
        for k in ('stones', 'items', 'records', 'added'):
            for r in d.get(k) or []:
                if isinstance(r, dict) and isinstance(r.get('la'), (int, float)) and isinstance(r.get('lo'), (int, float)):
                    p_pts.append((float(r['la']), float(r['lo'])))
    p_grid = grid(p_pts)

    cc0_pts = []
    for f in glob.glob(f'{REPO}/data/lamparas/c/*.json'):
        for x in json.load(open(f, encoding='utf-8'))['lamps']:
            cc0_pts.append((float(x['la']), float(x['lo'])))
    cc0_grid = grid(cc0_pts)

    seen_ids = set()
    tot_n, tot_nn = 0, 0
    near_p_fail, near_cc0_fail, near_self_fail = 0, 0, 0

    for c in C:
        p = os.path.join(D, 'c', c['k'] + '.json')
        if not os.path.isfile(p):
            continue
        d = json.load(open(p, encoding='utf-8'))
        m, L = d['meta'], d['lamps']
        if m.get('n') != len(L) or c['n'] != len(L):
            bad(f'{c["k"]}: meta.n / índice ≠ {len(L)}')
        if 'CC BY 4.0' not in (m.get('licencia') or {}).get('personas', ''):
            bad(f'{c["k"]}: sin licencia CC BY 4.0')
        if m.get('r_max', 0) > 1500 or m.get('clear', 0) < 60:
            bad(f'{c["k"]}: r_max={m.get("r_max")} o clear={m.get("clear")}')
        nn = sum(1 for x in L if x.get('t') == 'n')
        if nn != c.get('nn', 0):
            bad(f'{c["k"]}: nn {c.get("nn", 0)} ≠ {nn}')
        tot_n += len(L)
        tot_nn += nn

        # Gather nearby plaques & CC0 lamps for this city
        cx, cy = int(math.floor(c['la'] * 20)), int(math.floor(c['lo'] * 20))
        near_p = [pt for dx in (-1, 0, 1) for dy in (-1, 0, 1) for pt in p_grid.get((cx + dx, cy + dy), ())]
        near_cc0 = [pt for dx in (-1, 0, 1) for dy in (-1, 0, 1) for pt in cc0_grid.get((cx + dx, cy + dy), ())]

        for x in L:
            lid = x.get('id', '')
            if not re.fullmatch(r'cdec-[A-Za-z0-9_-]+', lid):
                bad(f'{c["k"]}: id inválido {lid}')
            if lid in seen_ids:
                bad(f'id duplicado: {lid}')
            seen_ids.add(lid)
            if x.get('d'):
                ym = re.match(r'^(\d{4})', x['d'])
                if ym and int(ym.group(1)) >= 1946:
                    bad(f'{lid}: muerte >= 1946 ({x["d"]})')
            la, lo = x['la'], x['lo']
            for pla, plo in near_p:
                if abs(pla - la) < 0.001 and abs(plo - lo) < 0.002 and hav(la, lo, pla, plo) < 59.5:
                    near_p_fail += 1
                    break
            for cla, clo in near_cc0:
                if abs(cla - la) < 0.0002 and abs(clo - lo) < 0.0003 and hav(la, lo, cla, clo) < 7.8:
                    near_cc0_fail += 1
                    break

        # Pairwise spacing check within city (sample check for huge cities, full for <= 300)
        if len(L) <= 300:
            for i in range(len(L)):
                la1, lo1 = L[i]['la'], L[i]['lo']
                for j in range(i + 1, len(L)):
                    if abs(la1 - L[j]['la']) < 0.00015 and abs(lo1 - L[j]['lo']) < 0.00025:
                        if hav(la1, lo1, L[j]['la'], L[j]['lo']) < 7.8:
                            near_self_fail += 1

    if tot_n != idx.get('n') or tot_nn != idx.get('nn'):
        bad(f'totales índice ({idx.get("n")}/{idx.get("nn")}) ≠ suma ({tot_n}/{tot_nn})')
    if near_p_fail:
        bad(f'{near_p_fail} lámparas CDEC a < 60 m de una placa')
    if near_cc0_fail:
        bad(f'{near_cc0_fail} lámparas CDEC a < 8 m de una lámpara CC0')
    if near_self_fail:
        bad(f'{near_self_fail} pares de lámparas CDEC a < 8 m entre sí')

    # Search shards
    s_files = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(D, 'buscar', '*.json')))
    if s_files != sorted(idx.get('buscar') or []):
        bad('fragmentos buscar/ no coinciden con index.json')

    # Attribution strings in code & credits
    for rel, needles in [
        ('lamparas.js', ['data/cdec/index.json', 'Fondazione CDEC', 'creativecommons.org/licenses/by/4.0/', 'dati.cdec.it/lod/shoah/person/']),
        ('app3d.js', ['data/cdec/index.json', 'Fondazione CDEC', 'creativecommons.org/licenses/by/4.0/']),
        ('LICENCIAS.md', ['Fondazione CDEC', 'data/cdec/', 'creativecommons.org/licenses/by/4.0/']),
        ('impressum.html', ['Fondazione CDEC', 'creativecommons.org/licenses/by/4.0/']),
    ]:
        txt = open(os.path.join(REPO, rel), encoding='utf-8').read()
        for nd in needles:
            if nd not in txt:
                bad(f'{rel}: falta {nd}')

    # v54 regresión de la deduplicación (ids CDEC reales, data/cdec/c)
    placed = set()
    for pth in glob.glob(os.path.join(D, 'c', '*.json')):
        for x in json.load(open(pth, encoding='utf-8')).get('lamps') or []:
            placed.add(x['id'])
    expect = [
        ('cdec-1102', True, 'Elena Calò (Firenze, 1927): placa «nata 1854» = otra persona, se queda'),
        ('cdec-1103', True, 'Elena Calò (Firenze, 1875): placa «nata 1854» = otra persona, se queda'),
        ('cdec-1439', True, 'Elena Calò (Firenze, 1937): placa «nata 1854» = otra persona, se queda'),
        ('cdec-574', True, 'Margherita Ascoli (Bologna): la placa sin ciudad está en Riolo Terme (> 5 km), se queda'),
        ('cdec-1075', False, 'Bruno Cagli (Firenze, 1905): placa «NATO 1904» en Firenze, posible duplicado, fuera'),
        ('cdec-4993', False, 'Eugenio Lipschitz (Fiume): placa sin año a 1,2 km, fuera'),
        ('cdec-7203', False, 'Nives Servadio (Venezia, 1899): placa del Lido «GEBOREN 1900», fuera'),
        ('cdec-7435', False, 'Roberto Sonnino (Genova, 1918): placa «GEBOREN 1917» en Génova, fuera'),
    ]
    for cid, want, why in expect:
        if (cid in placed) != want:
            bad(f'deduplicación: {why} — {cid} {"falta" if want else "sigue en el mapa"}')
    if len({'cdec-3512', 'cdec-3513'} & placed) != 1:
        bad('deduplicación: Esther Hasson (Rodi) debe contar una sola vez (cdec-3512/3513)')
    src = open(os.path.join(REPO, 'tools', 'lamparas_cdec.py'), encoding='utf-8').read()
    if '\x08' in src:
        bad('tools/lamparas_cdec.py contiene un carácter de retroceso (\\b mal escrito en una expresión)')
    sys.path.insert(0, os.path.join(REPO, 'tools'))
    import importlib.util
    spec = importlib.util.spec_from_file_location('lamparas_cdec', os.path.join(REPO, 'tools', 'lamparas_cdec.py'))
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    for txt, yy in [('QUI ABITAVA BRUNO CAGLI NATO 1904 ARRESTATO 22.3.1944', '1904'), ('Elena Calò | nata 1854 | deportata', '1854'),
                    ('HIER WOHNTE|UGO MILLA|GEBOREN 1893|VERHAFTET 13.10.1943', '1893'), ('JG. 1888|VERHAFTET 22.9.1943', '1888')]:
        if gen.plaque_birth_years({'i': txt}) != {yy}:
            bad(f'año de nacimiento de la inscripción mal leído: {txt!r} -> {gen.plaque_birth_years({"i": txt})}')
    cm = {'la': 44.493889, 'lo': 11.342778}
    if gen.same_city('', None, None, {'bologna'}, cm) or gen.same_city('', 44.2755, 11.7232, {'bologna'}, cm):
        bad('una placa sin ciudad (o a > 5 km) cuenta como misma ciudad')
    if not gen.same_city('', 44.49, 11.34, {'bologna'}, cm):
        bad('una placa sin ciudad a < 5 km no cuenta como misma ciudad')

    # v54 regresión geocodificación y fusión de ciudades (auditoría 1)
    by_pid = {}
    for pth in glob.glob(os.path.join(D, 'c', '*.json')):
        ck = os.path.basename(pth)[:-5]
        for x in json.load(open(pth, encoding='utf-8')).get('lamps') or []:
            by_pid[x['id']] = ck
    for cid, want_c in [
        ('cdec-4221', 'prag'), ('cdec-4313', 'prag'),
        ('cdec-6608', 'odessa'),
        ('cdec-1469', 'belgrad'), ('cdec-1496', 'belgrad'),
        ('cdec-6800', 'mede'), ('cdec-4883', 'villa-biscossi'),
    ]:
        if by_pid.get(cid) != want_c:
            bad(f'geocodificación: {cid} está en {by_pid.get(cid)!r}, debería estar en {want_c!r}')
    for bad_k in ('odessa-cdec', 'svalana', 'kimberley', 'zarkovo'):
        if bad_k in keys:
            bad(f'ciudad errónea presente en data/cdec: {bad_k}')
    for keep_k in ('belgrad', 'mede', 'villa-biscossi', 'sosnowiec', 'saint-ouen', 'rozniatow'):
        if keep_k not in keys:
            bad(f'ciudad propia desaparecida de data/cdec: {keep_k}')
    for ex_id in ('cdec-4288', 'cdec-6984'):
        if ex_id in by_pid:
            bad(f'{ex_id} con coordenada fuera de su país CDEC debería quedar excluida')
    if gen.coord_in_country(52.26035, 21.03706, ['http://dati.cdec.it/lod/shoah/place/Repubblica_Ceca'], {}):
        bad('coord_in_country aceptó Varsovia como República Checa')
    if gen.coord_in_country(61.29689, 6.63741, ['http://dati.cdec.it/lod/shoah/place/Ungheria'], {}):
        bad('coord_in_country aceptó Noruega como Hungría')

    # v54 regresión i18n: atribución CDEC en es/de/en (app3d.js) y las 7 cadenas CDEC en S.es/S.de/S.en (lamparas.js)
    app_txt = open(os.path.join(REPO, 'app3d.js'), encoding='utf-8').read()
    about_blocks = re.findall(r'aboutHtml:m=>' + chr(96) + r'[\s\S]*?</p>' + chr(96), app_txt)
    if len(about_blocks) != 3:
        bad(f'app3d.js: se esperaban 3 bloques aboutHtml (es/de/en), hay {len(about_blocks)}')
    else:
        for lg, blk in zip(('es', 'de', 'en'), about_blocks):
            for nd in ('data/cdec/index.json', 'Fondazione CDEC', 'creativecommons.org/licenses/by/4.0/'):
                if nd not in blk:
                    bad(f'app3d.js I18N.{lg}.aboutHtml: falta {nd}')
    lamp_txt = open(os.path.join(REPO, 'lamparas.js'), encoding='utf-8').read()
    cdec_keys = ('cdecLabel', 'plaqueCityCdec', 'plaqueBirthCdec', 'plaqueSrcCdec', 'plaqueSrcCdecOsm', 'listNoteCdec', 'listNoteBoth')
    m_s = re.search(r'const S = \{([\s\S]*?)\n  \};', lamp_txt)
    if not m_s:
        bad('lamparas.js: no se encontró el bloque S de i18n')
    else:
        body = m_s.group(1)
        parts = re.split(r'\n    (es|de|en):\{', '\n' + body)
        lang_map = {parts[i]: parts[i + 1] for i in range(1, len(parts), 2)}
        for lg in ('es', 'de', 'en'):
            if lg not in lang_map:
                bad(f'lamparas.js: falta idioma S.{lg}')
                continue
            for ck in cdec_keys:
                if f'{ck}:' not in lang_map[lg]:
                    bad(f'lamparas.js S.{lg}: falta la cadena CDEC {ck}')
        key_sets = {lg: set(re.findall(r'(?:^|[,{\s])([a-zA-Z][a-zA-Z0-9_]*):(?=[\'(])', lang_map[lg])) for lg in ('es', 'de', 'en') if lg in lang_map}
        if len(key_sets) == 3 and not (key_sets['es'] == key_sets['de'] == key_sets['en']):
            bad(f'lamparas.js: claves S desalineadas entre es/de/en (de-es={key_sets["de"]^key_sets["es"]}, en-es={key_sets["en"]^key_sets["es"]})')

    if BAD:
        for b in BAD[:25]:
            print('FALLO:', b)
        sys.exit(1)
    print(f'OK cdec-check: {tot_n} lámparas CDEC CC BY 4.0 ({tot_n - tot_nn} residencia, {tot_nn} nacimiento) en {len(C)} ciudades, separación CC0 y atribución OK')


if __name__ == '__main__':
    main()
