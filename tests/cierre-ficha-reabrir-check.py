#!/usr/bin/env python3
# v53: la X de cerrar la ficha tiene que seguir cerrando después de cualquier repintado de #detail, y la fila de la X
# levantada (.side > .detail-head) tiene que quedar oculta por diseño cuando la hoja del móvil está plegada.
# Escenarios (cada uno en una página nueva), a 412x915 (táctil) y 1280x800:
#  1. cerrar la ficha y volver a abrirla con #s=
#  2. cerrar con la X y volver a abrir la misma placa con openStone
#  3. abrir otra placa con una abierta (n1794209827 -> n2535136885)
#  4. cambiar el idioma ES -> EN con la ficha abierta
#  5. cerrar el panel «Este día» y abrir una placa
#  + Escape cierra la ficha reabierta; en cada paso hay como mucho una X (#back) en el documento.
# La X se pulsa de verdad (tap táctil o clic de ratón) sobre la X visible.
# Contador y *.workers.dev bloqueados. Uso: python3 tests/cierre-ficha-reabrir-check.py http://127.0.0.1:8899/
import asyncio, sys
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/') + '/'
A, B = 'n1794209827', 'n2535136885'
VPS = [(412, 915, True), (1280, 800, False)]

STATE = r"""() => {
  const d = document.getElementById('detail');
  const xs = [...document.querySelectorAll('.detail-close')];
  const vis = xs.filter(b => { const r = b.getBoundingClientRect(); const cs = getComputedStyle(b);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && !b.closest('[hidden]'); });
  return {hidden: d.hidden, hash: location.hash, backs: document.querySelectorAll('#back').length, heads: document.querySelectorAll('.detail-head').length,
    visibleX: vis.length, h2: ((d.querySelector('h2') || {}).textContent || '').slice(0, 40), lang: document.documentElement.lang};
}"""
VISIBLE_X = r"""() => {
  const xs = [...document.querySelectorAll('.detail-close')].filter(b => { const r = b.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && !b.closest('[hidden]'); });
  if (!xs.length) return null;
  const r = xs[xs.length - 1].getBoundingClientRect();
  return [r.left + r.width / 2, r.top + r.height / 2];
}"""
COLLAPSED = r"""() => {
  const side = document.getElementById('side') || document.querySelector('.side');
  const d = document.getElementById('detail');
  const head = side.querySelector(':scope > .detail-head');
  const xs = [...document.querySelectorAll('.detail-close')];
  const painted = xs.filter(b => { const r = b.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight && !b.closest('[hidden]'); });
  return {sheet: side.dataset.sheet, detailHidden: d.hidden, liftedHead: !!head,
    headDisplay: head ? getComputedStyle(head).display : null,
    headTop: head ? Math.round(head.getBoundingClientRect().top) : null,
    headH: head ? Math.round(head.getBoundingClientRect().height) : null,
    headInert: head ? head.inert : null, paintedX: painted.length, vh: innerHeight};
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
            for w, h, mob in VPS:
                tag = f'{w}x{h}'
                async def fresh(url):
                    ctx = await b.new_context(viewport={'width': w, 'height': h}, is_mobile=mob, has_touch=mob, service_workers='block', locale='es-ES')
                    await ctx.route('**/*', block)
                    await ctx.add_init_script("localStorage.setItem('kauffmann.introSeen','1');")
                    pg = await ctx.new_page(); errs = []
                    pg.on('pageerror', lambda e: errs.append(str(e)))
                    await pg.goto(url, wait_until='load')
                    await pg.wait_for_function('window.map && typeof openStone === "function"', timeout=180000)
                    await pg.wait_for_timeout(3500)
                    return ctx, pg, errs
                async def press_x(pg):
                    pt = await pg.evaluate(VISIBLE_X)
                    if not pt: return False
                    if mob: await pg.touchscreen.tap(pt[0], pt[1])
                    else: await pg.mouse.click(pt[0], pt[1])
                    await pg.wait_for_timeout(900)
                    return True
                def check_state(name, st, want_open):
                    if st['backs'] > 1: fails.append(f'{tag} {name}: hay {st["backs"]} botones #back en el documento')
                    if want_open:
                        if st['hidden']: fails.append(f'{tag} {name}: la ficha no está abierta')
                        elif st['visibleX'] != 1: fails.append(f'{tag} {name}: X visibles = {st["visibleX"]} (se esperaba 1)')
                async def expect_closed(name, pg, st_before):
                    if not await press_x(pg):
                        fails.append(f'{tag} {name}: no hay X visible para pulsar'); return
                    st = await pg.evaluate(STATE)
                    ok = st['hidden']
                    print(f'  {tag} {name}: antes {st_before} -> tras pulsar la X cerrada={ok}', flush=True)
                    if not ok: fails.append(f'{tag} {name}: pulsar la X no cerró la ficha (estado {st})')
                    if st['visibleX'] != 0: fails.append(f'{tag} {name}: la X sigue visible con la ficha cerrada')

                url_a = BASE + 'index.html?intro=0&lang=es#s=' + A
                async def open_a():
                    ctx, pg, errs = await fresh(url_a)
                    await pg.wait_for_selector('.detail-close', state='visible', timeout=180000)
                    await pg.wait_for_timeout(1500)
                    check_state('primera apertura', await pg.evaluate(STATE), True)
                    return ctx, pg, errs

                # 1. cerrar y reabrir con #s=
                ctx, pg, errs = await open_a()
                await pg.keyboard.press('Escape'); await pg.wait_for_timeout(900)
                if not (await pg.evaluate(STATE))['hidden']: fails.append(f'{tag} Escape tras la primera apertura: no cerró la ficha')
                await pg.evaluate("location.hash = '#s=' + %r" % A); await pg.wait_for_timeout(3000)
                st = await pg.evaluate(STATE); check_state('1 reabrir #s=', st, True)
                # Escape sobre la ficha reabierta
                await pg.keyboard.press('Escape'); await pg.wait_for_timeout(900)
                ste = await pg.evaluate(STATE)
                print(f'  {tag} Escape tras reabrir #s=: cerrada={ste["hidden"]}', flush=True)
                if not ste['hidden']: fails.append(f'{tag} Escape tras reabrir #s=: no cerró la ficha')
                await pg.evaluate("location.hash = '#s=' + %r" % A); await pg.wait_for_timeout(3000)
                st = await pg.evaluate(STATE); check_state('1 reabrir #s= (2ª vez)', st, True)
                await expect_closed('1 reabrir #s=', pg, st)
                if errs: fails.append(f'{tag} 1: errores de página {errs[:3]}')
                await ctx.close()

                # 2. cerrar con la X y reabrir la misma placa con openStone
                ctx, pg, errs = await open_a()
                await expect_closed('2 primer cierre con la X', pg, await pg.evaluate(STATE))
                await pg.evaluate("openStone(%r, true)" % A); await pg.wait_for_timeout(3000)
                st = await pg.evaluate(STATE); check_state('2 reabrir openStone', st, True)
                await expect_closed('2 cerrar X, reabrir openStone', pg, st)
                if errs: fails.append(f'{tag} 2: errores de página {errs[:3]}')
                await ctx.close()

                # 3. abrir otra placa con una abierta
                ctx, pg, errs = await open_a()
                await pg.evaluate("openStone(%r, true)" % B); await pg.wait_for_timeout(3000)
                st = await pg.evaluate(STATE); check_state('3 cambiar de placa', st, True)
                if B not in st['hash']: fails.append(f'{tag} 3: la segunda placa no se abrió ({st})')
                await expect_closed('3 otra placa con una abierta', pg, st)
                if errs: fails.append(f'{tag} 3: errores de página {errs[:3]}')
                await ctx.close()

                # 4. cambiar idioma ES -> EN con la ficha abierta
                ctx, pg, errs = await open_a()
                lab0 = await pg.evaluate("(document.querySelector('.detail-close') || {}).getAttribute ? document.querySelector('.detail-close').getAttribute('aria-label') : null")
                await pg.evaluate("(()=>{const bs=[...document.querySelectorAll('.lang button')]; const t=bs.find(b=>(b.dataset.lang||b.textContent.trim().toLowerCase())==='en'); if (t) t.click();})()")
                await pg.wait_for_timeout(3000)
                st = await pg.evaluate(STATE); check_state('4 idioma ES->EN', st, True)
                lab1 = await pg.evaluate("(document.querySelector('.side > .detail-head .detail-close, #detail > .detail-head .detail-close') || {getAttribute:()=>null}).getAttribute('aria-label')")
                if st['lang'] != 'en': fails.append(f'{tag} 4: el idioma no cambió a EN ({st["lang"]})')
                print(f'  {tag} 4 idioma: etiqueta X «{lab0}» -> «{lab1}», lang={st["lang"]}', flush=True)
                await expect_closed('4 idioma ES->EN con la ficha abierta', pg, st)
                if errs: fails.append(f'{tag} 4: errores de página {errs[:3]}')

                # hoja plegada con la ficha abierta (misma página, escritorio no tiene hoja)
                if mob:
                    await pg.evaluate("openStone(%r, true)" % A); await pg.wait_for_timeout(3000)
                    await pg.evaluate("window.KLUI && KLUI.setSheet && KLUI.setSheet('collapsed')"); await pg.wait_for_timeout(1200)
                    c = await pg.evaluate(COLLAPSED)
                    print(f'  {tag} hoja plegada con la ficha abierta: {c}', flush=True)
                    if c['sheet'] != 'collapsed': fails.append(f'{tag} hoja plegada: la hoja no quedó plegada ({c})')
                    if c['detailHidden']: fails.append(f'{tag} hoja plegada: la ficha se cerró; la prueba no vale')
                    if c['paintedX']: fails.append(f'{tag} hoja plegada: la X se ve con la hoja plegada ({c})')
                    if c['liftedHead'] and c['headDisplay'] != 'none':
                        fails.append(f'{tag} hoja plegada: la fila de la X levantada no está oculta por diseño (display={c["headDisplay"]}, top={c["headTop"]}, alto={c["headH"]})')
                    if c['liftedHead'] and c['headInert'] is False:
                        fails.append(f'{tag} hoja plegada: la fila de la X levantada no es inert')
                    await pg.evaluate("KLUI.setSheet('half')"); await pg.wait_for_timeout(1200)
                    c2 = await pg.evaluate(COLLAPSED)
                    stx = await pg.evaluate(STATE)
                    print(f'  {tag} hoja otra vez a media altura: {c2} X visibles={stx["visibleX"]}', flush=True)
                    if stx['visibleX'] != 1: fails.append(f'{tag} hoja a media altura tras plegarla: X visibles = {stx["visibleX"]}')
                    await expect_closed('hoja plegada y vuelta a media altura', pg, stx)
                await ctx.close()

                # 5. cerrar «Este día» y abrir una placa
                ctx, pg, errs = await fresh(BASE + 'index.html?intro=0&lang=es&ver=dia')
                try: await pg.wait_for_selector('.detail-close', state='visible', timeout=60000)
                except Exception: pass
                await pg.wait_for_timeout(1500)
                st0 = await pg.evaluate(STATE)
                if st0['hidden']: fails.append(f'{tag} 5: el panel «Este día» no se abrió ({st0})')
                check_state('5 panel Este día', st0, True)
                await expect_closed('5 cerrar panel Este día', pg, st0)
                await pg.evaluate("openStone(%r, true)" % A); await pg.wait_for_timeout(3000)
                st = await pg.evaluate(STATE); check_state('5 placa tras Este día', st, True)
                await expect_closed('5 Este día cerrado, abrir placa', pg, st)
                if errs: fails.append(f'{tag} 5: errores de página {errs[:3]}')
                await ctx.close()
        finally:
            await b.close()
    if fails:
        print('\n'.join('FALLO ' + f for f in fails)); print(f'cierre-ficha-reabrir: {len(fails)} fallos'); sys.exit(1)
    print('cierre-ficha-reabrir: OK')
asyncio.run(main())
