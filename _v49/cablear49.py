#!/usr/bin/env python3
"""v49: cablea Kiel (cc-by-4) y Wesel (dl-de-zero) en el mapa y en el pipeline (idempotente), igual que Essen/Duisburg/Madrid en v48.
Moers/Krefeld ya estaban cableados (sus altas van a sus archivos de siempre)."""
import json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D); sys.path.insert(0, D)
import fuentes49
def js_str(s): return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"
NUEVAS = {'kiel': dict(lbName='Stadtarchiv Kiel (kiel.de)'), 'wesel': dict(lbName='Stadt Wesel, Stadtarchiv')}
p = ROOT + '/app3d.js'; js = open(p, encoding='utf-8').read(); js0 = js
for key, extra in NUEVAS.items():
    cfg = fuentes49.SRC[key]; pre = cfg['prefijo']; fil = cfg['archivo']
    if not re.search(r"const ADDED_SRCS = new Set\(\[[^\]]*'%s'" % key, js):
        js = re.sub(r"(const ADDED_SRCS = new Set\(\[[^\]]*?)(\n\]\);)", lambda m: m.group(1) + ", '%s'" % key + m.group(2), js, count=1)
    m = re.search(r"const ADDED_ID_RE = /\^\(([^)]*)\)/;", js)
    if pre not in m.group(1).split('|'):
        js = js.replace(m.group(0), "const ADDED_ID_RE = /^(%s|%s)/;" % (m.group(1), pre), 1)
    if not re.search(r"\n  %s: \{ label:" % re.escape(key), js):
        ent = "  %s: { label: %s, url: %s, lbName: %s }" % (key, js_str(cfg['etiqueta']), js_str(cfg['url']), js_str(extra['lbName']))
        js = re.sub(r"(const ADDED_SOURCE_META = \{[\s\S]*?)(\n\};)", lambda m: m.group(1) + ",\n" + ent + m.group(2), js, count=1)
    if ("['%s', '%s']" % (key, fil)) not in js:
        js = re.sub(r"(const addedFiles = \[[\s\S]*?)(\n  \];)", lambda m: m.group(1) + ",\n    ['%s', '%s']" % (key, fil) + m.group(2), js, count=1)
if js != js0: open(p, 'w', encoding='utf-8').write(js)
p = ROOT + '/2d/app.js'; t = open(p, encoding='utf-8').read()
for key in NUEVAS:
    fil = fuentes49.SRC[key]['archivo']
    if ("'../%s'" % fil) not in t:
        m = re.search(r"(  '\.\./data/[\w.-]+\.json')\n\]\.map\(", t)
        t = t[:m.end(1)] + ",\n  '../%s'" % fil + t[m.end(1):]
open(p, 'w', encoding='utf-8').write(t)
tpl = json.load(open(ROOT + '/pipeline/sources/madrid_opendata.json', encoding='utf-8'))
for key in NUEVAS:
    cfg = fuentes49.SRC[key]; src = json.loads(json.dumps(tpl))
    src.update(id=key + '_opendata', name={'kiel': 'Stolpersteine in Kiel (Landeshauptstadt Kiel / Stadtarchiv Kiel, CC BY 4.0)', 'wesel': 'Stolpersteine in Wesel (Stadt Wesel, dl-de/zero-2-0)'}[key],
               description={'kiel': 'WFS «Stolpersteine» de la Landeshauptstadt Kiel (data.gov.de, CC BY 4.0); una placa por entidad con coordenadas. Copia usada: Internet Archive 2026-07-20 (el WFS estaba en mantenimiento).',
                            'wesel': 'GeoJSON «Stolpersteine in Wesel» de la Stadt Wesel (Geodatenkatalog Niederrhein, dl-de/zero-2-0); una placa por fila con coordenadas.'}[key],
               license={'kiel': 'CC-BY-4.0', 'wesel': 'dl-de/zero-2-0'}[key], license_url=cfg['licencia_url'], attribution=cfg['atribucion'], homepage=cfg['url'],
               license_family=cfg['fam'], id_prefix=cfg['prefijo'].rstrip('-'))
    src['input'] = dict(tpl['input'], path=cfg['archivo'], retrieved='2026-12-16')
    src['mapping']['record_id']['strip_prefix'] = cfg['prefijo']
    json.dump(src, open(ROOT + '/pipeline/sources/%s_opendata.json' % key, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
p = ROOT + '/pipeline/tests/test_pipeline.py'; t = open(p, encoding='utf-8').read()
m = re.search(r"self\.assertEqual\(sorted\(srcs\), \[([^\]]*)\]\)", t)
ids = [x.strip() for x in m.group(1).split(',') if x.strip()]
for key in NUEVAS:
    if "'%s_opendata'" % key not in ids: ids.append("'%s_opendata'" % key)
ids = sorted(ids, key=lambda x: x.strip("'"))
t = t[:m.start(1)] + ', '.join(ids) + t[m.end(1):]; open(p, 'w', encoding='utf-8').write(t)
p = ROOT + '/pipeline/families.json'; F = json.load(open(p, encoding='utf-8')); fam = F['families']
a_k = 'Landeshauptstadt Kiel / Stadtarchiv Kiel, Stolpersteine in Kiel (CC BY 4.0, https://data.gov.de/suche/daten/stolpersteine-in-kiel)'
if a_k not in fam['cc-by-4']['attribution']: fam['cc-by-4']['attribution'].append(a_k)
fam['cc-by-4']['description'] = fam['cc-by-4']['description'].replace('(Den Haag, Memmingen, Firenze)', '(Den Haag, Memmingen, Firenze, Madrid, Kiel)')
a_w = 'Stadt Wesel (https://geodatenkatalog-niederrhein.de/trefferanzeige?docuuid=7d96b38d-768a-4c15-a8d4-933c9f6113f3)'
if a_w not in fam['dl-de-zero']['attribution']: fam['dl-de-zero']['attribution'].append(a_w)
fam['dl-de-zero']['description'] = fam['dl-de-zero']['description'].replace('Xanten, Erkrath, Dormagen)', 'Xanten, Erkrath, Dormagen, Wesel)')
raw = open(p, encoding='utf-8').read(); ind = len(raw.split('\n')[1]) - len(raw.split('\n')[1].lstrip(' '))
open(p, 'w', encoding='utf-8').write(json.dumps(F, ensure_ascii=False, indent=ind) + ('\n' if raw.endswith('\n') else ''))
print('cableadas', list(NUEVAS))
