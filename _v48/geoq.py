# v47: consulta de geocodificación (dirección + ciudad) para una fila de wp-sin-coord.json. Compartido por geocode.py y finish_geocode.
import re
def place(wp):
    L, t = wp.split(':', 1)
    t = re.sub(r'\s*\((?:gemeente|Niederlande|Rheinland|Hessen|Sachsen|Westfalen|Oberpfalz|Franken|Saale|Mosel|Bayern|[^)]*)\)\s*$', '', t)
    pats = [r'^Liste der Stolpersteine (?:in der Provinz|im Département|im Komitat|im Kreis|im Landkreis|in der Region|im Bezirk|in|im|auf|am|an der|an|bei|der)\s+', r'^Lijst van (?:Stolpersteine|struikelstenen) (?:in|op|te|op het|in het|in de)\s+', r'^Seznam kamenů zmizelých (?:v|ve|na)\s+']
    for p in pats: t = re.sub(p, '', t)
    t = re.sub(r"^(?:Stolpersteine in the |Stolpersteine in |Liste des Stolpersteine en |Pietre d'inciampo a |Anexo:Stolpersteine en (?:la |las |el )?(?:Comunidad |Comarca |Provincia de |Islas )?|Kamenovi spoticanja u )", '', t)
    if t in ('Stolpersteine', 'Projecte Stolpersteine/Pedres de la Memòria', 'Tlakovec spomina'): return ''
    if re.match(r'^(?:het )?Brussels Hoofdstedelijk Gewest', t): return 'Brussel'
    if t.startswith('Kölner Stadtteil'): return 'Köln'
    t = re.sub(r'^(?:(?:der|den|dem|die|das|des|het|de|im|in|vor|auf)\s+)?(?:(?:früheren|belgischen|ehemaligen)\s+)?(?:Metropolitanstadt|Provinz|Woiwodschaft|Comarca|Gespanschaft|Verbandsgemeinde|Autonomen Gemeinschaft|Valencianischen Gemeinschaft|Großraum|Gemeinde|Region|Kölner Stadtteil|Stadtteil|Municipio [IVX]+ von|Brussels Hoofdstedelijk Gewest)\s*', '', t)
    t = re.sub(r'^(?:der|den|dem|die|das|het)\s+', '', t)
    t = re.sub(r'\s+Region$', '', t)
    t = re.sub(r'^(Prag|Praha|Salzburger|Rom|Köln|Wien)[- ].*$', lambda m: {'Salzburger': 'Salzburg'}.get(m.group(1), m.group(1)), t) if re.match(r'^(Prag|Praha|Salzburger Altstadt)', t) else t
    t = re.sub(r'^(?:Berlin|Amsterdam|Rotterdam|Den Haag|Hamburg|Wien|München)-[A-ZÄÖÜ][\w\- ]*$', lambda m: m.group(0).split('-')[0], t)
    if t.startswith('Berlin-'): t = 'Berlin'
    t = t.replace('Mailand', 'Milano').replace('Griechenland', 'Greece')
    return t.strip()
def query(r):
    a = (r.get('a') or '').strip()
    if not a: return None
    a = re.sub(r'\s*\(.*?\)', '', a).strip(' ,')
    p = place(r['wp'])
    if not p: return a
    return a if re.search(r'(?<!\w)' + re.escape(p.lower()) + r'(?!\w)', a.lower()) else f'{a}, {p}'
