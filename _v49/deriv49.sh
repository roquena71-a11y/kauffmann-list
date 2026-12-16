#!/usr/bin/env bash
# v49: regenera lo derivado (teselas v38 y pipeline offline) tras escribir y colocar las altas; no toca align-v24 ni los data/*added*.json
set -euo pipefail
cd /workspace/kl-mas-placas
export PYTHONPATH="/workspace/venv-se/lib/python3.13/site-packages"
W=/workspace/kl-kiel-v49/deriv; mkdir -p $W
md5sum data/align-v24.json data/*added*.json > $W/md5-before-deriv.txt
python3 tests/v38/dump_reference.py http://127.0.0.1:8981/ $W/ref-ciclo.json > $W/dump-ref.log 2>&1; tail -1 $W/dump-ref.log
python3 tests/v38/split.py build $W/ref-ciclo.json
python3 tests/v38/split.py check | tail -1
python3 -m pipeline build --offline --strict 2>&1 | tail -2
md5sum -c --quiet $W/md5-before-deriv.txt
echo DERIV_DONE
