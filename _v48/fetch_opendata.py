#!/usr/bin/env python3
"""Descarga los portales open data de opendata_sources.json a opendata/raw/<key>.<fmt> (caché: no repite si existe y FRESH=0)."""
import json, os, sys, urllib.request, time
D = os.path.dirname(os.path.abspath(__file__)); UA = 'KauffmannListBot/0.2 (info@kauffmannlist.com)'
os.makedirs(D + '/opendata/raw', exist_ok=True)
for s in json.load(open(D + '/opendata_sources.json')):
    p = D + '/opendata/raw/%s.%s' % (s['key'], s['fmt'])
    if os.path.exists(p) and os.environ.get('FRESH') != '1': print(s['key'], 'caché'); continue
    try:
        if s.get('insecure'):   # certificado autofirmado del portal municipal (datos públicos, solo lectura)
            import subprocess; b = subprocess.run(['curl', '-skL', '-A', UA, s['url']], capture_output=True, check=True).stdout
        else: b = urllib.request.urlopen(urllib.request.Request(s['url'], headers={'User-Agent': UA}), timeout=120).read()
        open(p, 'wb').write(b); print(s['key'], len(b), 'bytes')
    except Exception as e: print(s['key'], 'FALLA', e)
    time.sleep(1)
