# AUDITORÍA FINAL v48 — socios (München, Wien, Leipzig)

Fecha: 2026-12-14 (hora de Berlín). HEAD auditado: fe4d368de (rama mas-placas, árbol limpio salvo logs sin versionar). Nada publicado, sin push.
Suite completa antes de las auditorías: `tests/run-all.sh` con REQUIRE_OAV=1 KL_PREPUBLICACION=1 → «FALLOS: ninguno», «run-all: OK» (_v48/socios/log/run-all-final8.log). Único aviso: la puerta de versión (KL_PREPUBLICACION=1); `bump-version` se corre al publicar.

## Auditoría A — recuentos por fuente y total, sin duplicados — APROBADO
- `python3 tools/ciclo_calidad.py --fuente <f> --auditar-todo --offline` (caché de Nominatim) para las 3 fuentes: A, B y C del ciclo = ok, 0 filas con problema, exit 0.
- Recuento independiente sobre data/stones.json + data/*-added-*.json:
  - München (mu-): **15** (data/muenchen-added-20261213.json)
  - Wien «Steine der Erinnerung» (sde-): **1.966** (data/wiensde-added-20261213.json)
  - Leipzig (abl-): **49** (data/leipzigab-added-20261213.json)
  - Total socios: 2.030. Total del mapa: **103.527 registros, 103.527 ids únicos, 0 ids repetidos**.
- Duplicados entre personas: lo comprueban el ciclo por calle (id/QID, nombre ≤150 m, fecha, contra filas retiradas) y tests/dedupe-test.cjs (OK dentro de run-all-final8).
- Crédito de Wien: «Verein Steine der Erinnerung», nunca «Stolpersteine».

## Auditoría B — colocación — APROBADO
Servidor propio en 127.0.0.1:8899, navegador real (Chrome headless):
- tests/sidewalk-render-check.py: «ninguna columna dibujada (1,2 m + 0,5 m de holgura) toca un edificio».
- tests/v22-new-render-placement.py (103.527 volcadas): stacked=0 inside=0 col<0.5=0 road=0 gap_old=0 gap_new=0 over25=0 grid_fail=0 → «0 violaciones» (ninguna nueva a >25 m del edificio sin excepción documentada; malla intra-grupo 1,85 m).
- tests/v38-parity-check.py: 103.527 placas en carga completa = 103.527 en los núcleos de 1.125 teselas; faltan 0, sobran 0, distintas 0 (89.296 placas comparadas en 60 pantallas).
- tests/v38-regen-check.py: 1.192 archivos de data/v38 idénticos byte a byte; visibles 103.526 de 103.527.
- Las placas que ya estaban en v47 se dibujan igual (0 cambian de posición >5 cm ni de rumbo >1°; v24-align-check OK).

## Auditoría C — tiempos de carga, WCAG, RGPD — APROBADO
- tests/v23-ux-and-perf-check.py (412×915, gzip, 4G 20 Mbps, CPU ×2): FCP 212 ms, DCL 1.373 ms, **overview 1.872 ms (límite 8.500)**, **overlays 3.411 ms (límite 11.500)**, vis 3.854 ms, zoom de calle 849 ms. axe 0 en compás y hoja.
- WCAG 2.2 AA: tests/attribution-check.py axe 0 en 7 tamaños; tests/v40-legal-check.py axe 0 (impressum, datenschutz, correcciones); proyecto/ y blatt-de/en 0 violaciones (axe-pages-check). Página de respaldo 2d/ (Leaflet): 3 avisos «serious» (aria-command-name en marcadores, target-size en clústeres) — YA EXISTÍAN en v47 (4 avisos medidos en el mismo test contra el checkout v47), no es regresión; el mapa 3D principal tiene axe 0.
- RGPD / sin rastreadores: búsqueda de analytics/gtag/matomo/plausible/hotjar/doubleclick/etc. en html/js propios → solo aparece en vendor/ (librerías Leaflet/MapLibre), sin cambios frente a v47 (git diff vendor vacío); los tests bloquean y no envían nada a kl-contador ni *.workers.dev; v43-logo-check «sin peticiones externas».
- tests/noscript-check.py (no forma parte de run-all.sh) falla en 3 enlaces de api/ y 2d/ — idéntico en v47; preexistente, no relacionado.
