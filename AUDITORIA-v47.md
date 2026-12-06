# AUDITORÍA v47 (local, sin publicar) — 6-12-2026

Tres pasadas independientes sobre todo el trabajo v47. Los archivos de trabajo de cada pasada se borraron al terminar.

## Pasada 1 · datos
- Comprobado: ids repetidos (0), duplicados contra stones.json y listas (0 por nombre ≤300 m), coordenadas fuera del país (0), nombres/fechas (año de nacimiento 1840–1945, colocación ≤ hoy), posición en el mar (Natural Earth 10 m), apilados, regla de «posiblemente vivas».
- Hallado y corregido (`_v47/audit_fixes.py`, integrado en `finish_geocode.sh`): 25 duplicados exactos (misma foto de Commons + mismo nombre) entre listas/idiomas de Wikipedia; 12 duplicados difusos (misma foto, apellido, año y ≤60 m, p. ej. «Elsa»/«Eliska Loheitová»); 5 nombres no válidos («Und Arbeitete» ×3, «Außenlager des KZ Ravensbrück», «Michal/erna»). Total quitado: 42.
- Una coordenada errónea real (Liborio Baldanza, lista it de Sicilia, 35,857 °N, en el mar a 19 km; la lista de da 37,857 °N): era además duplicado, se queda la buena. Las demás placas «en el mar» (81) están a <1,1 km de la costa (puertos/diques; precisión de la costa del mapa de referencia).
- Límite conocido: 50 filas de HR, RS y BA quedan fuera porque el filtro de país por caja no las incluía (no es error de dato).

## Pasada 2 · licencias y atribución
- Las 11.246 placas geocodificadas con Nominatim ya no están solas en cc-by-sa: familia propia `cc-by-sa-odbl` (CC BY-SA 4.0 + ODbL 1.0, atribución a Wikipedia y a OpenStreetMap), cableada en pipeline/sources, families.json, agents.py (llms.txt), publicar.yml (`--sources`), app3d.js (es/de/en), 2d/app.js, LICENCIAS.md y pipeline/tests.
- Hallado y corregido: Leipzig (24 placas, posición geocodificada con Nominatim) estaba en dl-de-by con el crédito de OSM solo en texto → familia propia `dl-de-by-odbl` (dl-de/by-2-0 + ODbL 1.0).
- Regla de posiblemente vivas igual que wp47: la API no publica fichas sin año o nacidas hace <110 años (máx. año publicado 1916).
- Cifras de LICENCIAS.md al día; index.html y JSON-LD: la frase «40.000+ sin mapa» ya no valía con 101.305 placas → «15.000 o más».
- Test de pipeline corregido (fixture de familias con 0 personas), más estricto, no más débil.

## Pasada 3 · sitio y cifras
- es/de/en: las 23 claves x47 existen 3 veces (una por idioma).
- Sin conexión: el service worker conserva `*-added-*.json` (wpgeo47 incluido), `v47/*.json` y `v47/dias/`.
- Cumpleaños: 16.937, 12 meses, 0 ids inexistentes (las placas de Wikipedia solo traen año, no día, así que no entran). Rutas de Hamburgo: 0 ids inexistentes. Retratos por Qid.
- Cifras: mismo total en dump del mapa, teselas (split check), parity, API (stats.json), llms.txt, index.html y JSON-LD (sitefacts): 101.305 placas, 101.161 visibles.
- 2D/3D, móvil, columnas de oro, atribución, contraste y demás: cubiertos por tests/run-all.sh.
- Hallado al correr los tests y corregido: en 360×740 la hoja plegada (tope 0,43·vh) recortaba «Francia» y «Más países» (recuentos de 5 dígitos, 4 filas). Tope 0,50·vh; capSheet intacto. Faltaban los nombres de Eslovenia, Ucrania y Grecia en es/de/en.
