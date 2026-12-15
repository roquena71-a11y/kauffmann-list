#!/usr/bin/env python3
"""Tres auditorías INDEPENDIENTES del ciclo de calidad (tools/ciclo_calidad.py). Cada una vuelve a leer la fuente y el mapa
por su cuenta; no usa las decisiones de la rectificación salvo la lista de filas a colocar que tiene que juzgar.
  A · recuento y fidelidad: cada fila de la fuente en exactamente un destino; campos obligatorios; nombre, dirección,
      inscripción y coordenadas IDÉNTICOS a la fuente (no se toca ni se inventa nada); ids únicos y sin choque; caja de la ciudad.
  B · duplicados: pares difusos ≤150 m (dupes.pairs, fuzzy) entre las filas nuevas, el mapa entero y las RETIRADAS;
      además misma fecha completa + apellido en toda la ciudad. Cualquier par con una fila nueva = hallazgo.
  C · posición y atribución: geocodificación INVERSA de la coordenada de la fuente (otra consulta, otro método): la calle
      devuelta debe ser la de la dirección; atribución exacta y permiso (organización, persona, fecha, id de Gmail) presentes;
      en fuentes con «palabra_prohibida» (Wien: no son «Stolpersteine») la atribución no puede contenerla.
Cada función devuelve {'ok': bool, 'motivo': str, 'filas': [(id, motivo), ...]}."""
import json, os, re, sys, hashlib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ciclo_calidad as CC
dupes = CC.dupes

def _src_index(rows): return {r['id']: r for r in rows}

def audit_a(street, rows, res, cfg):
    filas = []; motivo = []
    S = _src_index(rows)
    seen = collections.Counter(x['id'] for b in ('colocar', 'ya_esta', 'sin_colocar', 'excluidas') for x in res[b])
    if set(seen) != set(S): motivo.append('balance: %d en destinos vs %d en la fuente' % (len(seen), len(S)))
    dobles = [k for k, v in seen.items() if v > 1]
    if dobles: motivo.append('filas en dos destinos: %s' % dobles[:5])
    items, _ = CC.map_items()
    other = {s['id'] for s in items if not str(s['id']).startswith(cfg['prefijo'])}
    la0, lo0, la1, lo1 = cfg['caja']
    for r in res['colocar']:
        s = S.get(r['id'])
        if s is None: filas.append((r['id'], 'no_esta_en_la_fuente')); continue
        if r['id'] in other: filas.append((r['id'], 'id_ya_usado')); continue
        for k in ('id', 'n', 'a', 'la', 'lo', 'src', 'lic', 'c', 'cc'):
            if r.get(k) in (None, ''): filas.append((r['id'], 'falta_' + k)); break
        else:
            if r['src'] != cfg['key'] or r['lic'] != cfg['lic'] or not r['id'].startswith(cfg['prefijo']): filas.append((r['id'], 'fuente_o_licencia')); continue
            if r['n'] != s['n'] or r['a'] != s['a']: filas.append((r['id'], 'nombre_o_direccion_cambiados')); continue
            if (s.get('i') or None) != (r.get('i') or None): filas.append((r['id'], 'inscripcion_cambiada')); continue
            if r['la'] != s['sla'] or r['lo'] != s['slo']: filas.append((r['id'], 'coordenada_movida')); continue
            if not (la0 <= r['la'] <= la1 and lo0 <= r['lo'] <= lo1): filas.append((r['id'], 'fuera_de_la_ciudad')); continue
            if s.get('lb') and r.get('lb') != s['lb']: filas.append((r['id'], 'enlace_cambiado'))
    ok = not filas and not motivo
    return {'ok': ok, 'motivo': '; '.join(motivo) or ('%d filas' % len(filas) if filas else ''), 'filas': filas}

def _near(items, rows, pad=0.01):
    if not rows: return []
    la0 = min(r['la'] for r in rows) - pad; la1 = max(r['la'] for r in rows) + pad
    lo0 = min(r['lo'] for r in rows) - pad * 1.5; lo1 = max(r['lo'] for r in rows) + pad * 1.5
    return [s for s in items if la0 <= s['la'] <= la1 and lo0 <= s['lo'] <= lo1]

def audit_b(res, cfg, extra_new=None):
    new = [dict(r) for r in (extra_new if extra_new is not None else res['colocar'])]
    if not new: return {'ok': True, 'motivo': '', 'filas': []}
    items, ret = CC.map_items()
    newids = {r['id'] for r in new}
    base = [s for s in _near(items, new) if s['id'] not in newids]
    rets = [dict(s, id='RET:' + str(s['id'])) for s in _near(ret, new)]
    pool = new + base + rets
    filas = {}
    for kind, a, b, m in dupes.pairs(pool, r=150, fuzzy=True):
        for x, y in ((a, b), (b, a)):
            if x['id'] in newids and x['id'] not in filas:
                filas[x['id']] = '%s_con_%s_%dm' % (kind, y['id'], round(m))
    # misma fecha completa + apellido (toda la zona, sin límite de 150 m)
    bykey = collections.defaultdict(list)
    for s in pool:
        dk = CC.date_key(s); sn = CC.surname(s.get('n'))
        if dk and sn: bykey[(dk, sn)].append(s)
    for k, l in bykey.items():
        ids = {s['id'] for s in l}
        if len(l) > 1 and ids & newids:
            for s in l:
                if s['id'] in newids and s['id'] not in filas: filas[s['id']] = 'misma_fecha_y_apellido_' + k[0]
    f = sorted(filas.items())
    return {'ok': not f, 'motivo': '%d posibles duplicados' % len(f) if f else '', 'filas': f}

def _check_attr(cfg):
    m = []
    p = cfg.get('permiso') or {}
    for k in ('organizacion', 'persona', 'fecha', 'gmail_id', 'texto'):
        if not p.get(k): m.append('permiso_sin_' + k)
    if not cfg.get('atribucion'): m.append('sin_atribucion')
    bad = cfg.get('palabra_prohibida')
    if bad and bad.lower() in (cfg.get('atribucion', '') + ' ' + cfg.get('etiqueta_mapa', '')).lower(): m.append('atribucion_contiene_' + bad)
    return m

def audit_c(res, rows, cfg, geo, ids=None):
    motivo = _check_attr(cfg)
    S = _src_index(rows); filas = []
    for r in res['colocar']:
        if ids is not None and r['id'] not in ids: continue
        pa, why = CC.parse_addr(S[r['id']]['a'] if r['id'] in S else r.get('a'), cfg['cc'])
        if not pa: filas.append((r['id'], 'direccion_ilegible')); continue
        rv = geo.reverse(r['la'], r['lo'])
        if rv is None: filas.append((r['id'], 'inverso_sin_respuesta')); continue
        road, hn = CC.addr_of(rv)
        if CC.streetkey(road) != CC.streetkey(pa['st']):
            filas.append((r['id'], 'inverso_calle_%s' % (road or 'ninguna'))); continue
    ok = not filas and not motivo
    return {'ok': ok, 'motivo': '; '.join(motivo) or ('%d filas' % len(filas) if filas else ''), 'filas': filas}

def audit_full(cfg, geo, n_c=None):
    """Las tres auditorías sobre la fuente completa (archivo de datos + estado + candidatos)."""
    rows = CC.candidates(cfg); S = _src_index(rows)
    j = CC.load_data(cfg); data = j['stones']
    st = CC.load_state(cfg['key'])
    # A: balance global + fidelidad de cada fila
    lists = {}
    for name in ('sin-colocar', 'ya-esta', 'excluidas'):
        p = CC.SOC + '/%s-%s.json' % (name, cfg['key'])
        lists[name] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
    done_streets = {s for s, v in st['calles'].items() if v.get('estado') == 'APROBADO'}
    done_ids = {r['id'] for r in rows if CC.street_of(r, cfg['cc']) in done_streets}
    res = {'colocar': data, 'ya_esta': [x for x in lists['ya-esta'] if x['id'] in done_ids],
           'sin_colocar': [x for x in lists['sin-colocar'] if x['id'] in done_ids], 'excluidas': [x for x in lists['excluidas'] if x['id'] in done_ids]}
    A = audit_a('*', [S[i] for i in sorted(done_ids)], res, cfg)
    if len({s['id'] for s in data}) != len(data): A = dict(A, ok=False, motivo=A['motivo'] + '; ids repetidos')
    if j['meta'].get('count') != len(data): A = dict(A, ok=False, motivo=A['motivo'] + '; meta.count distinto')
    exp = sum(v.get('colocadas', 0) for v in st['calles'].values() if v.get('estado') == 'APROBADO')
    if exp != len(data): A = dict(A, ok=False, motivo=A['motivo'] + '; estado dice %d, archivo %d' % (exp, len(data)))
    B = audit_b(res, cfg)
    ids = None
    if n_c:
        ids = set(sorted((s['id'] for s in data), key=lambda i: hashlib.sha256(('c|' + i).encode()).hexdigest())[:n_c])
    C = audit_c(res, [S[i] for i in sorted(done_ids)], cfg, geo, ids=ids)
    return {'A': A, 'B': B, 'C': C}
