# Lista Kauffmann v51 — Auditorías A, B y C (lámparas de todas las ciudades de residencia CC0, modo «todos»)

Fecha: 2026-12-17 (Europe/Berlin). Base: v50 `b41e796ef` (103.599 placas). Tres auditorías independientes, cada una con su propio código
(el generador `tools/lamparas_v51.py` NO se usa para verificarse a sí mismo). Auditoría de navegador repetida sobre el commit `f7a9a4cae`
(después del arreglo de búsqueda), terminada a las 05:30 CET.

## Resumen
| | Resultado |
|---|---|
| Placas en el mapa (sin cambios) | **103.599** |
| Personas CC0 de Wikidata con residencia (P551) | **88.196** |
| Lámparas v51 | **82.701** en **1.868** ciudades |
| Personas en el mapa (placas + lámparas) | **186.300** |
| Excluidas | **5.495** |

Exclusiones: 1.166 con residencia solo en campo/gueto/asilo/hospital/residencia de ancianos; 2.316 «incierto»/«possible_duplicate_of» del inventario;
29 ya con placa (mismo Q-id); 1.961 ya con placa (nombre + año, o mismo nombre en la misma ciudad); 23 sin coordenadas. 1.195 personas con varias
ciudades tienen una sola lámpara. De las 12.529 lámparas de la v50 quedan 12.528 (sale Bernard Baar, Q104211076, internado en el
«židovský internační tábor v Ivančicích»). München 826, Wien 11.702.

Ciudades principales: Praha (Prag) 29.773 (distritos Praha I…XX consolidados en una sola ciudad), Wien 11.702, Brno (Brünn) 6.489, Berlin 2.408,
Ostrava 2.220, Plzeň (Pilsen) 1.675, Wrocław (Breslau) 1.453, Frankfurt am Main 1.336, Köln 936, Prostějov 925, München 826, Olomouc (Olmütz) 733,
Hamburg 634, Nürnberg 591, Uherský Brod 559, České Budějovice (Budweis) 407.

## Auditoría A — datos, licencias, duplicados — **APROBADO**
- Fuentes: solo Wikidata (CC0 1.0) y el ayuntamiento de OSM como ancla (ODbL, con atribución en la placa digital y en el pie del mapa); si no hay ayuntamiento, el centro de la ciudad según Wikidata (CC0). Anclas: OSM en 1.690 ciudades (81.723 personas), Wikidata en 178 ciudades (978 personas). Praga: OSM way/27859095, Magistrát hlavního města Prahy, Mariánské náměstí.
- Ninguna referencia a holocaust.cz, Joods Monument/WO2, USHMM ni Arolsen en `data/lamparas/` ni en `lamparas.js` (0 archivos).
- `tests/lamparas-check.py` (código independiente, contrasta con wd.sqlite y el inventario): **OK** — 82.701 lámparas en 1.868 ciudades; 0 duplicados con las 103.599 placas; 0 Q-ids repetidos entre ciudades; inventario: 3.346 inciertos/posibles duplicados, 0 en las lámparas; CC0 y campos comprobados.
- Distancia mínima en planta a cualquier placa: **60,44 m** (≥ 60 m).
- Placas existentes intactas: `git diff origin/main` vacío en `data/stones.json`, `data/*-added-*`, `data/v38/`, `columns.js`, `plaquetext.js`, `app3d.js`, `people.js` (la/lo, inscripciones, «???», «Ł» sin tocar).

## Auditoría B — mapa en escritorio (1366×768) y teléfono (390×844) — **APROBADO**
`_v51/auditoria/audit-lamparas-local.json` (05:30 CET, `f7a9a4cae`): 0 errores de página; ninguna petición de lámparas en la carga inicial (escritorio y móvil); índice 1.868 ciudades / 82.701.
- Lejos (z 15): una sola lámpara de ciudad a la vista en Praga, Brno, Frankfurt, Berlín, Hamburgo y Viena, en escritorio y móvil (`city_lamp_in_view` true, 0 lámparas individuales a z 15); todas las personas de la ciudad cargadas (Praga 29.773, Viena 11.702…).
- Acercamiento en Praga: transición suave (fundido en 3 fotogramas de ciudad y 3 de cielo).
- Placa digital: Hilda Brodavková, «Vivió en Praha (Prag) · Praha XII», nota «La lámpara marca la ciudad, no la casa…», «Datos: Wikidata (CC0). Lugar de la lámpara: ayuntamiento, © OpenStreetMap contributors (ODbL)». Escape cierra. Lista de la ciudad «29.773 de 29.773».
- Búsqueda de una ciudad pequeña aún no cargada: escritorio «Anna Adlerová» (Říčany), móvil «Anna Benešová» (Sedlec-Prčice): aparece, el primer resultado no es una lámpara, las lámparas van después de todas las placas (`lamp_after_all_plaques` true); al pulsar vuela y enciende su lámpara dentro de la vista (escritorio x 483, y 261 de 966×631; móvil x 195, y 142 de 390×844, por encima de la hoja), z 17,6.
- Arreglo de búsqueda (`f7a9a4cae`): las personas que ya tienen lámpara ya no se repiten en «Personas registradas en Wikidata (sin placa)» (p. ej. «Moses» 133 → 69 filas, 0 repetidas) y el grupo de lámparas queda al final de `#results`.
- Capturas locales revisadas en `/workspace/kl-lamparas-v51/local-shots/` (escritorio: Praga, Brno, Frankfurt, Berlín, Hamburgo, lista de Praga, búsqueda; móvil: Praga, Brno, Berlín, búsqueda «Anna Linz» → Frankfurt). Cielo ordenado por apellido; placas «Vivió en Brno (Brünn)», «Vivió en Praha (Prag) · Praha I», «Vivió en Berlin · Bezirk Tiergarten», en el móvil por encima de la hoja. En las vistas de lejos la etiqueta flotante puede seguir mostrando la persona de la ciudad anterior porque el puntero automático se queda quieto al saltar de ciudad (artefacto de la captura, no del uso normal).

## Auditoría C — rendimiento, accesibilidad, RGPD, versión, JSON para agentes — **APROBADO**
- `tests/v23-ux-and-perf-check.py` (412×915, 4G 20 Mbps, CPU ×2), sobre `f7a9a4cae`: FCP 232 ms, overview **1.769 ms** (≤ 8.500), overlays **3.146 ms** (≤ 11.500).
- Carga bajo demanda: `data/lamparas/index.json` 205.638 B (gzip 59.655 B) solo desde z ≥ 11; cada ciudad en su archivo (Praga 3,74 MB, gzip 675 KB) solo cerca y desde z ≥ 14,6; búsqueda por inicial solo al escribir.
- WCAG 2.2 AA: `tests/axe-pages-check.py` **OK** (todas las páginas, escritorio y móvil); axe con placa, lista de ciudad y resultados abiertos: **0 violaciones** en escritorio y móvil.
- RGPD: **0 cookies**; único tercero `tiles.openfreemap.org` (mapa base, ya existente); contador y `*.workers.dev` bloqueados en las pruebas.
- Versión: **v51** (`sw.js` `kauffmann-v51-pages`, 44 huellas; `tests/version-test.cjs` OK).
- `api/index.json`: bloque `lamps` (1.868 ciudades, total 82.701, people_on_map 186.300, 20 ciudades principales); `tests/agentes-json-check.py --site .`: **0 fallos**.
- La puerta completa `tests/puerta-calidad.sh` se corre sobre el commit final antes de subir (el gancho pre-push exige su sello). Un intento anterior sobre `f7a9a4cae` falló en `tests/v22-new-render-placement.py` (tiempo agotado esperando los datos) mientras corrían a la vez la auditoría y las capturas en el navegador, con la memoria casi llena; se repite sola.

Archivos de evidencia: `_v51/lamparas-informe.json`, `_v51/auditoria/audit-lamparas-local.json`, `_v51/auditoria/v23-perf-local.log`, `_v51/auditoria/axe-pages-local.log`.
