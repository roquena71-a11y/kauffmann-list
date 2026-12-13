# JSON para agentes siempre al día (v49-json, solo local hasta «Pública»)

## Qué había
- Datos en vivo = main = pipeline offline (verificado byte a byte el 13-dic-2026; la única diferencia al regenerar es la fecha).
- publicar.yml solo se lanzaba a mano (`workflow_dispatch`); último run 6-dic. Nada vigilaba la frescura.
- `pipeline/cache` (2.010 archivos, Wikidata del 18–20 nov) está versionada y sin caducidad: relanzar el workflow NO releía Wikidata.
- `generated` solo trae la fecha (sin hora), sin commit, sin sha256, sin recuento de placas (101.305 solo está en data/v38/lite.json).

## Qué añade
| Archivo | Para qué |
|---|---|
| `tools/agentes_manifest.py` | Escribe `api/index.json`: `generated_at` UTC, `data_date`, versión de la app, commit, recuentos (placas, personas por familia), fechas de los snapshots (OSM, Wikidata, caché de Wikidata) y sha256 de 44 archivos de entrada + digest. |
| `tests/agentes-json-check.py` | `--site`: parsea todo api/ y comprueba sha256, recuentos (people_total = suma de familias; placas lite.json = api/index.json = index.html), fechas (llms, sitemap, API), versión de la app. `--live`: sitio en vivo (200, sha256 = índice, CORS `*`, content-type, antigüedad, commit esperado). |
| `pipeline/agents.py` | llms.txt enlaza `/api/index.json` en «Start here»; el api-catalog lo anuncia como `status`. |
| `pipeline/http.py` | `KL_CACHE_MAX_AGE_DAYS=N`: caduca la caché (solo online). Sin la variable, igual que antes. + test. |
| `publicar.yml` | Trigger `push` a main (el push a main = «Pública»); input `refrescar_wikidata`; genera el índice, valida el JSON antes de montar el sitio y comprueba el sitio EN VIVO tras desplegar. |
| `vigilante-json.yml` | Diario 05:17 UTC, solo lectura: falla si datos > 8 días, sha256/CORS/content-type mal, o main lleva > 2 h sin publicarse. |

## Pruebas locales hechas (13-dic-2026)
Build offline --strict (82 s) → manifest → `--site . --full` OK (12.958 JSON); unittest 78 OK; ai-door-check 0 errores; version-test OK;
checker `--live` contra servidor local: OK, y falla correctamente con commit distinto, datos de 12,8 días y llms.txt manipulado.
NO se corrió tests/run-all.sh (≈35 min): no se tocó app, mapa ni datos.

## Activar
Solo con «Pública»: push fast-forward de esta rama a main (dispara publicar.yml con el índice, y activa el vigilante).
