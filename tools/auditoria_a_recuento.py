#!/usr/bin/env python3
"""AUDITORÍA A · recuento independiente (no usa split.py ni los scripts de _v48).
Lee la lista de archivos que carga el mapa directamente de app3d.js, cuenta registro a registro y comprueba:
 1. cada archivo: meta.count (si existe) == número de registros;
 2. ids únicos en todo el mapa;
 3. total del mapa == N_DATA de tests/v24-align-check.py;
 4. balance: total de la rama base (git, mismo método) − retirados (limpieza/retiradas-*.json) + altas (altas/*.json) == total actual;
 5. cada alta está en el mapa y ningún retirado sigue en él;
 6. recuento por país (cc, vacío = DE) y por fuente, escrito en el informe.
Uso: python3 tools/auditoria_a_recuento.py [--base origin/main] [--out informe.json]
Termina con APROBADO o NO APROBADO + motivos."""
import json, re, sys, os, glob, subprocess, collections, argparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('--base', default='origin/main'); ap.add_argument('--out'); a = ap.parse_args()
def files_from_js(js):
    blk = re.search(r'const addedFiles = \[(.*?)\];', js, re.S).group(1)
    return ['data/stones.json'] + re.findall(r"\[\s*'[^']+'\s*,\s*'([^']+)'\s*\]", blk)
def read(path, rev=None):
    if rev: return subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{path}'], capture_output=True, check=True).stdout.decode('utf-8')
    return open(os.path.join(ROOT, path), encoding='utf-8').read()
def load(rev=None):
    recs = {}; per = {}; bad = []; dup = []
    for f in files_from_js(read('app3d.js', rev)):
        j = json.loads(read(f, rev)); st = j.get('stones') or []
        per[f] = len(st)
        mc = (j.get('meta') or {}).get('count')
        if f != 'data/stones.json' and mc is not None and mc != len(st): bad.append(f'{f}: meta.count {mc} ≠ {len(st)} registros')
        for s in st:
            if s['id'] in recs: dup.append(s['id'])
            recs[s['id']] = (s, f)
    return recs, per, bad, dup
FAIL = []
now, per, bad, dup = load(); FAIL += bad
if dup: FAIL.append(f'{len(dup)} ids repetidos en el mapa (p. ej. {dup[:5]})')
n = len(now)
src = read('tests/v24-align-check.py'); m = re.search(r'N_DATA, N_VIS = (\d+), (\d+)', src); ndata = int(m.group(1))
if ndata != n: FAIL.append(f'N_DATA de los tests {ndata} ≠ recuento {n}')
base, _, _, _ = load(a.base); nb = len(base)
ret = set()
for f in glob.glob(ROOT + '/_v48/limpieza/retiradas-*.json') + glob.glob(ROOT + '/limpieza/retiradas-*.json'):
    for r in json.load(open(f)): ret.add((r.get('registro') or r)['id'])
alt = set()
for f in glob.glob(ROOT + '/_v48/altas/*.json'):
    for k, v in json.load(open(f)).items():
        if isinstance(v, list): alt.update(v)
ret_in_base = {i for i in ret if i in base}
alt_ret = alt & ret   # altas de esta rama retiradas después como duplicado (guardadas en retiradas)
alt_net = alt - ret
exp = nb - len(ret_in_base) + len(alt_net)
if exp != n: FAIL.append(f'balance: base {nb} − retiradas {len(ret_in_base)} + altas netas {len(alt_net)} = {exp} ≠ actual {n}')
falta = [i for i in alt_net if i not in now]; sigue = [i for i in ret if i in now]
if falta: FAIL.append(f'{len(falta)} altas no están en el mapa ({falta[:5]})')
if sigue: FAIL.append(f'{len(sigue)} retiradas siguen en el mapa ({sigue[:5]})')
otros = set(now) - set(base) - alt_net
if otros: FAIL.append(f'{len(otros)} registros nuevos sin anotar en altas/ ({list(otros)[:5]})')
cc = collections.Counter((s.get('cc') or 'DE') for s, _ in now.values())
cc_alt = collections.Counter((now[i][0].get('cc') or 'DE') for i in alt_net if i in now)
srcs_alt = collections.Counter(now[i][0].get('src') for i in alt_net if i in now)
res = {'total_actual': n, 'total_base': nb, 'base': a.base, 'retiradas': len(ret_in_base), 'altas': len(alt_net), 'altas_brutas': len(alt), 'altas_retiradas_despues': len(alt_ret), 'por_archivo': per, 'por_pais': dict(cc.most_common()), 'altas_por_pais': dict(cc_alt.most_common()), 'altas_por_fuente': dict(srcs_alt.most_common()), 'fallos': FAIL, 'veredicto': 'NO APROBADO' if FAIL else 'APROBADO'}
if a.out: json.dump(res, open(a.out, 'w'), ensure_ascii=False, indent=1)
print(f'Recuento: actual {n}, base {a.base} {nb}, retiradas {len(ret_in_base)}, altas netas {len(alt_net)} (brutas {len(alt)}, retiradas después como duplicado {len(alt_ret)})')
print('Altas por país:', dict(cc_alt.most_common())); print('Altas por fuente:', dict(srcs_alt.most_common()))
for f in FAIL: print('  ✗', f)
print('AUDITORÍA A (recuento):', res['veredicto'])
sys.exit(1 if FAIL else 0)
