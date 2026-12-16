#!/usr/bin/env python3
"""Auditoría B v49 — comportamiento del mapa (navegador real, servidor local del repo; contador y workers.dev bloqueados).
1) carga completa (?tiles=0): DATA/VISIBLE, las 72 altas visibles con punto de dibujo; 2) carga normal por teselas: recuento en
pantalla, ficha de una muestra de altas (nombre, dirección, fuente y licencia), búsqueda por apellido; 3) mapa 2D con los archivos
nuevos; 4) el diff de código solo toca listas de fuentes (sin cambios en columnas, estilo ni animaciones). Sale 1 si algo falla."""
import asyncio, json, os, sys, subprocess
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(ROOT)
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8981/').rstrip('/') + '/'
alt = json.load(open('_v49/altas/v49.json')); NEW = sorted(x for v in alt.values() for x in v)
F = []; OK = []
def ok(c, m): (OK if c else F).append(m); print(('OK   ' if c else 'FALLA ') + m, flush=True)
def blk(u): return 'kl-contador' in u or 'workers.dev' in u
async def newctx(b, w=1366, h=800, mob=False):
    ctx = await b.new_context(viewport={'width': w, 'height': h}, is_mobile=mob, has_touch=mob, service_workers='block', locale='es-ES')
    hosts = set(); await ctx.route(lambda u: blk(u), lambda r: r.abort())
    ctx.on('request', lambda r: hosts.add(r.url.split('/')[2]))
    return ctx, hosts
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
        # 1) carga completa
        ctx, hosts = await newctx(b); pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(BASE + 'index.html?tiles=0&intro=0&lang=es', wait_until='load')
        await pg.wait_for_function("typeof DATA!=='undefined' && DATA.length>100000 && window.KLAlign && KLAlign.ready", timeout=300000)
        r = await pg.evaluate("""(ids)=>{const vis=new Set(VISIBLE.map(s=>String(s.id))); const d=new Map(DATA.map(s=>[String(s.id),s]));
            return {ndata:DATA.length, nvis:VISIBLE.length, falta:ids.filter(i=>!vis.has(i)), sin_src:ids.filter(i=>!(d.get(i)||{}).src),
                    added:ids.filter(i=>d.get(i) && isAddedStone(d.get(i))).length}}""", NEW)
        ok(r['ndata'] == 103599 and r['nvis'] == 103598, 'carga completa: %d registros, %d visibles' % (r['ndata'], r['nvis']))
        ok(not r['falta'], 'las 72 altas están en VISIBLE (dibujadas): faltan %s' % r['falta'][:5])
        ok(r['added'] == 72, 'las 72 se reconocen como placas añadidas de fuente abierta (isAddedStone)')
        ok(not errs, 'sin errores de página en carga completa %s' % errs[:2])
        await ctx.close()
        # 2) carga normal (teselas), móvil y escritorio
        for name, w, h, mob in (('telefono', 412, 915, True), ('escritorio', 1366, 800, False)):
            ctx, hosts = await newctx(b, w, h, mob); pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(BASE + 'index.html?intro=0&lang=es', wait_until='load')
            await pg.wait_for_function("typeof map!=='undefined' && map.loaded()", timeout=180000)
            await pg.wait_for_timeout(3000)
            t = await pg.evaluate("document.body.innerText")
            ok('103.599 placas' in t, '%s: el contador dice «103.599 placas en el mapa»' % name)
            sample = alt['kiel'] + alt['moers'] + alt['krefeld'] + alt['wesel'][:6]
            for sid in sample:
                s = next(x for f in ('data/kiel-added-20261216.json', 'data/moers-added-20261121.json', 'data/krefeld-added-20261121.json', 'data/wesel-added-20261216.json') for x in json.load(open(f))['stones'] if x['id'] == sid)
                await pg.evaluate("(h)=>{location.hash=h}", '#s=' + sid)
                try: await pg.wait_for_function("(n)=>document.body.innerText.includes(n)", arg=s['n'], timeout=30000)
                except Exception: pass
                t = await pg.evaluate("document.body.innerText")
                lab = {'kiel': 'Stadtarchiv Kiel', 'wesel': 'Stadt Wesel', 'moers': 'Moers', 'krefeld': 'Krefeld'}[s['src']]
                ok(s['n'] in t and (s.get('a') or '').split(',')[0] in t and lab in t, '%s: ficha %s «%s» con dirección y fuente' % (name, sid, s['n']))
                await pg.evaluate("history.replaceState(null,'',location.pathname+location.search)")
            # búsqueda
            await pg.goto(BASE + 'index.html?intro=0&lang=es', wait_until='load')
            await pg.wait_for_function("typeof map!=='undefined' && map.loaded()", timeout=180000)
            async def buscar(txt):   # en el móvil la caja está en la hoja inferior: se escribe con el evento input real
                await pg.evaluate("(t)=>{const q=document.getElementById('q'); q.focus(); q.value=t; q.dispatchEvent(new Event('input',{bubbles:true}));}", txt)
            await buscar('Wiesner'); await pg.wait_for_timeout(2500)
            try: await pg.wait_for_function("document.querySelector('#results') && document.querySelector('#results').innerText.includes('Regina Gerda Ruth Wiesner')", timeout=30000)
            except Exception: pass
            rt = await pg.evaluate("(document.querySelector('#results')||{}).innerText||''")
            ok('Regina Gerda Ruth Wiesner' in rt, '%s: buscar «Wiesner» encuentra a Regina Gerda Ruth Wiesner (Kiel)' % name)
            await buscar('Sanders Wesel'); await pg.wait_for_timeout(2500)
            try: await pg.wait_for_function("document.querySelector('#results') && document.querySelector('#results').innerText.includes('Sibylle Sanders')", timeout=30000)
            except Exception: pass
            rt = await pg.evaluate("(document.querySelector('#results')||{}).innerText||''")
            ok('Sibylle Sanders' in rt, '%s: buscar «Sanders Wesel» encuentra a la familia Sanders (Wesel)' % name)
            ext = sorted(h for h in hosts if not h.startswith('127.0.0.1'))
            ok(not errs, '%s: sin errores de página %s' % (name, errs[:2]))
            print('     hosts externos pedidos (%s): %s' % (name, ext))
            await ctx.close()
        # 3) 2D
        ctx, hosts = await newctx(b); pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(BASE + '2d/index.html', wait_until='load')
        try: await pg.wait_for_function("typeof DATA!=='undefined' && DATA.length>100000", timeout=180000)
        except Exception: pass
        r2 = await pg.evaluate("(ids)=>{const s=new Set((typeof DATA!=='undefined'?DATA:[]).map(x=>String(x.id))); return {n:(typeof DATA!=='undefined'?DATA.length:-1), falta:ids.filter(i=>!s.has(i))}}", NEW)
        ok(r2['n'] > 100000 and not r2['falta'], 'mapa clásico 2D: %d registros, las 72 altas presentes (faltan %s)' % (r2['n'], r2['falta'][:3]))
        ok(not errs, '2D sin errores de página %s' % errs[:2])
        await ctx.close(); await b.close()
    # 4) diff de código
    d = subprocess.run(['git', 'diff', '--stat', '9195d27bc', 'HEAD', '--', '*.js', '*.css', '*.html', ':(exclude)api/*'], capture_output=True, text=True).stdout
    files = [l.split('|')[0].strip() for l in d.splitlines() if '|' in l]
    ok(set(files) <= {'app3d.js', '2d/app.js', 'sw.js', 'index.html', '2d/index.html'}, 'código cambiado solo en listas de fuentes y huellas de versión: %s' % files)
    js = subprocess.run(['git', 'diff', '-U0', '9195d27bc', 'HEAD', '--', 'app3d.js', '2d/app.js'], capture_output=True, text=True).stdout
    plus = [l for l in js.splitlines() if l.startswith('+') and not l.startswith('+++')]
    ok(all(any(k in l for k in ('kiel', 'wesel', 'leipzig_ab', 'leipzigab', "ki-|we-", 'ADDED_ID_RE', 'ADDED_SRCS', "'osm47'")) for l in plus), 'diff JS: solo entradas de fuentes Kiel/Wesel (%d líneas)' % len(plus))
    ok(not subprocess.run(['git', 'diff', '--name-only', '9195d27bc', 'HEAD', '--', 'columns.js', 'mapui.js', 'mejoras.js', 'plaquetext.js', 'imagery.js', '*.css'], capture_output=True, text=True).stdout.strip(), 'columnas (cuadradas, doradas), estilo y animaciones sin tocar: columns.js, mapui.js, mejoras.js, plaquetext.js, imagery.js, CSS idénticos a v48')
    print('\nRESUMEN B: %d OK, %d FALLAS' % (len(OK), len(F)))
    sys.exit(1 if F else 0)
asyncio.run(main())
