#!/usr/bin/env python3
# v50: capturas reales del mapa con las lámparas de München y Wien (modo «todos»). Contador y *.workers.dev bloqueados.
# uso: python3 _v50/tools/shots_v50.py OUT_DIR BASE_URL [PART=d|m|t]   (d: escritorio, m: móvil, t: transición z16,5)
import asyncio, sys, json, os, time
from playwright.async_api import async_playwright
OUT = sys.argv[1].rstrip('/') + '/'; BASE = sys.argv[2].rstrip('/') + '/'; PART = os.environ.get('PART', 'dmt'); TAG = os.environ.get('TAG', 'local')
os.makedirs(OUT, exist_ok=True)
C = {'wien': [16.3565728, 48.2108257], 'muenchen': [11.5753553, 48.1377881]}
def north(c, m): return [c[0], c[1] + m / 111320.0]
INFO = {'blocked': [], 'errors': [], 'console': [], 'shots': []}
async def block(route):
    u = route.request.url
    if 'kl-contador' in u or 'workers.dev' in u: INFO['blocked'].append(u); await route.abort()
    else: await route.continue_()
async def page(p, w, h, dpr, mobile=False):
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
    ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr, service_workers='block', locale='es-ES', is_mobile=mobile, has_touch=mobile)
    await ctx.route('**/*', block)
    await ctx.add_init_script("localStorage.setItem('base','night'); localStorage.setItem('kauffmann.introSeen','1');")
    pg = await ctx.new_page(); pg.on('pageerror', lambda e: INFO['errors'].append(str(e)))
    pg.on('console', lambda m: INFO['console'].append(m.text) if m.type in ('error', 'warning') else None)
    t0 = time.time()
    await pg.goto(BASE + '?intro=0&lang=es', wait_until='load')
    await pg.wait_for_function('window.KLLamps && window.map && map.getLayer("sel-glow")', timeout=180000)
    INFO.setdefault('boot_s', []).append(round(time.time() - t0, 1))
    return b, pg
async def go(pg, city, cam):
    await pg.evaluate("c=>map.jumpTo(c)", cam)
    await pg.wait_for_function("k=>KLLamps.state().includes(k+':done') && map.getLayer('lamp-light')", arg=city, timeout=120000)
async def shot(pg, name, wait=6000):
    await pg.wait_for_timeout(wait)
    try: await pg.wait_for_function('map.loaded() && !map.isMoving()', timeout=60000)
    except Exception: pass
    f = OUT + f'{TAG}-{name}.png'; await pg.screenshot(path=f); INFO['shots'].append(f); print('shot', name, flush=True)
HEAD = "k=>{const l=KLLamps.lamps.find(x=>x._k===k)||KLLamps.cities[k.replace('ciudad-','')].lamp; const h=KLLamps.headPx(l), r=map.getContainer().getBoundingClientRect(); return [h.x+r.left, h.y+r.top]}"
NEAREST = "()=>{const W=map.getContainer().clientWidth,H=map.getContainer().clientHeight;let best=null,bd=1e9;for(const l of KLLamps.inView()){if(!l._sky)continue;const h=KLLamps.headPx(l);if(!(h.w>0))continue;const d=Math.hypot(h.x-W*0.5,h.y-H*0.45);if(d<bd){bd=d;best=l._k}}return best}"
async def city_run(pg, city, pre, mobile=False):
    c = C[city]
    await go(pg, city, {"center": c, "zoom": 15.0, "pitch": 50, "bearing": 0})
    await shot(pg, f'{pre}{city}-01-ciudad-una-lampara', 9000)
    INFO[f'{pre}{city}_city_view'] = await pg.evaluate("KLLamps.inView().map(l=>l._isCity?'C':'p').join('')")
    await pg.evaluate("c=>map.jumpTo(c)", {"center": north(c, 120), "zoom": 17.4, "pitch": 52, "bearing": -12})
    await shot(pg, f'{pre}{city}-02-cerca-cielo-ordenado', 8000)
    await pg.evaluate("c=>map.jumpTo(c)", {"center": north(c, 110), "zoom": 18.6, "pitch": 55, "bearing": -12})
    await shot(pg, f'{pre}{city}-03-muy-cerca-nombres', 7000)
    INFO[f'{pre}{city}_names'] = await pg.evaluate("[...document.querySelectorAll('#lampNames span')].filter(e=>e.style.display!=='none').map(e=>e.textContent)")
    k = await pg.evaluate(NEAREST)
    hp = await pg.evaluate(HEAD, k)
    if mobile:
        await pg.touchscreen.tap(hp[0], hp[1]); await pg.wait_for_timeout(1200)
        INFO[f'{pre}{city}_tap1'] = await pg.evaluate("(document.getElementById('lampTip')||{}).innerText")
        await shot(pg, f'{pre}{city}-04-toque-nombre', 600)
        hp = await pg.evaluate(HEAD, k); await pg.touchscreen.tap(hp[0], hp[1]); await pg.wait_for_timeout(2500)
    else:
        await pg.mouse.move(hp[0] - 30, hp[1] + 10); await pg.mouse.move(hp[0], hp[1], steps=5); await pg.wait_for_timeout(1500)
        INFO[f'{pre}{city}_hover'] = await pg.evaluate("(document.getElementById('lampTip')||{}).innerText")
        await shot(pg, f'{pre}{city}-04-pasar-raton', 500)
        await pg.mouse.click(hp[0], hp[1]); await pg.wait_for_timeout(2500)
    INFO[f'{pre}{city}_card'] = await pg.evaluate("({open:KLLamps.openId, h2:(document.querySelector('#lampPlaque h2')||{}).textContent, place:(document.querySelector('#lampPlaque .lp-place')||{}).textContent, city:(document.querySelector('#lampPlaque .lp-city')||{}).textContent})")
    await shot(pg, f'{pre}{city}-05-placa', 3000)
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
    return k
async def search_run(pg, pre, name):
    await pg.evaluate("c=>map.jumpTo(c)", {"center": C['wien'], "zoom": 13, "pitch": 0, "bearing": 0}); await pg.wait_for_timeout(1500)
    for _ in range(4):
        if not await pg.evaluate("!!document.getElementById('q').closest('[inert]')"): break
        await pg.evaluate("(()=>{const t=document.getElementById('panelTab'); if (t && !t.hidden) t.click(); else document.getElementById('sheetHandle').click();})()"); await pg.wait_for_timeout(900)
    await pg.click('#q'); await pg.fill('#q', ''); await pg.keyboard.type(name, delay=30); await pg.wait_for_timeout(3000)
    INFO[f'{pre}search_status'] = await pg.evaluate("document.getElementById('status').textContent")
    INFO[f'{pre}search_results'] = await pg.evaluate("[...document.querySelectorAll('#results li')].slice(0,5).map(l=>l.innerText.replace(/\\n/g,' · '))")
    await shot(pg, f'{pre}busqueda-resultados', 500)
    await pg.locator('#results button[data-lamp]').first.click(); await pg.wait_for_timeout(1500)
    await shot(pg, f'{pre}busqueda-vuela-a-su-lampara', 9000)
    INFO[f'{pre}search_lit'] = await pg.evaluate("({label:document.getElementById('lampLit').textContent, hidden:document.getElementById('lampLit').hidden, lit:KLLamps.litKey, zoom:+map.getZoom().toFixed(2)})")
async def main():
    async with async_playwright() as p:
        if 'd' in PART:
            b, pg = await page(p, 1366, 768, 1)
            if os.environ.get('SKIPCITY') != '1':
                for city in ('wien', 'muenchen'): await city_run(pg, city, 'escritorio-')
            else: await go(pg, 'wien', {"center": C['wien'], "zoom": 15.0, "pitch": 50, "bearing": 0})
            # un nombre de Wien para buscar (persona elegida en los datos, no a mano)
            nm = await pg.evaluate("(()=>{const L=KLLamps.cities.wien.people; return L[Math.floor(L.length*0.37)].n})()")
            INFO['search_name'] = nm
            await search_run(pg, 'escritorio-', nm)
            await b.close()
        if 'm' in PART:
            b, pg = await page(p, 390, 844, 2, True)
            for city in ('wien', 'muenchen'): await city_run(pg, city, 'movil-', True)
            nm = await pg.evaluate("(()=>{const L=KLLamps.cities.muenchen.people; return L[Math.floor(L.length*0.5)].n})()")
            INFO['search_name_m'] = nm
            await search_run(pg, 'movil-', nm)
            await b.close()
        if 't' in PART:
            b, pg = await page(p, 1366, 768, 1)
            c = C['wien']
            await go(pg, 'wien', {"center": north(c, 150), "zoom": 15.8, "pitch": 50, "bearing": 0})
            await pg.wait_for_timeout(6000)
            INFO['transition'] = []
            for z in (15.9, 16.1, 16.3, 16.5, 16.7, 16.9, 17.1, 17.3, 17.5):
                await pg.evaluate("z=>map.jumpTo({zoom:z})", z); await pg.wait_for_timeout(2500)
                st = await pg.evaluate("()=>{const z=map.getZoom(),v=KLLamps.inView();return {z:+z.toFixed(2), skyK:+KLLamps.skyK(z).toFixed(3), cityK:+KLLamps.cityK(z).toFixed(3), city:v.filter(l=>l._isCity).length, sky:v.filter(l=>l._sky).length}}")
                INFO['transition'].append(st)
                await shot(pg, f'transicion-z{z:.1f}', 300)
            await b.close()
    json.dump(INFO, open(OUT + f'{TAG}-info.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in INFO.items() if k != 'shots'}, ensure_ascii=False, indent=1)[:6000])
asyncio.run(main())
