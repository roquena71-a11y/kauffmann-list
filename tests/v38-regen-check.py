#!/usr/bin/env python3
"""v38: el resumen de la carga rápida está al día. Corre la carga completa (?tiles=0) en Chrome, vuelca lo que calcula el cliente
(tests/v38/dump_reference.py) y regenera data/v38 en una carpeta temporal (tests/v38/split.py build); cada archivo debe ser IDÉNTICO
byte a byte al de data/v38 (lite, points, search, ids/ y tiles/). Si cambian los datos o el código de fusión/diseño y no se regeneró, falla.
Uso: v38-regen-check.py BASE_URL   (BASE_URL sirve este mismo directorio)"""
import os, sys, subprocess, tempfile, filecmp
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
BASE = sys.argv[1]
PY = sys.executable
with tempfile.TemporaryDirectory(prefix='kl-v38-regen-') as tmp:
    ref = os.path.join(tmp, 'ref.json'); out = os.path.join(tmp, 'v38')
    subprocess.run([PY, os.path.join(ROOT, 'tests/v38/dump_reference.py'), BASE, ref], check=True)
    subprocess.run([PY, os.path.join(ROOT, 'tests/v38/split.py'), 'build', ref, '--out', out], check=True)
    have = os.path.join(ROOT, 'data/v38'); bad = []; n = 0
    for sub in ('', 'tiles', 'ids'):
        a, b = os.path.join(have, sub), os.path.join(out, sub)
        fa = sorted(f for f in os.listdir(a) if f.endswith('.json')); fb = sorted(f for f in os.listdir(b) if f.endswith('.json'))
        if fa != fb: bad.append(f'{sub or "."}: lista de archivos distinta'); continue
        for f in fa:
            n += 1
            if not filecmp.cmp(os.path.join(a, f), os.path.join(b, f), shallow=False): bad.append(os.path.join(sub, f))
    if bad:
        print('FALLA v38 regen: data/v38 no coincide con lo que calcula la carga completa (regenerar con tests/v38/split.py build):', bad[:10]); sys.exit(1)
    print(f'OK v38 regen: {n} archivos de data/v38 idénticos byte a byte a los regenerados desde la carga completa')
