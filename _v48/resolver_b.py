#!/usr/bin/env python3
"""v48: resuelve los pares de la auditoría B (triage-b.csv) con reglas escritas + decisiones manuales (resolver_b_manual.json).
- MISMA fuente (dos registros de la misma lista/fuente): distintas; la fuente las da como dos piedras. Las dudosas se anotan
  para la fundación/fuente (colaboracion) como «posible doble registro en la fuente».
- Fuentes DISTINTAS: duplicado (se retira la de menor prioridad, documentada en limpieza/retiradas-*.json) salvo prueba de que son
  dos personas: ítems Wikidata distintos en los dos, la inscripción de una nombra a otra persona, jun./sen./II distintos.
- Registros de grupo que contienen a una persona con ficha propia: el nombre del grupo pasa a las demás personas (cambio documentado).
Escribe tools/revisados-distintos.csv (id_a,id_b,motivo) y aplica (APPLY=1) retiradas y cambios de nombre."""
import csv, json, re, os, sys, collections, datetime
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D); sys.path.insert(0, D)
import dupes, ya_vistos
items = ya_vistos.cargar()[0]; by = {s['id']: s for s in items}
MAN = json.load(open(D + '/resolver_b_manual.json')) if os.path.exists(D + '/resolver_b_manual.json') else {}
def fam(s): return (s.get('src') or '').replace('osm+wd', 'osm')
GEN = re.compile(r'(?i)\b(jun|jr|junior|sen|sr|senior|ii|iii|der jüngere|der ältere)\b\.?')
def ins_names(s): return dupes.fold(s.get('i') or '')
dist, dup, ren = [], [], {}
prev = {}
p = ROOT + '/tools/revisados-distintos.csv'
if os.path.exists(p):
    for r in csv.DictReader(open(p, encoding='utf-8')): prev[frozenset((r['id_a'], r['id_b']))] = r['motivo']
for o in csv.DictReader(open(D + '/triage-b.csv')):
    a, b = by.get(o['id_a']), by.get(o['id_b'])
    if not a or not b: continue
    key = '%s|%s' % tuple(sorted((a['id'], b['id'])))
    if key in MAN:
        m = MAN[key]
        if m.startswith('DUP'): dup.append((a, b, m))
        else: dist.append((a, b, m))
        continue
    if frozenset((a['id'], b['id'])) in prev: dist.append((a, b, prev[frozenset((a['id'], b['id']))])); continue
    na, nb = a.get('n') or '', b.get('n') or ''
    if o['clase'] == 'grupo': continue   # se resuelve a mano (resolver_b_manual.json, REN: o DUP)
    if fam(a) == fam(b) or (a['id'].split('-')[0] == b['id'].split('-')[0] and not a['id'].startswith(('n', 'Q'))):
        dist.append((a, b, 'misma fuente (%s): la fuente registra dos piedras distintas' % fam(a))); continue
    ga, gb = {x.lower() for x in GEN.findall(na)}, {x.lower() for x in GEN.findall(nb)}
    if ga != gb: dist.append((a, b, 'jun./sen./II distinto: dos personas')); continue
    if a.get('wd') and b.get('wd') and a['wd'] != b['wd']: dist.append((a, b, 'ítems Wikidata distintos (%s, %s): dos personas' % (a['wd'], b['wd']))); continue
    fa, fb = dupes.namekey(na).split()[:1], dupes.namekey(nb).split()[:1]
    ia, ib = ins_names(a), ins_names(b)
    _var = bool(fa and fb) and (fa[0].startswith(fb[0]) or fb[0].startswith(fa[0]) or sorted(fa[0]) == sorted(fb[0]))
    if fa and fb and fa != fb and not _var:
        if ia and fa[0] in ia.split() and fb[0] not in ia.split() and dupes.phon(fa[0]) != dupes.phon(fb[0]) and dupes.lev(fa[0], fb[0]) > 1:
            dist.append((a, b, 'la inscripción de %s nombra a %s, no a %s: dos personas' % (a['id'], fa[0], fb[0]))); continue
        if ib and fb[0] in ib.split() and fa[0] not in ib.split() and dupes.phon(fa[0]) != dupes.phon(fb[0]) and dupes.lev(fa[0], fb[0]) > 1:
            dist.append((a, b, 'la inscripción de %s nombra a %s, no a %s: dos personas' % (b['id'], fb[0], fa[0]))); continue
    dup.append((a, b, 'misma persona en dos fuentes (%s / %s), %s m' % (fam(a), fam(b), o['metros'])))
with open(p, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['id_a', 'id_b', 'nombre_a', 'nombre_b', 'motivo'])
    for a, b, m in dist: w.writerow([a['id'], b['id'], a.get('n'), b.get('n'), m])
print('distintas', len(dist), collections.Counter(m.split(':')[0].split('(')[0] for _, _, m in dist))
print('duplicados', len(dup))
for a, b, m in dup: print('   DUP', a['id'], '|', a.get('n'), '||', b['id'], '|', b.get('n'), '|', m)
if os.environ.get('APPLY') == '1':
    remove = {}
    for a, b, m in dup:
        k, r = sorted((a, b), key=dupes.prio)
        if r['id'] in remove or k['id'] in remove: continue
        remove[r['id']] = 'duplicado de %s (auditoría B v48: %s)' % (k['id'], m)
    for key, m in MAN.items():
        if key.startswith('REN:'): ren[key[4:]] = m
        if key.startswith('DEL:'): remove[key[4:]] = m + ' (auditoría B v48, revisión manual)'
    js = open(ROOT + '/app3d.js', encoding='utf-8').read()
    files = ['data/stones.json'] + re.findall(r"\[\s*'[^']+'\s*,\s*'([^']+)'\s*\]", re.search(r'const addedFiles = \[(.*?)\];', js, re.S).group(1))
    day = datetime.date.today().isoformat(); pf = D + '/limpieza/retiradas-%s.json' % day
    old = json.load(open(pf)) if os.path.exists(pf) else []
    cambios = []
    for f in files:
        j = json.load(open(ROOT + '/' + f, encoding='utf-8')); n0 = len(j['stones']); keep = []
        for s in j['stones']:
            if s['id'] in remove: old.append({'motivo': remove[s['id']], 'archivo': f, 'registro': s}); continue
            if s['id'] in ren and s.get('n') != ren[s['id']]: cambios.append([s['id'], f, s.get('n'), ren[s['id']]]); s['n'] = ren[s['id']]
            keep.append(s)
        if len(keep) != n0 or any(c[1] == f for c in cambios):
            j['stones'] = keep
            if isinstance(j.get('meta'), dict) and 'count' in j['meta']: j['meta']['count'] = len(keep)
            json.dump(j, open(ROOT + '/' + f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(old, open(pf, 'w'), ensure_ascii=False, indent=0)
    cf = D + '/limpieza/cambios-nombre.csv'; ex = os.path.exists(cf)
    with open(cf, 'a', newline='') as f:
        w = csv.writer(f)
        if not ex: w.writerow(['id', 'archivo', 'nombre_antes', 'nombre_ahora'])
        w.writerows(cambios)
    print('aplicado: retiradas', len(remove), 'renombradas', len(cambios))
