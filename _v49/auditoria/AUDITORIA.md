# Auditoría v49 — Kiel + Geodatenkatalog-Niederrhein (Moers, Krefeld, Xanten, Erkrath, Wesel)

Fecha: 16-12-2026. Rama kiel-v49 (base: origin/main 9195d27bc, v48). Tres auditorías independientes, cada una con su propio script
y registro en esta carpeta. Ninguna toca kl-contador ni *.workers.dev (bloqueados en el navegador).

## Auditoría A — datos y licencias  (auditoria_a49.py → auditoria_a49.log)

- Balance por fuente (filas de la fuente = nuevas + duplicadas/excluidas): Kiel 270 = 3 + 267; Moers 128 = 3 + 125;
  Krefeld 272 = 4 + 268 (267 duplicadas + 1 «Luise B.», no es una persona); Xanten 47 = 0 + 47 (46 duplicadas + 1 dudosa, xa-95);
  Erkrath 6 = 0 + 6 (5 duplicadas + 1 fila colectiva); Wesel 150 = 62 + 88. Total de altas: 72.
- Bottrop no se importa: su ISO 19139 dice «Nutzung der Daten nur nach Rücksprache mit dem Dateneigentümer» (no es abierta).
- Licencias comprobadas en el ISO 19139 de cada conjunto: Moers, Krefeld, Xanten, Erkrath y Wesel con dl-de/zero-2-0; Kiel con CC BY 4.0 (WFS de Kiel Open Data,
  copia del Internet Archive del 20-07-2026 porque el WFS estaba en mantenimiento; documentado en meta y en LICENCIAS.md).
- 0 placas anteriores modificadas; solo cambian los 4 archivos de datos previstos; «???» y «Ł» sin cambios (1773 / 2223); las altas no llevan inscripción, biografía ni foto;
  la/lo = coordenada de la fuente; nombre = nombre de la fuente.
- Emparejador difuso propio: 0 duplicados posibles salvo mo-368 (Helene Coppel, nacida en 1889, persona distinta de su madre; readmitida con documentación).
- Total del mapa: 103.599 registros (= 103.527 + 72).

Resultado: 46 OK, 0 FALLAS. **APROBADO**

## Auditoría B — comportamiento del mapa  (auditoria_b49.py → auditoria_b49.log)

- Carga completa: 103.599 registros, 103.598 visibles; las 72 altas se dibujan y se reconocen como placas añadidas de fuente abierta.
- Teléfono y escritorio: contador «103.599 placas en el mapa»; fichas de muestra de Kiel, Moers, Krefeld y Wesel con nombre, dirección, fuente y licencia;
  la búsqueda encuentra «Wiesner» (Kiel) y «Sanders Wesel»; 0 errores de página; mapa clásico 2D con los 103.599 registros.
- Código: solo cambian las listas de fuentes y las huellas de versión; columnas (cuadradas, doradas), estilo y animaciones idénticos a v48.
- Colocación de las altas de Krefeld y Moers con las reglas v22 (tests/v22-new-render-placement.py, geometría DE-batch1): se corrigieron 5 posiciones
  (kr-73, kr-641, kr-840, mo-408, mo-410) para la cuadrícula de 1,85 m, fuera de edificios y a ≥0,5 m (_v49/place_v22_49.py); el test da 0 infracciones.

Resultado: 49 OK, 0 FALLAS (+ test de colocación v22 con 0 infracciones). **APROBADO**

## Auditoría C — carga, WCAG 2.2 AA y RGPD  (auditoria_c49.py → auditoria_c49.log; registros en c/)

- Carga (412×915, 4G 20 Mbps gzip, CPU ×2; tests/v23-ux-and-perf-check.py): FCP 216 ms, DCL 1.267 ms, vista general 1.672 ms (límite 8.500),
  capas 3.089 ms (límite 11.500), zoom a calle 1.383 ms.
- WCAG 2.2 AA: axe con 0 violaciones en todas las páginas publicadas (tests/axe-pages-check.py); brújula axe 0; contenido sin JavaScript OK.
- RGPD: único host externo tiles.openfreemap.org (teléfono y escritorio); 0 cookies; localStorage vacío; ningún rastreador en el código servido.

Resultado: 13 OK, 0 FALLAS. **APROBADO**

## Rebase

origin/main avanzó a 87603af00 (JSON para agentes: api/index.json, vigilante, publicar.yml con push a main). La rama v49 se rebasó encima sin conflictos;
se regeneraron llms.txt y .well-known/api-catalog; unittest del pipeline 78 OK; tools/agentes_manifest.py + tests/agentes-json-check.py --site . --full: 0 fallos
(103.599 placas). Las tres auditorías se volvieron a ejecutar después del rebase con el mismo resultado.

## Para decisión de Carlos (no son fallos)

- Wesel, familia Falkenstein: en el mapa en Reeser Landstraße 12; según Stadt Wesel en Fluthgrafstraße 7 (we-98/we-104 se trataron como duplicados).
- Xanten xa-95: la inscripción se contradice; no se importa hasta confirmarlo con Stadt Xanten.
- Kiel: kiel.de dice 273 piedras; el conjunto abierto tiene 270.
