#!/usr/bin/env python3
"""v48: lector de Steine der Erinnerung (Wien): el prefijo «03» / «03.» es el distrito, no la calle. Sin red."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + '/_v48/socios'); sys.path.insert(0, ROOT + '/tools')
from fuente_wien_sde import direccion
import ciclo_calidad as CC
cases = [('01., Annagasse 3a', 'Annagasse 3, 1010 Wien', 'Annagasse 3a, 1010 Wien', 'Annagasse'),
         ('03, Weyrgasse 8', 'Weyrgasse 8, 1030 Wien', 'Weyrgasse 8, 1030 Wien', 'Weyrgasse'),
         ('20., Rauscherstraße 16', 'Rauscherstraße 16, 1020 Wien', 'Rauscherstraße 16, 1200 Wien', 'Rauscherstraße'),
         ('01., Judengasse 5', 'Judengasse 5, Wien, Wien', 'Judengasse 5, 1010 Wien', 'Judengasse')]
for n, ad, want, st in cases:
    got = direccion(n, ad); assert got == want, (n, got, want)
    s = CC.street_of({'a': got}, 'AT'); assert s == st, (n, s, st)
# ninguna «calle» de la caché real es un número de distrito
raw = ROOT + '/_v48/socios/wien_sde-candidatos.json'
if os.path.exists(raw):
    import json, re
    bad = sorted({CC.street_of(r, 'AT') for r in json.load(open(raw, encoding='utf-8')) if re.match(r'^\d', CC.street_of(r, 'AT'))})
    assert not bad, bad
print('OK lector Wien: distrito ≠ calle, código postal del distrito (%d casos)' % len(cases))
