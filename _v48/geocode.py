#!/usr/bin/env python3
# v47: geocodifica (Nominatim público, <=1 petición/s) las filas de wp-sin-coord.json por dirección + ciudad.
# Reanudable: cada resultado se añade a geocache.jsonl (una línea por consulta; se saltan las ya hechas). Progreso en geocode-progress.txt.
# Uso: nohup python3 _v47/geocode.py >> _v47/geocode.log 2>&1 &
import json, os, sys, time, urllib.request, urllib.parse, urllib.error, datetime
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from geoq import query
UA = 'KauffmannList-local-build/0.1 (info@kauffmannlist.com; Stolpersteine research, 1 req/s)'
rows = json.load(open(D + '/wp-sin-coord.json'))
qs = []; seen = set()
for r in rows:
    q = query(r)
    if q and q not in seen: seen.add(q); qs.append(q)
CF = D + '/geocache.jsonl'; done = set()
if os.path.exists(CF):
    for l in open(CF):
        try: done.add(json.loads(l)['q'])
        except Exception: pass
todo = [q for q in qs if q not in done]
total = len(qs); n0 = len(done & seen)
t0 = time.time(); last = 0
def progress(n, extra=''):
    el = time.time() - t0; rate = (n - n0) / el if el > 0 and n > n0 else 0
    rem = (total - n) / rate if rate else total - n
    fin = datetime.datetime.now() + datetime.timedelta(seconds=rem)
    open(D + '/geocode-progress.txt', 'w').write(f'{n}/{total} consultas ({100*n/total:.1f}%) pid={os.getpid()} actualizado={datetime.datetime.now():%Y-%m-%d %H:%M:%S} fin_estimado={fin:%Y-%m-%d %H:%M} (hora de Berlín) {extra}\n')
progress(len(done & seen), 'arrancando')
out = open(CF, 'a'); n = len(done & seen); fails = 0
for q in todo:
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'jsonv2', 'limit': 1, 'addressdetails': 1})
    res = None
    for att in range(6):
        t1 = time.time()
        try:
            res = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60)); break
        except urllib.error.HTTPError as e:
            wait = 60 * (att + 1) if e.code in (429, 503, 504) else 10
            print(datetime.datetime.now(), 'HTTP', e.code, q, 'espero', wait, flush=True); time.sleep(wait)
        except Exception as e:
            print(datetime.datetime.now(), 'ERR', e, q, flush=True); time.sleep(10 * (att + 1))
        time.sleep(1.1)
    if res is None:
        fails += 1; print('SIN RESPUESTA, no se cachea:', q, flush=True)
        if fails > 50: print('demasiados fallos, paro'); break
        continue
    fails = 0
    h = res[0] if res else None
    rec = {'q': q}
    if h:
        rec.update(la=float(h['lat']), lo=float(h['lon']), cat=h.get('category'), typ=h.get('type'), at=h.get('addresstype'), imp=h.get('importance'), osm=h.get('osm_type', '')[:1] + str(h.get('osm_id')), cc=(h.get('address') or {}).get('country_code'), hn=(h.get('address') or {}).get('house_number'), dn=h.get('display_name'))
    out.write(json.dumps(rec, ensure_ascii=False) + '\n'); out.flush()
    n += 1
    if n % 20 == 0: progress(n)
    el = time.time() - t1
    time.sleep(max(0, 1.1 - el))
progress(n, 'TERMINADO' if n >= total else 'PARADO')
print(datetime.datetime.now(), 'fin', n, total, flush=True)
