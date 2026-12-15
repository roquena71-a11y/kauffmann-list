# v47: ítems Wikidata (CC0) que son Stolpersteine (P31 Q26703203): todos los países, con coordenadas si las hay.
import json, time, urllib.request, urllib.parse
UA = 'KauffmannList-local-build/0.1 (info@kauffmannlist.com)'
def sparql(q):
    for k in range(6):
        try:
            req = urllib.request.Request('https://query.wikidata.org/sparql', data=urllib.parse.urlencode({'query': q, 'format': 'json'}).encode(), headers={'User-Agent': UA, 'Accept': 'application/sparql-results+json'})
            return json.load(urllib.request.urlopen(req, timeout=300))['results']['bindings']
        except Exception as e:
            print('retry', k, str(e)[:100], flush=True); time.sleep(10 * (k + 1))
    raise SystemExit('fail')
# 1) lista de ítems con país y coordenadas
Q1 = '''SELECT ?i ?c ?coord ?inst ?lab WHERE { ?i wdt:P31 wd:Q26703203 . OPTIONAL{?i wdt:P17 ?c} OPTIONAL{?i wdt:P625 ?coord} OPTIONAL{?i wdt:P1684 ?inst}
 OPTIONAL{?i rdfs:label ?lab FILTER(LANG(?lab) IN ("de","en","mul"))} } '''
rows = sparql(Q1)
out = {}
for b in rows:
    q = b['i']['value'].rsplit('/', 1)[1]
    o = out.setdefault(q, {'c': set(), 'coord': None, 'inst': None, 'lab': None})
    if 'c' in b: o['c'].add(b['c']['value'].rsplit('/', 1)[1])
    if 'coord' in b: o['coord'] = b['coord']['value']
    if 'inst' in b: o['inst'] = b['inst']['value']
    if 'lab' in b and not o['lab']: o['lab'] = b['lab']['value']
for o in out.values(): o['c'] = sorted(o['c'])
json.dump(out, open('' + __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/wd-stolpersteine.json', 'w'), ensure_ascii=False)
print('items', len(out), 'con coord', sum(1 for o in out.values() if o['coord']))
