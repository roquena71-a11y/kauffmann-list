#!/usr/bin/env python3
# v50 — auditoría B/C de las lámparas en el navegador: axe (WCAG 2.2 AA) con la placa, la lista de la ciudad y los resultados
# abiertos (escritorio y teléfono); RGPD (cookies, terceros); tiempo de carga de las lámparas; transición suave del zoom
# (muestreo por fotograma); búsqueda → vuelo → lámpara dentro de la vista. Contador y *.workers.dev bloqueados.
# uso: python3 _v50/tools/audit_lamparas.py BASE_URL OUT.json
import asyncio, sys, json, time
from urllib.parse import urlparse
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/') + '/'; OUT = sys.argv[2]
AXE = open('/workspace/tools-ai/node_modules/axe-core/axe.min.js').read()
TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
R = {'blocked': [], 'errors': [], 'hosts': {}, 'runs': {}}
SITE_HOST = urlparse(BASE).hostname
async def block(route):
    u = route.request.url
    h = urlparse(u).hostname or ''
    R['hosts'][h] = R['hosts'].get(h, 0) + 1
    if 'kl-contador' in u or 'workers.dev' in u: R['blocked'].append(u); await route.abort()
    else: await route.continue_()
async def axe(pg):
    await pg.add_script_tag(content=AXE) if not await pg.evaluate("!!window.axe") else None
    r = await pg.evaluate("(t)=>axe.run(document,{runOnly:{type:'tag',values:t}}).then(r=>({v:r.violations.map(x=>({id:x.id,n:x.nodes.length,t:x.nodes.slice(0,3).map(n=>n.target.join(' '))})), inc:r.incomplete.map(x=>x.id)}))", TAGS)
    return r
async def run(p, name, w, h, dpr, mobile):
    out = {}
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
    ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr, locale='es-ES', is_mobile=mobile, has_touch=mobile)
    await ctx.route('**/*', block)
    await ctx.add_init_script("localStorage.setItem('kauffmann.introSeen','1');")
    pg = await ctx.new_page(); pg.on('pageerror', lambda e: R['errors'].append(f'{name}: {e}'))
    t0 = time.time()
    await pg.goto(BASE + '?intro=0&lang=es', wait_until='load')
    await pg.wait_for_function('window.KLLamps && window.map && map.getLayer("sel-glow")', timeout=180000)
    out['ready_s'] = round(time.time() - t0, 2)
    out['lamps_before_city'] = await pg.evaluate("KLLamps.state()")
    for city, c in (('wien', [16.3565728, 48.2108257]), ('muenchen', [11.5753553, 48.1377881])):
        t1 = time.time()
        await pg.evaluate("c=>map.jumpTo({center:c, zoom:15, pitch:50, bearing:0})", c)
        await pg.wait_for_function("k=>KLLamps.state().includes(k+':done') && map.getLayer('lamp-light')", arg=city, timeout=120000)
        out[f'{city}_ready_ms_swiftshader'] = round((time.time() - t1) * 1000)
        out[f'{city}_fetch_ms'] = await pg.evaluate("k=>{const e=performance.getEntriesByType('resource').find(x=>x.name.includes('lamparas-'+k+'.json'));return e?Math.round(e.responseEnd-e.startTime):null}", city)
        out[f'{city}_bytes'] = await pg.evaluate("k=>{const e=performance.getEntriesByType('resource').find(x=>x.name.includes('lamparas-'+k+'.json'));return e?e.encodedBodySize||e.transferSize:null}", city)
    # transición suave: animación de 15,8 a 17,5 y muestreo por fotograma
    await pg.evaluate("c=>map.jumpTo({center:c, zoom:15.8, pitch:50, bearing:0})", [16.3565728, 48.2121732]); await pg.wait_for_timeout(3000)
    smp = await pg.evaluate("""()=>new Promise(res=>{const s=[];const f=()=>{const z=map.getZoom();s.push([+z.toFixed(3),+KLLamps.skyK(z).toFixed(3),+KLLamps.cityK(z).toFixed(3),performance.now()]);if(map.isMoving())requestAnimationFrame(f);else res(s)};map.easeTo({zoom:17.5,duration:4000});requestAnimationFrame(f)})""")
    jumps = [max(abs(smp[i][1] - smp[i - 1][1]), abs(smp[i][2] - smp[i - 1][2])) for i in range(1, len(smp))]
    gaps = [smp[i][3] - smp[i - 1][3] for i in range(1, len(smp))]
    out['zoom_anim'] = {'frames': len(smp), 'max_fade_step_per_frame': round(max(jumps), 3) if jumps else None, 'median_frame_ms': round(sorted(gaps)[len(gaps) // 2], 1) if gaps else None,
                        'sky_fade_frames': sum(1 for s in smp if 0 < s[1] < 1), 'city_fade_frames': sum(1 for s in smp if 0 < s[2] < 1)}
    # placa de una persona
    await pg.evaluate("c=>map.jumpTo({center:c, zoom:17.6, pitch:52, bearing:-12})", [16.3565728, 48.2118]); await pg.wait_for_timeout(5000)
    k = await pg.evaluate("()=>{const W=map.getContainer().clientWidth,H=map.getContainer().clientHeight;let best=null,bd=1e9;for(const l of KLLamps.inView()){if(!l._sky)continue;const h=KLLamps.headPx(l);const d=Math.hypot(h.x-W/2,h.y-H/2);if(h.w>0&&d<bd){bd=d;best=l._k}}return best}")
    await pg.evaluate("k=>KLLamps.open(k)", k); await pg.wait_for_timeout(2500)
    out['card'] = await pg.evaluate("({h2:document.querySelector('#lampPlaque h2').textContent, place:document.querySelector('#lampPlaque .lp-place').textContent, note:document.querySelector('#lampPlaque .lp-city').textContent, focus:document.activeElement && document.activeElement.id, dialog:document.getElementById('lampPlaque').getAttribute('role')})")
    out['axe_card'] = await axe(pg)
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
    out['card_closed_by_escape'] = await pg.evaluate("document.getElementById('lampPlaque').hidden")
    # lista de la ciudad
    await pg.evaluate("c=>map.jumpTo({center:c, zoom:15.5, pitch:50, bearing:0})", [16.3565728, 48.2108257]); await pg.wait_for_timeout(2500)
    await pg.evaluate("KLLamps.open('ciudad-wien')"); await pg.wait_for_timeout(1500)
    out['list'] = await pg.evaluate("({h2:document.querySelector('#lampPlaque h2').textContent, rows:document.querySelectorAll('#lampVList .lp-row').length, count:document.getElementById('lampLCount').textContent})")
    out['axe_list'] = await axe(pg)
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
    # búsqueda
    for _ in range(4):
        if not await pg.evaluate("!!document.getElementById('q').closest('[inert]')"): break
        await pg.evaluate("(()=>{const t=document.getElementById('panelTab'); if (t && !t.hidden) t.click(); else document.getElementById('sheetHandle').click();})()"); await pg.wait_for_timeout(900)
    nm = await pg.evaluate("KLLamps.cities.wien.people[1234].n")
    await pg.click('#q'); await pg.fill('#q', ''); await pg.keyboard.type(nm, delay=20); await pg.wait_for_timeout(2500)
    out['search'] = {'q': nm, 'status': await pg.evaluate("document.getElementById('status').textContent"), 'lamp_hits': await pg.evaluate("document.querySelectorAll('#results button[data-lamp]').length")}
    out['axe_results'] = await axe(pg)
    await pg.locator('#results button[data-lamp]').first.click(); await pg.wait_for_timeout(1500)
    try: await pg.wait_for_function('!map.isMoving()', timeout=30000)
    except Exception: pass
    await pg.wait_for_timeout(1500)
    out['search_fly'] = await pg.evaluate("()=>{const l=KLLamps.lamps.find(x=>x._k===KLLamps.litKey);const h=KLLamps.headPx(l),W=map.getContainer().clientWidth,H=map.getContainer().clientHeight;const lit=document.getElementById('lampLit');return {lit:KLLamps.litKey,name:l.n,label:lit.textContent,label_visible:!lit.hidden,x:Math.round(h.x),y:Math.round(h.y),W,H,inside:h.x>0&&h.x<W&&h.y>0&&h.y<H,zoom:+map.getZoom().toFixed(2)}}")
    out['cookies'] = len(await ctx.cookies())
    out['axe_violations_total'] = sum(len(out[k]['v']) for k in ('axe_card', 'axe_list', 'axe_results'))
    R['runs'][name] = out
    await b.close()
async def main():
    async with async_playwright() as p:
        await run(p, 'escritorio', 1366, 768, 1, False)
        await run(p, 'movil', 390, 844, 2, True)
    R['third_party_hosts'] = sorted(h for h in R['hosts'] if h and h != SITE_HOST)
    json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(R, ensure_ascii=False, indent=1)[:7000])
asyncio.run(main())
