"""v40: páginas legales y enlace de correcciones (estático; con URL también axe y capturas).
No publica nada. Nunca llama a workers.dev ni al contador.
Uso:
  python3 tests/v40-legal-check.py
  python3 tests/v40-legal-check.py http://127.0.0.1:8899/
Capturas (si hay URL): $PREVIEW_DIR o /workspace/v24-data/preview-v40-legal/
"""
import os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ('impressum.html', 'datenschutz.html', 'correcciones.html')
FORBIDDEN_NAME = 'Carlos Kauffmann'
PHONE_RE = re.compile(r'\+?49\s*1512\s*3529803|1512\s*3529803')
EMAIL = 'correcciones@kauffmannlist.com'

def rd(rel):
    return (ROOT / rel).read_text(encoding='utf-8')

def err(msg):
    print('FALLO', msg)
    raise SystemExit(1)

def check_static():
    for f in PAGES + ('legal.css',):
        if not (ROOT / f).is_file():
            err('falta %s' % f)
        t = rd(f)
        if FORBIDDEN_NAME in t:
            err('%s publica el nombre personal' % f)
        if PHONE_RE.search(t):
            err('%s contiene un número de teléfono' % f)
        if 'counter.js' in t or 'workers.dev' in t:
            err('%s no debe cargar el contador ni workers.dev' % f)
    imp = rd('impressum.html')
    if 'Kauffmannlist' not in imp:
        err('impressum: falta el responsable Kauffmannlist')
    if '7640 NW 25th St' not in imp or 'Miami, FL 33122' not in imp:
        err('impressum: falta la dirección postal')
    leftovers = ('NAME DER VERANTWORTLICHEN', 'LADUNGSFÄHIGE ANSCHRIFT',
                 'NOMBRE DE LA PERSONA RESPONSABLE', 'DIRECCIÓN POSTAL A EFECTOS',
                 'NAME OF THE RESPONSIBLE', 'SERVICEABLE POSTAL ADDRESS',
                 'KRIP', 'Noch nicht festgelegt')
    for needle in leftovers:
        if needle in imp:
            err('impressum: queda el hueco o un texto prohibido: %s' % needle)
    ds = rd('datenschutz.html')
    if 'Kauffmannlist' not in ds or '7640 NW 25th St' not in ds:
        err('datenschutz: falta el responsable con dirección')
    if '[DATUM DER VERÖFFENTLICHUNG]' in ds:
        err('datenschutz: queda el hueco de la fecha de publicación')
    if '6. Dezember 2026' not in ds:
        err('datenschutz: falta la fecha de publicación')
    if 'KRIP' in ds:
        err('datenschutz: no debe mencionar KRIP')
    if EMAIL not in imp or EMAIL not in rd('correcciones.html'):
        err('falta el correo de correcciones')
    if 'mailto:' + EMAIL not in rd('correcciones.html'):
        err('correcciones: el formulario debe usar mailto, no un servidor')
    # Pie en las tres páginas del sitio
    for rel, needle in (
        ('index.html', 'href="impressum.html"'),
        ('index.html', 'href="datenschutz.html"'),
        ('index.html', 'href="correcciones.html"'),
        ('2d/index.html', 'href="../impressum.html"'),
        ('2d/index.html', 'href="../datenschutz.html"'),
        ('2d/index.html', 'href="../correcciones.html"'),
        ('proyecto/index.html', 'href="../impressum.html"'),
        ('proyecto/index.html', 'href="../datenschutz.html"'),
        ('proyecto/index.html', 'href="../correcciones.html"'),
    ):
        if needle not in rd(rel):
            err('%s no enlaza %s' % (rel, needle))
    # Ficha 3D y popup 2D
    if 'correcciones.html?' not in rd('people.js') or 'class="fix-link"' not in rd('people.js'):
        err('people.js: falta el enlace a correcciones.html en la ficha')
    if 'issues/new' in rd('people.js'):
        err('people.js: el enlace de corrección no debe ir a GitHub')
    if '../correcciones.html?' not in rd('2d/app.js'):
        err('2d/app.js: falta el enlace a correcciones.html en el popup')
    # Acerca de
    if 'legalLinksHtml' not in rd('app3d.js') or 'datenschutz.html' not in rd('app3d.js'):
        err('app3d.js: faltan los enlaces legales en Acerca de')
    sw = rd('sw.js')
    for f in PAGES + ('legal.css',):
        if "'%s'" % f not in sw and '"%s"' % f not in sw:
            err('sw.js SHELL no incluye %s' % f)
    sm = rd('sitemap.xml')
    for f in PAGES:
        if 'kauffmann-list/%s' % f not in sm:
            err('sitemap.xml no incluye %s' % f)
    print('OK v40-legal estático: páginas, responsable, pie, ficha, SW, sitemap')

async def check_browser(base):
    from playwright.async_api import async_playwright
    preview = Path(os.environ.get('PREVIEW_DIR', '/workspace/v24-data/preview-v40-legal'))
    preview.mkdir(parents=True, exist_ok=True)
    axe_path = Path('/workspace/tools-ai/node_modules/axe-core/axe.min.js')
    axe_js = axe_path.read_text(encoding='utf-8') if axe_path.is_file() else ''
    tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
    total = 0
    stone_id = 'n1794209827'

    async def block_counter(route):
        await route.abort()

    async with async_playwright() as p:
        for name, vp, mobile in (
            ('desktop', {'width': 1366, 'height': 900}, False),
            ('phone', {'width': 390, 'height': 844}, True),
        ):
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
                                        args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
            ctx = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile,
                                      service_workers='block', locale='de-DE')
            await ctx.route(re.compile(r'.*workers\.dev.*'), block_counter)
            await ctx.route(re.compile(r'.*kl-contador.*'), block_counter)
            for pgname in PAGES:
                pg = await ctx.new_page()
                await pg.goto(base + pgname, wait_until='load')
                await pg.wait_for_timeout(400)
                if axe_js:
                    await pg.add_script_tag(content=axe_js)
                    r = await pg.evaluate("(tags)=>axe.run(document,{runOnly:{type:'tag',values:tags}})", tags)
                    n = len(r['violations'])
                    total += n
                    print(name, pgname, 'violaciones:', n)
                    for v in r['violations']:
                        print('   ', v['impact'], v['id'], [n['target'] for n in v['nodes']][:3], '|', v['help'])
                await pg.screenshot(path=str(preview / ('%s-%s.png' % (pgname.replace('.html',''), name))), full_page=True)
                await pg.close()
            # Ficha de una placa
            pg = await ctx.new_page()
            await pg.goto(base + 'index.html?intro=0&lang=es#s=' + stone_id, wait_until='load')
            ok = False
            href = ''
            for _ in range(60):
                await pg.wait_for_timeout(500)
                href = await pg.evaluate("document.querySelector('#detail:not([hidden]) a.fix-link')?.getAttribute('href') || ''")
                if href and 'correcciones.html' in href and stone_id in href:
                    ok = True
                    break
            if not ok:
                await pg.screenshot(path=str(preview / ('ficha-fail-%s.png' % name)), full_page=True)
                await b.close()
                err('ficha %s: no apareció el enlace de corrección (href=%r)' % (name, href))
            await pg.evaluate("document.querySelector('#detail a.fix-link')?.scrollIntoView({block:'center'})")
            await pg.wait_for_timeout(200)
            await pg.locator('#detail').screenshot(path=str(preview / ('ficha-%s.png' % name)))
            await pg.close()
            await b.close()

        # Prefill
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
        ctx = await b.new_context(viewport={'width': 1366, 'height': 900}, service_workers='block')
        await ctx.route(re.compile(r'.*workers\.dev.*'), block_counter)
        pg = await ctx.new_page()
        await pg.goto(base + 'correcciones.html?id=n1794209827&name=Alexander%20Freiwald&place=Teststrasse&lang=de', wait_until='load')
        who = await pg.evaluate("document.getElementById('who').value")
        where = await pg.evaluate("document.getElementById('where').value")
        if 'Alexander Freiwald' not in who or 'n1794209827' not in where:
            err('prefill correcciones: who=%r where=%r' % (who, where))
        await pg.screenshot(path=str(preview / 'correcciones-prefill-desktop.png'), full_page=True)
        await b.close()

    if total:
        err('axe: %d violaciones WCAG en las páginas legales' % total)
    print('OK v40-legal navegador: axe 0, capturas en', preview)

def main():
    check_static()
    if len(sys.argv) > 1:
        base = sys.argv[1]
        if not base.endswith('/'):
            base += '/'
        import asyncio
        asyncio.run(check_browser(base))

if __name__ == '__main__':
    main()
