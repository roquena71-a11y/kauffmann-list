import json, urllib.request, urllib.parse, time, sys
UA = 'KauffmannList-local-build/0.1 (info@kauffmannlist.com)'
EP = ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter']
bbox = sys.argv[1]; out = sys.argv[2]
q = '[out:json][timeout:120];(node["memorial"="stolperstein"](%s);node["memorial:type"="stolperstein"](%s););out tags center;' % (bbox, bbox)
for k in range(9):
    ep = EP[k % 3]
    try:
        raw = urllib.request.urlopen(urllib.request.Request(ep, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': UA}), timeout=200).read()
        j = json.loads(raw); print(ep, len(j['elements'])); json.dump(j, open(out, 'w')); break
    except Exception as e: print(k, ep, str(e)[:100], flush=True); time.sleep(20)
