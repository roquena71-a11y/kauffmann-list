#!/usr/bin/env python3
# v52 — auditoría B/C de las lámparas en el navegador (residencia «Vivió en» y nacimiento «Nació en»): carga inicial sin datos de lámparas; índice y ciudades
# bajo demanda (Praga, Brno, Frankfurt, Berlín, Hamburgo, Viena); transición suave del zoom (muestreo por fotograma) en Praga;
# placa digital y lista de la ciudad; búsqueda de una persona de una ciudad aún no cargada → carga su ciudad, vuela y la enciende;
# axe (WCAG 2.2 AA) con placa, lista y resultados abiertos; RGPD (cookies, terceros). Contador y *.workers.dev bloqueados.
# v52: además, placa digital de una lámpara de NACIMIENTO (Berlín), nota mixta de la lista de la ciudad y búsqueda de una persona
# con lámpara de nacimiento («Nació en …» en el resultado).
# uso: python3 _v52/tools/audit_lamparas_v52.py BASE_URL OUT.json
import asyncio, sys, json, time
from urllib.parse import urlparse
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/') + '/'; OUT = sys.argv[2]
AXE = open('/workspace/tools-ai/node_modules/axe-core/axe.min.js').read()
TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
CITIES = ['prag', 'bruenn', 'frankfurt-am-main', 'berlin', 'hamburg', 'wien']
R = {'blocked': [], 'errors': [], 'hosts': {}, 'runs': {}}
SITE_HOST = urlparse(BASE).hostname
async def block(route):
    u = route.request.url
    h = urlparse(u).hostname or ''
    R['hosts'][h] = R['hosts'].get(h, 0) + 1
    if 'kl-contador' in u or 'workers.dev' in u: R['blocked'].append(u); await route.abort()
    else: await route.continue_()
async def axe(pg):
    if not await pg.evaluate("!!window.axe"): await pg.add_script_tag(content=AXE)
    return await pg.evaluate("(t)=>axe.run(document,{runOnly:{type:'tag',values:t}}).then(r=>({v:r.violations.map(x=>({id:x.id,n:x.nodes.length,t:x.nodes.slice(0,3).map(n=>n.target.join(' '))})), inc:r.incomplete.map(x=>x.id)}))", TAGS)
RES = "p=>{const e=performance.getEntriesByType('resource').filter(x=>x.name.includes(p));return e.map(x=>({u:x.name.split('/').slice(-2).join('/'),ms:Math.round(x.responseEnd-x.startTime),b:x.encodedBodySize||x.transferSize}))}"
async def run(p, name, w, h, dpr, mobile):
    out = {}
    b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
    ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr, locale='es-ES', is_mobile=mobile, has_touch=mobile, service_workers='block')
    await ctx.route('**/*', block)
    await ctx.add_init_script("localStorage.setItem('kauffmann.introSeen','1');")
    pg = await ctx.new_page(); pg.on('pageerror', lambda e: R['errors'].append(f'{name}: {e}'))
    R.setdefault('console_errors', [])
    pg.on('console', lambda m, name=name: R['console_errors'].append(f'{name}: {m.text}') if m.type == 'error' else None)
    t0 = time.time()
    await pg.goto(BASE + '?intro=0&lang=es', wait_until='load')
    await pg.wait_for_function('window.KLLamps && window.map && map.getLayer("sel-glow")', timeout=180000)
    out['ready_s'] = round(time.time() - t0, 2)
    await pg.wait_for_timeout(3000)
    out['initial_zoom'] = await pg.evaluate("+map.getZoom().toFixed(2)")
    out['initial_lamp_requests'] = await pg.evaluate(RES, 'data/lamparas')
    out['state0'] = await pg.evaluate("KLLamps.state()")
    IX = await pg.evaluate("fetch('data/lamparas/index.json').then(r=>r.json())")
    byk = {c['k']: c for c in IX['ciudades']}
    out['index'] = {'ciudades': len(IX['ciudades']), 'n': IX['n']}
    for k in CITIES:
        c = byk[k]
        t1 = time.time()
        await pg.evaluate("c=>map.jumpTo({center:c, zoom:15, pitch:50, bearing:0})", [c['lo'], c['la']])
        await pg.wait_for_function("k=>KLLamps.state().includes(k+':done') && map.getLayer('lamp-light')", arg=k, timeout=120000)
        await pg.wait_for_timeout(1500)
        v = await pg.evaluate("()=>{const v=KLLamps.inView();return {city:v.filter(l=>l._isCity).map(l=>l._city), sky:v.filter(l=>l._sky).length}}")
        out[f'{k}'] = {'ready_ms_swiftshader': round((time.time() - t1) * 1000), 'n': c['n'], 'fetch': await pg.evaluate(RES, 'lamparas/c/' + k + '.json'),
                       'city_lamp_in_view': k in v['city'], 'sky_lamps_in_view_z15': v['sky'], 'people_loaded': await pg.evaluate("k=>KLLamps.cities[k].people.length", k)}
    out['loaded_cities_after_tour'] = await pg.evaluate("KLLamps.state()")
    # transición suave en Praga
    P = byk['prag']
    await pg.evaluate("c=>map.jumpTo({center:c, zoom:15.8, pitch:50, bearing:0})", [P['lo'], P['la'] + 150 / 111320]); await pg.wait_for_timeout(3000)
    smp = await pg.evaluate("""()=>new Promise(res=>{const s=[];const f=()=>{const z=map.getZoom();s.push([+z.toFixed(3),+KLLamps.skyK(z).toFixed(3),+KLLamps.cityK(z).toFixed(3),performance.now()]);if(map.isMoving())requestAnimationFrame(f);else res(s)};map.easeTo({zoom:17.5,duration:4000});requestAnimationFrame(f)})""")
    jumps = [max(abs(smp[i][1] - smp[i - 1][1]), abs(smp[i][2] - smp[i - 1][2])) for i in range(1, len(smp))]
    gaps = [smp[i][3] - smp[i - 1][3] for i in range(1, len(smp))]
    out['zoom_anim_prag'] = {'frames': len(smp), 'max_fade_step_per_frame': round(max(jumps), 3) if jumps else None, 'median_frame_ms': round(sorted(gaps)[len(gaps) // 2], 1) if gaps else None,
                             'sky_fade_frames': sum(1 for s in smp if 0 < s[1] < 1), 'city_fade_frames': sum(1 for s in smp if 0 < s[2] < 1)}
    # placa de una persona de Praga
    await pg.evaluate("c=>map.jumpTo({center:c, zoom:17.6, pitch:52, bearing:-12})", [P['lo'], P['la'] + 330 / 111320]); await pg.wait_for_timeout(5000)
    k = await pg.evaluate("()=>{const W=map.getContainer().clientWidth,H=map.getContainer().clientHeight;let best=null,bd=1e9;for(const l of KLLamps.inView()){if(!l._sky)continue;const h=KLLamps.headPx(l);const d=Math.hypot(h.x-W/2,h.y-H/2);if(h.w>0&&d<bd){bd=d;best=l._k}}return best}")
    await pg.evaluate("k=>KLLamps.open(k)", k); await pg.wait_for_timeout(2500)
    out['card'] = await pg.evaluate("({id:KLLamps.openId, h2:document.querySelector('#lampPlaque h2').textContent, place:document.querySelector('#lampPlaque .lp-place').textContent, note:document.querySelector('#lampPlaque .lp-city').textContent, src:[...document.querySelectorAll('#lampPlaque .lp-small')].map(e=>e.textContent).pop(), focus:document.activeElement && document.activeElement.id, dialog:document.getElementById('lampPlaque').getAttribute('role')})")
    out['axe_card'] = await axe(pg)
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
    out['card_closed_by_escape'] = await pg.evaluate("document.getElementById('lampPlaque').hidden")
    # v52: placa digital de una lámpara de nacimiento en Berlín
    B = byk['berlin']
    bl = await pg.evaluate("()=>{const L=KLLamps.lamps.filter(l=>l._sky&&l.t==='n'&&l._meta&&l._meta.key==='berlin');return L.length?{k:L[0]._k,la:L[0].la,lo:L[0].lo,n:L.length}:null}")
    out['born_lamps_loaded_berlin'] = bl and bl['n']
    if bl:
        await pg.evaluate("c=>map.jumpTo({center:c, zoom:17.6, pitch:52, bearing:-12})", [bl['lo'], bl['la'] - 120 / 111320]); await pg.wait_for_timeout(4000)
        await pg.evaluate("k=>KLLamps.open(k)", bl['k']); await pg.wait_for_timeout(2500)
        out['card_born'] = await pg.evaluate("({id:KLLamps.openId, h2:document.querySelector('#lampPlaque h2').textContent, place:document.querySelector('#lampPlaque .lp-place').textContent, note:document.querySelector('#lampPlaque .lp-city').textContent, src:[...document.querySelectorAll('#lampPlaque .lp-small')].map(e=>e.textContent).pop(), dialog:document.getElementById('lampPlaque').getAttribute('role')})")
        out['axe_card_born'] = await axe(pg)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
        await pg.evaluate("c=>map.jumpTo({center:c, zoom:15.5, pitch:50, bearing:0})", [B['lo'], B['la']]); await pg.wait_for_timeout(2500)
        await pg.evaluate("KLLamps.open('ciudad-berlin')"); await pg.wait_for_timeout(1500)
        out['list_berlin'] = await pg.evaluate("({h2:document.querySelector('#lampPlaque h2').textContent, note:document.querySelector('#lampPlaque .lp-lnote').textContent, rows:document.querySelectorAll('#lampVList .lp-row').length, born_rows_visible:[...document.querySelectorAll('#lampVList .lp-row')].filter(r=>/nació aquí/.test(r.textContent)).length, count:document.getElementById('lampLCount').textContent})")
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
    else:
        out['axe_card_born'] = {'v': [{'id': 'sin-lampara-de-nacimiento-en-berlin', 'n': 1, 't': []}], 'inc': []}
    # lista de la ciudad de Praga
    await pg.evaluate("c=>map.jumpTo({center:c, zoom:15.5, pitch:50, bearing:0})", [P['lo'], P['la']]); await pg.wait_for_timeout(2500)
    await pg.evaluate("KLLamps.open('ciudad-prag')"); await pg.wait_for_timeout(1500)
    out['list'] = await pg.evaluate("({h2:document.querySelector('#lampPlaque h2').textContent, rows:document.querySelectorAll('#lampVList .lp-row').length, count:document.getElementById('lampLCount').textContent})")
    out['axe_list'] = await axe(pg)
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(800)
    # búsqueda de una persona de una ciudad pequeña aún no cargada
    small = [c for c in IX['ciudades'] if c['k'] not in CITIES and 3 <= c['n'] <= 30][7 if mobile else 3]
    person = (await pg.evaluate("f=>fetch(f).then(r=>r.json())", 'data/lamparas/c/' + small['k'] + '.json'))['lamps'][1]
    out['search_target'] = {'city': small['k'], 'city_name': small['c'], 'id': person['id'], 'n': person['n'], 'loaded_before': await pg.evaluate("k=>KLLamps.state().includes(k+':')", small['k'])}
    await pg.evaluate("c=>map.jumpTo({center:c, zoom:6, pitch:0, bearing:0})", [12.5, 50.5]); await pg.wait_for_timeout(1500)
    for _ in range(4):
        if not await pg.evaluate("!!document.getElementById('q').closest('[inert]')"): break
        await pg.evaluate("(()=>{const t=document.getElementById('panelTab'); if (t && !t.hidden) t.click(); else document.getElementById('sheetHandle').click();})()"); await pg.wait_for_timeout(900)
    await pg.click('#q'); await pg.fill('#q', ''); await pg.keyboard.type(person['n'], delay=20); await pg.wait_for_timeout(3500)
    out['search'] = {'q': person['n'], 'status': await pg.evaluate("document.getElementById('status').textContent"),
                     'lamp_hits': await pg.evaluate("document.querySelectorAll('#results button[data-lamp]').length"),
                     'target_hit': await pg.evaluate("id=>!!document.querySelector('#results button[data-lamp=\"'+id+'\"]')", person['id']),
                     'first_li_is_lamp': await pg.evaluate("(()=>{const f=document.querySelector('#results li');return f?f.classList.contains('lamp-res'):null})()"),
                     'plaque_hits': await pg.evaluate("document.querySelectorAll('#results li:not(.lamp-res)').length"),
                     'lamp_after_all_plaques': await pg.evaluate("(()=>{const L=[...document.querySelectorAll('#results > li')];const i=L.findIndex(l=>l.classList.contains('lamp-res'));return i<0||L.slice(i).every(l=>l.classList.contains('lamp-res'))})()"),
                     'shards': await pg.evaluate(RES, 'lamparas/buscar/')}
    out['axe_results'] = await axe(pg)
    await pg.locator('#results button[data-lamp="%s"]' % person['id']).first.click(); await pg.wait_for_timeout(2000)
    try: await pg.wait_for_function('!map.isMoving()', timeout=30000)
    except Exception: pass
    await pg.wait_for_timeout(2000)
    out['search_fly'] = await pg.evaluate("()=>{const l=KLLamps.lamps.find(x=>x._k===KLLamps.litKey);if(!l)return {lit:KLLamps.litKey,missing:true};const h=KLLamps.headPx(l),W=map.getContainer().clientWidth,H=map.getContainer().clientHeight;const lit=document.getElementById('lampLit');return {lit:KLLamps.litKey,name:l.n,label:lit.textContent,label_visible:!lit.hidden,x:Math.round(h.x),y:Math.round(h.y),W,H,inside:h.x>0&&h.x<W&&h.y>0&&h.y<H,zoom:+map.getZoom().toFixed(2)}}")
    out['search_city_loaded'] = await pg.evaluate("k=>KLLamps.state().includes(k+':done')", small['k'])
    # v52: búsqueda de una persona con lámpara de nacimiento de una ciudad pequeña
    # v52 (auditoría): la búsqueda muestra como mucho 12 lámparas («y N más: escriba más letras»); un nombre muy repetido
    # (p. ej. «Richard Kohn», 15 lámparas) puede quedar fuera de esas 12 aunque la búsqueda funcione. Se elige la primera persona
    # de nacimiento cuyo nombre completo coincide con ≤ 12 lámparas, para poder pulsar su resultado.
    cands = [c for c in IX['ciudades'] if c['k'] not in CITIES and c.get('nn', 0) >= 1 and 3 <= c['n'] <= 40][5 if mobile else 2:]
    smallb = pb = None
    for c in cands:
        for x in [x for x in (await pg.evaluate("f=>fetch(f).then(r=>r.json())", 'data/lamparas/c/' + c['k'] + '.json'))['lamps'] if x.get('t') == 'n']:
            shard = await pg.evaluate("ch=>fetch('data/lamparas/buscar/' + ch + '.json').then(r=>r.json()).then(j=>j.p)", (lambda c0: c0 if 'a' <= c0 <= 'z' else '0')(x['n'].strip().lower()[0]))
            if sum(1 for r in shard if r[1] == x['n']) <= 12:
                smallb, pb = c, x; break
        if pb: break
    await pg.evaluate("c=>map.jumpTo({center:c, zoom:6, pitch:0, bearing:0})", [12.5, 50.5]); await pg.wait_for_timeout(1500)
    for _ in range(4):
        if not await pg.evaluate("!!document.getElementById('q').closest('[inert]')"): break
        await pg.evaluate("(()=>{const t=document.getElementById('panelTab'); if (t && !t.hidden) t.click(); else document.getElementById('sheetHandle').click();})()"); await pg.wait_for_timeout(900)
    await pg.click('#q'); await pg.fill('#q', ''); await pg.keyboard.type(pb['n'], delay=20); await pg.wait_for_timeout(3500)
    out['search_born'] = {'q': pb['n'], 'city': smallb['k'], 'id': pb['id'],
                          'target_meta': await pg.evaluate("id=>{const b=document.querySelector('#results button[data-lamp=\"'+id+'\"]');return b?b.querySelector('.meta').textContent:null}", pb['id']),
                          'lamp_after_all_plaques': await pg.evaluate("(()=>{const L=[...document.querySelectorAll('#results > li')];const i=L.findIndex(l=>l.classList.contains('lamp-res'));return i<0||L.slice(i).every(l=>l.classList.contains('lamp-res'))})()")}
    await pg.locator('#results button[data-lamp="%s"]' % pb['id']).first.click(); await pg.wait_for_timeout(2000)
    try: await pg.wait_for_function('!map.isMoving()', timeout=30000)
    except Exception: pass
    await pg.wait_for_timeout(1500)
    out['search_born_fly'] = await pg.evaluate("()=>({lit:KLLamps.litKey, label:document.getElementById('lampLit').textContent, visible:!document.getElementById('lampLit').hidden})")
    out['cookies'] = len(await ctx.cookies())
    out['axe_violations_total'] = sum(len(out[k]['v']) for k in ('axe_card', 'axe_card_born', 'axe_list', 'axe_results'))
    R['runs'][name] = out
    await b.close()
async def main():
    async with async_playwright() as p:
        await run(p, 'escritorio', 1366, 768, 1, False)
        await run(p, 'movil', 390, 844, 2, True)
    R['third_party_hosts'] = sorted(h for h in R['hosts'] if h and h != SITE_HOST)
    json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(R, ensure_ascii=False, indent=1)[:9000])
asyncio.run(main())
