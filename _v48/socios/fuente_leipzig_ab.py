#!/usr/bin/env python3
"""Fuente con permiso: Archiv Bürgerbewegung Leipzig e.V. / AG Stolpersteine Leipzig (Achim Beier, 2026-12-11, Gmail 1a26597230b7ce1f).
Su web (stolpersteine-leipzig.de, sección «Biografien und Orte») remite a su base en el Stolpersteine Guide (initiative 78,
«AG Stolpersteine Leipzig»). Se leen SOLO las piedras con place.source == 'guide' (las que cargó la AG; las 'wikidata' no):
  /api3/municipalities/de-14713000/stones?page=N  (nombre + posición del lugar)
  /de/biografie/<placeId>/x  (primera línea de la ficha = dirección del lugar)
Caché en _v48/socios/raw/ (le-stones-*.json, le-bio/<pid>.html); ≤1 petición/s; sin --fetch usa solo la caché."""
import json, os, re, sys, glob, html, time, urllib.request, collections
D = os.path.dirname(os.path.abspath(__file__)); RAW = D + '/raw'; os.makedirs(RAW + '/le-bio', exist_ok=True)
UA = 'ListaKauffmann/1.0 (personal non-commercial memorial map; info@kauffmannlist.com)'
FETCH = '--fetch' in sys.argv
def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return open(path, encoding='utf-8').read()
    if not FETCH: return None
    time.sleep(1.1)
    try: s = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60).read().decode('utf-8', 'replace')
    except Exception as e: print('fallo', url, e); return None
    open(path, 'w', encoding='utf-8').write(s); return s
ADDR = re.compile(r'^[A-ZÄÖÜ][^<,]{2,60}?\s\d+\s?[a-zA-Z]?(?:\s?[-/]\s?\d+\s?[a-zA-Z]?)?$')
def place_addr(pid):
    s = get('https://stolpersteine-guide.de/de/biografie/%s/x' % pid, RAW + '/le-bio/%s.html' % pid)
    if not s: return None, None
    m = re.search(r'bio__text[^>]*>\s*<div[^>]*>\s*<p>(.*?)</p>', s, re.S)
    if not m: return None, None
    first = html.unescape(re.split(r'<br\s*/?>', m.group(1))[0]).strip()
    first = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', first))
    a = limpia(first)
    return (a if a and ADDR.match(a) else None), first
NO_CASA = re.compile(r'(?i)\b(zwischen|neben|zugang|durchgang|auffahrt|gegen(?:ü|ue)ber|hinter|einm(?:ü|ue)ndung|parkplatz|haltestelle)\b')
def limpia(first):
    '''Primera línea de la ficha -> «Calle Nº» de la casa ACTUAL donde está la piedra, o None (va a sin colocar).
    «Familie X – Dieskaustr. 8» -> «Dieskaustr. 8»; «Straße des 18. Oktober Nr. 17» -> «Straße des 18. Oktober 17»;
    «Humboldtstr. 29 (Sparkasse)» / «Humboldtstr. 27 (ehem. Nr. 29)» -> sin el paréntesis; «Agnesstr. 2 / Ecke X» -> «Agnesstr. 2».
    None si empieza por «ehem./eh.» (la casa ya no existe) o si dice que NO está en la casa (zwischen, neben, gegenüber…).'''
    s = re.sub(r'\s+', ' ', first or '').strip()
    if not s: return None
    if NO_CASA.search(s): return None
    parts = [x.strip() for x in re.split(r'\s[–—-]\s', s)]          # «Familie X – Calle 8», «Dr. Y - Calle 8»: la parte con número
    s = next((x for x in parts if re.match(r'^[A-ZÄÖÜ][^\d]*\s\d', x)), parts[-1])
    if re.match(r'(?i)^(ehem|eh)\.', s) or NO_CASA.search(s): return None
    s = re.sub(r'\s*\(.*$', '', s)
    s = re.split(r'\s*/\s*(?=[A-ZÄÖÜa-zäöü])', s)[0]
    s = re.sub(r'\bNr\.\s*', '', s)
    s = re.sub(r'\s+', ' ', s).strip(' ,-')
    return s or None
def main():
    pages = sorted(glob.glob(RAW + '/le-stones-*.json'), key=lambda p: int(re.search(r'(\d+)\.json$', p).group(1)))
    it = [x for f in pages for x in json.load(open(f, encoding='utf-8'))['items']]
    rows = []; st = collections.Counter(); raw_first = {}
    for x in sorted(it, key=lambda x: (len(str(x['stone']['id'])), str(x['stone']['id']))):
        pl = x['place']
        if pl.get('source') != 'guide': st['wikidata_no_es_de_la_AG'] += 1; continue
        a, first = place_addr(pl['id']); raw_first[pl['id']] = first
        n = (x['stone'].get('name') or '').strip()
        rows.append({k: v for k, v in dict(id='abl-%s' % x['stone']['id'], n=n, a=('%s, Leipzig' % a) if a else None, c='Leipzig', cc='DE',
                    sla=pl['position']['lat'], slo=pl['position']['lng'], lugar=pl['id'], lugar_titulo=pl.get('title'),
                    lb='https://stolpersteine-guide.de/de/biografie/%s/x' % pl['id'], i=x['stone'].get('inscription'),
                    src='leipzig_ab').items() if v not in (None, '')})
        st['con_direccion' if a else 'sin_direccion'] += 1
    json.dump(rows, open(D + '/leipzig_ab-candidatos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(rows), 'piedras de la AG;', dict(st))
if __name__ == '__main__': main()
