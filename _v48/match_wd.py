import json, re, sys, os, collections
sys.argv = [sys.argv[0]]
exec(open('match_osm.py').read().split("stats = collections.Counter()")[0])   # reutiliza índices (items, ids, wds, excl, near, toks)
wd = json.load(open(D + '/wd-stolpersteine.json'))
CC = {'Q183':'DE','Q40':'AT','Q20':'NO','Q38':'IT','Q55':'NL','Q31':'BE','Q29':'ES','Q142':'FR','Q213':'CZ','Q39':'CH','Q35':'DK','Q28':'HU','Q36':'PL','Q217':'MD','Q37':'LT','Q211':'LV','Q191':'EE','Q34':'SE','Q33':'FI','Q45':'PT','Q145':'GB','Q27':'IE','Q214':'SK','Q403':'RS','Q224':'HR','Q215':'SI','Q159':'RU','Q212':'UA','Q184':'BY','Q219':'BG','Q218':'RO','Q41':'GR','Q32':'LU'}
st = collections.Counter(); cand = []; nocoord = collections.Counter()
for q, o in wd.items():
    if q in wds or q in ids: continue
    cc = CC.get((o['c'] or [None])[0], 'XX')
    if not o['coord']: nocoord[cc] += 1; continue
    m = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', o['coord']); lo, la = float(m[1]), float(m[2])
    name = re.sub(r'^(Stolperstein|Stolpersteine|Pietra d.inciampo|Struikelsteen|Pierre d.achoppement)\s*(für|per|voor|pour|til)?\s*', '', o['lab'] or '').strip()
    if q in excl: st[cc, 'excluido_antes'] += 1; continue
    if not name: st[cc, 'sin_nombre'] += 1; continue
    nt = toks(name); dup = False
    for dm, s in near(la, lo, 30):
        if nt & (toks(s['n']) | toks(s.get('i'))): dup = True; break
    if dup: st[cc, 'dup_nombre_coord'] += 1; continue
    if o['inst'] and len(nt & toks(o['inst'])) / max(1, len(nt)) < 0.5: st[cc, 'nombre_no_coincide_inscripcion'] += 1; continue
    cand.append({'q': q, 'cc': cc, 'la': la, 'lo': lo, 'n': name, 'i': o['inst']}); st[cc, 'NUEVO'] += 1
json.dump(cand, open(D + '/wd-nuevos.json', 'w'), ensure_ascii=False)
print(dict(nocoord)); t = collections.defaultdict(dict)
for (cc, k), v in st.items(): t[cc][k] = v
for cc, d in sorted(t.items()): print(cc, d)
print(len(cand))
