# Auditoría del código — Lista Kauffmann v48 (rama mas-placas)

Fecha: 15-12-2026, 03:45 CET. Código auditado: commit **7da30ce57** (v48, sin publicar; en vivo sigue v47 0c75c7463).
Puerta de calidad: `tests/puerta-calidad.sh` → **PUERTA: OK**, sello `.git/kl-puerta/7da30ce579df199f1804c5fe29b293368d32e5bd.ok`.
Log completo: `_v48/auditoria-codigo/log/run-all-7da30ce579df199f1804c5fe29b293368d32e5bd.log` (116 líneas, termina en «run-all: OK»; 0 «omitido», 0 FALLA, 0 Traceback).
Hallazgos detallados: `HALLAZGOS.md` (27 entradas). Ningún umbral subido, ninguna prueba omitida ni marcada como inestable.

## Auditoría A — código y lint
- eslint 9 por página (globales reales de cada página; `--max-warnings 0`) sobre 13 archivos JS: 0 errores, 0 avisos.
- ruff (reglas de error real E9, F63, F7, F82, F811): «All checks passed!». Quedan 246 avisos de estilo (import *, lambdas en bucle revisadas): no son fallos y no bloquean (hallazgo 20).
- html-validate (preset standard) en las 9 páginas: 0 errores.
- node --check de los 11 scripts del sitio: OK. version-test: huellas de v48 al día (bump-version.py --sync; la versión sigue en 48).
- Arreglados: código muerto y variables sin uso (hallazgos 13–15), escapes inútiles en regex, rama con variable sin definir en pipeline/denhaag_names.py (12), imports duplicados (17), guardia en showNames (18).
- Puerta permanente: `tests/puerta-calidad.sh` (lint + batería completa, exige árbol limpio, rechaza omisiones, deja sello por commit) y `.githooks/pre-push` (core.hooksPath=.githooks): un push sin sello del commit se bloquea (probado: sin sello rc=1, con sello rc=0).

**Veredicto A: APROBADO.**

## Auditoría B — comportamiento y pruebas
- Batería completa `tests/run-all.sh`: 58 pasos de prueba, todos OK (71 líneas OK en el log), entre ellos v20–v43, v33 (124 fichas 3D, 40 + 40 listas, 103 527 placas), ai-sim 20/20 en 2 semillas, axe de 9 páginas, noscript, país por país en 10 tamaños (country-buttons: «FALLOS: ninguno»; tarda ~22 min, 03:21–03:43 CET).
- Fallos reales encontrados y arreglados, cada uno con prueba de regresión que falla con el código viejo y pasa con el nuevo:
  - 26 (ALTA) memoria de columnas: al elegir una placa desde la vista general se montaban ~100 000 placas en 3 fuentes y la caché crecía sin tope → la pestaña caía («Target crashed» en puerta-7). Memoria JS tras 124 fichas: 1 058–1 361 MB → 362 MB. Prueba: tests/columnas-memoria-check.py.
  - 25 (MEDIA) la capa de inscripciones esperaba a que cargaran todas las teselas (fallo intermitente de v26 C2). Prueba: tests/plaquetext-install-check.py.
  - 1 (MEDIA) «Recordar» en pausa en la vista general + «Seguir» → TypeError. Prueba: tests/vigil-pausa-check.py.
  - 5 (BAJA) el mapa 2D acumulaba marcadores en show().
- Arnés de pruebas: servidores huérfanos y puertos ocupados (6, 7), espera fija en v23 (10, 23), noscript (9), puerta rápida (27): arreglados.

**Veredicto B: APROBADO.**

## Auditoría C — rendimiento, accesibilidad (WCAG) y GDPR
- Tiempos de carga medidos en la puerta-8 con la máquina en calma (carga 1,89; 412×915, gzip, 4G 20 Mbps, CPU ×2), presupuestos SIN cambiar:
  | medida | medido | presupuesto |
  |---|---|---|
  | FCP | 204 ms | — |
  | DCL | 1 293 ms | ≤ 2 500 |
  | vista general | 1 684 ms | ≤ 8 500 |
  | capas | 3 332 ms | ≤ 11 500 |
  | visible | 3 816 ms | — |
  | calle (pintada) | 1 424 ms | ≤ 2 500 |
- v48 no es más lenta que v47 (10 + 10 pasadas alternadas, hallazgo 24).
- WCAG: axe-core 4 en 9 páginas, escritorio y móvil: 0 violaciones. El contraste dudoso se mide (CSS o píxeles reales); las excepciones restantes están listadas con motivo comprobado. Arreglados: nombres accesibles de los marcadores 2D (2), etiqueta del buscador 2D (3), enlace Leaflet subrayado (4).
- GDPR: sin rastreadores ni cookies; solo el contador propio y las teselas OSM del mapa 2D, ambos en la Datenschutzerklärung. Las pruebas bloquean *.workers.dev (ningún hit al contador). Textos legales sin tocar.
- Aspecto sin cambios: columnas cuadradas y doradas, sin animaciones nuevas, inscripciones, «???», «Ł» y la/lo de origen intactos.

**Veredicto C: APROBADO.**

## Pendiente (no bloquea, necesita el sí de Carlos)
- Propuesta de CI en HALLAZGOS.md (no creada: los workflows no se tocan sin permiso).
- No se ha publicado ni hecho push.
