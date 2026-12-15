#!/usr/bin/env python3
"""v48: coloca (dla/dlo de DIBUJO) SOLO las placas nuevas de v48 (ids en _v48/altas/*.json), en el archivo que las contenga.
No toca la/lo, ni las placas anteriores (son obstáculos fijos con su posición de dibujo), ni align-v24.json.
Mismas reglas que place_nuevos.py (v47): fuera de edificios y calzada, ≥1,60 m de otra columna, ≤24,7 m de la coordenada registrada."""
import json, math, os, sys, time
from collections import defaultdict
from pathlib import Path

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'pipeline' / 'tools'))
os.environ.setdefault('PYTHONPATH', '')
import align24_geo as AG
import roadway20 as RWY
from geo import hav, M_LAT
from shapely.geometry import Point

NEW_FILES = [
    'data/osm47-added-20261206.json',
    'data/wd47-added-20261206.json',
    'data/leipzig-added-20261206.json',
]
STEP, GAP, COL_HALF, MARGIN, MAXMOVE = 1.85, 1.60, 0.60, 0.56, 24.7
EPS = 1e-6
NEW_SET = set()

def dist_eq(la1, lo1, la2, lo2):
    ky = M_LAT
    kx = M_LAT * math.cos(math.radians((la1 + la2) / 2))
    return math.hypot((la2 - la1) * ky, (lo2 - lo1) * kx)

def layouts(n):
    if n <= 1:
        return [1]
    out = []
    if n <= 8:
        out.append(n)  # una fila
    cols = math.ceil(math.sqrt(n))
    for c in (cols, cols + 1, max(1, cols - 1), 2, 3, 4, min(n, 8)):
        if c not in out and 1 <= c <= n:
            out.append(c)
    return out

import glob as _glob
ALTAS = set()
for _f in _glob.glob(str(R / '_v48' / 'altas' / '*.json')):
    for _k, _v in json.load(open(_f)).items():
        if isinstance(_v, list): ALTAS.update(_v)
def load_all():
    items = {}
    stones = json.load(open(R / 'data/stones.json', encoding='utf-8'))['stones']
    for s in stones:
        s['_file'] = 'data/stones.json'
        items[s['id']] = s
    for f in sorted((R / 'data').glob('*-added-2026*.json')):
        rel = 'data/' + f.name
        j = json.load(open(f, encoding='utf-8'))
        kind = None
        for s in j.get('stones') or []:
            s['_file'] = rel
            s['_kind'] = 'new' if s['id'] in ALTAS else 'old'
            items[s['id']] = s
            if s['_kind'] == 'new':
                NEW_SET.add(s['id'])
    A = json.load(open(R / 'data/align-v24.json', encoding='utf-8'))
    draw = {}
    for e in A['g']:
        n = len(e) - 4
        pts = AG.place_ll(e[0] / 1e7, e[1] / 1e7, n, e[3], e[2] * math.pi / 1800, A.get('step') or STEP)
        for sid, p in zip(e[4:], pts):
            if sid is None: continue   # v48: hueco de cuadrícula
            draw[sid] = p
    for s in items.values():
        if s['id'] in draw:
            continue
        if s.get('dla') is not None and s.get('dlo') is not None:
            draw[s['id']] = (s['dla'], s['dlo'])
        else:
            draw[s['id']] = (s['la'], s['lo'])
    return items, draw

class Occupied:
    def __init__(self, pts, skip=()):
        self.cell = 0.00002
        self.grid = defaultdict(list)
        self.pts = {}
        for sid, (la, lo) in pts.items():
            if sid in skip:
                continue
            self.add(sid, la, lo)

    def _key(self, la, lo):
        return (math.floor(la / self.cell), math.floor(lo / self.cell))

    def add(self, sid, la, lo):
        self.pts[sid] = (la, lo)
        self.grid[self._key(la, lo)].append(sid)

    def min_dist(self, la, lo, ignore=()):
        a0, b0 = self._key(la, lo)
        md, who = 1e9, None
        for da in range(-4, 5):
            for db in range(-4, 5):
                for sid in self.grid.get((a0 + da, b0 + db), ()):
                    if sid in ignore:
                        continue
                    pla, plo = self.pts[sid]
                    d = dist_eq(la, lo, pla, plo)
                    if d < md:
                        md, who = d, sid
        return md, who

GEO = {}

def geo_for(cc):
    key = cc or 'DE'
    if key not in GEO:
        try:
            GEO[key] = AG.Geo(key)
            print(f'  geo {key}: {GEO[key].nb} edif, {GEO[key].nh} vías', flush=True)
        except SystemExit as e:
            print(f'  geo {key}: no disponible ({e})', flush=True)
            GEO[key] = None
        except Exception as e:
            print(f'  geo {key}: error {e}', flush=True)
            GEO[key] = None
    return GEO[key]

def local_ok(la, lo, ang, geo, rec_la, rec_lo):
    if hav(rec_la, rec_lo, la, lo) > MAXMOVE + EPS or dist_eq(rec_la, rec_lo, la, lo) > MAXMOVE + EPS:
        return False, '25m'
    if geo is None:
        return True, 'nogeo'
    # Las placas añadidas se dibujan con _ang=0 (app3d.js); la holgura hay que medirla así, no con el rumbo de la fila.
    ang = 0.0
    B, btree, lines = geo.local(la, lo, 80)
    x, y = AG.to_local(la, lo, la, lo)
    x, y = float(x), float(y)
    sq = AG.squares([x], [y], ang, COL_HALF)[0]
    pt = Point(x, y)
    dsq = 99.0
    dc = 99.0
    if btree is not None:
        dsq = min((float(__import__('shapely').distance(sq, B[k])) for k in btree.query(sq, predicate='dwithin', distance=8)), default=99.0)
        dc = min((float(__import__('shapely').distance(pt, B[k])) for k in btree.query(pt, predicate='dwithin', distance=8)), default=99.0)
    if dsq < MARGIN - EPS:
        return False, f'edif:{dsq:.3f}'
    if dc >= RWY.BLD_EXEMPT_NEAR:
        veh = [(l, RWY.semiwidth(t)) for l, t in lines if RWY.is_vehicular(t)]
        rc = min((l.distance(pt) - sw for l, sw in veh), default=99.0)
        if rc < -EPS:
            return False, f'calzada:{rc:.3f}'
    return True, 'ok'

def street_ang(geo, la, lo):
    if geo is None:
        return 0.0
    B, btree, lines = geo.local(la, lo, 40)
    pt = Point(0.0, 0.0)
    best = None
    for ls, t in lines:
        if not RWY.is_vehicular(t) and t.get('highway') not in ('living_street', 'service', 'pedestrian', 'footway', 'path', 'residential'):
            continue
        d = ls.distance(pt)
        if best is None or d < best[0]:
            # bearing of nearest segment
            coords = list(ls.coords)
            if len(coords) < 2:
                continue
            # nearest point projection approx: closest vertex pair
            mind, ang = 1e9, 0.0
            for i in range(len(coords) - 1):
                x1, y1 = coords[i]; x2, y2 = coords[i + 1]
                vx, vy = x2 - x1, y2 - y1
                L2 = vx * vx + vy * vy or 1e-12
                tpar = max(0, min(1, ((0 - x1) * vx + (0 - y1) * vy) / L2))
                qx, qy = x1 + tpar * vx, y1 + tpar * vy
                dd = math.hypot(qx, qy)
                if dd < mind:
                    mind = dd
                    ang = math.atan2(vy, vx) % math.pi
            best = (d, ang)
    return best[1] if best else 0.0

def cluster_new(news):
    parent = list(range(len(news)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    def same_addr(a, b):
        if not a.get('a') or not b.get('a'):
            return False
        return a.get('a') == b.get('a') and (a.get('c') or '') == (b.get('c') or '')
    for i, a in enumerate(news):
        for j in range(i + 1, len(news)):
            b = news[j]
            lim = 15.0 if same_addr(a, b) else 3.5
            if dist_eq(a['la'], a['lo'], b['la'], b['lo']) <= lim:
                parent[find(i)] = find(j)
    groups = defaultdict(list)
    for i, s in enumerate(news):
        groups[find(i)].append(s)
    return list(groups.values())

def try_place(group, occ, geo, ang0):
    group = sorted(group, key=lambda s: ((s.get('n') or ''), s['id']))
    n = len(group)
    la0 = sum(s['la'] for s in group) / n
    lo0 = sum(s['lo'] for s in group) / n
    angs = []
    for a in (ang0, ang0 + math.pi / 2, 0.0, math.pi / 2, math.pi / 4, 3 * math.pi / 4):
        a = a % math.pi
        if all(abs(a - b) > 0.05 for b in angs):
            angs.append(a)
    # first: raw positions if singleton / already good
    if n == 1:
        s = group[0]
        ok, why = local_ok(s['la'], s['lo'], 0.0, geo, s['la'], s['lo'])
        md, who = occ.min_dist(s['la'], s['lo'])
        if ok and md >= GAP - EPS:
            return [(s['la'], s['lo'], 0.0)], 'raw'
    # offset search, nearest first (never start at the edge)
    offs = [(0.0, 0.0)]
    for i in range(-20, 21):
        for j in range(-14, 15):
            ds, dt = i * 0.5, j * 0.25
            if ds == 0 and dt == 0:
                continue
            offs.append((ds, dt))
    offs.sort(key=lambda p: (p[0]*p[0] + p[1]*p[1], abs(p[0]), abs(p[1])))
    for ang in angs:
        cA, sA = math.cos(ang), math.sin(ang)
        for cols in layouts(n):
            for ds, dt in offs:
                    # east, north offset of center
                    east = ds * cA - dt * sA
                    north = ds * sA + dt * cA
                    cla = la0 + north / M_LAT
                    clo = lo0 + east / (M_LAT * math.cos(math.radians(la0)))
                    pts = AG.place_ll(cla, clo, n, cols, ang, STEP) if n > 1 else [(cla, clo)]
                    good = True
                    for (la, lo), s in zip(pts, group):
                        if dist_eq(s['la'], s['lo'], la, lo) > MAXMOVE or hav(s['la'], s['lo'], la, lo) > MAXMOVE:
                            good = False
                            break
                        md, _ = occ.min_dist(la, lo)
                        # also vs other members of this layout
                        if md < GAP - EPS:
                            good = False
                            break
                    if not good:
                        continue
                    # member-member
                    for i in range(n):
                        for j in range(i + 1, n):
                            if dist_eq(pts[i][0], pts[i][1], pts[j][0], pts[j][1]) < GAP - EPS:
                                good = False
                                break
                        if not good:
                            break
                    if not good:
                        continue
                    for (la, lo) in pts:
                        ok, why = local_ok(la, lo, ang, geo, group[0]['la'], group[0]['lo'])
                        # check each vs its own recorded point already done; building uses this pos
                    # per-stone recorded + local
                    reasons = []
                    for (la, lo), s in zip(pts, group):
                        ok, why = local_ok(la, lo, ang, geo, s['la'], s['lo'])
                        if not ok:
                            reasons.append(why)
                            good = False
                            break
                    if good:
                        move = max(dist_eq(s['la'], s['lo'], p[0], p[1]) for s, p in zip(group, pts))
                        return [(p[0], p[1], ang) for p in pts], f'grid cols={cols} ang={ang:.2f} move={move:.2f}'
    return None, 'fail'

def main():
    t0 = time.time()
    items, draw = load_all()
    news = [s for s in items.values() if s.get('_kind') == 'new']
    print(f'nuevas {len(news)}; ocupadas previas {len(draw) - len(news)}', flush=True)
    occ = Occupied(draw, skip=NEW_SET)
    groups = cluster_new(news)
    groups.sort(key=lambda g: -len(g))
    print(f'grupos nuevos: {len(groups)} (mayor {len(groups[0])})', flush=True)
    placed = {}  # id -> (la, lo, ang, why)
    failed = []
    # process by country so we load geo once
    by_cc = defaultdict(list)
    for g in groups:
        cc = g[0].get('cc') or 'DE'
        by_cc[cc].append(g)
    # DE first (most)
    order = sorted(by_cc, key=lambda c: -sum(len(g) for g in by_cc[c]))
    for cc in order:
        print(f'== {cc} ({sum(len(g) for g in by_cc[cc])} placas) ==', flush=True)
        geo = geo_for(cc)
        for g in by_cc[cc]:
            ang0 = street_ang(geo, g[0]['la'], g[0]['lo'])
            pts, why = try_place(g, occ, geo, ang0)
            if not pts:
                # No hay hueco a <=24,7 m (p. ej. el geocódigo cae en el centro de un edificio grande).
                # Se deja en la/lo y se documenta como excepción de acera.
                failed.append(g)
                for s in g:
                    placed[s['id']] = (s['la'], s['lo'], 0.0, 'excepción-edificio')
                    occ.add(s['id'], s['la'], s['lo'])
                print(f'  EXCEPCIÓN edificio { [s["id"] for s in g] } { [s.get("n") for s in g] }', flush=True)
                continue
            gsort = sorted(g, key=lambda s: ((s.get('n') or ''), s['id']))
            for s, p in zip(gsort, pts):
                placed[s['id']] = (p[0], p[1], p[2], why)
                occ.add(s['id'], p[0], p[1])
            if why != 'raw' or len(g) > 1:
                print(f'  {len(g)} {why} ids={ [s["id"] for s in gsort] }', flush=True)
    print(f'colocadas {len(placed)}  excepciones {len(failed)}  ({time.time()-t0:.0f}s)', flush=True)
    if failed:
        print('EXCEPCIONES (sin dla, quedan en la/lo):', [[s['id'] for s in g] for g in failed])
    # write dla/dlo only when different from la/lo (>1 cm)
    changed_files = set()
    n_set = 0
    for fid in sorted({s['_file'] for s in news}):
        j = json.load(open(R / fid, encoding='utf-8'))
        for s in j['stones']:
            if s['id'] not in placed: continue
            la, lo, ang, why = placed[s['id']]
            if dist_eq(s['la'], s['lo'], la, lo) < 0.01:
                s.pop('dla', None); s.pop('dlo', None)
                continue
            s['dla'] = round(la, 8)
            s['dlo'] = round(lo, 8)
            n_set += 1
            changed_files.add(fid)
        open(R / fid, 'w', encoding='utf-8').write(json.dumps(j, ensure_ascii=False, separators=(',', ':')))
    print(f'dla/dlo escritos en {n_set} placas, archivos {sorted(changed_files)}')
    # leftover check among all visible-like positions
    bad_stack = bad_gap = 0
    ids = list(placed)
    for i, a in enumerate(ids):
        la, lo = placed[a][0], placed[a][1]
        md, who = occ.min_dist(la, lo, ignore={a})
        if md < 0.01:
            bad_stack += 1
        elif md < 1.55 - 1e-6:
            bad_gap += 1
            if bad_gap <= 8:
                print('  gap', a, who, round(md, 3))
    print(f'verificación: apiladas={bad_stack} gap<1,55={bad_gap}')

if __name__ == '__main__':
    main()
