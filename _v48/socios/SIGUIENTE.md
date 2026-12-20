# Lista Kauffmann · fuentes con permiso · SIGUIENTE (se regenera solo)

Lo regenera tools/ciclo_calidad.py tras cada calle. Nada de esto está publicado (rama local, sin push).

- **muenchen** (München): 132/132 calles APROBADO, 15 placas escritas; 0 NO APROBADO; 0 pendientes. Cableada en el mapa: sí.
- **wien_sde** (Wien): 432/432 calles APROBADO, 1966 placas escritas; 0 NO APROBADO; 0 pendientes. Cableada en el mapa: sí.
- **leipzig_ab** (Leipzig): 161/161 calles APROBADO, 49 placas escritas; 0 NO APROBADO; 0 pendientes. Cableada en el mapa: sí.
- **hamburg** (Hamburg): 1167/1167 calles APROBADO, 15 placas escritas; 0 NO APROBADO; 0 pendientes. Cableada en el mapa: sí.

## Mediciones de carga (tests/v23-ux-and-perf-check.py, 412x915 gzip 4G 2xCPU)

- 2026-12-13 tras cablear Wien (103.478 placas): overview 2.144 ms (≤ 8.500), overlays 4.081 ms (≤ 11.500), FCP 276 ms, DCL 1.764 ms.
- 2026-12-14 estado FINAL con las 3 ciudades cableadas (103.527 placas, 103.526 visibles): overview 1.872 ms (≤ 8.500), overlays 3.411 ms (≤ 11.500), FCP 212 ms, DCL 1.373 ms. Suite completa verde y auditorías A/B/C APROBADO: ver AUDITORIA-FINAL.md y ESTADO-FINAL.md. Pendiente: «publica» de Carlos.

