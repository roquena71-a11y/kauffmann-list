import asyncio, sys, json
from playwright.async_api import async_playwright
BASE=sys.argv[1]; REF=json.load(open('/workspace/v24-data/preview-v38-carga/ref-dump.json'))
ref={p[0]:p for p in REF['per']}
PLACES={'berlin':(13.3503,52.5217,15),'koeln':(6.9603,50.9375,14),'dublin':(-6.28,53.333,15),'dorf':(8.7585,48.4192,15)}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True, device_scale_factor=2, service_workers='block', locale='es-ES')
        pg = await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type in('error','warning') and 'tile' not in m.text.lower() and 'GL' not in m.text else None)
        await pg.goto(BASE+'index.html?intro=0&lang=es', wait_until='load')
        await pg.wait_for_function("typeof TILEMODE!=='undefined' && TILEMODE && map.getSource('a0')", timeout=60000)
        await pg.wait_for_timeout(2000)
        print('tilemode', await pg.evaluate("({tm:TILEMODE, data:DATA.length, vis:VISIBLE.length, agg:AGG.length, countries:document.querySelectorAll('#countries button[data-cc]').length, status:document.querySelector('#status').textContent, clu:!!map.getSource('kl-clu')})"))
        for name,(lo,la,z) in PLACES.items():
            await pg.evaluate(f"void map.jumpTo({{center:[{lo},{la}], zoom:{z}, pitch:30}})")
            await pg.wait_for_function("window.KLAlign && KLAlign.ready", timeout=60000)
            await pg.wait_for_timeout(3500)
            info = await pg.evaluate("(()=>{const b=map.getBounds(); const r=[]; for(const s of VISIBLE){ if(s._dlo>=b.getWest()&&s._dlo<=b.getEast()&&s._dla>=b.getSouth()&&s._dla<=b.getNorth()) r.push([s.id,s._dla,s._dlo,s._ang||0]); } return {n:r.length,r, data:DATA.length, vis:VISIBLE.length, tiles:TILE_STATE.size, align:[KLAlign.applied,KLAlign.entries,KLAlign.skipped], cols:map.getStyle().layers.filter(l=>l.id.startsWith('col-')).length}})()")
            bad=0; mis=0
            for id,dla,dlo,ang in info['r']:
                x=ref.get(id)
                if not x: mis+=1; continue
                if x[1]: bad+=1; continue
                if abs(x[2]-dla)>1e-9 or abs(x[3]-dlo)>1e-9 or abs(x[4]-ang)>1e-9: bad+=1
            print(name, 'visibles en pantalla', info['n'], 'distintas del ref', bad, 'sin ref', mis, 'DATA', info['data'], 'VISIBLE', info['vis'], 'teselas', info['tiles'], 'align', info['align'], 'capas col', info['cols'])
        print('errores', errs[:8])
        await pg.screenshot(path='func-last.png')
        await b.close()
asyncio.run(main())
