#!/usr/bin/env python3
# v53: en el teléfono la ficha de la placa es una hoja inferior estándar (como Google Maps / Apple Maps / Material):
# asa visible arriba; tres posiciones: peek (franja con asa, X y nombre), media pantalla y completa; tocar el asa pasa
# peek -> media -> completa -> peek; deslizar hacia abajo desde peek cierra la ficha; la X cierra desde cualquier posición;
# arrastrar el cuerpo hacia abajo estando arriba del todo baja la hoja, y hacia arriba con la hoja no completa la sube;
# en completa el cuerpo se desplaza con normalidad. La cabecera (asa + X) no se desplaza con el cuerpo.
# Arrastres con eventos táctiles simulados (CDP). Contador y *.workers.dev bloqueados.
# Uso: python3 tests/ficha-hoja-snap-check.py http://127.0.0.1:8899/
import asyncio, sys
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/') + '/'
SID = 'n1794209827'
ST = r"""() => {
  const s = document.getElementById('side'), d = document.getElementById('detail'), hd = document.querySelector('#side > .detail-head');
  const h = document.getElementById('sheetHandle'), x = document.getElementById('back'), h2 = document.getElementById('detailTitle'); // v53: el nombre está en la cabecera fija, junto a la X
  const sr = s.getBoundingClientRect(), hr = h.getBoundingClientRect();
  const vis = e => { if (!e) return false; const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden' && r.bottom <= innerHeight + 1 && r.top >= 0; };
  return {sheet: s.dataset.sheet, h: Math.round(sr.height), top: Math.round(sr.top), hidden: d.hidden, vh: innerHeight,
    handle: vis(h), handleTag: h.tagName, handleLabel: h.getAttribute('aria-label'), handleExp: h.getAttribute('aria-expanded'), handleH: Math.round(hr.height),
    x: vis(x), backs: document.querySelectorAll('#back').length, heads: document.querySelectorAll('.detail-head').length,
    headTop: hd ? Math.round(hd.getBoundingClientRect().top) : null,
    name: h2 ? h2.textContent.trim().slice(0, 30) : null, headH: hd ? Math.round(hd.getBoundingClientRect().height) : null, handleBottom: Math.round(hr.bottom), titleTop: h2 ? Math.round(h2.getBoundingClientRect().top) : null, nameVisible: h2 ? (h2.getBoundingClientRect().bottom <= sr.bottom + 1 && h2.getBoundingClientRect().top >= sr.top && vis(h2)) : false,
    scroll: Math.round(d.scrollTop), search: getComputedStyle(document.querySelector('#side .search')).display};
}"""
async def block(route):
    u = route.request.url
    if 'kl-contador' in u or 'workers.dev' in u: await route.abort()
    else: await route.continue_()
async def main():
    fails = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
        try:
            ctx = await b.new_context(viewport={'width': 412, 'height': 915}, device_scale_factor=2, is_mobile=True, has_touch=True, service_workers='block', locale='es-ES')
            await ctx.route('**/*', block)
            await ctx.add_init_script("localStorage.setItem('kauffmann.introSeen','1');")
            pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            cdp = await ctx.new_cdp_session(pg)
            async def drag(x, y0, y1, steps=14):
                await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y0}]})
                for i in range(1, steps + 1):
                    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y0 + (y1 - y0) * i / steps}]}); await pg.wait_for_timeout(16)
                await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await pg.wait_for_timeout(800)
            async def state(name, want=None, opened=True):
                st = await pg.evaluate(ST)
                print(f'  {name}: ' + ', '.join(f'{k}={st[k]}' for k in ('sheet', 'h', 'hidden', 'nameVisible', 'x', 'scroll', 'headTop')), flush=True)
                if opened:
                    if st['hidden']: fails.append(f'{name}: la ficha está cerrada')
                    if want and st['sheet'] != want: fails.append(f'{name}: la hoja está en {st["sheet"]}, se esperaba {want}')
                    if not st['handle']: fails.append(f'{name}: el asa no se ve')
                    if not st['x']: fails.append(f'{name}: la X no se ve')
                    if st['backs'] != 1 or st['heads'] != 1: fails.append(f'{name}: #back={st["backs"]} .detail-head={st["heads"]} (se esperaba 1 y 1)')
                return st
            async def open_card():
                await pg.goto(BASE + 'index.html?intro=0&lang=es#s=' + SID, wait_until='load')
                await pg.wait_for_selector('.detail-close', state='visible', timeout=180000)
                await pg.wait_for_timeout(4000)
            async def tap_handle():
                await pg.locator('#sheetHandle').tap(); await pg.wait_for_timeout(800)
            async def handle_y():
                hb = await pg.locator('#sheetHandle').bounding_box(); return hb['y'] + hb['height'] / 2
            async def set_sheet(st):
                await pg.evaluate("s => KLUI.setSheet(s)", st); await pg.wait_for_timeout(800)

            await open_card()
            st = await state('abrir ficha', 'half')
            if st['handleTag'] != 'BUTTON' or not st['handleLabel'] or st['handleExp'] not in ('true', 'false'):
                fails.append(f'asa: debe ser un botón con aria-label y aria-expanded: {st}')
            if st['handleH'] < 24: fails.append(f'asa: altura {st["handleH"]} < 24')
            hh = st['h']
            await tap_handle(); f = await state('tocar asa 1', 'full')
            await tap_handle(); pk = await state('tocar asa 2', 'peek')
            await tap_handle(); await state('tocar asa 3', 'half')
            if not (pk['h'] < hh < f['h']): fails.append(f'alturas: peek {pk["h"]} < media {hh} < completa {f["h"]} no se cumple')
            if pk['h'] > pk['vh'] * 0.25: fails.append(f'peek: la franja mide {pk["h"]} px, más del 25 % de {pk["vh"]}')
            if not pk['nameVisible']: fails.append(f'peek: el nombre «{pk["name"]}» no se ve en la franja')
            if pk['search'] != 'none': fails.append('peek: el buscador se ve en la franja de la ficha')
            # v53: cabecera compacta = asa + línea del nombre con la X; sin franja vacía ni buscador/chips con la ficha abierta
            for nm, s_ in (('media', st), ('completa', f), ('peek', pk)):
                if s_['search'] != 'none': fails.append(f'{nm}: el buscador y los chips se ven con la ficha abierta')
                if s_['headH'] is None or s_['headH'] > 56: fails.append(f'{nm}: la línea de cabecera mide {s_["headH"]} px (máximo 56)')
                if s_['headH'] is not None and s_['headTop'] > s_['handleBottom'] + 1: fails.append(f'{nm}: hay hueco entre el asa y la línea del nombre')
            if pk['h'] > pk['handleH'] + (pk['headH'] or 0) + 12: fails.append(f'peek: la franja mide {pk["h"]} px, más que asa + línea del nombre')
            # teclado en el asa
            await set_sheet('half')
            await pg.focus('#sheetHandle'); await pg.keyboard.press('ArrowUp'); await pg.wait_for_timeout(700); await state('ArrowUp desde media', 'full')
            await pg.focus('#sheetHandle'); await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(700); await state('ArrowDown desde completa', 'half')
            # arrastrar el asa
            y = await handle_y(); await drag(206, y, y - 300); await state('arrastrar asa hacia arriba desde media', 'full')
            y = await handle_y(); await drag(206, y, y + 300); await state('arrastrar asa hacia abajo desde completa', 'half')
            y = await handle_y(); await drag(206, y, y + 250); await state('arrastrar asa hacia abajo desde media', 'peek')
            # cuerpo: hacia arriba desde peek sube la hoja
            st = await pg.evaluate(ST); yb = min(st['top'] + st['h'] * 0.6, 890)
            await drag(206, yb, yb - 250); await state('arrastrar cuerpo hacia arriba desde peek', 'half')
            # cuerpo: hacia abajo arriba del todo baja la hoja
            await pg.evaluate("document.getElementById('detail').scrollTop = 0")
            await drag(206, 640, 850); await state('arrastrar cuerpo hacia abajo desde media (arriba del todo)', 'peek')
            # completa: el cuerpo se desplaza; la cabecera no se mueve
            await set_sheet('full'); a = await state('completa', 'full')
            await drag(206, 700, 350); s1 = await state('completa: deslizar cuerpo hacia arriba', 'full')
            if not s1['scroll'] > 50: fails.append(f'completa: el cuerpo no se desplazó (scrollTop {s1["scroll"]})')
            if s1['headTop'] != a['headTop']: fails.append(f'completa: la cabecera se movió al desplazar ({a["headTop"]} -> {s1["headTop"]})')
            await drag(206, 350, 600); s2 = await state('completa: deslizar cuerpo hacia abajo (desplazado)', 'full')
            if not s2['scroll'] < s1['scroll']: fails.append('completa: deslizar hacia abajo no subió el contenido')
            await pg.evaluate("document.getElementById('detail').scrollTop = 0"); await pg.wait_for_timeout(300)
            await drag(206, 400, 750); await state('completa: tirar hacia abajo arriba del todo', 'half')
            # la X cierra desde cada posición
            for pos in ('peek', 'half', 'full'):
                await open_card(); await set_sheet(pos); await state(f'X desde {pos}: antes', pos)
                await pg.locator('#back').tap(); await pg.wait_for_timeout(900)
                st = await pg.evaluate(ST)
                print(f'  X desde {pos}: hidden={st["hidden"]} sheet={st["sheet"]}', flush=True)
                if not st['hidden']: fails.append(f'la X no cerró la ficha desde {pos}')
            # Escape cierra desde peek
            await open_card(); await set_sheet('peek')
            await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
            if not (await pg.evaluate(ST))['hidden']: fails.append('Escape no cerró la ficha en peek')
            # deslizar hacia abajo desde peek cierra
            await open_card(); await set_sheet('peek'); await state('peek antes de deslizar hacia abajo', 'peek')
            y = await handle_y(); await drag(206, y, y + 120)
            st = await pg.evaluate(ST)
            print(f'  deslizar hacia abajo desde peek: hidden={st["hidden"]} sheet={st["sheet"]}', flush=True)
            if not st['hidden']: fails.append('deslizar hacia abajo desde peek no cerró la ficha')
            if st['sheet'] != 'collapsed': fails.append(f'tras cerrar desde peek la hoja está en {st["sheet"]}, se esperaba collapsed')
            if errs: fails.append(f'errores de página {errs[:3]}')
        finally:
            await b.close()
    if fails:
        print('\n'.join('FALLO ' + f for f in fails)); print(f'ficha-hoja-snap: {len(fails)} fallos'); sys.exit(1)
    print('ficha-hoja-snap: OK')
asyncio.run(main())
