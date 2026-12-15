"""Regresión (auditoría v48): «Recordar» (vigilia) en pausa durante la vista general y luego «Seguir» daba TypeError
(tour[-1] no existe: vigil.stop pasaba a -1 tras stop-- y stop++) y la vigilia se quedaba parada.
Uso: python3 tests/vigil-pausa-check.py http://127.0.0.1:8899/   (necesita playwright y Chrome; no publica nada)"""
import sys
from playwright.sync_api import sync_playwright
url = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    c = b.new_context(viewport={'width': 1366, 'height': 800}, service_workers='block')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*workers.dev/**', lambda r: r.abort())   # nunca al contador
    pg.goto(url + '?intro=0', wait_until='load')
    pg.wait_for_function('typeof DATA !== "undefined" && typeof map !== "undefined" && map && map.loaded && map.loaded()', timeout=120000)
    pg.evaluate('document.getElementById("intro") && (document.getElementById("intro").hidden = true)')
    pg.evaluate('startVigil()')
    pg.wait_for_function('vigil.on === true && DATA.length > 0', timeout=180000)
    pg.wait_for_timeout(300)
    assert pg.evaluate('vigil.stop') == -1, 'la vigilia debería estar en la vista general'
    pg.click('#vigilPause'); pg.wait_for_timeout(200)
    assert pg.evaluate('vigil.paused') is True
    pg.click('#vigilPause'); pg.wait_for_timeout(800)
    st = pg.evaluate('({stop: vigil.stop, on: vigil.on, paused: vigil.paused, timers: vigil.timers.length})')
    pg.evaluate('stopVigil()')
    assert not errs, errs
    assert st['on'] and not st['paused'] and st['stop'] >= -1 and st['timers'] >= 1, st
    b.close()
print('vigil-pausa-check: OK')
