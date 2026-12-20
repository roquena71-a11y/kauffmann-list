#!/usr/bin/env python3
"""v23: sheet collapse/expand (tap, touch drag, keyboard), compact compass control (WCAG 2.2 AA),
closer initial Europe view, deferred 3D columns, and throttled mobile load-time budget.
Usage: python3 tests/v23-ux-and-perf-check.py [BASE_URL]
"""
from __future__ import annotations

import asyncio
import gzip
import http.server
import json
import mimetypes
import os
import socketserver
import sys
import threading
import time
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
AXE = open('/workspace/tools-ai/node_modules/axe-core/axe.min.js').read()
TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
BLOCK_HOSTS = ('kl-contador', 'workers.dev')


def start_gzip_server(directory: Path):
    cache = {}

    class GzipHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            rel = self.path.split('?')[0].lstrip('/') or 'index.html'
            p = (directory / rel).resolve()
            if p.is_dir():
                p = p / 'index.html'
            if not p.exists() or not p.is_file():
                self.send_error(404)
                return
            want_gz = 'gzip' in self.headers.get('Accept-Encoding', '') and p.suffix in (
                '.html', '.js', '.css', '.json', '.txt', '.xml', '.jsonld', '.svg',
            )
            key = (str(p), want_gz)
            if key not in cache:
                raw = p.read_bytes()
                body = gzip.compress(raw, compresslevel=6) if want_gz else raw
                ctype = mimetypes.guess_type(str(p))[0] or 'application/octet-stream'
                cache[key] = (ctype, body, body is not raw)
            ctype, body, is_gz = cache[key]
            self.send_response(200)
            self.send_header('Content-Type', ctype)
            if is_gz:
                self.send_header('Content-Encoding', 'gzip')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', 0), GzipHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


async def run_axe(pg):
    await pg.add_script_tag(content=AXE)
    return await pg.evaluate(
        '(t) => axe.run(document, {runOnly: {type: "tag", values: t}})'
        '.then(r => r.violations.map(v => [v.id, v.nodes.length, v.nodes[0].target]))',
        TAGS,
    )


async def block_counters(pg, seen_blocked):
    async def abort_h(route):
        seen_blocked.append(route.request.url)
        await route.abort()

    await pg.route('**/*kl-contador*', abort_h)
    await pg.route('**/*.workers.dev/**', abort_h)


# v38: por defecto la carga rápida (data/v38/lite.json + points.json + teselas); «listo» = resumen y puntos cargados.
# En la carga completa (?tiles=0) sigue siendo VISIBLE con las 74.979 placas. El presupuesto (11.500 ms) no cambia.
async def check_ux(base_url: str):
    chrome = os.environ.get('CHROME_BIN', '/usr/bin/google-chrome')
    async with async_playwright() as p:
        b = await p.chromium.launch(
            executable_path=chrome if Path(chrome).exists() else None,
            headless=True,
            args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'],
        )

        # 1) Mobile 412x915: initial view, sheet tap/drag/keyboard collapse, compass, axe
        ctx = await b.new_context(
            viewport={'width': 412, 'height': 915},
            is_mobile=True,
            has_touch=True,
            device_scale_factor=2,
            service_workers='block',
            locale='es-ES',
        )
        pg = await ctx.new_page()
        errs, blocked = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await block_counters(pg, blocked)
        await pg.goto(base_url + 'index.html?intro=0&lang=es', wait_until='domcontentloaded', timeout=120000)
        await pg.wait_for_function(
            "((window.KL_OV && KL_OV.ptsReady) || (typeof VISIBLE !== 'undefined' && VISIBLE.length > 74000)) && window.map && map.getSource('pts') && map.getSource('kl-clu')",
            timeout=120000,
        )
        await pg.wait_for_timeout(1000)

        init = await pg.evaluate("""() => {
            const b = map.getBounds();
            return {
                center: [map.getCenter().lng, map.getCenter().lat],
                zoom: map.getZoom(),
                bearing: Math.round(map.getBearing()),
                south: b.getSouth(),
                north: b.getNorth(),
                visNorth: map.unproject([206, 65]).lat,
                visSouth: map.unproject([206, side.getBoundingClientRect().top - 10]).lat,
                hasDE: b.contains([13.4, 52.5]) && b.contains([9.99, 53.55]),
                hasIE: b.contains([-6.283, 53.333]),
                sheet: side.dataset.sheet,
                sheetH: Math.round(side.getBoundingClientRect().height),
                rotHidden: document.getElementById('rotBtns').hidden,
                colDeferred: !map.getLayer('stones'),
            };
        }""")
        assert init['zoom'] >= 3.3, f"initial zoom too far out: {init}"
        assert init['bearing'] == 0, f"initial bearing should be 0: {init}"
        assert init['visSouth'] > 28 and init['visNorth'] < 70, f"initial visible bounds too global: {init}"
        assert init['hasDE'] and init['hasIE'], f"initial bounds missing core markers: {init}"
        assert init['sheet'] == 'peek' and init['sheetH'] > 120, f"bad initial sheet: {init}"
        assert init['rotHidden'] is True, "compass should be hidden when north-up"
        assert init['colDeferred'] is True, "3D stones layer should be deferred at overview zoom"

        # Tap handle -> collapse (la hoja anima height .22s; con SwiftShader bajo carga los fotogramas llegan tarde)
        await pg.click('#sheetHandle')
        await pg.wait_for_timeout(300)
        await pg.wait_for_function("side.getAnimations().length === 0", timeout=2000)
        col = await pg.evaluate("""() => {
            const a = document.querySelector('.maplibregl-ctrl-attrib').getBoundingClientRect();
            const s = side.getBoundingClientRect();
            const lbl = document.querySelector('#sheetHandle .sheet-lbl');
            return {
                sheet: side.dataset.sheet,
                h: Math.round(s.height),
                lbl: lbl ? lbl.textContent.trim() : '',
                lblVis: lbl ? getComputedStyle(lbl).display !== 'none' : false,
                exp: sheetHandle.getAttribute('aria-expanded'),
                searchVis: getComputedStyle(side.querySelector('.search')).display !== 'none',
                attrAbove: a.bottom <= s.top + 1,
            };
        }""")
        assert col['sheet'] == 'collapsed' and col['h'] <= 52, f"collapse failed: {col}"
        assert col['lblVis'] and col['lbl'] == 'Buscar · Países', f"collapsed label wrong: {col}"
        assert col['exp'] == 'false' and not col['searchVis'] and col['attrAbove'], f"collapsed state bad: {col}"
        ax_col = await run_axe(pg)
        assert not ax_col, f"axe collapsed violations: {ax_col}"

        # Tapping empty map must NOT pop collapsed sheet open
        await pg.mouse.click(120, 220)
        await pg.wait_for_timeout(250)
        assert await pg.evaluate('side.dataset.sheet') == 'collapsed', "map tap re-opened collapsed sheet"

        # Tap handle -> expand back to peek
        await pg.click('#sheetHandle')
        await pg.wait_for_timeout(300)
        assert await pg.evaluate('side.dataset.sheet') == 'peek', "tap expand failed"

        # Touch drag down -> collapsed
        cdp = await ctx.new_cdp_session(pg)
        hb = await pg.locator('#sheetHandle').bounding_box()
        x, y = hb['x'] + hb['width'] / 2, hb['y'] + hb['height'] / 2
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        for i in range(1, 8):
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y + i * 24}]})
            await pg.wait_for_timeout(20)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        await pg.wait_for_timeout(300)
        assert await pg.evaluate('side.dataset.sheet') == 'collapsed', "touch drag down did not collapse"

        # Touch drag up -> peek, then keyboard ArrowUp -> half, Escape -> collapsed
        hb = await pg.locator('#sheetHandle').bounding_box()
        x, y = hb['x'] + hb['width'] / 2, hb['y'] + hb['height'] / 2
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        for i in range(1, 7):
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y - i * 24}]})
            await pg.wait_for_timeout(20)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        await pg.wait_for_timeout(300)
        assert await pg.evaluate('side.dataset.sheet') == 'peek', "touch drag up did not restore peek"

        await pg.focus('#sheetHandle')
        await pg.keyboard.press('ArrowUp')
        await pg.wait_for_timeout(250)
        assert await pg.evaluate('side.dataset.sheet') == 'half', "ArrowUp did not open half"
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(250)
        assert await pg.evaluate('side.dataset.sheet') == 'collapsed', "Escape did not collapse"

        # Language switch updates collapsed label
        await pg.click('#menuBtn')
        await pg.click('#topMenu .lang button[data-lang=de]')
        await pg.wait_for_timeout(200)
        assert await pg.evaluate("document.querySelector('#sheetHandle .sheet-lbl').textContent.trim()") == 'Suche · Länder'
        await pg.click('#topMenu .lang button[data-lang=en]')
        await pg.wait_for_timeout(200)
        assert await pg.evaluate("document.querySelector('#sheetHandle .sheet-lbl').textContent.trim()") == 'Search · Countries'
        await pg.click('#topMenu .lang button[data-lang=es]')
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(200)

        # Rotate map -> compact single square compass appears, WCAG 2.2 AA + target size >= 24px, tap resets to 0
        await pg.evaluate('void map.jumpTo({bearing: 35})')
        await pg.wait_for_timeout(300)
        rot = await pg.evaluate("""() => {
            const rb = document.getElementById('rotBtns');
            const btns = rb.querySelectorAll('button');
            const r = btns[0].getBoundingClientRect();
            const a = document.querySelector('.maplibregl-ctrl-attrib').getBoundingClientRect();
            const s = side.getBoundingClientRect();
            const ov = (x, y) => !(x.right <= y.left || x.left >= y.right || x.bottom <= y.top || x.top >= y.bottom);
            return {
                hidden: rb.hidden,
                count: btns.length,
                w: Math.round(r.width),
                h: Math.round(r.height),
                aria: btns[0].getAttribute('aria-label'),
                ovAttr: ov(r, a),
                ovSide: ov(r, s),
            };
        }""")
        assert not rot['hidden'] and rot['count'] == 1, f"compass should be 1 button when rotated: {rot}"
        assert rot['w'] >= 24 and rot['h'] >= 24 and rot['w'] <= 44, f"compass target size invalid: {rot}"
        assert '35' in rot['aria'] and not rot['ovAttr'] and not rot['ovSide'], f"compass overlap/label: {rot}"
        ax_rot = await run_axe(pg)
        assert not ax_rot, f"axe rotated violations: {ax_rot}"

        await pg.click('#rotNorth')
        await pg.wait_for_timeout(850)
        # La brújula anima 500 ms (columns.js, easeTo duration 500). Con la caja cargada los fotogramas llegan tarde: se espera a que el
        # rumbo LLEGUE a 0 (hasta 8 s; si no llega, la prueba falla aquí mismo, sin tragarse el error).
        await pg.wait_for_function('Math.round(map.getBearing()) === 0', timeout=8000)
        assert await pg.evaluate('Math.round(map.getBearing())') == 0, "compass click did not reset north"
        assert await pg.evaluate("document.getElementById('rotBtns').hidden") is True, "compass did not hide at north"

        # Zooming in mounts deferred 3D columns seamlessly (and jumping/panning across cities loads viewport columns)
        await pg.evaluate('void map.jumpTo({center:[-6.283,53.333], zoom:16.5, pitch:0, bearing:0})')
        # v48 (auditoría): en modo teselas las columnas se montan tras pedir la tesela (moveend → 120 ms → fetch → ingest). La espera fija
        # de 500 ms era una carrera (medido con la caja a carga 10–15: v48 658–2531 ms, v47 734–2442 ms, mismo código de carga).
        # Se espera a la CONDICIÓN con el mismo presupuesto que la calle en check_load_budget (painted_ms ≤ 2500): si tarda más, falla.
        try:
            await pg.wait_for_function("!!map.getLayer('stones')", timeout=2500)
        except Exception:
            pass
        assert await pg.evaluate("!!map.getLayer('stones')") is True, "deferred 3D stones layer did not mount on zoom in (≤ 2500 ms)"
        await pg.evaluate('void map.jumpTo({center:[13.388,52.517], zoom:16.5, pitch:45, bearing:0})')
        await pg.wait_for_function("map.queryRenderedFeatures({layers:['stones']}).length > 0", timeout=15000)
        await pg.evaluate('void map.jumpTo({center:[13.425,52.525], zoom:16.5, pitch:45, bearing:0})')
        await pg.wait_for_function("map.queryRenderedFeatures({layers:['stones']}).length > 0", timeout=15000)

        assert not errs, f"page errors: {errs}"
        await ctx.close()

        # 1b) 2D offline check with real Service Worker (guards F1 regression)
        ctx2d = await b.new_context(viewport={'width': 412, 'height': 915}, is_mobile=True, has_touch=True, locale='es-ES')
        pg2d = await ctx2d.new_page()
        errs2d = []
        pg2d.on('pageerror', lambda e: errs2d.append(str(e)))
        await block_counters(pg2d, blocked)
        await pg2d.goto(base_url + '2d/index.html', wait_until='load', timeout=120000)
        # Register SW via root or check 2d/ registration? Register SW from / first so SW controls /2d/ too (as in normal navigation)
        await pg2d.goto(base_url + 'index.html?intro=0&lang=es', wait_until='domcontentloaded', timeout=120000)
        await pg2d.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.ready", timeout=30000)
        await pg2d.evaluate("navigator.serviceWorker.ready")
        await pg2d.wait_for_timeout(800)
        await ctx2d.set_offline(True)
        await pg2d.goto(base_url + '2d/index.html', wait_until='load', timeout=30000)
        ok2d = await pg2d.evaluate("!!document.querySelector('#map.leaflet-container') && typeof L !== 'undefined'")
        assert ok2d and not errs2d, f"2D offline SW failed: ok2d={ok2d} errs={errs2d}"
        await ctx2d.close()

        # 2) Initial view check on 360x780 mobile and 1366x800 desktop
        for name, vp, mob in (('360x780', {'width': 360, 'height': 780}, True), ('1366x800', {'width': 1366, 'height': 800}, False)):
            ctx = await b.new_context(viewport=vp, is_mobile=mob, has_touch=mob, service_workers='block', locale='es-ES')
            pg = await ctx.new_page()
            await block_counters(pg, blocked)
            await pg.goto(base_url + 'index.html?intro=0&lang=es', wait_until='domcontentloaded', timeout=120000)
            await pg.wait_for_function("((window.KL_OV && KL_OV.ptsReady) || (typeof VISIBLE !== 'undefined' && VISIBLE.length > 74000)) && window.map", timeout=120000)
            await pg.wait_for_timeout(800)
            v = await pg.evaluate("""() => {
                const b = map.getBounds();
                return {zoom: map.getZoom(), bearing: Math.round(map.getBearing()),
                        hasDE: b.contains([13.4, 52.5]) && b.contains([9.99, 53.55]),
                        hasIE: b.contains([-6.283, 53.333]),
                        south: b.getSouth(), north: b.getNorth()};
            }""")
            assert v['zoom'] >= (3.2 if mob else 4.2), f"{name} zoom too far out: {v}"
            assert v['bearing'] == 0 and v['hasDE'] and v['hasIE'], f"{name} bounds/bearing failed: {v}"
            await ctx.close()

        await b.close()
        print(f"OK v23 UX: 412x915/360x780/1366x800 initial view (z={init['zoom']:.2f}), sheet collapse (tap/drag/keys), compass (36x36, axe 0), deferred 3D")


async def check_load_budget():
    httpd, port = start_gzip_server(ROOT)
    chrome = os.environ.get('CHROME_BIN', '/usr/bin/google-chrome')
    try:
        t0 = time.perf_counter()
        async with async_playwright() as p:
            b = await p.chromium.launch(
                executable_path=chrome if Path(chrome).exists() else None,
                headless=True,
                args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'],
            )
            ctx = await b.new_context(
                viewport={'width': 412, 'height': 915},
                is_mobile=True,
                has_touch=True,
                device_scale_factor=2,
                service_workers='block',
                locale='es-ES',
            )
            pg = await ctx.new_page()
            errs, blocked = [], []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await block_counters(pg, blocked)

            cdp = await ctx.new_cdp_session(pg)
            await cdp.send('Network.enable')
            await cdp.send('Network.emulateNetworkConditions', {
                'offline': False,
                'latency': 50,
                'downloadThroughput': int(20 * 1024 * 1024 / 8),
                'uploadThroughput': int(20 * 1024 * 1024 / 16),
            })
            await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 2})

            await pg.goto(f'http://127.0.0.1:{port}/index.html?intro=0&lang=es', wait_until='domcontentloaded', timeout=120000)
            t_dcl = round((time.perf_counter() - t0) * 1000)
            await pg.wait_for_function("window.map && map.getSource('pts') && map.getSource('a0')", timeout=120000)
            t_pts = round((time.perf_counter() - t0) * 1000)
            await pg.wait_for_function("window.map && map.getSource('pts') && map.getSource('kl-clu')", timeout=120000)
            t_ov = round((time.perf_counter() - t0) * 1000)
            await pg.wait_for_function("((window.KL_OV && KL_OV.ptsReady) || (typeof VISIBLE !== 'undefined' && VISIBLE.length > 74000))", timeout=120000)
            t_vis = round((time.perf_counter() - t0) * 1000)
            # v38 (auditoría B): t_vis mide la luz dorada (ptsReady / VISIBLE con los puntos). Se afirma que se midió;
            # los topes de 8.500 ms (overview) y 11.500 ms (overlays) no cambian ni se aplican a t_vis.
            n_pts = await pg.evaluate("POINTS_FC && POINTS_FC.features ? POINTS_FC.features.length : 0")
            paints = await pg.evaluate("Object.fromEntries(performance.getEntriesByType('paint').map(x => [x.name, Math.round(x.startTime)]))")
            sz = await pg.evaluate("""() => new Promise(resolve => {
                const t0 = performance.now();
                let syncMs = 0;
                const check = () => {
                    const fs = map.getLayer('stones') ? map.queryRenderedFeatures({layers:['stones']}) : [];
                    if (fs.length > 0 || (performance.now() - t0) > 10000) {
                        resolve({sync_ms: syncMs, painted_ms: Math.round(performance.now() - t0), count: fs.length});
                    } else requestAnimationFrame(check);
                };
                requestAnimationFrame(() => {
                    const r0 = performance.now();
                    void map.jumpTo({center:[13.388, 52.517], zoom:16.5, pitch:45, bearing:0});
                    syncMs = Math.round(performance.now() - r0);
                    requestAnimationFrame(check);
                });
            })""")
            await b.close()

        fcp = paints.get('first-contentful-paint', 9999)
        assert not errs, f"load budget page errors: {errs}"
        assert fcp <= 1500, f"FCP {fcp}ms exceeded 1500ms budget"
        assert t_dcl <= 2500, f"DCL {t_dcl}ms exceeded 2500ms budget"
        assert t_pts <= 8500, f"overview pts {t_pts}ms exceeded 8500ms 4G-2xCPU budget"
        assert t_ov <= 11500, f"overlays {t_ov}ms exceeded 11500ms 4G-2xCPU budget (v22 baseline ~18800ms)"
        assert t_vis > 0 and n_pts > 70000, f"golden light (ptsReady) not measured: t_vis={t_vis}ms pts={n_pts}"
        assert sz['count'] > 0 and sz['sync_ms'] <= 250 and sz['painted_ms'] <= 2500, f"street zoom budget exceeded: {sz}"
        print(f"OK v23 load & zoom budget (412x915 gzip 4G 20Mbps 2xCPU): fcp={fcp}ms dcl={t_dcl}ms overview={t_pts}ms overlays={t_ov}ms vis={t_vis}ms street_zoom={sz['sync_ms']}ms/{sz['painted_ms']}ms")
    finally:
        httpd.shutdown()


async def main():
    if len(sys.argv) > 1:
        await check_ux(sys.argv[1].rstrip('/') + '/')
    else:
        httpd, port = start_gzip_server(ROOT)
        try:
            await check_ux(f'http://127.0.0.1:{port}/')
        finally:
            httpd.shutdown()
    await check_load_budget()


if __name__ == '__main__':
    asyncio.run(main())
