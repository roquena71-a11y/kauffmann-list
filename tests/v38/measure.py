"""Mide la carga inicial en teléfono emulado (CPU x4 + red). Uso: measure.py BASE PERFIL RUNS SALIDA.json [--query]
PERFIL: slow4g (1.6 Mbit/s, 150 ms) | 4g (9 Mbit/s, 60 ms). No toca el contador (hosts bloqueados fuera por bwrap)."""
import asyncio, sys, json, statistics, re
from playwright.async_api import async_playwright
BASE, PROF, RUNS, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
NET = {'slow4g': (1.6e6, 0.75e6, 150), '4g': (9e6, 9e6, 60)}[PROF]
INIT = """
(()=>{ window.__m={lt:0,ltmax:0}; try{ new PerformanceObserver(l=>{for(const e of l.getEntries()){window.__m.lt+=e.duration;window.__m.ltmax=Math.max(window.__m.ltmax,e.duration);}}).observe({type:'longtask',buffered:true}); }catch(e){}
 const t=setInterval(()=>{ try{
  const m=window.map; const n=performance.now();
  if(!window.__m.a0 && m && m.getSource && m.getSource('a0') && m.getLayer('a0') && m.queryRenderedFeatures({layers:['a0']}).length>0) window.__m.a0=n;
  if(!window.__m.data && ((typeof DATA!=='undefined' && DATA.length>60000) || window.KL_OV)) window.__m.data=n;
  if(!window.__m.vis && typeof VISIBLE!=='undefined' && VISIBLE.length>60000) window.__m.vis=n;
  if(!window.__m.pts && ((window.KL_OV && KL_OV.ptsReady) || (typeof VISIBLE!=='undefined' && VISIBLE.length>60000)) && m && m.getSource && m.getSource('pts')) window.__m.pts=n;
  if(window.__m.a0 && window.__m.data && window.__m.pts) clearInterval(t);
 }catch(e){} },100); })();
"""
async def run_once(b):
    ctx = await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True, device_scale_factor=2, service_workers='block', locale='es-ES')
    pg = await ctx.new_page(); await pg.add_init_script(INIT)
    cdp = await ctx.new_cdp_session(pg)
    await cdp.send('Network.enable'); await cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
    await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'downloadThroughput': NET[0]/8, 'uploadThroughput': NET[1]/8, 'latency': NET[2]})
    await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
    reqs = {}; sizes = {}
    cdp.on('Network.requestWillBeSent', lambda e: reqs.__setitem__(e['requestId'], e['request']['url']))
    cdp.on('Network.loadingFinished', lambda e: sizes.__setitem__(e['requestId'], e['encodedDataLength']))
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(BASE+'index.html?intro=0&lang=es', wait_until='commit')
    await pg.wait_for_function("window.__m && window.__m.a0 && window.__m.data && window.__m.pts", timeout=240000)
    await pg.wait_for_timeout(1500)
    m = await pg.evaluate("window.__m")
    b1 = {'data': 0, 'app': 0, 'ext': 0}
    for i, sz in sizes.items():
        u = reqs.get(i, '')
        if u.startswith(BASE): b1['data' if '/data/' in u else 'app'] += sz
        else: b1['ext'] += sz
    # fase 2: acercarse a una ciudad (Colonia, z14.5) y esperar a tener las columnas con su ficha
    t0 = await pg.evaluate("(()=>{const t=performance.now(); void map.jumpTo({center:[6.9603,50.9375], zoom:14.5, pitch:45}); return t;})()")
    await pg.wait_for_function("(()=>{ if(typeof VISIBLE==='undefined'||!window.KLAlign||!KLAlign.ready) return false; const b=map.getBounds(); let n=0; for(const s of VISIBLE){ if(s._dlo>=b.getWest()&&s._dlo<=b.getEast()&&s._dla>=b.getSouth()&&s._dla<=b.getNorth()) n++; } return n>=100; })()", timeout=240000)
    t1 = await pg.evaluate("performance.now()")
    await pg.wait_for_timeout(1500)
    own = {k: v for k, v in ((reqs[i], s) for i, s in sizes.items() if i in reqs) if True}
    tot = {'data': 0, 'app': 0, 'ext': 0}
    for i, s in sizes.items():
        u = reqs.get(i, '')
        if u.startswith(BASE): tot['data' if '/data/' in u else 'app'] += s
        else: tot['ext'] += s
    city_b = {'data': 0, 'app': 0, 'ext': 0}
    for i, sz in sizes.items():
        u = reqs.get(i, '')
        if u.startswith(BASE): city_b['data' if '/data/' in u else 'app'] += sz
        else: city_b['ext'] += sz
    stones = sum(s for i, s in sizes.items() if reqs.get(i,'').startswith(BASE) and re.search(r'/data/(stones|overview|tiles|chunks)', reqs.get(i,'')))
    await ctx.close()
    return {'a0_s': m['a0']/1000, 'data_s': m['data']/1000, 'pts_s': m['pts']/1000, 'longtask_s': m['lt']/1000, 'longtask_max_s': m['ltmax']/1000,
            'city_s': (t1-t0)/1000, 'MB_data_city_extra': (city_b['data']-b1['data'])/1e6, 'MB_data_first': b1['data']/1e6, 'MB_app_first': b1['app']/1e6, 'MB_ext_first': b1['ext']/1e6, 'MB_data': tot['data']/1e6, 'MB_app': tot['app']/1e6, 'MB_ext_tiles': tot['ext']/1e6, 'MB_stones_files': stones/1e6, 'errs': errs[:3]}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        res = []
        for i in range(RUNS):
            r = await run_once(b); res.append(r); print(PROF, i, {k: (round(v,2) if isinstance(v,float) else v) for k, v in r.items()}, flush=True)
        await b.close()
    med = {k: round(statistics.median(r[k] for r in res), 2) for k in res[0] if k != 'errs'}
    print('MEDIANA', PROF, med)
    json.dump({'runs': res, 'median': med, 'profile': PROF}, open(OUT, 'w'), indent=1)
asyncio.run(main())
