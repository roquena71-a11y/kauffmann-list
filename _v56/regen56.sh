#!/bin/bash
# v56: rehace la fuente Hamburgo y todo lo derivado (mismos pasos que tools/ciclo_reconstruir.sh, colocando solo las altas v56).
set -euo pipefail
cd /workspace/wt-v56-hamburg
export PYTHONPATH="/workspace/venv-se/lib/python3.13/site-packages"
git checkout -q -- data/v38 data/lamparas _v52/lamparas-informe.json data/search api tests/v24-align-check.py tests/v38-parity-check.py sitemap.xml 2>/dev/null || true
rm -f _v48/socios/estado-hamburg.json _v48/socios/ya-esta-hamburg.json _v48/socios/sin-colocar-hamburg.json _v48/socios/excluidas-hamburg.json data/hamburg-added-20261220.json _v48/altas/socios-hamburg.json _v48/socios/log/hamburg.log
python3 -c "
import sys, json; sys.path.insert(0, 'tools'); import ciclo_calidad as CC
cfg = CC.load_cfg('hamburg'); j = CC.load_data(cfg); j['stones'] = []
json.dump(j, open(CC.data_path(cfg), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))"   # archivo vacío: app3d.js ya lo lista
python3 _v56/ciclo_rapido.py --fuente hamburg --todas > /tmp/kl-v56-ciclo5.log 2>&1; tail -1 /tmp/kl-v56-ciclo5.log
python3 tools/ciclo_calidad.py --fuente hamburg --auditar-todo --offline > /tmp/kl-v56-audfull.json; python3 -c "import json; v=json.load(open('/tmp/kl-v56-audfull.json')); print('auditar-todo', {k:x['ok'] for k,x in v.items()})"
python3 tools/ciclo_cablear.py --fuente hamburg --altas-solo
md5sum data/*-added-*.json data/stones.json data/align-v24.json | grep -v hamburg > /tmp/kl-v56-md5-preplace.txt
python3 _v56/place56.py > /tmp/kl-v56-place.log 2>&1; tail -4 /tmp/kl-v56-place.log
md5sum -c --quiet /tmp/kl-v56-md5-preplace.txt && echo OTROS_INTACTOS
python3 _v48/align48.py
python3 -m http.server 8988 --bind 127.0.0.1 >/dev/null 2>&1 & SRV=$!
trap 'kill $SRV 2>/dev/null || true' EXIT
sleep 2
python3 tests/v38/dump_reference.py http://127.0.0.1:8988/ /tmp/kl-v56-ref.json > /tmp/kl-v56-dump.log 2>&1; tail -1 /tmp/kl-v56-dump.log
kill $SRV 2>/dev/null || true
python3 tests/v38/split.py build /tmp/kl-v56-ref.json > /tmp/kl-v56-split.log 2>&1; tail -1 /tmp/kl-v56-split.log
python3 tests/v38/split.py check | tail -1
python3 tools/lamparas_v52.py > /tmp/kl-v56-lamp.log 2>&1; head -1 /tmp/kl-v56-lamp.log | cut -c1-200
python3 -m pipeline build --offline --strict > /tmp/kl-v56-pipe.log 2>&1; tail -1 /tmp/kl-v56-pipe.log
read ND NV < <(python3 -c "import json;r=json.load(open('/tmp/kl-v56-ref.json'));print(r['ndata'],r['nvis'])")
fmt(){ python3 -c "print(f'{$1:,}'.replace(',', '.'))"; }
sed -i -E "s/^N_DATA, N_VIS = [0-9]+, [0-9]+/N_DATA, N_VIS = $ND, $NV/" tests/v24-align-check.py
sed -i -E "s/las [0-9.]+ placas idénticas campo a campo/las $(fmt $ND) placas idénticas campo a campo/" tests/v38-parity-check.py
PATH=/workspace/v24-data/venv-runall-v32/bin:$PATH python3 tools/agentes_manifest.py | tail -1
echo "total $ND placas, $NV visibles"; echo REGEN_DONE
