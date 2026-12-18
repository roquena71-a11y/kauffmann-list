#!/usr/bin/env python3
# v53: en el teléfono, al desplazar la ficha de una placa, la X de cerrar no puede llevar una barra gruesa atravesada
# que tape la información. Abre una ficha (#s=), la desplaza a varias posiciones (también con arrastre táctil) y comprueba:
#  · la X mide entre 24 y 64 px de lado (objetivo táctil WCAG 2.2 AA) y sigue visible;
#  · ni la X ni la franja pintada de su cabecera .detail-head (si es opaca) se cruzan con el texto o las imágenes de la ficha;
#  · la X sigue cerrando la ficha.
# Contador y *.workers.dev bloqueados. Uso: python3 tests/cierre-ficha-movil-check.py http://127.0.0.1:8899/
import asyncio, sys
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/') + '/'
SID = 'n1794209827'
VPS = [(412, 915, 2), (390, 844, 3)]
MEASURE = r"""() => {
  const d = document.getElementById('detail'), b = document.querySelector('.detail-close');
  if (!d || d.hidden || !b) return {err: 'ficha o X no encontrada'};
  const vis = e => { const cs = getComputedStyle(e); return cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05; };
  const dr = d.getBoundingClientRect();
  const clip = r => { const x0 = Math.max(r.left, dr.left), y0 = Math.max(r.top, dr.top), x1 = Math.min(r.right, dr.right), y1 = Math.min(r.bottom, dr.bottom);
    return (x1 - x0 > 0.5 && y1 - y0 > 0.5) ? {left: x0, top: y0, right: x1, bottom: y1} : null; };
  const content = [];
  const w = document.createTreeWalker(d, NodeFilter.SHOW_TEXT);
  let n; while ((n = w.nextNode())) {
    if (!n.nodeValue.trim() || !n.parentElement || !vis(n.parentElement) || n.parentElement.closest('.detail-head,[hidden]')) continue;
    const rg = document.createRange(); rg.selectNodeContents(n);
    for (const r of rg.getClientRects()) { const c = clip(r); if (c) content.push([c, 'texto: ' + n.nodeValue.trim().slice(0, 30)]); }
  }
  for (const im of d.querySelectorAll('img, .brassplate')) { if (!vis(im)) continue; const c = clip(im.getBoundingClientRect()); if (c) content.push([c, im.className || im.tagName]); }
  const inter = (a, c) => Math.min(a.right, c.right) - Math.max(a.left, c.left) > 1 && Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top) > 1;
  const opaque = e => { const bg = getComputedStyle(e).backgroundColor; const m = bg.match(/rgba?\(([^)]+)\)/); if (!m) return bg !== 'transparent';
    const p = m[1].split(',').map(s => parseFloat(s)); return p.length < 4 || p[3] > 0.05; };
  const boxes = [];
  const br = b.getBoundingClientRect(); boxes.push(['X', br]);
  const head = b.closest('.detail-head');
  if (head && vis(head) && opaque(head)) boxes.push(['franja .detail-head', head.getBoundingClientRect()]);
  const hits = [];
  for (const [nm, bx] of boxes) for (const [c, lab] of content) if (inter(bx, c)) { hits.push(nm + ' tapa ' + lab); break; }
  const inView = br.width > 0 && br.bottom > 0 && br.top < innerHeight && br.right > 0 && br.left < innerWidth;
  return {scrollTop: Math.round(d.scrollTop), max: Math.round(d.scrollHeight - d.clientHeight), btn: [br.width, br.height].map(v => Math.round(v)),
    head: head ? [Math.round(head.getBoundingClientRect().width), Math.round(head.getBoundingClientRect().height), head.parentElement.id || head.parentElement.className] : null,
    inView, hits, nContent: content.length};
}"""
async def block(route):
    u = route.request.url
    if 'kl-contador' in u or 'workers.dev' in u: await route.abort()
    else: await route.continue_()
async def run(p, w, h, dpr, fails):
    tag = f'{w}x{h}@{dpr}x'
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
    try:
        ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr, is_mobile=True, has_touch=True, service_workers='block', locale='es-ES')
        await ctx.route('**/*', block)
        await ctx.add_init_script("localStorage.setItem('kauffmann.introSeen','1');")
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(BASE + 'index.html?intro=0&lang=es#s=' + SID, wait_until='load')
        await pg.wait_for_selector('.detail-close', state='visible', timeout=180000)
        await pg.wait_for_timeout(4000)
        cdp = await ctx.new_cdp_session(pg)
        async def drag(y0, y1):
            x = w // 2
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y0}]})
            for i in range(1, 13):
                await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y0 + (y1 - y0) * i / 12}]}); await pg.wait_for_timeout(16)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); await pg.wait_for_timeout(800)
        steps = [('abierta', None), ('arrastre táctil 1', 'down1'), ('arrastre táctil 2', 'down2')]
        results = []
        for name, kind in steps:
            if kind == 'down1': await drag(h * 0.8, h * 0.35)
            if kind == 'down2': await drag(h * 0.8, h * 0.3)
            results.append((name, await pg.evaluate(MEASURE)))
        mx = await pg.evaluate("(()=>{const d=document.getElementById('detail'); return d.scrollHeight - d.clientHeight})()")
        for frac in (0.25, 0.5, 0.75, 1.0, 0.4, 0):
            await pg.evaluate("f=>{const d=document.getElementById('detail'); d.scrollTop = f * (d.scrollHeight - d.clientHeight)}", frac)
            await pg.wait_for_timeout(300)
            results.append((f'scroll {int(frac*100)}%', await pg.evaluate(MEASURE)))
        await drag(h * 0.35, h * 0.9)   # overscroll hacia abajo
        results.append(('overscroll abajo', await pg.evaluate(MEASURE)))
        for name, m in results:
            if m.get('err'): fails.append(f'{tag} {name}: {m["err"]}'); continue
            bw, bh = m['btn']
            if not (24 <= bw <= 64 and 24 <= bh <= 64): fails.append(f'{tag} {name}: la X mide {bw}x{bh}')
            if not m['inView']: fails.append(f'{tag} {name}: la X no está visible')
            for htxt in m['hits']: fails.append(f'{tag} {name} (scrollTop {m["scrollTop"]}/{m["max"]}): {htxt}')
            print(f'  {tag} {name}: scrollTop {m["scrollTop"]}/{m["max"]} X {bw}x{bh} head {m["head"]} cruces {len(m["hits"])}', flush=True)
        if not any(m.get('scrollTop', 0) > 50 for _, m in results if isinstance(m, dict)): fails.append(f'{tag}: la ficha no se desplazó; la prueba no vale')
        # la X cierra la ficha
        await pg.evaluate("document.getElementById('detail').scrollTop = 300"); await pg.wait_for_timeout(200)
        bx = await pg.evaluate("(()=>{const r=document.querySelector('.detail-close').getBoundingClientRect(); return [r.left + r.width/2, r.top + r.height/2]})()")
        await pg.touchscreen.tap(bx[0], bx[1]); await pg.wait_for_timeout(800)
        if not await pg.evaluate("document.getElementById('detail').hidden"): fails.append(f'{tag}: tocar la X no cerró la ficha')
        if await pg.evaluate("(()=>{const h=document.querySelector('.detail-head'); return !!h && !h.hidden && h.getBoundingClientRect().height > 0})()"): fails.append(f'{tag}: la cabecera de la X sigue visible con la ficha cerrada')
        if errs: fails.append(f'{tag}: errores de página {errs[:3]}')
    finally:
        await b.close()
async def main():
    fails = []
    async with async_playwright() as p:
        for v in VPS: await run(p, *v, fails)
    if fails:
        print('\n'.join('FALLO ' + f for f in fails)); print(f'cierre-ficha-movil: {len(fails)} fallos'); sys.exit(1)
    print('cierre-ficha-movil: OK')
asyncio.run(main())
