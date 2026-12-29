#!/usr/bin/env python3
"""Fase 0: las 2.045 placas con permiso escrito (Viena, Leipzig, Hamburgo, Múnich) siguen visibles en el mapa 2D y en la carga
completa del 3D (loadFull) aunque sus archivos de origen data/*-added-*.json no se publiquen.

Sirve el sitio en un puerto propio respondiendo 404 a esos 4 archivos (como el artefacto de publicar.yml) y comprueba:
  1. datos: las placas leídas de data/v38 (índice map_only) son idénticas y en el mismo orden que las de origen, solo con campos
     de placa (sin correos, gmail_id, notas ni campos internos); publicar.yml sigue excluyendo los 4 archivos de origen
  2. 2D: al menos 103.614 placas, todas las de socios presentes, y un enlace #s= de cada socio abre su globo
  3. 3D: tras loadFull() al menos 103.614 placas visibles, todas las de socios presentes, y un #s= de cada socio abre su ficha
     (también en la carga por teselas y al pasar de ella a la carga completa)
  4. las descargas GeoJSON y KML no incluyen ninguna placa de socios
  5. el navegador nunca pide los archivos de origen de socios
Sin playwright o Chrome FALLA (no se omite). Uso: socios-mapa-check.py [BASE_URL]   (BASE_URL opcional: un artefacto ya servido)
"""
import functools, http.server, json, os, re, sys, threading, urllib.parse

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'v38'))
import split

MIN_VISIBLE = 103614
EXPECTED = {'wien_sde': 1966, 'leipzig_ab': 49, 'hamburg': 15, 'muenchen': 15}
FIELDS = {'id', 'n', 'a', 'c', 'cc', 'b', 'd', 'i', 'laid', 'lb', 'la', 'lo', 'dla', 'dlo', 'src', 'lic', 'p'}
RAW_RE = re.compile(r'/data/(hamburg|muenchen|wiensde|leipzigab)-added-[^/]*\.json')
PII_RE = re.compile(r'gmail_id|"permission"|"contacto"|"hilo"|[\w.+-]+@[\w-]+\.[a-z]{2,}', re.I)
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg); print('FALLA:', msg)
    return cond


def load(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as fh:
        return json.load(fh)


def static_checks():
    files = dict(split.added_files())
    src = {k: load(files[k])['stones'] for k in EXPECTED}
    for k, n in EXPECTED.items():
        check(len(src[k]) == n, f'{k}: {len(src[k])} placas de origen, se esperaban {n}')
        check(split.SOURCE_LICENSES.get(k) == split.MAP_ONLY_LICENSE, f'{k}: licencia distinta de {split.MAP_ONLY_LICENSE}')
    with open(os.path.join(ROOT, '.github/workflows/publicar.yml'), encoding='utf-8') as fh:
        yml = fh.read()
    for name in ('hamburg', 'muenchen', 'wiensde', 'leipzigab'):
        check(f"--exclude '{name}-added-*.json'" in yml, f'publicar.yml no excluye {name}-added-*.json')
    ix = load('data/v38/lite.json').get('map_only') or {}
    if not check(set(ix.get('ranges', {})) == set(EXPECTED), 'lite.json: map_only no cubre las 4 fuentes de socios'):
        return src
    found = {}
    for i in ix['tiles']:
        t = load('data/v38/tiles/t%04d.json' % i)
        k = len(t['stones'])
        found.update({t['ix'][k + j]: s for j, s in enumerate(t['added'])})
    for key, (a, n) in ix['ranges'].items():
        got = [found.get(i) for i in range(a, a + n)]
        check(got == src[key], f'{key}: las placas de data/v38 no coinciden con las de origen')
        extra = {f for s in got if s for f in s} - FIELDS
        check(not extra, f'{key}: campos no permitidos {sorted(extra)}')
        check(not PII_RE.search(json.dumps(got, ensure_ascii=False)), f'{key}: datos de contacto o internos en las placas')
    return src


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if RAW_RE.search(self.path):
            self.send_error(404); return
        super().do_GET()


def browser_checks(src, base):
    from playwright.sync_api import sync_playwright
    ids = [s['id'] for k in EXPECTED for s in src[k]]
    samples = [src[k][0]['id'] for k in EXPECTED]
    raw_hits = []
    q = urllib.parse.quote
    FULL = "typeof DATA!=='undefined' && !TILEMODE && DATA.length>60000 && window.KLAlign && KLAlign.ready && VISIBLE.length>60000"
    OPEN3D = "id => typeof selected!=='undefined' && selected && !document.querySelector('#detail').hidden && (selected===id || (byId.get(id) && byId.get(id)._aliasOf===selected))"
    OPEN2D = "id => !!selMarker && selMarker.isPopupOpen() && selMarker.getPopup().getContent().includes('#s=' + encodeURIComponent(id))"
    COUNT = "ids => ({data: DATA.length, vis: typeof VISIBLE!=='undefined' ? VISIBLE.length : cluster.getLayers().length, missing: ids.filter(i => !byId.has(i)).length})"

    def opened(pg, cond, sid, label):
        try:
            pg.wait_for_function(cond, arg=sid, timeout=90000)
        except Exception:
            check(False, f'{label}: el enlace #s={sid} no abrió la placa')

    def counts(pg, label):
        c = pg.evaluate(COUNT, ids)
        check(c['vis'] >= MIN_VISIBLE, f'{label}: {c["vis"]} placas visibles (< {MIN_VISIBLE})')
        check(c['data'] >= MIN_VISIBLE, f'{label}: {c["data"]} placas cargadas (< {MIN_VISIBLE})')
        check(c['missing'] == 0, f'{label}: faltan {c["missing"]} placas de socios')
        print(f'  {label}: {c["data"]} placas cargadas, {c["vis"]} visibles, faltan {c["missing"]} de {len(ids)} de socios')

    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN', '/usr/bin/google-chrome'), headless=True,
                              args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage',
                                    '--host-resolver-rules=MAP *.workers.dev ~NOTFOUND'])
        try:
            ctx = b.new_context(viewport={'width': 1100, 'height': 750}, service_workers='block', locale='es-ES')
            ctx.route(re.compile(r'.*(kl-contador|workers\.dev|tile\.openstreetmap\.org).*'), lambda r: r.abort())
            ctx.on('request', lambda r: raw_hits.append(r.url) if RAW_RE.search(r.url) else None)
            errs = []

            def page():
                pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); return pg

            # 2D
            for n, sid in enumerate(samples):
                pg = page()
                pg.goto(base + '2d/index.html#s=' + q(sid), wait_until='load', timeout=120000)
                pg.wait_for_function("typeof DATA!=='undefined' && DATA.length>0", timeout=180000)
                pg.wait_for_function("cluster.getLayers().length>=DATA.length", timeout=120000)
                if n == 0:
                    counts(pg, '2D')
                opened(pg, OPEN2D, sid, '2D')
                pg.close()
            # 3D carga completa en frío
            pg = page()
            pg.goto(base + 'index.html?tiles=0&intro=0&lang=es#s=' + q(samples[0]), wait_until='load', timeout=120000)
            pg.wait_for_function(FULL, timeout=300000)
            counts(pg, '3D loadFull() en frío')
            opened(pg, OPEN3D, samples[0], '3D loadFull')
            for sid in samples[1:]:
                pg.evaluate("h => { location.hash = h; }", '#s=' + q(sid))
                opened(pg, OPEN3D, sid, '3D loadFull')
            dl = pg.evaluate("""() => { const out = {}; const orig = downloadText; downloadText = (n, m, t) => { out[n] = t; };
              try { document.querySelector('#dlGeo').onclick(); document.querySelector('#dlKml').onclick(); } finally { downloadText = orig; }
              const geo = JSON.parse(out['stolpersteine_germany.geojson']).features.map(f => String(f.properties.id));
              const kml = (out['stolpersteine_germany.kml'].match(/<Placemark>/g) || []).length;
              return {geo, kml, total: DATA.length}; }""")
            leaked = set(dl['geo']) & set(ids)
            check(not leaked, f'GeoJSON incluye {len(leaked)} placas de socios')
            check(len(dl['geo']) == dl['total'] - len(ids), f'GeoJSON: {len(dl["geo"])} placas, se esperaban {dl["total"] - len(ids)}')
            check(dl['kml'] == dl['total'] - len(ids), f'KML: {dl["kml"]} placas, se esperaban {dl["total"] - len(ids)}')
            print(f'  descargas: GeoJSON {len(dl["geo"])}, KML {dl["kml"]}, placas de socios incluidas {len(leaked)}')
            pg.close()
            # 3D por teselas y paso a la carga completa
            pg = page()
            pg.goto(base + 'index.html?intro=0&lang=es#s=' + q(samples[2]), wait_until='load', timeout=120000)
            pg.wait_for_function("window.KL_OV && TILEMODE", timeout=120000)
            opened(pg, OPEN3D, samples[2], '3D teselas')
            pg.evaluate("() => ensureFull()")
            pg.wait_for_function(FULL, timeout=300000)
            counts(pg, '3D teselas → loadFull()')
            for sid in samples:
                pg.evaluate("h => { location.hash = '#'; location.hash = h; }", '#s=' + q(sid))
                opened(pg, OPEN3D, sid, '3D tras loadFull')
            pg.close()
            check(not errs, f'errores de página: {errs[:3]}')
            check(not raw_hits, f'el navegador pidió archivos de origen de socios: {raw_hits[:3]}')
        finally:
            b.close()


def main():
    src = static_checks()
    srv = None
    try:
        if len(sys.argv) > 1:
            base = sys.argv[1].rstrip('/') + '/'
        else:
            srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=ROOT))
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            base = 'http://127.0.0.1:%d/' % srv.server_address[1]
        browser_checks(src, base)
    except Exception as e:
        check(False, f'prueba de navegador interrumpida: {str(e)[:400]}')
    finally:
        if srv:
            srv.shutdown(); srv.server_close()
    if fails:
        print(f'socios-mapa-check: FALLA ({len(fails)})'); sys.exit(1)
    print(f'socios-mapa-check: OK — ≥ {MIN_VISIBLE} placas en 2D y en 3D tras loadFull(), {sum(EXPECTED.values())} de socios desde data/v38, '
          'enlaces #s= funcionando, 0 en descargas GeoJSON/KML, 0 peticiones a los archivos de origen')


if __name__ == '__main__':
    main()
