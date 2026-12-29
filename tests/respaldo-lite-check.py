#!/usr/bin/env python3
"""v63: si data/v38/lite.json da 404, el mapa 3D recupera el respaldo de carga completa (como en v62) y no se queda cargando.
  1. solo lite.json en 404: las placas de socios salen de data/v38/ids + teselas, completas y en el orden original
  2. todo data/v38 en 404: el mapa abre con data/stones.json y las listas abiertas
En ambos casos los archivos de origen de socios dan 404 (como en publicar.yml) y no se piden. Sin playwright o Chrome FALLA."""
import functools, http.server, json, os, re, sys, threading

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'v38'))
import split

RAW_RE = re.compile(r'/data/(hamburg|muenchen|wiensde|leipzigab)-added-[^/]*\.json')
FULL = "typeof DATA!=='undefined' && !TILEMODE && DATA.length>60000 && window.KLAlign && KLAlign.ready && VISIBLE.length>60000"
state = {'gone': '/data/v38/lite.json'}
raw_hits, fails = [], []


def check(c, m):
    if not c:
        fails.append(m); print('FALLA:', m)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if RAW_RE.search(self.path):
            raw_hits.append(self.path); self.send_error(404); return
        if self.path.startswith(state['gone']):
            self.send_error(404); return
        super().do_GET()


def main():
    from playwright.sync_api import sync_playwright
    js = open(os.path.join(ROOT, 'app3d.js'), encoding='utf-8').read()
    check(f'const MAP_ONLY_NSHARD = {split.NSHARD};' in js, 'MAP_ONLY_NSHARD de app3d.js != NSHARD de split.py')
    items, prov, _ = split.load_items_with_provenance()
    order = [str(s['id']) for s, _ in items]
    partners = [i for i in order if prov[i][1] == split.MAP_ONLY_LICENSE]
    check(len(partners) > 0, 'no hay placas de socios')
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = 'http://127.0.0.1:%d/' % srv.server_address[1]
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN', '/usr/bin/google-chrome'), headless=True,
                                  args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage',
                                        '--host-resolver-rules=MAP *.workers.dev ~NOTFOUND'])
            ctx = b.new_context(viewport={'width': 1000, 'height': 700}, service_workers='block', locale='es-ES')
            ctx.route(re.compile(r'.*(kl-contador|workers\.dev).*'), lambda r: r.abort())
            errs = []
            for gone, label, want in (('/data/v38/lite.json', 'lite.json 404', order),
                                      ('/data/v38/', 'todo data/v38 404', [i for i in order if prov[i][1] != split.MAP_ONLY_LICENSE])):
                state['gone'] = gone
                pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.goto(base + 'index.html?intro=0&lang=es', wait_until='load', timeout=120000)
                pg.wait_for_function(FULL, timeout=240000)
                got = pg.evaluate("() => ({ids: DATA.map(s => String(s.id)), dl: downloadable().filter(isMapOnly).length})")
                check(got['ids'] == want, f'{label}: {len(got["ids"])} placas, se esperaban {len(want)} en el orden original')
                check(got['dl'] == 0, f'{label}: placas de socios descargables')
                print(f'  {label}: {len(got["ids"])} placas cargadas')
                pg.close()
            check(not errs, f'errores de página: {errs[:3]}')
            check(not raw_hits, f'se pidieron archivos de origen de socios: {raw_hits[:3]}')
            b.close()
    except Exception as e:
        check(False, f'prueba interrumpida: {str(e)[:400]}')
    finally:
        srv.shutdown(); srv.server_close()
    if fails:
        print(f'respaldo-lite-check: FALLA ({len(fails)})'); sys.exit(1)
    print('respaldo-lite-check: OK — con lite.json en 404 el 3D carga completo; sin data/v38 carga las fuentes abiertas')


if __name__ == '__main__':
    main()
