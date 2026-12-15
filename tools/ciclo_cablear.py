#!/usr/bin/env python3
"""Cablea en el mapa una fuente con permiso ya auditada por tools/ciclo_calidad.py (una sola vez por fuente; idempotente).
- app3d.js: ADDED_SRCS, ADDED_ID_RE (prefijo), ADDED_SOURCE_META (etiqueta exacta de _v48/socios/fuentes.json), addedFiles
- 2d/app.js: lista de archivos
- pipeline/sources/<key>_permiso.json: fase 2, enabled=false, publish_allowed=false (NUNCA sale en la API ni en descargas abiertas)
- _v48/altas/socios-<key>.json: ids de la fuente (para la auditoría A de recuento)
- pipeline/tests/test_pipeline.py: la lista cerrada de fuentes incluye <key>_permiso
- fuentes.json: cableada=true
Uso: python3 tools/ciclo_cablear.py --fuente muenchen [--altas-solo]"""
import json, os, re, sys, argparse
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SOC = ROOT + '/_v48/socios'
def js_str(s): return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--fuente', required=True); ap.add_argument('--altas-solo', action='store_true'); a = ap.parse_args()
    F = json.load(open(SOC + '/fuentes.json', encoding='utf-8')); cfg = next(c for c in F if c['key'] == a.fuente)
    key, pre, fil = cfg['key'], cfg['prefijo'], cfg['archivo']
    data = json.load(open(ROOT + '/' + fil, encoding='utf-8'))
    os.makedirs(ROOT + '/_v48/altas', exist_ok=True)
    json.dump({key: sorted(s['id'] for s in data['stones'])}, open(ROOT + '/_v48/altas/socios-%s.json' % key, 'w'), ensure_ascii=False)
    if a.altas_solo: print('altas', len(data['stones'])); return
    p = ROOT + '/app3d.js'; js = open(p, encoding='utf-8').read(); js0 = js
    if not re.search(r"const ADDED_SRCS = new Set\(\[[^\]]*'%s'" % key, js):
        js = re.sub(r"(const ADDED_SRCS = new Set\(\[[^\]]*?)(\n\]\);)", lambda m: m.group(1) + ", '%s'" % key + m.group(2), js, count=1)
    m = re.search(r"const ADDED_ID_RE = /\^\(([^)]*)\)/;", js)
    if pre not in m.group(1).split('|'):
        js = js.replace(m.group(0), "const ADDED_ID_RE = /^(%s|%s)/;" % (m.group(1), pre), 1)
    if not re.search(r"\n  %s: \{ label:" % re.escape(key), js):
        ent = "  %s: { label: %s, url: %s, lbName: %s }" % (key, js_str(cfg['etiqueta_mapa']), js_str(cfg['url']), js_str(cfg['permiso']['organizacion']))
        js = re.sub(r"(const ADDED_SOURCE_META = \{[\s\S]*?)(\n\};)", lambda m: m.group(1) + ",\n" + ent + m.group(2), js, count=1)
    if ("['%s', '%s']" % (key, fil)) not in js:
        js = re.sub(r"(const addedFiles = \[[\s\S]*?)(\n  \];)", lambda m: m.group(1) + ",\n    ['%s', '%s']" % (key, fil) + m.group(2), js, count=1)
    if js != js0: open(p, 'w', encoding='utf-8').write(js)
    p = ROOT + '/2d/app.js'; t = open(p, encoding='utf-8').read()
    if ("'../%s'" % fil) not in t:
        m = re.search(r"(  '\.\./data/[\w.-]+\.json')\n\]\.map\(", t)
        t = t[:m.end(1)] + ",\n  '../%s'" % fil + t[m.end(1):]
        open(p, 'w', encoding='utf-8').write(t)
    src = {"id": key + "_permiso", "name": cfg['permiso']['organizacion'] + " (permiso escrito; solo mapa)",
           "description": cfg['nota'], "phase": 2, "enabled": False, "publish_allowed": False, "adapter": "generic_tabular",
           "license": "LicenseRef-permiso-escrito", "license_url": cfg['url'], "attribution": cfg['atribucion'], "homepage": cfg['url'],
           "license_family": "partners/" + key + "_permiso", "id_prefix": re.sub(r'[^a-z0-9]', '', pre) + "perm", "priority": 90,
           "permission": cfg['permiso'],
           "input": {"path": fil, "format": "json", "records_path": "stones"},
           "mapping": {"name": "n", "record_id": {"column": "id"}, "places": [{"role": "memorial", "label": "a", "locality": "c", "lat": "la", "lon": "lo", "country": "cc"}]}}
    json.dump(src, open(ROOT + '/pipeline/sources/%s_permiso.json' % key, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    p = ROOT + '/pipeline/tests/test_pipeline.py'; t = open(p, encoding='utf-8').read()   # v48: la lista cerrada de fuentes del test
    sid = "'%s_permiso'" % key
    if sid not in t:
        m = re.search(r"self\.assertEqual\(sorted\(srcs\), \[([^\]]*)\]\)", t)
        ids = sorted([x.strip() for x in m.group(1).split(',') if x.strip()] + [sid], key=lambda x: x.strip("'"))
        t = t[:m.start(1)] + ', '.join(ids) + t[m.end(1):]; open(p, 'w', encoding='utf-8').write(t)
    for c in F:
        if c['key'] == key: c['cableada'] = True
    json.dump(F, open(SOC + '/fuentes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('cableada', key, len(data['stones']), 'placas')
if __name__ == '__main__': main()
