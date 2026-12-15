#!/usr/bin/env python3
"""v48: lector de la AG Stolpersteine Leipzig: la «calle» es una calle real; sin casa exacta -> sin dirección -> sin colocar. Sin red."""
import os, sys, json, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + '/_v48/socios'); sys.path.insert(0, ROOT + '/tools')
from fuente_leipzig_ab import limpia, ADDR
import ciclo_calidad as CC
cases = {'Familie Salomon Chaim Silberberg – Dieskaustr. 8': 'Dieskaustr. 8',
         'Alex und Georg Blancke – Straße des 18. Oktober Nr. 17': 'Straße des 18. Oktober 17',
         'Dr. Edgar Alexander - Chopinstr. 3': 'Chopinstr. 3',
         'Humboldtstr. 29 (Sparkasse)': 'Humboldtstr. 29',
         'Humboldtstr. 27 (ehem. Nr. 29)': 'Humboldtstr. 27',
         'Nikolaistr. 31(ehem. Goldhahngäßchen 12)': 'Nikolaistr. 31',
         'Agnesstr. 2 / Ecke Friedrich-Bosse-Str.': 'Agnesstr. 2',
         'Lindenauer Markt 22 / Ecke Demmeringstr.': 'Lindenauer Markt 22',
         'ehem. Friedrich-Ebert-Str. 60 / Ecke Mendelssohnstr.': None,
         'eh. Bauhofstr. 6 / Ecke Nürnberger Str.': None,
         'Dresdner Str. zwischen Spohrstr. und Gerichtsweg (ehem. DresdnerStr. 14)': None,
         'Neben Emilienstr. 30 / Parkplatzgelände (ehem. Emilienstr. 28)': None,
         'Keilstr. 3 - gegenüber von der Synagoge (Keilstr. 4)': None,
         'Durchgang zwischen Ranstädter Steinweg 13 und 15 (ehem. Naundörfchen 8)': None}
for k, want in cases.items():
    got = limpia(k); got = got if got and ADDR.match(got) else None
    assert got == want, (k, got, want)
# una fila sin dirección nunca se coloca: parse_addr -> sin_direccion (va a sin colocar)
assert CC.parse_addr(None, 'DE') == (None, 'sin_direccion')
assert CC.street_of({'a': None}, 'DE') == '(sin dirección)'
p = ROOT + '/_v48/socios/leipzig_ab-candidatos.json'
if os.path.exists(p):
    S = {CC.street_of(r, 'DE') for r in json.load(open(p, encoding='utf-8'))}
    bad = sorted(s for s in S if s != '(sin dirección)' and (re.search(r'[–—]|\s-\s|\bNr\.|\(|\bEcke\b', s) or re.match(r'(?i)(ehem|eh)\.', s)))
    assert not bad, bad
print('OK lector Leipzig: calles reales, sin casa exacta -> sin colocar (%d casos)' % len(cases))
