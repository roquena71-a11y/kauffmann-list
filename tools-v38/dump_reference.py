"""Corre la app v37 completa (sin throttling) y vuelca lo que el cliente calcula hoy: puntos de dibujo, luces, países, ciudades, META y capa por placa.
Uso: dump_reference.py BASE SALIDA.json   (hosts del contador bloqueados por bwrap)"""
import asyncio, sys, json
from playwright.async_api import async_playwright
BASE, OUT = sys.argv[1], sys.argv[2]
JS = """()=>{
 const r=(x)=>Math.round(x*1e7);
 const pts=POINTS_FC.features.map(f=>f.geometry.coordinates);
 const lights=LIGHTS_FC.features.map(f=>[f.geometry.coordinates[0],f.geometry.coordinates[1],f.properties.n]);
 const m=new Map(), get=s=>{const cc=(s.cc||'DE').toUpperCase(); let c=m.get(cc); if(!c) m.set(cc,c={cc,n:0,w:180,s:90,e:-180,nn:-90}); return c;};
 for(const s of DATA) get(s).n++;
 for(const s of VISIBLE){const c=get(s); if(s.lo<c.w)c.w=s.lo; if(s.lo>c.e)c.e=s.lo; if(s.la<c.s)c.s=s.la; if(s.la>c.nn)c.nn=s.la;}
 const countries=[...m.values()].sort((a,b)=>b.n-a.n);
 const per=DATA.map(s=>[s.id,s._aliasOf||0,s._dla,s._dlo,s._ang||0,s.la,s.lo]);
 return {meta:META, pts, lights, countries, cities:CITY_STATS.map(([c,o])=>[c,o.n]), per, nvis:VISIBLE.length, ndata:DATA.length, align:{applied:KLAlign.applied,entries:KLAlign.entries,skipped:KLAlign.skipped}};
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width':1200,'height':800}, service_workers='block', locale='es-ES')
        pg = await ctx.new_page()
        await pg.goto(BASE+'index.html?intro=0&lang=es', wait_until='load')
        await pg.wait_for_function("typeof DATA!=='undefined' && DATA.length>60000 && window.KLAlign && KLAlign.ready", timeout=180000)
        await pg.wait_for_timeout(3000)
        d = await pg.evaluate(JS)
        json.dump(d, open(OUT,'w'), separators=(',',':'))
        print('ok', d['nvis'], d['ndata'], len(d['pts']), len(d['lights']), len(d['countries']), len(d['cities']), d['align'])
        await b.close()
asyncio.run(main())
