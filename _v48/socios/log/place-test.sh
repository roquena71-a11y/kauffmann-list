cd /workspace/kl-mas-placas
export PYTHONPATH=/workspace/venv-se/lib/python3.13/site-packages
python3 -m http.server 8964 --bind 127.0.0.1 >/dev/null 2>&1 & A=$!
python3 -m http.server 8965 --bind 127.0.0.1 --directory /workspace/countries-proto-v20r4 >/dev/null 2>&1 & B=$!
sleep 1
V20_DATA=/workspace/v21-data/place V20_RENDERED_JSON=/workspace/v21-data/out/v20-rendered-vis.json python3 tests/v21-new-render-placement.py http://127.0.0.1:8964/ --v20-url http://127.0.0.1:8965/ > _v48/socios/log/run-all-place.log 2>&1; echo "EXIT=$?" >> _v48/socios/log/run-all-place.log
kill $A $B
