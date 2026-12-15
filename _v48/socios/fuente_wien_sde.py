#!/usr/bin/env python3
"""Fuente con permiso: Verein Steine der Erinnerung, Wien (Daliah Hindler, 2026-12-11, Gmail 1a264ed873c012de).
OJO: proyecto independiente; NO son «Stolpersteine» (así lo pidieron). Se cita como «Steine der Erinnerung».
Lee la exportación GeoJSON pública de su mapa (Maps Marker Pro, mapa 1 = todos los distritos): una piedra/placa por punto,
con el texto de la placa en «popup» (varias personas por punto). Una fila por persona: nombre, año/fecha de nacimiento y el
párrafo literal de la placa en «i». Caché en _v48/socios/raw/wi-1.geojson (1 petición). Sin --fetch usa solo la caché.
Puntos cuyo texto remite a OTRA asociación (Steine des Gedenkens, steine08, steine23…) se marcan estado=otra_asociacion:
el permiso es de Steine der Erinnerung; esas filas quedan fuera hasta confirmarlo."""
import json, os, re, sys, html, urllib.request, collections
D = os.path.dirname(os.path.abspath(__file__)); RAW = D + '/raw/wi-1.geojson'
UA = 'ListaKauffmann/1.0 (personal non-commercial memorial map; info@kauffmannlist.com)'
URL = 'https://steinedererinnerung.net/mmp/export/geojson/1/'
OTRAS = re.compile(r'(?i)steinedesgedenkens|steine08|steine23|steine-?des-?gedenkens')
BORN = re.compile(r'(?i)^(?:geboren|geb\.)\s*(?:am\s*)?(.*)$')
MON = {m: i for i, m in enumerate(['januar', 'februar', 'märz', 'april', 'mai', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'dezember'], 1)}
MON['jänner'] = 1; MON['maerz'] = 3
def bdate(s):
    s = s.strip()
    m = re.match(r'(\d{1,2})\s*\.\s*(\d{1,2})\s*\.\s*((?:18|19)\d\d)', s)
    if m: return '%02d.%02d.%s' % (int(m.group(1)), int(m.group(2)), m.group(3))
    m = re.match(r'(\d{1,2})\.?\s*([A-Za-zäÄ]+)\s*((?:18|19)\d\d)', s)
    if m and m.group(2).lower() in MON: return '%02d.%02d.%s' % (int(m.group(1)), MON[m.group(2).lower()], m.group(3))
    return None
def year(s):
    m = re.search(r'\b((?:18|19)\d\d)\b', s or ''); return m.group(1) if m else None
def clean_name(l):
    l = re.sub(r'\s+', ' ', l).strip()
    parts = [p.strip() for p in l.split(',')]
    keep = [parts[0]] + [p for p in parts[1:] if re.match(r'(?i)(geb\.|geborene|verh\.|verw\.|gesch\.)', p)]
    return ', '.join(keep)
def persons(pop):
    paras = re.findall(r'<p>([\s\S]*?)</p>', pop)
    fam = None; out = []
    for para in paras:
        lines = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', l))).strip() for l in re.split(r'<br\s*/?>', para)]
        lines = [l for l in lines if l]
        if not lines: continue
        m = re.match(r'(?i)^Familie\s+([A-ZÄÖÜ][\wäöüß-]+)$', lines[0])
        if m: fam = m.group(1); lines = lines[1:]
        if len(lines) < 2: continue
        bi = next((k for k in (1, 2) if k < len(lines) and BORN.match(lines[k])), None)
        if bi is None: continue
        name = clean_name(lines[0] if bi == 1 else lines[0])
        first = re.split(r'[,]', name)[0].split()
        if len(first) == 1 and fam: name = first[0] + ' ' + fam + name[len(first[0]):]
        bl = BORN.match(lines[bi]).group(1)
        out.append(dict(n=name, bd=bdate(bl), b=year(bl), i=' / '.join(lines), fam=fam))
    return out
def direccion(name, address):
    """«01., Annagasse 3a» / «03, Weyrgasse 8» -> «Annagasse 3a, 1010 Wien». El prefijo es el DISTRITO (Bezirk), nunca la calle:
    se quita con o sin punto y da el código postal 1DD0 (manda sobre el de «address», que a veces falta o está mal).
    Sin distrito reconocible se usa el código de «address» si lo hay."""
    name = re.sub(r'\s+', ' ', name or '').strip()
    m = re.match(r'^(\d{1,2})\.?\s*,\s*(.+)$', name)
    if m and 1 <= int(m.group(1)) <= 23 and not re.match(r'\d', m.group(2)):
        return '%s, 1%02d0 Wien' % (m.group(2).strip(), int(m.group(1)))
    pc = re.search(r'\b(1\d\d0)\b', address or '')
    return '%s, %s Wien' % (name, pc.group(1)) if pc else '%s, Wien' % name
def main():
    if not os.path.exists(RAW):
        if '--fetch' not in sys.argv: raise SystemExit('falta la caché; correr con --fetch')
        open(RAW, 'wb').write(urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': UA}), timeout=120).read())
    F = json.load(open(RAW, encoding='utf-8'))['features']; rows = []; st = collections.Counter()
    for f in F:
        p = f['properties']; lo, la = f['geometry']['coordinates']
        a = direccion(p['name'], p.get('address'))
        estado = 'otra_asociacion' if OTRAS.search(p['popup']) else 'ok'
        ps = persons(p['popup'])
        if not ps: st['punto_sin_personas'] += 1
        for k, x in enumerate(ps):
            rows.append(dict(id='sde-%s-%d' % (p['id'], k + 1), n=x['n'], a=a, c='Wien', cc='AT', sla=float(la), slo=float(lo),
                             b=x['b'], bd=x['bd'], i=x['i'], estado=estado, punto=p['id'], src='wien_sde', lb='https://steinedererinnerung.net/karte/'))
            st[estado] += 1
    rows = [{k: v for k, v in r.items() if v not in (None, '')} for r in rows]
    json.dump(rows, open(D + '/wien_sde-candidatos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(F), 'puntos;', len(rows), 'personas;', dict(st))
if __name__ == '__main__': main()
