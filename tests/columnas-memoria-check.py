"""Regresión (auditoría v48, hallazgo 26): en la carga completa (?tiles=0, la misma que usa «Recordar»), elegir una placa
desde la vista general metía ~100 000 placas (borde, cara y surcos) en tres fuentes geojson, y la caché de polígonos crecía
con cada ciudad visitada: más de 1 GB de memoria JS tras unas decenas de fichas y la pestaña acababa en «Target crashed».
Comprueba: (1) por debajo del zoom de placa ninguna fuente de placa recibe más que la placa elegida; (2) tras visitar 60 placas
repartidas por todo el mapa la caché de polígonos no pasa de su tope.
Uso: python3 tests/columnas-memoria-check.py http://127.0.0.1:8899/   (necesita playwright y Chrome; no publica nada)"""
import sys
from playwright.sync_api import sync_playwright
url = sys.argv[1]
HOOK = """()=>{ window.__colLog = [];
  const oa = map.addSource.bind(map);
  map.addSource = (id, o) => { if (id.startsWith('col') && o && o.data && o.data.features) __colLog.push([id, o.data.features.length, map.getZoom()]); return oa(id, o); };
  const tm = map.style.tileManagers || map.style.sourceCaches || {};
  const g = Object.values(tm).map(t => (t._source || (t.getSource && t.getSource()))).find(s => s && s.type === 'geojson');
  const P = Object.getPrototypeOf(g), os = P.setData;
  P.setData = function(d){ if (this.id && this.id.startsWith('col') && d && d.features) __colLog.push([this.id, d.features.length, map.getZoom()]); return os.apply(this, arguments); };
}"""
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    c = b.new_context(viewport={'width': 1280, 'height': 800}, service_workers='block')
    pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*workers.dev/**', lambda r: r.abort())   # nunca al contador
    pg.goto(url + 'index.html?tiles=0&intro=0', wait_until='domcontentloaded', timeout=180000)
    pg.wait_for_function("typeof VISIBLE !== 'undefined' && VISIBLE.length > 70000 && window.map && map.loaded && map.loaded() && window.KLCols", timeout=300000)
    pg.wait_for_timeout(1500)
    pg.evaluate(HOOK)
    ids = pg.evaluate("VISIBLE.filter((s, i) => i % 1600 === 0).slice(0, 60).map(s => s.id)")
    assert len(ids) >= 50, len(ids)
    pg.evaluate("async (ids) => { window.reduceMotion = true; for (const id of ids){ openStone(id); await new Promise(r => setTimeout(r, 150)); } }", ids)
    pg.wait_for_timeout(1500)
    log = pg.evaluate('__colLog')
    PLACA = pg.evaluate('KLCols.PLACA_MINZOOM')
    big_low = [l for l in log if l[0] != 'col-0.6-0.18' and l[2] < PLACA - 0.4 and l[1] > 2]
    assert log, 'no se montaron columnas'
    assert not big_low, ('placas montadas por debajo de su zoom', big_low[:4])
    st = pg.evaluate('KLCols.stats()')
    # tope de la caché + lo que puede añadir una sola llamada (una vista de calle densa)
    assert st['featCached'] <= st['featCacheMax'] + 20000, st
    assert not errs, errs
    b.close()
print('columnas-memoria-check: OK (%d montajes, caché %d/%d)' % (len(log), st['featCached'], st['featCacheMax']))
