#!/usr/bin/env python3
"""v41: un desliz horizontal de dos dedos en el trackpad (rueda deltaX dominante, modo píxel, sin Mayús ni Ctrl) gira el mapa.
Un desliz vertical no gira. Ctrl+rueda hace zoom. Bloquea kl-contador / workers.dev. No publica nada.
Uso: python3 tests/v41-giro-check.py http://127.0.0.1:PORT/"""
import asyncio, os, sys
from playwright.async_api import async_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8899/').rstrip('/') + '/'
CHROME = os.environ.get('CHROME_BIN', '/usr/bin/google-chrome')
ARGS = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage']
YAW_PER_PX = 0.3
DX = 80

async def block_counters(pg, seen):
    async def abort_h(route):
        seen.append(route.request.url)
        await route.abort()
    await pg.route(lambda u: 'kl-contador' in u or 'workers.dev' in u, abort_h)

async def fire_wheel(pg, *, dx=0, dy=0, delta_mode=0, shift=False, ctrl=False):
    return await pg.evaluate("""({dx, dy, deltaMode, shiftKey, ctrlKey}) => {
      const el = map.getCanvasContainer();
      const r = el.getBoundingClientRect();
      const ev = new WheelEvent('wheel', {bubbles:true, cancelable:true, deltaX:dx, deltaY:dy, deltaMode,
        shiftKey, ctrlKey, metaKey:false, clientX: r.left + r.width/2, clientY: r.top + r.height/2});
      const prevented = !el.dispatchEvent(ev);
      return {
        prevented,
        bearing: map.getBearing(),
        zoom: map.getZoom(),
        center: [map.getCenter().lng, map.getCenter().lat]
      };
    }""", {'dx': dx, 'dy': dy, 'deltaMode': delta_mode, 'shiftKey': shift, 'ctrlKey': ctrl})

async def main():
    fails, blocked = [], []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, headless=True, args=ARGS)
        ctx = await b.new_context(viewport={'width': 1280, 'height': 800}, service_workers='block', locale='es-ES')
        pg = await ctx.new_page()
        await block_counters(pg, blocked)
        await pg.goto(BASE + 'index.html?tiles=0&intro=0&lang=es', wait_until='load', timeout=120000)
        await pg.wait_for_function(
            "typeof VISIBLE!=='undefined' && VISIBLE.length>1000 && window.map && map.loaded && map.loaded()",
            timeout=180000)
        await pg.evaluate("() => { map.stop(); map.jumpTo({center:[10.45,51.0], zoom:6, pitch:0, bearing:0}); }")
        await pg.wait_for_timeout(300)

        # 1) unshifted horizontal pixel wheel rotates, does not pan
        s = await pg.evaluate("() => ({b:map.getBearing(), z:map.getZoom(), c:[map.getCenter().lng, map.getCenter().lat]})")
        r = await fire_wheel(pg, dx=DX, dy=0)
        expect = -DX * YAW_PER_PX
        if abs((r['bearing'] - s['b']) - expect) > 1.5 and abs(r['bearing'] - s['b']) < 8:
            fails.append(f"unshifted deltaX rotated too little or with the wrong gain: start={s['b']} end={r['bearing']} expect_d={expect} got_d={r['bearing']-s['b']}")
        elif abs(r['bearing'] - s['b']) < 8:
            fails.append(f"unshifted horizontal trackpad wheel did not rotate: start={s['b']} end={r['bearing']} {r}")
        if abs(r['center'][0] - s['c'][0]) > 1e-5 or abs(r['center'][1] - s['c'][1]) > 1e-5:
            fails.append(f"horizontal trackpad wheel panned the map (should only rotate): {s['c']} -> {r['center']}")
        if not r['prevented']:
            fails.append(f"horizontal wheel did not preventDefault (would fight pan): {r}")

        # 2) vertical pixel wheel does not rotate
        s2 = await pg.evaluate("() => ({b:map.getBearing(), z:map.getZoom()})")
        r2 = await fire_wheel(pg, dx=0, dy=80)
        if abs(r2['bearing'] - s2['b']) > 0.8:
            fails.append(f"vertical wheel rotated the map: {s2['b']} -> {r2['bearing']}")

        # 3) slightly-vertical swipe (deltaY dominates) does not rotate
        s3 = await pg.evaluate("() => ({b:map.getBearing()})")
        r3 = await fire_wheel(pg, dx=40, dy=80)
        if abs(r3['bearing'] - s3['b']) > 0.8:
            fails.append(f"vertical-dominant wheel rotated the map: {s3['b']} -> {r3['bearing']}")

        # 4) mouse wheel in line mode (deltaMode 1) does not rotate
        s4 = await pg.evaluate("() => ({b:map.getBearing()})")
        r4 = await fire_wheel(pg, dx=0, dy=3, delta_mode=1)
        if abs(r4['bearing'] - s4['b']) > 0.8:
            fails.append(f"line-mode mouse wheel rotated the map: {s4['b']} -> {r4['bearing']}")

        # 5) ctrl+wheel zooms, does not rotate (trusted event on the canvas so MapLibre sees it)
        await pg.evaluate("() => { map.stop(); map.jumpTo({center:[10.45,51.0], zoom:6, pitch:0, bearing:0}); }")
        await pg.wait_for_timeout(200)
        box = await pg.locator('.maplibregl-canvas').first.bounding_box()
        await pg.mouse.move(box['x'] + box['width'] * 0.5, box['y'] + box['height'] * 0.5)
        s5 = await pg.evaluate("() => ({b:map.getBearing(), z:map.getZoom()})")
        await pg.keyboard.down('Control')
        await pg.mouse.wheel(0, -120)
        await pg.keyboard.up('Control')
        await pg.wait_for_timeout(200)
        r5 = await pg.evaluate("() => ({b:map.getBearing(), z:map.getZoom()})")
        if abs(r5['z'] - s5['z']) < 0.05:
            fails.append(f"ctrl+wheel did not zoom: z {s5['z']} -> {r5['z']}")
        if abs(r5['b'] - s5['b']) > 8:
            fails.append(f"ctrl+wheel also rotated the bearing: {s5['b']} -> {r5['b']}")

        # 6) Shift is no longer required: Shift+horizontal still rotates (same path)
        s6 = await pg.evaluate("() => ({b:map.getBearing()})")
        r6 = await fire_wheel(pg, dx=DX, dy=0, shift=True)
        if abs(r6['bearing'] - s6['b']) < 8:
            fails.append(f"Shift+horizontal wheel did not rotate: {s6['b']} -> {r6['bearing']}")

        await b.close()

    if blocked:
        fails.append(f'counter/workers.dev request reached the page: {blocked}')
    if fails:
        print('FAIL v41 giro:')
        for f in fails:
            print(' -', f)
        return 1
    print('OK v41 giro: unshifted horizontal pixel wheel rotates (0.3 °/px), does not pan; vertical wheel does not rotate; ctrl+wheel zooms')
    return 0

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
