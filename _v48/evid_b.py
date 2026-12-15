import csv, json, re, sys, os
sys.path.insert(0, '.'); import ya_vistos, dupes
items = ya_vistos.cargar()[0]; by = {s['id']: s for s in items}
def fam(i): return 'osm' if re.match(r'n\d', i) else 'wd' if i.startswith('Q') else i.split('-')[0]
for o in csv.DictReader(open('triage-b.csv')):
    a, b = by[o['id_a']], by[o['id_b']]
    same = fam(a['id']) == fam(b['id']) and (a.get('src') == b.get('src'))
    if o['clase'] in sys.argv[1].split(',') and (sys.argv[2] == 'all' or (sys.argv[2] == 'cross') != same):
        print(o['clase'], o['metros'], 'MISMA' if same else 'CRUZ', a['id'], b['id'])
        for s in (a, b): print('    ', s.get('src'), '|', s.get('n'), '|', (s.get('i') or '')[:110].replace('\n', ' '), '|', s.get('a'), '|', s.get('b'))
