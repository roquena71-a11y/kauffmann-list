#!/usr/bin/env python3
"""v63 (auditoría B1): actualización real con el SERVICE WORKER ACTIVO.
  1. instala en Chrome el service worker de v62 (árbol de f92bade18, leído de git) en un puerto propio y abre el 2D bajo él
  2. el mismo origen pasa a servir el artefacto nuevo (lista blanca y exclusiones leídas de .github/workflows/publicar.yml)
  3. el 2D, el 3D con ?tiles=0 y el 3D por teselas (→ loadFull) cargan todas las placas (103.615 en v63) sin error,
     con el JS de la versión nueva y la caché de v62 borrada
Uso: sw-actualizacion-check.py [DIR_ARTEFACTO]   (por defecto, el árbol de trabajo filtrado como publicar.yml)
Sin playwright, Chrome o el commit de v62 FALLA."""
import fnmatch, http.server, json, mimetypes, os, re, subprocess, sys, threading, time, urllib.parse

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OLD_REV, OLD_V, MIN_TOTAL = 'f92bade18ea324cd67d61c7abf49cd4fde40a382', 62, 103615
RAW_RE = re.compile(r'data/(hamburg|muenchen|wiensde|leipzigab)-added-[^/]*\.json')
FULL = "typeof DATA!=='undefined' && !TILEMODE && DATA.length>60000 && window.KLAlign && KLAlign.ready && VISIBLE.length>60000"
mimetypes.add_type('text/javascript', '.js'); mimetypes.add_type('application/manifest+json', '.webmanifest')
fails = []
state = {'new': False, 'dir': None}
new_raw = []


def check(c, m):
    if not c:
        fails.append(m); print('FALLA:', m)
    return c


class GitTree:
    def __init__(self, rev):
        out = subprocess.run(['git', '-C', ROOT, 'ls-tree', '-r', '-z', rev], capture_output=True, check=True).stdout
        self.blobs = {}
        for e in out.split(b'\0'):
            if e:
                meta, path = e.split(b'\t', 1)
                _, typ, sha = meta.split()
                if typ == b'blob':
                    self.blobs[path.decode()] = sha
        self.p = subprocess.Popen(['git', '-C', ROOT, 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.lock = threading.Lock()

    def get(self, rel):
        sha = self.blobs.get(rel)
        if sha:
            with self.lock:
                self.p.stdin.write(sha + b'\n'); self.p.stdin.flush()
                n = int(self.p.stdout.readline().split()[2])
                data = self.p.stdout.read(n); self.p.stdout.read(1)
            return data
        # datos generados que no están en git (parte de api/, .well-known): solo si tampoco están en HEAD
        if rel.startswith(('api/', '.well-known/', 'data/search/')):
            return disk(ROOT, rel)
        return None


def disk(root, rel):
    p = os.path.join(root, rel)
    if not os.path.isfile(p):
        return None
    with open(p, 'rb') as fh:
        return fh.read()


def whitelist():
    y = open(os.path.join(ROOT, '.github/workflows/publicar.yml'), encoding='utf-8').read()
    step = y.split('rm -rf _site', 1)[1].split('- uses:', 1)[0].replace('\\\n', ' ')
    files = set(re.search(r'for f in (.*?); do', step).group(1).split())
    dirs = set(re.search(r'for d in (.*?); do', step).group(1).split()) | {'data'}
    excl = re.findall(r"--exclude '([^']+)'", step)
    assert 'app3d.js' in files and '2d' in dirs and len(excl) > 1
    return files, dirs, excl


def published(rel):
    files, dirs, excl = WL
    parts = rel.split('/')
    if len(parts) == 1:
        return rel in files
    return parts[0] in dirs and not any(fnmatch.fnmatch(x, e) for x in parts for e in excl)


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_GET(self):
        rel = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).lstrip('/')
        if rel == '' or rel.endswith('/'):
            rel += 'index.html'
        body = None
        if '..' not in rel.split('/'):
            if state['new']:
                if RAW_RE.search(rel):
                    new_raw.append(rel)
                body = disk(state['dir'], rel) if state['dir'] else (disk(ROOT, rel) if published(rel) else None)
            else:
                body = OLD.get(rel)
        self.send_response(404 if body is None else 200)
        body = body if body is not None else b'404'
        self.send_header('Content-Type', mimetypes.guess_type(rel)[0] or 'application/octet-stream')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass


def wait(pg, cond, arg=None, timeout=180):
    """Espera tolerante a la recarga que provoca la activación del service worker nuevo."""
    end, last = time.time() + timeout, ''
    while time.time() < end:
        try:
            if pg.evaluate(cond, arg):
                return True
        except Exception as e:
            last = str(e)[:150]
        pg.wait_for_timeout(300)
    raise TimeoutError(f'no se cumplió: {cond} {last}')


SW_READY = """async v => { const r = await navigator.serviceWorker.getRegistration('/');
  if (!r || !r.active || r.active.state !== 'activated' || r.installing || r.waiting) return false;
  const k = await caches.keys(); return k.length === 1 && k[0] === 'kauffmann-v' + v + '-pages' && !!navigator.serviceWorker.controller; }"""
RUNS = """([f, v]) => [...document.scripts].some(s => s.src.endsWith(f + '?v=' + v))"""


def run(base, v, total):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME_BIN', '/usr/bin/google-chrome'), headless=True,
                              args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage',
                                    '--host-resolver-rules=MAP *.workers.dev ~NOTFOUND'])
        try:
            ctx = b.new_context(viewport={'width': 1000, 'height': 700}, service_workers='allow', locale='es-ES')
            errs = []

            def page(url, watch=True):
                pg = ctx.new_page()
                if watch:
                    pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.goto(base + url, wait_until='domcontentloaded', timeout=120000)
                return pg

            # 1. visitante de v62
            pg = page('index.html?intro=0&lang=es', False)
            wait(pg, SW_READY, OLD_V)
            pg.goto(base + '2d/index.html', wait_until='load', timeout=120000)
            wait(pg, RUNS, ['app.js', OLD_V])
            wait(pg, "typeof DATA!=='undefined' && DATA.length>60000 && !!navigator.serviceWorker.controller")
            print(f'  v{OLD_V} ({OLD_REV[:9]}): service worker activo, 2D con {pg.evaluate("DATA.length")} placas')
            pg.close()

            # 2. mismo origen, artefacto nuevo. La primera visita es al 2D, todavía bajo el SW de v62.
            state['new'] = True
            pg = page('2d/index.html')
            wait(pg, "typeof DATA!=='undefined' && DATA.length>0 && cluster.getLayers().length>=DATA.length")
            n = pg.evaluate("DATA.length")
            check(n == total, f'2D primera visita: {n} placas')
            check(pg.evaluate(RUNS, ['app.js', v]), f'2D primera visita: no ejecuta app.js?v={v}')
            print(f'  2D primera visita tras publicar: {n} placas (app.js?v={v})')
            pg.close()

            # 3D ?tiles=0: activa el SW nuevo
            pg = page('index.html?tiles=0&intro=0&lang=es')
            wait(pg, SW_READY, v, 120)
            pg.wait_for_timeout(3000)   # recarga única tras la actualización
            wait(pg, f"() => ({FULL})", None, 240)
            n = pg.evaluate("DATA.length")
            check(n == total, f'3D ?tiles=0: {n} placas')
            check(pg.evaluate(RUNS, ['app3d.js', v]), f'3D: no ejecuta app3d.js?v={v}')
            check(pg.evaluate("typeof mapOnlyStones === 'function'"), '3D: se ejecuta el JS antiguo')
            print(f'  3D ?tiles=0: {n} placas; caché {pg.evaluate("caches.keys()")}')
            pg.close()

            pg = page('2d/index.html')
            wait(pg, "() => typeof DATA!=='undefined' && DATA.length>0 && cluster.getLayers().length>=DATA.length")
            n = pg.evaluate("DATA.length")
            check(n == total and pg.evaluate("!!navigator.serviceWorker.controller"), f'2D bajo v{v}: {n} placas')
            check('No se pudieron' not in pg.evaluate("document.querySelector('#status').textContent"), '2D: mensaje de error')
            print(f'  2D bajo el SW v{v}: {n} placas')
            pg.close()

            pg = page('index.html?intro=0&lang=es')
            wait(pg, "() => !!window.KL_OV && TILEMODE && !!navigator.serviceWorker.controller")
            nd = pg.evaluate("KL_OV.ndata")
            check(nd == total, f'3D teselas: resumen con {nd} placas')
            pg.evaluate("() => ensureFull()")
            wait(pg, f"() => ({FULL})", None, 240)
            n = pg.evaluate("DATA.length")
            check(n == total, f'3D teselas → loadFull: {n} placas')
            print(f'  3D por teselas: resumen {nd}, tras loadFull() {n} placas')
            pg.close()
            check(not errs, f'errores de página: {errs[:3]}')
            check(not new_raw, f'peticiones a archivos de origen de socios: {new_raw[:3]}')
        finally:
            b.close()


def main():
    global OLD, WL
    v = json.load(open(os.path.join(ROOT, 'tests/app-version.json')))['version']
    total = json.load(open(os.path.join(ROOT, 'data/v38/lite.json'), encoding='utf-8'))['ndata']
    check(total >= MIN_TOTAL, f'{total} placas (< {MIN_TOTAL})')
    state['dir'] = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
    OLD, WL = GitTree(OLD_REV), whitelist()
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        run('http://127.0.0.1:%d/' % srv.server_address[1], v, total)
    except Exception as e:
        check(False, f'prueba interrumpida: {str(e)[:400]}')
    finally:
        srv.shutdown(); srv.server_close(); OLD.p.kill()
    if fails:
        print(f'sw-actualizacion-check: FALLA ({len(fails)})'); sys.exit(1)
    print(f'sw-actualizacion-check: OK — v{OLD_V} → v{v} con service worker activo; 2D y 3D cargan {total} placas sin error')


if __name__ == '__main__':
    main()
