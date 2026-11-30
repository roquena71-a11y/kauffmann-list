#!/usr/bin/env python3
"""v40: cerrar la ficha (botón X 44×44, Escape, clic en el mapa vacío, segundo clic en la misma placa).
Bloquea kl-contador / workers.dev. No publica nada.
Uso: python3 tests/v40-panel-check.py http://127.0.0.1:PORT/ [OUTDIR]
Si se pasa OUTDIR, guarda capturas after-*.png."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1].rstrip('/') + '/'
OUT = sys.argv[2] if len(sys.argv) > 2 else None
SID = 'Q44430510'
ARGS = ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage']
VIEWS = [
    ('desktop-1280x800', {'width': 1280, 'height': 800}, False),
    ('desktop-1920x1080', {'width': 1920, 'height': 1080}, False),
    ('phone-412x915', {'width': 412, 'height': 915}, True),
]

async def block_counters(pg, seen):
    async def abort_h(route):
        seen.append(route.request.url)
        await route.abort()
    await pg.route(lambda u: 'kl-contador' in u or 'workers.dev' in u, abort_h)

PROBE = r"""() => {
  const d = document.querySelector('#detail');
  const btn = document.querySelector('#back');
  const br = btn ? btn.getBoundingClientRect() : null;
  const side = document.querySelector('#side');
  const cs = btn ? getComputedStyle(btn) : null;
  const active = document.activeElement && (document.activeElement.id || document.activeElement.tagName);
  return {
    detailHidden: !d || d.hidden,
    title: d && !d.hidden && d.querySelector('h2') ? d.querySelector('h2').textContent.trim() : null,
    selected: typeof selected === 'undefined' ? null : selected,
    hash: location.hash,
    hasFrame: !!(map.getSource('sel') && map.getSource('sel')._data && map.getSource('sel')._data.features && map.getSource('sel')._data.features.length),
    btn: btn ? {
      id: btn.id, className: btn.className, aria: btn.getAttribute('aria-label'), title: btn.getAttribute('title'),
      text: (btn.innerText||'').trim(),
      w: Math.round(br.width), h: Math.round(br.height),
      visible: br.width>0 && br.height>0 && cs.visibility!=='hidden' && cs.display!=='none',
      radius: cs.borderRadius
    } : null,
    sheet: side ? (side.dataset.sheet || null) : null,
    focus: active
  };
}"""

FIRE_EMPTY = r"""() => {
  const quiet = new Set(['glow','house-lights','sel-glow','bldg3d']);
  const w = map.getCanvas().clientWidth, h = map.getCanvas().clientHeight;
  const pts = [{x: 36, y: h - 48}, {x: 48, y: 48}, {x: w - 90, y: h - 80}, {x: Math.round(w*0.2), y: Math.round(h*0.8)}];
  for (const p of pts){
    let hit = [];
    try {
      const box = [[p.x-14, p.y-14],[p.x+14, p.y+14]];
      hit = map.queryRenderedFeatures(box).filter(f => f.layer && !quiet.has(f.layer.id) && f.layer.source !== 'openmaptiles' && f.layer.source !== 'eox');
    } catch (e) { continue; }
    if (hit.length) continue;
    map.fire('click', {point: p, lngLat: map.unproject([p.x, p.y]), originalEvent: {button: 0}});
    return p;
  }
  return null;
}"""

async def open_ficha(pg, sid=SID):
    await pg.goto(BASE + 'index.html?intro=0&lang=es#s=' + sid, wait_until='load', timeout=120000)
    await pg.wait_for_function(
        "(id) => typeof selected!=='undefined' && selected && document.querySelector('#detail') && !document.querySelector('#detail').hidden",
        arg=sid, timeout=180000)
    await pg.wait_for_timeout(300)

async def reopen(pg, sid=SID):
    await pg.evaluate("(id) => openStone(id, true)", sid)
    await pg.wait_for_function("id => selected===id && !document.querySelector('#detail').hidden", arg=sid, timeout=30000)
    await pg.wait_for_timeout(200)

async def check_view(b, name, vp, mobile, fails):
    ctx = await b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile,
                              service_workers='block', locale='es-ES', reduced_motion='reduce')
    pg = await ctx.new_page()
    blocked = []
    await block_counters(pg, blocked)
    try:
        await open_ficha(pg)
        st = await pg.evaluate(PROBE)
        btn = st.get('btn') or {}
        if not btn or btn.get('className') != 'detail-close' or btn.get('aria') != 'Cerrar':
            fails.append(f"{name}: close button missing or bad aria: {btn}")
        if not (btn and btn.get('w') >= 44 and btn.get('h') >= 44 and btn.get('visible')):
            fails.append(f"{name}: close button smaller than 44x44 or hidden: {btn}")
        if st['detailHidden'] or st['selected'] != SID:
            fails.append(f"{name}: ficha did not open: {st}")
        if OUT:
            os.makedirs(OUT, exist_ok=True)
            await pg.screenshot(path=os.path.join(OUT, f'after-{name}-open.png'), full_page=False)

        # X button closes and clears selection / gold frame / hash
        await pg.click('#back')
        await pg.wait_for_timeout(300)
        st2 = await pg.evaluate(PROBE)
        if not st2['detailHidden'] or st2['selected'] is not None or st2['hash']:
            fails.append(f"{name}: X did not close ficha: {st2}")
        if st2.get('hasFrame'):
            fails.append(f"{name}: gold frame still present after X: {st2}")
        if OUT:
            await pg.screenshot(path=os.path.join(OUT, f'after-{name}-closed.png'), full_page=False)

        # Escape closes
        await reopen(pg)
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(300)
        st3 = await pg.evaluate(PROBE)
        if not st3['detailHidden'] or st3['selected'] is not None:
            fails.append(f"{name}: Escape did not close ficha: {st3}")

        # empty map click closes
        await reopen(pg)
        pt = await pg.evaluate(FIRE_EMPTY)
        await pg.wait_for_timeout(300)
        st4 = await pg.evaluate(PROBE)
        if not st4['detailHidden'] or st4['selected'] is not None:
            fails.append(f"{name}: empty map click did not close (pt={pt}): {st4}")

        # right-button / ctrl click must NOT close (rotation gestures)
        await reopen(pg)
        await pg.evaluate("""() => {
          const c = map.getCanvas(), r = c.getBoundingClientRect();
          const p = {x: 40, y: Math.max(40, c.clientHeight - 60)};
          map.fire('click', {point: p, lngLat: map.unproject([p.x, p.y]), originalEvent: {button: 2}});
          map.fire('click', {point: p, lngLat: map.unproject([p.x, p.y]), originalEvent: {button: 0, ctrlKey: true}});
        }""")
        await pg.wait_for_timeout(200)
        stR = await pg.evaluate(PROBE)
        if stR['detailHidden'] or stR['selected'] != SID:
            fails.append(f"{name}: right/ctrl click closed the ficha (would break rotation): {stR}")

        # re-click same stone toggles closed; other id stays open / switches
        await pg.evaluate("(id) => clickStone(id)", SID)
        await pg.wait_for_timeout(300)
        st5 = await pg.evaluate(PROBE)
        if not st5['detailHidden'] or st5['selected'] is not None:
            fails.append(f"{name}: re-click same stone did not close: {st5}")
        await reopen(pg)
        await pg.evaluate("clickStone('__no_such_stone__')")  # unknown id: openStone returns, should stay
        # clickStone on another real nearby stone should switch, not close — pick a neighbor if possible
        other = await pg.evaluate("""(id) => {
          const s = byId.get(id); if (!s) return null;
          const near = VISIBLE.filter(x => x.id !== id && !x._aliasOf && Math.abs(x._dla-s._dla)<0.002 && Math.abs(x._dlo-s._dlo)<0.002);
          return near[0] ? near[0].id : null;
        }""", SID)
        if other:
            await pg.evaluate("(id) => clickStone(id)", other)
            await pg.wait_for_timeout(400)
            st6 = await pg.evaluate(PROBE)
            if st6['detailHidden'] or st6['selected'] == SID:
                fails.append(f"{name}: click on a different stone closed or kept the first: {st6} other={other}")

        # German aria-label
        await reopen(pg)
        await pg.evaluate("() => { const b=document.querySelector('.lang button[data-lang=de]'); if (b) b.click(); }")
        await pg.wait_for_timeout(400)
        aria = await pg.evaluate("document.querySelector('#back') && document.querySelector('#back').getAttribute('aria-label')")
        if aria != 'Schließen':
            fails.append(f"{name}: de aria-label was {aria!r}, expected 'Schließen'")
    except Exception as e:
        fails.append(f"{name}: exception {e!r}")
        if OUT:
            try:
                await pg.screenshot(path=os.path.join(OUT, f'after-{name}-error.png'), full_page=False)
            except Exception:
                pass
    finally:
        if blocked:
            fails.append(f"{name}: counter/workers.dev request reached the page: {blocked}")
        await ctx.close()
    print('checked', name, flush=True)

async def main():
    fails = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME_BIN', '/usr/bin/google-chrome'), headless=True, args=ARGS)
        for name, vp, mobile in VIEWS:
            await check_view(b, name, vp, mobile, fails)
        await b.close()
    if fails:
        print('FAIL v40 panel:')
        for f in fails:
            print(' -', f)
        return 1
    print('OK v40 panel: close X 44x44 aria-label Cerrar, Escape, empty-map click, re-click toggle, rotate clicks ignored, in 1280x800 / 1920x1080 / 412x915')
    return 0

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
