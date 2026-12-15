#!/usr/bin/env python3
"""v48: pares de fuentes distintas con la MISMA fecha de nacimiento completa y el mismo apellido a ≤500 m.
Regla: misma dirección (addrkey) o ≤150 m → misma piedra (DUP en resolver_b_manual.json);
si no, dos piedras de la misma persona en direcciones distintas (revisados-distintos.csv). Salida: lista."""
import sys, os, re, json, csv, collections
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
sys.path.insert(0, ROOT + '/tests/v38'); sys.path.insert(0, D); import split, dupes
def fam(s): return (s.get('src') or '').replace('47', '').split('+')[0].replace('wpgeo', 'wp')
def pares():
    it = [s for s, f in split.load_items()]; G = collections.defaultdict(list)
    for s in it:
        b = s.get('b') or ''
        if re.match(r'\d{4}-\d\d-\d\d$', b) and '-00' not in b and s.get('n'):
            k = dupes.namekey(s['n']).split()
            if k: G[(b, k[-1])].append(s)
    for k, v in G.items():
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                a, c = v[i], v[j]
                if fam(a) == fam(c): continue
                d = dupes.dist(a['la'], a['lo'], c['la'], c['lo'])
                if d <= 500: yield a, c, d
if __name__ == '__main__':
    man = json.load(open(D + '/resolver_b_manual.json')); rev = ROOT + '/tools/revisados-distintos.csv'
    have = {frozenset((r['id_a'], r['id_b'])) for r in csv.DictReader(open(rev, encoding='utf-8'))}
    nd = ndist = 0; add = []
    for a, c, d in pares():
        aa, ac = dupes.addrkey(a.get('a')), dupes.addrkey(c.get('a'))
        same = d <= 150 or (aa and ac and aa == ac)
        print('DUP ' if same else 'DIST', round(d), a['id'], a['n'], '|', a.get('a'), '||', c['id'], c['n'], '|', c.get('a'))
        if os.environ.get('APPLY') != '1': continue
        if same:
            man['%s|%s' % tuple(sorted((a['id'], c['id'])))] = 'DUP (misma fecha de nacimiento %s y apellido, %d m, fuentes %s / %s)' % (a['b'], d, a.get('src'), c.get('src')); nd += 1
        elif frozenset((a['id'], c['id'])) not in have:
            add.append([a['id'], c['id'], a['n'], c['n'], 'misma persona (fecha %s), dos piedras en direcciones distintas (%d m)' % (a['b'], d)]); ndist += 1
    if os.environ.get('APPLY') == '1':
        json.dump(man, open(D + '/resolver_b_manual.json', 'w'), ensure_ascii=False, indent=1)
        with open(rev, 'a', newline='', encoding='utf-8') as f: csv.writer(f).writerows(add)
        print('DUP', nd, 'distintas', ndist)
