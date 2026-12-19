#!/usr/bin/env python3
"""v40: cerrar la ficha y colapsar el panel (X 44×44, pestaña dorada, Escape, mapa vacío, segundo clic).
Bloquea kl-contador / workers.dev. No publica nada.
Uso: python3 tests/v40-panel-check.py http://127.0.0.1:PORT/ [OUTDIR]
Si se pasa OUTDIR, guarda capturas after-*.png y collapse-*.png."""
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
  const tab = document.querySelector('#panelTab');
  const handle = document.querySelector('#sheetHandle');
  const side = document.querySelector('#side');
  const mapEl = document.querySelector('#map');
  const br = btn ? btn.getBoundingClientRect() : null;
  const tr = tab ? tab.getBoundingClientRect() : null;
  const hr = handle ? handle.getBoundingClientRect() : null;
  const sr = side ? side.getBoundingClientRect() : null;
  const mr = mapEl ? mapEl.getBoundingClientRect() : null;
  const cs = btn ? getComputedStyle(btn) : null;
  const tcs = tab ? getComputedStyle(tab) : null;
  const vis = (el, r, style) => !!(el && r && r.width>0 && r.height>0 && style && style.visibility!=='hidden' && style.display!=='none' && r.right>0 && r.bottom>0);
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
      visible: vis(btn, br, cs),
      radius: cs.borderRadius
    } : null,
    tab: tab ? {
      hidden: !!tab.hidden, aria: tab.getAttribute('aria-label'), expanded: tab.getAttribute('aria-expanded'),
      controls: tab.getAttribute('aria-controls'),
      w: Math.round(tr.width), h: Math.round(tr.height), visible: vis(tab, tr, tcs) && !tab.hidden,
      x: Math.round(tr.left), y: Math.round(tr.top)
    } : null,
    handle: handle ? {
      aria: handle.getAttribute('aria-label'),
      w: Math.round(hr.width), h: Math.round(hr.height),
      visible: hr.width>0 && hr.height>0 && getComputedStyle(handle).display!=='none'
    } : null,
    tip: (() => { const t = document.getElementById('stoneTip'); return t ? {hidden: !!t.hidden, text: t.hidden ? null : (t.textContent||'').trim()} : {hidden: true, text: null}; })(),
    side: side ? {w: Math.round(sr.width), h: Math.round(sr.height), left: Math.round(sr.left), right: Math.round(sr.right),
                  collapsed: document.documentElement.classList.contains('panel-collapsed') || side.classList.contains('panel-collapsed'),
                  ariaHidden: side.getAttribute('aria-hidden'),
                  inert: !!side.inert} : null,
    mapW: mr ? Math.round(mr.width) : null,
    canvasW: map.getCanvas() ? map.getCanvas().clientWidth : null,
    sheet: side ? (side.dataset.sheet || null) : null,
    panelOpen: !!(window.KLUI && KLUI.panelOpen),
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


LIFT_JS = r"""() => {
  if (window.KLCols && KLCols.finish) KLCols.finish();
  const src = map.getSource('sel');
  const data = (src && src.serialize && src.serialize().data) || (src && src._data) || {features:[]};
  const hs = (data.features || []).map(f => f.properties && f.properties.h).filter(h => h != null);
  const top = (window.KLCols && KLCols.topOf && selected) ? KLCols.topOf(selected) : null;
  const lift = (typeof SEL_LIFT === 'number') ? SEL_LIFT : (window.KLCols && KLCols.SEL_LIFT);
  const gold = map.getLayer('sel') ? map.getPaintProperty('sel', 'fill-extrusion-color') : null;
  const baseExpr = map.getLayer('stones') ? map.getPaintProperty('stones', 'fill-extrusion-base') : null;
  const heightExpr = map.getLayer('stones') ? map.getPaintProperty('stones', 'fill-extrusion-height') : null;
  const baseStr = JSON.stringify(baseExpr);
  const heightStr = JSON.stringify(heightExpr);
  const selTok = selected ? JSON.stringify(String(selected)) : null;
  return {hs, top, lift, gold, sel: selected, zoom: map.getZoom(),
          shaftBaseHasSel: !!(selTok && baseStr && baseStr.includes(selTok)),
          shaftHeightHasSel: !!(selTok && heightStr && heightStr.includes(selTok)),
          shaftBase: baseExpr};
}"""

GESTURE_SETUP = r"""() => {
  const canvas = map.getCanvas();
  const r = canvas.getBoundingClientRect();
  return {cx: r.left + r.width * 0.62, cy: r.top + r.height * 0.55, w: r.width, h: r.height};
}"""

SETTLE_JS = r"""() => new Promise(res => {
  let last = map.getZoom(), same = 0; const t0 = performance.now();
  const tick = () => { const z = map.getZoom();
    same = (Math.abs(z - last) < 1e-6 && !map.isMoving()) ? same + 1 : 0; last = z;
    if (same >= 3 || performance.now() - t0 > 3000) res(); else requestAnimationFrame(tick); };
  requestAnimationFrame(tick); })"""

FIRE_TOUCH = r"""([type, pts]) => {
  const el = map.getCanvasContainer();
  const canvas = map.getCanvas();
  const touches = pts.map(([id,x,y]) => new Touch({identifier:id, target:canvas, clientX:x, clientY:y, pageX:x, pageY:y, screenX:x, screenY:y, force:1}));
  el.dispatchEvent(new TouchEvent(type, {bubbles:true, cancelable:true, touches, targetTouches:touches, changedTouches:touches, view:window}));
}"""

async def check_lift(pg, name, fails):
    await pg.evaluate("() => { if (window.KLCols && KLCols.finish) KLCols.finish(); }")
    await pg.wait_for_timeout(200)
    st = await pg.evaluate(LIFT_JS)
    if st.get('lift') != 1:
        fails.append(f"{name}: SEL_LIFT was {st.get('lift')}, expected 1")
    hs = st.get('hs') or []
    if not hs or abs(max(hs) - 17.5) > 0.05:
        fails.append(f"{name}: selected frame height {hs} (expected 17.5)")
    if st.get('top') is not None and abs(st['top'] - 17.42) > 0.2:
        fails.append(f"{name}: selected plaque top {st.get('top')} (expected ~17.42)")
    col = st.get('gold')
    if col and 'fff3c4' in str(col).lower():
        fails.append(f"{name}: selected column color is pale: {col}")
    if st.get('shaftBaseHasSel'):
        fails.append(f"{name}: lift was added to the shaft base (column would float): {st.get('shaftBase')}")
    if selected_ok := st.get('sel'):
        if not st.get('shaftHeightHasSel'):
            fails.append(f"{name}: selected shaft height is missing the +1 m lift")


async def check_gestures(pg, name, mobile, fails):
    # settle the camera so synthetic events hit the map, not a flying animation
    await pg.evaluate("""() => {
      if (window.KLCols && KLCols.finish) KLCols.finish();
      map.stop();
    }""")
    await pg.wait_for_timeout(200)
    # left-drag pans, does not rotate (desktop mouse)
    if not mobile:
        b0, c0 = await pg.evaluate("() => [map.getBearing(), [map.getCenter().lng, map.getCenter().lat]]")
        canvas = pg.locator('.maplibregl-canvas').first
        box = await canvas.bounding_box()
        x = box['x'] + box['width'] * 0.65
        y = box['y'] + box['height'] * 0.60
        await pg.mouse.move(x, y)
        await pg.mouse.down()
        await pg.mouse.move(x + 90, y, steps=8)
        await pg.mouse.up()
        await pg.wait_for_timeout(200)
        b1, c1 = await pg.evaluate("() => [map.getBearing(), [map.getCenter().lng, map.getCenter().lat]]")
        if abs(b1 - b0) > 0.8:
            fails.append(f"{name}: left-drag changed bearing {b0} -> {b1} (should pan only)")
        if abs(c1[0] - c0[0]) < 1e-7 and abs(c1[1] - c0[1]) < 1e-7:
            fails.append(f"{name}: left-drag did not pan the map (center stayed {c0})")

    pos = await pg.evaluate(GESTURE_SETUP)
    cx, cy = pos['cx'], pos['cy']
    g = {}

    b0 = await pg.evaluate("() => map.getBearing()")
    await pg.evaluate(FIRE_TOUCH, ['touchstart', [[1, cx-40, cy], [2, cx+40, cy]]])
    await pg.evaluate(FIRE_TOUCH, ['touchmove', [[1, cx, cy-40], [2, cx, cy+40]]])
    await pg.evaluate(FIRE_TOUCH, ['touchend', []])
    await pg.wait_for_timeout(80)
    b1 = await pg.evaluate("() => map.getBearing()")
    g['twist'] = {'start': b0, 'end': b1, 'd': b1 - b0}

    # two-finger pan: both fingers +80 px right, same angle — must not rotate
    bp = await pg.evaluate("() => map.getBearing()")
    await pg.evaluate(FIRE_TOUCH, ['touchstart', [[5, cx-40, cy], [6, cx+40, cy]]])
    await pg.evaluate(FIRE_TOUCH, ['touchmove', [[5, cx-40+80, cy], [6, cx+40+80, cy]]])
    await pg.evaluate(FIRE_TOUCH, ['touchend', []])
    await pg.wait_for_timeout(80)
    bpe = await pg.evaluate("() => map.getBearing()")
    g['twoFingerPan'] = {'start': bp, 'end': bpe, 'd': bpe - bp}

    z0, bp0 = await pg.evaluate("() => [map.getZoom(), map.getBearing()]")
    await pg.evaluate(FIRE_TOUCH, ['touchstart', [[3, cx-30, cy], [4, cx+30, cy]]])
    await pg.evaluate(FIRE_TOUCH, ['touchmove', [[3, cx-90, cy], [4, cx+90, cy]]])
    await pg.wait_for_timeout(400)
    z1, bp1 = await pg.evaluate("() => [map.getZoom(), map.getBearing()]")
    await pg.evaluate(FIRE_TOUCH, ['touchend', []])
    g['pinch'] = {'z0': z0, 'z1': z1, 'b0': bp0, 'b1': bp1, 'canvas': [pos.get('w'), pos.get('h')]}

    b2 = await pg.evaluate("() => map.getBearing()")
    await pg.evaluate("""([cx,cy]) => {
      map.getCanvasContainer().dispatchEvent(new WheelEvent('wheel', {bubbles:true, cancelable:true, deltaX:80, deltaY:0, deltaMode:0, shiftKey:true, ctrlKey:false, clientX:cx, clientY:cy}));
    }""", [cx, cy])
    b2e = await pg.evaluate("() => map.getBearing()")
    g['shiftWheel'] = {'start': b2, 'end': b2e, 'd': b2e - b2}

    b3, z3, c3 = await pg.evaluate("() => [map.getBearing(), map.getZoom(), [map.getCenter().lng, map.getCenter().lat]]")
    await pg.evaluate("""([cx,cy]) => {
      map.getCanvasContainer().dispatchEvent(new WheelEvent('wheel', {bubbles:true, cancelable:true, deltaX:80, deltaY:0, deltaMode:0, shiftKey:false, ctrlKey:false, clientX:cx, clientY:cy}));
    }""", [cx, cy])
    b3e, z3e, c3e = await pg.evaluate("() => [map.getBearing(), map.getZoom(), [map.getCenter().lng, map.getCenter().lat]]")
    g['plainWheel'] = {'start': b3, 'end': b3e, 'd': b3e - b3, 'z0': z3, 'z1': z3e, 'c0': c3, 'c1': c3e}

    bV, zV = await pg.evaluate("() => [map.getBearing(), map.getZoom()]")
    await pg.evaluate("""([cx,cy]) => {
      map.getCanvasContainer().dispatchEvent(new WheelEvent('wheel', {bubbles:true, cancelable:true, deltaX:0, deltaY:80, deltaMode:0, shiftKey:false, ctrlKey:false, clientX:cx, clientY:cy}));
    }""", [cx, cy])
    bVe, zVe = await pg.evaluate("() => [map.getBearing(), map.getZoom()]")
    g['vertWheel'] = {'start': bV, 'end': bVe, 'd': bVe - bV, 'z0': zV, 'z1': zVe}

    zC, bC = await pg.evaluate("() => [map.getZoom(), map.getBearing()]")
    canvas = pg.locator('.maplibregl-canvas').first
    cbox = await canvas.bounding_box()
    await pg.mouse.move(cbox['x'] + cbox['width'] * 0.5, cbox['y'] + cbox['height'] * 0.5)
    await pg.keyboard.down('Control')
    await pg.mouse.wheel(0, -120)
    await pg.keyboard.up('Control')
    await pg.wait_for_timeout(200)
    # v54: MapLibre eases the wheel zoom over several frames; under CPU load +200 ms caught it mid-animation
    # (dz 0.0495 at +200 ms, 0.057 once settled; also seen on v53). Wait for the camera to settle (zoom stable
    # 3 frames and not moving, max 3 s). The thresholds below are unchanged.
    await pg.evaluate(SETTLE_JS)
    zCe, bCe = await pg.evaluate("() => [map.getZoom(), map.getBearing()]")
    g['ctrlWheel'] = {'z0': zC, 'z1': zCe, 'dz': zCe - zC, 'b0': bC, 'b1': bCe}

    b4 = await pg.evaluate("() => map.getBearing()")
    safari = await pg.evaluate("""() => {
      const el = map.getCanvasContainer();
      const start = map.getBearing();
      el.dispatchEvent(new Event('gesturestart', {bubbles:true, cancelable:true}));
      const ev2 = new Event('gesturechange', {bubbles:true, cancelable:true});
      ev2.rotation = 20; ev2.scale = 1;
      el.dispatchEvent(ev2);
      return {start, end: map.getBearing(), d: map.getBearing()-start,
              desktop: !window.matchMedia || matchMedia('(hover: hover) and (pointer: fine)').matches};
    }""")
    g['safari'] = safari

    # clockwise fingers (horizontal pair → A up, B down) must yield about -90° (map follows the fingers)
    twist_err = abs(((g['twist']['d'] + 90) + 180) % 360 - 180)
    if twist_err > 8:
        fails.append(f"{name}: clockwise two-finger twist should turn bearing about -90° (map follows fingers): {g['twist']}")
    if abs(g['twoFingerPan']['d']) > 0.8:
        fails.append(f"{name}: two-finger pan (no angle change) rotated the map: {g['twoFingerPan']}")
    if g['pinch']['z1'] <= g['pinch']['z0'] + 0.05:
        fails.append(f"{name}: two-finger pinch did not zoom: {g['pinch']}")
    if abs(g['pinch']['b1'] - g['pinch']['b0']) > 8:
        fails.append(f"{name}: pinch also twisted the bearing: {g['pinch']}")
    if abs(g['shiftWheel']['d']) < 5:
        fails.append(f"{name}: Shift+horizontal wheel did not rotate: {g['shiftWheel']}")
    if abs(g['plainWheel']['d']) < 5:
        fails.append(f"{name}: unshifted horizontal trackpad wheel did not rotate: {g['plainWheel']}")
    if abs(g['plainWheel']['c1'][0] - g['plainWheel']['c0'][0]) > 1e-5 or abs(g['plainWheel']['c1'][1] - g['plainWheel']['c0'][1]) > 1e-5:
        fails.append(f"{name}: horizontal trackpad wheel panned the map (should only rotate): {g['plainWheel']}")
    if abs(g['vertWheel']['d']) > 0.8:
        fails.append(f"{name}: vertical wheel rotated the map: {g['vertWheel']}")
    if abs(g['ctrlWheel']['z1'] - g['ctrlWheel']['z0']) < 0.05:
        fails.append(f"{name}: ctrl+wheel did not zoom: {g['ctrlWheel']}")
    if abs(g['ctrlWheel']['b1'] - g['ctrlWheel']['b0']) > 8:
        fails.append(f"{name}: ctrl+wheel also rotated the bearing: {g['ctrlWheel']}")
    # Safari gesture handler is desktop-only (fine pointer). Headless Chrome is treated as desktop.
    if (not mobile) and abs(g['safari']['d']) < 10 and g['safari'].get('desktop'):
        fails.append(f"{name}: Safari gesturechange rotation was not applied: {g['safari']}")



def tip_showing(st):
    tip = (st or {}).get('tip') if isinstance(st, dict) and 'tip' in (st or {}) else st
    return bool(tip) and not tip.get('hidden') and bool(tip.get('text'))


async def tip_state(pg):
    return await pg.evaluate("""() => {
      const t = document.getElementById('stoneTip');
      return t ? {hidden: !!t.hidden, text: t.hidden ? null : (t.textContent||'').trim()} : {hidden: true, text: null};
    }""")


async def real_empty_map_click(pg):
    pos = await pg.evaluate("""() => {
      const quiet = new Set(['glow','house-lights','sel-glow','bldg3d']);
      const canvas = map.getCanvas();
      const r = canvas.getBoundingClientRect();
      const w = canvas.clientWidth, h = canvas.clientHeight;
      const side = document.getElementById('side');
      const sr = side ? side.getBoundingClientRect() : null;
      const pts = [];
      for (const x of [0.35, 0.5, 0.65, 0.78, 0.22])
        for (const y of [0.28, 0.42, 0.18, 0.55])
          pts.push({x: Math.round(w * x), y: Math.round(h * y)});
      for (const p of pts){
        const cx = r.left + p.x, cy = r.top + p.y;
        if (sr && cx >= sr.left && cx <= sr.right && cy >= sr.top && cy <= sr.bottom) continue;
        const el = document.elementFromPoint(cx, cy);
        if (!el || !el.closest('#map, .maplibregl-canvas-container, .maplibregl-canvas')) continue;
        if (el.closest('button, a, .maplibregl-ctrl, .basemaps, #panelTab, #sheetHandle, .side')) continue;
        let hit = [];
        try {
          const box = [[p.x-16, p.y-16],[p.x+16, p.y+16]];
          hit = map.queryRenderedFeatures(box).filter(f => f.layer && !quiet.has(f.layer.id) && f.layer.source !== 'openmaptiles' && f.layer.source !== 'eox');
        } catch (e) { continue; }
        if (hit.length) continue;
        return {x: cx, y: cy};
      }
      return null;
    }""")
    if not pos:
        return None
    await pg.mouse.click(pos['x'], pos['y'])
    return pos


async def real_click_selected_stone(pg):
    # Put the selected column in view, then click a pixel that really belongs to it.
    await pg.evaluate("""() => {
      const s = byId.get(selected); if (!s || !map) return;
      if (window.KLCols && KLCols.finish) KLCols.finish();
      map.stop();
      // Vista de arriba: las columnas del mismo grupo no se tapan unas a otras.
      map.jumpTo({center:[s._dlo, s._dla], zoom: 18.4, pitch: 0, bearing: 0});
    }""")
    await pg.wait_for_timeout(300)
    pos = await pg.evaluate("""() => {
      const id = selected; const s = byId.get(id); if (!s || !map) return null;
      const layers = ['stones','stones-1','stones-2','stones-3','stones-4','stones-grooves'].filter(l => map.getLayer(l));
      const c = map.getCanvas().getBoundingClientRect();
      const p = map.project([s._dlo, s._dla]);
      const mpp = 156543.03392 * Math.cos(s._dla * Math.PI/180) / Math.pow(2, map.getZoom());
      const h = (typeof COL_H === 'number' ? COL_H : 16) + ((typeof SEL_LIFT === 'number' ? SEL_LIFT : 1) * 0.45);
      const dy = (h / mpp) * Math.sin(map.getPitch() * Math.PI/180);
      const seeds = [];
      for (const k of [0.25, 0.4, 0.55, 0.15, 0.7, 0])
        seeds.push({x: p.x, y: p.y - dy * k});
      for (const dx of [-6, 0, 6, -12, 12])
        for (const oy of [-8, 0, 8, -16, 16, -24])
          seeds.push({x: p.x + dx, y: p.y - dy * 0.4 + oy});
      const seen = new Set();
      for (const q of seeds){
        const key = Math.round(q.x)+','+Math.round(q.y);
        if (seen.has(key)) continue; seen.add(key);
        if (q.x < 8 || q.y < 8 || q.x > c.width-8 || q.y > c.height-8) continue;
        let feats = [];
        try { feats = map.queryRenderedFeatures([q.x, q.y], {layers}); } catch (e) { continue; }
        if (!feats.length || !feats[0].properties || feats[0].properties.id !== id) continue;
        const cx = c.left + q.x, cy = c.top + q.y;
        const el = document.elementFromPoint(cx, cy);
        if (el && el.closest('button, a, .maplibregl-ctrl, .side, #panelTab, #sheetHandle')) continue;
        return {x: cx, y: cy, id, canvas:[q.x, q.y]};
      }
      return null;
    }""")
    if not pos:
        return None
    await pg.mouse.click(pos['x'], pos['y'])
    return pos


async def move_mouse_off_map(pg):
    box = await pg.locator('.maplibregl-canvas').first.bounding_box()
    if box:
        await pg.mouse.move(max(2, box['x'] - 8), max(2, box['y'] - 8))
    else:
        await pg.mouse.move(2, 2)


async def check_tab_order(pg, name, mobile, fails):
    if mobile:
        handle = pg.locator('#sheetHandle')
        if not await handle.count():
            return
        await handle.focus()
        await pg.keyboard.press('Tab')
        info = await pg.evaluate("""() => {
          const a = document.activeElement;
          const hide = ['.search', '#results', '#detail'].map(s => document.querySelector(s)).filter(Boolean);
          const inside = hide.some(el => el.contains(a));
          const kids = [...document.getElementById('side').children].map(el => ({id: el.id, cls: el.className, inert: !!el.inert}));
          return {id: a && a.id, tag: a && a.tagName, inside, kids, handleInert: !!(document.getElementById('sheetHandle') && document.getElementById('sheetHandle').inert)};
        }""")
        if info.get('handleInert'):
            fails.append(f"{name}: collapsed sheet handle is inert (strip must stay usable): {info}")
        if info.get('inside'):
            fails.append(f"{name}: Tab from the sheet handle focused a hidden control in #side: {info}")
        return
    tab = pg.locator('#panelTab')
    await tab.focus()
    inert = await pg.evaluate("() => !!(document.getElementById('side') && document.getElementById('side').inert)")
    if not inert:
        fails.append(f"{name}: #side.inert is not true when the desktop panel is collapsed")
    await pg.keyboard.press('Tab')
    info = await pg.evaluate("""() => {
      const a = document.activeElement;
      const side = document.getElementById('side');
      return {id: a && a.id, tag: a && a.tagName, inside: !!(side && a && side.contains(a)), inert: !!(side && side.inert)};
    }""")
    if info.get('inside'):
        fails.append(f"{name}: Tab from the gold tab focused a control inside #side: {info}")


async def open_ficha(pg, sid=SID):
    await pg.goto(BASE + 'index.html?intro=0&lang=es#s=' + sid, wait_until='load', timeout=120000)
    # Wait for the map/data first: after a long suite the hash route can lag behind TILEMODE.
    await pg.wait_for_function(
        """() => !!(window.map && map.loaded && map.loaded() && typeof openStone==='function'
           && typeof TILEMODE!=='undefined' && (TILEMODE || (typeof VISIBLE!=='undefined' && VISIBLE.length>0)))""",
        timeout=180000)
    opened = await pg.evaluate(
        "(id) => !!(typeof selected!=='undefined' && selected===id && document.querySelector('#detail') && !document.querySelector('#detail').hidden)",
        sid)
    if not opened:
        await pg.evaluate("(id) => openStone(id, true)", sid)
    await pg.wait_for_function(
        "(id) => typeof selected!=='undefined' && selected===id && document.querySelector('#detail') && !document.querySelector('#detail').hidden",
        arg=sid, timeout=120000)
    await pg.wait_for_timeout(300)

async def reopen(pg, sid=SID):
    await pg.evaluate("(id) => openStone(id, true)", sid)
    await pg.wait_for_function("id => selected===id && !document.querySelector('#detail').hidden", arg=sid, timeout=30000)
    await pg.wait_for_timeout(200)

def assert_collapsed(name, st, mobile, fails, why, vw=None):
    if not st['detailHidden'] or st['selected'] is not None:
        fails.append(f"{name}: {why}: ficha still open: {st}")
    if mobile:
        if st.get('sheet') != 'collapsed':
            fails.append(f"{name}: {why}: phone sheet is {st.get('sheet')}, expected collapsed")
        if not (st.get('handle') and st['handle'].get('visible') and st['handle'].get('h', 0) >= 44):
            fails.append(f"{name}: {why}: collapsed sheet handle not visible ≥44px: {st.get('handle')}")
        if st.get('tab') and st['tab'].get('visible'):
            fails.append(f"{name}: {why}: desktop tab visible on phone: {st.get('tab')}")
    else:
        if not st.get('side', {}).get('collapsed'):
            fails.append(f"{name}: {why}: desktop panel not collapsed: {st.get('side')}")
        tab = st.get('tab') or {}
        if not (tab.get('visible') and tab.get('w') >= 44 and tab.get('h') >= 44):
            fails.append(f"{name}: {why}: gold tab missing or <44px: {tab}")
        if tab.get('aria') != 'Abrir panel' or tab.get('expanded') != 'false':
            fails.append(f"{name}: {why}: tab aria {tab}")
        if vw and st.get('mapW') is not None and st['mapW'] < vw - 80:
            fails.append(f"{name}: {why}: map did not use freed width (mapW={st.get('mapW')}, vw={vw})")
        if st.get('panelOpen'):
            fails.append(f"{name}: {why}: KLUI.panelOpen still true")

def assert_open_panel(name, st, mobile, fails, why, expect_card=True, vw=None):
    if expect_card and (st['detailHidden'] or st['selected'] != SID):
        fails.append(f"{name}: {why}: ficha not open: selected={st.get('selected')} hidden={st.get('detailHidden')}")
    if mobile:
        if st.get('sheet') == 'collapsed':
            fails.append(f"{name}: {why}: phone sheet still collapsed")
    else:
        if st.get('side', {}).get('collapsed'):
            fails.append(f"{name}: {why}: desktop panel still collapsed")
        tab = st.get('tab') or {}
        if not (tab.get('visible') and tab.get('w') >= 44 and tab.get('h') >= 44):
            fails.append(f"{name}: {why}: tab not visible when panel open: {tab}")
        if expect_card and (tab.get('aria') != 'Cerrar panel' or tab.get('expanded') != 'true'):
            fails.append(f"{name}: {why}: tab aria when open {tab}")
        if vw and st.get('mapW') is not None and not (vw - 460 <= st['mapW'] <= vw - 340):
            fails.append(f"{name}: {why}: map should be narrowed by the 400px panel (mapW={st.get('mapW')}, vw={vw})")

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
        assert_open_panel(name, st, mobile, fails, 'after open', vw=vp['width'])
        await check_lift(pg, name, fails)
        await check_gestures(pg, name, mobile, fails)
        # the drag/twist must not leave the ficha closed for the rest of the checks
        await pg.evaluate("(id) => { if (!selected || document.querySelector('#detail').hidden) openStone(id, true); if (window.KLUI && KLUI.setPanel) KLUI.setPanel(true); }", SID)
        await pg.wait_for_function("id => selected===id && document.querySelector('#detail') && !document.querySelector('#detail').hidden", arg=SID, timeout=60000)
        st = await pg.evaluate(PROBE)
        if OUT:
            os.makedirs(OUT, exist_ok=True)
            await pg.screenshot(path=os.path.join(OUT, f'after-{name}-open.png'), full_page=False)
            if name in ('desktop-1280x800', 'phone-412x915'):
                tag = 'desktop-1280x800' if not mobile else 'phone-412x915'
                await pg.screenshot(path=os.path.join(OUT, f'collapse-{tag}-open.png'), full_page=False)

        map_open = st.get('mapW')

        # X button closes the card and collapses the panel
        await pg.click('#back')
        await pg.wait_for_timeout(400)
        await move_mouse_off_map(pg)
        await pg.wait_for_timeout(100)
        st2 = await pg.evaluate(PROBE)
        assert_collapsed(name, st2, mobile, fails, 'after X', vw=vp['width'])
        if st2.get('hasFrame'):
            fails.append(f"{name}: gold frame still present after X: {st2}")
        if tip_showing(st2):
            fails.append(f"{name}: #stoneTip still visible after clicking X: {st2.get('tip')}")
        if not mobile:
            if not (st2.get('side') or {}).get('inert'):
                fails.append(f"{name}: #side.inert is not true after X (collapsed): {st2.get('side')}")
        await check_tab_order(pg, name, mobile, fails)
        if OUT:
            await pg.screenshot(path=os.path.join(OUT, f'after-{name}-closed.png'), full_page=False)
            if name in ('desktop-1280x800', 'phone-412x915'):
                tag = 'desktop-1280x800' if not mobile else 'phone-412x915'
                await pg.screenshot(path=os.path.join(OUT, f'collapse-{tag}-collapsed.png'), full_page=False)

        # Reopen via the gold tab (desktop) or sheet handle (phone)
        if mobile:
            await pg.click('#sheetHandle')
        else:
            await pg.click('#panelTab')
        await pg.wait_for_timeout(300)
        stR = await pg.evaluate(PROBE)
        if mobile:
            if stR.get('sheet') == 'collapsed':
                fails.append(f"{name}: handle did not reopen the sheet: {stR.get('sheet')}")
        else:
            if stR.get('side', {}).get('collapsed') or not stR.get('panelOpen'):
                fails.append(f"{name}: tab did not reopen the panel: {stR.get('side')} open={stR.get('panelOpen')}")
            if (stR.get('side') or {}).get('inert'):
                fails.append(f"{name}: #side.inert stayed true after reopening the panel")
            if stR.get('tab', {}).get('aria') != 'Cerrar panel' or stR.get('tab', {}).get('expanded') != 'true':
                fails.append(f"{name}: tab aria after reopen {stR.get('tab')}")
            if map_open and stR.get('mapW') and abs(stR['mapW'] - map_open) > 80:
                fails.append(f"{name}: map width after reopen {stR.get('mapW')} vs open {map_open}")

        # Escape closes + collapses
        await reopen(pg)
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(300)
        st3 = await pg.evaluate(PROBE)
        assert_collapsed(name, st3, mobile, fails, 'after Escape', vw=vp['width'])

        # empty map click closes + collapses (real mouse, not map.fire)
        await reopen(pg)
        pt = await real_empty_map_click(pg)
        await pg.wait_for_timeout(400)
        await move_mouse_off_map(pg)
        await pg.wait_for_timeout(100)
        st4 = await pg.evaluate(PROBE)
        if not st4['detailHidden'] or st4['selected'] is not None:
            fails.append(f"{name}: empty map click did not close (pt={pt}): {st4}")
        assert_collapsed(name, st4, mobile, fails, 'after empty-map', vw=vp['width'])
        if tip_showing(st4):
            fails.append(f"{name}: #stoneTip still visible after empty-map mouse click: {st4.get('tip')}")

        # right-button / ctrl click must NOT close (rotation gestures)
        await reopen(pg)
        await pg.evaluate("""() => {
          const c = map.getCanvas();
          const p = {x: Math.max(80, Math.round(c.clientWidth * 0.7)), y: Math.max(40, c.clientHeight - 60)};
          map.fire('click', {point: p, lngLat: map.unproject([p.x, p.y]), originalEvent: {button: 2}});
          map.fire('click', {point: p, lngLat: map.unproject([p.x, p.y]), originalEvent: {button: 0, ctrlKey: true}});
        }""")
        await pg.wait_for_timeout(200)
        stRot = await pg.evaluate(PROBE)
        if stRot['detailHidden'] or stRot['selected'] != SID:
            fails.append(f"{name}: right/ctrl click closed the ficha (would break rotation): {stRot}")

        # re-click same stone with a real mouse click; tip must hide
        clicked = await real_click_selected_stone(pg)
        if not clicked:
            await pg.evaluate("(id) => clickStone(id)", SID)
        await pg.wait_for_timeout(400)
        await move_mouse_off_map(pg)
        await pg.wait_for_timeout(100)
        st5 = await pg.evaluate(PROBE)
        assert_collapsed(name, st5, mobile, fails, 'after re-click', vw=vp['width'])
        if tip_showing(st5):
            fails.append(f"{name}: #stoneTip still visible after re-clicking the column: {st5.get('tip')} click={clicked}")
        await reopen(pg)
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
            if not mobile and st6.get('side', {}).get('collapsed'):
                fails.append(f"{name}: switching stone collapsed the panel")

        # opening a stone expands a collapsed panel
        await pg.evaluate("() => { closeDetail(true); }")
        await pg.wait_for_timeout(200)
        await reopen(pg)
        st7 = await pg.evaluate(PROBE)
        assert_open_panel(name, st7, mobile, fails, 'openStone after collapse', vw=vp['width'])

        # German aria-label on the close X and on the tab
        await pg.evaluate("() => { const b=document.querySelector('.lang button[data-lang=de]'); if (b) b.click(); }")
        await pg.wait_for_timeout(400)
        aria = await pg.evaluate("document.querySelector('#back') && document.querySelector('#back').getAttribute('aria-label')")
        if aria != 'Schließen':
            fails.append(f"{name}: de close aria-label was {aria!r}, expected 'Schließen'")
        if not mobile:
            taria = await pg.evaluate("document.querySelector('#panelTab') && document.querySelector('#panelTab').getAttribute('aria-label')")
            if taria != 'Seitenleiste schließen':
                fails.append(f"{name}: de tab aria-label was {taria!r}")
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
    print('OK v40 panel: close X, panel collapse, inert/Tab, Escape, empty-map, re-click, tip hide, rotate clicks ignored, planted shaft 0-17 m, lift +1 m, two-finger twist, unshifted horizontal wheel rotate, vertical wheel does not rotate, ctrl+wheel zoom, left-drag pans, in 1280x800 / 1920x1080 / 412x915')
    return 0

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
