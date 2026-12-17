#!/usr/bin/env bash
# PUERTA DE CALIDAD PERMANENTE de la Lista Kauffmann (orden de Carlos, 14-12-2026: «este código nunca tenga un BUG»).
# Corre TODO, sin omitir nada, sobre el commit actual (HEAD) con el árbol limpio:
#   1. eslint (reglas recomendadas) sobre todo el JavaScript publicado
#   2. ruff (errores reales de Python: sintaxis, nombres sin definir, redefiniciones) sobre tools/, tests/, pipeline/, api/
#   3. html-validate sobre todas las páginas publicadas
#   4. la batería completa tests/run-all.sh (incluye noscript-check y axe en todas las páginas), con REQUIRE_OAV=1,
#      SIN KL_PREPUBLICACION, SIN SKIP_COUNTRY_BUTTONS, y fallando si cualquier prueba sale «omitido».
# Si todo pasa, deja el sello .git/kl-puerta/<hash-de-HEAD>.ok. El gancho .githooks/pre-push no deja subir ningún commit sin
# su sello (así la batería lenta no se repite al subir). Nada aquí publica ni manda nada a la red del contador.
# Uso:  tests/puerta-calidad.sh            (todo; ~1–2 h con la máquina libre)
#       tests/puerta-calidad.sh --rapida   (solo 1–3 + pruebas sin navegador; NO deja sello)
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT=$(pwd)
TOOLS=${KL_LINT_TOOLS:-/workspace/kl-auditoria-tools}
VENV=${KL_VENV:-/workspace/v24-data/venv-runall-v32}
LOGDIR=${KL_PUERTA_LOGS:-$ROOT/_v48/auditoria-codigo/log}
mkdir -p "$LOGDIR"
RAPIDA=0; [ "${1:-}" = "--rapida" ] && RAPIDA=1
fail(){ echo "PUERTA: FALLA — $*" >&2; exit 1; }

[ -x "$TOOLS/node_modules/.bin/eslint" ] || fail "falta eslint en $TOOLS (cd $TOOLS && npm i eslint@9 @eslint/js@9 globals html-validate)"
[ -x "$TOOLS/venv/bin/ruff" ] || fail "falta ruff en $TOOLS/venv (python3 -m venv $TOOLS/venv && $TOOLS/venv/bin/pip install ruff)"
[ -x "$VENV/bin/python" ] || fail "falta el venv de pruebas $VENV (playwright, shapely, openapi-spec-validator)"
[ "${KL_PREPUBLICACION:-0}" = 0 ] || fail "KL_PREPUBLICACION=1 omite la puerta de versión: la puerta no admite omisiones"
[ -z "${SKIP_COUNTRY_BUTTONS:-}" ] || fail "SKIP_COUNTRY_BUTTONS omite pruebas: la puerta no admite omisiones"
if [ $RAPIDA = 0 ] && [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  fail "hay cambios sin commit: la puerta se pasa sobre un commit exacto (git status)"
fi
HEAD=$(git rev-parse HEAD)
STAMP_DIR="$(git rev-parse --git-dir)/kl-puerta"
echo "PUERTA: commit $HEAD ($(date '+%Y-%m-%d %H:%M %Z'))"

JS="source-links.js dedupe.js counter.js app3d.js people.js columns.js lamparas.js imagery.js mapui.js mejoras.js plaquetext.js sw.js 2d/app.js proyecto/proyecto.js"
echo "[1/4] eslint"
KL_LINT_TOOLS="$TOOLS" "$TOOLS/node_modules/.bin/eslint" -c tests/lint/eslint.config.mjs --no-config-lookup --max-warnings 0 $JS
echo "[2/4] ruff"
"$TOOLS/venv/bin/ruff" check --config tests/lint/ruff.toml --no-cache tools tests pipeline api
echo "[3/4] html-validate"
"$TOOLS/node_modules/.bin/html-validate" -c tests/lint/htmlvalidate.json index.html 404.html impressum.html datenschutz.html correcciones.html 2d/index.html proyecto/index.html proyecto/blatt-de.html proyecto/blatt-en.html

export PATH="$VENV/bin:$PATH" PYTHON="$VENV/bin/python" REQUIRE_OAV=1
export V20_CLIENT=${V20_CLIENT:-/workspace/countries-proto-v20r4}
export V21_CLIENT=${V21_CLIENT:-/workspace/wt-v21-990ddc10}
export V22_DATA=${V22_DATA:-/workspace/v22-data}
export V22_NEAR_DIR=${V22_NEAR_DIR:-/workspace/v22-data/near}
for d in "$V20_CLIENT" "$V21_CLIENT"; do [ -d "$d" ] || fail "falta $d (comparación de dibujo con versiones anteriores)"; done
[ -d "$V22_NEAR_DIR" ] || [ -d "$V22_DATA/near" ] || fail "faltan los datos OSM de V22_DATA/V22_NEAR_DIR"

if [ $RAPIDA = 1 ]; then
  echo "[4/4] (rápida) pruebas sin navegador"
  sed -n '1,/^# v19+/p' tests/run-all.sh > /tmp/kl-puerta-rapida.sh
  # el extracto vive en /tmp: su «cd $(dirname $0)/..» llevaría a /, así que se fija la raíz del repo
  sed -i 's|^cd "$(dirname "$0")/.."$|cd "'"$ROOT"'"|' /tmp/kl-puerta-rapida.sh
  grep -q "^cd \"$ROOT\"$" /tmp/kl-puerta-rapida.sh || fail "no se pudo fijar la raíz en el extracto rápido"
  sh /tmp/kl-puerta-rapida.sh
  echo "PUERTA RÁPIDA: OK (sin sello: falta la batería completa)"
  exit 0
fi

echo "[4/4] batería completa tests/run-all.sh (log: $LOGDIR/run-all-$HEAD.log)"
LOG="$LOGDIR/run-all-$HEAD.log"
if ! sh tests/run-all.sh > "$LOG" 2>&1; then tail -40 "$LOG"; fail "tests/run-all.sh"; fi
grep -q "^run-all: OK" "$LOG" || fail "run-all no terminó con «run-all: OK»"
if grep -n "omitido\|AVISO: puerta de versión omitida" "$LOG"; then fail "hay pruebas omitidas (ver arriba)"; fi
# el commit no puede haber cambiado mientras corría
[ "$(git rev-parse HEAD)" = "$HEAD" ] || fail "HEAD cambió durante la batería"
[ -z "$(git status --porcelain --untracked-files=no)" ] || fail "la batería dejó archivos versionados modificados: $(git status --porcelain --untracked-files=no | head -5)"
mkdir -p "$STAMP_DIR"
{ echo "commit=$HEAD"; echo "fecha=$(date -Iseconds)"; echo "log=$LOG"; sha256sum "$LOG"; } > "$STAMP_DIR/$HEAD.ok"
echo "PUERTA: OK — sello $STAMP_DIR/$HEAD.ok"
