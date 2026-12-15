#!/usr/bin/env python3
"""Ciclo de calidad calle por calle para fuentes con PERMISO escrito (Lista Kauffmann, v48).

Para una fuente (_v48/socios/fuentes.json) y una calle o todas, en orden alfabético y determinista:
  1. ESCRIBIR    toma las filas candidatas de la calle (_v48/socios/<fuente>-candidatos.json, generadas por su lector);
  2. RECTIFICAR  comprobaciones automáticas por fila:
                 - nombre válido (≥2 palabras, una sola persona); estado «verlegt»/colocada si la fuente lo da;
                 - dirección con calle + número; sin «heute»; calificativos entre paréntesis respetados;
                 - geocódigo verificado: Nominatim estructurado (calle + número + CP + ciudad), misma calle y mismo número
                   que la fuente, y la coordenada DE LA FUENTE a ≤ TOL m (25 m) del edificio (o del punto de dirección);
                   lo que no cumple va a la lista «sin colocar» con su motivo (nunca se inventa ni se mueve una coordenada);
                 - duplicados: mismo id/Qid, nombre ≤150 m (reglas comunes _v48/dupes.py), misma fecha/año + apellido,
                   contra el mapa ENTERO y contra las filas ya RETIRADAS; entre filas de la misma fuente;
                   lo que ya está se anota como ENRIQUECIMIENTO (enlace/fecha de la fuente) y no se añade;
                 - inscripción intacta (se compara con la fuente) y atribución + permiso presentes;
  3. AUDITAR     tres pasadas independientes (tools/ciclo_auditorias.py): A recuento/balance/campos, B duplicados (difusos,
                 incluidas retiradas), C posición por geocodificación INVERSA + inscripción + atribución;
  4. CORREGIR    cada hallazgo saca la fila del mapa a «sin colocar» con el motivo de la auditoría; se repite hasta que
                 las tres digan APROBADO (máx. 4 vueltas; si no, la calle queda NO APROBADO y no se escribe nada de ella).
Todo queda en _v48/socios/log/<fuente>.log y _v48/socios/estado-<fuente>.json; --commit hace un commit local por calle
(nunca push). Determinista: mismo orden, mismas cachés => mismo resultado.

Uso:  python3 tools/ciclo_calidad.py --fuente muenchen --calle "Ickstattstraße"
      python3 tools/ciclo_calidad.py --fuente muenchen --todas [--max-calles N] [--commit] [--offline]
      python3 tools/ciclo_calidad.py --fuente muenchen --auditar-todo     (las 3 auditorías sobre la fuente completa)
"""
import json, os, re, sys, math, time, argparse, subprocess, collections, hashlib
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, ROOT + '/_v48'); sys.path.insert(0, ROOT + '/tests/v38'); sys.path.insert(0, ROOT + '/tools')
import dupes
SOC = os.environ.get('KL_SOCIOS_DIR', ROOT + '/_v48/socios')
TOL = 25.0            # m: coordenada de la fuente frente al edificio verificado
UA = 'ListaKauffmann/1.0 (personal non-commercial memorial map; info@kauffmannlist.com)'

# ---------- utilidades de texto ----------
def fold(t): return dupes.fold(t)
def streetkey(s):
    s = fold(s); s = re.sub(r'\bst\.?\s', 'sankt ', s)
    s = re.sub(r'(strasse|str\.?)\b', 'str', s); s = re.sub(r'[^a-z0-9]', '', s)
    return s
def numkey(n): return re.sub(r'\s+', '', fold(n or ''))
ADDR = re.compile(r'^\s*(?P<st>[^,\d]*?[^\d,\s])\s+(?P<no>\d+\s*[a-zA-Z]?(?:\s*[-/]\s*\d+\s*[a-zA-Z]?)?)\s*(?:,|$)')
def parse_addr(a, cc):
    """'Goethestraße 23, 80336 München' -> (dict(st, no, pc, qual), None) o (None, motivo)."""
    a = (a or '').strip()
    if not a: return None, 'sin_direccion'
    if re.search(r'(?i)\bheute\b', a): return None, 'direccion_historica_heute'
    qual = None
    m = re.search(r'\(([^)]*)\)', a)
    if m: qual = m.group(1).strip(); a2 = (a[:m.start()] + a[m.end():]).strip()
    else: a2 = a
    m = ADDR.match(a2)
    if not m: return None, 'sin_numero'
    pc = re.search(r'\b(\d{5})\b' if cc == 'DE' else r'\b(\d{4})\b', a2[m.end():])
    return dict(st=m.group('st').strip(), no=re.sub(r'\s+', '', m.group('no')), pc=pc.group(1) if pc else None, qual=qual), None
def dist(a, b, c, d): return dupes.dist(a, b, c, d)

# ---------- geocodificador (Nominatim con caché; reemplazable en las pruebas) ----------
class Nominatim:
    def __init__(self, cache=ROOT + '/_v48/cache/socios-nominatim.jsonl', offline=False):
        self.cache_path = cache; self.offline = offline; self.c = {}; self.last = 0.0
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        if os.path.exists(cache):
            for l in open(cache, encoding='utf-8'):
                try: r = json.loads(l); self.c[r['k']] = r['v']
                except Exception: pass
    def _get(self, url):
        if url in self.c: return self.c[url]
        if self.offline: return None
        import urllib.request
        v = None
        for tries in range(3):
            wait = 1.1 - (time.time() - self.last)
            if wait > 0: time.sleep(wait)
            try:
                req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'de'})
                v = json.loads(urllib.request.urlopen(req, timeout=60).read().decode('utf-8')); self.last = time.time(); break
            except Exception:
                self.last = time.time(); time.sleep(5 * (tries + 1))
        if v is None: return None
        self.c[url] = v
        with open(self.cache_path, 'a', encoding='utf-8') as f: f.write(json.dumps({'k': url, 'v': v}, ensure_ascii=False) + '\n')
        return v
    def search(self, st, no, pc, city, cc):
        from urllib.parse import urlencode
        q = {'street': '%s %s' % (no, st), 'city': city, 'countrycodes': cc.lower(), 'format': 'jsonv2', 'addressdetails': 1, 'polygon_geojson': 1, 'limit': 5}
        if pc: q['postalcode'] = pc
        return self._get('https://nominatim.openstreetmap.org/search?' + urlencode(sorted(q.items())))
    def reverse(self, la, lo):
        from urllib.parse import urlencode
        q = {'lat': '%.6f' % la, 'lon': '%.6f' % lo, 'format': 'jsonv2', 'addressdetails': 1, 'zoom': 18}
        return self._get('https://nominatim.openstreetmap.org/reverse?' + urlencode(sorted(q.items())))

def poly_dist(geo, la, lo):
    """Distancia (m) del punto (la,lo) a la geometría GeoJSON (0 si está dentro). Proyección local equirectangular."""
    if not geo: return None
    k = 111320 * math.cos(math.radians(la))
    def P(c): return ((c[0] - lo) * k, (c[1] - la) * 111320)
    t = geo.get('type'); cs = geo.get('coordinates')
    if t == 'Point': x, y = P(cs); return math.hypot(x, y)
    if t == 'Polygon': rings = cs
    elif t == 'MultiPolygon': rings = [r for p in cs for r in p]
    elif t == 'LineString': rings = [cs]
    else: return None
    inside = False; best = 1e18
    for ring in rings:
        pts = [P(c) for c in ring]
        for i in range(len(pts) - 1):
            (x1, y1), (x2, y2) = pts[i], pts[i + 1]
            if (y1 > 0) != (y2 > 0) and 0 < (x2 - x1) * (0 - y1) / ((y2 - y1) or 1e-12) + x1: inside = not inside
            dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
            u = 0 if L == 0 else max(0, min(1, -(x1 * dx + y1 * dy) / L))
            best = min(best, math.hypot(x1 + u * dx, y1 + u * dy))
    return 0.0 if (inside and t in ('Polygon', 'MultiPolygon')) else best

def addr_of(r):
    a = r.get('address') or {}
    return a.get('road') or a.get('pedestrian') or a.get('footway') or a.get('square') or a.get('place') or '', a.get('house_number') or ''
def num_match(src, hn):
    s = numkey(src); opts = [numkey(x) for x in re.split(r'[;,]', hn or '') if x.strip()]
    return s in opts

def verify_geo(geo, row, cfg):
    """-> (ok, motivo, detalle). Exige casa con misma calle + número; mide la coordenada de la fuente al edificio."""
    pa, why = parse_addr(row.get('a'), cfg['cc'])
    if not pa: return False, why, {}
    if row.get('sla') is None: return False, 'sin_coordenada_de_la_fuente', {}
    res = geo.search(pa['st'], pa['no'], pa['pc'], cfg['city'], cfg['cc'])
    if res is None: return False, 'geocodificador_no_responde', {}
    cand = []
    for r in res:
        road, hn = addr_of(r)
        if streetkey(road) != streetkey(pa['st']) or not num_match(pa['no'], hn): continue
        if pa['qual']:
            ad = r.get('address') or {}
            if not any(fold(pa['qual']) in fold(str(v)) for v in ad.values()): continue
        d = poly_dist(r.get('geojson'), row['sla'], row['slo'])
        if d is None: d = dist(row['sla'], row['slo'], float(r['lat']), float(r['lon']))
        cand.append((round(d, 1), r.get('osm_type', ''), r.get('osm_id', 0), r))
    if not cand: return False, ('sin_geocodigo_casa' if res else 'direccion_no_encontrada'), {'calle': pa['st'], 'no': pa['no']}
    cand.sort(key=lambda x: (x[0], x[1], x[2]))
    d, ot, oid, r = cand[0]
    det = {'m': d, 'osm': '%s%s' % (ot[:1], oid), 'calle': pa['st'], 'no': pa['no']}
    if d > TOL: return False, 'discrepancia_%dm' % round(d), det
    return True, None, det

# ---------- mapa actual + retiradas ----------
_MAP = None
def map_items():
    global _MAP
    if _MAP is None:
        if os.environ.get('KL_MAP_FIXTURE'):
            j = json.load(open(os.environ['KL_MAP_FIXTURE'], encoding='utf-8')); _MAP = (j['items'], j.get('retiradas', [])); return _MAP
        import split
        items = [s for s, _ in split.load_items()]
        ret = []
        for f in sorted(os.listdir(ROOT + '/_v48/limpieza')):
            if f.startswith('retiradas-') and f.endswith('.json'):
                for x in json.load(open(ROOT + '/_v48/limpieza/' + f, encoding='utf-8')):
                    r = x.get('registro') if isinstance(x, dict) else None
                    if r and 'la' in r: ret.append(dict(r, _retirada=f))
        _MAP = (items, ret)
    return _MAP

def surname(n):
    k = dupes.namekey(n).split(); return k[-1] if k else ''
def date_key(s):
    for f in ('bd', 'gb', 'b'):
        v = str(s.get(f) or '')
        m = re.search(r'(\d{1,2})\.(\d{1,2})\.((?:18|19)\d\d)', v)
        if m: return '%s-%02d-%02d' % (m.group(3), int(m.group(2)), int(m.group(1)))
        m = re.search(r'((?:18|19)\d\d)-(\d\d)-(\d\d)', v)
        if m: return '%s-%s-%s' % m.groups()
    return None

class Dedupe:
    def __init__(self, own_prefix, cfg):
        items, ret = map_items()
        base = [s for s in items if not str(s['id']).startswith(own_prefix)]
        self.IX = dupes.Index(base); self.RX = dupes.Index([dict(r) for r in ret])
        self.near = collections.defaultdict(list)
        for s in base + list(ret): self.near[(round(s['la'], 1), round(s['lo'], 1))].append(s)
        self.seen = dupes.Index([])
    def check(self, c):
        """-> (motivo, id_existente) si ya está; (None, None) si es nueva."""
        q = dict(c, la=c['sla'], lo=c['slo'])
        why = self.IX.find(q, r=150)
        if why: return why, self._which(q, self.IX)
        why = self.RX.find(q, r=150)
        if why: return 'coincide_con_retirada:' + why, self._which(q, self.RX)
        dk, sn, y = date_key(c), surname(c['n']), dupes.byear(c)
        if sn and (dk or y):
            for i in (-0.1, 0, 0.1):
                for j in (-0.1, 0, 0.1):
                    for s in self.near.get((round(q['la'] + i, 1), round(q['lo'] + j, 1)), []):
                        if surname(s.get('n')) != sn or dist(q['la'], q['lo'], s['la'], s['lo']) > 10000: continue
                        dk2 = date_key(s)
                        if dk and dk2 and dk == dk2: return 'misma_fecha_y_apellido', s['id']
                        k1, k2 = dupes.namekey(c['n']).split(), dupes.namekey(s.get('n')).split()
                        if not dk2 and y and dupes.byear(s) == y and k1 and k2 and k1[0][:1] == k2[0][:1]:
                            return 'mismo_anio_apellido_inicial', s['id']
        why = self.seen.find(q, r=150)
        if why: return 'duplicado_en_la_fuente:' + why, None
        return None, None
    def _which(self, q, ix):
        best = None; k = dupes.namekey(q['n']); ks = frozenset(k.split())
        cx, cy = int(q['la'] // ix.CELL), int(q['lo'] // (ix.CELL * 1.5))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for rec in ix.G.get((cx + i, cy + j), []):
                    s = rec[0]; d = dist(q['la'], q['lo'], s['la'], s['lo'])
                    if d > 300: continue
                    q_ = 0 if rec[1] == k else (1 if rec[4] == dupes.phon(k) else (2 if len(rec[2] & ks) >= 2 else (3 if rec[2] & ks else None)))
                    if q_ is not None and (best is None or (q_, d, s['id']) < best): best = (q_, d, s['id'])
        return best[2] if best else None
    def accept(self, c): self.seen.add(dict(c, la=c['sla'], lo=c['slo']))

# ---------- configuración y estado ----------
def all_cfg(): return json.load(open(SOC + '/fuentes.json', encoding='utf-8'))
def load_cfg(key):
    for s in all_cfg():
        if s['key'] == key: return s
    raise SystemExit('fuente desconocida: ' + key)
def st_path(key): return SOC + '/estado-%s.json' % key
def load_state(key):
    p = st_path(key)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'fuente': key, 'calles': {}}
def save_state(key, st): json.dump(st, open(st_path(key), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
def log(key, msg):
    os.makedirs(SOC + '/log', exist_ok=True)
    line = '[%s] %s' % (time.strftime('%F %T'), msg)
    print(line, flush=True); open(SOC + '/log/%s.log' % key, 'a', encoding='utf-8').write(line + '\n')
def candidates(cfg): return json.load(open(SOC + '/' + cfg['candidatos'], encoding='utf-8'))
def street_of(row, cc):
    pa, _ = parse_addr(row.get('a'), cc)
    if pa: return pa['st']
    return (row.get('a') or '(sin dirección)').split(',')[0].strip() or '(sin dirección)'
def streets(cfg):
    g = collections.defaultdict(list)
    for r in candidates(cfg): g[street_of(r, cfg['cc'])].append(r)
    return dict(sorted(g.items(), key=lambda kv: (fold(kv[0]), kv[0])))

# ---------- archivo de datos del mapa ----------
def data_path(cfg): return ROOT + '/' + cfg['archivo'] if not os.path.isabs(cfg['archivo']) else cfg['archivo']
def load_data(cfg):
    p = data_path(cfg)
    if os.path.exists(p): return json.load(open(p, encoding='utf-8'))
    return {'meta': {'generated': None, 'count': 0, 'license': cfg['licencia'], 'license_url': cfg.get('licencia_url'),
                     'attribution': [cfg['atribucion']], 'source_url': cfg['url'], 'permission': cfg['permiso'],
                     'countries': {}, 'note': cfg['nota']}, 'stones': []}
def save_data(cfg, j):
    j['stones'].sort(key=lambda s: s['id'])
    j['meta']['count'] = len(j['stones']); j['meta']['countries'] = dict(sorted(collections.Counter(s.get('cc') for s in j['stones']).items()))
    json.dump(j, open(data_path(cfg), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    if cfg.get('cableada'):   # la auditoría A de recuento del actualizador necesita las altas anotadas
        os.makedirs(ROOT + '/_v48/altas', exist_ok=True)
        json.dump({cfg['key']: sorted(s['id'] for s in j['stones'])}, open(ROOT + '/_v48/altas/socios-%s.json' % cfg['key'], 'w'), ensure_ascii=False)

MAPFIELDS = ('id', 'n', 'a', 'c', 'cd', 'cc', 'b', 'd', 'i', 'laid', 'lb')
def to_map_row(c, cfg):
    r = {k: c[k] for k in MAPFIELDS if c.get(k) not in (None, '')}
    r.update(la=c['sla'], lo=c['slo'], src=cfg['key'], lic=cfg['lic'])
    return r

# ---------- rectificación de una calle ----------
def rectify(rows, cfg, geo, dd):
    out = {'colocar': [], 'ya_esta': [], 'sin_colocar': [], 'excluidas': []}
    for c in sorted(rows, key=lambda r: r['id']):
        if cfg.get('estado_ok') and c.get('estado') not in cfg['estado_ok']:
            out['excluidas'].append(dict(id=c['id'], motivo='estado:' + str(c.get('estado')))); continue
        k = dupes.namekey(c.get('n'))
        if len(k.split()) < 2: out['sin_colocar'].append(dict(id=c['id'], motivo='nombre_incompleto', n=c.get('n'), a=c.get('a'))); continue
        if dupes.multi(re.sub(r'(?i)\b(geboren|geborene)\b\.?', 'geb.', c.get('n') or '')): out['sin_colocar'].append(dict(id=c['id'], motivo='varias_personas', n=c.get('n'), a=c.get('a'))); continue
        if c.get('sla') is not None:
            why, ex = dd.check(c)
            if why:
                out['ya_esta'].append(dict(id=c['id'], motivo=why, existente=ex, n=c['n'], lb=c.get('lb'), bd=c.get('bd'))); continue
        ok, why, det = verify_geo(geo, c, cfg)
        if not ok:
            e = dict(id=c['id'], motivo=why, n=c['n'], a=c.get('a'), sla=c.get('sla'), slo=c.get('slo'))
            if det: e['geo'] = det
            out['sin_colocar'].append(e); continue
        dd.accept(c)
        out['colocar'].append(dict(to_map_row(c, cfg), _geo=det))
    return out

def run_street(key, street, rows, cfg, geo, commit=False):
    import ciclo_auditorias as AU
    st = load_state(key)
    res = rectify(rows, cfg, geo, Dedupe(cfg['prefijo'], cfg))
    fixes = []; vuelta = 0
    for vuelta in range(1, 5):
        verd = {'A': AU.audit_a(street, rows, res, cfg), 'B': AU.audit_b(res, cfg), 'C': AU.audit_c(res, rows, cfg, geo)}
        log(key, 'calle %r vuelta %d: colocar %d, ya_esta %d, sin_colocar %d, excluidas %d | A %s B %s C %s' % (
            street, vuelta, len(res['colocar']), len(res['ya_esta']), len(res['sin_colocar']), len(res['excluidas']),
            *('APROBADO' if verd[x]['ok'] else 'NO APROBADO (%s)' % verd[x].get('motivo') for x in 'ABC')))
        bad = {k: v for k, v in verd.items() if not v['ok']}
        if not bad: break
        moved = 0
        for k, v in sorted(bad.items()):
            for fid, why in v.get('filas', []):
                for r in list(res['colocar']):
                    if r['id'] == fid:
                        res['colocar'].remove(r)
                        res['sin_colocar'].append(dict(id=fid, motivo='auditoria_%s:%s' % (k, why), n=r['n'], a=r.get('a'), sla=r['la'], slo=r['lo']))
                        fixes.append((k, fid, why)); moved += 1
        if not moved: break   # hallazgo que no se arregla quitando filas
    ok = all(verd[x]['ok'] for x in 'ABC')
    if not ok:
        log(key, 'calle %r: NO APROBADO tras %d vueltas; no se escribe nada' % (street, vuelta))
        st['calles'][street] = {'estado': 'NO APROBADO', 'hallazgos': {k: v.get('motivo') for k, v in verd.items() if not v['ok']}}
        save_state(key, st); siguiente(); return False
    j = load_data(cfg)
    ids_calle = {r['id'] for r in rows}
    j['stones'] = [s for s in j['stones'] if s['id'] not in ids_calle] + [{k: v for k, v in r.items() if not k.startswith('_')} for r in res['colocar']]
    save_data(cfg, j)
    for name in ('sin_colocar', 'ya_esta', 'excluidas'):
        p = SOC + '/%s-%s.json' % (name.replace('_', '-'), key)
        cur = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
        cur = [x for x in cur if x['id'] not in ids_calle] + res[name]
        cur.sort(key=lambda x: x['id']); json.dump(cur, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    st['calles'][street] = {'estado': 'APROBADO', 'filas': len(rows), 'colocadas': len(res['colocar']), 'ya_esta': len(res['ya_esta']),
                            'sin_colocar': len(res['sin_colocar']), 'excluidas': len(res['excluidas']), 'vueltas': vuelta,
                            'correcciones': [list(f) for f in fixes],
                            'huella': hashlib.sha256(json.dumps(res['colocar'], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]}
    save_state(key, st); siguiente()
    if commit:
        subprocess.run(['git', 'add', cfg['archivo'], os.path.relpath(SOC, ROOT)], cwd=ROOT, check=True)
        subprocess.run(['git', 'commit', '-qm', 'socios %s: calle %s (+%d), auditorías A/B/C APROBADO' % (key, street, len(res['colocar']))], cwd=ROOT)
    return True

def siguiente():
    """Reescribe _v48/socios/SIGUIENTE.md con el punto exacto donde seguir."""
    L = ['# Lista Kauffmann · fuentes con permiso · SIGUIENTE (se regenera solo)', '',
         'Lo regenera tools/ciclo_calidad.py tras cada calle. Nada de esto está publicado (rama local, sin push).', '']
    for cfg in all_cfg():
        key = cfg['key']; st = load_state(key)
        try: S = streets(cfg)
        except FileNotFoundError:
            L.append('- **%s** (%s): sin candidatos todavía; correr su lector: «%s».' % (key, cfg['city'], cfg['lector'])); continue
        done = [s for s in S if st['calles'].get(s, {}).get('estado') == 'APROBADO']
        nok = [s for s in S if st['calles'].get(s, {}).get('estado') == 'NO APROBADO']
        pend = [s for s in S if s not in st['calles']]
        col = sum(st['calles'][s].get('colocadas', 0) for s in done)
        L.append('- **%s** (%s): %d/%d calles APROBADO, %d placas escritas; %d NO APROBADO; %d pendientes. Cableada en el mapa: %s.' % (
            key, cfg['city'], len(done), len(S), col, len(nok), len(pend), 'sí' if cfg.get('cableada') else 'NO'))
        if pend: L.append('  - siguiente calle: «%s» → «python3 tools/ciclo_calidad.py --fuente %s --todas --commit»' % (pend[0], key))
        if nok: L.append('  - calles NO APROBADO a revisar: ' + ', '.join(nok[:30]))
    extra = SOC + '/SIGUIENTE-notas.md'
    if os.path.exists(extra): L += ['', open(extra, encoding='utf-8').read()]
    open(SOC + '/SIGUIENTE.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--fuente', required=True); ap.add_argument('--calle'); ap.add_argument('--todas', action='store_true')
    ap.add_argument('--max-calles', type=int, default=0); ap.add_argument('--commit', action='store_true')
    ap.add_argument('--offline', action='store_true'); ap.add_argument('--rehacer', action='store_true')
    ap.add_argument('--auditar-todo', action='store_true')
    a = ap.parse_args(argv)
    cfg = load_cfg(a.fuente); geo = Nominatim(offline=a.offline); S = streets(cfg)
    if a.auditar_todo:
        import ciclo_auditorias as AU
        v = AU.audit_full(cfg, geo); print(json.dumps(v, ensure_ascii=False, indent=1)); return 0 if all(x['ok'] for x in v.values()) else 3
    if not (a.calle or a.todas): ap.error('indica --calle o --todas')
    st = load_state(a.fuente); n = 0; fails = 0
    todo = [a.calle] if a.calle else [s for s in S if a.rehacer or st['calles'].get(s, {}).get('estado') != 'APROBADO']
    for s in todo:
        if s not in S: raise SystemExit('calle no encontrada: %r' % s)
        fails += not run_street(a.fuente, s, S[s], cfg, geo, commit=a.commit); n += 1
        if a.max_calles and n >= a.max_calles: break
    siguiente()
    log(a.fuente, 'fin: %d calles procesadas, %d NO APROBADO' % (n, fails))
    return 3 if fails else 0

if __name__ == '__main__': sys.exit(main())
