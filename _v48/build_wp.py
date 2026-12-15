# v47: wp-nuevos.json -> data/wp47-added-20261206.json (listas de Wikipedia, CC BY-SA 4.0; familia propia cc-by-sa)
import json, re, os, hashlib, collections, time, urllib.parse
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
fil = json.load(open(D + '/wp-filas.json')); PAGES = fil['pages']
rows = json.load(open(os.environ.get('WP_NUEVOS', D + '/wp-nuevos.json')))   # v47: WP_NUEVOS = wp-nuevos-todas.json tras finish_geocode
BIG = {'Berlin', 'Hamburg', 'Frankfurt', 'Köln', 'München', 'Wien', 'Wiesbaden', 'Gelsenkirchen', 'Düsseldorf', 'Dortmund', 'Essen', 'Duisburg', 'Bremen', 'Hannover', 'Stuttgart', 'Mainz', 'Bonn', 'Graz', 'Salzburg', 'Leipzig', 'Dresden', 'Kassel', 'Amsterdam', 'Praha', 'Prag', 'Bochum', 'Bielefeld', 'Mannheim', 'Karlsruhe', 'Tübingen', 'Kiel', 'Lübeck', 'Magdeburg', 'Halle', 'Krefeld', 'Aachen', 'Münster', 'Braunschweig', 'Chemnitz', 'Erfurt', 'Rostock', 'Potsdam', 'Würzburg', 'Nürnberg', 'Regensburg', 'Augsburg', 'Freiburg', 'Heidelberg', 'Trier', 'Koblenz', 'Saarbrücken', 'Oldenburg', 'Osnabrück', 'Göttingen', 'Bremerhaven', 'Wuppertal', 'Solingen', 'Hagen', 'Darmstadt', 'Offenbach', 'Hanau', 'Gießen', 'Marburg', 'Fulda'}
def city(wp):
    L, t = wp.split(':', 1)
    m = None
    if L == 'de': m = re.match(r'Liste der Stolpersteine in (?!der |den )(.+)$', t)
    elif L == 'nl': m = re.match(r'Lijst van (?:Stolpersteine|struikelstenen) in (?!het |de )(.+)$', t)
    elif L == 'en': m = re.match(r'(?:List of )?Stolpersteine in (.+)$', t)
    elif L == 'it': m = re.match(r"Pietre d'inciampo a (.+)$", t)
    if not m: return None, None
    x = m.group(1).strip()
    if re.search(r'(?i)kreis|landkreis|region|provin|kraj|bezirk|county|gewest|vlaanderen|wallonië|friesland|drenthe|gelderland|limburg|brabant|holland|zeeland|overijssel|groningen \(provincie\)|utrecht \(provincie\)|polen|tschechien|österreich|ungarn|italien|slowakei|schweiz|land |gardasee|ibiza|formentera|insel', x): return None, None
    x = re.sub(r'\s*\((?:gemeente|stad|Stadt)\)$', '', x)
    sub = None
    m2 = re.match(r'^([^-–]+?)[-–](.+)$', x)
    if m2 and m2.group(1).strip() in BIG: x, sub = m2.group(1).strip(), m2.group(2).strip()
    m3 = re.match(r'^(Frankfurt|Wien|Berlin|Hamburg|Köln|München|Wiesbaden|Graz) (.+)$', x)
    if m3 and not sub: x, sub = m3.group(1), m3.group(2)
    return x, sub
def permalink(wp, revid):
    L, t = wp.split(':', 1)
    return 'https://%s.wikipedia.org/w/index.php?title=%s&oldid=%d' % (L, urllib.parse.quote(t.replace(' ', '_')), revid)
BB = {'NL': (50.7, 53.7, 3.2, 7.3), 'BE': (49.4, 51.6, 2.5, 6.5), 'DE': (47.2, 55.1, 5.8, 15.1), 'CZ': (48.5, 51.1, 12.0, 18.9), 'IT': (35.5, 47.1, 6.6, 18.6), 'AT': (46.3, 49.1, 9.5, 17.2), 'HU': (45.7, 48.6, 16.1, 22.9), 'SK': (47.7, 49.7, 16.8, 22.6), 'PL': (49.0, 54.9, 14.1, 24.2), 'SI': (45.4, 46.9, 13.3, 16.6), 'CH': (45.8, 47.9, 5.9, 10.5), 'ES': (27.6, 43.8, -18.2, 4.4), 'NO': (57.9, 71.2, 4.5, 31.1), 'DK': (54.5, 57.8, 8.0, 15.2), 'GR': (34.8, 41.8, 19.3, 29.7), 'UA': (44.3, 52.4, 22.1, 40.3), 'LT': (53.8, 56.5, 20.9, 26.9), 'FR': (41.3, 51.1, -5.2, 9.6)}
recs = []; ids = set(); skipped = collections.Counter()
for r in rows:
    b = BB.get(r['cc'])
    if not b or not (b[0] <= r['la'] <= b[1] and b[2] <= r['lo'] <= b[3]): skipped['fuera_del_pais'] += 1; continue
    pg = PAGES[r['wp']]
    h = hashlib.sha1(('%s|%d|%s|%.6f|%.6f' % (r['wp'].split(':')[0], pg['pageid'], r['n'], r['la'], r['lo'])).encode()).hexdigest()[:10]
    sid = 'wp-' + h
    if sid in ids: skipped['id_repetido'] += 1; continue
    ids.add(sid)
    isgeo = bool(r.get('geo'))   # v47: geocodificadas (Nominatim, ODbL) -> familia propia cc-by-sa-odbl, fuente wpgeo47
    o = {'id': sid, 'la': round(r['la'], 7), 'lo': round(r['lo'], 7), 'src': 'wpgeo47' if isgeo else 'wp47', 'n': r['n']}
    ins = r.get('i') or ''
    ins = re.sub(r'\b\d+(?:x\d+)?px\b|\b(?:mini|miniatur|thumb|zentriert|center|links|rechts|hochkant(?:=[\d.]+)?)\b', '', ins)
    ins = '|'.join(x.strip() for x in ins.split('|') if re.search(r'[A-Za-zÀ-ž0-9]', x))
    if re.search(r'[A-Za-zÀ-ž]{2}', ins): o['i'] = ins
    if r.get('a'): o['a'] = r['a']
    c, sub = city(r['wp'])
    if c: o['c'] = c
    if sub: o['sub'] = sub
    if r.get('b') and 1840 <= int(r['b']) <= 1945: o['b'] = r['b']
    if r.get('laid') and re.fullmatch(r'(199\d|20[0-2]\d)-\d\d-\d\d', r['laid']) and r['laid'] <= time.strftime('%Y-%m-%d'): o['laid'] = r['laid']
    if r.get('img') and re.search(r'\.(jpe?g|png|tiff?|webp|gif|svg)$', r['img'], re.I): o['img'] = r['img']
    o['wp'] = r['wp']
    o['lb'] = permalink(r['wp'], pg['revid'])
    if r.get('geo'): o['geo'] = r['geo']
    o['cc'] = r['cc']; o['lic'] = 'CC-BY-SA-4.0+ODbL-1.0' if isgeo else 'CC-BY-SA-4.0'
    recs.append(o)
def write(recs, fname, geo):
    bycc = collections.Counter(o['cc'] for o in recs); bylang = collections.Counter(o['wp'].split(':')[0] for o in recs)
    attr = ['Wikipedia contributors, artículos «Liste der Stolpersteine …» y equivalentes (de, nl, cs, it, en), CC BY-SA 4.0; cada placa enlaza su artículo (campo wp) y la versión usada (campo lb, oldid); autores: historial del artículo']
    if geo: attr.append('Posición geocodificada por dirección con Nominatim: © OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright)')
    meta = {'generated': time.strftime('%Y-%m-%dT%H:%M:%S+01:00'), 'count': len(recs),
        'license': 'CC BY-SA 4.0 + ODbL 1.0 (se aplican las dos)' if geo else 'Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)',
        'license_url': 'https://creativecommons.org/licenses/by-sa/4.0/', 'attribution': attr,
        'source_url': 'https://de.wikipedia.org/wiki/Liste_der_Listen_der_Stolpersteine', 'retrieved': time.strftime('%Y-%m-%d'),
        'countries': dict(sorted(bycc.items())), 'by_wikipedia': dict(sorted(bylang.items())),
        'articles_used': len({o['wp'] for o in recs}),
        'note': 'Placas añadidas en v47 (local, sin publicar). ' + ('Filas de las listas SIN coordenadas propias; la posición sale de geocodificar dirección + ciudad con Nominatim (≤1 consulta/s, solo aciertos a nivel de casa, sin atípicos por artículo; campo geo). Familia propia cc-by-sa-odbl: nunca mezclada con cc-by-sa (coordenadas del artículo), ODbL ni CC0. ' if geo else 'Solo filas de tabla con coordenadas propias del artículo. Familia propia cc-by-sa, nunca mezclada con ODbL ni CC0. ') + 'Nombre, dirección, inscripción, año de nacimiento (JG/GEB de la inscripción), fecha de colocación y foto de Commons tal como aparecen; no se copian biografías. Deduplicadas contra las 75.476 placas anteriores por foto de Commons, nombre + 30 m, nombre completo a ≤300 m, nombre + dirección y nombre + calle, y entre artículos/idiomas.',
        'method': 'API MediaWiki (action=query&prop=revisions, wikitext), parse de tablas/plantillas (PersonZelle, Coordinate, Stolpersteinliste Tabellenzeile, SortNaam, Pietre d\'inciampo) con mwparserfromhell; _v47/fetch_wp.py, parse_wp.py, match_wp.py, build_wp.py' + ('; geocode.py, apply_geocode.py.' if geo else '.')}
    json.dump({'meta': meta, 'stones': recs}, open(ROOT + '/data/' + fname, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(fname, len(recs), dict(bycc.most_common()), dict(bylang))
write([o for o in recs if o['src'] == 'wp47'], 'wp47-added-20261206.json', False)
write([o for o in recs if o['src'] == 'wpgeo47'], 'wpgeo47-added-20261206.json', True)
print('omitidas', dict(skipped))
