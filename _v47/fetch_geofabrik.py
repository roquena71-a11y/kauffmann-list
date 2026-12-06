# v47: extractos Geofabrik (ODbL) país a país -> filtra Stolpersteine -> osm/<CC>.json (mismo formato que Overpass). Borra el .pbf al terminar.
import os, sys, json, time, subprocess, urllib.request, osmium
D = os.path.dirname(os.path.abspath(__file__)); os.makedirs(D + '/osm', exist_ok=True); os.makedirs(D + '/pbf', exist_ok=True)
UA = 'KauffmannList-local-build/0.1 (info@kauffmannlist.com)'
C = {'DE':'germany','AT':'austria','CH':'switzerland','NL':'netherlands','BE':'belgium','LU':'luxembourg','FR':'france','IT':'italy','ES':'spain','PT':'portugal','DK':'denmark','NO':'norway','SE':'sweden','FI':'finland','IS':'iceland','IE':'ireland-and-northern-ireland','GB':'great-britain','PL':'poland','CZ':'czech-republic','SK':'slovakia','HU':'hungary','SI':'slovenia','HR':'croatia','BA':'bosnia-herzegovina','RS':'serbia','ME':'montenegro','MK':'macedonia','AL':'albania','GR':'greece','BG':'bulgaria','RO':'romania','MD':'moldova','UA':'ukraine','BY':'belarus','LT':'lithuania','LV':'latvia','EE':'estonia','LI':'liechtenstein','MC':'monaco','AD':'andorra','MT':'malta','CY':'cyprus','XK':'kosovo','RU':'russia','TR':'turkey'}
order = sys.argv[1].split(',') if len(sys.argv) > 1 else list(C)
for cc in order:
    out = f'{D}/osm/{cc}.json'
    if os.path.exists(out): continue
    url = f'https://download.geofabrik.de/europe/{C[cc]}-latest.osm.pbf'
    pbf = f'{D}/pbf/{cc}.osm.pbf'
    t = time.time()
    for _ in range(4):
        h = subprocess.run(['curl', '-sI', '-A', UA, url], capture_output=True, text=True).stdout
        loc = [l.split(':', 1)[1].strip() for l in h.splitlines() if l.lower().startswith('location:')]
        if not loc: break
        url = loc[0].replace('http://', 'https://')
    r = subprocess.run(['curl', '-sL', '--fail', '-A', UA, '-o', pbf, '--retry', '3', url])
    if r.returncode: print(cc, 'descarga falló', r.returncode, flush=True); continue
    els = []; skipped = 0
    fp = osmium.FileProcessor(pbf).with_filter(osmium.filter.TagFilter(('memorial', 'stolperstein'), ('memorial:type', 'stolperstein')))
    for o in fp:
        tags = {t_.k: t_.v for t_ in o.tags}
        if o.is_node():
            els.append({'type': 'node', 'id': o.id, 'lat': o.location.lat, 'lon': o.location.lon, 'tags': tags})
        else: skipped += 1
    json.dump({'_meta': {'cc': cc, 'src': url, 'fetched': time.strftime('%Y-%m-%d'), 'skipped_nonnode': skipped, 'pbf_bytes': os.path.getsize(pbf)}, 'elements': els}, open(out, 'w'), ensure_ascii=False)
    os.remove(pbf)
    print(cc, len(els), 'nodos', skipped, 'no-nodo', round(time.time() - t), 's', flush=True)
    time.sleep(5)
