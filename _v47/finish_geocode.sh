#!/bin/bash
# v47: cierra la geocodificación de las listas de Wikipedia. NO publica, NO hace push ni merge. Ejecutar SOLO cuando
# _v47/geocode-progress.txt diga TERMINADO y no esté corriendo tests/run-all.sh (toca data/ y tests/). Uso (desatado):
#   setsid nohup bash _v47/finish_geocode.sh > /tmp/kl-finish-geocode.log 2>&1 < /dev/null &
# Después: tests/run-all.sh (desatado, ≈35 min) y commit local.
set -euo pipefail
cd "$(dirname "$0")/.."
V=_v47
PY3=${PY3:-python3}                         # python3 del sistema (playwright); shapely/numpy vienen de /workspace/venv-se
export PYTHONPATH="/workspace/venv-se/lib/python3.13/site-packages${PYTHONPATH:+:$PYTHONPATH}"
PORT=${KL_FINISH_PORT:-8947}
say(){ echo "[$(date '+%F %T')] $*"; }
# --- 0. guardas
grep -q TERMINADO $V/geocode-progress.txt || { echo "La geocodificación no ha terminado ($(cat $V/geocode-progress.txt)). No se ejecuta."; exit 2; }
if pgrep -f "_v47/geocode.py" >/dev/null; then echo "geocode.py sigue corriendo"; exit 2; fi
if pgrep -f "tests/run-all.sh" >/dev/null; then echo "run-all.sh está corriendo; espera"; exit 2; fi
git branch --show-current | grep -q '^v47-mejoras-local$' || { echo "rama distinta de v47-mejoras-local"; exit 2; }
cp -n data/wp47-added-20261206.json $V/wp47-added-antes-geo.json || true   # copia de seguridad (se borra en la limpieza final)
cp -n $V/wp-nuevos.json $V/wp-nuevos-sin-geo.json || true                    # wp-nuevos.json original (solo coordenadas del artículo)
# el archivo wpgeo47 está registrado en app3d.js: vacío mientras se deduplica (si no, las filas geocodificadas se compararían consigo mismas)
echo '{"meta":{"count":0},"stones":[]}' > data/wpgeo47-added-20261206.json
# --- 1. filas geocodificadas válidas (casa, sin atípicos) y dedupe contra las placas actuales (mismas reglas que match_wp.py)
say "apply_geocode"; $PY3 $V/apply_geocode.py
say "match_wp (dedupe de las geocodificadas)"; WP_IN=$V/wp-geo-filas.json WP_SUF=geo- $PY3 $V/match_wp.py
# --- 2. unir a wp47: wp-nuevos-sin-geo.json (coordenadas del artículo) + wp-geo-nuevos.json (Nominatim)
$PY3 - <<'PYEOF'
import json
a = json.load(open('_v47/wp-nuevos-sin-geo.json')); b = json.load(open('_v47/wp-geo-nuevos.json'))
json.dump(a + b, open('_v47/wp-nuevos-todas.json', 'w'), ensure_ascii=False)
print('wp47: %d con coordenadas del artículo + %d geocodificadas = %d' % (len(a), len(b), len(a) + len(b)))
PYEOF
say "build_wp"; WP_NUEVOS=$V/wp-nuevos-todas.json $PY3 $V/build_wp.py
say "audit_fixes"; $PY3 $V/audit_fixes.py
say "place_wp"; $PY3 $V/place_wp.py
# --- 3. recarga completa en Chrome, teselas, sitio
say "dump_reference"
$PY3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 & SRV=$!
trap 'kill $SRV 2>/dev/null || true' EXIT
sleep 2
$PY3 tests/v38/dump_reference.py http://127.0.0.1:$PORT/ /tmp/kl-ref-wp.json
kill $SRV 2>/dev/null || true
say "split.py build"; $PY3 tests/v38/split.py build /tmp/kl-ref-wp.json; $PY3 tests/v38/split.py check
say "pipeline build"; $PY3 -m pipeline build --offline --strict
# --- 4. totales en los tests y en la documentación
read ND NV < <($PY3 -c "import json;r=json.load(open('/tmp/kl-ref-wp.json'));print(r['ndata'],r['nvis'])")
NEWTOT=$($PY3 -c "import json;print(sum(len(json.load(open('data/%s-added-20261206.json'%f))['stones']) for f in ('wp47','wpgeo47')))")
NGEO=$($PY3 -c "import json;print(len(json.load(open('data/wpgeo47-added-20261206.json'))['stones']))")
say "total $ND visibles $NV (wp47: $NEWTOT)"
fmt(){ $PY3 -c "print(f'{$1:,}'.replace(',', '.'))"; }
sed -i -E "s/^N_DATA, N_VIS = [0-9]+, [0-9]+/N_DATA, N_VIS = $ND, $NV/" tests/v24-align-check.py
sed -i -E "s/las [0-9.]+ placas idénticas campo a campo/las $(fmt $ND) placas idénticas campo a campo/" tests/v38-parity-check.py
sed -i -E "s/\*\*14\.607 nuevas\*\* con coordenadas propias del artículo/**$(fmt $NEWTOT) nuevas** (14.607 con coordenadas propias del artículo en data\/wp47-added-20261206.json, familia cc-by-sa; $(fmt $NGEO) geocodificadas por dirección con Nominatim, en data\/wpgeo47-added-20261206.json, familia cc-by-sa-odbl: CC BY-SA 4.0 + ODbL 1.0)/; s/Las filas sin coordenadas no se añadieron \(no se geocodificó\)\./Las filas sin coordenadas se geocodificaron por dirección + ciudad (Nominatim, ≤1 consulta\/s, solo aciertos a nivel de casa; campo \`geo\`); las que no se pudieron geocodificar no se añadieron./" LICENCIAS.md
grep -rln "90\.083\|90083" tests/*.py tests/*.cjs tests/*.mjs 2>/dev/null | grep -v "v24-align-check\|v38-parity-check" || true   # otros tests con el total antiguo: revisar a mano
# --- 5. versión (v47 sin publicar: --sync no sube el número; BUMP_FLAG="" sube a v48)
say "bump-version"
$PY3 tests/bump-version.py ${BUMP_FLAG---sync}
cat >> $V/PROGRESO.md <<EOF
- $(date '+%F %H:%M') (Berlín) finish_geocode.sh ejecutado: total $ND / $NV visibles (wp47 $NEWTOT). SIGUIENTE: tests/run-all.sh (≈35 min, desatado) → «FALLOS: ninguno» → commit local. No publicar.
EOF
say "LISTO: total $ND / $NV visibles. Falta: run-all.sh y commit local."
