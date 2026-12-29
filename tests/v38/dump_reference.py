#!/usr/bin/env python3
"""v38: corre la CARGA COMPLETA del mapa (index.html?tiles=0, el camino de v37) y vuelca lo que el cliente calcula: META, países,
ciudades, columnas a0, puntos de dibujo (orden de VISIBLE), luces de casa y los campos de búsqueda de cada placa visible.
Es la entrada de tests/v38/split.py build. Uso: dump_reference.py BASE_URL SALIDA.json
Sin contador: las peticiones a kl-contador / workers.dev se abortan (además del bloqueo de hosts de run-all)."""
import asyncio, sys, json, os, re
from playwright.async_api import async_playwright
BASE, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import split
def fresh_v38():
    # Fase 0: loadFull() lee las placas con permiso escrito de data/v38. Para regenerar se sirven recién calculadas desde las fuentes,
    # así el volcado no depende de un data/v38 anterior (o ausente).
    items, _, files, _, core_tile, _, _, prov, attrs = split.source_parts()
    out = {'lite.json': split.dumps({'meta': {'license': split.MIXED_LICENSE, 'attribution': attrs}, 'map_only': split.map_only_index(items, core_tile, prov)})}
    out.update({'tiles/' + f: txt for f, txt in files.items()})
    return out
V38 = fresh_v38()
async def serve_v38(route):
    k = route.request.url.split('/data/v38/', 1)[1].split('?')[0]
    if k in V38: await route.fulfill(status=200, content_type='application/json', body=V38[k])
    else: await route.continue_()
JS = r"""()=>{
 const pts=POINTS_FC.features.map(f=>f.geometry.coordinates);
 const lights=LIGHTS_FC.features.map(f=>[f.geometry.coordinates[0],f.geometry.coordinates[1],f.properties.n]);
 const m=new Map(), get=s=>{const cc=(s.cc||'DE').toUpperCase(); let c=m.get(cc); if(!c) m.set(cc,c={cc,n:0,w:180,s:90,e:-180,nn:-90}); return c;};
 for(const s of DATA) get(s).n++;
 for(const s of VISIBLE){const c=get(s); if(s.lo<c.w)c.w=s.lo; if(s.lo>c.e)c.e=s.lo; if(s.la<c.s)c.s=s.la; if(s.la>c.nn)c.nn=s.la;}
 const countries=[...m.values()].sort((a,b)=>b.n-a.n);
 const a0=AGG.find(x=>x.L.id==='a0').fc.features.map(f=>[f.properties.n,f.properties.la,f.properties.lo]);
 const v=x=>x==null?'':x;
 const search=VISIBLE.map(s=>[String(s.id),v(s.n),v(s.a),v(s.sub),cityOf(s),v(s.cc),v(s.b),v(s.p)]);
 return {meta:META, pts, lights, countries, a0, cities:CITY_STATS.map(([c,o])=>[c,o.n]), search, nvis:VISIBLE.length, ndata:DATA.length,
         align:{applied:KLAlign.applied,entries:KLAlign.entries,skipped:KLAlign.skipped}};
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME_BIN', '/usr/bin/google-chrome'), headless=True,
                                    args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
        ctx = await b.new_context(viewport={'width': 1200, 'height': 800}, service_workers='block', locale='es-ES')
        await ctx.route(lambda u: 'kl-contador' in u or 'workers.dev' in u, lambda r: r.abort())
        await ctx.route(re.compile(r'.*/data/v38/.*'), serve_v38)
        pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(BASE + 'index.html?tiles=0&intro=0&lang=es', wait_until='load')
        await pg.wait_for_function("typeof DATA!=='undefined' && DATA.length>60000 && window.KLAlign && KLAlign.ready && CITY_STATS.length>0 && AGG.length>=4", timeout=300000)
        await pg.wait_for_timeout(1500)
        d = await pg.evaluate(JS)
        assert not errs, errs
        json.dump(d, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('dump ok: visibles', d['nvis'], 'placas', d['ndata'], 'luces', len(d['lights']), 'países', len(d['countries']), 'ciudades', len(d['cities']), 'a0', len(d['a0']), 'align', d['align'])
        await b.close()
asyncio.run(main())
