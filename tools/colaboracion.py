#!/usr/bin/env python3
"""Genera colaboracion/para-fundaciones.csv: lo que conviene comunicar a cada organización (fundaciones, ciudades,
comunidades OSM/Wikidata/Wikipedia), agrupado por organización y con su contacto público.
Tipos:
  no_en_lista_de_la_ciudad  placa del mapa (OSM/Wikidata/Wikipedia) cerca de las piedras de un portal municipal pero que
                            NO casa con ninguna fila de ese portal (misma regla que el dedupe _v48/dupes.Index): candidata a faltar en la lista oficial
  posible_doble_registro    dos registros de la MISMA fuente revisados como distintos en la auditoría B: conviene que la fuente lo confirme
  variante_de_nombre        dos fuentes nombran distinto a la misma piedra (fusionadas) o nombre corregido en la limpieza
  problema_de_datos         nombre que es una URL de nodo en blanco de Wikidata, registros que no son una persona, registros de grupo
  permiso_necesario         fuentes sin licencia abierta: no se importan; piedras declaradas y contacto
Uso: python3 tools/colaboracion.py  (lee data/, _v48/limpieza/, tools/revisados-distintos.csv, tools/fuentes-permiso.csv)"""
import csv, json, os, sys, glob, collections, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + '/tests/v38'); sys.path.insert(0, ROOT + '/_v48')
import split, dupes
os.chdir(ROOT)
ORG = {
 'osm': ('OpenStreetMap (comunidad)', 'https://community.openstreetmap.org/ · https://wiki.openstreetmap.org/wiki/DE:Stolpersteine'),
 'wd': ('Wikidata (WikiProject Stolpersteine)', 'https://www.wikidata.org/wiki/Wikidata:WikiProject_Stolpersteine'),
 'koeln': ('NS-Dokumentationszentrum der Stadt Köln', 'nsdok@stadt-koeln.de'),
 'berlin': ('Koordinierungsstelle Stolpersteine Berlin', 'kavcic@stolpersteine-berlin.de · https://www.stolpersteine-berlin.de'),
 'denhaag': ('Gemeente Den Haag (open data)', 'datashop@denhaag.nl'),
 'memmingen': ('Stadt Memmingen', 'ob-buero@memmingen.de · gis@memmingen.de'),
 'aachen': ('Stadt Aachen (geoservice)', 'geoservice@mail.aachen.de'),
}
def org(src, s=None):
    src = src or ''
    if src.startswith('osm'): return ORG['osm']
    if src.startswith('wd'): return ORG['wd']
    if src.startswith('wp'):
        w = (s or {}).get('wp') or ''
        m = re.match(r'([a-z\-]+):(.+)', w)
        if m: return ('Wikipedia (%s)' % m.group(1), 'https://%s.wikipedia.org/wiki/Talk:%s' % (m.group(1), m.group(2).replace(' ', '_')))
        return ('Wikipedia', 'página de discusión del artículo')
    k = src.replace('47', '')
    if k in ORG: return ORG[k]
    p = ROOT + '/pipeline/sources/%s_opendata.json' % src
    if os.path.exists(p):
        j = json.load(open(p)); return (j.get('name') or src, j.get('homepage') or '')
    return (src, '')
rows = []
def add(tipo, src, s, detalle, extra_id='', o=None):
    o = o or org(src, s)
    rows.append([o[0], o[1], tipo, (s or {}).get('id', ''), extra_id, (s or {}).get('n', ''), (s or {}).get('a', ''), (s or {}).get('cc') or ('DE' if s else ''), detalle])
items = split.load_items(); BY = {s['id']: s for s, _ in items}
# 1. no en la lista de la ciudad
import build_opendata48 as bo
for key, gen in bo.GEN.items():
    try: P = [r for r in gen() if r.get('n')]
    except Exception as e: print('portal', key, 'no disponible:', e); continue
    idx = dupes.Index(P); near = dupes.Index([])
    cell = collections.defaultdict(list)
    for r in P: cell[(round(r['la'], 2), round(r['lo'], 2))].append(r)
    o = ORG.get(key) or org(key)
    n = 0
    for s, _ in items:
        if (s.get('src') or '').replace('47', '') == key or not s.get('n'): continue
        c = (round(s['la'], 2), round(s['lo'], 2))
        if not any(dupes.dist(s['la'], s['lo'], r['la'], r['lo']) <= 400 for dx in (-.01, 0, .01) for dy in (-.01, 0, .01) for r in cell.get((round(c[0] + dx, 2), round(c[1] + dy, 2)), [])): continue
        if idx.find(s) is None:
            add('no_en_lista_de_la_ciudad', key, s, 'en el mapa por %s; no casa con ninguna fila del portal %s (nombre/dirección/≤300 m)' % (s.get('src'), key), o=o); n += 1
    print('portal', key, 'filas', len(P), 'piedras del mapa sin fila en el portal', n)
# 2. posible doble registro (misma fuente)
for r in csv.DictReader(open('tools/revisados-distintos.csv', encoding='utf-8')):
    if r['motivo'].startswith('misma fuente'):
        a = BY.get(r['id_a']) or {'id': r['id_a'], 'n': r['nombre_a']}
        add('posible_doble_registro', a.get('src') or re.search(r'\((.*?)\)', r['motivo']).group(1), a, '«%s» y «%s» muy parecidos y próximos; la fuente los registra como dos piedras: confirmar' % (r['nombre_a'], r['nombre_b']), r['id_b'])
# 3. variantes de nombre
for f in glob.glob('_v48/limpieza/retiradas-*.json'):
    for x in json.load(open(f)):
        m = re.match(r'duplicado de (\S+)', x.get('motivo', '')); s = x['registro']
        if not m: continue
        q = BY.get(m.group(1))
        if q and dupes.namekey(q.get('n')) != dupes.namekey(s.get('n')) and s.get('n'):
            add('variante_de_nombre', s.get('src'), s, 'misma piedra que %s «%s» (%s); grafías distintas' % (q['id'], q.get('n'), q.get('src')), q['id'])
for r in csv.DictReader(open('_v48/limpieza/cambios-nombre.csv', encoding='utf-8')):
    s = BY.get(r['id']) or {'id': r['id'], 'n': r['nombre_ahora']}
    if 'genid' in (r['nombre_antes'] or ''):
        add('problema_de_datos', s.get('src') or 'wd', s, 'en Wikidata el nombre de la persona es un nodo en blanco (%s); tomado de la inscripción: «%s»' % (r['nombre_antes'], r['nombre_ahora']))
    else:
        add('variante_de_nombre', s.get('src'), s, 'registro de grupo o nombre doble «%s» → «%s»' % (r['nombre_antes'], r['nombre_ahora']))
# 4. no-persona
for r in csv.DictReader(open('_v48/limpieza/no-persona.csv', encoding='utf-8')):
    s = BY.get(r['id']) or {'id': r['id'], 'n': r['nombre'], 'a': r['dirección']}
    add('problema_de_datos', r['fuente'], s, 'no es (o no consta como) una persona: %s; %s' % (r['categoría'], r['decisión']))
# 5. permiso
for r in csv.DictReader(open('tools/fuentes-permiso.csv', encoding='utf-8')):
    rows.append([r['fuente'], r['contacto_publico'], 'permiso_necesario', '', '', '', r['lugar'], '', '%s; piedras declaradas: %s; %s' % (r['motivo'], r['piedras_declaradas'], r['url'])])
rows.sort(key=lambda r: (r[0], r[2], r[3]))
os.makedirs('colaboracion', exist_ok=True)
with open('colaboracion/para-fundaciones.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['organizacion', 'contacto_publico', 'tipo', 'id', 'id_relacionado', 'nombre', 'direccion', 'pais', 'detalle']); w.writerows(rows)
c = collections.Counter((r[0], r[2]) for r in rows)
print('filas', len(rows)); print(collections.Counter(r[2] for r in rows))
for (o, t), n in sorted(c.items(), key=lambda x: -x[1])[:25]: print(' ', n, o, t)
