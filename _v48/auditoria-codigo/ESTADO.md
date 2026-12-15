# Auditoría completa del código (encargo de Carlos, 14-12-2026, t358u)

Publicación PARADA. Sin push, sin PR, sin workflows. Rama mas-placas (v48 local, sin publicar).

## Paso 1 — linters (14/12/2026, 23:10:10, hora de Berlín)
- Herramientas fuera del repo: /workspace/kl-auditoria-tools (eslint 9 + @eslint/js + globals + html-validate en node_modules; ruff y pyflakes en venv).
- tests/lint/eslint.config.mjs: reglas recomendadas; cada script ve como globales solo lo que declaran los demás scripts que su página carga de verdad.
- JS: 17 avisos → 0 (código muerto y escapes de regex sin efecto; ningún cambio de comportamiento). dedupe-test OK.
- Python: tests/lint/ruff.toml (E9, F63, F7, F82, F811 = errores reales). 4 → 0 (un nombre sin definir en rama muerta de pipeline/denhaag_names.py; 3 imports duplicados).

## Paso 2 — noscript y axe (en curso)
- tests/noscript-check.py: los 3 «fallos» (api/…cc0-opendata, api/…dl-de-zero, 2d/) eran enlaces en línea partidos en dos renglones: el centro de la caja global cae entre renglones. Prueba corregida y MÁS estricta: el centro de CADA renglón del enlace debe ser el propio enlace. OK a 390 y 1366 px.
- 2d/: buscador sin etiqueta (solo placeholder) → aria-label; enlace de la atribución de Leaflet distinguible solo por color (2,5:1) → subrayado.
- tests/axe-pages-check.py reescrito como puerta estricta: 9 páginas × escritorio/teléfono; falla con cualquier violación; los «incompletos» de contraste se MIDEN (≥ 4,5:1 / 3:1); los demás solo pasan si están en ALLOW con motivo comprobado.
- Pendiente: marcadores 2D sin nombre accesible (aria-command-name), target-size de racimos, contraste sobre degradados (intro, 404).
- (paso 2b) 2d/app.js: marcadores sin nombre accesible (axe aria-command-name, serio) → KLMarker con aria-label (nombre, dirección, ciudad), sin title ni cambio visual. show() añadía un marcador nuevo en cada clic de la lista y no quitaba el anterior (fuga) → se reutiliza uno solo. target-size de racimos 2D: excepción «equivalente» (la lista de resultados abre cada placa), en ALLOW.
- axe 2D: 0 violaciones, contraste medido OK. Pendiente: contraste sobre degradados (intro de index.html, .stone de 404): el peor caso por paradas da 1,45–3,4 porque el fondo real (mapa) no se conoce → SIGUIENTE: medir con píxeles reales (captura con el texto oculto) en axe-pages-check.py.

## Paso 3 — puerta permanente (commit 926219c81)
- tests/puerta-calidad.sh: eslint + ruff + html-validate + run-all.sh completo (REQUIRE_OAV=1; rechaza KL_PREPUBLICACION y SKIP_COUNTRY_BUTTONS; falla si alguna prueba sale «omitido»; exige árbol limpio y que HEAD no cambie). Si pasa, sello .git/kl-puerta/<hash>.ok. --rapida: lint + pruebas sin navegador, sin sello.
- .githooks/pre-push + git config core.hooksPath .githooks: bloquea cualquier push de un commit sin sello.
- run-all.sh: noscript-check y axe-pages-check añadidos; trap que para los servidores http al salir; puerto ocupado → falla al principio con mensaje claro.
- Revisión de los 3 plazos alargados: attribution-check espera a que HAYA resultados (condición, no umbral) → correcto. v43-logo: 120 s de espera a que aparezca el logo; la velocidad de carga la vigilan los presupuestos de v23 (DCL, overview, overlays), sin tocar → aceptable. v23 brújula: la animación dura 500 ms (columns.js); el try/except que se tragaba el error se quitó: ahora espera estricta de hasta 8 s y falla allí.
- html-validate (preset standard): 0 errores en las 9 páginas.
- SIGUIENTE: resultado de axe con píxeles (index intro, 404 .stone); luego la puerta completa en segundo plano con puertos 8991-8993.

## Paso 4 — fallo real en la vigilia y HALLAZGOS.md
- app3d.js nextStop: pausa en la vista general + Seguir → TypeError (reproducido con tests/vigil-pausa-check.py ANTES del arreglo; pasa DESPUÉS). Commit 7e68e87cb.
- HALLAZGOS.md escrito (22 entradas) con propuesta de CI (no creada).
- SIGUIENTE: terminar axe (log /tmp/kl-axe3.log), luego puerta completa en segundo plano.

## Paso 5 — puerta completa EN CURSO (23:52 CET)
- axe 9 páginas: OK (intro de index medida con píxeles; «404» decorativo aria-hidden admitido con motivo).
- Lanzada: KL_HTTP_PORT=8991 KL_HTTP_PORT_V20=8992 KL_HTTP_PORT_V21=8993 setsid nohup tests/puerta-calidad.sh > _v48/auditoria-codigo/puerta-1.log
  sobre 894ba4e84. Log de la batería: _v48/auditoria-codigo/log/run-all-894ba4e84….log. Lint 1–3: OK.
- Si se corta: mirar puerta-1.log; si falla, arreglar, commit y relanzar igual. Si sale «PUERTA: OK», hay sello en .git/kl-puerta/.
# Notas durante la puerta (sin versionar para no cambiar HEAD ni el árbol)
- 23:56 CET: puerta-2 lanzada sobre 05ab20a19 (puerta-1 cancelada: un commit de ESTADO cambió HEAD a mitad). NO hacer commits mientras corre.
- pre-push probado: sin sello rc=1 (bloquea), con sello rc=0, borrado de rama rc=0.
- puerta-2 FALLÓ en version-test: los arreglos cambiaron 8 archivos de la app y las huellas de v48 eran de antes. v48 NO está publicada, así que se usa «tests/bump-version.py --sync» (NO sube la versión: sigue 48, solo rehace las huellas). version-test OK.
- puerta-3 lanzada después de este commit. NO hacer commits mientras corre (cambiaría HEAD). Notas en ESTADO-en-curso.md (sin versionar).
- 23:56 CET: puerta-3 lanzada sobre 31e640ab7.
- 00:20 CET: puerta-3 FALLÓ en v23 presupuesto street_zoom painted 3969 ms > 2500 con carga 15 (blender de otro agente). Todo lo anterior OK (90 líneas). Comparando v48 vs v47 con la misma prueba (/tmp/kl-v23cmp.log); después relanzar la puerta.
- 00:33 CET: columnas al acercarse: espera fija 500 ms → condición ≤ 2500 ms (hallazgo 23). Relanzada la puerta (puerta-4).

## Paso 6 — presupuesto de la calle (00:50–01:00 CET)
- puerta-4 falló en v23: DCL 4.297 ms > 2.500 con carga 14–22 (blender de otro agente). La parte UX (columnas ≤ 2.500 ms) pasó.
- Medida rigurosa v47 (worktree /workspace/kl-wt-v47-live, 0c75c7463) vs v48, 10+10 alternadas: v48 NO es más lenta (hallazgo 24; logs /workspace/kl-auditoria-tools/medir-1.log y medir-2.log).
- run-all espera calma (carga ≤ núcleos) antes de los presupuestos, hasta 60 min; umbrales sin tocar. Relanzar la puerta (puerta-5).
- puerta-5 (01:28 CET) falló en v23 calle 3.686 ms: empezó con carga 7,89 pero un render de otro agente la subió a 14,8 en segundos. Espera de calma más exigente: carga 1 min < núcleos/2 en dos lecturas seguidas (hasta 120 min). Presupuestos sin tocar. Relanzada como puerta-6.

## Paso 7 — puerta-6 (01:30–01:55 CET)
- v23 OK con la máquina en calma (carga 2,16): fcp 204, dcl 1.306, overview 1.790, overlays 3.567, calle 6/1.333 ms.
- Falló v26-nombres C2 (nombres en teléfono z20,2): fallo intermitente REAL de la app (hallazgo 25: plaquetext esperaba a que cargaran todas las teselas). Arreglado con prueba de regresión; huellas v48 con --sync (sigue 48). Relanzada como puerta-7.

## Paso 8 — hallazgo 26 y puerta-8 (02:30–03:17 CET)
- puerta-7 (8b2b06268) falló en v33 «Target crashed»: renderizador ~5 GB.
- Causa real (hallazgo 26, ALTA): add() de columns.js montaba ~100 000 placas (borde, cara, surcos) a z 4,6 al elegir una placa desde la vista general, y featCache crecía sin tope. Medido: memoria JS tras 124 fichas 1 058–1 361 MB (v48), 826 MB (v47: el fallo ya existía). Tras el arreglo: 362 MB (236 MB al cargar).
- Regresión tests/columnas-memoria-check.py (el código viejo falla: 100 322 placas a z 4,59). Hallazgo 27: la puerta --rapida hacía cd a /; arreglado.
- Commit 7da30ce57. puerta-8 lanzada 02:54 CET. v23 OK en calma: fcp 204, dcl 1 293, overview 1 684, overlays 3 332, vis 3 816, calle 6/1 424 ms. v33 OK (03:17).
- 03:43 CET: puerta-8 **PUERTA: OK** (sello .git/kl-puerta/7da30ce57….ok). run-all: OK, 58 pasos, 0 omitidos. country-buttons ~22 min (03:21–03:43), FALLOS: ninguno.

## Paso 9 — auditorías (03:45 CET)
- AUDITORIA.md escrita: A (código y lint) APROBADO, B (comportamiento y pruebas) APROBADO, C (rendimiento, WCAG, GDPR) APROBADO.
- Sin push ni publicación. Este commit solo cambia documentos de _v48/auditoria-codigo (el código auditado es 7da30ce57).

