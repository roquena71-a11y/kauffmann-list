#!/usr/bin/env python3
"""v48: ítems Wikidata Stolperstein SIN P625 que no están en el mapa ni excluidos/retirados y traen dirección (P6375)
-> wd-geo-input.json (filas para geocode48.py: dirección + localidad P131; distritos de Berlín -> «, Berlin»)."""
import json, os, sys, re, collections
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import ya_vistos
items, ids, wds, excl, ret = ya_vistos.cargar()
CC = {'Q183':'DE','Q40':'AT','Q20':'NO','Q38':'IT','Q55':'NL','Q31':'BE','Q29':'ES','Q142':'FR','Q213':'CZ','Q39':'CH','Q35':'DK','Q28':'HU','Q36':'PL','Q217':'MD','Q37':'LT','Q211':'LV','Q191':'EE','Q34':'SE','Q33':'FI','Q45':'PT','Q145':'GB','Q27':'IE','Q214':'SK','Q403':'RS','Q224':'HR','Q215':'SI','Q159':'RU','Q212':'UA','Q184':'BY','Q219':'BG','Q218':'RO','Q41':'GR','Q32':'LU'}
BER = re.compile(r'^(Bezirk|Ortsteil)?\s*(Mitte|Pankow|Charlottenburg|Friedrichshain|Spandau|Steglitz|Tempelhof|Neukölln|Treptow|Marzahn|Lichtenberg|Reinickendorf|Prenzlauer|Moabit|Wedding|Kreuzberg|Schöneberg|Wilmersdorf|Tiergarten)')
wd = json.load(open(D + '/wd-sin-coord.json')); st = collections.Counter(); rows = []
for q, o in wd.items():
    if q in wds or q in ids: st['ya_en_el_mapa'] += 1; continue
    if q in excl or q in ret: st['excluido_o_retirado'] += 1; continue
    if not o.get('addr'): st['sin_direccion'] += 1; continue
    a = o['addr'].strip(); loc = (o.get('locl') or '').strip()
    if loc and loc.lower() not in a.lower(): a = a + ', ' + loc
    cc = CC.get(o.get('c'), 'XX'); parts = [p.strip() for p in a.split(',')]
    if len(parts) > 1 and BER.match(parts[-1]) and cc == 'DE': a = ', '.join(parts[:-1]) + ', Berlin'
    rows.append({'wp': 'wd:Stolpersteine', 'q': q, 'a': a, 'rcc': cc, 'lab': o.get('lab'), 'inst': o.get('inst')}); st['a_geocodificar'] += 1
json.dump(rows, open(D + '/wd-geo-input.json', 'w'), ensure_ascii=False)
print(dict(st))
