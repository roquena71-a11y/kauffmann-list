# v47: todas las Stolpersteine de OSM en Europa (Overpass, ODbL). Una consulta por país, pausa entre consultas, caché por país,
# reintentos con espera doble. Etiquetas: memorial=stolperstein, memorial:type=stolperstein (y historic=memorial con ellas).
import json, os, sys, time, urllib.request, urllib.parse
UA = 'KauffmannList-local-build/0.1 (info@kauffmannlist.com)'
EP = ['https://overpass-api.de/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter', 'https://overpass.private.coffee/api/interpreter']
OUT = '' + __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/osm/'
CC = 'DE AT CH NL BE LU FR IT ES PT DK NO SE FI IS IE GB PL CZ SK HU SI HR BA RS ME MK AL GR BG RO MD UA BY LT LV EE RU LI MC SM AD MT CY XK TR'.split()
CC = [c for c in CC if c != 'DE']
CC = ['DE-HH','DE-BE','DE-HB','DE-SL','DE-MV','DE-BB','DE-SN','DE-ST','DE-TH','DE-SH','DE-RP','DE-HE','DE-NI','DE-BW','DE-BY','DE-NW'] + CC
if len(sys.argv) > 1: CC = sys.argv[1].split(',')
Q = '''[out:json][timeout:600][maxsize:1073741824];
area["%s"="%s"]->.a;
(nwr["memorial"="stolperstein"](area.a);nwr["memorial:type"="stolperstein"](area.a);nwr["historic"="memorial"]["memorial"="stolperstein"](area.a););
out center tags;'''

def post(ep, q):
    req = urllib.request.Request(ep, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': UA})
    return urllib.request.urlopen(req, timeout=900).read()
for cc in CC:
    path = OUT + cc + '.json'
    if os.path.exists(path): continue
    ok = False; wait = 20
    for att in range(8):
        ep = EP[att % len(EP)]
        try:
            raw = post(ep, Q % (('ISO3166-2' if '-' in cc else 'ISO3166-1'), cc))
            j = json.loads(raw)
            if 'elements' not in j: raise ValueError(str(j.get('remark') or j)[:200])
            if j.get('remark'): print(cc, 'remark', j['remark'][:150], flush=True)
            j['_meta'] = {'cc': cc, 'endpoint': ep, 'fetched': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'osm_base': (j.get('osm3s') or {}).get('timestamp_osm_base')}
            json.dump(j, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
            print(cc, len(j['elements']), j['_meta']['osm_base'], ep.split('/')[2], flush=True); ok = True; break
        except Exception as e:
            print(cc, 'fail', att, ep.split('/')[2], str(e)[:120], flush=True); time.sleep(wait); wait = min(wait * 2, 240)
    time.sleep(15)   # cortesía: una consulta cada ~15 s como mínimo
    if not ok: print(cc, 'GIVE UP', flush=True)
