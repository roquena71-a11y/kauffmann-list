#!/usr/bin/env python3
"""v48: deduplicación central de TODOS los candidatos nuevos (todas las fuentes libres) contra el mapa actual y entre sí.
Regla única: dupes.Index.find (id/QID/alias wdx, misma dirección+nombre, nombre a ≤30 m, mismo nombre/fonético ≤300 m,
nombre contenido ≤300 m, errata ≤80 m) + ids vistos/excluidos/retirados (ya_vistos).
Orden de prioridad (la primera fuente gana): OSM > Wikidata con coordenadas > datos abiertos municipales > Wikipedia con coordenadas
> Wikipedia geocodificada (BAG/Nominatim) > Wikidata geocodificada.
Salidas: nuevos48/<fuente>.json (aceptados) y nuevos48/rechazados.csv (motivo de cada rechazo)."""
import json, os, sys, re, csv, collections, glob
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import dupes, ya_vistos
OUT = D + '/nuevos48'; os.makedirs(OUT, exist_ok=True)
def lj(f, default=None):
    p = D + '/' + f
    return json.load(open(p)) if os.path.exists(p) else default
def limpia(n):
    n = re.sub(r'\s+', ' ', (n or '').strip()); t = n.split()
    if len(t) >= 4 and len(t) % 2 == 0:
        h = len(t) // 2
        if t[:h] == t[h:]: n = ' '.join(t[:h])
        elif all(t[2 * i] == t[2 * i + 1] for i in range(h)): n = ' '.join(t[::2])
    return n
def lines(t): return '|'.join(x.strip() for x in re.split(r'[\r\n|]+', t) if x.strip())
def date(v):
    v = (v or '').strip(); return v if re.fullmatch(r'\d{4}(-\d{2}(-\d{2})?)?', v) else None
def osm_rec(x):
    el, cc = x['el'], x['cc']; t = el['tags']
    n = t.get('memorial:name') or t.get('name') or t.get('person:name') or ''
    n = re.sub(r'^(stolperstein|stolpersteine|pietra d.inciampo|struikelsteen|pierre d.achoppement|stolpersten|pedra de tropeço|piedra de tropiezo)\s*(für|fur|for|voor|pour|per|til|för|de|do|dla)?[: ]+', '', n.strip(), flags=re.I)
    r = {'id': 'n%d' % el['id'], 'la': el['lat'], 'lo': el['lon'], 'src': 'osm47', 'n': limpia(n)}
    insc = lines(t.get('inscription') or t.get('memorial:text') or '')
    if insc: r['i'] = insc
    street = ' '.join(v for v in (t.get('addr:street'), t.get('addr:housenumber')) if v); city = (t.get('addr:city') or t.get('addr:place') or '').strip()
    if street: r['a'] = street + ((', ' + city) if city else '')
    elif t.get('memorial:addr'): r['a'] = t['memorial:addr'].strip()
    if city: r['c'] = city
    for k, keys in (('b', ('person:date_of_birth', 'birth')), ('d', ('person:date_of_death', 'death'))):
        v = next((date(t.get(z)) for z in keys if date(t.get(z))), None)
        if v: r[k] = v
    if date(t.get('start_date')): r['laid'] = date(t['start_date'])
    q = t.get('subject:wikidata')
    if q and re.fullmatch(r'Q\d+', q): r['wd'] = q
    r['cc'] = cc; r['lic'] = 'ODbL-1.0'; return r
def wd_rec(x):
    r = {'id': x['q'], 'la': x['la'], 'lo': x['lo'], 'src': 'wd47', 'wd': x['q'], 'n': limpia(x['n'])}
    if x.get('i'): r['i'] = x['i']
    r['cc'] = x['cc']; r['lic'] = 'CC0-1.0'; return r
def wdgeo():
    rows = lj('wd-geo-input.json', []); C = {}
    for f in ('cache/nominatim.jsonl', 'cache/pdok.jsonl'):
        if os.path.exists(D + '/' + f):
            for l in open(D + '/' + f):
                try: g = json.loads(l); C[g['q']] = g
                except Exception: pass
    from geoq import query
    HOUSE = {'house', 'building', 'apartments', 'residential', 'detached', 'terrace', 'semidetached_house', 'yes', 'commercial', 'retail', 'public', 'church', 'school', 'synagogue', 'hospital', 'office', 'shop', 'civic', 'industrial', 'dormitory', 'house_number', 'townhall', 'university', 'museum', 'hotel', 'cathedral', 'chapel', 'kindergarten'}
    out = []
    for x in rows:
        g = C.get(query(x))
        if not g or 'la' not in g: continue
        house = g.get('hn') or (g.get('typ') in HOUSE and g.get('cat') in ('building', 'place', 'amenity', 'historic'))
        if not house: continue
        name = re.sub(r'^(Stolperstein|Stolpersteine|Struikelsteen)\s*(für|voor)?\s*', '', x.get('lab') or '').strip()
        if not name: continue
        if x.get('inst') and len(dupes.tokens(name) & dupes.tokens(x['inst'])) / max(1, len(dupes.tokens(name))) < 0.5: continue
        r = {'id': x['q'], 'la': round(g['la'], 7), 'lo': round(g['lo'], 7), 'src': 'wd47', 'wd': x['q'], 'n': limpia(name), 'a': x['a']}
        if x.get('inst'): r['i'] = x['inst']
        r['cc'] = (g.get('cc') or x['rcc']).upper(); r['geo'] = 'pdok-bag' if g.get('cat') == 'bag' else 'nominatim-address'; r['lic'] = 'CC0-1.0'
        out.append(r)
    return out
def osmrec():
    """Nodos OSM con nombre que v20 dejó fuera solo por «sin dirección ni inscripción» y que traen otra prueba en el propio nodo:
    fechas de nacimiento/muerte de la persona (muerte 1933-1946), foto en Commons, ítem Wikidata de la persona o artículo de Wikipedia."""
    import glob
    ex = {e['id']: e['reason'] for e in json.load(open(D + '/../data/v20-added-20261120.json'))['excluded']}
    out = []
    for f in sorted(glob.glob(D + '/osm/*.json')):
        j = json.load(open(f)); cc = j['_meta']['cc']
        for el in j['elements']:
            i = 'n%d' % el['id']
            if not ex.get(i, '').startswith('sin dirección ni inscripción'): continue
            t = el['tags']; n = (t.get('name') or '').strip()
            if not n or re.search(r'\d', n) or dupes.multi(n) or len(dupes.namekey(n).split()) < 2: continue
            if re.search(r'(?i)pomník|památník|memorial|gedenk|denkmal|herdenking|monument|tafel|plaque', n): continue
            dd = re.match(r'(19[34]\d)', t.get('person:date_of_death') or '')
            ev = [k for k in ('wikimedia_commons', 'image', 'subject:wikidata', 'wikipedia', 'inscription:1') if t.get(k)]
            if dd and 1933 <= int(dd.group(1)) <= 1946: ev.append('person:date_of_death')
            if not ev: continue
            r = osm_rec({'el': el, 'cc': cc})
            img = t.get('wikimedia_commons') or ''
            if img.startswith('File:') and re.search(r'\.(jpe?g|png|tiff?|webp)$', img, re.I): r['img'] = img[5:]
            if not r.get('i') and t.get('inscription:1'): r['i'] = '|'.join(t[k] for k in sorted(t) if k.startswith('inscription:'))
            out.append(r)
    return out
def wp_rows(f):
    rows = lj(f, [])
    for r in rows: r['n'] = limpia(r['n'])
    return rows
SRCS = [('osm', [osm_rec(x) for x in lj('osm-nuevos.json', [])]),
        ('osmrec', osmrec()),
        ('wd', [wd_rec(x) for x in lj('wd-nuevos.json', []) if x['cc'] != 'XX']),
        ('opendata', [dict(x, n=limpia(x['n'])) for x in lj('opendata-nuevos.json', [])]),
        ('wp', wp_rows('wp-nuevos.json')),
        ('wpgeo', wp_rows('wp-geo-nuevos.json')),
        ('wpcorr', wp_rows('wp-corr-nuevos.json')),
        ('wdgeo', wdgeo())]
if __name__ == '__main__':
    items, ids, wds, excl, ret = ya_vistos.cargar()
    IX = dupes.Index(items)
    # placas RETIRADAS en la limpieza (duplicados/grupos/no-persona): un candidato que coincide con una de ellas no vuelve a entrar
    _R = []
    for _f in glob.glob(D + '/limpieza/retiradas-*.json'):
        for _x in json.load(open(_f)):
            _r = _x.get('registro') or {}
            if 'la' in _r and _r.get('n'): _R.append(_r)
    RIX = dupes.Index(_R)
    NOPER = re.compile(r'(?i)^(die|der|das|the|het|les|la|le|il|gli|familie|family|famille|rodina|ehepaar|geschwister)\b')
    st = collections.Counter(); rej = []; acc = {}
    for name, cands in SRCS:
        acc[name] = []
        for c in cands:
            cid = c.get('id') or ''
            why = None
            if cid and (cid in excl) and name != 'osmrec': why = 'excluido_antes_por_calidad'
            elif cid and (cid in ret or c.get('wd') in ret): why = 'retirado_en_limpieza'
            elif not (c.get('n') or '').strip(): why = 'sin_nombre'
            elif NOPER.match((c.get('n') or '').strip()): why = 'no_persona_o_grupo'
            else: why = IX.find(c) or (('coincide_con_retirada:' + RIX.find(c)) if RIX.find(c) else None)
            if why: st[name, why] += 1; rej.append((name, cid, c.get('cc'), c.get('n'), c.get('a'), why)); continue
            c.setdefault('id', None); IX.add(dict(c, id=c['id'] or 'tmp-%s-%d' % (name, len(acc[name]))))
            acc[name].append(c); st[name, 'NUEVO'] += 1
        json.dump(acc[name], open(OUT + '/%s.json' % name, 'w'), ensure_ascii=False)
    with open(OUT + '/rechazados.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['fuente', 'id', 'pais', 'nombre', 'direccion', 'motivo']); w.writerows(rej)
    t = collections.defaultdict(dict)
    for (s, k), v in st.items(): t[s][k] = v
    for s in t: print(s, dict(sorted(t[s].items(), key=lambda kv: -kv[1])))
    print('NUEVOS por país', dict(collections.Counter(c['cc'] for v in acc.values() for c in v).most_common()))
    json.dump({'stats': {s: t[s] for s in t}, 'por_pais': dict(collections.Counter(c['cc'] for v in acc.values() for c in v).most_common())}, open(OUT + '/stats.json', 'w'), indent=1, ensure_ascii=False)
