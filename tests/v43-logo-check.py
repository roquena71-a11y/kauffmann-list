#!/usr/bin/env python3
"""v43: logo (concepto 3, placas dispuestas como el mapa) en la portada y como icono de la app.
Comprueba (sin red externa): imagen de portada ≤ 60 KB, decorativa (alt="") junto al texto real «Lista Kauffmann» (el h1 de la cabecera y el
kicker de la portada siguen siendo HTML), sin solaparse con el texto en 412×915, 1280×800, 320×568 y 667×375; iconos con sus tamaños, manifest y
enlaces del <head> apuntan a archivos que existen, sw.js los guarda en SHELL; ninguna petición fuera de localhost (contador bloqueado).
Uso: python3 tests/v43-logo-check.py http://127.0.0.1:PORT/"""
import asyncio, json, os, re, struct, sys
from playwright.async_api import async_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8899/').rstrip('/') + '/'
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CHROME = os.environ.get('CHROME_BIN', '/usr/bin/google-chrome')
ARGS = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage']
fails = []

def png_size(p):
    with open(p, 'rb') as f:
        h = f.read(24)
    return struct.unpack('>II', h[16:24])

def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()

# ---- archivos
mark = os.path.join(ROOT, 'media/logo-mapa.webp')
if not os.path.exists(mark): fails.append('falta media/logo-mapa.webp')
elif os.path.getsize(mark) > 60 * 1024: fails.append(f'media/logo-mapa.webp pesa {os.path.getsize(mark)} B (> 60 KB)')
for f, wh in {'icons/icon-192.png': (192, 192), 'icons/icon-512.png': (512, 512), 'icons/icon-maskable-512.png': (512, 512),
              'icons/apple-touch-icon.png': (180, 180), 'icons/favicon-32.png': (32, 32)}.items():
    p = os.path.join(ROOT, f)
    if not os.path.exists(p): fails.append(f'falta {f}'); continue
    if png_size(p) != wh: fails.append(f'{f} mide {png_size(p)}, se esperaba {wh}')
if not os.path.exists(os.path.join(ROOT, 'icons/icon.svg')): fails.append('falta icons/icon.svg')

html, sw, man = rd('index.html'), rd('sw.js'), json.loads(rd('manifest.webmanifest'))
for m in re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*href="([^"]+)"', html):
    if m.startswith('data:'): fails.append('el favicon sigue siendo un data: URI'); continue
    if not os.path.exists(os.path.join(ROOT, m)): fails.append(f'index.html apunta a {m}, que no existe')
if 'icons/icon.svg' not in html or 'icons/favicon-32.png' not in html: fails.append('index.html no enlaza icon.svg y favicon-32.png')
for ic in man.get('icons', []):
    if not os.path.exists(os.path.join(ROOT, ic['src'])): fails.append(f"manifest: {ic['src']} no existe")
    elif png_size(os.path.join(ROOT, ic['src'])) != tuple(int(x) for x in ic['sizes'].split('x')): fails.append(f"manifest: {ic['src']} no mide {ic['sizes']}")
if not any(i.get('purpose') == 'maskable' for i in man.get('icons', [])): fails.append('manifest sin icono maskable')
for f in ('media/logo-mapa.webp', 'icons/icon.svg', 'icons/favicon-32.png', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png'):
    if f"'{f}'" not in sw: fails.append(f'sw.js SHELL no incluye {f}')
if re.search(r'<img class="intro-mark"[^>]*alt="[^"]+"', html): fails.append('el logo de la portada debe ser decorativo (alt="") junto al texto real')
if 'class="intro-mark"' not in html: fails.append('index.html sin .intro-mark')
if '<h1 data-i18n="title">Lista Kauffmann</h1>' not in html: fails.append('el h1 «Lista Kauffmann» ya no es texto HTML')
if '<p class="intro-kicker">Lista Kauffmann</p>' not in html: fails.append('el kicker «Lista Kauffmann» de la portada ya no es texto HTML')
if re.search(r'(?:src|href)="https?://(?!roquena71-a11y\.github\.io)[^"]*(?:logo|icon)', html): fails.append('logo/icono desde un host externo')

async def main():
    ext, blocked = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, headless=True, args=ARGS)
        for name, vp, mob in [('412x915', {'width': 412, 'height': 915}, True), ('1280x800', {'width': 1280, 'height': 800}, False),
                              ('320x568', {'width': 320, 'height': 568}, True), ('667x375', {'width': 667, 'height': 375}, True)]:
            ctx = await b.new_context(viewport=vp, is_mobile=mob, has_touch=mob, service_workers='block', locale='es-ES')
            pg = await ctx.new_page()
            async def h(r): blocked.append(r.request.url); await r.abort()
            await pg.route(lambda u: 'kl-contador' in u or 'workers.dev' in u, h)
            pg.on('request', lambda r: ext.append(r.url) if not re.match(r'^(http://127\.0\.0\.1|data:|blob:)', r.url) else None)
            await pg.goto(BASE + 'index.html?intro=1&lang=es&tiles=0', wait_until='load', timeout=120000)
            await pg.wait_for_selector('#intro .intro-mark', state='visible', timeout=120000)
            await pg.wait_for_function("(() => { const i = document.querySelector('.intro-mark'); return i && i.complete && i.naturalWidth > 0; })()", timeout=120000)
            r = await pg.evaluate("""() => {
              const i = document.querySelector('.intro-mark').getBoundingClientRect();
              const q = s => document.querySelector(s).getBoundingClientRect();
              const k = q('.intro-kicker'), t = q('#introTitle'), skip = q('#introSkip');
              const hit = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
              return {mark: [Math.round(i.left), Math.round(i.top), Math.round(i.width), Math.round(i.height)],
                      overlapText: hit(i, k) || hit(i, t), overlapSkip: hit(i, skip), inside: i.left >= 0 && i.top >= 0 && i.right <= innerWidth && i.bottom <= innerHeight,
                      alt: document.querySelector('.intro-mark').getAttribute('alt'), scrollX: document.documentElement.scrollWidth > innerWidth,
                      kickerText: document.querySelector('.intro-kicker').textContent.trim()};
            }""")
            if r['overlapText']: fails.append(f'{name}: el logo se solapa con el texto de la portada: {r}')
            if r['overlapSkip']: fails.append(f'{name}: el logo se solapa con «Omitir»: {r}')
            if not r['inside']: fails.append(f'{name}: el logo se sale de la pantalla: {r}')
            if r['alt'] != '': fails.append(f'{name}: alt no vacío: {r["alt"]!r}')
            if r['scrollX']: fails.append(f'{name}: desbordamiento horizontal')
            if r['kickerText'] != 'Lista Kauffmann': fails.append(f'{name}: kicker {r["kickerText"]!r}')
            await ctx.close()
        await b.close()
    if blocked: fails.append(f'peticiones al contador: {blocked}')
    # el mapa base pide teselas a openfreemap (ya existía; con el hosts bloqueado no salen); lo nuevo no debe pedir nada fuera
    ext = [u for u in ext if 'tiles.openfreemap.org' not in u]
    if ext: fails.append(f'peticiones inesperadas fuera de localhost: {ext[:5]}')

asyncio.run(main())
if fails:
    print('FAIL v43 logo:')
    for f in fails: print(' -', f)
    sys.exit(1)
print('OK v43 logo: portada con la marca (WebP %d KB, alt vacío, texto real «Lista Kauffmann»), sin solapes en 412×915/1280×800/320×568/667×375; iconos 192/512/maskable/180/32 + SVG, manifest y SHELL al día; sin peticiones externas' % (os.path.getsize(mark) // 1024))
