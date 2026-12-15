# v47: P18 (imagen) de las personas de Wikidata enlazadas en las placas (campo p). Solo lectura de WDQS + API de Commons.
import json, os, re, sys, time, urllib.request, urllib.parse
UA = 'KauffmannList-local-build/0.1 (info@kauffmannlist.com)'
T = '/workspace/kl-v47-mejoras/data/v38/tiles'
rows = {}
for f in sorted(os.listdir(T)):
    for r in json.load(open(os.path.join(T, f)))['stones']:
        rows.setdefault(r['id'], r)
qs = sorted({r['p'] for r in rows.values() if r.get('p') and re.match(r'^Q\d+$', r['p'])})
print('persons', len(qs), flush=True)
def get(url, data=None):
    for k in range(5):
        try:
            req = urllib.request.Request(url, data=data, headers={'User-Agent': UA, 'Accept': 'application/sparql-results+json'})
            return json.load(urllib.request.urlopen(req, timeout=120))
        except Exception as e:
            print('retry', k, e, flush=True); time.sleep(5 * (k + 1))
    raise SystemExit('fail ' + url[:100])
out = {}
B = 300
for i in range(0, len(qs), B):
    vals = ' '.join('wd:' + q for q in qs[i:i + B])
    q = 'SELECT ?p ?img ?lab WHERE { VALUES ?p {%s} ?p wdt:P18 ?img . OPTIONAL { ?p rdfs:label ?lab FILTER(LANG(?lab) IN ("de","mul","en")) } }' % vals
    j = get('https://query.wikidata.org/sparql', urllib.parse.urlencode({'query': q, 'format': 'json'}).encode())
    for b in j['results']['bindings']:
        p = b['p']['value'].rsplit('/', 1)[1]
        fn = urllib.parse.unquote(b['img']['value'].rsplit('/', 1)[1]).replace('_', ' ')
        o = out.setdefault(p, {'imgs': [], 'labels': []})
        if fn not in o['imgs']: o['imgs'].append(fn)
        if 'lab' in b and b['lab']['value'] not in o['labels']: o['labels'].append(b['lab']['value'])
    print(i, len(out), flush=True); time.sleep(1)
json.dump(out, open('p18-raw.json', 'w'), ensure_ascii=False)
# metadatos de licencia de Commons
files = sorted({f for o in out.values() for f in o['imgs']})
meta = {}
for i in range(0, len(files), 50):
    t = '|'.join('File:' + f for f in files[i:i + 50])
    u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'prop': 'imageinfo', 'iiprop': 'extmetadata|size|mime', 'titles': t, 'format': 'json', 'formatversion': '2'})
    j = get(u)
    norm = {n['to']: n['from'] for n in j['query'].get('normalized', [])}
    for pg in j['query']['pages']:
        title = pg['title']; src = norm.get(title, title)
        ii = (pg.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata', {})
        g = lambda k: re.sub(r'<[^>]+>', '', (em.get(k) or {}).get('value', '')).strip()
        meta[src[5:].replace('_', ' ')] = {'missing': 'missing' in pg, 'artist': g('Artist'), 'lic': g('LicenseShortName'), 'licurl': g('LicenseUrl'), 'desc': g('ImageDescription')[:300], 'cats': g('Categories')[:600], 'w': ii.get('width'), 'h': ii.get('height'), 'mime': ii.get('mime')}
    print('meta', i, len(files), flush=True); time.sleep(0.5)
json.dump(meta, open('p18-meta.json', 'w'), ensure_ascii=False)
print('done', len(out), len(meta))
