#!/usr/bin/env python3
# v54: solo las vistas Noche y Día aparecen en el selector «Mapa base» (ES, DE, EN; escritorio y móvil).
# «Hoy» y «2016» (satélite Sentinel-2) quedan ocultas, localStorage/URL con sat/hoy caen limpiamente a Noche
# sin errores ni peticiones a Sentinel-2, y el diálogo «Fuentes» no ofrece botones rotos.
# Contador y *.workers.dev bloqueados. Uso: python3 tests/vistas-noche-dia-check.py http://127.0.0.1:8899/
import asyncio
import sys
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/') + '/'
LABELS = {
    'es': ('Noche', 'Día'),
    'de': ('Nacht', 'Tag'),
    'en': ('Night', 'Day'),
}

INSPECT_JS = r"""() => {
  const btns = [...document.querySelectorAll('.basemaps button[data-base]')];
  const isVis = (el) => {
    if (el.hidden) return false;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };
  return {
    all: btns.map((b) => ({
      base: b.dataset.base,
      text: b.textContent.trim(),
      hidden: b.hidden,
      visible: isVis(b),
      pressed: b.getAttribute('aria-pressed'),
    })),
    dark: document.body.classList.contains('dark'),
    stored: localStorage.getItem('base'),
    extraFlag: window.KL_EXTRA_BASES,
  };
}"""


async def check_viewports(p, fails):
    browser = await p.chromium.launch(
        executable_path='/usr/bin/google-chrome',
        headless=True,
        args=[
            '--use-gl=angle',
            '--use-angle=swiftshader',
            '--enable-unsafe-swiftshader',
            '--ignore-gpu-blocklist',
            '--disable-dev-shm-usage',
        ],
    )
    try:
        # 1. Desktop + Mobile across ES, DE, EN
        for mode, vp, is_mob in [
            ('desktop', {'width': 1280, 'height': 800}, False),
            ('mobile', {'width': 412, 'height': 915}, True),
        ]:
            ctx = await browser.new_context(
                viewport=vp,
                is_mobile=is_mob,
                has_touch=is_mob,
                service_workers='block',
            )
            eox_hits = []

            async def route_handler(route):
                u = route.request.url
                if 'kl-contador' in u or 'workers.dev' in u:
                    await route.abort()
                    return
                if 'tiles.maps.eox.at' in u:
                    eox_hits.append(u)
                await route.continue_()

            await ctx.route('**/*', route_handler)
            await ctx.add_init_script("localStorage.setItem('kauffmann.introSeen','1');")
            pg = await ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(f'pageerror: {e}'))
            pg.on('console', lambda m: errs.append(f'console.error: {m.text}') if m.type == 'error' else None)

            for lang, (exp_night, exp_day) in LABELS.items():
                await pg.goto(f'{BASE}index.html?intro=0&lang={lang}', wait_until='load')
                await pg.wait_for_selector('#layersBtn', state='attached', timeout=60000)
                await pg.wait_for_timeout(1200)
                if is_mob:
                    # Ensure basemaps panel is open via #layersBtn
                    is_open = await pg.evaluate("() => document.getElementById('basemapsPanel').classList.contains('open')")
                    if not is_open:
                        await pg.click('#layersBtn')
                        await pg.wait_for_timeout(300)
                else:
                    # On desktop, mapui.js also opens #basemapsPanel via #layersBtn if collapsed
                    panel_vis = await pg.evaluate("() => getComputedStyle(document.getElementById('basemapsPanel')).display !== 'none'")
                    if not panel_vis:
                        await pg.click('#layersBtn')
                        await pg.wait_for_timeout(300)

                info = await pg.evaluate(INSPECT_JS)
                vis = [b for b in info['all'] if b['visible']]
                vis_keys = [b['base'] for b in vis]
                vis_texts = [b['text'] for b in vis]
                if vis_keys != ['night', 'day']:
                    fails.append(f'{mode}/{lang}: botones visibles={vis_keys} (esperado [night, day])')
                if vis_texts != [exp_night, exp_day]:
                    fails.append(f'{mode}/{lang}: textos visibles={vis_texts} (esperado {[exp_night, exp_day]})')
                for hidden_key in ('hoy', 'sat'):
                    matches = [b for b in info['all'] if b['base'] == hidden_key]
                    for m in matches:
                        if not m['hidden'] or m['visible']:
                            fails.append(f'{mode}/{lang}: botón {hidden_key} no oculto ({m})')
                if info['extraFlag'] is not False:
                    fails.append(f'{mode}/{lang}: KL_EXTRA_BASES={info["extraFlag"]} (esperado False)')

                if lang == 'es':
                    # Switch to Day and back to Night
                    await pg.click('.basemaps button[data-base="day"]')
                    await pg.wait_for_timeout(1200)
                    st_day = await pg.evaluate(INSPECT_JS)
                    day_btn = next((b for b in st_day['all'] if b['base'] == 'day'), None)
                    night_btn = next((b for b in st_day['all'] if b['base'] == 'night'), None)
                    if not day_btn or day_btn['pressed'] != 'true' or st_day['dark'] or st_day['stored'] != 'day':
                        fails.append(f'{mode}/es: cambiar a Día falló ({st_day})')
                    if not night_btn or night_btn['pressed'] != 'false':
                        fails.append(f'{mode}/es: Noche sigue activo tras cambiar a Día ({night_btn})')

                    # Re-open panel if mobile closed it
                    panel_vis = await pg.evaluate("() => getComputedStyle(document.getElementById('basemapsPanel')).display !== 'none'")
                    if not panel_vis:
                        await pg.click('#layersBtn')
                        await pg.wait_for_timeout(300)
                    await pg.click('.basemaps button[data-base="night"]')
                    await pg.wait_for_timeout(1200)
                    st_night = await pg.evaluate(INSPECT_JS)
                    night_btn2 = next((b for b in st_night['all'] if b['base'] == 'night'), None)
                    if not night_btn2 or night_btn2['pressed'] != 'true' or not st_night['dark'] or st_night['stored'] != 'night':
                        fails.append(f'{mode}/es: volver a Noche falló ({st_night})')

                    # Check Sources modal has no broken aerial action buttons
                    panel_vis = await pg.evaluate("() => getComputedStyle(document.getElementById('basemapsPanel')).display !== 'none'")
                    if not panel_vis:
                        await pg.click('#layersBtn')
                        await pg.wait_for_timeout(300)
                    await pg.click('#sourcesBtn')
                    await pg.wait_for_timeout(400)
                    src_info = await pg.evaluate("() => ({open: !!document.getElementById('sourcesDlg')?.open, btns: document.querySelectorAll('#sourcesBody .src-list button').length})")
                    if not src_info['open']:
                        fails.append(f'{mode}/es: #sourcesDlg no abrió')
                    if src_info['btns'] != 0:
                        fails.append(f'{mode}/es: #sourcesBody tiene {src_info["btns"]} botones de vista aérea (esperado 0)')
                    await pg.keyboard.press('Escape')
                    await pg.wait_for_timeout(250)

            if errs:
                fails.append(f'{mode}: errores={errs[:3]}')
            if eox_hits:
                fails.append(f'{mode}: peticiones a Sentinel-2={eox_hits[:2]}')
            await ctx.close()

        # 2. Fallback checks: localStorage('base') = 'sat' / 'hoy', and ?base=sat / ?base=hoy
        for label, stored_val, qs in [
            ('ls=sat', 'sat', ''),
            ('ls=hoy', 'hoy', ''),
            ('q=sat', None, '&base=sat'),
            ('q=hoy', None, '&base=hoy'),
        ]:
            ctx = await browser.new_context(viewport={'width': 1280, 'height': 800}, service_workers='block')
            eox_hits = []

            async def fb_route(route):
                u = route.request.url
                if 'kl-contador' in u or 'workers.dev' in u:
                    await route.abort()
                    return
                if 'tiles.maps.eox.at' in u:
                    eox_hits.append(u)
                await route.continue_()

            await ctx.route('**/*', fb_route)
            init_js = "localStorage.setItem('kauffmann.introSeen','1');"
            if stored_val:
                init_js += f"localStorage.setItem('base','{stored_val}');"
            await ctx.add_init_script(init_js)
            pg = await ctx.new_page()
            errs = []
            pg.on('pageerror', lambda e: errs.append(f'pageerror: {e}'))
            pg.on('console', lambda m: errs.append(f'console.error: {m.text}') if m.type == 'error' else None)

            await pg.goto(f'{BASE}index.html?intro=0&lang=es{qs}', wait_until='load')
            await pg.wait_for_selector('.basemaps button[data-base="night"]', state='attached', timeout=60000)
            await pg.wait_for_timeout(1500)
            st = await pg.evaluate(INSPECT_JS)
            night_b = next((b for b in st['all'] if b['base'] == 'night'), None)
            if not st['dark'] or not night_b or night_b['pressed'] != 'true':
                fails.append(f'fallback {label}: no cayó a Noche ({st})')
            if errs:
                fails.append(f'fallback {label}: errores={errs[:3]}')
            if eox_hits:
                fails.append(f'fallback {label}: peticiones a Sentinel-2={eox_hits[:2]}')
            await ctx.close()
    finally:
        await browser.close()


async def main():
    fails = []
    async with async_playwright() as p:
        await check_viewports(p, fails)
    if fails:
        for f in fails:
            print('FALLO:', f, file=sys.stderr)
        sys.exit(1)
    print('vistas-noche-dia-check: OK (solo Noche/Día en ES/DE/EN, desktop+móvil, fallback sat/hoy→Noche, 0 errores)')


if __name__ == '__main__':
    asyncio.run(main())
