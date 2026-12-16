#!/usr/bin/env python3
"""v49: fuentes abiertas nuevas (_v49/fuentes49.py) -> dedupe común _v48/dupes.py (id/Qid, misma dirección+nombre, nombre ≤30 m,
nombre/fonético ≤300 m, nombre contenido ≤300 m, errata ≤80 m) contra TODO el mapa + ids retirados/vistos (_v48/ya_vistos) y entre sí,
+ revisión manual documentada (_v49/revision-manual.json: duplicados difusos que la regla común no ve, p. ej. nombre de casada
o segundo nombre en la misma casa). Salidas: _v49/nuevos49/<key>.json, _v49/nuevos49/ya-esta.json (motivo por fila), stats.json."""
import json, os, sys, collections
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
sys.path.insert(0, ROOT + '/tests/v38'); sys.path.insert(0, ROOT + '/_v48'); sys.path.insert(0, D)
import split, dupes, fuentes49
OUT = D + '/nuevos49'; os.makedirs(OUT, exist_ok=True)
MAN = json.load(open(D + '/revision-manual.json', encoding='utf-8')) if os.path.exists(D + '/revision-manual.json') else {}
import glob, re, ya_vistos
NOPER = re.compile(r'(?i)^(die|der|das|familie|family|ehepaar|geschwister|alte|unbekannt)\b')
if __name__ == '__main__':
    items, ids, wds, excl, ret = ya_vistos.cargar()
    # el mapa BASE (v48): sin las altas de v49 ya escritas, para que el recuento sea el mismo antes y después de escribir
    _alt = D + '/altas/v49.json'
    V49 = {x for v in json.load(open(_alt)).values() for x in v} if os.path.exists(_alt) else set()
    items = [s for s in items if s['id'] not in V49]
    IX = dupes.Index(items)
    _R = []
    for _f in glob.glob(ROOT + '/_v48/limpieza/retiradas-*.json'):
        for _x in json.load(open(_f)):
            _r = _x.get('registro') or {}
            if 'la' in _r and _r.get('n'): _R.append(_r)
    RIX = dupes.Index(_R)
    stats = {}; ya = []
    for key, gen in fuentes49.GEN.items():
        st = collections.Counter(); out = []; seen = dupes.Index([])
        for c in gen():
            st['filas'] += 1
            col = c.pop('_colectiva', False)
            if col or len(dupes.namekey(c.get('n', '')).split()) < 2: st['no_es_persona'] += 1; ya.append(dict(c, src=key, motivo='no_es_persona')); continue
            if MAN.get(c['id'], {}).get('readmitir'): seen.add(c); c.update(src=key, lic=fuentes49.SRC[key].get('lic') or 'dl-de-zero'); out.append(c); st['NUEVO'] += 1; st['de_ellas_readmitida_revision_manual'] += 1; continue
            if NOPER.match(c.get('n', '')): st['no_es_persona'] += 1; ya.append(dict(c, src=key, motivo='no_es_persona')); continue
            if c['id'] in excl: st['excluido_antes_por_calidad'] += 1; ya.append(dict(c, src=key, motivo='excluido_antes_por_calidad')); continue
            if c['id'] in ret: st['retirado_en_limpieza'] += 1; ya.append(dict(c, src=key, motivo='retirado_en_limpieza')); continue
            if RIX.find(c): st['retirado_en_limpieza'] += 1; ya.append(dict(c, src=key, motivo='retirado_en_limpieza:' + RIX.find(c))); continue
            why = IX.find(c)
            if why: st['ya_esta:' + why] += 1; ya.append(dict(c, src=key, motivo='ya_esta:' + why)); continue
            if c['id'] in MAN and MAN[c['id']].get('dudosa'): st['dudosa_no_se_anade'] += 1; ya.append(dict(c, src=key, motivo='dudosa_fuente', nota=MAN[c['id']]['nota'])); continue
            if c['id'] in MAN: st['ya_esta:revision_manual'] += 1; ya.append(dict(c, src=key, motivo='revision_manual', igual_a=MAN[c['id']]['igual_a'], nota=MAN[c['id']]['nota'])); continue
            if seen.find(c): st['dup_interno'] += 1; ya.append(dict(c, src=key, motivo='dup_interno')); continue
            seen.add(c); c.update(src=key, lic=fuentes49.SRC[key].get('lic') or 'dl-de-zero'); out.append(c); st['NUEVO'] += 1
        json.dump(out, open(OUT + '/%s.json' % key, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        stats[key] = dict(st); print(key, dict(st), flush=True)
    json.dump(ya, open(OUT + '/ya-esta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    json.dump(stats, open(OUT + '/stats.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
