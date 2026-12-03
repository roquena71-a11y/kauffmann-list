#!/usr/bin/env python3
"""v44: la marca nueva (concepto 3) en la cabecera, para quien ya se saltó la portada.
Comprueba (sin red externa, intro=0): el cuadrado dorado CSS se sustituye por icons/logo-cabecera.webp
(alt="" / aria-hidden), el título sigue siendo texto HTML, la marca mide unos 28–40 px y no se solapa
con el título ni con el botón del menú en 412×915, 1280×800, 320×568 y 667×375; no desplaza el menú;
el archivo está en SHELL. El mapa 2D no tiene esta cabecera.
Uso: python3 tests/v44-logo-cabecera-check.py http://127.0.0.1:PORT/"""
import asyncio, os, re, sys
from playwright.async_api import async_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8899/').rstrip('/') + '/'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CHROME = os.environ.get('CHROME_BIN', '/usr/bin/google-chrome')
ARGS = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage']
fails = []

def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()

mark = os.path.join(ROOT, 'icons/logo-cabecera.webp')
if not os.path.exists(mark):
    fails.append('falta icons/logo-cabecera.webp')
elif os.path.getsize(mark) > 30 * 1024:
    fails.append(f'icons/logo-cabecera.webp pesa {os.path.getsize(mark)} B (> 30 KB)')

html, sw, html2d = rd('index.html'), rd('sw.js'), rd('2d/index.html')
if re.search(r'<span class="plate"', html):
    fails.append('index.html sigue usando el <span class="plate"> vacío (cuadrado CSS)')
m = re.search(r'<img class="plate"[^>]*>', html)
if not m:
    fails.append('index.html sin <img class="plate"> en la cabecera')
else:
    tag = m.group(0)
    if 'alt=""' not in tag:
        fails.append('el logo de la cabecera debe ser decorativo (alt="")')
    if 'aria-hidden="true"' not in tag:
        fails.append('el logo de la cabecera debe llevar aria-hidden="true"')
    src = re.search(r'src="([^"]+)"', tag)
    if not src or src.group(1) != 'icons/logo-cabecera.webp':
        fails.append(f'src inesperado: {tag}')
    if not os.path.exists(os.path.join(ROOT, 'icons/logo-cabecera.webp')):
        fails.append('el src de la cabecera no existe')
if '<h1 data-i18n="title">Lista Kauffmann</h1>' not in html:
    fails.append('el h1 «Lista Kauffmann» ya no es texto HTML')
if "'icons/logo-cabecera.webp'" not in sw:
    fails.append('sw.js SHELL no incluye icons/logo-cabecera.webp')
if 'class="plate"' in html2d:
    fails.append('2d/index.html no tenía esta cabecera; no hay que añadirle el cuadrado')
if re.search(r'<img class="plate"[^>]*alt="[^"]+"', html):
    fails.append('alt de la cabecera no está vacío')

async def main():
    blocked, ext = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, headless=True, args=ARGS)
        for name, vp, mob in [
            ('412x915', {'width': 412, 'height': 915}, True),
            ('1280x800', {'width': 1280, 'height': 800}, False),
            ('320x568', {'width': 320, 'height': 568}, True),
            ('667x375', {'width': 667, 'height': 375}, True),
        ]:
            ctx = await b.new_context(viewport=vp, is_mobile=mob, has_touch=mob, service_workers='block', locale='es-ES')
            pg = await ctx.new_page()
            async def h(r):
                blocked.append(r.request.url)
                await r.abort()
            await pg.route(lambda u: 'kl-contador' in u or 'workers.dev' in u, h)
            pg.on('request', lambda r: ext.append(r.url) if not re.match(r'^(http://127\.0\.0\.1|data:|blob:)', r.url) else None)
            await pg.goto(BASE + 'index.html?intro=0&lang=es&tiles=0', wait_until='load', timeout=120000)
            await pg.wait_for_selector('header.top .plate', state='visible', timeout=30000)
            await pg.wait_for_function(
                "(() => { const i = document.querySelector('header.top img.plate'); return i && i.complete && i.naturalWidth > 0; })()",
                timeout=30000)
            r = await pg.evaluate("""() => {
              const i = document.querySelector('header.top img.plate').getBoundingClientRect();
              const h1 = document.querySelector('header.top h1').getBoundingClientRect();
              const menu = document.querySelector('#menuBtn');
              const mr = menu ? menu.getBoundingClientRect() : {left:0,right:0,top:0,bottom:0,width:0};
              const hit = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
              const top = document.querySelector('header.top').getBoundingClientRect();
              return {
                mark: [Math.round(i.width), Math.round(i.height), Math.round(i.left), Math.round(i.top)],
                h1text: document.querySelector('header.top h1').textContent.trim(),
                alt: document.querySelector('header.top img.plate').getAttribute('alt'),
                hidden: document.querySelector('header.top img.plate').getAttribute('aria-hidden'),
                overlapTitle: hit(i, h1),
                overlapMenu: menu && menu.offsetParent !== null ? hit(i, mr) : false,
                menuW: Math.round(mr.width),
                insideHeader: i.top >= top.top - 1 && i.bottom <= top.bottom + 1,
                scrollX: document.documentElement.scrollWidth > innerWidth,
                headerH: Math.round(top.height),
                introHidden: !document.querySelector('#intro') || getComputedStyle(document.querySelector('#intro')).display === 'none'
              };
            }""")
            w, h = r['mark'][0], r['mark'][1]
            if not (28 <= w <= 40 and 26 <= h <= 40):
                fails.append(f'{name}: la marca mide {w}×{h} px (se esperaba unos 28–40)')
            if r['overlapTitle']:
                fails.append(f'{name}: la marca se solapa con el título: {r}')
            if r['overlapMenu']:
                fails.append(f'{name}: la marca se solapa con el menú: {r}')
            if r['menuW'] and r['menuW'] < 40:
                fails.append(f'{name}: el botón del menú se ha encogido ({r["menuW"]} px)')
            if not r['insideHeader']:
                fails.append(f'{name}: la marca se sale de la cabecera: {r}')
            if r['alt'] != '':
                fails.append(f'{name}: alt no vacío: {r["alt"]!r}')
            if r['hidden'] != 'true':
                fails.append(f'{name}: aria-hidden={r["hidden"]!r}')
            if r['h1text'] != 'Lista Kauffmann':
                fails.append(f'{name}: título {r["h1text"]!r}')
            if r['scrollX']:
                fails.append(f'{name}: desbordamiento horizontal')
            if not r['introHidden']:
                fails.append(f'{name}: la portada sigue visible con intro=0')
            await ctx.close()
        await b.close()
    if blocked:
        fails.append(f'peticiones al contador: {blocked}')
    ext = [u for u in ext if 'tiles.openfreemap.org' not in u]
    if ext:
        fails.append(f'peticiones inesperadas fuera de localhost: {ext[:5]}')

asyncio.run(main())
if fails:
    print('FAIL v44 logo cabecera:')
    for f in fails:
        print(' -', f)
    sys.exit(1)
print('OK v44 logo cabecera: marca WebP %d KB en la cabecera (alt vacío, título HTML «Lista Kauffmann»), 28–40 px sin solapes en 412×915/1280×800/320×568/667×375; SHELL al día'
      % (os.path.getsize(mark) // 1024))
