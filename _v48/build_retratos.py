# v47 paso 5: retratos (P18 de Wikidata) de las personas enlazadas (campo p). Solo con licencia libre y si no es foto de la placa/monumento.
import json, re, os, unicodedata
raw = json.load(open('p18-raw.json')); meta = json.load(open('p18-meta.json'))
T = '/workspace/kl-v47-mejoras/data/v38/tiles'
names = {}
for f in os.listdir(T):
    for r in json.load(open(os.path.join(T, f)))['stones']:
        if r.get('p'): names.setdefault(r['p'], set()).add(r.get('n') or '')
BAD_F = re.compile(r'stolperstein|stolperschwelle|pietra.?d.?inciampo|struikelsteen|stumble.?stone|achoppement|snublestein|snubbelstein|kamen|gedenk|grab\b|grave|tomb|memorial|plaque|denkmal|tafel|briefmarke|stamp|minr|museum|blm|strasse|straße|street|gebäude|building|haus\b|house|signatur|signature|unterschrift|wmde|exhibition|ausstellung|anzeige|adressbuch|remini|enhanced|coloriz|kolorier|upscal', re.I)
BAD_C = re.compile(r'stolperstein|memorial|plaques|gedenktafel|graves|cemeter|stamps|monument|buildings|streets|exhibition|signatures', re.I)
OK_L = re.compile(r'^(public domain|pd|cc0|cc by(-sa)?( \d\.\d)?( [a-z]{2})?)', re.I)
fold = lambda t: unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
def dedup_artist(a):
    a = re.sub(r'\s+', ' ', a).strip()
    h = len(a) // 2
    if len(a) % 2 == 0 and a[:h] == a[h:]: a = a[:h]
    a = re.sub(r'^(Unknown author|Anonymous)\s*(Unknown author)?$', 'Unknown author', a)
    a = re.sub(r'(Unknown author)(Unknown author)', r'\1', a)
    return a[:90]
out, why = {}, {}
for q, o in raw.items():
    nm = ' '.join(names.get(q, []))
    toks = [t for t in re.findall(r'[a-z]{3,}', fold(nm)) if t not in ('geb', 'geborene', 'verh', 'stolperstein', 'fur', 'und')]
    lab = fold(' '.join(o['labels']))
    if toks and not any(t in lab for t in toks): why[q] = 'label'; continue   # la persona de Wikidata no coincide con el nombre de la placa
    for f in o['imgs']:
        m = meta.get(f) or {}
        if m.get('missing') or not m.get('lic'): why[q] = 'meta'; continue
        if BAD_F.search(f) or BAD_C.search(m.get('cats', '')): why[q] = 'no-retrato'; continue
        if not OK_L.match(m['lic']): why[q] = 'lic ' + m['lic']; continue
        if (m.get('mime') or '') not in ('image/jpeg', 'image/png', 'image/webp'): why[q] = 'mime'; continue
        out[q] = {'f': f, 'a': dedup_artist(m.get('artist') or ''), 'l': m['lic'], 'u': m.get('licurl') or ''}
        break
from collections import Counter
print('retratos', len(out), Counter(v.split(' ')[0] for v in why.values() if why and v))
os.makedirs('/workspace/kl-v47-mejoras/data/v47', exist_ok=True)
json.dump({'v': 47, 'source': 'Wikidata P18 (CC0) + Wikimedia Commons (autor y licencia de cada archivo)', 'generated': '2026-12-05', 'p': out},
          open('/workspace/kl-v47-mejoras/data/v47/retratos.json', 'w'), ensure_ascii=False, separators=(',', ':'))
