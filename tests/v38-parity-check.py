#!/usr/bin/env python3
"""v38: paridad de TODA la base entre la carga rápida (teselas) y la carga completa de v37 (?tiles=0).
Para cada una de las teselas, sola (sin sus vecinas), se rehace el diseño en el cliente y se compara cada placa de su núcleo con la
misma placa de la carga completa: todos los campos (datos, posición de dibujo _dla/_dlo, rumbo _ang, fusión de duplicados _aliasOf/_also/_ids,
foto añadida…), sin tolerancia. Solo se excluyen _t/_c (tokens de búsqueda, que la carga rápida calcula en data/v38/search.json) y _gi
(número de grupo dentro de la lista cargada). Uso: v38-parity-check.py BASE_URL"""
import asyncio, sys, os, json, collections
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/') + '/'
SER = r"""s => { const o = {}; for (const k of Object.keys(s).sort()){ if (k === '_t' || k === '_c' || k === '_gi') continue;
  let v = s[k]; if (k === '_also') v = v.map(x => x.id); o[k] = v; } return JSON.stringify(o); }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME_BIN', '/usr/bin/google-chrome'), headless=True,
                                    args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
        async def page(url):
            ctx = await b.new_context(viewport={'width': 800, 'height': 600}, service_workers='block', locale='es-ES')
            await ctx.route(lambda u: 'kl-contador' in u or 'workers.dev' in u, lambda r: r.abort())
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(url, wait_until='load'); return ctx, pg, errs
        ctx, pg, errsF = await page(BASE + 'index.html?tiles=0&intro=0&lang=es')
        await pg.wait_for_function("typeof DATA!=='undefined' && DATA.length>60000 && window.KLAlign && KLAlign.ready", timeout=300000)
        await pg.evaluate("sidecarsStart()"); await pg.wait_for_function("SIDECARS_READY", timeout=60000)
        full = await pg.evaluate("(() => { const ser = " + SER + "; const o = {}; for (const s of DATA) o[s.id] = ser(s); return o; })()")
        await ctx.close()
        ctx, pg, errsT = await page(BASE + 'index.html?intro=0&lang=es')
        await pg.wait_for_function("window.KL_OV && TILEMODE", timeout=120000)
        await pg.evaluate("sidecarsStart()"); await pg.wait_for_function("SIDECARS_READY", timeout=60000)
        ntiles = await pg.evaluate("OV.tiles.length")
        JS = """async (idxs) => { const ser = """ + SER + """; const out = {};
          for (const i of idxs){
            const j = await v38Json('data/v38/tiles/t' + String(i).padStart(4, '0') + '.json');
            RAW.clear(); ALIGN_E.clear(); ingestTiles([j]);
            const t = OV.tiles[i];
            for (const s of DATA){ const la = s.sla != null ? s.la : s.la, lo = s.lo;
              if (lo >= t[0] && lo < t[2] && la >= t[1] && la < t[3]){ if (s.id in out) out['__dup__' + s.id] = 1; out[s.id] = [i, ser(s)]; } }
          } return out; }"""
        tiled = {}
        for k in range(0, ntiles, 40):
            part = await pg.evaluate(JS, list(range(k, min(ntiles, k + 40))))
            dup = [x for x in part if x.startswith('__dup__') or x in tiled]
            assert not dup, f'placas en dos núcleos: {dup[:5]}'
            tiled.update(part)
        # además: 60 «pantallas» (varias teselas juntas, como al moverse por el mapa), elegidas con semilla fija
        JS2 = """async (n) => { const ser = """ + SER + """; let seed = 38, bad = [], checked = 0;
          const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
          const pts = KL_OV.ptsReady ? POINTS_FC.features : [];
          for (let k = 0; k < n; k++){
            const c = pts[Math.floor(rnd() * pts.length)].geometry.coordinates, w = 0.02 + rnd() * 0.12, h = w * 0.6;
            const idxs = []; OV.tiles.forEach((t, i) => { if (t[2] >= c[0] - w && t[0] <= c[0] + w && t[3] >= c[1] - h && t[1] <= c[1] + h) idxs.push(i); });
            RAW.clear(); ALIGN_E.clear();
            const js = await Promise.all(idxs.map(i => v38Json('data/v38/tiles/t' + String(i).padStart(4, '0') + '.json')));
            ingestTiles(js);
            for (const s of DATA){ const t = idxs.find(i => { const q = OV.tiles[i]; return s.lo >= q[0] && s.lo < q[2] && s.la >= q[1] && s.la < q[3]; });
              if (t === undefined) continue; checked++; bad.push([s.id, ser(s)]); }
          } return {checked, rows: bad}; }"""
        await pg.wait_for_function("KL_OV.ptsReady", timeout=60000)
        r2 = await pg.evaluate(JS2, 60)
        await ctx.close(); await b.close()
    diff2 = sorted({i for i, v in r2['rows'] if full.get(i) != v})
    print(f'v38 paridad en 60 pantallas de varias teselas: {r2["checked"]} placas comprobadas, distintas {len(diff2)}')
    missing = [i for i in full if i not in tiled]; extra = [i for i in tiled if i not in full]
    diff = [i for i in full if i in tiled and tiled[i][1] != full[i]]
    fields = collections.Counter()
    for i in diff[:2000]:
        a, c = json.loads(full[i]), json.loads(tiled[i][1])
        for k in set(a) | set(c):
            if a.get(k) != c.get(k): fields[k] += 1
    print(f'v38 paridad: {len(full)} placas en la carga completa, {len(tiled)} en los núcleos de {ntiles} teselas (cada una sola); '
          f'faltan {len(missing)}, sobran {len(extra)}, distintas {len(diff)}')
    if diff: print('  campos distintos:', dict(fields.most_common(12)), ' ejemplos:', [(i, tiled[i][0]) for i in diff[:8]])
    errs = errsF + errsT
    if missing or extra or diff or diff2 or errs:
        print('FALLA v38 paridad', missing[:5], extra[:5], errs[:3]); sys.exit(1)
    print('OK v38 paridad: las 101.305 placas idénticas campo a campo (posición de dibujo, rumbo, fusiones, fotos) con cada tesela sola')
asyncio.run(main())
