#!/usr/bin/env python3
"""v48: nodos Stolperstein de OSM (ODbL) por país vía Overpass (instancia pública que responda; overpass-api.de estaba caída el 2026-12-10).
Mismo formato que fetch_geofabrik.py: osm/<CC>.json. Reanudable (salta países ya hechos). Pausa entre consultas."""
import os, sys, json, time, urllib.request, urllib.parse
D = os.path.dirname(os.path.abspath(__file__)); os.makedirs(D + '/osm', exist_ok=True)
UA = 'KauffmannList-local-build/0.2 (info@kauffmannlist.com)'
EPS = ['https://maps.mail.ru/osm/tools/overpass/api/interpreter', 'https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
CCS = 'IT,CZ,RS,BA,HR,MD,AT,BE,LU,CH,SK,HU,SI,PL,DK,NO,SE,FI,ES,PT,FR,GB,IE,IS,ME,MK,AL,GR,BG,RO,LT,LV,EE,LI,MC,AD,MT,CY,XK,UA,BY,DE,TR,RU,SM,VA'.split(',')
def q(cc):
    return f'[out:json][timeout:600];area["ISO3166-1"="{cc}"][admin_level=2]->.a;(node(area.a)["memorial"="stolperstein"];node(area.a)["memorial:type"="stolperstein"];);out body;'
for cc in (sys.argv[1].split(',') if len(sys.argv) > 1 else CCS):
    out = f'{D}/osm/{cc}.json'
    if os.path.exists(out): continue
    for att in range(8):
        ep = EPS[att % len(EPS)]
        try:
            req = urllib.request.Request(ep, data=urllib.parse.urlencode({'data': q(cc)}).encode(), headers={'User-Agent': UA})
            j = json.load(urllib.request.urlopen(req, timeout=700))
            if j.get('remark') and 'error' in j['remark'].lower(): raise Exception(j['remark'][:200])
            break
        except Exception as e: print(cc, ep, 'ERR', str(e)[:150], flush=True); time.sleep(15); j = None
    if j is None: print(cc, 'FALLÓ', flush=True); continue
    els = [e for e in j['elements'] if e['type'] == 'node']
    json.dump({'_meta': {'cc': cc, 'src': ep, 'fetched': time.strftime('%Y-%m-%d'), 'osm_base': j.get('osm3s', {}).get('timestamp_osm_base')}, 'elements': els}, open(out, 'w'), ensure_ascii=False)
    print(cc, len(els), 'nodos', ep, flush=True); time.sleep(3)
print('TERMINADO', flush=True)
