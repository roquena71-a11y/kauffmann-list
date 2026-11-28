#!/usr/bin/env python3
"""v38 (prototipo): parte los datos del mapa en un resumen ligero + teselas por zona. NO modifica data/stones.json ni las listas municipales
(solo las lee); escribe data/v38/overview.json y data/v38/tiles/*.json con las MISMAS placas (objetos sin tocar).
Uso: build_split.py REF_DUMP.json   (REF_DUMP = salida de tests/v38-dump-reference.py: lo que el cliente v37 calcula hoy)"""
import json, re, sys, os, math, collections
ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
D = os.path.join(ROOT, 'data'); OUT = os.path.join(D, 'v38'); TD = os.path.join(OUT, 'tiles')
ref = json.load(open(sys.argv[1]))
js = open(os.path.join(ROOT, 'app3d.js'), encoding='utf-8').read()
added_files = re.findall(r"\['(\w+)', '(data/[\w.-]+\.json)'\]", js)
S = 1e7
def q(x): return int(round(x * S))
ALIGN = json.load(open(os.path.join(D, 'align-v24.json')))
base = json.load(open(os.path.join(D, 'stones.json')))
items = [(s, 0, 'base') for s in base['stones']]
for key, f in added_files:
    j = json.load(open(os.path.join(ROOT, f)))
    items += [(s, 1, key) for s in j.get('stones', [])]
assert len(items) == ref['ndata'], (len(items), ref['ndata'])
def pos(s):
    return (s['dla'], s['dlo']) if s.get('dla') is not None and s.get('dlo') is not None else (s['la'], s['lo'])
# ---- teselas: cuadrícula 0,25° x 0,40° (la de a0), subdividida en 4 hasta <= MAXN placas o lado mínimo
MAXN, MINLA, BUF_LA, BUF_LO = int(os.environ.get('V38_MAXN', 2500)), 0.004, 0.0035, 0.0055
cells = collections.defaultdict(list)
for i, (s, a, k) in enumerate(items):
    la, lo = pos(s); cells[(math.floor(la / 0.25), math.floor(lo / 0.40))].append(i)
leaves = []
def split(w, so, e, n, idx, depth=0):
    if len(idx) <= MAXN or (n - so) / 2 < MINLA:
        leaves.append((w, so, e, n, idx)); return
    mla, mlo = (so + n) / 2, (w + e) / 2
    quad = collections.defaultdict(list)
    for i in idx:
        la, lo = pos(items[i][0]); quad[(la >= mla, lo >= mlo)].append(i)
    for (hn, he), ids in quad.items():
        split(mlo if he else w, mla if hn else so, e if he else mlo, n if hn else mla, ids, depth + 1)
for (ca, co), idx in sorted(cells.items()):
    split(co * 0.40, ca * 0.25, (co + 1) * 0.40, (ca + 1) * 0.25, idx)
# búfer: cada tesela lleva además las placas a <= ~350 m de su borde (el cliente descarta ids repetidos)
import bisect
order = sorted(range(len(items)), key=lambda i: pos(items[i][0]))
las = [pos(items[i][0])[0] for i in order]
os.makedirs(TD, exist_ok=True)
for f in os.listdir(TD): os.remove(os.path.join(TD, f))
tiles = []; tot = 0
for t, (w, so, e, n, core) in enumerate(leaves):
    a, b = bisect.bisect_left(las, so - BUF_LA), bisect.bisect_right(las, n + BUF_LA)
    sel = [i for i in order[a:b] if w - BUF_LO <= pos(items[i][0])[1] < e + BUF_LO and (so - BUF_LA <= pos(items[i][0])[0] < n + BUF_LA)]
    sel.sort()
    # mismas placas, mismo orden relativo que en los archivos originales; la marca «added» dice de qué lista vienen
    body = {'ix': [i for i in sel if not items[i][1]] + [i for i in sel if items[i][1]],   # posición de cada placa en la carga completa (stones.json y luego las listas): mismo orden que v37
            'stones': [items[i][0] for i in sel if not items[i][1]], 'added': [items[i][0] for i in sel if items[i][1]],
            'align': [g for g in ALIGN['g'] if w <= g[1] / S < e and so <= g[0] / S < n]}   # entradas de data/align-v24.json cuyo centro cae en el núcleo de la tesela (sin cambiar)
    fn = 't%04d.json' % t
    txt = json.dumps(body, ensure_ascii=False, separators=(',', ':'))
    open(os.path.join(TD, fn), 'w', encoding='utf-8').write(txt); tot += len(txt.encode())
    tiles.append([fn, round(w, 5), round(so, 5), round(e, 5), round(n, 5), len(core), len(sel)])
# ---- resumen
def enc_pts(pts):
    # mismo orden que VISIBLE en el cliente (el agrupado de cuadros de MapLibre depende del orden: así los cuadros salen idénticos)
    P = [(q(la), q(lo)) for lo, la in pts]
    out = []; pa = po = 0
    for a, o in P: out += [a - pa, o - po]; pa, po = a, o
    return out
ov = {'v': 38, 'meta': ref['meta'], 'n': ref['nvis'], 'ndata': ref['ndata'], 'q': S,
      'pts': enc_pts(ref['pts']),
      'lights': [x for lo, la, n in sorted(ref['lights'], key=lambda g: (g[1] // 0.1, g[0] // 0.1, g[1], g[0])) for x in (q(la), q(lo), n)],
      'countries': [[c['cc'], c['n'], c['w'], c['s'], c['e'], c['nn']] for c in ref['countries']],
      'cities': ref['cities'], 'tiles': tiles, 'align_step': ALIGN['step']}
open(os.path.join(OUT, 'overview.json'), 'w', encoding='utf-8').write(json.dumps(ov, ensure_ascii=False, separators=(',', ':')))
print('teselas', len(tiles), 'bytes en teselas', tot, 'placas con búfer', sum(t[6] for t in tiles), 'núcleo', sum(t[5] for t in tiles), 'max', max(t[6] for t in tiles))
