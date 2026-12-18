#!/usr/bin/env python3
# v52: capturas reales del mapa con las lámparas (modo «todos»): residencia «Vivió en» y nacimiento «Nació en» (Praga, Berlín, Ámsterdam).
# Contador y *.workers.dev bloqueados. uso: python3 _v52/tools/shots_v52.py OUT_DIR BASE_URL   (PART=d|m, TAG=local|live)
import asyncio, sys, json, os, time
from playwright.async_api import async_playwright
OUT = sys.argv[1].rstrip('/') + '/'; BASE = sys.argv[2].rstrip('/') + '/'; PART = os.environ.get('PART', 'dm'); TAG = os.environ.get('TAG', 'local')
os.makedirs(OUT, exist_ok=True)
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
    ix = await pg.evaluate("KLLamps.loadIndex().then(j=>j.ciudades.slice(0,40))")
    return b, pg, {c['k']: c for c in ix}
async def shot(pg, name, wait=6000):
    await pg.wait_for_timeout(wait)
    try: await pg.wait_for_function('map.loaded() && !map.isMoving()', timeout=60000)
    except Exception: pass
    f = OUT + f'{TAG}-{name}.png'; await pg.screenshot(path=f); INFO['shots'].append(f); print('shot', name, flush=True)
HEAD = "k=>{const l=KLLamps.lamps.find(x=>x._k===k)||KLLamps.cities[k.replace('ciudad-','')].lamp; const h=KLLamps.headPx(l), r=map.getContainer().getBoundingClientRect(); return [h.x+r.left, h.y+r.top]}"
NEAREST = "()=>{const W=map.getContainer().clientWidth,H=map.getContainer().clientHeight;let best=null,bd=1e9;for(const l of KLLamps.inView()){if(!l._sky)continue;const h=KLLamps.headPx(l);if(!(h.w>0))continue;const d=Math.hypot(h.x-W*0.5,h.y-H*0.45);if(d<bd){bd=d;best=l._k}}return best}"
def north(c, m): return [c['lo'], c['la'] + m / 111320.0]
async def city_run(pg, c, pre, mobile=False, close=True):
    k = c['k']
    await pg.evaluate("c=>map.jumpTo(c)", {"center": [c['lo'], c['la']], "zoom": 15.0, "pitch": 50, "bearing": 0})
    await pg.wait_for_function("k=>KLLamps.state().includes(k+':done') && map.getLayer('lamp-light')", arg=k, timeout=180000)
    await shot(pg, f'{pre}{k}-01-ciudad-una-lampara', 9000)
    INFO[f'{pre}{k}_city_view'] = await pg.evaluate("KLLamps.inView().filter(l=>l._isCity).map(l=>l._city)")
    r = min(c['r'] * 0.15, 60)                                  # descentrado hacia el norte, dentro del cielo (Praga: radio 912 m)
    await pg.evaluate("c=>map.jumpTo(c)", {"center": north(c, r), "zoom": 17.4, "pitch": 52, "bearing": -12})
    await shot(pg, f'{pre}{k}-02-cerca-cielo-ordenado', 9000)
    if close:
        await pg.evaluate("c=>map.jumpTo(c)", {"center": north(c, r), "zoom": 18.6, "pitch": 55, "bearing": -12})
        await shot(pg, f'{pre}{k}-03-muy-cerca-nombres', 8000)
        INFO[f'{pre}{k}_names'] = await pg.evaluate("[...document.querySelectorAll('#lampNames span')].filter(e=>e.style.display!=='none').map(e=>e.textContent)")
    kk = await pg.evaluate(NEAREST)
    hp = await pg.evaluate(HEAD, kk)
    if mobile:
        await pg.touchscreen.tap(hp[0], hp[1]); await pg.wait_for_timeout(1200)
        INFO[f'{pre}{k}_tap1'] = await pg.evaluate("(document.getElementById('lampTip')||{}).innerText")
        hp = await pg.evaluate(HEAD, kk); await pg.touchscreen.tap(hp[0], hp[1]); await pg.wait_for_timeout(2500)
    else:
        await pg.mouse.move(hp[0] - 30, hp[1] + 10); await pg.mouse.move(hp[0], hp[1], steps=5); await pg.wait_for_timeout(1500)
        INFO[f'{pre}{k}_hover'] = await pg.evaluate("(document.getElementById('lampTip')||{}).innerText")
        await pg.mouse.click(hp[0], hp[1]); await pg.wait_for_timeout(2500)
    INFO[f'{pre}{k}_card'] = await pg.evaluate("({open:KLLamps.openId, h2:(document.querySelector('#lampPlaque h2')||{}).textContent, place:(document.querySelector('#lampPlaque .lp-place')||{}).textContent, city:(document.querySelector('#lampPlaque .lp-city')||{}).textContent})")
    await shot(pg, f'{pre}{k}-04-placa', 3000)
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
async def search_run(pg, pre, person):
    await pg.evaluate("c=>map.jumpTo(c)", {"center": [12.5, 50.3], "zoom": 6, "pitch": 0, "bearing": 0}); await pg.wait_for_timeout(1500)
    for _ in range(4):
        if not await pg.evaluate("!!document.getElementById('q').closest('[inert]')"): break
        await pg.evaluate("(()=>{const t=document.getElementById('panelTab'); if (t && !t.hidden) t.click(); else document.getElementById('sheetHandle').click();})()"); await pg.wait_for_timeout(900)
    await pg.click('#q'); await pg.fill('#q', ''); await pg.keyboard.type(person['n'], delay=30); await pg.wait_for_timeout(3500)
    INFO[f'{pre}search'] = {'q': person['n'], 'id': person['id'], 'status': await pg.evaluate("document.getElementById('status').textContent"),
                            'results': await pg.evaluate("[...document.querySelectorAll('#results li')].slice(0,6).map(l=>l.innerText.replace(/\\n/g,' · '))"),
                            'lamp_results': await pg.evaluate("[...document.querySelectorAll('#results li.lamp-res')].slice(0,4).map(l=>l.innerText.replace(/\\n/g,' · '))")}
    await shot(pg, f'{pre}busqueda-resultados', 500)
    await pg.locator('#results button[data-lamp="%s"]' % person['id']).first.click(); await pg.wait_for_timeout(1500)
    await shot(pg, f'{pre}busqueda-vuela-a-su-lampara', 12000)
    INFO[f'{pre}search_lit'] = await pg.evaluate("({label:document.getElementById('lampLit').textContent, hidden:document.getElementById('lampLit').hidden, lit:KLLamps.litKey, zoom:+map.getZoom().toFixed(2)})")
async def born_run(pg, pre, k, mobile=False):
    """Placa digital de una lámpara de nacimiento («Nació en …») y lista mixta de la ciudad."""
    c = (await pg.evaluate("KLLamps.loadIndex().then(j=>j.ciudades)"))
    c = next(x for x in c if x['k'] == k)
    await pg.evaluate("c=>map.jumpTo(c)", {"center": [c['lo'], c['la']], "zoom": 15.0, "pitch": 50, "bearing": 0})
    await pg.wait_for_function("k=>KLLamps.state().includes(k+':done') && map.getLayer('lamp-light')", arg=k, timeout=180000)
    # Lámpara «Nació en» de la ciudad cuya cabeza se puede tocar de verdad: dentro del mapa visible (no bajo la cabecera ni
    # otros controles), no pegada al borde, y que KLLamps.hit devuelva esa misma lámpara. Se prefiere la de antes (L[len/3])
    # si es tocable; si no, otra «Nació en» visible en la misma vista. Antes se usaba L[len/3] a ciegas: en móvil Berlín su
    # cabeza caía bajo la cabecera (y≈37), el toque iba a HEADER y #lampTip, oculto, conservaba el texto de la lámpara
    # anterior (Praga), que innerText devolvía sin saltos de línea.
    pref = await pg.evaluate("k=>{const L=KLLamps.lamps.filter(l=>l._sky&&l.t==='n'&&l._meta&&l._meta.key===k);const l=L[Math.floor(L.length/3)];return l?{k:l._k,la:l.la,lo:l.lo,n:l.n}:null}", k)
    await pg.evaluate("c=>map.jumpTo(c)", {"center": [pref['lo'], pref['la'] - 90 / 111320.0], "zoom": 17.6, "pitch": 52, "bearing": -12})
    await pg.wait_for_timeout(8000)
    try: await pg.wait_for_function('map.loaded() && !map.isMoving()', timeout=60000)
    except Exception: pass
    bl = await pg.evaluate("""a=>{const k=a[0], pref=a[1]; const m=map.getContainer().getBoundingClientRect(), W=map.getContainer().clientWidth, H=map.getContainer().clientHeight;
      const ok=l=>{const h=KLLamps.headPx(l); if(!(h.w>0)) return false; if(h.x<40||h.x>W-70||h.y<40||h.y>H-60) return false;
        const e=document.elementFromPoint(h.x+m.left,h.y+m.top); if(!e||e.tagName!=='CANVAS') return false; return KLLamps.hit({x:h.x,y:h.y})===l._k;};
      const L=KLLamps.lamps.filter(l=>l._sky&&l.t==='n'&&l._meta&&l._meta.key===k);
      const p=L.find(l=>l._k===pref); let pick = (p && ok(p)) ? p : null;
      if(!pick){ let bd=1e9; for (const l of L){ if(!ok(l)) continue; const h=KLLamps.headPx(l); const d=Math.hypot(h.x-W/2,h.y-H*0.45); if(d<bd){bd=d;pick=l;} } }
      return pick?{k:pick._k,la:pick.la,lo:pick.lo,n:pick.n,preferida:pick._k===pref}:null}""", [k, pref['k']])
    if not bl: raise SystemExit(f'{pre}{k}: ninguna lámpara «Nació en» tocable en la vista')
    INFO[f'{pre}{k}_born_lamp'] = bl
    await shot(pg, f'{pre}{k}-10-cielo-con-nacidos', 8000)
    hp = await pg.evaluate(HEAD, bl['k'])
    if mobile:
        INFO[f'{pre}{k}_born_tap_bajo'] = await pg.evaluate("p=>{const e=document.elementFromPoint(p[0],p[1]); return e?(e.id||e.tagName+'.'+e.className):null}", hp)
        await pg.touchscreen.tap(hp[0], hp[1]); await pg.wait_for_timeout(1200)
        INFO[f'{pre}{k}_born_tap1'] = await pg.evaluate("(document.getElementById('lampTip')||{}).innerText")
        INFO[f'{pre}{k}_born_tap1_oculto'] = await pg.evaluate("(()=>{const t=document.getElementById('lampTip'); return t ? t.hidden : null})()")
        hp = await pg.evaluate(HEAD, bl['k']); await pg.touchscreen.tap(hp[0], hp[1]); await pg.wait_for_timeout(2500)
    else:
        await pg.mouse.move(hp[0] - 30, hp[1] + 10); await pg.mouse.move(hp[0], hp[1], steps=5); await pg.wait_for_timeout(1500)
        INFO[f'{pre}{k}_born_hover'] = await pg.evaluate("(document.getElementById('lampTip')||{}).innerText")
        await pg.mouse.click(hp[0], hp[1]); await pg.wait_for_timeout(2500)
    if await pg.evaluate("k=>KLLamps.openId!==k", bl['k']):            # si el clic cayó en otra lámpara, se abre la de nacimiento por su id
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(500)
        await pg.evaluate("k=>KLLamps.open(k)", bl['k']); await pg.wait_for_timeout(2500)
    INFO[f'{pre}{k}_born_card'] = await pg.evaluate("({open:KLLamps.openId, h2:(document.querySelector('#lampPlaque h2')||{}).textContent, place:(document.querySelector('#lampPlaque .lp-place')||{}).textContent, city:(document.querySelector('#lampPlaque .lp-city')||{}).textContent})")
    await shot(pg, f'{pre}{k}-11-placa-nacio-en', 3000)
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
    if not mobile:
        await pg.evaluate("c=>map.jumpTo(c)", {"center": [c['lo'], c['la']], "zoom": 15.5, "pitch": 50, "bearing": 0}); await pg.wait_for_timeout(2500)
        await pg.evaluate("k=>KLLamps.open('ciudad-'+k)", k)
        await shot(pg, f'{pre}{k}-12-lista-ciudad-vivio-y-nacio', 3000)
        INFO[f'{pre}{k}_list_note'] = await pg.evaluate("(document.querySelector('#lampPlaque .lp-lnote')||{}).textContent")
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
async def main():
    async with async_playwright() as p:
        if 'd' in PART:
            b, pg, ix = await page(p, 1366, 768, 1)
            for k in ('prag', 'berlin'): await city_run(pg, ix[k], 'escritorio-', close=(k == 'prag'))
            await born_run(pg, 'escritorio-', 'berlin')
            await born_run(pg, 'escritorio-', 'amsterdam')
            person = await pg.evaluate("fetch('data/lamparas/c/amsterdam.json').then(r=>r.json()).then(j=>{const L=j.lamps.filter(l=>l.t==='n');return L[Math.floor(L.length*0.41)]})")
            await search_run(pg, 'escritorio-nacio-', person)
            await b.close()
        if 'm' in PART:
            b, pg, ix = await page(p, 390, 844, 2, True)
            await city_run(pg, ix['prag'], 'movil-', True, close=False)
            await born_run(pg, 'movil-', 'berlin', True)
            person = await pg.evaluate("fetch('data/lamparas/c/berlin.json').then(r=>r.json()).then(j=>{const L=j.lamps.filter(l=>l.t==='n');return L[Math.floor(L.length*0.5)]})")
            await search_run(pg, 'movil-nacio-', person)
            await b.close()
    json.dump(INFO, open(OUT + f'{TAG}-info.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in INFO.items() if k != 'shots'}, ensure_ascii=False, indent=1)[:7000])
asyncio.run(main())
