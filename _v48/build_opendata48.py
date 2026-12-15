#!/usr/bin/env python3
"""v48: portales open data (opendata_sources.json, opendata/raw/) -> candidatos normalizados -> dedupe (dupes.Index) ->
opendata-nuevos.json + opendata-stats.json. Cada registro lleva src=<key>, lic y la atribución de su portal."""
import json, os, sys, csv, re, io, collections
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
sys.path.insert(0, ROOT + '/tests/v38'); sys.path.insert(0, D)
import split, dupes
RAW = D + '/opendata/raw'   # la auditoría C lo cambia a una descarga nueva
SRC = {s['key']: s for s in json.load(open(D + '/opendata_sources.json'))}
LIC = {'cc-by': 'cc-by', 'CC BY 4.0': 'cc-by-4', 'CC BY 3.0 DE': 'cc-by-3-de', 'dl-de/by-2-0': 'dl-de-by', 'dl-de/zero-2-0': 'dl-de-zero'}
def tc(s): return ' '.join(w.capitalize() if w.isupper() else w for w in (s or '').split())
def yr(d):
    m = re.search(r'(18|19)\d\d', d or ''); return m.group(0) if m else None
def essen():
    for f in json.load(open(RAW + '/essen.geojson'))['features']:
        p = f['properties']; lo, la = f['geometry']['coordinates']
        yield dict(id='es-%s' % p['FID'], la=la, lo=lo, n=('%s %s' % (p.get('VORNAME') or '', p.get('NACHNAME') or '')).strip(), b=yr(p.get('GEBURTSDAT')), d=yr(p.get('STERBEDATU')), c='Essen', cd=p.get('NAME_DE'), laid=p.get('VERLEGUNGS'), lb=p.get('LINK'), cc='DE')
def duisburg():
    for f in json.load(open(RAW + '/duisburg.geojson'))['features']:
        p = f['properties']; lo, la = f['geometry']['coordinates']
        yield dict(id='du-%s' % p['OBJECTID'], la=la, lo=lo, n=(p.get('BEZ') or '').strip(), c='Duisburg', cc='DE')
def schwalmtal():
    for f in json.load(open(RAW + '/schwalmtal.geojson'))['features']:
        p = f['properties']; lo, la = f['geometry']['coordinates']
        yield dict(id='sw-%s' % f['id'], la=la, lo=lo, n=('%s %s' % (p.get('vornamen') or '', p.get('nachname') or '')).strip(), b=yr(p.get('geburtsdatum')), a='%s %s, %s' % (p.get('strasse'), p.get('hausnummer'), p.get('kommune')), c='Schwalmtal', i=p.get('inschrift'), laid=p.get('datum_verlegung'), cc='DE')
def madrid():
    raw = open(RAW + '/madrid.csv', 'rb').read().decode('utf-8-sig', 'replace')
    for r in csv.DictReader(io.StringIO(raw), delimiter=';'):
        try: la, lo = float(r['latitud'].strip()), float(r['longitud'].strip())
        except Exception: continue
        yield dict(id='md-%s' % r['_id'].strip(), la=la, lo=lo, n=tc(r['nombre_completo'].strip()), a=re.sub(r'\s+', ' ', r['direccion']).strip() + ', Madrid', c='Madrid', cd=tc(r['distrito'].strip()), cc='ES')
def berlin():
    import hashlib
    for r in csv.DictReader(open(RAW + '/berlin.csv', encoding='utf-8')):
        r = {k.strip(): (v or '').strip() for k, v in r.items()}
        if r.get('Virtueller-Stein') == '1': continue
        try: la, lo = float(r['Breitengrad']), float(r['Längengrad'])
        except Exception: continue
        u = r.get('Url zu Biografie') or ''
        m = re.search(r'/biografie/(\d+)', u)
        a = '%s, %s Berlin' % (r['Straße + Hausnummer'], r['Postleitzahl'])
        sid = 'ber-%s' % m.group(1) if m else 'ber-h' + hashlib.sha1(('%s|%s|%s' % (r['Vorname'], r['Nachname'], a)).encode()).hexdigest()[:10]
        yield dict(id=sid, la=la, lo=lo, n=('%s %s' % (r['Vorname'], r['Nachname'])).strip(), a=a, c='Berlin', cd=r.get('Ortsteil'), b=r.get('Geburtsjahr') or None, lb=u or None, cc='DE')
def aachen():
    for f in json.load(open(RAW + '/aachen.geojson'))['features']:
        p = f['properties']; lo, la = f['geometry']['coordinates']
        yield dict(id='ac-%s' % f['id'].split('.')[-1], la=la, lo=lo, n=('%s %s' % (p.get('vorname') or '', p.get('name') or '')).strip(), a='%s, Aachen' % (p.get('adresse') or '').strip(), c='Aachen', laid=None, lb=p.get('verlinkung'), cc='DE')
GEN = {'aachen': aachen, 'berlin': berlin, 'essen': essen, 'duisburg': duisburg, 'schwalmtal': schwalmtal, 'madrid': madrid}
if __name__ == '__main__':
    items = [s for s, _ in split.load_items()]
    IX = dupes.Index(items)
    st = collections.Counter(); out = []
    for key, fn in GEN.items():
        if not os.path.exists(RAW + '/%s.%s' % (key, SRC[key]['fmt'])): st[key, 'sin_descarga'] += 1; continue
        seen = dupes.Index([])
        for c in fn():
            st[key, 'filas'] += 1
            if len(dupes.namekey(c['n']).split()) < 2: st[key, 'nombre_invalido'] += 1; continue
            why = IX.find(c)
            if why: st[key, 'ya_esta:' + why] += 1; continue
            if seen.find(c): st[key, 'dup_interno'] += 1; continue
            seen.add(c)
            c.update(src=key, lic=LIC[SRC[key]['licence']]); c = {k: v for k, v in c.items() if v not in (None, '')}
            out.append(c); st[key, 'NUEVO'] += 1
    json.dump(out, open(D + '/opendata-nuevos.json', 'w'), ensure_ascii=False)
    t = collections.defaultdict(dict)
    for (k, r), v in st.items(): t[k][r] = v
    json.dump(t, open(D + '/opendata-stats.json', 'w'), ensure_ascii=False, indent=1)
    for k, v in t.items(): print(k, v)
