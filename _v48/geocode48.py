#!/usr/bin/env python3
"""v48: geocodifica filas sin coordenadas (dirección + ciudad).
- Países Bajos: PDOK Locatieserver (BAG, Kadaster; CC0 1.0), ≤4 consultas/s. Caché cache/pdok.jsonl
- Resto: Nominatim público (© OpenStreetMap, ODbL), ≤1 consulta/s, User-Agent propio. Caché cache/nominatim.jsonl
Reanudable (salta consultas ya cacheadas). Uso: python3 geocode48.py <filas.json> [...]   Progreso: geocode48-progress.txt"""
import json, os, sys, time, re, urllib.request, urllib.parse, urllib.error, datetime
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from geoq import query, place
UA = 'KauffmannList-local-build/0.2 (info@kauffmannlist.com; Stolpersteine research, 1 req/s)'
os.makedirs(D + '/cache', exist_ok=True)
NL_HINT = re.compile(r'^nl:(?!.*(?:Vlaanderen|Wallonië|Brussel|België|Antwerpen|Gent|Luik|Leuven|Belgi))')
def is_nl(r): return bool(NL_HINT.match(r['wp'])) or r.get('rcc') == 'NL'
def load(cf):
    c = {}
    if os.path.exists(cf):
        for l in open(cf):
            try: x = json.loads(l); c[x['q']] = x
            except Exception: pass
    return c
def get(url, timeout=60):
    for att in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=timeout))
        except urllib.error.HTTPError as e:
            w = 60 * (att + 1) if e.code in (429, 503, 504) else 10; print(datetime.datetime.now(), 'HTTP', e.code, 'espero', w, flush=True); time.sleep(w)
        except Exception as e: print(datetime.datetime.now(), 'ERR', e, flush=True); time.sleep(10 * (att + 1))
    return None
def pdok(q):
    q2 = re.sub(r'(\d+)\s*[-‑]?\s*(?:I{1,3}|IV|hs|huis|bg|boven|sous|zw|rood|bis)\b\.?', r'\1', q)
    u = 'https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?' + urllib.parse.urlencode({'q': q2, 'fq': 'type:adres', 'rows': 1, 'fl': 'weergavenaam,centroide_ll,score,woonplaatsnaam,gemeentenaam,huisnummer,straatnaam'})
    d = get(u)
    if d is None: return None
    docs = d.get('response', {}).get('docs', [])
    rec = {'q': q}
    if docs:
        h = docs[0]; m = re.match(r'POINT\(([-\d.]+) ([-\d.]+)\)', h['centroide_ll'])
        rec.update(la=float(m[2]), lo=float(m[1]), hn=str(h.get('huisnummer') or ''), dn=h.get('weergavenaam'), wpl=h.get('woonplaatsnaam'), gem=h.get('gemeentenaam'), str=h.get('straatnaam'), score=h.get('score'), cc='nl', typ='adres', cat='bag')
    return rec
def nomi(q):
    u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'jsonv2', 'limit': 1, 'addressdetails': 1})
    res = get(u)
    if res is None: return None
    rec = {'q': q}
    if res:
        h = res[0]; a = h.get('address') or {}
        rec.update(la=float(h['lat']), lo=float(h['lon']), cat=h.get('category'), typ=h.get('type'), at=h.get('addresstype'), imp=h.get('importance'), osm=h.get('osm_type', '')[:1] + str(h.get('osm_id')), cc=a.get('country_code'), hn=a.get('house_number'), dn=h.get('display_name'))
    return rec
def main(files):
    rows = []
    for f in files: rows += json.load(open(f))
    NL, OT = [], []; seen = set()
    for r in rows:
        q = query(r)
        if not q or q in seen: continue
        seen.add(q); (NL if is_nl(r) else OT).append(q)
    for name, qs, fn, gap in (('pdok', NL, pdok, 0.25), ('nominatim', OT, nomi, 1.1)):
        if os.environ.get('ONLY') and os.environ['ONLY'] != name: continue
        cf = D + '/cache/%s.jsonl' % name; C = load(cf); todo = [q for q in qs if q not in C]
        print(name, 'consultas', len(qs), 'pendientes', len(todo), flush=True)
        out = open(cf, 'a'); t0 = time.time()
        for k, q in enumerate(todo):
            t1 = time.time(); rec = fn(q)
            if rec is not None: out.write(json.dumps(rec, ensure_ascii=False) + '\n'); out.flush()
            if k % 25 == 0:
                rate = (k + 1) / max(1, time.time() - t0); fin = datetime.datetime.now() + datetime.timedelta(seconds=(len(todo) - k) / rate)
                open(D + '/geocode48-progress-%s.txt' % os.environ.get('ONLY', 'all'), 'w').write(f'{name} {k}/{len(todo)} pid={os.getpid()} fin_estimado={fin:%Y-%m-%d %H:%M} (Berlín)\n')
            time.sleep(max(0, gap - (time.time() - t1)))
    open(D + '/geocode48-progress-%s.txt' % os.environ.get('ONLY', 'all'), 'w').write('TERMINADO %s\n' % datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))
if __name__ == '__main__': main(sys.argv[1:])
