#!/usr/bin/env python3
"""v49: escribe las altas de _v49/nuevos49/<key>.json en su archivo de datos (data/<x>-added-*.json) y deja la lista de ids en
_v49/altas/v49.json (para colocar con place49.py y para la auditoría A de recuento). Idempotente: no repite ids ya escritos."""
import json, os, sys, collections, time
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D); sys.path.insert(0, D)
import fuentes49
DAY = '2026-12-16'
def main():
    alt = {}
    for key, cfg in fuentes49.SRC.items():
        recs = json.load(open(D + '/nuevos49/%s.json' % key, encoding='utf-8'))
        p = ROOT + '/' + cfg['archivo']
        raw0 = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if raw0 is not None: j = json.loads(raw0)
        else:
            if not recs: continue
            j = {'meta': {'generated': '%sT00:00:00+01:00' % DAY, 'count': 0, 'license': cfg['licencia'], 'license_url': cfg['licencia_url'],
                          'attribution': [cfg['atribucion']], 'source_url': cfg['url'], 'data_url': cfg['origen'], 'countries': {},
                          'note': 'Placas añadidas en v49. Solo las que no estaban ya en el mapa (dedupe común _v48/dupes.py + revisión manual _v49/revision-manual.json). Solo campos de la fuente (nombre, dirección, años, fecha de colocación, enlace a la ficha de la ciudad); sin biografías ni fotos; coordenadas de la fuente sin tocar.'},
                 'stones': []}
            if cfg.get('copia'): j['meta']['data_copy_used'] = cfg['copia']
            if cfg.get('contacto'): j['meta']['contact'] = cfg['contacto']
        have = {s['id'] for s in j['stones']}; add = [r for r in recs if r['id'] not in have]
        alt[key] = sorted(r['id'] for r in recs)
        if not add: print(key, 'sin altas nuevas'); continue
        j['stones'] += add; m = j['meta']
        m['count'] = len(j['stones'])
        if 'countries' in m: m['countries'] = dict(sorted(collections.Counter(s.get('cc') or 'DE' for s in j['stones']).items()))
        if add and have:
            m.setdefault('added_later', []).append({'date': DAY, 'records': len(add), 'source_url': cfg['url'], 'data_url': cfg['origen'],
                'method': '_v49 (build49.py): conjunto abierto releído del Geodatenkatalog Niederrhein (dl-de/zero-2-0 según su ISO 19139); dedupe común _v48/dupes.py contra todo el mapa + revisión manual'})
        if raw0 is not None and raw0.startswith('{\n'):   # se respeta el formato del archivo existente
            ind = len(raw0.split('\n')[1]) - len(raw0.split('\n')[1].lstrip(' '))
            txt = json.dumps(j, ensure_ascii=False, indent=ind) + ('\n' if raw0.endswith('\n') else '')
        else: txt = json.dumps(j, ensure_ascii=False, separators=(',', ':'))
        open(p, 'w', encoding='utf-8').write(txt)
        print(key, cfg['archivo'], '+%d' % len(add), 'total', m['count'])
    os.makedirs(D + '/altas', exist_ok=True)
    json.dump(alt, open(D + '/altas/v49.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('altas v49', sum(len(v) for v in alt.values()))
if __name__ == '__main__': main()
