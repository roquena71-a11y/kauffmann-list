#!/usr/bin/env bash
# Kauffmann List · actualizador de Stolpersteine desde fuentes LIBRES (v48).
# Relee OSM (Overpass), Wikidata, las listas de Wikipedia de todos los idiomas y los portales municipales con licencia abierta,
# añade SOLO las placas nuevas (dedupe común _v48/dupes.py), corre las 3 auditorías y hace un commit LOCAL en una rama nueva.
# NUNCA hace push, PR, publicación ni dispara workflows. No ejecuta tests/bump-version.py.
#
# Uso (desde cualquier sitio):   bash tools/actualizar-placas.sh            (todo)
#   Variables:  SKIP_FETCH=1   usa las cachés ya descargadas (no vuelve a pedir nada a la red salvo la geocodificación pendiente)
#               RUN_TESTS=1    corre además tests/run-all.sh (≈35 min) antes del commit
#               KL_PORT=8951   puerto local para el volcado de referencia (Chrome sin cabeza; bloquea kl-contador y *.workers.dev)
#               WP_PY=...      python con mwparserfromhell (por defecto /workspace/kl-wp-research/venv/bin/python)
# Salida: informes/actualizacion-AAAA-MM-DD.md (+ .json de las auditorías) y un commit local en la rama actualizacion-placas-AAAA-MM-DD.
# Si una auditoría dice NO APROBADO, el script se detiene ANTES del commit: revisar informes/ y _v48/.
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$(pwd); V=_v48; DAY=$(date +%F)
PY=${PY:-python3}
WP_PY=${WP_PY:-/workspace/kl-wp-research/venv/bin/python}
export PYTHONPATH="/workspace/venv-se/lib/python3.13/site-packages${PYTHONPATH:+:$PYTHONPATH}"
PORT=${KL_PORT:-8951}
LOG=informes/actualizacion-$DAY.log; mkdir -p informes
say(){ echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }
# --- 0. guardas
git diff --quiet && git diff --cached --quiet || { echo "Hay cambios sin commit: guárdalos antes (git status)."; exit 2; }
if pgrep -f "tests/run-all.sh" >/dev/null; then echo "run-all.sh está corriendo; espera"; exit 2; fi
BR=actualizacion-placas-$DAY
if [ "$(git branch --show-current)" != "$BR" ]; then git switch -c "$BR" 2>/dev/null || git switch "$BR"; fi
say "rama $BR (solo local; este script nunca hace push)"
# --- 1. descargas (con caché)
if [ "${SKIP_FETCH:-0}" != 1 ]; then
  say "Wikipedia: descubrir listas y releer la versión actual de cada una"
  [ -d $V/wp-raw ] && mv $V/wp-raw $V/wp-raw.prev-$DAY
  mkdir -p $V/wp-raw
  $WP_PY $V/find_lists.py >>"$LOG" 2>&1
  LANGS=$(ls $V/wp-raw/*-titles.json | xargs -n1 basename | sed 's/-titles.json//' | grep -vxE 'ru|frr' | tr '\n' ' ')
  $WP_PY $V/fetch_wp.py $LANGS >>"$LOG" 2>&1
  say "OSM (Overpass, por país)"; mkdir -p $V/osm.prev-$DAY; mv $V/osm/*.json $V/osm.prev-$DAY/ 2>/dev/null || true
  $PY $V/fetch_overpass48.py >>"$LOG" 2>&1
  say "Wikidata"; $PY $V/fetch_wd.py >>"$LOG" 2>&1; $PY $V/fetch_wd_addr.py >>"$LOG" 2>&1
  say "portales municipales"; FRESH=1 $PY $V/fetch_opendata.py >>"$LOG" 2>&1
fi
# --- 2. candidatos
say "parse + match Wikipedia"; $WP_PY $V/parse_wp.py >>"$LOG" 2>&1; $PY $V/match_wp.py >>"$LOG" 2>&1
$PY $V/prep_wdgeo48.py >>"$LOG" 2>&1
say "geocodificación (caché; PDOK/BAG para NL, Nominatim ≤1 consulta/s)"
ONLY=pdok $PY $V/geocode48.py $V/wp-sin-coord.json $V/wd-geo-input.json >>"$LOG" 2>&1
ONLY=nominatim $PY $V/geocode48.py $V/wp-sin-coord.json $V/wd-geo-input.json >>"$LOG" 2>&1
$PY $V/apply_geocode48.py >>"$LOG" 2>&1
WP_IN=$ROOT/$V/wp-geo-filas.json WP_SUF=geo- $PY $V/match_wp.py >>"$LOG" 2>&1
$PY $V/corrobora48.py >>"$LOG" 2>&1
WP_IN=$ROOT/$V/wp-corr-filas.json WP_SUF=corr- $PY $V/match_wp.py >>"$LOG" 2>&1
say "match OSM / Wikidata / portales"; $PY $V/match_osm.py >>"$LOG" 2>&1; (cd $V && $PY match_wd.py) >>"$LOG" 2>&1; $PY $V/build_opendata48.py >>"$LOG" 2>&1
$PY $V/fix_genid48.py >/dev/null && APPLY=1 $PY $V/fix_genid48.py >>"$LOG" 2>&1
say "dedupe central"; $PY $V/nuevos48.py | tee -a "$LOG"
# --- 3. escribir altas y colocar
say "escribir altas"; $PY $V/escribir48.py | tee -a "$LOG"
APPLY=1 $PY $V/anular_altas48.py >>"$LOG" 2>&1
# --- 3b. fuentes con PERMISO escrito (_v48/socios/fuentes.json, solo las ya cableadas en el mapa): lector + ciclo de calidad
#     calle por calle (tools/ciclo_calidad.py: escribir → rectificar → auditorías A/B/C → corregir, hasta APROBADO) y auditoría completa.
for K in $($PY -c "import json;print(' '.join(c['key'] for c in json.load(open('_v48/socios/fuentes.json')) if c.get('cableada')))"); do
  say "fuente con permiso $K: lector + ciclo de calidad calle por calle"
  if [ "${SKIP_FETCH:-0}" != 1 ]; then
    for F in $($PY -c "import json;print(' '.join(next(c for c in json.load(open('_v48/socios/fuentes.json')) if c['key']=='$K').get('refrescar',[])))"); do rm -f _v48/socios/$F; done
    $PY _v48/socios/fuente_$K.py --fetch >>"$LOG" 2>&1 || { say "lector $K falló"; exit 3; }
  fi
  $PY tools/ciclo_calidad.py --fuente $K --todas --rehacer >>"$LOG" 2>&1 || { say "ciclo de calidad $K: alguna calle NO APROBADO (ver _v48/socios/log/$K.log)"; exit 3; }
  $PY tools/ciclo_calidad.py --fuente $K --auditar-todo >>"$LOG" 2>&1 || { say "auditoría completa $K: NO APROBADO"; exit 3; }
done
say "colocar (dla/dlo de dibujo) solo las nuevas"; $PY $V/place48.py >>"$LOG" 2>&1
# --- 4. auditoría B primero (duplicados): si aparecen pares nuevos, se resuelven con las reglas de _v48/resolver_b.py
say "auditoría B (duplicados)"
if ! $PY tools/auditoria_b_duplicados.py >>"$LOG" 2>&1; then
  APPLY=1 $PY $V/fecha48.py >>"$LOG" 2>&1; $PY $V/triage_b.py >>"$LOG" 2>&1; APPLY=1 $PY $V/resolver_b.py >>"$LOG" 2>&1
  $PY tools/auditoria_b_duplicados.py | tee -a "$LOG" || { say "AUDITORÍA B: NO APROBADO tras resolver; revisar informes/auditoria-b-pares.csv"; exit 3; }
fi
# --- 5. teselas, pipeline y totales de los tests
$PY $V/align48.py >>"$LOG" 2>&1
say "volcado de referencia (Chrome local; contador bloqueado)"
$PY -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 & SRV=$!
trap 'kill $SRV 2>/dev/null || true' EXIT
sleep 2
$PY tests/v38/dump_reference.py http://127.0.0.1:$PORT/ /tmp/kl-ref-$DAY.json >>"$LOG" 2>&1
kill $SRV 2>/dev/null || true
$PY tests/v38/split.py build /tmp/kl-ref-$DAY.json >>"$LOG" 2>&1; $PY tests/v38/split.py check >>"$LOG" 2>&1
$PY -m pipeline build --offline --strict >>"$LOG" 2>&1
read ND NV < <($PY -c "import json;r=json.load(open('/tmp/kl-ref-$DAY.json'));print(r['ndata'],r['nvis'])")
fmt(){ $PY -c "print(f'{$1:,}'.replace(',', '.'))"; }
sed -i -E "s/^N_DATA, N_VIS = [0-9]+, [0-9]+/N_DATA, N_VIS = $ND, $NV/" tests/v24-align-check.py
sed -i -E "s/las [0-9.]+ placas idénticas campo a campo/las $(fmt $ND) placas idénticas campo a campo/" tests/v38-parity-check.py
say "total $ND placas, $NV visibles"
# --- 6. auditorías A y C + informe
set +e
$PY tools/auditoria_a_recuento.py --out informes/auditoria-a-$DAY.json | tee -a "$LOG"; A=${PIPESTATUS[0]}
$PY tools/auditoria_b_duplicados.py --out informes/auditoria-b-$DAY.json | tee -a "$LOG"; B=${PIPESTATUS[0]}
$PY tools/auditoria_c_fuentes.py --n 120 --out informes/auditoria-c-$DAY.json | tee -a "$LOG"; C=${PIPESTATUS[0]}
set -e
$PY tools/colaboracion.py >>"$LOG" 2>&1
$PY tools/informe_actualizacion.py "$DAY" "$ND" "$NV" | tee -a "$LOG"
if [ "${RUN_TESTS:-0}" = 1 ]; then say "tests/run-all.sh (≈35 min)"; bash tests/run-all.sh >>"$LOG" 2>&1 || { say "run-all.sh con fallos"; exit 4; }; fi
if [ $A -ne 0 ] || [ $B -ne 0 ] || [ $C -ne 0 ]; then say "alguna auditoría NO APROBADO (A=$A B=$B C=$C): no se hace commit"; exit 3; fi
# --- 7. commit LOCAL (nunca push)
git add -A   # todo lo regenerado (datos, teselas, api/, llms, index.html, informes); las cachés en bruto están en .gitignore
git commit -qm "actualización de placas $DAY (fuentes libres): total $ND, auditorías A/B/C APROBADO" && say "commit local $(git rev-parse --short HEAD) en $BR. No se ha publicado nada."
