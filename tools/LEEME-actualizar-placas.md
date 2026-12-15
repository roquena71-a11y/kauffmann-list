# Actualizar las Stolpersteine desde fuentes libres

`bash tools/actualizar-placas.sh` — vuelve a leer las fuentes libres, añade **solo** las piedras nuevas, pasa tres auditorías y hace un **commit local** en la rama `actualizacion-placas-AAAA-MM-DD`. **Nunca** hace push, PR, publicación ni dispara workflows, y no ejecuta `tests/bump-version.py`.

## Requisitos
- Python 3 con shapely/numpy (`/workspace/venv-se`) y otro con `mwparserfromhell` (`WP_PY`, por defecto `/workspace/kl-wp-research/venv/bin/python`).
- Chrome sin cabeza para el volcado de referencia (`tests/v38/dump_reference.py`), con kl-contador y `*.workers.dev` bloqueados.
- Árbol git limpio.

## Variables
| Variable | Efecto |
|---|---|
| `SKIP_FETCH=1` | no vuelve a descargar; usa las cachés de `_v48/` |
| `RUN_TESTS=1` | corre también `tests/run-all.sh` (≈35 min) antes del commit |
| `KL_PORT=8948` | puerto local del servidor temporal (no usar 8946/8947) |

## Qué hace, por pasos
1. **Descargas con caché**: Wikipedia (todas las listas de todos los idiomas, revisión actual), OSM por país (Overpass; `fetch_geofabrik.py` si Overpass falla), Wikidata, portales municipales de `_v48/opendata_sources.json` (cada uno con su licencia).
2. **Geocodificación educada**: PDOK/BAG (CC0) para Países Bajos; Nominatim ≤1 consulta/s con User-Agent propio. Todo queda en `_v48/cache/*.jsonl` y no se repite.
3. **Dedupe central** (`_v48/nuevos48.py` con `_v48/dupes.Index`): un candidato **ya está** si coincide el id OSM o el Qid (también los alias de registros fusionados), o el nombre en la misma dirección, o el nombre a ≤30 m (≥2 palabras comunes, uno contenido en el otro, misma clave fonética, 1 letra de diferencia o inicial+apellido), o el mismo nombre a ≤300 m, o una errata a ≤80 m. Un año de nacimiento distinto impide la fusión.
4. **Altas** (`escribir48.py`) en el archivo de cada fuente, con su crédito y licencia; `altas/<día>.json` registra cada id añadido.
4b. **Fuentes con permiso escrito** (_v48/socios/fuentes.json, solo las cableadas): su lector relee la web del titular y tools/ciclo_calidad.py las procesa **calle por calle** (escribir → rectificar: dedupe común + misma fecha/apellido + retiradas, geocódigo calle+número verificado y coordenada de la fuente a ≤25 m del edificio, inscripción intacta, atribución y permiso → auditorías A/B/C independientes → corregir y repetir hasta APROBADO). Lo dudoso va a _v48/socios/sin-colocar-<fuente>.json, nunca al mapa. Pruebas: tests/ciclo-calidad-test.py. Punto de reanudación: _v48/socios/SIGUIENTE.md.
5. **Auditoría B** (duplicados difusos en todo el mapa, ≤150 m, similitud ≥0,88, mismo conjunto de palabras o contenido). Los pares nuevos se resuelven con `_v48/resolver_b.py`: entre fuentes distintas es la misma piedra salvo prueba en contra (Qids distintos, jun./sen., la inscripción nombra a otra persona); dentro de la misma fuente se respetan como dos piedras y se avisa a la fuente. Lo retirado se guarda íntegro con su motivo en `_v48/limpieza/retiradas-*.json`.
6. Teselas, pipeline (`--offline --strict`) y totales de los tests.
7. **Auditorías A** (recuento independiente y balance base − retiradas + altas) y **C** (≥100 altas al azar contrastadas en vivo con su fuente). Si alguna dice NO APROBADO, se para **sin** commit.
8. `colaboracion/para-fundaciones.csv` y `informes/actualizacion-AAAA-MM-DD.md`.

## Fuentes que NO se usan
holocaust.cz (permiso pendiente), Yad Vashem, Arolsen y todo sitio sin licencia abierta: ver `tools/fuentes-permiso.csv` (piedras declaradas y contacto público).
