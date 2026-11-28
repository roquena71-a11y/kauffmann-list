# ESTADO v38-carga — PROTOTIPO (solo plan + vista previa; nada publicado, sin push)

Rama `v38-carga` desde `d86a3a11` (v37 en vivo). Worktree `/workspace/kl-v38-carga`. Encargo: ítem A4 de la auditoría (`data/stones.json`, 26,6 MB, se baja entero al abrir). Carlos (28-11-2026): «se tarda en el teléfono, en el ordenador es bastante rápido».
Reglas respetadas: sin push/publicar/`publicar.yml`; contador bloqueado (bwrap + `/workspace/v21-data/publish-hosts-block`; nunca se pidió `*.workers.dev`); `data/stones.json` y listas municipales solo se LEEN (sin cambios; `git status` solo muestra app3d.js, index.html, mapui.js, sw.js + tools-v38/ + este archivo); nada borrado fuera del worktree nuevo.

## 1 · Qué cuesta hoy (v37) — medido
Chrome emulando móvil (390×844, x2), CPU ×4, caché desactivada, servidor local con gzip (como GitHub Pages), mediana de 3 ejecuciones. «Primeros puntos» = las columnas a0 ya dibujadas (`queryRenderedFeatures`).
- Transferido por la red: `stones.json` **5,59 MB gzip** (26,6 MB al descomprimir) + 15 listas municipales ~0,8 MB → **6,4 MB de datos** (+0,5 MB de app, ~0,9 MB de teselas del mapa base).
- Slow 4G (1,6 Mbit/s, 150 ms): primeros puntos a los **62,5 s**; datos listos a los 51 s; hilo principal bloqueado 15,4 s (tarea más larga 7,1 s).
- 4G típico (9 Mbit/s, 60 ms): primeros puntos a los **21,7 s**; datos a los 10,6 s; hilo bloqueado 14,9 s.
- Causa en 4G: ya no es la descarga sino la CPU del móvil: `JSON.parse` de 26 MB + fusión de duplicados/diseño de columnas/índice de búsqueda sobre 75.122 placas (perfil: dedupe.js `fold`/`nameInInscription`, `norm`, `addrKey`, `buildStones`, `ensureSearchIndex` ≈ 5–6 s de los 12 s de CPU en x4). En el ordenador esto dura <1 s: por eso allí «es rápido».

## 2 · Diseño
1. **Resumen ligero** `data/v38/overview.json` (≈0,73 MB gzip): puntos de dibujo de las 74.979 placas visibles (mismo orden que `VISIBLE`, enteros ×1e7 en deltas), luces de casa (28.929 grupos), países con cuenta y encuadre, ciudades con cuenta, META y el índice de teselas. Con él se pintan luz dorada, columnas a0–a3 y cuadros agrupados SIN bajar ninguna ficha. Se generaliza de lo que el cliente v37 calcula hoy (`tools-v38/dump_reference.py`), así que la vista inicial es idéntica (comprobado en captura).
2. **Teselas por zona** `data/v38/tiles/tNNNN.json` (788; cuadrícula de a0 subdividida hasta ≤2.500 placas; mediana 1,5 KB gzip, máx. 318 KB): las MISMAS placas (objetos sin tocar) + `ix` (posición original, para conservar el orden), `added` (las de listas municipales) y las entradas de `align-v24.json` de esa zona. Cada tesela lleva un búfer de ~350 m (el cliente descarta ids repetidos): +20 % de placas duplicadas en total.
3. **Cliente**: con zoom ≥ 12 baja las teselas que tocan la pantalla (+25 %), las más cercanas primero (máx. 40 por vez), y rehace el diseño con las mismas funciones de hoy (`buildStones` + `applyAlign`) sobre copias limpias del conjunto cargado. Capas, columnas cuadradas doradas, fichas y 2D no cambian.
4. **Carga completa** (la de hoy, `stones.json`) solo cuando hace falta: búsqueda, «Recordar a todos», descargas GeoJSON/KML, enlaces `#s=`, `?q=`, `?vigil=1`, `?tiles=0` (también sirve de vuelta atrás).
5. **SW/offline**: `overview.json` en el SHELL y protegido del recorte; las teselas visitadas se guardan con el tope actual (40). Pendiente: botón opcional «guardar sin conexión».
6. Presupuesto de overlays 11.500 ms: sin cambios (el prototipo no lo sube, ver §3).

## 3 · Prototipo — medido (misma emulación, mediana de 3)
| | v37 hoy | prototipo | 
|---|---|---|
| Datos al abrir | 6,4 MB | **0,73 MB** |
| Slow 4G: primeros puntos | 62,5 s | **22,1 s** (14,7 s con resumen ordenado; ver nota) |
| 4G típico: primeros puntos | 21,7 s | **3,9 s** |
| Hilo bloqueado al abrir (4G) | 14,9 s | **3,9 s** |
| Acercarse a Colonia (z14,5): datos extra | 0 (ya bajados) | **0,29 MB**, 1,75 s en 4G / 5,3 s en Slow 4G |
| Presupuesto overlays (`v23` adaptado, 4G-20Mbps, CPU×2, sin carga de la máquina) | 10.509 ms (run-all v37) | **2.423–2.476 ms** |
| Zoom de calle en Berlín (z16,5) | — | pinta en 0,9 s incluida la tesela |
Nota: ordenar los puntos del resumen por zona lo deja en 0,53 MB y 14,7 s, pero MapLibre agrupa los cuadros según el orden y salían cuadros distintos a los de hoy; se mantiene el orden original (+0,2 MB). Mejora prevista (no hecha): un resumen mini (solo a0 + países, ~60 KB) para pintar lo primero en ~8–10 s en Slow 4G (estimación, no medida).
Paridad con la carga completa: en 4 sitios (Berlín, Colonia, Dublín, un pueblo; 711 placas en pantalla) **0 diferencias** en posición de dibujo, rumbo y fusión de duplicados frente al volcado de referencia (`tools-v38/parity_check.py`). Falta la comprobación de TODA la base.
Coste de rehacer el diseño con ~10.000 placas cargadas (Berlín z12): ~1 s en móvil x4 (bloquea el hilo); memoria JS ~90–110 MB.

## 4 · Lo que el prototipo NO hace todavía
- Búsqueda/permalink/«Recordar a todos»/descargas siguen bajando todo (como v37) la primera vez que se usan.
- Un cuadro suelto del mapa (placa sola) no trae id: al tocarlo acerca el zoom y la ficha se abre al tocar la columna.
- Sin botón de uso sin conexión; sin versión nueva de ?v=; tests de run-all sin adaptar (`v23-ux-and-perf-check.py` espera `VISIBLE>74000`: el prototipo usa una copia `tools-v38/v38-budget-check.py`).
- `data/v38/` (36 MB) es generado y NO está en git en este commit; se regenera con `tools-v38/dump_reference.py` + `build_split.py`.

## 5 · Cómo reproducir
`python3 tools-v38/serve.py <dir> <puerto>` (gzip como Pages) · `dump_reference.py BASE out.json` (volcado de lo que calcula v37) · `build_split.py out.json` · `measure.py BASE slow4g|4g RUNS out.json` · `shots.py BASE etiqueta outdir` · `parity_check.py BASE` · `ingest_cost.py`. Todo dentro de `bwrap … --ro-bind publish-hosts-block /etc/hosts`. Resultados y capturas: `/workspace/v24-data/preview-v38-carga/` (`results-*.json`, `measures.log`, `round2.log`, `parity.log`, `budget-proto.log`, `ref-dump.json`).
