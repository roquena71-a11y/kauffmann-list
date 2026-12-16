"""place48 escribe compacto: devuelve moers/krefeld al formato indentado original y comprueba que ninguna placa anterior cambió."""
import json, subprocess, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
for f in ['data/moers-added-20261121.json', 'data/krefeld-added-20261121.json']:
    raw0 = subprocess.run(['git', 'show', 'HEAD:' + f], capture_output=True, text=True).stdout
    j = json.load(open(f, encoding='utf-8'))
    open(f, 'w', encoding='utf-8').write(json.dumps(j, ensure_ascii=False, indent=2) + ('\n' if raw0.endswith('\n') else ''))
    old = {s['id']: s for s in json.loads(raw0)['stones']}
    ch = [s['id'] for s in j['stones'] if s['id'] in old and s != old[s['id']]]
    print(f, 'placas anteriores cambiadas:', len(ch), 'total', len(j['stones']))
