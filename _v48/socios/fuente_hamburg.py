#!/usr/bin/env python3
"""Fuente con permiso: Stolpersteine in Hamburg (stolpersteine-hamburg.de; permiso por correo, Maria Koser, 2026-12-19,
kontakt@stolpersteine-hamburg.de, Gmail hilo 1a2627ddb772d949 / mensaje 1a28dc7c9fd7f6c5: «sehr einverstanden»).
Lee el índice público de búsqueda de su web (typesense: nombre, calle, número, coordenada, año de nacimiento, texto de la piedra
y enlace a la ficha), guardado en _v48/socios/raw/hh-typesense-20261220.json. Solo metadatos factuales y el texto de la piedra
(espacio público); NO se copian biografías ni fotos. Salida: _v48/socios/hamburg-candidatos.json (una fila por piedra).
Uso: python3 fuente_hamburg.py [RUTA_DEL_INDICE]   (por defecto la copia de raw/)"""
import json, os, re, sys, html, shutil, collections
D = os.path.dirname(os.path.abspath(__file__)); RAW = D + '/raw'; os.makedirs(RAW, exist_ok=True)
CACHE = RAW + '/hh-typesense-20261220.json'
def clean(s): return re.sub(r'\s+', ' ', html.unescape(html.unescape(s or '')).replace('\u00a0', ' ')).strip()   # la web trae «&#39;» en algunos nombres
def number(n):
    """'47 b (vormals Nr. 61)' -> '47b'; '25/27' y '9-11' se conservan; texto suelto ('6 Altenheim') -> '6'. Vacío -> ''."""
    n = clean(re.sub(r'\([^)]*\)', ' ', n or ''))
    m = re.match(r'^(\d+)\s*([a-zA-Z])?(?:\s*([-/])\s*(\d+)\s*([a-zA-Z])?)?(?=\s|$)', n)
    if not m: return ''
    out = m.group(1) + (m.group(2) or '').lower()
    if m.group(3): out += m.group(3) + m.group(4) + (m.group(5) or '').lower()
    return out
def inscription(t):
    lines = [clean(l) for l in re.split(r'\r?\n|\r', t or '')]
    return ' | '.join(l for l in lines if l)
def main():
    src = sys.argv[1] if len(sys.argv) > 1 else CACHE
    if os.path.abspath(src) != os.path.abspath(CACHE): shutil.copyfile(src, CACHE)
    docs = json.load(open(CACHE, encoding='utf-8'))['docs']; rows = []
    for x in sorted(docs, key=lambda d: int(d['id'])):
        st, no = clean(x.get('street')), number(x.get('number'))
        a = ('%s %s, Hamburg' % (st, no)) if st and no else (('%s, Hamburg' % st) if st else '')
        row = dict(id='hh-' + str(x['id']), n=clean(x.get('title')), a=a, c='Hamburg', cc='DE', lb=x.get('url'), src='hamburg',
                   fuente_numero=clean(x.get('number')))
        g = x.get('geolocation') or []
        if x.get('has_geolocation') and len(g) == 2 and g[0] and g[1]:
            row['sla'], row['slo'] = float(g[1]), float(g[0])
        if x.get('year') and 1800 < int(x['year']) < 1946: row['b'] = str(x['year'])
        i = inscription(x.get('excerpt'))
        if i: row['i'] = i
        rows.append(row)
    json.dump(rows, open(D + '/hamburg-candidatos.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(rows), 'con coordenada', sum(1 for r in rows if 'sla' in r), 'con dirección completa', sum(1 for r in rows if re.search(r'\d', r['a'])),
          'con año', sum(1 for r in rows if r.get('b')), 'con texto', sum(1 for r in rows if r.get('i')))
if __name__ == '__main__': main()
