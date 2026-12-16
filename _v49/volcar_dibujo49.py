"""Vuelca la posición DIBUJADA (_dla/_dlo/_ang) de todas las placas con la carga completa (?tiles=0), como tests/v22-new-render-placement.py."""
import asyncio, json, sys
from playwright.async_api import async_playwright
BASE, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
        ctx = await b.new_context(viewport={'width': 1280, 'height': 800}, service_workers='block', locale='es-ES')
        await ctx.route(lambda u: 'kl-contador' in u or 'workers.dev' in u, lambda r: r.abort())
        pg = await ctx.new_page()
        await pg.goto(BASE + 'index.html?tiles=0&intro=0&lang=es', wait_until='load', timeout=120000)
        await pg.wait_for_function("typeof DATA!=='undefined' && DATA.length>100000 && DATA.every(s=>s._dla!==undefined || s._aliasOf) && (!window.KLAlign || KLAlign.ready)", timeout=600000)
        rows = await pg.evaluate("() => DATA.map(s => [String(s.id), s.src||null, s.cc||'DE', s.a||null, s.la, s.lo, s._dla??null, s._dlo??null, s._ang||0, s._aliasOf?1:0])")
        json.dump(rows, open(OUT, 'w')); print('volcadas', len(rows))
        await b.close()
asyncio.run(main())
