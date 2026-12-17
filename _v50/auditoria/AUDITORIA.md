# Lista Kauffmann v50 — Auditorías A, B y C (lámparas de München y Wien, modo «todos»)

Fecha: 2026-12-17 (Europe/Berlin). Base: v49 `83b026d36` (103.599 placas). Tres auditorías independientes, cada una con su propio código
(el generador `tools/lamparas_v50.py` NO se usa para verificarse a sí mismo).

## Resumen
| | Resultado |
|---|---|
| Placas en el mapa (sin cambios) | **103.599** |
| Lámparas nuevas München | **827** |
| Lámparas nuevas Wien | **11.702** |
| Total lámparas | **12.529** |
| Personas en el mapa (placas + lámparas) | **116.128** |
| Excluidas | **418** (München 27, Wien 391) |

Exclusiones (personas CC0 de Wikidata con P551 = la ciudad): München 854 → 827: 6 con residencia en campo/asilo además de la ciudad
(5 × Judenlager Milbertshofen, 1 × Heil- und Pflegeanstalt Eglfing-Haar), 17 «incierto»/«possible_duplicate_of» en
`inventario-sin-placa.csv`, 3 ya con placa (nombre + año), 1 con residencia también en Wien (queda solo en Wien, una lámpara).
Wien 12.093 → 11.702: 67 «incierto», 324 ya con placa (248 nombre + año; 76 mismo nombre en Wien y placa sin año, excluidas por prudencia).

## Auditoría A — datos, licencias, duplicados — **APROBADO**
- Fuentes: solo Wikidata (CC0 1.0: Q-id, nombre, fechas) y el ayuntamiento de OSM (relation 147095 Neues Rathaus, relation 11101 Wiener Rathaus; ODbL, con atribución en `meta.licencia`, en la placa digital y en el pie del mapa). Ninguna referencia a holocaust.cz, Joods Monument/WO2, USHMM ni Arolsen en `data/lamparas-*.json` ni en `lamparas.js`. (La excepción del prototipo basada en holocaust.cz se eliminó: esas 3 personas quedan excluidas.)
- Duplicados contra las 103.599 placas, con código independiente (`tests/lamparas-check.py`, haversine y otra normalización): nombre completo + año = **0**; nombre + apellido (sin «Israel/Sara») + año = **0**; Q-id en datos de placas = **0**.
- Fugas: «incierto» del inventario = **0**; personas de campo/gueto/asilo = **0**; excluidas por el generador presentes = **0**; Q-ids repetidos entre ciudades = **0**.
- Distancia mínima en planta a cualquier placa (posición de datos y de dibujo, 304.781 posiciones): Wien **60,44 m**, München **333,88 m** (≥ 60 m).
- Placas existentes intactas: `git diff 83b026d36` vacío en `data/stones.json`, `data/*-added-*`, `data/v38/`, `columns.js`, `plaquetext.js`, `app3d.js` (la/lo, inscripciones, «???», «Ł», columnas cuadradas y doradas sin tocar).
- Formato: cada lámpara solo `id, n, b, d, la, lo, h`; `meta.n` = número real; 24 anillos München (radio 40–224 m), 71 anillos Wien (40–600 m), 8 m entre lámparas, a 100 m de altura.

## Auditoría B — mapa en escritorio (1366×768) y teléfono (390×844) — **APROBADO**
Capturas en `/workspace/kl-lamparas-v50/local/` (navegador real, contador bloqueado, 0 errores de página):
- Vista de lejos (z 15): una sola lámpara de la ciudad sobre el ayuntamiento (Wien y München) — `final-escritorio-*-01-ciudad-una-lampara.png`, `local-movil-*-01-*.png`.
- Transición z 16,5 (`local-transicion-z15.9…z17.5.png`): el cielo aparece con tamaño y brillo continuos (smoothstep) entre z 16,1 y 16,9; la lámpara de la ciudad se encoge y se apaga entre z 16,6 y 17,3; la lámpara de la ciudad mantiene ~50 px de radio de forma continua (sin saltos al soltar). Sin animaciones nuevas.
- De cerca (z 17,4) cielo ordenado por apellido; muy cerca (z 18,6) como mucho 6 nombres sin solaparse (p. ej. Wien: Aptowitzer, Atlas, Baar, Ballner, Bass, Berdach).
- Pasar el ratón / primer toque: nombre, fechas y «Vivió en Wien/München»; clic / segundo toque: placa digital con «Vivió en …» (DE «Wohnte in …») y la nota «La lámpara marca la ciudad, no la casa». Escape cierra y devuelve el foco.
- Teléfono: la placa va por encima de la hoja inferior (corregido en v50) y el vuelo desde la búsqueda deja la lámpara por encima de la hoja (Hermine Bulling: x 195, y 142 de 390×844).
- Búsqueda: la caja del sitio encuentra a las personas de las lámparas (grupo «Lámparas…»), suma el número a «N resultados» (singular correcto), y al pulsar vuela a su lámpara, que se agranda con su nombre (escritorio: Netti Anna Holzer; móvil: Sofie Landmann).
- En escritorio la placa ya no tapa los botones de zoom (antes daba `target-size` en axe).
- ≥ 60 m de toda placa: comprobado en datos (Auditoría A).

## Auditoría C — rendimiento, accesibilidad, RGPD, versión, JSON para agentes — **APROBADO**
- `tests/v23-ux-and-perf-check.py` (412×915, 4G 20 Mbps, CPU ×2): overview **1.651 ms** (≤ 8.500), overlays **3.102 ms** (≤ 11.500), FCP 216 ms.
- Las lámparas no pesan en la carga general: `data/lamparas-wien.json` (1,31 MB) y `data/lamparas-muenchen.json` (95,7 KB) solo se piden cerca de cada ciudad o al buscar.
- WCAG 2.2 AA: `tests/axe-pages-check.py` OK (todas las páginas, escritorio y teléfono); axe con la placa, la lista de la ciudad y los resultados abiertos: **0 violaciones** en escritorio y teléfono (incompletos revisados a mano: contraste sobre el lienzo WebGL y nombre accesible de botones que contienen el texto visible).
- RGPD: **0 cookies**, **0 rastreadores**; único tercero = `tiles.openfreemap.org` (mapa base, ya existente); 0 peticiones al contador (bloqueado en las pruebas).
- Versión: `tests/bump-version.py` → **v50** (`sw.js` `kauffmann-v50-pages`, `?v=50`, 44 huellas; `tests/version-test.cjs` OK).
- `api/index.json`: nuevo bloque `lamps` (München 827, Wien 11.702, total 12.529, people_on_map 116.128) y sha256 de los dos archivos de lámparas; `tests/agentes-json-check.py --site .`: 0 fallos.
- Puerta permanente ampliada: `lamparas.js` entra en eslint/node --check y `tests/lamparas-check.py` en `run-all.sh`. La puerta completa `tests/puerta-calidad.sh` se corre sobre este mismo commit antes de subir (el gancho pre-push exige su sello).

Archivos de evidencia: `_v50/lamparas-informe.json`, `_v50/auditoria/audit-lamparas-local.json`, `_v50/auditoria/v23-perf-local.log`, `_v50/auditoria/axe-pages-local.log`.

## Revisión tras el primer intento de puerta (01:28 CET)
- La puerta sobre `4d07433ff` falló en `tests/attribution-check.py`: buscaba «Moses» y pulsaba el primer `#results button`; las lámparas se insertaban al principio de la lista, así que el primer botón era una lámpara y no se abría la ficha de placa `#detail`. (Un intento anterior falló solo porque el puerto 8899 estaba ocupado por otro proceso ajeno; se repitió con otros puertos.)
- Arreglo: en `lamparas.js` el grupo «Lámparas…» se añade al final de `#results` (`beforeend`), así los resultados de placas del sitio conservan su orden y el primer resultado sigue siendo una placa. Huella actualizada con `python3 tests/bump-version.py --sync` (sigue v50).
- Repetido: `tests/attribution-check.py` OK (7 tamaños, ficha cerrada y abierta, axe 0); `tests/lamparas-check.py` OK (12.529 lámparas, 0 duplicados, ≥ 60 m); `tests/version-test.cjs` OK; `tests/agentes-json-check.py --site .` 0 fallos.
- Auditoría B/C repetida (`audit-lamparas-local-fix-orden.json`): axe 0 violaciones en escritorio y teléfono (placa, lista, resultados); 0 cookies; único tercero `tiles.openfreemap.org`; 0 errores de página; búsqueda «Hermine Bulling» 2 resultados, vuela a su lámpara (escritorio x 483 y 261 de 966×631; móvil x 195 y 142 de 390×844, por encima de la hoja); Escape cierra la placa. Capturas nuevas en `/workspace/kl-lamparas-v50/local-fix/` revisadas (placa móvil por encima de la hoja, lámpara de ciudad de München, resultados de búsqueda).
- Auditorías A, B y C siguen **APROBADO** con este arreglo.
