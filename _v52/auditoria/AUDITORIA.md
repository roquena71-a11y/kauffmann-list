# Lista Kauffmann v52 — Auditorías A, B y C (lámparas «Vivió en» + «Nació en», Wikidata CC0 actualizado)

Fecha: 2026-12-17 (Europe/Berlin). Base: v51 `6913d44e2` (103.599 placas, 82.701 lámparas en 1.868 ciudades). Commit auditado: `47c7e0696` (rama `v52-lamparas`).
Auditoría de navegador (pasada 4, después del ajuste del guion de prueba para no elegir un nombre repetido más de 12 veces, que la búsqueda recorta a 12 lámparas), terminada a las 09:33 CET.

## Resumen
| | Resultado |
|---|---|
| Placas en el mapa (sin cambios) | **103.599** |
| Lámparas v52 (CC0) | **92.057** en **2.824** ciudades |
| — de residencia («Vivió en») | **83.247** |
| — de ciudad de nacimiento («Nació en», solo si Wikidata no da residencia) | **8.810** |
| Personas en el mapa (placas + lámparas) | **195.656** |
| Ítems nuevos de Wikidata descargados hoy | **4.269** |

## Auditoría A — datos, licencias, duplicados — **APROBADO**
- Fuentes: solo Wikidata (CC0 1.0) y el ayuntamiento de OSM como ancla (ODbL, con atribución en la placa digital); si no hay ayuntamiento, el centro de la ciudad según Wikidata (CC0). Anclas: OSM en 2.492 ciudades, Wikidata en 332 ciudades.
- Ninguna referencia a holocaust.cz, Joods Monument/WO2, USHMM ni Arolsen en `data/lamparas/` ni en `lamparas.js` (0 archivos).
- `tests/lamparas-check.py` (código independiente, contrasta con wd.sqlite, wd-nuevos.sqlite y el inventario): **OK** — 92.057 lámparas en 2.824 ciudades (8.810 de nacimiento); 0 duplicados con las 103.599 placas; 0 Q-ids repetidos entre ciudades; inventario: 3.346 inciertos/posibles duplicados, 0 en las lámparas; CC0 y campos comprobados.
- Suma del índice: 92.057 = 83.247 de residencia + 8.810 de nacimiento; 1.441 ciudades tienen alguna lámpara de nacimiento y 959 solo tienen lámparas de nacimiento.
- Distancia mínima en planta a cualquier placa: **60,44 m** (≥ 60 m).
- Placas existentes intactas: `git diff origin/main` vacío en `data/stones.json`, `data/*-added-*`, `data/v38/`, `columns.js`, `plaquetext.js`, `app3d.js`, `people.js`.
- Exclusiones conservadoras (`_v52/lamparas-informe.json`, personas de residencia en Wikidata 88.829; candidatas de nacimiento 10.173):
  - Residencia: 1.167 campos/guetos/asilos/hospitales; 2.532 inciertos/posibles duplicados; 2.401 ya con placa (nombre + año); 62 ya con placa (mismo Q-id); 23 sin coordenadas; 25 fuera de Europa.
  - Nacimiento: 9 campos; 171 sin lugar; 34 Westerbork; 176 fallecidos en 1946 o después; 209 ya en la lista (residencia o placa); 21 sin nombre; 74 duplicados por nombre con otra lámpara; 6 duplicados internos; 35 fuera de Europa.
  - 1.201 personas con varias ciudades de residencia tienen una sola lámpara; 28 ciudades fusionadas.
- Nombres húngaros corregidos: en v51 salían en checo/polaco («Budapešť (Budapest)», «Segedyn (Szeged)», «Debreczyn (Debrecen)»); ahora Budapest 73, Szeged 8, Debrecen 3, Győr 4, Pécs 2, Miskolc 1. Ninguna ciudad con etiqueta vacía.

## Auditoría B — mapa en escritorio (1366×768) y teléfono (390×844), es/de/en — **APROBADO**
`_v52/auditoria/audit-local-4.json`: **0 errores de página, 0 errores de consola**; ninguna petición de lámparas en la carga inicial (escritorio y móvil); índice 2.824 ciudades / 92.057.
- Lejos (z 15): una sola lámpara de ciudad a la vista en Praga (29.872), Brno (6.530), Frankfurt (1.448), Berlín (3.213), Hamburgo (697) y Viena (13.324), en escritorio y móvil (`city_lamp_in_view` true, 0 lámparas individuales a z 15); todas las personas cargadas.
- Acercamiento en Praga: transición suave (fundido en 3 fotogramas de cielo; 1 de ciudad en escritorio, 3 en móvil).
- Placa de residencia: Rudolf Brod, «Vivió en Praha (Prag) · Praha I», nota «La lámpara marca la ciudad, no la casa…», «Datos: Wikidata (CC0). Lugar de la lámpara: ayuntamiento, © OpenStreetMap contributors (ODbL)». Escape cierra. Lista de Praga «29.872 de 29.872».
- Placa de nacimiento (Berlín, 804 lámparas de nacimiento): Fritz Rothstein (Rothschild), «Nació en Berlin», nota «La lámpara marca su ciudad de nacimiento, no su casa: Wikidata no da dónde vivió esta persona, solo dónde nació…». Lista de Berlín: «3.213 personas … 2.409 vivieron en Berlin y 804 nacieron allí», «3.213 de 3.213».
- Búsqueda de una ciudad pequeña aún no cargada: escritorio «Alfred Eisler» (Bechyně), móvil «Anna Alferiová» (Kostelec nad Černými lesy): aparece, las lámparas van después de todas las placas; al pulsar vuela y enciende su lámpara dentro de la vista (escritorio x 483, y 261 de 966×631; móvil x 195, y 142 de 390×844), z 17,6.
- Búsqueda de una persona con lámpara de nacimiento: escritorio «Gisela Österreicherová» → «Nació en Žďár nad Sázavou · su lámpara en el cielo sobre el ayuntamiento»; móvil «Elsa Poppert» → «Nació en Herne · …»; al pulsar se enciende su lámpara.
- Idiomas (`_v52/auditoria/lang-cards.json`, Berlín, escritorio y móvil): es «Nació en Berlin» / «Vivió en Berlin · Tempelhof-Schöneberg»; de «Geboren in Berlin» / «Wohnte in Berlin · Tempelhof-Schöneberg»; en «Born in Berlin» / «Lived in Berlin · Tempelhof-Schöneberg»; notas traducidas; **0 errores, 0 cookies** en las 6 combinaciones.
- Ajuste del guion de prueba (`_v52/tools/audit_lamparas_v52.py`): la pasada 2 falló porque eligió «Richard Kohn», nombre repetido en 15 lámparas que queda fuera de las 12 que muestra la búsqueda; ahora elige un nombre que coincide con ≤ 12 lámparas. No es un fallo del sitio.

## Auditoría C — rendimiento, accesibilidad, RGPD, versión, JSON para agentes — **APROBADO**
- `tests/v23-ux-and-perf-check.py` (412×915, 4G 20 Mbps, CPU ×2) contra el servidor local: FCP 196 ms, DCL 1.255 ms, overview **1.710 ms** (≤ 8.500), overlays **3.954 ms** (≤ 11.500), vis 4.421 ms, street zoom 7/900 ms. UX v23 OK.
- WCAG 2.2 AA: `tests/axe-pages-check.py` **OK** (todas las páginas, escritorio y móvil; la única violación contada, «target-size» en `2d/` móvil, es la excepción «equivalente» de WCAG 2.5.8 ya admitida en ALLOW, igual que en v51). axe con placa de residencia, placa de nacimiento, lista de ciudad y resultados abiertos: **0 violaciones** en escritorio y móvil.
- RGPD: **0 cookies**; único tercero `tiles.openfreemap.org` (mapa base, ya existente); contador y `*.workers.dev` bloqueados en las pruebas.
- Versión: **v52** (`sw.js` `kauffmann-v52-pages`; puerta rápida: «versión única v52 … 44 huellas al día»).
- `api/index.json`: bloque `lamps` (cities 2.824, total 92.057, residence 83.247, birth_town 8.810, people_on_map 195.656).
- Puerta rápida `PUERTA RÁPIDA: OK` (lint, HTML, 5.574 archivos de la API, simuladores 20/20). La puerta completa `tests/puerta-calidad.sh` se corre sobre el commit final antes de subir (el gancho pre-push exige su sello).

Archivos de evidencia: `_v52/lamparas-informe.json`, `_v52/auditoria/audit-local-4.json`, `_v52/auditoria/lang-cards.json`, `_v52/auditoria/v23-perf-local.log`, `_v52/auditoria/axe-pages-local.log`.


## Puerta completa — fallo detectado y corregido (17-12-2026)
- La primera corrida de `tests/puerta-calidad.sh` sobre `0d37dd654` falló solo en `tests/v38-tiles-ui-check.py`: «ficha distinta: start Q44430510» (Berthold Nordon, Thomasiusstraße 15, Berlín-Moabit; placa real, no una lámpara).
- Causa: en la carga rápida, un enlace `#s=` abierto en frío pintaba la ficha y DESPUÉS pedía el índice de biografías, el paquete de Berlín (3,4 MB), los créditos de fotos y los sidecars, uno tras otro. Durante ~1,2 s la ficha quedaba a medio pintar (sin «Nacimiento: 1863 según la inscripción», pie de foto genérico, «…» en lugar de «Su historia» y sin el enlace a la biografía de Stolpersteine in Berlin). Con la máquina cargada (puerta completa), la prueba comparaba esa ficha incompleta. Pasaba sola; no lo causan las lámparas ni cambia ningún dato.
- Arreglo (`app3d.js`): (1) en `#s=` en frío, el índice de biografías y los sidecars se piden a la vez que la tesela y, al llegar la tesela, el paquete de su ciudad y los créditos de foto antes de pintar; (2) `#detail` lleva `data-ready="1"` cuando historia, fechas de la inscripción y pie de foto ya están pintados (`loadStory` y `paintPhotoCredit` devuelven su promesa).
- Prueba (`tests/v38-tiles-ui-check.py`): más estricta, no más débil — compara la ficha COMPLETA (espera `data-ready="1"` en ambos modos, hasta 60 s; si no llega, falla «ficha incompleta»). Las 8 fichas comparadas siguen siendo las mismas.
- Verificado: `v38-tiles-ui-check.py` OK en directo; ficha de Q44430510 idéntica en carga rápida y completa. Ninguna placa ni lámpara cambia.
