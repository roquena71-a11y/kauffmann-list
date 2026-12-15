#!/usr/bin/env python3
"""v48: ítems Wikidata Stolperstein (P31 Q26703203) SIN coordenadas propias: dirección (P6375), localidad (P131), país, inscripción.
Salida: wd-sin-coord.json  {Q: {lab, addr, loc, c, inst}}"""
import json, time, urllib.request, urllib.parse, os
D = os.path.dirname(os.path.abspath(__file__))
UA = 'KauffmannList-local-build/0.2 (info@kauffmannlist.com)'
Q = '''SELECT ?i ?lab ?addr ?locl ?c ?inst WHERE { ?i wdt:P31 wd:Q26703203 . FILTER NOT EXISTS {?i wdt:P625 ?x}
 OPTIONAL{?i wdt:P6375 ?addr} OPTIONAL{?i wdt:P131 ?loc . ?loc rdfs:label ?locl FILTER(LANG(?locl) IN ("de","mul","en"))}
 OPTIONAL{?i wdt:P17 ?c} OPTIONAL{?i wdt:P1684 ?inst} OPTIONAL{?i rdfs:label ?lab FILTER(LANG(?lab) IN ("de","en","mul"))} }'''
for k in range(6):
    try:
        req = urllib.request.Request('https://query.wikidata.org/sparql', data=urllib.parse.urlencode({'query': Q, 'format': 'json'}).encode(), headers={'User-Agent': UA, 'Accept': 'application/sparql-results+json'})
        rows = json.load(urllib.request.urlopen(req, timeout=300))['results']['bindings']; break
    except Exception as e: print('retry', k, e); time.sleep(10 * (k + 1))
out = {}
for b in rows:
    q = b['i']['value'].rsplit('/', 1)[1]; o = out.setdefault(q, {})
    for k in ('lab', 'addr', 'locl', 'inst'):
        if k in b and not o.get(k): o[k] = b[k]['value']
    if 'c' in b: o['c'] = b['c']['value'].rsplit('/', 1)[1]
json.dump(out, open(D + '/wd-sin-coord.json', 'w'), ensure_ascii=False)
print(len(out), 'con dirección', sum(1 for o in out.values() if o.get('addr')))
