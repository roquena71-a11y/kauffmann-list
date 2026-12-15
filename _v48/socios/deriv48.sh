#!/usr/bin/env bash
# Regenera solo lo derivado que copia align-v24 o depende de posiciones (sin place48 ni align48, que no deben cambiar el dibujo fijado a v47)
set -euo pipefail
cd /workspace/kl-mas-placas
export PYTHONPATH="/workspace/venv-se/lib/python3.13/site-packages"
md5sum data/align-v24.json data/*added*.json > /workspace/kl-align-fresh/md5-before-deriv.txt
python3 tests/v38/dump_reference.py http://127.0.0.1:8981/ /workspace/kl-align-fresh/ref-ciclo.json > /workspace/kl-align-fresh/dump-ref.log 2>&1; tail -1 /workspace/kl-align-fresh/dump-ref.log
python3 tests/v38/split.py build /workspace/kl-align-fresh/ref-ciclo.json
python3 tests/v38/split.py check | tail -1
python3 -m pipeline build --offline --strict 2>&1 | tail -2
md5sum -c /workspace/kl-align-fresh/md5-before-deriv.txt
echo DERIV_DONE
