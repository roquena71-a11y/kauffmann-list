"""Auditoría C v49 (independiente): carga, WCAG 2.2 AA y RGPD.
Lee los registros de los tests ejecutados aparte (_v49/auditoria/c/*.log) y comprueba en el navegador:
hosts externos, cookies, almacenamiento, rastreadores en el código servido. Nunca contacta kl-contador ni *.workers.dev (bloqueados)."""
import asyncio, json, re, sys
from pathlib import Path
from urllib.parse import urlparse
from playwright.async_api import async_playwright
R = Path(__file__).resolve().parents[2]
BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8981/').rstrip('/') + '/'
ok = fail = 0
def chk(c, msg):
    global ok, fail
    if c: ok += 1; print('OK   ', msg)
    else: fail += 1; print('FALLA', msg)
C = R / '_v49' / 'auditoria' / 'c'
v23 = (C / 'v23-ux-perf.log').read_text()
m = re.search(r'fcp=(\d+)ms dcl=(\d+)ms overview=(\d+)ms overlays=(\d+)ms', v23)
chk(m is not None, 'v23: medición de carga presente')
if m:
    fcp, dcl, ov, ovl = map(int, m.groups())
    chk(ov <= 8500, f'overview {ov} ms <= 8500 ms (4G 20 Mbps, CPU x2, 412x915)')
    chk(ovl <= 11500, f'overlays {ovl} ms <= 11500 ms')
    print(f'      fcp={fcp} ms dcl={dcl} ms')
chk('OK v23 UX' in v23 and 'axe 0' in v23, 'v23 UX (vista inicial, hoja, brújula axe 0) OK')
chk((C / 'axe.log').read_text().strip().endswith('axe-pages-check: OK'), 'axe WCAG 2.2 AA en todas las páginas publicadas: 0 violaciones')
chk('noscript-check: OK' in (C / 'noscript.log').read_text(), 'sin JavaScript: contenido y enlaces OK')
TRACK = re.compile(r'google-analytics|googletagmanager|gtag\(|doubleclick|facebook\.net|fbq\(|hotjar|matomo|plausible|clarity\.ms|segment\.io|mixpanel|sentry\.io|newrelic|cloudflareinsights', re.I)
hits = []
for p in ['index.html', 'app3d.js', '2d/app.js', '2d/index.html', 'sw.js'] + [str(x.relative_to(R)) for x in R.glob('*.js')]:
    f = R / p
    if f.exists() and TRACK.search(f.read_text(errors='ignore')): hits.append(p)
chk(not hits, f'sin rastreadores en el código servido {hits}')
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'])
        for name, vp, mob in (('escritorio', {'width': 1366, 'height': 800}, False), ('telefono', {'width': 412, 'height': 915}, True)):
            ctx = await b.new_context(viewport=vp, is_mobile=mob, has_touch=mob, service_workers='block', locale='de-DE')
            hosts = set(); blocked = []
            async def route(r):
                u = r.request.url
                if 'kl-contador' in u or 'workers.dev' in u: blocked.append(u); await r.abort(); return
                await r.continue_()
            await ctx.route('**/*', route)
            pg = await ctx.new_page()
            pg.on('request', lambda q: hosts.add(urlparse(q.url).hostname))
            await pg.goto(BASE + 'index.html?intro=0', wait_until='load', timeout=120000)
            await pg.wait_for_timeout(15000)
            await pg.evaluate("()=>{ if (window.map && map.jumpTo) map.jumpTo({center:[10.1355,54.3233], zoom:18}); }")
            await pg.wait_for_timeout(8000)
            ext = sorted(h for h in hosts if h and h not in ('127.0.0.1', 'localhost'))
            chk(set(ext) <= {'tiles.openfreemap.org'}, f'{name}: hosts externos = {ext}')
            ck = await ctx.cookies()
            chk(len(ck) == 0, f'{name}: cookies = {len(ck)}')
            ls = await pg.evaluate("()=>Object.keys(localStorage)")
            print(f'      {name}: claves localStorage = {ls}')
            chk(all(not re.search(r'uid|track|client.?id|_ga', k, re.I) for k in ls), f'{name}: localStorage sin identificadores')
            await ctx.close()
        await b.close()
asyncio.run(main())
print(f'\nRESUMEN C: {ok} OK, {fail} FALLAS')
sys.exit(1 if fail else 0)
