# Hallazgos de la auditoría completa del código (v48, 14-12-2026)

Alcance: todo lo que se publica (app3d.js, columns.js, people.js, mapui.js, mejoras.js, imagery.js, plaquetext.js, dedupe.js,
source-links.js, counter.js, sw.js, 2d/, proyecto/, páginas legales, 404) más tools/, pipeline/, tests/ y la batería.
Herramientas: eslint 9 (recomendadas, globales por página), ruff, html-validate (standard), axe-core 4 (9 páginas × 2 tamaños),
noscript-check, lectura del código. Severidad: ALTA (rompe el mapa o los datos) · MEDIA (rompe una función, accesibilidad
obligatoria o deja pasar fallos) · BAJA · INFO (sin efecto para el usuario).

| # | Archivo:línea | Sev. | Hallazgo | Estado |
|---|---|---|---|---|
| 1 | app3d.js:1845 (nextStop) | MEDIA | «Recordar» (vigilia): pausar durante la vista general y pulsar «Seguir» daba TypeError (tour[-1]) y la vigilia se quedaba congelada. Reproducido en Chrome. | ARREGLADO (7e68e87cb) + regresión tests/vigil-pausa-check.py (falla antes, pasa después) |
| 2 | 2d/app.js:100 | MEDIA | Marcadores del mapa 2D: Leaflet les pone role=button sin nombre accesible (axe aria-command-name, WCAG 4.1.2). | ARREGLADO (d07186c5d): aria-label con nombre, dirección y ciudad; sin title (sin globo nuevo) |
| 3 | 2d/index.html:44 | MEDIA | El buscador 2D solo tenía placeholder, sin etiqueta (WCAG 1.3.1 / 3.3.2). | ARREGLADO (46b3a226e): aria-label |
| 4 | 2d/style.css | BAJA | Enlace «Leaflet» de la atribución distinguible solo por color (2,5:1 frente al texto; WCAG 1.4.1). | ARREGLADO (46b3a226e): subrayado |
| 5 | 2d/app.js:45 (show) | BAJA | Cada clic en la lista añadía un marcador nuevo al mapa y nunca quitaba el anterior (se acumulaban). | ARREGLADO (d07186c5d): un único marcador reutilizado |
| 6 | tests/run-all.sh | MEDIA | Los servidores http de la batería quedaban huérfanos si una prueba fallaba; la pasada siguiente chocaba con el puerto (causa de run-all-final7). | ARREGLADO (926219c81): trap EXIT + detección de puerto ocupado al empezar |
| 7 | tests/run-all.sh | MEDIA | noscript-check y axe no estaban en la batería (solo «opcionales»). | ARREGLADO (926219c81) |
| 8 | tests/axe-pages-check.py | MEDIA | Solo 4 páginas y los resultados «incompletos» de axe se ignoraban (las «3 advertencias» de 2d/). | ARREGLADO: 9 páginas; violación = fallo; contraste incompleto se MIDE (CSS o píxeles reales); el resto solo con motivo comprobado en ALLOW |
| 9 | tests/noscript-check.py | BAJA | Los 3 fallos heredados de v47 (api/…cc0-opendata, api/…dl-de-zero, 2d/) eran un error de la prueba: enlaces en línea partidos en dos renglones; el centro de su caja cae entre renglones. Los enlaces sí se pueden pulsar. | ARREGLADO (46b3a226e): se comprueba el centro de CADA renglón (más estricto) |
| 10 | tests/v23-ux-and-perf-check.py:245 | BAJA | La espera de la brújula (dac0e0925) se tragaba el error con try/except. | ARREGLADO (926219c81): espera estricta; la animación de la app dura 500 ms, no hay lentitud real |
| 11 | tests/attribution-check.py, tests/v43-logo-check.py | INFO | Plazos alargados en 9a07cbfa1 / 8dd4b088f revisados: esperan a una CONDICIÓN (resultados, logo cargado), no bajan ningún umbral; la velocidad la vigilan los presupuestos de v23 (sin tocar). | ACEPTADO |
| 12 | pipeline/denhaag_names.py:44 | BAJA | Nombre sin definir (s2_end) en una rama muerta (`if False`): reventaría si se activara. | ARREGLADO (2c5a51f65) |
| 13 | columns.js:217 | INFO | add(firstSymbol) guardaba firstSym y nunca lo usaba (las capas no se insertan antes de un símbolo). Se quita lo muerto; el orden de capas NO cambia. | ARREGLADO (sin cambio visual) |
| 14 | app3d.js, imagery.js, mapui.js, plaquetext.js | INFO | Código muerto: keepS, bg, dataBounds, DEFAULT_BOUNDS, sel/ca/sa. | ARREGLADO |
| 15 | dedupe.js:31-55, app3d.js:1479 | INFO | Escapes sin efecto en clases de regex (\[, \-). Mismo comportamiento; dedupe-test OK. | ARREGLADO |
| 16 | app3d.js:1485 | INFO | Regex con \x00 (control): deliberado (quita lo no ASCII del nombre de ciudad). | DOCUMENTADO (eslint-disable con motivo) |
| 17 | tests/v21-new-render-placement.py, tools/auditoria_c_fuentes.py | INFO | Imports duplicados (F811). | ARREGLADO |
| 18 | app3d.js:1859 (showNames) | BAJA | Si un id no estuviera en byId, s.n daba TypeError dentro del temporizador. Hoy no ocurre (startVigil carga todo antes), defensa añadida. | ARREGLADO |
| 19 | imagery.js:715, 2d/app.js:95 | INFO | fetch sin comprobar r.ok: el error acaba en su .catch (aviso / «No se pudieron cargar las placas»). Comportamiento correcto. | SIN CAMBIO |
| 20 | tools/, tests/, pipeline/ | INFO | ruff de estilo (no bloquea): 116 F405/6 F403 (import *), 44 B023 (lambdas en bucles usadas en la misma vuelta: falsos positivos revisados en align24.py, separate20.py), 34 F401, 23 B007, 12 F841, 9 B905. Ninguno cambia resultados. | SIN CAMBIO (la puerta bloquea solo E9/F63/F7/F82/F811) |
| 23 | tests/v23-ux-and-perf-check.py:253 | BAJA | Espera FIJA de 500 ms a que se monten las columnas al acercarse; en modo teselas dependen de una petición de red (moveend → 120 ms → fetch). Carrera de la prueba, no de la app: medido con carga 10–15, v48 658–2531 ms y v47 734–2442 ms. | ARREGLADO: espera a la condición con el presupuesto ya existente de la calle (≤ 2500 ms); si se pasa, falla |
| 24 | presupuesto de la calle (v23) | — | ¿v48 más lenta que v47 al acercarse a la calle? NO. 10 pasadas alternadas de cada una con la MISMA función de medida (/workspace/kl-auditoria-tools/medir-calle.py, 4G 20 Mbps, CPU ×2) y la misma carga media (12,5–12,6): calle pintada mediana v47 3.040 ms / v48 2.508 ms; DCL 2.213 / 2.388; overview 5.167 / 5.395; overlays 6.485 / 6.237. Con la máquina menos cargada ambas pintan la calle en ~1,1–1,3 s. La comparación anterior (v47 2.015 ms) era errónea: check_load_budget sirve siempre su propio ROOT, así que las dos pasadas medían v48. | SIN FALLO en la app; run-all espera a la calma (carga ≤ núcleos, hasta 60 min) antes de medir; presupuestos SIN tocar |
| 25 | plaquetext.js:323 (install) | MEDIA | Carrera real: la capa de inscripciones esperaba a map.isStyleLoaded(), que en MapLibre 5 es falso mientras cualquier tesela se carga; en la calle con red lenta los nombres tardaban en aparecer y v26-nombres C2 fallaba de forma intermitente (2 de 6 pasadas). Reproducido con red frenada: antes la capa no se monta en 2 s; después se monta al instante. | ARREGLADO + regresión tests/plaquetext-install-check.py (falla antes, pasa después); v26 y v25-plaque-text OK |
| 26 | columns.js:216 (add) y :120 (fcFor) | ALTA | Memoria: al elegir una placa desde la vista general (carga completa ?tiles=0, la de «Recordar»), add() montaba las placas aunque el zoom (4,6) estuviera muy por debajo de PLACA_MINZOOM: ~100 000 placas en borde, cara y surcos (3 fuentes geojson, copiadas también al worker). Además la caché de polígonos crecía sin tope con cada ciudad. Medido: memoria JS tras 124 fichas 1 058–1 361 MB (v48) y 826 MB (v47, el fallo ya existía); el renderizador llegó a ~5 GB y la puerta-7 cayó con «Target crashed» en v33. Arreglo: placas solo desde PLACA_MINZOOM−0,4 (igual que ya hacía ensureCols) y caché con tope de 40 000 polígonos; el aspecto no cambia. Después: 362 MB tras 124 fichas (236 MB al cargar). Regresión: tests/columnas-memoria-check.py (el código viejo falla: 100 322 placas montadas a z 4,59). | ARREGLADO |
| 27 | tests/puerta-calidad.sh (--rapida) | BAJA | La puerta rápida copiaba el principio de run-all.sh a /tmp y su «cd $(dirname $0)/..» llevaba a / (node --check /source-links.js: MODULE_NOT_FOUND). Arreglo: se fija la raíz del repo en el extracto y se comprueba. Verificado: PUERTA RÁPIDA: OK. | ARREGLADO |
| 21 | 9 páginas HTML | — | html-validate (standard): 0 errores. | OK |
| 22 | GDPR | — | Sin rastreadores: solo el contador propio (counter.js, sin cookies) y teselas OSM en 2D, ambos en la Datenschutzerklärung. Las pruebas bloquean *.workers.dev. | OK |

## Propuesta de CI (NO creada: publicar.yml y los workflows necesitan el sí de Carlos)

```yaml
# .github/workflows/puerta-calidad.yml  (propuesta)
name: puerta-calidad
on: [pull_request, push]
jobs:
  lint-y-unidad:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 22 }
      - uses: actions/setup-python@v5
        with: { python-version: "3.13" }
      - run: mkdir -p /tmp/t && cd /tmp/t && npm i eslint@9 @eslint/js@9 globals html-validate && python -m venv venv && venv/bin/pip install ruff
      - run: KL_LINT_TOOLS=/tmp/t /tmp/t/node_modules/.bin/eslint -c tests/lint/eslint.config.mjs --no-config-lookup --max-warnings 0 *.js 2d/app.js proyecto/proyecto.js
      - run: /tmp/t/venv/bin/ruff check --config tests/lint/ruff.toml tools tests pipeline api
      - run: /tmp/t/node_modules/.bin/html-validate -c tests/lint/htmlvalidate.json index.html 404.html impressum.html datenschutz.html correcciones.html 2d/index.html proyecto/*.html
      - run: pip install -r tests/requirements-ci.txt && python -m playwright install --with-deps chromium
      - run: sed -n '1,/^# v19+/p' tests/run-all.sh | sh   # pruebas sin navegador
```
La batería con navegador necesita datos locales grandes (pickles OSM, checkouts v20/v21) que no están en el repo: por eso la
puerta completa vive en la caja (tests/puerta-calidad.sh + gancho pre-push con sello por commit).
