#!/usr/bin/env python3
"""v48: registros Wikidata cuyo nombre es una URL «.well-known/genid/…» (nodo en blanco de Wikidata, no un nombre).
Se toma el nombre de la inscripción (tras «Hier wohnte/lebte/…» hasta «geb.»/«Jg.»), o si no del rótulo
«Stolperstein für X» de Wikidata. Escribe en los archivos de datos y añade a limpieza/cambios-nombre.csv.
APPLY=1 para escribir; sin él solo lista."""
import json, os, re, sys, csv, collections
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
sys.path.insert(0, ROOT + '/tests/v38'); import split
WD = json.load(open(D + '/wd-stolpersteine.json'))
HEAD = re.compile(r'^\s*(hier|here|in diesem haus)\s+(wohnte|lebte|arbeitete|lehrte|praktizierte|studierte|wirkte|lernte|war|befand|stand|wohnten|lebten|lived|wohnte und arbeitete)(\s+und\s+\w+)?\b[\s,:/]*', re.I)
STOP = re.compile(r'\s*(\bgeb\b\.?|\bgeborene?\b|\bverh\.|\bverw\.|\bjg\.?|\bjahrgang\b|\bgeboren\b|\bdeportiert|\bverhaftet|\bflucht|\b\d{4}\b|,|\?)', re.I)
def tc(s): return ' '.join(w if not w.isupper() or len(w) < 2 else w.capitalize() if '-' not in w else '-'.join(p.capitalize() for p in w.split('-')) for w in s.split())
def from_insc(i):
    t = re.sub(r'\s*/+\s*', ' ', i or ''); t = re.sub(r'\s+', ' ', t).strip()
    m = HEAD.match(t)
    if not m: return None
    t = t[m.end():]; m2 = STOP.search(t)
    n = (t[:m2.start()] if m2 else t).strip(' .;:-')
    w = n.split()
    if not (2 <= len(w) <= 5) or any(ch.isdigit() for ch in n): return None
    if re.search(r'\b(dr|prof)\.?$', n, re.I): return None
    return tc(n)
def from_label(q):
    lab = (WD.get(q) or {}).get('lab') or ''
    m = re.match(r'Stolperstein (?:für|for|voor) (.+?)(?:\s*\(.*)?$', lab)
    return m.group(1).strip() if m and 'genid' not in m.group(1) else None
items = split.load_items(); files = split.files() if hasattr(split, 'files') else None
fix = {}; nofix = []
for s, _ in items:
    if 'genid' in (s.get('n') or ''):
        n = from_insc(s.get('i')) or from_label(s['id'])
        (fix.__setitem__(s['id'], n) if n else nofix.append(s['id']))
print('genid:', len(fix) + len(nofix), 'arreglables', len(fix), 'sin arreglo', nofix)
for k, v in list(fix.items())[:400]: print(' ', k, '→', v)
if os.environ.get('APPLY') == '1':
    rows = []
    import glob
    for path in [ROOT + '/data/stones.json'] + sorted(glob.glob(ROOT + '/data/*-added-*.json')):
        path = os.path.relpath(path, ROOT); full = os.path.join(ROOT, path)
        j = json.load(open(full, encoding='utf-8')); ch = 0
        st = (j.get('stones') or []) if isinstance(j, dict) else j
        for s in st:
            if s['id'] in fix and 'genid' in (s.get('n') or ''):
                rows.append([s['id'], path, s['n'], fix[s['id']]]); s['n'] = fix[s['id']]; ch += 1
        if ch:
            json.dump(j, open(full, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(path, ch)
    with open(D + '/limpieza/cambios-nombre.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f).writerows(rows)
    print('escritos', len(rows))
