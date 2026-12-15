"""Regresión (auditoría v48): la capa de inscripciones (plaquetext.js) debe montarse en cuanto el ESTILO está listo, aunque haya
teselas cargándose (antes esperaba a map.isStyleLoaded(), falso mientras llega cualquier tesela → fallo intermitente de v26 C2).
Se frena la red (CDP) para que las teselas sigan llegando y se comprueba que la capa aparece mientras isStyleLoaded() es falso.
Uso: python3 tests/plaquetext-install-check.py http://127.0.0.1:8899/   (playwright + Chrome; no publica nada)"""
import sys
from playwright.sync_api import sync_playwright
url = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    c = b.new_context(viewport={'width': 412, 'height': 915}, is_mobile=True, has_touch=True, service_workers='block')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*workers.dev/**', lambda r: r.abort())
    pg.goto(url + 'index.html?intro=0&lang=es', wait_until='domcontentloaded', timeout=120000)
    pg.wait_for_function("window.map && map.getSource('pts') && typeof loadPlaqueText === 'function'", timeout=120000)
    cdp = c.new_cdp_session(pg); cdp.send('Network.enable')
    # red muy lenta: las teselas del mapa base siguen llegando durante varios segundos
    cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 400, 'downloadThroughput': 60000, 'uploadThroughput': 30000})
    pg.evaluate("void map.jumpTo({center:[13.3880, 52.5170], zoom:19.6, pitch:42, bearing:0})")
    pg.wait_for_function("!map.isStyleLoaded()", timeout=10000)
    pg.evaluate("loadPlaqueText()")
    # el script llega por la red lenta; en cuanto exista, la capa debe montarse aunque sigan cargando teselas
    pg.wait_for_function("window.KLPlaqueText !== undefined", timeout=60000)
    res = pg.evaluate("""() => new Promise(res => { const t0 = performance.now();
        const tick = () => { if (map.getLayer('plaque-text') || performance.now() - t0 > 2000) res({layer: !!map.getLayer('plaque-text'),
            styleLoadedYa: map.isStyleLoaded(), ms: Math.round(performance.now() - t0), backend: KLPlaqueText.state().backend});
          else setTimeout(tick, 50); }; tick(); })""")
    b.close()
assert not errs, errs
assert res['layer'], f'la capa de inscripciones no se montó en 2 s: {res}'
print(f"plaquetext-install-check: OK (capa montada en {res['ms']} ms; teselas aún cargando: {not res['styleLoadedYa']})")
