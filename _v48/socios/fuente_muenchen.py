#!/usr/bin/env python3
"""Fuente con permiso: Initiative Stolpersteine für München e.V. (permiso por correo, Terry, 2026-12-11, Gmail 1a26423d971f8b9d).
Lee el mapa público de su web (marcadores Leaflet: nombre, dirección, estado, coordenadas) y la ficha de cada persona
(fecha de nacimiento y de colocación). Solo piedras con estado «Stolperstein verlegt». Caché en _v48/socios/raw/; ≤1 petición/s.
Salida: _v48/socios/muenchen-candidatos.json (una fila por persona, con src, permiso y URL de origen).
Uso: python3 fuente_muenchen.py [--fetch]   (sin --fetch usa solo la caché)"""
import json, os, re, sys, html, time, hashlib, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); RAW = D + '/raw'; os.makedirs(RAW + '/mu-fichas', exist_ok=True)
UA = 'ListaKauffmann/1.0 (personal non-commercial memorial map; info@kauffmannlist.com)'
BASE = 'https://www.stolpersteine-muenchen.de'
PAGES = {'mu-alle.html': '/muenchen/alle-stolpersteine/', 'mu-verlegte.html': '/muenchen/verlegte-stolpersteine/'}
FETCH = '--fetch' in sys.argv
def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return open(path, encoding='utf-8').read()
    if not FETCH: return None
    time.sleep(1.1)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    s = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'replace')
    open(path, 'w', encoding='utf-8').write(s); return s
MK = re.compile(r"L\.marker\(\s*\[([\d.\-]+),\s*([\d.\-]+)\][\s\S]*?bindPopup\(window\.WPLeafletMapPlugin\.unescape\('(.*?)'\)\)")
def markers():
    out = {}
    for f, u in PAGES.items():
        s = get(BASE + u, RAW + '/' + f)
        if not s: continue
        for la, lo, pop in MK.findall(s):
            pop = html.unescape(pop)
            m = re.search(r'href="([^"]+/stolperstein/([^/"]+)/)"[^>]*>(.*?)</a>', pop)
            if not m: continue
            parts = [p.strip() for p in re.sub(r'<a[^>]*>.*?</a>', '', pop).split('<br>') if p.strip()]
            addr = parts[0] if parts else ''; status = parts[1] if len(parts) > 1 else ''
            out[m.group(2)] = dict(url=m.group(1), slug=m.group(2), n=html.unescape(m.group(3)).strip(), a=addr, status=status, la=float(la), lo=float(lo))
    return out
def ficha(slug, url):
    s = get(url, RAW + '/mu-fichas/%s.html' % slug)
    if not s: return {}
    i = s.find('<main'); t = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', '', s[i:])
    t = html.unescape(re.sub(r'<[^>]+>', '\n', t)); lines = [l.strip() for l in t.split('\n') if l.strip()]
    r = {}
    for l in lines[:12]:
        m = re.match(r'\*\s*(\d{1,2}\.\d{1,2}\.(?:18|19)\d\d)', l)
        if m and 'bd' not in r: r['bd'] = m.group(1)
        m = re.search(r'Stolperstein verlegt am (\d{1,2}\.\d{1,2}\.\d{4})', l)
        if m: d_, m_, y_ = m.group(1).split('.'); r['laid'] = '%s-%02d-%02d' % (y_, int(m_), int(d_))
    return r
def main():
    M = markers(); rows = []
    for slug in sorted(M):
        m = M[slug]
        row = dict(id='mu-' + slug, n=m['n'], a=m['a'], c='München', cc='DE', sla=m['la'], slo=m['lo'], lb=m['url'], estado=m['status'], src='muenchen')
        if m['status'] == 'Stolperstein verlegt':
            f = ficha(slug, m['url']); row.update(f)
            if f.get('bd'): row['b'] = f['bd'][-4:]
        rows.append(row)
    json.dump(rows, open(D + '/muenchen-candidatos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    import collections; print(len(rows), collections.Counter(r['estado'] for r in rows), 'con fecha', sum(1 for r in rows if r.get('b')))
if __name__ == '__main__': main()
