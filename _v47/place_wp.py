#!/usr/bin/env python3
"""v47: coloca (dla/dlo de DIBUJO) las placas de data/wp47-added-20261206.json y wpgeo47-added-20261206.json. No toca la/lo, ni las demás placas, ni align-v24.json.
Reglas (las de tests/v24-align-check.py, con margen): cuadrado de la columna a >=0,5 m de los edificios OSM de la fuente de
geometría de su país (se exige centro a >=1,45 m, cubre cualquier giro), fuera de la calzada de vías rodadas, >=1,60 m de
cualquier otra columna, <=24,5 m de su coordenada registrada. Los grupos sin hueco válido se colocan en cuadrícula sin la regla
de edificio y se documentan en residuales-acera-v47.csv."""
import json, math, os, sys, time, csv
from collections import defaultdict
from pathlib import Path
import numpy as np, shapely
from shapely.ops import unary_union
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'pipeline' / 'tools')); sys.path.insert(0, str(R / '_v47'))
import align24_geo as AG
import roadway20 as RWY
from geo import hav, M_LAT
import importlib.util
spec = importlib.util.spec_from_file_location('pn', str(R / '_v47' / 'place_nuevos.py')); PN = importlib.util.module_from_spec(spec); spec.loader.exec_module(PN)
FILES = ['data/wp47-added-20261206.json', 'data/wpgeo47-added-20261206.json']   # v47: las dos se colocan juntas (comparten calles y huecos)
STEP, GAP, MAXMOVE, BCLEAR = 1.85, 1.62, 24.5, 1.45

def load():
    items = {}; draw = {}
    for s in json.load(open(R / 'data/stones.json', encoding='utf-8'))['stones']: items[s['id']] = s
    for f in sorted((R / 'data').glob('*-added-2026*.json')):
        if 'data/' + f.name in FILES: continue
        for s in json.load(open(f, encoding='utf-8')).get('stones') or []: items[s['id']] = s
    A = json.load(open(R / 'data/align-v24.json', encoding='utf-8'))
    for e in A['g']:
        for sid, p in zip(e[4:], AG.place_ll(e[0] / 1e7, e[1] / 1e7, len(e) - 4, e[3], e[2] * math.pi / 1800, A.get('step') or STEP)): draw[sid] = p
    for s in items.values():
        if s['id'] not in draw: draw[s['id']] = (s['dla'], s['dlo']) if s.get('dla') is not None else (s['la'], s['lo'])
    return draw

def main():
    t0 = time.time()
    draw = load(); occ = PN.Occupied(draw)
    JS = [json.load(open(R / F, encoding='utf-8')) for F in FILES if (R / F).exists()]; news = [s for J in JS for s in J['stones']]
    groups = PN.cluster_new(news); groups.sort(key=lambda g: -len(g))
    print('nuevas', len(news), 'grupos', len(groups), 'mayor', len(groups[0]), flush=True)
    by_cc = defaultdict(list)
    for g in groups: by_cc[g[0].get('cc') or 'DE'].append(g)
    placed = {}; resid = []; stats = defaultdict(int)
    for cc in sorted(by_cc, key=lambda c: -sum(len(g) for g in by_cc[c])):
        geo = PN.geo_for(cc); print('==', cc, sum(len(g) for g in by_cc[cc]), round(time.time() - t0), flush=True)
        for gi, g in enumerate(by_cc[cc]):
            g = sorted(g, key=lambda s: ((s.get('n') or ''), s['id'])); n = len(g)
            la0 = sum(s['la'] for s in g) / n; lo0 = sum(s['lo'] for s in g) / n
            kx = M_LAT * math.cos(math.radians(la0))
            rec = np.array([((s['lo'] - lo0) * kx, (s['la'] - la0) * M_LAT) for s in g])
            forb = None
            if geo is not None:
                B, bt, lines = geo.local(la0, lo0, 45 + 2 * n)
                parts = []
                if len(B): parts.append(unary_union(list(B)).buffer(BCLEAR))
                veh = [l.buffer(RWY.semiwidth(t) + 0.05) for l, t in lines if RWY.is_vehicular(t)]
                if veh: parts.append(unary_union(veh))
                if parts: forb = unary_union(parts); shapely.prepare(forb)
            ang0 = PN.street_ang(geo, la0, lo0)
            angs = []
            for a in (ang0, ang0 + math.pi / 2, 0.0, math.pi / 2, math.pi / 4, 3 * math.pi / 4):
                a %= math.pi
                if all(abs(a - b) > 0.05 for b in angs): angs.append(a)
            # candidatos de centro: espiral en metros hasta MAXMOVE
            C = [(0.0, 0.0)] + [(r * math.cos(t), r * math.sin(t)) for r in np.arange(0.5, MAXMOVE, 0.5) for t in np.linspace(0, 2 * math.pi, max(8, int(2 * math.pi * r / 0.6)), endpoint=False)]
            def tryit(use_geo):
                if n == 1:
                    lay = [(1, 0.0, [(0.0, 0.0)])]
                else:
                    lay = [(cols, a, AG.grid_offsets(n, cols, a, STEP)) for a in angs for cols in PN.layouts(n)]
                # posición registrada tal cual (solo para una placa)
                for cx, cy in C:
                    for cols, a, offs in lay:
                        P = np.array([(cx + ox, cy + oy) for ox, oy in offs])
                        if n == 1: P = rec + np.array([cx, cy])
                        if np.any(np.hypot(*(P - rec).T) > MAXMOVE): continue
                        if use_geo and forb is not None and shapely.contains_xy(forb, P[:, 0], P[:, 1]).any(): continue
                        LL = [(la0 + y / M_LAT, lo0 + x / kx) for x, y in P]
                        if any(hav(s['la'], s['lo'], la, lo) > MAXMOVE for s, (la, lo) in zip(g, LL)): continue
                        if any(occ.min_dist(la, lo)[0] < GAP for la, lo in LL): continue
                        return LL
                return None
            LL = tryit(True); why = 'ok'
            if LL is None:
                LL = tryit(False); why = 'residual'
            if LL is None:
                print('  SIN HUECO', [s['id'] for s in g], flush=True); why = 'fail'; LL = [(s['la'], s['lo']) for s in g]
            stats[why] += n
            for s, (la, lo) in zip(g, LL):
                placed[s['id']] = (la, lo); occ.add(s['id'], la, lo)
                if why != 'ok': resid.append((s, why, n))
            if gi % 500 == 0: print('  ', cc, gi, '/', len(by_cc[cc]), dict(stats), round(time.time() - t0), flush=True)
    nset = 0
    for s in news:
        la, lo = placed[s['id']]
        if PN.dist_eq(s['la'], s['lo'], la, lo) < 0.01: s.pop('dla', None); s.pop('dlo', None); continue
        s['dla'] = round(la, 8); s['dlo'] = round(lo, 8); nset += 1
    for F, J in zip([F for F in FILES if (R / F).exists()], JS): open(R / F, 'w', encoding='utf-8').write(json.dumps(J, ensure_ascii=False, separators=(',', ':')))
    with open(R / 'residuales-acera-v47.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['id', 'pais', 'nombre', 'tipo', 'estado_solver', 'holgura3d_m', 'holgura2d_m', 'deficit_m', 'motivo'])
        for s, why, n in resid:
            w.writerow([s['id'], s.get('cc') or 'DE', s.get('n'), 'fallo', 'ajustada' if why == 'residual' else 'sin_mover', '', '', '',
                        'v47 Wikipedia: grupo de %d placas; sin hueco libre de edificios de OSM a <=24,5 m de la coordenada del artículo para la cuadrícula completa; se coloca en cuadrícula sin apilar y no se aleja más para no falsear su dirección' % n])
    print('colocadas', len(placed), dict(stats), 'dla escritos', nset, 'residuales', len(resid), '(%.0fs)' % (time.time() - t0), flush=True)

if __name__ == '__main__':
    main()
