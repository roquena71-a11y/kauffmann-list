#!/usr/bin/env python3
"""v55: regresión — cero números sobre el mapa (3D y 2D) y lámparas 3D estables con haz visible en Noche y Día."""
import os
import struct
import sys
import zlib

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8899/"
if not BASE.endswith("/"):
    BASE += "/"
CHROME = os.environ.get("CHROME_BIN", "/usr/bin/google-chrome")
OUT_DIR = "/workspace/diag-lamparas/v55-check" if os.path.isdir("/workspace") else "/tmp/v55-check"
os.makedirs(OUT_DIR, exist_ok=True)


class PngRGB:
    """Lector PNG mínimo (stdlib): 8-bit RGB/RGBA, no entrelazado, filtros 0-4. Expone width/height/getpixel como PIL RGB."""

    def __init__(self, path):
        with open(path, "rb") as f:
            buf = f.read()
        if buf[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"no es PNG: {path}")
        pos = 8
        idat = b""
        w = h = ctype = None
        while pos < len(buf):
            (n,) = struct.unpack(">I", buf[pos:pos + 4])
            typ = buf[pos + 4:pos + 8]
            data = buf[pos + 8:pos + 8 + n]
            pos += 12 + n
            if typ == b"IHDR":
                w, h, depth, ctype, _comp, _filt, interlace = struct.unpack(">IIBBBBB", data)
                if depth != 8 or ctype not in (2, 6) or interlace != 0:
                    raise ValueError(f"PNG no soportado: depth={depth} ctype={ctype} interlace={interlace}")
            elif typ == b"IDAT":
                idat += data
            elif typ == b"IEND":
                break
        bpp = 3 if ctype == 2 else 4
        stride = w * bpp
        raw = zlib.decompress(idat)
        rows = []
        prev = bytearray(stride)
        i = 0
        for _ in range(h):
            ft = raw[i]
            line = bytearray(raw[i + 1:i + 1 + stride])
            i += 1 + stride
            if ft == 1:
                for x in range(bpp, stride):
                    line[x] = (line[x] + line[x - bpp]) & 255
            elif ft == 2:
                for x in range(stride):
                    line[x] = (line[x] + prev[x]) & 255
            elif ft == 3:
                for x in range(stride):
                    a = line[x - bpp] if x >= bpp else 0
                    line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
            elif ft == 4:
                for x in range(stride):
                    a = line[x - bpp] if x >= bpp else 0
                    b = prev[x]
                    c = prev[x - bpp] if x >= bpp else 0
                    pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                    pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                    line[x] = (line[x] + pr) & 255
            elif ft != 0:
                raise ValueError(f"filtro PNG desconocido: {ft}")
            rows.append(line)
            prev = line
        self.width, self.height, self._bpp, self._rows = w, h, bpp, rows

    def getpixel(self, xy):
        x, y = xy
        o = x * self._bpp
        r = self._rows[y]
        return (r[o], r[o + 1], r[o + 2])


def sample_box(im, cx, cy, scale=1, r=5):
    pxs = []
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            x = int(cx * scale) + dx
            y = int(cy * scale) + dy
            if 0 <= x < im.width and 0 <= y < im.height:
                pxs.append(im.getpixel((x, y)))
    if not pxs:
        return (0.0, 0.0, 0.0)
    return tuple(sum(p[i] for p in pxs) / len(pxs) for i in range(3))


def measure_lamp_width_px(im, hx, hy, scale=1):
    """Mide el ancho horizontal real (px CSS) de la pantalla dorada en la captura alrededor de (hx, hy)."""
    cx, cy = int(hx * scale), int(hy * scale)
    max_span = 0
    for dy in range(-int(14 * scale), int(26 * scale)):
        y = cy + dy
        if not (0 <= y < im.height):
            continue
        def is_gold(px):
            return (px[0] > 95 and px[1] > 65 and (px[0] - px[2]) > 25) or (px[0] > 200 and px[1] > 180 and px[2] > 130)

        if not (0 <= cx < im.width) or not is_gold(im.getpixel((cx, y))):
            continue
        lx = cx
        while lx > 0 and (cx - lx) < int(65 * scale) and is_gold(im.getpixel((lx - 1, y))):
            lx -= 1
        rx = cx
        while rx + 1 < im.width and (rx - cx) < int(65 * scale) and is_gold(im.getpixel((rx + 1, y))):
            rx += 1
        span = (rx - lx + 1) / scale
        max_span = max(max_span, span)
    return max_span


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
                "--disable-dev-shm-usage",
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
            service_workers="block",
        )
        ctx.add_init_script("localStorage.setItem('kauffmann.introSeen','1');")
        pg = ctx.new_page()
        pg.route("**/*workers.dev/**", lambda r: r.abort())
        pg.route("**/kl-contador**", lambda r: r.abort())
        pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        pg.on("console", lambda m: errors.append(f"console.error: {m.text}") if m.type == "error" else None)

        # 1) Mapa 3D: 0 capas de texto numérico en kl-clu / kl-one
        pg.goto(BASE, wait_until="domcontentloaded", timeout=60000)
        pg.evaluate("() => { try{const b=document.querySelector('#intro button, .intro-go, #skipIntro'); if(b) b.click(); document.documentElement.classList.add('intro-skip');}catch(e){} }")
        pg.wait_for_function("() => !!(window.map && map.isStyleLoaded() && map.getLayer('kl-clu'))", timeout=60000)
        pg.evaluate("() => { map.jumpTo({center: [10.5, 50.5], zoom: 5.8, pitch: 40, bearing: 0}); }")
        pg.wait_for_timeout(1800)
        pg.screenshot(path=os.path.join(OUT_DIR, "europa-sin-numeros.png"))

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

        # 2) Lámpara de Hamburgo: crecimiento monotónico y suave en z 14.8 -> 15.6 -> 16.3
        samples = []
        night_shot = os.path.join(OUT_DIR, "hamburgo-ciudad.png")
        for z in (14.8, 15.6, 16.3):
            pg.evaluate(f"() => {{ map.jumpTo({{center: [9.9923709, 53.5504081], zoom: {z}, pitch: 55, bearing: 0}}); }}")
            pg.wait_for_function("() => !!(window.KLLamps && KLLamps.index() && KLLamps.cities['hamburg'])", timeout=60000)
            pg.wait_for_timeout(1200)
            shot_path = night_shot if z == 15.6 else os.path.join(OUT_DIR, f"_tmp_z{z}.png")
            pg.screenshot(path=shot_path)
            s = pg.evaluate("""() => {
                const c = KLLamps.cities['hamburg'];
                const h = KLLamps.headPx(c.lamp);
                const g = map.project([c.lamp._lo, c.lamp._la]);
                const W = map.getContainer().clientWidth, H = map.getContainer().clientHeight;
                return {x: h.x, y: h.y, w: h.w, gx: g.x, gy: g.y, W, H, cityK: KLLamps.cityK(map.getZoom()), z: map.getZoom()};
            }""")
            im = PngRGB(shot_path)
            s["headWidthPx"] = measure_lamp_width_px(im, s["x"], s["y"], scale=2)
            if shot_path != night_shot and os.path.exists(shot_path):
                os.remove(shot_path)
            samples.append(s)

        for s in samples:
            if not (s["w"] > 0 and 0 <= s["x"] <= s["W"] and 0 <= s["y"] <= s["H"]):
                fails.append(f"lámpara de Hamburgo fuera de pantalla en z={s['z']}: {s}")
            if abs(s["x"] - s["W"] / 2) > 40:
                fails.append(f"lámpara de Hamburgo descentrada horizontalmente en z={s['z']}: x={s['x']:.1f} vs W/2={s['W']/2:.1f}")

        widths = [s["headWidthPx"] for s in samples]
        if any(w <= 0 for w in widths):
            fails.append(f"no se pudo medir el ancho dorado de la lámpara en z14.8–16.3: {widths}")
        else:
            for i in range(len(widths) - 1):
                ratio = widths[i + 1] / widths[i]
                if not (1.0 < ratio < 1.6):
                    fails.append(f"crecimiento no monotónico o brusco de la lámpara entre z={samples[i]['z']} y z={samples[i+1]['z']}: {widths[i]:.1f}px -> {widths[i+1]:.1f}px (ratio {ratio:.2f}x)")

        # Visibilidad del haz de luz en Noche (z=15.6)
        s_mid = samples[1]
        im_n = PngRGB(night_shot)
        mid_y = (s_mid["y"] + s_mid["gy"]) / 2
        beam_n = sample_box(im_n, s_mid["x"], mid_y, scale=2)
        bg_n = sample_box(im_n, s_mid["x"] + 90, mid_y, scale=2)
        lum_n_diff = (beam_n[0] + beam_n[1] + beam_n[2]) / 3 - (bg_n[0] + bg_n[1] + bg_n[2]) / 3
        if lum_n_diff < 12:
            fails.append(f"haz de luz apenas visible en Noche: beam={beam_n}, bg={bg_n}, diff={lum_n_diff:.1f}")

        # 3) Estabilidad tras rebase de origen (>15 km fuera de Hamburgo y vuelta)
        pg.evaluate("() => { map.jumpTo({center: [9.9923709, 53.5504081], zoom: 15.6, pitch: 55, bearing: 0}); }")
        pg.wait_for_timeout(600)
        before_rb = pg.evaluate("() => KLLamps.headPx(KLLamps.cities['hamburg'].lamp)")
        pg.evaluate("() => { map.jumpTo({center: [10.4, 53.8], zoom: 15.6, pitch: 55, bearing: 0}); }")
        pg.wait_for_timeout(600)
        pg.evaluate("() => { map.jumpTo({center: [9.9923709, 53.5504081], zoom: 15.6, pitch: 55, bearing: 0}); }")
        pg.wait_for_timeout(600)
        after_rb = pg.evaluate("() => KLLamps.headPx(KLLamps.cities['hamburg'].lamp)")
        if (
            abs(after_rb["x"] - before_rb["x"]) > 2.0
            or abs(after_rb["y"] - before_rb["y"]) > 2.0
            or abs(after_rb["w"] - before_rb["w"]) / max(before_rb["w"], 1.0) > 0.02
        ):
            fails.append(f"salto o deformación tras rebase >15 km: before={before_rb}, after={after_rb}")

        # 4) Tooltip cityTip en los 3 idiomas (ES, DE, EN) y en el DOM real (#lampTip)
        tips_i18n = pg.evaluate("""() => {
            const c = KLLamps.cities['hamburg'];
            return {
                es: I18N.es && I18N.es.cityTip ? I18N.es.cityTip(c.meta.ciudad, '697') : '',
                de: I18N.de && I18N.de.cityTip ? I18N.de.cityTip(c.meta.ciudad, '697') : '',
                en: I18N.en && I18N.en.cityTip ? I18N.en.cityTip(c.meta.ciudad_en || c.meta.ciudad, '697') : '',
            };
        }""")
        for lang_k, val in tips_i18n.items():
            if not val or any(ch.isdigit() for ch in val):
                fails.append(f"cityTip[{lang_k}] inválido o contiene números: {val!r}")

        pg.mouse.click(after_rb["x"], after_rb["y"])
        pg.wait_for_timeout(400)
        dom_tip = pg.evaluate("""() => {
            const el = document.getElementById('lampTip');
            return el ? {hidden: el.hidden, text: el.textContent.trim()} : null;
        }""")
        if not dom_tip or dom_tip["hidden"] or "Hamburg" not in dom_tip["text"] or any(ch.isdigit() for ch in dom_tip["text"]):
            fails.append(f"#lampTip en DOM real ausente o contiene números: {dom_tip}")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(200)

        # 5) z=18.4 con pitch=60° en Hamburgo: cielo de lámparas individuales visible sin cortarse arriba
        pg.evaluate("() => { map.jumpTo({center: [9.9923709, 53.5504081], zoom: 18.4, pitch: 60, bearing: 0}); }")
        pg.wait_for_function("() => !!(window.KLLamps && KLLamps.lamps.some(l => l._meta && l._meta.key === 'hamburg'))", timeout=45000)
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(OUT_DIR, "hamburgo-cerca.png"))
        z18 = pg.evaluate("""() => {
            const W = map.getContainer().clientWidth, H = map.getContainer().clientHeight;
            const iv = KLLamps.inView().filter(l => l._sky);
            const pts = iv.map(l => KLLamps.headPx(l));
            const onScreen = pts.filter(p => p.w > 0 && p.x >= 0 && p.x <= W && p.y >= 0 && p.y <= H);
            return {totalInView: iv.length, onScreen: onScreen.length, skyK: KLLamps.skyK(map.getZoom())};
        }""")
        if z18["onScreen"] < 10 or z18["skyK"] < 0.9:
            fails.append(f"lámparas cortadas o ausentes en Hamburgo z18.4 pitch=60°: {z18}")

        # 6) Modo Día en Hamburgo (z=15.6): visibilidad real del haz frente al fondo claro
        ctx_day = b.new_context(
            viewport={"width": 412, "height": 915},
            device_scale_factor=2,
            locale="es-ES",
            has_touch=True,
            is_mobile=True,
            service_workers="block",
        )
        ctx_day.add_init_script("localStorage.setItem('kauffmann.introSeen','1'); localStorage.setItem('base','day');")
        pg_d = ctx_day.new_page()
        pg_d.route("**/*workers.dev/**", lambda r: r.abort())
        pg_d.route("**/kl-contador**", lambda r: r.abort())
        pg_d.on("pageerror", lambda e: errors.append(f"day pageerror: {e}"))
        pg_d.on("console", lambda m: errors.append(f"day console.error: {m.text}") if m.type == "error" else None)
        pg_d.goto(BASE + "?base=day", wait_until="domcontentloaded", timeout=60000)
        pg_d.wait_for_function("() => !!(window.map && map.isStyleLoaded() && map.getLayer('kl-clu'))", timeout=60000)
        pg_d.evaluate("() => { map.jumpTo({center: [9.9923709, 53.5504081], zoom: 15.6, pitch: 55, bearing: 0}); }")
        pg_d.wait_for_function("() => !!(window.KLLamps && KLLamps.index() && KLLamps.cities['hamburg'])", timeout=60000)
        pg_d.wait_for_timeout(1500)
        day_shot = os.path.join(OUT_DIR, "hamburgo-dia.png")
        pg_d.screenshot(path=day_shot)
        st_d = pg_d.evaluate("""() => {
            const c = KLLamps.cities['hamburg'];
            const h = KLLamps.headPx(c.lamp);
            const g = map.project([c.lamp._lo, c.lamp._la]);
            return {x: h.x, y: h.y, gy: g.y, dark: document.body.classList.contains('dark')};
        }""")
        im_d = PngRGB(day_shot)
        mid_yd = (st_d["y"] + st_d["gy"]) / 2
        beam_d = sample_box(im_d, st_d["x"], mid_yd, scale=2)
        bg_d = sample_box(im_d, st_d["x"] + 90, mid_yd, scale=2)
        rgb_delta_d = sum(abs(beam_d[i] - bg_d[i]) for i in range(3))
        warmth_d = beam_d[0] - beam_d[2]
        if st_d["dark"]:
            fails.append("modo Día no se activó correctamente")
        if rgb_delta_d < 18 or warmth_d < 20:
            fails.append(f"haz de luz poco visible en Día: beam={beam_d}, bg={bg_d}, rgb_delta={rgb_delta_d:.1f}, warmth={warmth_d:.1f}")
        ctx_day.close()

        # 7) Mapa 2D (/2d/): 0 dígitos dentro de los iconos .marker-cluster
        ctx_2d = b.new_context(
            viewport={"width": 1280, "height": 800},
            device_scale_factor=1,
            locale="es-ES",
            service_workers="block",
        )
        pg2 = ctx_2d.new_page()
        pg2.route("**/*workers.dev/**", lambda r: r.abort())
        pg2.route("**/kl-contador**", lambda r: r.abort())
        pg2.on("pageerror", lambda e: errors.append(f"2d pageerror: {e}"))
        pg2.on("console", lambda m: errors.append(f"2d console.error: {m.text}") if m.type == "error" else None)
        pg2.goto(BASE + "2d/", wait_until="domcontentloaded", timeout=60000)
        pg2.wait_for_function("() => document.querySelectorAll('.marker-cluster').length > 0", timeout=60000)
        pg2.wait_for_timeout(1200)
        pg2.screenshot(path=os.path.join(OUT_DIR, "2d-sin-numeros.png"))
        clu2d = pg2.evaluate("""() => {
            const els = [...document.querySelectorAll('.marker-cluster')];
            const withDigits = els.filter(el => /\\d/.test(el.textContent || '')).map(el => el.textContent.trim());
            const missingSq = els.filter(el => !el.querySelector('.kl-cluster-sq')).length;
            return {total: els.length, withDigits, missingSq};
        }""")
        if clu2d["total"] < 1:
            fails.append("no se renderizaron grupos .marker-cluster en /2d/")
        if clu2d["withDigits"]:
            fails.append(f"/2d/ muestra números en .marker-cluster: {clu2d['withDigits'][:5]}")
        if clu2d["missingSq"] > 0:
            fails.append(f"/2d/ tiene {clu2d['missingSq']} grupos sin cuadrado dorado .kl-cluster-sq")
        ctx_2d.close()

        b.close()

    if errors:
        fails.append(f"errores de consola/página: {errors}")

    if fails:
        print("FAIL v55-sin-numeros-lamparas:")
        for f in fails:
            print("  -", f)
        sys.exit(1)

    print(
        f"OK v55-sin-numeros-lamparas: 0 números en 3D/2D/cityTip(#lampTip); "
        f"crecimiento suave {[round(w, 1) for w in widths]}px; rebase estable; "
        f"haz visible Noche(+{lum_n_diff:.1f}) y Día(delta={rgb_delta_d:.1f}, warm={warmth_d:.1f}); "
        f"z18.4/p60 onScreen={z18['onScreen']}; 2D clusters={clu2d['total']}; 0 errores"
    )


if __name__ == "__main__":
    main()
