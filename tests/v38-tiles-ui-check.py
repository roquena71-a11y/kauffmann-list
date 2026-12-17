#!/usr/bin/env python3
"""v38: la carga rápida (por defecto) se ve y se comporta igual que la carga completa (?tiles=0).
 1. Vista inicial: columnas a0–a3, luz dorada (puntos), cuadros agrupados, luces de casa, países, ciudades, META y estado iguales.
 2. Búsqueda: misma lista (placas + personas de Wikidata), mismo estado, para 14 búsquedas (con y sin filtro de lugar).
 3. Fichas: un enlace #s=<id> abierto en frío y otras fichas (fusionada, alias, lista municipal, foto añadida, fecha en conflicto,
    discrepancia de dirección, Países Bajos) con el MISMO HTML que en la carga completa; tocar una placa suelta del resumen abre su ficha.
 4. Columnas una a una al acercarse (zoom de calle) y ningún error de página.
 5. Sin conexión: con «Guardar el mapa para usarlo sin conexión» el mapa, la búsqueda y una ficha lejana funcionan sin red;
    sin guardar, una zona no visitada avisa «Sin conexión…» y no rompe nada.
Uso: v38-tiles-ui-check.py BASE_URL   (sin contador: kl-contador / workers.dev se abortan)"""
import asyncio, sys, os, json, zlib, struct
def gold(png):
    """píxeles dorados (columnas #c6a15b–#e0b020 con luz) en una captura PNG RGB/RGBA de 8 bits, sin dependencias"""
    w, h = struct.unpack('>II', png[16:24]); ct = png[25]; bpp = 4 if ct == 6 else 3
    pos, raw = 8, b''
    while pos < len(png):
        n = struct.unpack('>I', png[pos:pos+4])[0]; typ = png[pos+4:pos+8]
        if typ == b'IDAT': raw += png[pos+8:pos+8+n]
        pos += 12 + n
    d = zlib.decompress(raw); st = w * bpp; prev = bytearray(st); cnt = 0; o = 0
    for y in range(h):
        f = d[o]; line = bytearray(d[o+1:o+1+st]); o += 1 + st
        for x in range(st):
            a = line[x-bpp] if x >= bpp else 0; b = prev[x]; c = prev[x-bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif f == 4:
                pp = a + b - c; pa, pb, pc = abs(pp-a), abs(pp-b), abs(pp-c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        for x in range(0, st, bpp):
            r, g, bl = line[x], line[x+1], line[x+2]
            if r > 120 and r > g > bl and r - bl > 70 and g - bl > 35: cnt += 1
        prev = line
    return cnt
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/') + '/'
ARGS = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage']
QUERIES = [('Gluck', ''), ('Cohen', ''), ('Rosenthal', ''), ('Levi', 'Berlin'), ('Müller', 'Köln'), ('Amsterdam', ''), ('paises bajos', ''),
           ('Schwarz Hamburg', ''), ('Wien', ''), ('Kohn', 'Wien'), ('Jakubowicz', ''), ('Mendelsohn', ''), ('', 'Dublin'), ('Isestraße', '')]
INIT = r"""() => ({
  agg: AGG.map(x => [x.L.id, JSON.stringify(x.fc)]),
  pts: JSON.stringify(POINTS_FC.features.map(f => f.geometry.coordinates)),
  clu: JSON.stringify(map.getSource('kl-clu').serialize().data.features.map(f => f.geometry.coordinates)),
  lights: LIGHTS_FC.features.map(f => [f.geometry.coordinates[0], f.geometry.coordinates[1], f.properties.n]),
  countries: document.getElementById('countries').innerHTML, cities: document.getElementById('cities').innerHTML,
  status: document.getElementById('status').textContent, meta: JSON.stringify(META)})"""
STABLE = r"""async (sel) => { let prev = null; for (let k = 0; k < 40; k++){ const el = document.querySelector(sel); const h = el ? el.innerHTML : '';
  if (h && h === prev) return h; prev = h; await new Promise(r => setTimeout(r, 400)); } return prev; }"""

async def main():
    fails = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME_BIN', '/usr/bin/google-chrome'), headless=True, args=ARGS)
        async def ctxpage(sw=False, mobile=True):
            ctx = await b.new_context(viewport={'width': 390, 'height': 844} if mobile else {'width': 1280, 'height': 800}, is_mobile=mobile, has_touch=mobile,
                                      device_scale_factor=2, service_workers='allow' if sw else 'block', locale='es-ES')
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            # contador: abortado en la página (con service worker, un route de contexto también intercepta al SW y no lo deja instalarse);
            # además counter.js no cuenta en 127.0.0.1 y run-all bloquea los hosts
            await pg.route(lambda u: 'kl-contador' in u or 'workers.dev' in u, lambda r: r.abort())
            return ctx, pg, errs
        # ---------- carga completa (referencia)
        cF, F, eF = await ctxpage()
        await F.goto(BASE + 'index.html?tiles=0&intro=0&lang=es', wait_until='load')
        await F.wait_for_function("typeof DATA!=='undefined' && DATA.length>60000 && window.KLAlign && KLAlign.ready && AGG.length>=4 && map.getSource('kl-clu')", timeout=300000)
        await F.evaluate("sidecarsStart()"); await F.wait_for_function("SIDECARS_READY", timeout=60000)
        iF = await F.evaluate(INIT)
        ids = await F.evaluate(r"""() => {
          const pick = f => { const s = VISIBLE.find(f); return s ? s.id : null; };
          const pri = VISIBLE.find(s => s._also && s._also.length && !s._added);
          return {merged: pri.id, alias: pri._also[0].id, added: pick(s => s._added && !s._aliasOf && /berlin/i.test(String(s.id)+(s.src||''))) || pick(s => s._added && !s._aliasOf),
                  photo: pick(s => s._imgAdded), conflict: pick(s => DATE_CONFLICTS[s.id]), disc: pick(s => s.disc && s.disc.alt), nl: pick(s => s.cc === 'NL'),
                  single: (VISIBLE.find(s => s.cc === 'IE') || VISIBLE[0]).id, start: 'Q44430510'}; }""")
        single_pos = await F.evaluate("id => { const s = byId.get(id); return [s.lo, s.la]; }", ids['single'])
        # ---------- carga rápida
        cT, T, eT = await ctxpage()
        await T.goto(BASE + 'index.html?intro=0&lang=es', wait_until='load')
        await T.wait_for_function("window.KL_OV && TILEMODE && KL_OV.ptsReady && AGG.length>=4 && map.getSource('kl-clu')", timeout=120000)
        iT = await T.evaluate(INIT)
        for k in ('agg', 'pts', 'clu', 'countries', 'cities', 'status', 'meta'):
            if iF[k] != iT[k]: fails.append(f'vista inicial distinta: {k}')
        if len(iF['lights']) != len(iT['lights']) or any(abs(a[0]-c[0]) > 1.5e-7 or abs(a[1]-c[1]) > 1.5e-7 or a[2] != c[2] for a, c in zip(iF['lights'], iT['lights'])):
            fails.append('luces de casa distintas (más de 1 cm)')
        print('1 vista inicial:', 'igual' if not fails else fails)
        # ---------- búsqueda
        nq = 0
        for q, city in QUERIES:
            res = []
            for pg in (F, T):
                await pg.evaluate("([q, c]) => { closeDetail(false); $('#q').value = q; $('#city').value = c; search(); }", [q, city])
                await pg.wait_for_timeout(300)
                html = await pg.evaluate(STABLE, '#results'); st = await pg.evaluate("$('#status').textContent")
                res.append((html, st))
            nq += 1
            if res[0] != res[1]: fails.append(f'búsqueda distinta: {q!r} {city!r} ({res[0][1]!r} vs {res[1][1]!r})')
        await T.evaluate("() => { $('#q').value = ''; $('#city').value = ''; search(); }")
        print(f'2 búsqueda: {nq} búsquedas comparadas; carga completa bajada en modo rápido: {await T.evaluate("!TILEMODE")}')
        if await T.evaluate("!TILEMODE"): fails.append('la búsqueda pasó a la carga completa')
        await cT.close()
        # ---------- fichas
        cT, T, eT2 = await ctxpage(); eT += eT2
        await T.goto(BASE + 'index.html?intro=0&lang=es#s=' + ids['start'], wait_until='load')
        order = ['start', 'merged', 'alias', 'added', 'photo', 'conflict', 'disc', 'nl']
        for k in order:
            sid = ids[k]
            if not sid: fails.append(f'sin ejemplo para {k}'); continue
            h = []
            for pg in (F, T):
                if not (pg is T and k == 'start'): await pg.evaluate("id => { closeDetail(false); openStone(id); }", sid)
                want = await pg.evaluate("id => { const s = byId.get(id); return s && s._aliasOf ? s._aliasOf : id; }", sid) if pg is F else None
                await pg.wait_for_function("id => selected && !document.querySelector('#detail').hidden && (selected === id || (byId.get(id) && byId.get(id)._aliasOf === selected))", arg=sid, timeout=60000)
                # v52: se compara la ficha COMPLETA (historia, fechas de la inscripción y pie de foto ya pintados: #detail[data-ready="1"]);
                # antes se podía comparar a medio pintar («…») si la red o la CPU iban lentas. Si nunca se completa, es un fallo.
                try: await pg.wait_for_function("() => document.querySelector('#detail').dataset.ready === '1'", timeout=60000)
                except Exception: fails.append(f'ficha incompleta (sin data-ready) en {"carga rápida" if pg is T else "carga completa"}: {k} {sid}')
                await pg.wait_for_timeout(600)
                h.append(await pg.evaluate(STABLE, '#detail'))
            if h[0] != h[1]: fails.append(f'ficha distinta: {k} {sid}')
        print('3 fichas comparadas:', len(order), 'modo rápido:', await T.evaluate("TILEMODE"), 'placas cargadas:', await T.evaluate("DATA.length"))
        await T.evaluate("closeDetail(true)")
        await cF.close()   # la carga completa ya no hace falta; dos mapas WebGL por software a la vez se estorban
        await T.evaluate("([lo, la]) => openAt(lo, la)", single_pos)
        try: await T.wait_for_function("id => selected === id", arg=ids['single'], timeout=60000)
        except Exception: fails.append('openAt: tocar una placa suelta del resumen no abrió su ficha')
        # columnas una a una
        await T.evaluate("closeDetail(true)")
        # a la calle de la primera ficha (#s=…): ahí hay placas seguro
        await T.evaluate("id => { const s = byId.get(id); map.jumpTo({center:[s._dlo, s._dla], zoom:17.6, pitch:50}); }", ids['start'])
        # queryRenderedFeatures no es fiable con columnas extruidas en WebGL por software: se cuentan los píxeles dorados
        # de la captura con las capas de columnas visibles y ocultas (la diferencia son las columnas)
        try:
            await T.wait_for_function("""() => { const L = map.getStyle().layers.map(l => l.id).filter(id => id.startsWith('stones'));
              const src = L.length && map.getSource(map.getLayer('stones').source);
              return src && src.serialize().data.features.length > 0 && !map.isMoving() && map.areTilesLoaded(); }""", timeout=60000)
            await T.wait_for_timeout(4000)   # columnas que suben
            vis = await T.evaluate("() => map.getStyle().layers.filter(l => l.id.startsWith('stones')).map(l => l.id)")
            on = gold(await T.screenshot())
            await T.evaluate("L => { L.forEach(id => map.setLayoutProperty(id, 'visibility', 'none')); map.triggerRepaint(); }", vis)
            await T.wait_for_timeout(1500)
            off = gold(await T.screenshot())
            await T.evaluate("L => { L.forEach(id => map.setLayoutProperty(id, 'visibility', 'visible')); map.triggerRepaint(); }", vis)
            print(f'   píxeles dorados con columnas {on}, sin columnas {off}')
            if on - off < 300: raise RuntimeError('pocas')
        except Exception as ex: fails.append('zoom de calle: no se ven columnas ' + str(ex)[:80] + ' ' + json.dumps(await T.evaluate("({sel: selected, z: map.getZoom(), vis: VISIBLE.length, feats: map.getSource(map.getLayer('stones').source).serialize().data.features.length})")))
        print('4 tras openAt y zoom de calle:', [f for f in fails if 'openAt' in f or 'zoom de calle' in f] or 'ok')
        await cT.close()
        if eF or eT: fails.append(f'errores de página: {(eF + eT)[:3]}')
        # ---------- sin conexión
        cS, S, eS = await ctxpage(sw=True)
        await S.goto(BASE + 'index.html?intro=0&lang=es', wait_until='load')
        await S.wait_for_function("navigator.serviceWorker.controller && window.KL_OV && KL_OV.ptsReady", timeout=120000)
        await S.evaluate("document.getElementById('aboutLink').click()")
        await S.wait_for_function("!document.getElementById('offSave').hidden", timeout=10000)
        await S.evaluate("document.getElementById('offSave').click()")
        await S.wait_for_function("document.getElementById('offStatus').textContent === T('offDone')", timeout=300000)
        await S.evaluate("document.getElementById('about').close()")
        await cS.set_offline(True)
        await S.reload(wait_until='load')
        # sin red el mapa base (OpenFreeMap) no carga, igual que en v37: se comprueban los datos (resumen, teselas, búsqueda, fichas)
        await S.wait_for_function("window.KL_OV && KL_OV.ptsReady", timeout=120000)
        await S.evaluate("void map.jumpTo({center:[11.5755, 48.1374], zoom:15, pitch:0})")   # München: nunca visitado en este contexto
        ok_tiles = True
        try: await S.wait_for_function("KLAlign.ready && VISIBLE.some(s => Math.abs(s.lo - 11.5755) < 0.02 && Math.abs(s.la - 48.1374) < 0.02)", timeout=60000)
        except Exception: ok_tiles = False; fails.append('sin conexión (guardado): no cargan las teselas desde la caché')
        await S.evaluate("() => { $('#q').value = 'Cohen'; search(); }")
        try: await S.wait_for_function("document.querySelectorAll('#results button[data-id]').length > 0", timeout=60000)
        except Exception: fails.append('sin conexión (guardado): la búsqueda no funciona')
        await S.evaluate("id => { closeDetail(false); openStone(id); }", ids['nl'])
        try: await S.wait_for_function("id => selected === id || (byId.get(id) && byId.get(id)._aliasOf === selected)", arg=ids['nl'], timeout=60000)
        except Exception: fails.append('sin conexión (guardado): una ficha lejana no abre')
        print('5a sin conexión con el mapa guardado:', 'ok' if ok_tiles else 'FALLA')
        await cS.close()
        cU, U, eU = await ctxpage(sw=True)
        await U.goto(BASE + 'index.html?intro=0&lang=es', wait_until='load')
        await U.wait_for_function("navigator.serviceWorker.controller && window.KL_OV && KL_OV.ptsReady", timeout=120000)
        await cU.set_offline(True)
        await U.evaluate("void map.jumpTo({center:[11.5755, 48.1374], zoom:15, pitch:0})")
        try: await U.wait_for_function("document.getElementById('status').textContent === T('offlineArea')", timeout=60000)
        except Exception: fails.append('sin conexión (sin guardar): no avisa de la zona no guardada')
        # auditoría C: con la hoja recogida el aviso sigue visible (tostada encima de la hoja, mismo texto y aria-live)
        await U.evaluate("KLUI.setSheet('collapsed')")
        await U.wait_for_timeout(400)   # la hoja tarda 0,22 s en recogerse
        try:
            vis = await U.evaluate("""() => {
              const t = document.getElementById('offToast'), st = document.getElementById('status');
              const r = t && t.getBoundingClientRect();
              const sheet = document.getElementById('side').getBoundingClientRect();
              return {txt: t && t.textContent, hidden: !t || t.hidden, live: t && t.getAttribute('aria-live'),
                      same: t && st && t.textContent === st.textContent && t.textContent === T('offlineArea'),
                      above: r && r.height > 0 && r.bottom <= sheet.top + 1 && r.top >= 0,
                      w: r && Math.round(r.width), h: r && Math.round(r.height)};
            }""")
            if not vis.get('same') or vis.get('hidden') or vis.get('live') != 'polite' or not vis.get('above'):
                fails.append('sin conexión (sin guardar): el aviso no se ve con la hoja recogida ' + json.dumps(vis))
        except Exception as ex:
            fails.append('sin conexión (sin guardar): el aviso no se ve con la hoja recogida ' + str(ex)[:80])
        print('5b sin conexión sin guardar: aviso', await U.evaluate("document.getElementById('status').textContent"))
        await cU.close(); await b.close()
        if eS or eU: fails.append(f'errores de página (sin conexión): {(eS + eU)[:3]}')
    if fails:
        print('FALLA v38 tiles UI:\n  ' + '\n  '.join(fails)); sys.exit(1)
    print('OK v38 tiles UI: vista inicial, 14 búsquedas y 8 fichas idénticas a la carga completa; columnas en zoom de calle; sin conexión con y sin mapa guardado')
asyncio.run(main())
