"""v49: recoloca las altas v49 de fuentes v22 (Krefeld/Moers) con las reglas EXACTAS de tests/v22-new-render-placement.py:
geometría DE-batch1, centro fuera de edificio, columna >=0,5 m, fuera de calzada, >=1,55 m de otras columnas,
cuadrícula rígida 1,85 m dentro del grupo (misma dirección), <=25 m de la/lo (la/lo NO se tocan).
Uso: python _v49/place_v22_49.py /workspace/kl-kiel-v49/dibujo.json [--write]"""
import json, math, pickle, sys, os
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'pipeline' / 'tools'))
import sidewalk20 as SW, roadway20 as RWY
from geo import to_xy, to_ll, hav, M_LAT
from shapely.geometry import Point, Polygon, LineString
V22_SRCS = None
src_txt = open(R / 'tests' / 'v22-new-render-placement.py').read()
ns = {}
exec(src_txt[src_txt.index('V22_SRCS = {'):src_txt.index('}', src_txt.index('V22_SRCS = {')) + 1], ns)
V22_SRCS = ns['V22_SRCS']
ALTAS = {x for v in json.load(open(R / '_v49' / 'altas' / 'v49.json')).values() for x in v}
def dist_eq(a, b, c, d): return math.hypot((a - c) * M_LAT, (b - d) * M_LAT * math.cos(math.radians((a + c) / 2)))
def dist_cons(a, b, c, d): return max(hav(a, b, c, d), dist_eq(a, b, c, d))
def square(x, y, ang, h=0.6):
    c, s = math.cos(ang), math.sin(ang)
    return Polygon([(x + c * dx - s * dy, y + s * dx + c * dy) for dx, dy in ((-h, -h), (h, -h), (h, h), (-h, h))])
def load_near(p):
    d = pickle.load(open(p, 'rb')); N = SW.Near()
    for bid, (o, i, t) in d['buildings'].items(): N.add_b(bid, o, i, t)
    for hid, (pp, t) in d['highways'].items(): N.add_h(hid, pp, t)
    return N
N = load_near(Path(os.environ.get('V22_NEAR_DIR', '/workspace/v22-data/near')) / 'DE-batch1.pkl')
def site_ok(la, lo, ang):
    PB, *_ = SW.local_geom(N, la, lo, rad=80); pt = Point(0, 0); dc = 99.0
    if PB is not None and not PB.is_empty:
        if PB.intersects(pt): return False, 'inside'
        dc = PB.distance(pt)
        for a in (ang, ang + math.pi / 4):  # holgura: también a 45°
            sq = square(0, 0, a)
            if PB.intersects(sq) or PB.distance(sq) < 0.56: return False, 'col'
    rc = 99.0; o = (la, lo)
    for hid in N.around(N.hi, la, lo, 4):
        pts, t = N.h[hid]
        if not RWY.is_vehicular(t) or len(pts) < 2: continue
        ls = LineString([to_xy(a, c, o) for a, c in pts])
        if ls.distance(pt) > 80: continue
        rc = min(rc, ls.distance(pt) - RWY.semiwidth(t))
    if dc >= RWY.BLD_EXEMPT_NEAR - 0.5 and rc < 0.15: return False, 'road'
    return True, ''
rows = json.load(open(sys.argv[1]))
S = [dict(id=r[0], src=r[1], cc=r[2], a=r[3], sla=r[4], slo=r[5], la=r[6], lo=r[7], ang=r[8]) for r in rows if not r[9] and r[6] is not None]
vnew = [s for s in S if s['src'] in V22_SRCS]
ng = SW.groups_of([dict(s) for s in vnew]); gid = {s['id']: gi for gi, g in enumerate(ng) for s in g}
pos = {s['id']: s for s in S}
def grid_ok(g):
    if len(g) < 2: return True
    ds = [dist_eq(g[i]['la'], g[i]['lo'], g[j]['la'], g[j]['lo']) for i in range(len(g)) for j in range(i + 1, len(g))]
    return min(ds) >= 1.85 - 0.08 and any(abs(d - 1.85) <= 0.08 for d in ds)
def violations(s):
    ok, why = site_ok(s['la'], s['lo'], s['ang'])
    if not ok: return why
    g = ng[gid[s['id']]]
    if not grid_ok([pos[m['id']] for m in g if m['id'] not in pending]): return 'grid'
    if dist_cons(s['sla'], s['slo'], s['la'], s['lo']) > 25: return 'over25'
    for o in S:
        if o['id'] == s['id'] or (o['src'] in V22_SRCS and gid.get(o['id']) == gid[s['id']]): continue
        if abs(o['la'] - s['la']) < 0.0002 and abs(o['lo'] - s['lo']) < 0.0003 and dist_eq(s['la'], s['lo'], o['la'], o['lo']) < 1.55: return 'gap'
    return ''
pending = set()
targets = [s for s in vnew if s['id'] in ALTAS]
bad = [(s['id'], violations(s)) for s in targets]
print('altas v22-src:', len(targets), 'con fallo:', [b for b in bad if b[1]])
moved = {}
pending = {b[0] for b in bad if b[1]}
for sid, why in bad:
    if not why: continue
    pending.discard(sid)
    s = pos[sid]; g = [pos[m['id']] for m in ng[gid[sid]] if m['id'] != sid and m['id'] not in pending]
    fixed = [m for m in g if m['id'] not in ALTAS] or g
    best = None
    for base in fixed:
        ang = base['ang'] or 0.0
        for th in (ang, ang + math.pi / 2):
            ca, sa = math.cos(th), math.sin(th)
            o = (base['la'], base['lo'])
            for i in range(-10, 11):
                for j in range(-10, 11):
                    if i == 0 and j == 0: continue
                    x = 1.85 * (i * ca - j * sa); y = 1.85 * (i * sa + j * ca)
                    la, lo = to_ll(x, y, o)
                    if dist_cons(s['sla'], s['slo'], la, lo) > 24.5: continue
                    ds = [dist_eq(la, lo, m['la'], m['lo']) for m in g]
                    if min(ds) < 1.80 or not any(abs(d - 1.85) <= 0.04 for d in ds): continue
                    cost = dist_eq(la, lo, sum(m['la'] for m in g) / len(g), sum(m['lo'] for m in g) / len(g))
                    if best and cost >= best[0]: continue
                    old = (s['la'], s['lo'], s['ang']); s['la'], s['lo'], s['ang'] = la, lo, ang
                    v = violations(s)
                    if not v: best = (cost, la, lo, ang)
                    s['la'], s['lo'], s['ang'] = old
    if not best: print('SIN SOLUCIÓN', sid, why); continue
    s['la'], s['lo'], s['ang'] = best[1], best[2], best[3]
    moved[sid] = (round(best[1], 7), round(best[2], 7))
    print('movida', sid, why, '->', moved[sid], 'a', round(dist_cons(s['sla'], s['slo'], best[1], best[2]), 2), 'm de la/lo; ahora:', violations(s) or 'OK')
print('recheck:', [(s['id'], violations(s)) for s in targets if violations(s)])
if '--write' in sys.argv and moved:
    for src in ('krefeld', 'moers'):
        p = R / 'data' / f'{src}-added-20261121.json'; txt = open(p).read(); d = json.loads(txt)
        n = 0
        for st in d['stones']:
            if st['id'] in moved: st['dla'], st['dlo'] = moved[st['id']]; n += 1
        if n:
            open(p, 'w').write(json.dumps(d, ensure_ascii=False, indent=2) + ('\n' if txt.endswith('\n') else ''))
            print('escrito', p.name, n)
