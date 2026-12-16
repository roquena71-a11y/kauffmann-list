"""v49: cifras de las pruebas y textos de licencias (LICENCIAS.md, llms.txt) para Kiel, Wesel, Moers y Krefeld. (§ = acento grave)"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
B = chr(96)
def q(s): return s.replace('§', B)
st = json.load(open('_v49/nuevos49/stats.json'))
p = 'tests/v24-align-check.py'; t = open(p, encoding='utf-8').read()
t = re.sub(r'N_DATA, N_VIS = \d+, \d+', 'N_DATA, N_VIS = 103599, 103598', t); open(p, 'w', encoding='utf-8').write(t)
p = 'tests/v38-parity-check.py'; t = open(p, encoding='utf-8').read()
t = t.replace('las 103.527 placas idénticas', 'las placas idénticas'); open(p, 'w', encoding='utf-8').write(t)
def dup(k): return sum(v for kk, v in st[k].items() if kk.startswith('ya_esta') or kk.startswith('retirado'))
sec = q('\n## Fuentes añadidas en v49\n\n' + '\n'.join([
 '- **Stolpersteine in Kiel (Landeshauptstadt Kiel / Stadtarchiv Kiel)** — CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Dataset: https://data.gov.de/suche/daten/stolpersteine-in-kiel (contacto: Stadtarchiv Kiel, Dr. Johannes Rosenplänter, stadtarchiv@kiel.de). Atribución: «Landeshauptstadt Kiel, Stadtarchiv Kiel, Stolpersteine in Kiel (CC BY 4.0)»; datos modificados: solo nombre, dirección, años, fecha de colocación, posición y enlace a la ficha. El WFS de ims.kiel.de estaba en mantenimiento el 14 y el 16-12-2026: se usó la copia íntegra del mismo recurso en el Internet Archive (2026-07-20). %d entidades; %d ya estaban en el mapa; **%d nuevas** en §data/kiel-added-20261216.json§ (familia §cc-by-4§). No se copian las biografías en PDF de kiel.de ni sus fotos.' % (st['kiel']['filas'], dup('kiel'), st['kiel']['NUEVO']),
 '- **Stolpersteine in Wesel (Stadt Wesel)** — §dl-de/zero-2-0§ (ISO 19139 del Geodatenkatalog Niederrhein, https://geodatenkatalog-niederrhein.de/trefferanzeige?docuuid=7d96b38d-768a-4c15-a8d4-933c9f6113f3). %d entidades; %d ya estaban; **%d nuevas** en §data/wesel-added-20261216.json§ (familia §dl-de-zero§).' % (st['wesel']['filas'], dup('wesel'), st['wesel']['NUEVO']),
 '- **Moers (Stadt Moers, Geodatenkatalog Niederrhein, §dl-de/zero-2-0§)** — conjunto releído el 2026-12-16 (https://geodatenkatalog-niederrhein.de/trefferanzeige?docuuid=a6096575-73d5-4850-a32f-37f120977a3a): %d entidades; **%d nuevas** añadidas a §data/moers-added-20261121.json§ (una es Helene Coppel *1889, retirada por error en la limpieza v48 como duplicado de su madre).' % (st['moers']['filas'], st['moers']['NUEVO']),
 '- **Krefeld (Stadt Krefeld, Geodatenkatalog Niederrhein, §dl-de/zero-2-0§)** — releído el 2026-12-16: %d entidades; **%d nuevas** añadidas a §data/krefeld-added-20261121.json§.' % (st['krefeld']['filas'], st['krefeld']['NUEVO']),
 '- **Xanten** (%d entidades) y **Erkrath** (%d) releídos el 2026-12-16 (§dl-de/zero-2-0§): 0 nuevas. **Bottrop** no se importa: su ficha dice «Nutzung der Daten nur nach Rücksprache mit dem Dateneigentümer» (no es licencia abierta).' % (st['xanten']['filas'], st['erkrath']['filas']),
]) + '\n')
p = 'LICENCIAS.md'; t = open(p, encoding='utf-8').read()
if '## Fuentes añadidas en v49' not in t:
    i = t.find('\n## Fuentes con permiso escrito')
    t = t[:i] + '\n' + sec.rstrip('\n') + '\n' + t[i:]
    open(p, 'w', encoding='utf-8').write(t)
p = 'llms.txt'; t = open(p, encoding='utf-8').read()
if 'kiel-added' not in t:
    t = t.replace(q('§data/madrid-added-*.json§, '), q('§data/madrid-added-*.json§, §data/kiel-added-*.json§, '), 1)
    t = re.sub(r'(Ayuntamiento de Madrid[^\n;]*?\))', lambda m: m.group(1) + '; Landeshauptstadt Kiel / Stadtarchiv Kiel (CC BY 4.0, https://data.gov.de/suche/daten/stolpersteine-in-kiel)', t, count=1)
if 'wesel-added' not in t:
    m = re.search(q(r'\n- §api/v1/dl-de-zero/§[^\n]*'), t)
    if m:
        line = m.group(0)
        new = line.replace(q('§api/v1/dl-de-zero/§'), q('§api/v1/dl-de-zero/§, §data/wesel-added-*.json§'), 1)
        t = t.replace(line, new.rstrip() + ' Stadt Wesel (dl-de/zero-2-0, Geodatenkatalog Niederrhein).', 1)
    else: print('AVISO: sin línea dl-de-zero en llms.txt')
open(p, 'w', encoding='utf-8').write(t)
print('ok')
