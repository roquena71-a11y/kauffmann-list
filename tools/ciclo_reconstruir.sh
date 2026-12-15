#!/usr/bin/env bash
# Reconstruye lo derivado del mapa tras cablear o cambiar una fuente (mismos pasos 5 de tools/actualizar-placas.sh):
# colocar (dla/dlo) las altas, auditoría B, align, volcado de referencia con Chrome local (contador bloqueado), teselas v38,
# pipeline --offline --strict y totales de los tests. NUNCA publica ni hace push. Uso: bash tools/ciclo_reconstruir.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PY:-python3}; PORT=${KL_PORT:-8951}
export PYTHONPATH="/workspace/venv-se/lib/python3.13/site-packages${PYTHONPATH:+:$PYTHONPATH}"
case "$PORT" in 8946|8947) echo 'puerto reservado'; exit 2;; esac
$PY _v48/place48.py > /tmp/kl-place48.log 2>&1; tail -2 /tmp/kl-place48.log
$PY tools/auditoria_b_duplicados.py | tail -2
$PY _v48/align48.py
$PY -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1 & SRV=$!
trap 'kill $SRV 2>/dev/null || true' EXIT
sleep 2
$PY tests/v38/dump_reference.py http://127.0.0.1:$PORT/ /tmp/kl-ref-ciclo.json > /tmp/kl-dump.log 2>&1; tail -1 /tmp/kl-dump.log
kill $SRV 2>/dev/null || true
$PY tests/v38/split.py build /tmp/kl-ref-ciclo.json > /tmp/kl-split.log 2>&1
$PY tests/v38/split.py check | tail -1
$PY -m pipeline build --offline --strict > /tmp/kl-pipe.log 2>&1; tail -1 /tmp/kl-pipe.log
read ND NV < <($PY -c "import json;r=json.load(open('/tmp/kl-ref-ciclo.json'));print(r['ndata'],r['nvis'])")
fmt(){ $PY -c "print(f'{$1:,}'.replace(',', '.'))"; }
sed -i -E "s/^N_DATA, N_VIS = [0-9]+, [0-9]+/N_DATA, N_VIS = $ND, $NV/" tests/v24-align-check.py
sed -i -E "s/las [0-9.]+ placas idénticas campo a campo/las $(fmt $ND) placas idénticas campo a campo/" tests/v38-parity-check.py
echo "total $ND placas, $NV visibles"
