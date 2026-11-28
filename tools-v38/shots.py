"""Capturas 390x844 (retina x2) de la versión actual vs el prototipo: a los 20 s con Slow 4G + CPU x4, al terminar de cargar, y tras acercarse a Colonia.
Uso: shots.py BASE ETIQUETA OUT_DIR"""
import asyncio, sys, os
from playwright.async_api import async_playwright
BASE, TAG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
READY = "(typeof DATA!=='undefined' && DATA.length>60000) || window.KL_OV"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        # A) lo que ve el usuario a los 20 s con Slow 4G + CPU x4
        ctx = await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True, device_scale_factor=2, service_workers='block', locale='es-ES')
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await cdp.send('Network.enable'); await cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
        await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'downloadThroughput': 1.6e6/8, 'uploadThroughput': 0.75e6/8, 'latency': 150})
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        await pg.goto(BASE+'index.html?intro=0&lang=es', wait_until='commit')
        await pg.wait_for_timeout(20000)
        await pg.screenshot(path=f'{OUT}/{TAG}-1-a-los-20s-slow4g.png')
        await ctx.close()
        # B y C) sin limitar
        ctx = await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True, device_scale_factor=2, service_workers='block', locale='es-ES')
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(BASE+'index.html?intro=0&lang=es', wait_until='load')
        await pg.wait_for_function(READY, timeout=120000); await pg.wait_for_timeout(5000)
        await pg.screenshot(path=f'{OUT}/{TAG}-2-primera-carga.png')
        await pg.evaluate("void map.jumpTo({center:[6.9603,50.9375], zoom:15.2, pitch:50, bearing:-20})")
        await pg.wait_for_function("window.KLAlign && KLAlign.ready", timeout=120000)
        await pg.wait_for_timeout(6000)
        await pg.screenshot(path=f'{OUT}/{TAG}-3-zoom-colonia.png')
        print(TAG, 'errores', errs)
        await b.close()
asyncio.run(main())
