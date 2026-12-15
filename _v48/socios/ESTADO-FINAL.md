# ESTADO FINAL v48 — socios (München, Wien, Leipzig)

Actualizado: 2026-12-14 05:50 (hora de Berlín)

## Paso 1 — arreglo de alineación: HECHO
- 8288ccd02 «align-v24: las placas que seguían en el mapa vuelven a dibujarse exactamente como en v47».
- Comparación del DIBUJO contra v47 (3f3cb0433): 0 placas visibles de v47 cambian (posición >5 cm o rumbo >1°).
- Qué eran los «30.945»: align24.py compara la salida del solver contra el dibujo SIN alinear, no contra v47.
- b22415160: «mismo tramo con rumbos distintos: 4» eran entradas restauradas que conservan el rumbo de v47. Lista en _v48/limpieza/align-restauradas-v47.json.
- v24-align-check: OK.

## Diferencia 103.527 / 103.526
- 103.527 registros en los datos; 103.526 placas dibujadas.
- La que no se dibuja es Q130729151 (Wikidata, «… Katz», Braunschweig), alias de n9879062338 (OSM). Misma inscripción («Hier wohnte der Ehemann ... Katz Jg. 1884 deportiert 1942 Ghetto Warschau ermordet»), misma foto, a menos de 1 m: la misma placa registrada dos veces, fusionada al cargar.
- Igual en v47. No es un error.

## Paso 2 — derivados: HECHO (6f2cf8452)

## Paso 3 — suite completa
- ff26610f4: teselas v38, clave de align = primera placa real (antes g[4] = null en entradas con hueco). Paridad OK.
- 1aa28d8e3: búsqueda esperaba a las personas de Wikidata antes de pintar. Determinista, pero más lenta: primeros resultados ~473–680 ms frente a ~280–360 ms en v47.
- c651fe3f4: se deshace esa espera. Las placas se pintan al momento y las personas se añaden al final al llegar (sin reordenar). Mientras llegan, una marca oculta «wd-wait» dentro de la lista cambia cada 150 ms, así la lista no parece terminada antes de tiempo.
  Medido (412x915, 4G, CPU 2x), primeros resultados, mediana ms:
  - v47: teselas Gluck 293, Cohen 285; completa Gluck 331, Cohen 324.
  - actual: teselas Gluck 299, Cohen 286; completa Gluck 339, Cohen 339.
  v38-tiles-ui-check: OK 4 de 4.
- 4ffa3fe8c: v33-markup-render-check fallaba por Q132183714, duplicado retirado el 2026-12-10 cuya biografía sigue en data/bio. La prueba ahora ignora solo las retiradas documentadas. OK (124 placas). Un «Target crashed» de Chrome fue puntual; al repetir pasó.
- Suite completa: EN CURSO (log/run-all-final5.log).

- d14f36b94: la marca oculta wd-wait lleva hidden y aria-hidden="true" (la lista #results no es zona aria-live). Se quita al llegar las personas, si hay error o sin conexión, si la lista se vuelve a pintar, y como mucho a los 5 s. Comprobado en navegador: normal, error 500, sin conexión y petición colgada; en todos los casos la marca ya no está a los 6,5 s. Después no queda temporizador.
- Suite run-all-final5: tiles UI OK, v33 OK; FALLA v34-photos-dates: fotos añadidas visibles 1608 ≠ 1621. Las 13 que faltan son de placas retiradas por la limpieza documentada.
- ec27b86e1: v34 espera 1621 menos las fotos de retiradas documentadas. OK (1608).
- Suite completa: EN CURSO (log/run-all-final6.log).

## Paso 3b — run-all-final7 (07:00–07:06)
- run-all-final7 NO falló por el código: v22-render-compare terminó OK, pero run-all.sh salió en «kill $SRV21» (set -e) porque el puerto 8971 lo ocupaba un http.server huérfano de una pasada anterior (pid 323333), y otro huérfano en 8899 (pid 326279). Se mataron esos dos huérfanos (eran servidores de la propia suite) y se relanzó: log/run-all-final8.log. Ninguna prueba omitida salvo la puerta de versión (KL_PREPUBLICACION=1; bump-version se corre al publicar).

## Paso 3c — SUITE COMPLETA VERDE (run-all-final8, 07:57)
- Segundo intento: el primero (final8 inicial) cayó solo porque el python del sistema no tiene openapi-spec-validator con REQUIRE_OAV=1; se relanzó con PATH/PYTHON de /workspace/v24-data/venv-runall-v32 (playwright, shapely, openapi-spec-validator). Resultado: «FALLOS: ninguno», «run-all: OK». Único AVISO: puerta de versión (KL_PREPUBLICACION=1) → bump-version se corre al publicar. Ninguna prueba omitida.
- HEAD sobre el que corrió: 9a179ae79 (solo docs sobre ec27b86e1).

## Paso 4 — 3 auditorías finales: HECHO (AUDITORIA-FINAL.md) — A, B y C APROBADO
- Detalle y cifras en _v48/socios/AUDITORIA-FINAL.md. Overview 1.872 ms, overlays 3.411 ms.

## Diferencia 103.527 / 103.526 (verificada con tests/merge-harness)
- Dedupe (dedupe.js, sin cambios frente a v47): grupo único «n9879062338 … Katz» visible + «Q130729151 … Katz» fusionado (misma dirección Jasperallee 22, <1 m, misma inscripción con Jg. 1884, misma foto). Igual en v47 (72.110 registros, mismos ids). No es un error ni se perdió ninguna persona. Nota: tools/revisados-distintos.csv anota que los Q de Wikidata difieren (Q130729143/Q130729151); la regla de dedupe los junta igualmente por nombre+dirección+año+inscripción; si Carlos quiere verlos como dos placas, es una decisión aparte.

## Paso 5 — limpieza de logs: HECHO
- Borrados 14 logs sin versionar de depuración y 8 run-all-* antiguos en _v48/socios/log. Quedan: run-all-final8.log y los logs por ciudad (muenchen, wien_sde, leipzig_ab), más los versionados merge-align, reconstruir-align y place-test.sh.

## Pendiente
- Nada técnico. Publicar requiere «publica» de Carlos, squash, tests/bump-version.py, suite completa sin KL_PREPUBLICACION y su sí a publicar.yml.

## Publicación v48 (14 dic, «publica y me enseñas» de Carlos)
- Cómo se publicó v47: push directo a main (fast-forward) + «gh workflow run publicar.yml» (workflow_dispatch; Pages build_type=workflow). origin/main = 0c75c7463; la rama mas-placas es descendiente (fast-forward, sin force-push).
- Copia de .git: /workspace/backup-git-pre-publish.tgz (antes de tocar nada).
- fde21df71 solo trae ~50 archivos pequeños (las cachés grandes ya se dejaron de versionar en 45b9d0c84), pero el historial local pesa ~2 GB de blobs; se publica UN commit de squash (árbol idéntico al probado) sobre origin/main.
- bump-version.py ejecutado una vez: 47 → 48.
- Suite completa SIN KL_PREPUBLICACION: log/run-all-publish.log (en curso).
- Suite publicación intento 1 (20:52–21:12): todo OK hasta v33-markup-render-check, que cayó con «Target crashed» de Chrome (puntual, igual que ya pasó en la pasada anterior y pasó al repetir). Relanzada completa.
- Intento 2 (21:12–21:35) cayó en tests/attribution-check.py («Cannot read properties of null (reading 'click')»): no es fallo de v48. La prueba esperaba 1,2 s fijos tras buscar «Moses»; la caja estaba con carga 12–16 de 8 núcleos (otro agente con blender) y la búsqueda tardó más. Medido: v47 y v48 tardan lo mismo (~950–1.000 ms con la caja libre; ambos hasta 15–25 s con carga). Arreglo: la prueba espera a que haya resultados (wait_for_selector, 30 s) y mantiene la pausa de 1,2 s; no se rebaja ninguna comprobación. Sola: OK en 7 tamaños, axe 0.
- Relanzando la suite completa (setsid): log/run-all-publish2.log.
- Intento 3 (21:35–22:28) cayó en tests/v43-logo-check.py (wait_for_selector 30 s) con la caja a carga 8–16 de 8 núcleos (blender de otro agente). Sola: OK (tarda 30–54 s con carga, 4 pasadas, v47 igual: 30 s). Es carga, no v48. Arreglo: los 2 plazos de espera de la prueba suben de 30 s a 120 s; no cambia ninguna comprobación. Relanzada la suite completa: log/run-all-publish3.log (setsid).
- Intento 4 (log/run-all-publish3.log, 22:35–22:52) cayó en tests/v23-ux-and-perf-check.py: «compass click did not reset north» (la animación de la brújula tardó más de 850 ms con la caja a carga ~11). Sola: pasó 2 de 2 (una vez el presupuesto DCL 2.670 ms > 2.500 por carga, la otra OK con dcl=2376, overview 5.273, overlays 5.372 ms). Arreglo: tras la pausa de 850 ms espera hasta 8 s a que el rumbo sea 0 y SIGUE exigiendo rumbo 0; presupuestos sin tocar. Relanzando: log/run-all-publish4.log.
