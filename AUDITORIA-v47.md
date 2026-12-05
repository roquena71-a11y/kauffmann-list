# v47 mejoras · copia local (NO publicada) · 5.12.2026 (hora de Berlín)

Carpeta: /workspace/kl-v47-mejoras · rama local `v47-mejoras-local` (sin push, sin merge, sin publicar.yml). Base: v44 en vivo (04a70048).

## Qué hay
- Paso 0 · nombres arriba (columns.js, style3d.css): el globo usa la proyección exacta (projectPlaque) y la caja de la columna en pantalla; va encima de la cima, o al lado del fuste si la cima queda fuera de la vista; nunca bajo la cabecera, la hoja del móvil ni los botones. La v46e4 de Memoria NO arreglaba el globo (solo toca plaquetext.js y estela.js); de ella se reutiliza solo la placa HD de plaquetext.js.
- Paso 5 · retrato (mejoras.js, data/v47/retratos.json): P18 de Wikidata para las personas enlazadas (campo p); 394 retratos (570 placas); fuera: fotos de placas, monumentos, sellos, anuncios, retoques con IA, licencias no libres, nombres que no coinciden. Pie con autor y licencia (enlace a Commons). Sin retrato o sin conexión: la ficha queda igual que antes.
- Paso 2 · «Este día» (data/v47/dias/01–12.json): **cumpleaños** (t123u, 5.12.2026). 16.937 nacimientos con fecha exacta (día y mes), sin las 543 con fechas discutidas entre fuentes, 318 duplicados y 7 sin nombre usable (de 17.805 fechas exactas en bruto). Hoy 5.12: 50 personas. Textos en es/de/en: «nacieron un día como hoy» / «cumpliría N años» (y equivalentes). Los pines siguen siendo círculos.
- Paso 1 · rutas a pie de Hamburgo (data/v47/rutas-hamburg.json): 6 rutas de 11 paradas (1,3–1,7 km aprox., 17–22 min); distancia = línea recta ×1,3; enlace a Google Maps a pie.
- Columnas «más 4K» (app3d.js, columns.js, plaquetext.js): hasta 3× también en móvil (antes 2×) con bajada automática a 2× si va a menos de ~30 fps; lienzo hasta 8192 px en escritorio (antes se recortaba a 4096); antialias en móviles hasta 2,5×; fuste opaco; oro de calle algo más luminoso; inscripción de la placa a 1024 px con filtrado anisótropo (de v46e).
- Versión 47 con tests/bump-version.py --sync; sw.js guarda mejoras.js y los datos v47; «Guardar sin conexión» incluye los 12 meses, rutas y retratos.

## Auditorías (3 pasadas)
1. Funcional (es/de/en × escritorio/móvil): retrato visible con pie traducido; ficha sin retrato intacta; «Este día» (cumpleaños) 50 filas y 50 puntos (5.12); 6 rutas; ruta con 11 paradas y línea; «Volver a la ruta» funciona. Arreglado tras la 1.ª: «Unknown author»/«Public domain» traducidos; en el mapa de rutas, nombres de barrio en vez de números (chocaban con las cifras de placas).
2. Visual: capturas revisadas en los 3 idiomas y 2 tamaños. Globo: barrido de 96 casos (z17,5–20,5 × inclinación 0–70° × 3 rumbos, escritorio y móvil): 0 casos dentro de su columna; hueco sobre la cima ≥ 10 px.
3. Consola y PWA: 0 errores de consola con conexión. Sin conexión (tras «Guardar el mapa»): la app carga, «Este día» y rutas funcionan, la ficha abre sin retrato. Cambio de idioma y de mapa base con una ruta abierta: se mantiene. Pruebas del repo: node --check, source-links, dedupe, plaque-text, counter-sw, update-flow, version (v47), sidewalk, v38 split, sidewalk-render y map2d: OK.

## Límites
- La distancia a pie es aproximada (sin enrutado real); la línea va recta entre placas.
- Solo salen en «Este día» las personas con fecha exacta de nacimiento (16.937). Las demás no aparecen.
- La mejora de las columnas se nota sobre todo en pantallas de alta densidad y móviles 3×; en capturas con GPU por software la diferencia es leve.
- Regenerar datos: `_v47/fetch_p18.py` (Wikidata/Commons), `_v47/build_retratos.py`, `_v47/build_extras.py`.
