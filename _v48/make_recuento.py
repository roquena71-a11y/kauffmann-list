import json, collections, time, os
D = os.path.dirname(os.path.abspath(__file__))
fil = json.load(open(D + '/wp-filas.json')); new = json.load(open(D + '/../data/wp47-added-20261206.json'))['stones']; nc = json.load(open(D + '/wp-sin-coord.json'))
pages = collections.Counter(k.split(':')[0] for k in fil['pages']); rows = collections.Counter(r['wp'].split(':')[0] for r in fil['rows'])
co = collections.Counter(r['wp'].split(':')[0] for r in fil['rows'] if 'la' in r)
nl = collections.Counter(r['wp'].split(':')[0] for r in new); ncl = collections.Counter(r['wp'].split(':')[0] for r in nc)
bycc = collections.Counter(r['cc'] for r in new); BASE = 75476
o = ['# Wikipedia «Liste der Stolpersteine …» — recuento (v47 local, sin publicar)', '',
     'Fecha: %s (Berlín). Fuente: API MediaWiki (wikitext), CC BY-SA 4.0. Ninguna versión anterior añadió placas desde estas listas: en v25 solo se usaron como texto (data/bio, 253 artículos de de.wikipedia, para 4.038 placas que ya existían).' % time.strftime('%Y-%m-%d %H:%M'), '',
     'Placas antes: **75.476**.', '',
     '| Wikipedia | Artículos | Filas leídas | Con coordenadas | Nuevas con coordenadas (tras dedupe) | Nuevas sin coordenadas (habría que geocodificar) |', '|---|---|---|---|---|---|']
for l in ['de', 'nl', 'cs', 'it', 'en', 'fr', 'hu']: o.append('| %s | %d | %d | %d | %d | %d |' % (l, pages[l], rows[l], co[l], nl[l], ncl[l]))
o.append('| **Total** | %d | %d | %d | **%d** | %d |' % (sum(pages.values()), sum(rows.values()), sum(co.values()), len(new), len(nc)))
o += ['', 'sk y pl: no hay artículos de lista. hu: solo galerías sin coordenadas (0 filas). fr: 2 artículos sin coordenadas.', '', '## Nuevas con coordenadas por país', '', '| País | Nuevas |', '|---|---|']
for c, n in bycc.most_common(): o.append('| %s | %d |' % (c, n))
o += ['', 'Deduplicado contra las 75.476 placas: misma foto de Commons, nombre + 30 m, nombre completo a ≤300 m, nombre + dirección, nombre + calle; y entre artículos/idiomas (nombre a ≤300 m). Filtrados: nombres que no son de persona, coordenadas fuera del país.', '',
      'Total con ellas: %s + %s = **%s**; faltan **%s** para 100.000.' % (f'{BASE:,}'.replace(',', '.'), f'{len(new):,}'.replace(',', '.'), f'{BASE+len(new):,}'.replace(',', '.'), f'{100000-BASE-len(new):,}'.replace(',', '.')),
      'Las %s filas sin coordenadas (sobre todo Berlín y Países Bajos) solo se deduplicaron por nombre + calle: es un máximo, no una cifra real; habría que geocodificarlas (Nominatim, 1 petición/s, unas 6 h) y volver a deduplicar.' % f'{len(nc):,}'.replace(',', '.'), '', 'Detalle por motivo: `_v47/wp-stats.json`.']
open(D + '/wikipedia-recuento.md', 'w').write('\n'.join(o) + '\n'); print('\n'.join(o))
