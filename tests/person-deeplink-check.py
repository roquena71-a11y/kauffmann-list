#!/usr/bin/env python3
"""v54 — regresión permanente: enlace directo a una persona (#p=wd-Q104207070) en carga fría (sin ?intro=0, móvil y escritorio)
y por hashchange; Atrás cierra y Adelante reabre las fichas #p= y #s=.
Uso: python3 tests/person-deeplink-check.py http://127.0.0.1:8899/"""
import asyncio
import os
import re
import sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8899/'
OUT = os.environ.get('KL_V54_SHOTS', '')
PID = 'wd-Q104207070'
PNAME = 'Pauline Abarbanell'


async def block_counter(route):
    await route.abort()


async def main():
    bad = []
    async with async_playwright() as p:
        b = await p.chromium.launch(
            executable_path='/usr/bin/google-chrome',
            headless=True,
            args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
        )
        # 1. Cold load #p= on mobile (412x915) and desktop (1280x800) WITHOUT ?intro=0
        for label, vp, mobile in [
            ('mobile', {'width': 412, 'height': 915}, True),
            ('desktop', {'width': 1280, 'height': 800}, False),
        ]:
            ctx = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile, service_workers='block', locale='es-ES')
            await ctx.route(re.compile(r'.*workers\.dev.*'), block_counter)
            await ctx.route(re.compile(r'.*kl-contador.*'), block_counter)
            pg = await ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(f'{BASE}index.html#p={PID}', wait_until='load')
            await pg.wait_for_selector('#detail:not([hidden])', timeout=25000)
            await pg.wait_for_timeout(1200)
            st = await pg.evaluate("""() => ({
              introSkip: document.documentElement.classList.contains('intro-skip'),
              hidden: document.querySelector('#detail').hidden,
              h2: (document.querySelector('#detail h2') || {}).textContent || '',
              title: (document.querySelector('#detailTitle') || {}).textContent || '',
              hasDetail: document.querySelector('#side').classList.contains('has-detail'),
              hash: location.hash,
            })""")
            if not st['introSkip'] or st['hidden'] or PNAME not in st['h2']:
                bad.append((label, 'cold_load', st))
            if mobile and PNAME not in st['title']:
                bad.append((label, 'detailTitle', st))
            if OUT and label == 'mobile':
                os.makedirs(OUT, exist_ok=True)
                await pg.screenshot(path=os.path.join(OUT, 'v54-deeplink-p-mobile.png'))
            # Close with #back
            await pg.click('#back')
            await pg.wait_for_timeout(500)
            closed = await pg.evaluate("() => document.querySelector('#detail').hidden")
            if not closed:
                bad.append((label, 'close_back_failed'))
            # Test hashchange to #p=, browser Back closes card, Forward reopens it
            await pg.evaluate(f"() => {{ location.hash = '#p={PID}'; }}")
            await pg.wait_for_selector('#detail:not([hidden])', timeout=20000)
            h2_hc = await pg.evaluate("() => (document.querySelector('#detail h2') || {}).textContent || ''")
            if PNAME not in h2_hc:
                bad.append((label, 'hashchange', h2_hc))
            await pg.go_back()
            await pg.wait_for_function("() => document.querySelector('#detail').hidden && !document.querySelector('#side').classList.contains('has-detail') && !location.hash", timeout=10000)
            await pg.go_forward()
            await pg.wait_for_selector('#detail:not([hidden])', timeout=20000)
            h2_fw = await pg.evaluate("() => (document.querySelector('#detail h2') || {}).textContent || ''")
            if PNAME not in h2_fw:
                bad.append((label, 'forward_reopen', h2_fw))
            await pg.go_back()
            await pg.wait_for_function("() => document.querySelector('#detail').hidden && !document.querySelector('#side').classList.contains('has-detail') && !location.hash", timeout=10000)
            # Same Back/Forward check for a plaque deep link (#s=)
            await pg.evaluate("() => { location.hash = '#s=Q135684044'; }")
            await pg.wait_for_selector('#detail:not([hidden])', timeout=20000)
            await pg.go_back()
            await pg.wait_for_function("() => document.querySelector('#detail').hidden && !document.querySelector('#side').classList.contains('has-detail') && !location.hash", timeout=10000)
            await pg.go_forward()
            await pg.wait_for_selector('#detail:not([hidden])', timeout=20000)
            if errs:
                bad.append((label, 'pageerror', errs[:2]))
            await ctx.close()

        await b.close()

    if bad:
        print('FALLO person-deeplink-check:', bad)
        sys.exit(1)
    print('OK person-deeplink-check: #p= carga fría (móvil/escritorio), hashchange, Atrás y Adelante OK')


if __name__ == '__main__':
    asyncio.run(main())
