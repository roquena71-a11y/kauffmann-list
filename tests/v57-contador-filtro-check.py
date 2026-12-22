#!/usr/bin/env python3
"""v57: contador interactivo (personas = placas + lámparas) y filtro del mapa Todo ↔ Solo lámparas ↔ Solo placas.

Escritorio (1280×800) y teléfono (412×915). Comprueba:
  1. los números salen de los datos (placas = overview/stones, lámparas = data/lamparas/index.json «n», personas = suma),
     con el formato de miles del idioma (ES/DE «.», EN «,») y sin desbordar el panel; fichas de ≥ 44 px de alto;
  2. aria-pressed y la insignia ACTIVO/AKTIV/ACTIVE: Todo → Lámparas → Todo → Placas → Todo;
  3. con «Solo lámparas» las capas de placas quedan ocultas y se ven las luces de ciudad (también de lejos);
     el filtro se mantiene al cambiar Noche ↔ Día y al acercarse (lámparas 3D sobre Hamburgo, sin columnas);
  4. con «Solo placas» la capa de lámparas queda oculta y no se puede pulsar ninguna lámpara;
  5. abrir una placa desde la búsqueda con «Solo lámparas» vuelve a Todo (la placa se ve);
  6. 0 errores de consola / de MapLibre y 0 infracciones de axe (WCAG 2.2 AA) con el filtro activo;
  7. ningún número sobre el mapa (las luces de ciudad no llevan texto).
Uso: python3 tests/v57-contador-filtro-check.py http://127.0.0.1:8899/   (no publica nada; bloquea el contador de visitas)
Capturas: KL_V57_SHOTS (carpeta; por defecto /tmp/v57-check)."""
import json
import os
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8899/"
if not BASE.endswith("/"):
    BASE += "/"
CHROME = os.environ.get("CHROME_BIN", "/usr/bin/google-chrome")
AXE_PATH = os.environ.get("KL_AXE", "/workspace/tools-ai/node_modules/axe-core/axe.min.js")
SHOTS = os.environ.get("KL_V57_SHOTS", "/tmp/v57-check")
os.makedirs(SHOTS, exist_ok=True)
AXE_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
FAILS = []


def ok(cond, msg):
    print(("OK   " if cond else "FALLO ") + msg)
    if not cond:
        FAILS.append(msg)


LAYERS_JS = """() => {
  const P = /^(a[0-3]|stone-dots|glow|house-lights|stones|stones-\\d+|stones-grooves|kl-clu|kl-one|plaque-text|sel|sel-glow)$/;
  const vis = id => map.getLayoutProperty(id, 'visibility') || 'visible';
  // las capas WebGL (custom) no salen en getStyle(): se añaden por nombre si existen
  const L = map.getStyle().layers.map(l => l.id).concat(['plaque-text', 'lamp-light'].filter(id => map.getLayer(id)));
  const plaques = L.filter(id => P.test(id)).map(id => [id, vis(id)]);
  const lamp = L.includes('lamp-light') ? vis('lamp-light') : null;
  const city = L.includes('kl-lampc') ? vis('kl-lampc') : null;
  const rendered = id => L.includes(id) ? map.queryRenderedFeatures({layers: [id]}).length : 0;
  const plaqueRendered = L.filter(id => P.test(id) && map.getLayer(id).type !== 'custom').reduce((a, id) => a + rendered(id), 0);
  const textLayers = map.getStyle().layers.filter(l => /^kl-lampc/.test(l.id) && l.layout && l.layout['text-field']).map(l => l.id);
  return {plaques, lamp, city, cityRendered: rendered('kl-lampc'), plaqueRendered, textLayers, base: base, day: base === 'day'};
}"""

STATE_JS = """() => ({mode: KLFilter.mode, pressed: [klcPlaques.getAttribute('aria-pressed'), klcLamps.getAttribute('aria-pressed')],
  badges: [...document.querySelectorAll('.klc-badge')].map(b => b.offsetParent ? b.textContent : ''),
  total: klcTotal.textContent, hint: klcHint.textContent, np: klcNP.textContent, nl: klcNL.textContent, lp: klcLP.textContent, ll: klcLL.textContent})"""


def wait_layers(pg, cond, timeout=45000):
    """Espera a que el mapa haya DIBUJADO el estado pedido (queryRenderedFeatures refleja el último fotograma pintado)."""
    pg.evaluate("(src) => { window.__v57L = eval('(' + src + ')'); }", LAYERS_JS)
    try:
        pg.wait_for_function("() => { const L = window.__v57L(); return " + cond + "; }", timeout=timeout)
    except Exception:
        pass   # el ok() de después informa del estado real


def wait_style(pg):
    pg.wait_for_function("() => !!(window.map && mapStyleReady() && map.getLayer('kl-clu') && map.getLayer('sel-glow'))", timeout=90000)
    pg.wait_for_timeout(900)


def set_base(pg, b, mobile):
    if mobile:
        pg.click("#layersBtn")
        pg.wait_for_timeout(200)
    pg.click(f".basemaps button[data-base={b}]")
    pg.wait_for_function(f"() => base === '{b}'", timeout=30000)
    wait_style(pg)
    if mobile and pg.evaluate("() => document.getElementById('layersBtn').getAttribute('aria-expanded') === 'true'"):
        pg.click("#layersBtn")


def run(b, name, vp, mobile):
    ctx = b.new_context(viewport=vp, device_scale_factor=2 if mobile else 1, locale="es-ES", has_touch=mobile, is_mobile=mobile, service_workers="block")
    ctx.add_init_script("localStorage.setItem('kauffmann.introSeen','1'); localStorage.setItem('lang','es'); localStorage.setItem('base','night');")
    pg = ctx.new_page()
    pg.route("**/*workers.dev/**", lambda r: r.abort())
    pg.route("**/kl-contador**", lambda r: r.abort())
    errs = []
    pg.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    pg.on("console", lambda m: errs.append(f"console.{m.type}: {m.text}") if (m.type == "error" or (m.type == "warning" and "map error" in m.text)) else None)
    pg.goto(BASE, wait_until="domcontentloaded", timeout=90000)
    wait_style(pg)
    pg.wait_for_function("() => { const b = document.getElementById('klCount'); return b && !b.hidden; }", timeout=120000)

    # 1) números desde los datos
    nums = pg.evaluate("""async () => {
      const j = await (await fetch('data/lamparas/index.json')).json();
      const cj = await fetch('data/cdec/index.json').then(r => r.ok ? r.json() : null).catch(() => null);
      const wj = await fetch('data/wo2/index.json').then(r => r.ok ? r.json() : null).catch(() => null);
      const np = (TILEMODE && window.KL_OV) ? KL_OV.ndata : DATA.length;
      const nl = (j.n || 0) + ((cj && cj.n) || 0) + ((wj && wj.n) || 0);
      const sum = (j.ciudades || []).reduce((a, c) => a + (c.n || 0), 0) + (((cj && cj.ciudades) || []).reduce((a, c) => a + (c.n || 0), 0)) + (((wj && wj.ciudades) || []).reduce((a, c) => a + (c.n || 0), 0));
      return {np, nl, sum};
    }""")
    s = pg.evaluate(STATE_JS)
    fmt = lambda n, sep: f"{n:,}".replace(",", sep)
    ok(nums["nl"] == nums["sum"] and nums["nl"] > 0, f"{name}: lámparas del índice = suma por ciudad ({nums['nl']} / {nums['sum']})")
    ok(s["np"] == fmt(nums["np"], ".") and s["nl"] == fmt(nums["nl"], "."), f"{name}: fichas ES {s['np']} placas · {s['nl']} lámparas = datos {nums}")
    ok(s["total"] == fmt(nums["np"] + nums["nl"], ".") + " personas en el mapa", f"{name}: total ES «{s['total']}»")
    ok(s["lp"] == "placas" and s["ll"] == "lámparas" and s["hint"] == "Toca para filtrar", f"{name}: etiquetas ES {s['lp']}/{s['ll']}/{s['hint']}")
    ok(s["mode"] == "all" and s["pressed"] == ["false", "false"] and s["badges"] == ["", ""], f"{name}: estado inicial Todo {s['pressed']} {s['badges']}")
    st = pg.evaluate("() => ({cls: document.getElementById('status').className, txt: document.getElementById('status').textContent})")
    ok("klc-quiet" in st["cls"] and "placas en el mapa" in st["txt"], f"{name}: #status conserva el texto para lectores y se oculta a la vista ({st})")
    geo = pg.evaluate("""() => { const r = e => e.getBoundingClientRect(), box = document.getElementById('klCount'), side = document.getElementById('side');
      const over = [...box.querySelectorAll('.klc-head, .klc-chip, .klc-n, .klc-l, .klc-hint, .klc-total')].filter(e => e.scrollWidth > e.clientWidth + 1 || r(e).right > r(side).right + 0.5).map(e => e.className);
      return {over, chips: [...box.querySelectorAll('.klc-chip')].map(e => Math.round(r(e).height)), same: Math.abs(r(klcPlaques).top - r(klcLamps).top) < 1}; }""")
    ok(not geo["over"] and min(geo["chips"]) >= 44 and geo["same"], f"{name}: sin desbordes, fichas lado a lado de ≥ 44 px {geo}")

    # 2-3) Todo → Lámparas
    pg.click("#klcLamps")
    pg.wait_for_function("() => KLFilter.mode === 'lamps' && map.getLayer('kl-lampc')", timeout=60000)
    wait_layers(pg, "L.plaqueRendered === 0 && L.cityRendered > 50")
    pg.wait_for_timeout(500)
    s = pg.evaluate(STATE_JS)
    L = pg.evaluate(LAYERS_JS)
    ok(s["pressed"] == ["false", "true"] and s["badges"] == ["", "ACTIVO"] and s["hint"] == "Solo lámparas", f"{name}: Lámparas activo {s['pressed']} {s['badges']} {s['hint']}")
    ok(L["plaques"] and all(v == "none" for _, v in L["plaques"]) and L["plaqueRendered"] == 0, f"{name}: capas de placas ocultas ({len(L['plaques'])} capas, {L['plaqueRendered']} dibujadas)")
    ok(L["city"] == "visible" and L["cityRendered"] > 50 and not L["textLayers"], f"{name}: luces de ciudad visibles de lejos ({L['cityRendered']}), sin texto")
    pg.screenshot(path=os.path.join(SHOTS, f"v57-verify-{name}.png"))
    # axe con el filtro activo (WCAG 2.2 AA)
    if os.path.exists(AXE_PATH):
        pg.add_script_tag(path=AXE_PATH)
        ax = pg.evaluate("(tags) => axe.run(document, {runOnly: {type: 'tag', values: tags}}).then(r => r.violations.map(v => v.id + ' ' + v.nodes.map(n => n.target.join(' ')).slice(0, 3).join(' | ')))", AXE_TAGS)
        ok(not ax, f"{name}: axe con «Solo lámparas»: {len(ax)} infracciones {ax[:4]}")
        ax2 = pg.evaluate("(tags) => axe.run('#klCount', {runOnly: {type: 'tag', values: tags.concat(['best-practice'])}}).then(r => ({v: r.violations.map(v => v.id), inc: r.incomplete.map(v => v.id)}))", AXE_TAGS)
        ok(not ax2["v"], f"{name}: axe en el contador: {ax2}")
    else:
        ok(False, f"falta axe-core en {AXE_PATH}")

    # Noche → Día con el filtro activo: se reaplica cuando el estilo termina de cargar
    set_base(pg, "day", mobile)
    pg.wait_for_function("() => map.getLayer('kl-lampc') && map.getLayoutProperty('kl-clu', 'visibility') === 'none'", timeout=60000)
    wait_layers(pg, "L.plaqueRendered === 0 && L.cityRendered > 50")
    L = pg.evaluate(LAYERS_JS)
    ok(L["day"] and all(v == "none" for _, v in L["plaques"]) and L["city"] == "visible" and L["cityRendered"] > 50, f"{name}: Día con «Solo lámparas» (placas ocultas, {L['cityRendered']} luces)")
    # acercarse a Hamburgo: lámparas 3D visibles, ninguna columna
    pg.evaluate("() => map.jumpTo({center: [9.9923709, 53.5504081], zoom: 15.6, pitch: 55, bearing: 0})")
    pg.wait_for_function("() => !!(window.KLLamps && KLLamps.index() && KLLamps.cities['hamburg'])", timeout=60000)
    wait_layers(pg, "L.plaqueRendered === 0 && L.lamp === 'visible'")
    pg.wait_for_timeout(1500)
    L = pg.evaluate(LAYERS_JS)
    hh = pg.evaluate("() => { const c = KLLamps.cities['hamburg'], h = KLLamps.headPx(c.lamp); return {hit: KLLamps.hit({x: h.x, y: h.y}), w: h.w}; }")
    ok(L["lamp"] == "visible" and all(v == "none" for _, v in L["plaques"]) and L["plaqueRendered"] == 0, f"{name}: Hamburgo z15,6: lámparas visibles, placas ocultas ({L['plaqueRendered']})")
    ok(hh["hit"] == "ciudad-hamburg", f"{name}: la lámpara de Hamburgo se puede pulsar con «Solo lámparas» ({hh})")
    set_base(pg, "night", mobile)
    pg.wait_for_timeout(800)
    L = pg.evaluate(LAYERS_JS)
    ok(not L["day"] and all(v == "none" for _, v in L["plaques"]) and L["lamp"] == "visible", f"{name}: vuelta a Noche, el filtro sigue")

    # Lámparas otra vez → Todo
    pg.click("#klcLamps")
    pg.wait_for_timeout(800)
    s = pg.evaluate(STATE_JS)
    L = pg.evaluate(LAYERS_JS)
    ok(s["mode"] == "all" and s["pressed"] == ["false", "false"] and s["badges"] == ["", ""] and s["hint"] == "Toca para filtrar", f"{name}: Lámparas otra vez → Todo {s['pressed']}")
    ok(all(v == "visible" for _, v in L["plaques"]) and L["lamp"] == "visible" and L["city"] == "none", f"{name}: Todo: placas y lámparas visibles, luces de ciudad apagadas")

    # Placas → solo placas (las lámparas no se ven ni se pulsan) → Todo
    pg.click("#klcPlaques")
    pg.wait_for_timeout(800)
    s = pg.evaluate(STATE_JS)
    L = pg.evaluate(LAYERS_JS)
    hh = pg.evaluate("() => { const c = KLLamps.cities['hamburg'], h = KLLamps.headPx(c.lamp); return KLLamps.hit({x: h.x, y: h.y}); }")
    ok(s["pressed"] == ["true", "false"] and s["badges"] == ["ACTIVO", ""] and s["hint"] == "Solo placas", f"{name}: Placas activo {s['pressed']} {s['badges']}")
    ok(L["lamp"] == "none" and hh is None and all(v == "visible" for _, v in L["plaques"]), f"{name}: Solo placas: lámparas ocultas y sin clic ({hh})")
    # Día ↔ Noche con «Solo placas»: las luces de las casas siguen la regla de día (apagadas)
    set_base(pg, "day", mobile)
    pg.wait_for_function("() => map.getLayer('lamp-light') && map.getLayoutProperty('lamp-light', 'visibility') === 'none'", timeout=60000)
    L = pg.evaluate(LAYERS_JS)
    hl = dict(L["plaques"]).get("house-lights")
    ok(L["lamp"] == "none" and hl in (None, "none"), f"{name}: Día con «Solo placas»: lámparas ocultas, luces de casas apagadas de día ({hl})")
    set_base(pg, "night", mobile)
    pg.click("#klcPlaques")
    pg.wait_for_timeout(800)
    s = pg.evaluate(STATE_JS)
    L = pg.evaluate(LAYERS_JS)
    ok(s["mode"] == "all" and s["pressed"] == ["false", "false"] and L["lamp"] == "visible" and all(v == "visible" for _, v in L["plaques"]), f"{name}: Placas otra vez → Todo")

    # idiomas
    for lg, total, lp, ll, hint, on in (("de", "Menschen auf der Karte", "Steine", "Lampen", "Zum Filtern tippen", "AKTIV"),
                                        ("en", "people on the map", "stones", "lamps", "Tap to filter", "ACTIVE")):
        pg.evaluate(f"() => document.querySelector('.lang button[data-lang={lg}]').click()")
        pg.wait_for_timeout(500)
        s = pg.evaluate(STATE_JS)
        sep = "," if lg == "en" else "."
        ok(s["total"] == fmt(nums["np"] + nums["nl"], sep) + " " + total and s["np"] == fmt(nums["np"], sep) and s["nl"] == fmt(nums["nl"], sep)
           and s["lp"] == lp and s["ll"] == ll and s["hint"] == hint, f"{name}: {lg.upper()} «{s['total']}» {s['np']} {s['lp']} · {s['nl']} {s['ll']} · {s['hint']}")
        pg.click("#klcLamps")
        pg.wait_for_timeout(300)
        s = pg.evaluate(STATE_JS)
        geo = pg.evaluate("() => [...document.querySelectorAll('#klCount .klc-head, #klCount .klc-chip, #klCount .klc-l, #klCount .klc-hint')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.className)")
        ok(s["badges"] == ["", on] and not geo, f"{name}: {lg.upper()} insignia «{s['badges'][1]}», sin desbordes {geo}")
        pg.click("#klcLamps")
    pg.evaluate("() => document.querySelector('.lang button[data-lang=es]').click()")
    pg.wait_for_timeout(400)

    # búsqueda: con «Solo lámparas», abrir una placa vuelve a Todo y la placa se ve
    pg.evaluate("() => map.jumpTo({center: [10.4, 51.1], zoom: 5, pitch: 0})")
    pg.click("#klcLamps")
    if mobile:
        pg.click("#q")
    pg.fill("#q", "Frank")
    pg.wait_for_function("() => [...document.querySelectorAll('#results li:not(.lamp-res) button')].length > 0", timeout=90000)
    pg.evaluate("() => [...document.querySelectorAll('#results li:not(.lamp-res) button')].filter(b => !b.dataset.lamp)[0].click()")
    pg.wait_for_function("() => !document.getElementById('detail').hidden", timeout=30000)
    pg.wait_for_timeout(600)
    s = pg.evaluate(STATE_JS)
    ok(s["mode"] == "all" and s["pressed"] == ["false", "false"], f"{name}: abrir una placa desde la búsqueda con «Solo lámparas» vuelve a Todo ({s['mode']})")

    bad = [e for e in errs if "Service Worker registration blocked" not in e]
    ok(not bad, f"{name}: 0 errores de consola / MapLibre {bad[:5]}")
    ctx.close()


def main():
    with sync_playwright() as p:
        kw = {"headless": True, "args": ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--disable-dev-shm-usage"]}
        if os.path.exists(CHROME):
            kw["executable_path"] = CHROME
        b = p.chromium.launch(**kw)
        try:
            run(b, "desktop", {"width": 1280, "height": 800}, False)
            run(b, "mobile", {"width": 412, "height": 915}, True)
        finally:
            b.close()
    print(json.dumps({"fallos": FAILS}, ensure_ascii=False))
    if FAILS:
        print(f"v57-contador-filtro-check: FALLA ({len(FAILS)})")
        sys.exit(1)
    print("v57-contador-filtro-check: OK")


if __name__ == "__main__":
    main()
