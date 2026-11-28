#!/usr/bin/env python3
"""v38 · carga rápida: parte los datos del mapa en archivos pequeños. NO modifica data/stones.json, las listas municipales
ni data/align-v24.json (solo los LEE); escribe data/v38/:
  lite.json        primer archivo (pequeño): META, países, ciudades, columnas a0, índice de teselas y huellas sha256 de las fuentes
  points.json      puntos de dibujo de las placas visibles (mismo orden que VISIBLE en v37) y luces de casa
  tiles/tNNNN.json las MISMAS placas (objetos sin tocar) por zona, con un búfer alrededor; + ix (orden original) + entradas de align
  ids/NN.json      id → número de tesela (64 trozos por hash del id): para abrir un enlace #s=<id> sin bajar nada más
  search.json      índice de búsqueda (campos que usa search() de v37, ya fusionados los duplicados) + tesela de cada placa

Uso:
  split.py build REF.json [--out DIR]   REF = volcado de la carga completa (tests/v38/dump_reference.py, ?tiles=0)
  split.py check                        comprobación SIN navegador (CI): huellas de las fuentes, teselas e ids regenerados byte a byte,
                                        coherencia del resumen y del índice de búsqueda con las teselas.
"""
import json, re, sys, os, math, hashlib, collections, bisect, gzip

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
S = 10_000_000                       # coordenadas enteras ×1e7 (las que no son exactas van aparte, en «px»)
MAXN = 2500                          # placas como máximo en el núcleo de una tesela
MINLA = 0.004                        # lado mínimo (grados de latitud) al subdividir
BUF_LA, BUF_LO = 0.0035, 0.0055      # búfer alrededor del núcleo (~390 m N-S, ~380 m E-O en Alemania)
NSHARD = 64

def dumps(o):
    return json.dumps(o, ensure_ascii=False, separators=(',', ':'))

def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()

def added_files():
    js = open(os.path.join(ROOT, 'app3d.js'), encoding='utf-8').read()
    m = re.search(r"const addedFiles = \[(.*?)\n  \];", js, re.S)
    return re.findall(r"\['(\w+)', '(data/[\w.-]+\.json)'\]", m.group(1))

def sources():
    return ['data/stones.json'] + [f for _, f in added_files()] + ['data/align-v24.json']

def load_items():
    base = json.load(open(os.path.join(ROOT, 'data/stones.json'), encoding='utf-8'))
    items = [(s, 0) for s in base['stones']]
    for key, f in added_files():
        j = json.load(open(os.path.join(ROOT, f), encoding='utf-8'))
        items += [(s, 1) for s in j.get('stones', [])]
    return items

def pos(s):
    """Posición de DIBUJO inicial, igual que load() de v37: dla/dlo si vienen en el archivo; si no, la/lo."""
    if s.get('dla') is not None and s.get('dlo') is not None:
        return s['dla'], s['dlo']
    return s['la'], s['lo']

def fnv(sid):
    """FNV-1a de 32 bits sobre las unidades UTF-16 del id (igual que idShard() en app3d.js)."""
    h = 0x811c9dc5
    b = sid.encode('utf-16-le')
    for i in range(0, len(b), 2):
        h ^= b[i] | (b[i + 1] << 8)
        h = (h * 0x01000193) & 0xffffffff
    return h % NSHARD

def build_tiles(items, align):
    P = [pos(s) for s, _ in items]
    cells = collections.defaultdict(list)
    for i, (la, lo) in enumerate(P):
        cells[(math.floor(la / 0.25), math.floor(lo / 0.40))].append(i)
    leaves = []
    def split(w, so, e, n, idx):
        if len(idx) <= MAXN or (n - so) / 2 < MINLA:
            leaves.append((w, so, e, n, idx)); return
        mla, mlo = (so + n) / 2, (w + e) / 2
        quad = collections.defaultdict(list)
        for i in idx:
            la, lo = P[i]; quad[(la >= mla, lo >= mlo)].append(i)
        for (hn, he) in sorted(quad):
            split(mlo if he else w, mla if hn else so, e if he else mlo, n if hn else mla, quad[(hn, he)])
    for (ca, co) in sorted(cells):
        split(co * 0.40, ca * 0.25, (co + 1) * 0.40, (ca + 1) * 0.25, cells[(ca, co)])
    order = sorted(range(len(items)), key=lambda i: (P[i][0], P[i][1], i))
    las = [P[i][0] for i in order]
    core_tile = [None] * len(items)
    files, index = {}, []
    placed = 0
    for t, (w, so, e, n, core) in enumerate(leaves):
        for i in core:
            assert core_tile[i] is None; core_tile[i] = t
        a, b = bisect.bisect_left(las, so - BUF_LA), bisect.bisect_right(las, n + BUF_LA)
        sel = sorted(i for i in order[a:b] if so - BUF_LA <= P[i][0] < n + BUF_LA and w - BUF_LO <= P[i][1] < e + BUF_LO)
        base_i = [i for i in sel if not items[i][1]]; add_i = [i for i in sel if items[i][1]]
        # entradas de data/align-v24.json que tocan alguna placa de la tesela (núcleo o búfer); el cliente las aplica solo si tiene el grupo entero
        ids_here = {str(items[i][0]['id']) for i in sel}
        al = [g for g in align['g'] if any(str(x) in ids_here for x in g[4:])]
        placed += sum(1 for g in al if w <= g[1] / S < e and so <= g[0] / S < n)
        files['t%04d.json' % t] = dumps({'ix': base_i + add_i, 'stones': [items[i][0] for i in base_i],
                                         'added': [items[i][0] for i in add_i], 'align': al})
        index.append([w, so, e, n, len(core), len(sel)])
    assert all(x is not None for x in core_tile)
    assert placed == len(align['g']), (placed, len(align['g']))
    return files, index, core_tile

def build_ids(items, core_tile):
    shards = [dict() for _ in range(NSHARD)]
    for i, (s, _) in enumerate(items):
        sid = str(s['id'])
        assert sid not in shards[fnv(sid)], 'id repetido ' + sid
        shards[fnv(sid)][sid] = core_tile[i]
    return {'%02d.json' % k: dumps(v) for k, v in enumerate(shards)}

def source_parts():
    items = load_items()
    align = json.load(open(os.path.join(ROOT, 'data/align-v24.json'), encoding='utf-8'))
    files, index, core_tile = build_tiles(items, align)
    ids = build_ids(items, core_tile)
    src = {p: sha(os.path.join(ROOT, p)) for p in sources()}
    return items, align, files, index, core_tile, ids, src

def q(x): return int(round(x * S))

def build_ref_parts(ref, items, align, index, core_tile, src):
    assert len(items) == ref['ndata'], (len(items), ref['ndata'])
    tile_of = {str(s['id']): core_tile[i] for i, (s, _) in enumerate(items)}
    # puntos: mismo orden que VISIBLE (el agrupado de cuadros de MapLibre depende del orden)
    pts, px, pa, po = [], [], 0, 0
    for k, (lo, la) in enumerate(ref['pts']):
        a, o = q(la), q(lo)
        if a / S != la or o / S != lo: px.append([k, la, lo])     # no cabe exacto en ×1e7: valor exacto aparte
        pts += [a - pa, o - po]; pa, po = a, o
    lights = []
    for lo, la, n in ref['lights']: lights += [q(la), q(lo), n]  # luces de casa: centro del grupo redondeado a 1 cm
    sr = ref['search']
    assert len(sr) == ref['nvis'] == len(ref['pts'])
    col = lambda k: [r[k] for r in sr]
    search = {'v': 38, 'id': col(0), 'n': col(1), 'a': col(2), 'sub': col(3), 'c': col(4), 'cc': col(5), 'b': col(6), 'p': col(7),
              't': [tile_of[r[0]] for r in sr]}
    lite = {'v': 38, 'meta': ref['meta'], 'n': ref['nvis'], 'ndata': ref['ndata'], 'q': S,
            'countries': [[c['cc'], c['n'], c['w'], c['s'], c['e'], c['nn']] for c in ref['countries']],
            'cities': ref['cities'], 'a0': ref['a0'], 'tiles': index, 'align_step': align['step'],
            'nshard': NSHARD, 'src': src}
    points = {'v': 38, 'q': S, 'n': ref['nvis'], 'pts': pts, 'px': px, 'lights': lights}
    out = {'points.json': dumps(points), 'search.json': dumps(search)}
    return lite, out

def finish_lite(lite, out, files, ids):
    # tamaño (gzip, como lo sirve GitHub Pages) de «Guardar el mapa para usarlo sin conexión»: resumen, búsqueda, ids y teselas
    gz = lambda t: len(gzip.compress(t.encode('utf-8'), 6, mtime=0))
    tot = sum(gz(t) for t in list(out.values()) + list(files.values()) + list(ids.values())) + gz(dumps(lite))
    lite['offline_mb'] = max(1, round(tot / 1e6))
    out['lite.json'] = dumps(lite)
    return out

def write_all(out, top, files, ids):
    os.makedirs(os.path.join(out, 'tiles'), exist_ok=True); os.makedirs(os.path.join(out, 'ids'), exist_ok=True)
    for sub, group in (('tiles', files), ('ids', ids)):
        d = os.path.join(out, sub)
        for f in os.listdir(d):
            if f not in group: os.remove(os.path.join(d, f))     # solo dentro de data/v38/<sub>/ (archivos generados)
        for f, txt in group.items(): open(os.path.join(d, f), 'w', encoding='utf-8').write(txt)
    for f, txt in top.items(): open(os.path.join(out, f), 'w', encoding='utf-8').write(txt)

def cmd_build(ref_path, out):
    ref = json.load(open(ref_path, encoding='utf-8'))
    items, align, files, index, core_tile, ids, src = source_parts()
    lite, top = build_ref_parts(ref, items, align, index, core_tile, src)
    top = finish_lite(lite, top, files, ids)
    write_all(out, top, files, ids)
    tot = sum(len(t.encode()) for t in files.values())
    print(f'v38 split: {len(files)} teselas ({tot/1e6:.1f} MB), núcleo {sum(i[4] for i in index)}, con búfer {sum(i[5] for i in index)}, '
          f'max {max(i[5] for i in index)}; lite {len(top["lite.json"].encode())/1e3:.0f} KB, points {len(top["points.json"].encode())/1e3:.0f} KB, '
          f'search {len(top["search.json"].encode())/1e6:.2f} MB')

def cmd_check():
    out = os.path.join(ROOT, 'data/v38'); err = []
    lite = json.load(open(os.path.join(out, 'lite.json'), encoding='utf-8'))
    points = json.load(open(os.path.join(out, 'points.json'), encoding='utf-8'))
    search = json.load(open(os.path.join(out, 'search.json'), encoding='utf-8'))
    items, align, files, index, core_tile, ids, src = source_parts()
    if lite['src'] != src:
        err.append('las fuentes cambiaron y data/v38 no se regeneró: ' + ', '.join(p for p in src if lite['src'].get(p) != src[p]))
    for sub, group in (('tiles', files), ('ids', ids)):
        have = set(os.listdir(os.path.join(out, sub)))
        if have != set(group): err.append(f'{sub}: archivos distintos ({len(have ^ set(group))})')
        for f, txt in group.items():
            p = os.path.join(out, sub, f)
            if os.path.exists(p) and open(p, encoding='utf-8').read() != txt: err.append(f'{sub}/{f} distinto del regenerado')
    if lite['tiles'] != index: err.append('índice de teselas distinto del regenerado')
    if lite['ndata'] != len(items): err.append('ndata')
    if sum(c[1] for c in lite['countries']) != len(items): err.append('suma de países != placas')
    if len(points['pts']) != 2 * lite['n'] or len(search['id']) != lite['n']: err.append('n de puntos/búsqueda')
    if sum(c[0] for c in lite['a0']) != lite['n']: err.append('suma de a0 != visibles')
    tile_of = {str(s['id']): core_tile[i] for i, (s, _) in enumerate(items)}
    bad = [i for i, sid in enumerate(search['id']) if tile_of.get(sid) != search['t'][i]]
    if bad: err.append(f'búsqueda: {len(bad)} placas con tesela distinta')
    if len(set(search['id'])) != len(search['id']): err.append('búsqueda: ids repetidos')
    # cada placa visible está en el índice de búsqueda y su punto cae dentro del búfer de su tesela
    Q = points['q']; la = lo = 0; px = {k: (a, o) for k, a, o in points['px']}
    for k in range(lite['n']):
        la += points['pts'][2 * k]; lo += points['pts'][2 * k + 1]
        a, o = px.get(k, (la / Q, lo / Q)); t = index[search['t'][k]]
        if not (t[1] - BUF_LA - 0.01 <= a <= t[3] + BUF_LA + 0.01 and t[0] - BUF_LO - 0.01 <= o <= t[2] + BUF_LO + 0.01):
            err.append(f'punto {k} lejos de su tesela'); break
    if err:
        print('FALLA v38 split check:\n  ' + '\n  '.join(err[:20])); sys.exit(1)
    print(f'OK v38 split check: fuentes sin cambios (sha256 de {len(src)} archivos), {len(files)} teselas y {len(ids)} trozos de ids '
          f'idénticos al regenerarlos, {lite["n"]} puntos/entradas de búsqueda coherentes')

if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'build':
        out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else os.path.join(ROOT, 'data/v38')
        cmd_build(sys.argv[2], out)
    elif len(sys.argv) == 2 and sys.argv[1] == 'check':
        cmd_check()
    else:
        print(__doc__); sys.exit(2)
