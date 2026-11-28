# ESTADO v38-carga — carga rápida COMPLETA (sin publicar, sin push)

Rama `v38-carga` desde `d86a3a11` (v37). Worktree `/workspace/kl-v38-carga`. Ítem A4: `data/stones.json` (26,6 MB) se bajaba entero al abrir; en el teléfono tardaba (Carlos, 28-11-2026). Carlos aprobó terminarla y pasarla por las auditorías.
Reglas: sin push / publicar / `publicar.yml` (solo editado, nunca ejecutado); contador bloqueado (bwrap + `/workspace/v21-data/publish-hosts-block`, y las pruebas abortan kl-contador/workers.dev); `data/stones.json`, listas `*-added-*.json` y `data/align-v24.json` sin cambios (solo se leen; `split.py check` lo comprueba por sha256); nada borrado fuera del worktree; presupuesto de overlays 11.500 ms sin tocar.

## Qué hace
1. **Resumen** `data/v38/lite.json` (102 KB, 38 KB gzip): META, países (cuenta + encuadre), ciudades, columnas a0, índice de teselas, sha256 de las fuentes. Primeras columnas doradas enseguida.
2. **Puntos** `data/v38/points.json` (718 KB gzip): luz dorada de las 74.979 visibles en el orden de `VISIBLE` (deltas ×1e7; las 59 inexactas van exactas en `px`), luces de casa (1 cm), cuadros agrupados idénticos.
3. **Teselas** `data/v38/tiles/` (788; ≤2.500 placas de núcleo + búfer ~350 m; cada una con TODAS las entradas de align que tocan sus ids) e índice `data/v38/ids/NN.json` (64 trozos FNV-1a, id → tesela). Con zoom ≥ 12 se bajan las de la pantalla (+25 %) y el diseño se rehace con las MISMAS funciones de v37 (`buildStones` + `applyAlign`).
4. **Búsqueda sin bajar todo** `data/v38/search.json` (1,26 MB gzip; se baja al escribir): mismos resultados y estado que la carga completa, personas de Wikidata incluidas (columna `p` para excluir las que ya tienen placa). Enlaces `#s=<id>` y tocar una placa suelta del resumen → su tesela.
5. **Sin conexión**: botón opcional «Guardar el mapa para usarlo sin conexión (unos N MB)» en «Acerca de» (caché `kauffmann-offline-v38`, se conserva mientras dure la versión); sin guardar, las teselas visitadas quedan en caché (tope 300) y una zona no guardada avisa «Sin conexión: esta zona todavía no está guardada…». Sin red el mapa base no carga (igual que v37): búsqueda, fichas y lista sí. Textos es/de/en, `role=status aria-live`.
6. **Carga completa** (la de v37) solo para `?tiles=0` (vuelta atrás), `?vigil=1`/«Recordar a todos» y descargas GeoJSON/KML.
7. Versión **38** (`?v=38`, SW `kauffmann-v38-pages`; `lite.json` en el SHELL, resumen/índices protegidos del recorte).

## Comprobaciones (todas en run-all)
- `tests/v38/split.py check` (sin Chrome; también como paso de `publicar.yml`): fuentes sin cambios (sha256 de 17 archivos), 788 teselas + 64 ids regenerados idénticos byte a byte, puntos/búsqueda coherentes.
- `tests/v38-regen-check.py`: la carga completa vuelve a producir data/v38 idéntico (855 archivos).
- `tests/v38-parity-check.py`: TODA la base, tesela a tesela sola: 75.122 placas, 0 faltan, 0 sobran, 0 distintas (todos los campos salvo _t/_c/_gi, sin tolerancia) + 60 pantallas multitesela (112.075 comprobaciones, 0 distintas).
- Además (fuera de run-all): carga completa v38 (`?tiles=0`) vs v37 en vivo (worktree v37): las 75.122 placas con todos sus campos idénticas (sha256 24a8717c…) y volcado de referencia idéntico byte a byte.
- `tests/v38-tiles-ui-check.py`: vista inicial (a0–a3, puntos, cuadros, luces, países, ciudades, META, estado) igual; 14 búsquedas y 8 fichas con HTML idéntico; tocar placa suelta; columnas a zoom de calle (píxeles); sin conexión con y sin mapa guardado.
- Pruebas de toda la base pasan a `?tiles=0` (sidewalk, v21/v22 render y colocación, align, contraste, esquinas, texto, marcado, fotos/fechas, nombres). `v23-ux-and-perf`, atribución, fila/botones de países y ficha discrepante corren en modo rápido.

## Móvil (390×844 ×2, CPU ×4, gzip, mediana de 3) — v37 → v38
| | v37 | v38 |
|---|---|---|
| Datos al abrir | 6,43 MB | **0,76 MB** |
| Slow 4G: primeras columnas doradas | 61,9 s | **3,8 s** |
| Slow 4G: luz dorada (puntos) | 59,1 s | **26,1 s** |
| 4G: primeras columnas | 21,6 s | **1,7 s** |
| 4G: luz dorada | 18,8 s | **3,7 s** |
| Hilo bloqueado (4G) | 14,7 s | **3,6 s** (tarea máx. 1,4 s) |
| Acercarse a Colonia z14,5 | 0,8 s (ya bajado) | 1,8 s 4G / 5,3 s Slow 4G (+0,29 MB) |
Resultados: `/workspace/v24-data/preview-v38-carga/final/` (m-*.json, capturas v37/v38).

## Riesgos que quedan
- +36,7 MB de archivos generados en el repo (teselas); cualquier cambio de datos exige regenerar (split check/regen lo bloquean).
- La regeneración y su comprobación completa necesitan Chrome (`dump_reference.py`); en CI solo corre `split.py check`.
- «Recordar a todos», descargas y `?vigil=1` siguen bajando todo (como v37). El mapa 2D sigue cargando todo.
- Rehacer el diseño con ~10.000 placas cargadas cuesta ~1 s en móvil; memoria crece con lo visitado (no se descargan teselas).
- Sin conexión solo cubre lo visitado salvo que se guarde el mapa (~N MB indicado en el botón); primera visita sin conexión no tiene puntos (igual que v37 con stones.json).
- Encuadre al abrir y luz dorada en Slow 4G compiten con las teselas del mapa base.

## run-all oficial (REQUIRE_OAV=1, sin omisiones, contador bloqueado, caja en reposo)
`/workspace/v24-data/run-all-v38.log` (17:52–18:27 CET, sobre HEAD fce8fd85): `run-all: OK`, RUN_ALL_EXIT:0, 0 «omitido». Presupuesto overlays **2.113 ms** (límite 11.500, sin cambiar; v37: 10.509 ms). Paridad y regeneración incluidas (855 archivos idénticos; 75.122 placas idénticas).
