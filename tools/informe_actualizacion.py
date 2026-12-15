#!/usr/bin/env python3
"""Escribe informes/actualizacion-AAAA-MM-DD.md con los resultados de una actualización (tools/actualizar-placas.sh).
Lee: lista de archivos del mapa (app3d.js), _v48/altas/<día>.json, _v48/limpieza/, _v48/nuevos48/stats.json,
informes/auditoria-{a,b,c}-<día>.json, informes/tiempos-<día>.json (si existe), colaboracion/para-fundaciones.csv y
tools/fuentes-permiso.csv. Todos los números salen de esos archivos (nada a mano).
Uso: python3 tools/informe_actualizacion.py AAAA-MM-DD [N_DATA N_VIS]"""
import json, os, sys, csv, glob, re, collections, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sys.path.insert(0, ROOT + '/tests/v38'); import split
DAY = sys.argv[1] if len(sys.argv) > 1 else __import__('datetime').date.today().isoformat()
def lj(p, d=None):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return d
def f(n): return f'{n:,}'.replace(',', '.') if isinstance(n, int) else str(n)
items = split.load_items(); BY = {s['id']: s for s, _ in items}
alt = {}
for p in sorted(glob.glob('_v48/altas/*.json')):
    for k, v in (lj(p) or {}).items():
        if isinstance(v, list):
            for i in v: alt[i] = k
ret = []
for p in glob.glob('_v48/limpieza/retiradas-*.json'): ret += lj(p, [])
A = lj(f'informes/auditoria-a-{DAY}.json', {}); B = lj(f'informes/auditoria-b-{DAY}.json', {}); C = lj(f'informes/auditoria-c-{DAY}.json', {})
T = lj(f'informes/tiempos-{DAY}.json')
def city(s):
    c = s.get('c') or ''
    if c and not c.isdigit(): return c
    a = s.get('a') or ''
    m = re.search(r'(?:\d{4,5}\s+)?([^\d,][^,]*)$', a); return (m.group(1).strip() if m else '') or '?'
L = []; w = L.append
w(f'# Actualización de Stolpersteine · {DAY}\n')
w('Solo fuentes libres (OSM ODbL, Wikidata CC0, Wikipedia CC BY-SA, portales municipales con licencia abierta). Commit solo local; nada publicado.\n')
w('## Totales\n')
w(f'- Placas en el mapa: **{f(len(items))}**' + (f' ({f(int(sys.argv[3]))} visibles)' if len(sys.argv) > 3 else ''))
if A: w(f"- Base `{A.get('base')}`: {f(A.get('total_base'))} · retiradas en la limpieza: {f(A.get('retiradas'))} · altas nuevas: {f(A.get('altas'))}")
w('')
w('### Altas por fuente\n'); w('| Fuente | Altas |'); w('|---|---:|')
for k, n in collections.Counter(alt.values()).most_common(): w(f'| {k} | {f(n)} |')
w('\n### Altas por país\n'); w('| País | Altas |'); w('|---|---:|')
for k, n in collections.Counter((BY[i].get('cc') or 'DE') for i in alt if i in BY).most_common(): w(f'| {k} | {f(n)} |')
w('\n### Ciudades con más altas\n'); w('| Ciudad | País | Altas |'); w('|---|---|---:|')
for (c, cc), n in collections.Counter((city(BY[i]), BY[i].get('cc') or 'DE') for i in alt if i in BY).most_common(20): w(f'| {c} | {cc} | {f(n)} |')
w('\n### Mapa completo por país (top 20)\n'); w('| País | Placas |'); w('|---|---:|')
for k, n in collections.Counter((s.get('cc') or 'DE') for s, _ in items).most_common(20): w(f'| {k} | {f(n)} |')
w('\n### Mapa completo por fuente\n'); w('| Fuente | Placas |'); w('|---|---:|')
for k, n in collections.Counter(s.get('src') for s, _ in items).most_common(): w(f'| {k} | {f(n)} |')
w('\n## Limpieza (marcado, nada borrado en silencio)\n')
mot = collections.Counter(('duplicado' if r['motivo'].startswith('duplicado') else 'registro de grupo' if 'grupo' in r['motivo'] else 'nodo vacío' if 'vacío' in r['motivo'] else 'otro') for r in ret)
w(f'- Registros retirados del mapa (guardados íntegros con su motivo en `_v48/limpieza/retiradas-*.json`): {f(len(ret))} — ' + ', '.join(f'{k} {f(n)}' for k, n in mot.most_common()))
for p, t in [('_v48/limpieza/no-persona.csv', 'marcados como no-persona (se quedan, marcados)'), ('_v48/limpieza/duplicados.csv', 'pares dudosos revisados (no se tocan)'), ('_v48/limpieza/cambios-nombre.csv', 'nombres corregidos (grupos, nombres duplicados, URLs genid de Wikidata)'), ('tools/revisados-distintos.csv', 'pares parecidos revisados como personas/piedras distintas')]:
    try: w(f'- {t}: {f(sum(1 for _ in csv.DictReader(open(p, encoding="utf-8"))))} (`{p}`)')
    except FileNotFoundError: pass
st = lj('_v48/nuevos48/stats.json', {})
if st:
    w('\n### Candidatos descartados por ya estar en el mapa (dedupe)\n'); w('| Fuente | ' + ' | '.join(['nuevas', 'ya estaban']) + ' |'); w('|---|---:|---:|')
    for k, v in st.get('stats', {}).items(): w(f"| {k} | {f(v.get('NUEVO', 0))} | {f(sum(n for m, n in v.items() if m != 'NUEVO'))} |")
w('\n## Auditorías\n')
for nm, d, extra in [('A · recuento independiente', A, lambda d: f"actual {f(d.get('total_actual'))}, balance base−retiradas+altas comprobado"), ('B · duplicados difusos', B, lambda d: f"{f(d.get('registros'))} registros, {f(d.get('pares_candidatos'))} pares candidatos, {f(d.get('revisados_distintos'))} revisados distintos, {f(d.get('sin_revisar'))} sin revisar"), ('C · cotejo con la fuente', C, lambda d: f"muestra {d.get('muestra')} de {f(d.get('altas'))} altas (semilla {d.get('semilla')}), verificadas {d.get('verificadas')}")]:
    if d: w(f"- **{nm}: {d.get('veredicto')}** — {extra(d)}" + (('. Motivos: ' + '; '.join(d.get('fallos') or [])) if d.get('fallos') else ''))
    else: w(f'- {nm}: no ejecutada')
w('\n## Tiempos de carga\n')
if T: [w(f'- {k}: {v}') for k, v in T.items()]
else: w('- no medidos en esta ejecución (tests/v23-ux-and-perf-check.py)')
w('\n## Para fundaciones y ciudades\n')
try:
    R = list(csv.DictReader(open('colaboracion/para-fundaciones.csv', encoding='utf-8')))
    w(f'`colaboracion/para-fundaciones.csv`: {f(len(R))} filas. ' + ', '.join(f'{k} {f(n)}' for k, n in collections.Counter(r["tipo"] for r in R).most_common()))
except FileNotFoundError: w('(sin generar)')
w('\n## Fuentes que necesitan permiso (no importadas)\n'); w('| Fuente | Lugar | Piedras declaradas | Contacto |'); w('|---|---|---|---|')
for r in csv.DictReader(open('tools/fuentes-permiso.csv', encoding='utf-8')): w(f"| {r['fuente']} | {r['lugar']} | {r['piedras_declaradas']} | {r['contacto_publico']} |")
h = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip(); b = subprocess.run(['git', 'branch', '--show-current'], capture_output=True, text=True).stdout.strip()
w(f'\n---\nRama `{b}`, commit previo `{h}` (el commit de esta actualización se crea después de este informe). Nada se ha publicado.')
os.makedirs('informes', exist_ok=True); open(f'informes/actualizacion-{DAY}.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print(f'informes/actualizacion-{DAY}.md escrito ({len(L)} líneas)')
