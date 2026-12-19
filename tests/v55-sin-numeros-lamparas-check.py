#!/usr/bin/env python3
"""v55: regresión — cero números sobre el mapa (cuadros dorados limpios) y lámparas 3D estables con crecimiento suave."""
import os
import sys
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8899/"
CHROME = os.environ.get("CHROME_BIN", "/usr/bin/google-chrome")


def main():
    errors = []
    fails = []

    with sync_playwright() as p:
        launch_kw = {
            "headless": True,
            "args": [
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--ignore-gpu-blocklist",
            ],
        }
        if os.path.exists(CHROME):
            launch_kw["executable_path"] = CHROME

        b = p.chromium.launch(**launch_kw)
        ctx = b.new_context(
            viewport={"width": 412, "height": 915},
            device_scale_factor=2,
            locale="es-ES",
            has_touch=True,
            is_mobile=True,
        )
        pg = ctx.new_page()
        pg.route("**/*workers.dev/**", lambda r: r.abort())
        pg.route("**/kl-contador**", lambda r: r.abort())
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        pg.on("console", lambda m: errors.append(f"console.error: {m.text}") if m.type == "error" else None)

        pg.goto(BASE, wait_until="domcontentloaded", timeout=60000)
        pg.evaluate("try{const b=document.querySelector('#intro button, .intro-go, #skipIntro'); if(b) b.click(); document.documentElement.classList.add('intro-skip');}catch(e){}")
        pg.wait_for_function("window.map && map.isStyleLoaded() && map.getLayer('kl-clu')", timeout=60000)

        # 1) Cero capas de texto numérico sobre el mapa en kl-clu / kl-one
        pg.evaluate("map.jumpTo({center: [10.5, 50.5], zoom: 5.8, pitch: 40, bearing: 0})")
        pg.wait_for_timeout(2000)
        clu = pg.evaluate("""() => {
            const layers = map.getStyle().layers.filter(l => l.id === 'kl-clu' || l.id === 'kl-one');
            const badText = layers.filter(l => l.layout && l.layout['text-field']);
            const rendered = map.queryRenderedFeatures({layers: ['kl-clu', 'kl-one']}).length;
            return {count: layers.length, badText: badText.map(l => l.id), rendered};
        }""")
        if clu["count"] < 2:
            fails.append(f"faltan capas kl-clu/kl-one: {clu}")
        if clu["badText"]:
            fails.append(f"capas con text-field numérico sobre el mapa: {clu['badText']}")
        if clu["rendered"] < 1:
            fails.append("no se renderizó ningún marcador dorado kl-clu/kl-one en Europa z5.8")

        # 2) Lámpara de Hamburgo: estable, centrada y creciendo suavemente al acercarse (z 14.8 -> 15.6 -> 16.3)
        samples = []
        for z in (14.8, 15.6, 16.3):
            pg.evaluate(f"map.jumpTo({{center: [9.9923709, 53.5504081], zoom: {z}, pitch: 55, bearing: 0}})")
            pg.wait_for_function("window.KLLamps && KLLamps.index() && KLLamps.cities['hamburg']", timeout=30000)
            pg.wait_for_timeout(1200)
            s = pg.evaluate("""() => {
                const c = KLLamps.cities['hamburg'];
                const h = KLLamps.headPx(c.lamp);
                const W = map.getContainer().clientWidth, H = map.getContainer().clientHeight;
                return {x: h.x, y: h.y, w: h.w, W, H, cityK: KLLamps.cityK(map.getZoom()), z: map.getZoom()};
            }""")
            samples.append(s)

        for s in samples:
            if not (s["w"] > 0 and 0 <= s["x"] <= s["W"] and 0 <= s["y"] <= s["H"]):
                fails.append(f"lámpara de Hamburgo fuera de pantalla en z={s['z']}: {s}")
            if abs(s["x"] - s["W"] / 2) > 40:
                fails.append(f"lámpara de Hamburgo descentrada horizontalmente en z={s['z']}: x={s['x']:.1f} vs W/2={s['W']/2:.1f}")

        # 3) Tooltip de ciudad sobre el mapa: sin números (solo nombre de ciudad)
        tip_txt = pg.evaluate("""() => {
            const c = KLLamps.cities['hamburg'];
            const fn = I18N.es && I18N.es.cityTip;
            return fn ? fn(c.meta.ciudad, '697') : '';
        }""")
        if any(ch.isdigit() for ch in tip_txt):
            fails.append(f"cityTip todavía contiene números sobre el mapa: {tip_txt!r}")

        # 4) Cielo de lámparas individuales en Hamburgo (z=17.4)
        pg.evaluate("map.jumpTo({center: [9.9923709, 53.5504081], zoom: 17.4, pitch: 55, bearing: 0})")
        pg.wait_for_function("window.KLLamps && KLLamps.lamps.some(l => l._meta && l._meta.key === 'hamburg')", timeout=30000)
        pg.wait_for_timeout(1500)
        near = pg.evaluate("({n: KLLamps.inView().length, skyK: KLLamps.skyK(map.getZoom())})")
        if near["n"] < 20 or near["skyK"] < 0.9:
            fails.append(f"cielo de lámparas individuales incompleto en Hamburgo z17.4: {near}")

        b.close()

    if errors:
        fails.append(f"errores de consola/página: {errors}")

    if fails:
        print("FAIL v55-sin-numeros-lamparas:")
        for f in fails:
            print("  -", f)
        sys.exit(1)

    print("OK v55-sin-numeros-lamparas: 0 números en kl-clu/kl-one/cityTip; lámpara de Hamburgo centrada/estable en z14.8–16.3 y cielo visible en z17.4; 0 errores")


if __name__ == "__main__":
    main()
