/* Lista Kauffmann — interfaz del mapa (v17):
   · placas visibles a cualquier escala: cuadros dorados con el número de placas (agrupadas) que se abren al tocarlos;
   · lista de países (todas las placas, también fuera de Alemania) y vista inicial con todos los países;
   · en el teléfono: mapa a pantalla completa, búsqueda y resultados en una hoja inferior que se arrastra,
     capas en un solo botón y menú compacto. En el escritorio no cambia el diseño (solo países y cuadros).
   Se carga después de app3d.js y people.js. Usa map, VISIBLE, DATA, T, lang, fmtNum, esc, openStone, addOverlays. */
(function () {
  'use strict';
  const TXT = {
    es: {mapLabel:'Mapa 3D', basemapsLabel:'Mapa base', searchPhShort:'Nombre, apellido o calle…',
         ml:{'NavigationControl.ZoomIn':'Acercar','NavigationControl.ZoomOut':'Alejar','NavigationControl.ResetBearing':'Arrastrar para girar el mapa; pulsar para volver al norte',
             'GeolocateControl.FindMyLocation':'Mostrar mi ubicación','GeolocateControl.LocationNotAvailable':'Ubicación no disponible',
             'AttributionControl.ToggleAttribution':'Mostrar u ocultar créditos del mapa','Map.Title':'Mapa'},
         menu:'Menú', layers:'Capas del mapa', countries:'Países', countriesT:'Placas por país', countriesMore:'Más países ({n})', countriesLess:'Menos países',
         sheetOpen:'Mostrar la lista', sheetClose:'Ocultar la lista', sheetFull:'Ampliar la lista',
         panelOpen:'Abrir panel', panelClose:'Cerrar panel',
         cluTip:n=>`${n} placas aquí. Toque para acercar.`},
    de: {mapLabel:'3D-Karte', basemapsLabel:'Grundkarte', searchPhShort:'Vorname, Nachname oder Straße…',
         ml:{'NavigationControl.ZoomIn':'Vergrößern','NavigationControl.ZoomOut':'Verkleinern','NavigationControl.ResetBearing':'Ziehen zum Drehen der Karte; klicken, um nach Norden auszurichten',
             'GeolocateControl.FindMyLocation':'Meinen Standort zeigen','GeolocateControl.LocationNotAvailable':'Standort nicht verfügbar',
             'AttributionControl.ToggleAttribution':'Kartennachweise ein- oder ausblenden','Map.Title':'Karte'},
         menu:'Menü', layers:'Kartenebenen', countries:'Länder', countriesT:'Steine nach Land', countriesMore:'Weitere Länder ({n})', countriesLess:'Weniger Länder',
         sheetOpen:'Liste zeigen', sheetClose:'Liste ausblenden', sheetFull:'Liste vergrößern',
         panelOpen:'Seitenleiste öffnen', panelClose:'Seitenleiste schließen',
         cluTip:n=>`${n} Steine hier. Tippen zum Hineinzoomen.`},
    en: {mapLabel:'3D map', basemapsLabel:'Base map', searchPhShort:'First name, surname or street…',
         ml:{'NavigationControl.ZoomIn':'Zoom in','NavigationControl.ZoomOut':'Zoom out','NavigationControl.ResetBearing':'Drag to rotate the map; click to reset north',
             'GeolocateControl.FindMyLocation':'Show my location','GeolocateControl.LocationNotAvailable':'Location not available',
             'AttributionControl.ToggleAttribution':'Show or hide map credits','Map.Title':'Map'},
         menu:'Menu', layers:'Map layers', countries:'Countries', countriesT:'Stones by country', countriesMore:'More countries ({n})', countriesLess:'Fewer countries',
         sheetOpen:'Show the list', sheetClose:'Hide the list', sheetFull:'Expand the list',
         panelOpen:'Open panel', panelClose:'Close panel',
         cluTip:n=>`${n} stones here. Tap to zoom in.`}
  };
  for (const k of Object.keys(TXT)) if (I18N[k]) Object.assign(I18N[k], TXT[k]);
  const $ = s => document.querySelector(s);
  // Diseño de teléfono: vertical hasta 900 px de ancho (también tableta en vertical) y cualquier pantalla de ≤500 px de alto (teléfono girado).
  const mq = matchMedia('(max-width: 900px), (max-height: 500px)');
  const lq = matchMedia('(max-height: 500px) and (orientation: landscape)');
  const isMobile = () => mq.matches;
  const isLand = () => mq.matches && lq.matches;   // en horizontal la lista va a la izquierda, a toda altura
  const side = $('#side'), handle = $('#sheetHandle'), top = $('.top'), foot = $('.foot'), menuBtn = $('#menuBtn'),
        menu = $('#topMenu'), layersBtn = $('#layersBtn'), layers = $('#basemapsPanel'), root = document.documentElement;

  /* ---------- medidas de la pantalla del teléfono ---------- */
  const COLLAPSED_H = 46;
  const ATTRIB_GAP = 56;   // barra de atribución (~44 px) + holgura: no debe tapar zoom/brújula/3D/ubicación
  let sheet = 'peek', peekH = 150;
  function topH(){ return isMobile() && top ? top.getBoundingClientRect().height : 0; }
  function vh(){ return window.innerHeight || document.documentElement.clientHeight; }
  function roomBelowControls(){
    const tr = document.querySelector('.maplibregl-ctrl-top-right');
    if (!tr || isLand()) return Infinity;
    const bottom = tr.getBoundingClientRect().bottom;
    if (!(bottom > 0)) return Infinity;
    return Math.round(vh() - bottom - ATTRIB_GAP);
  }
  function capSheet(h){
    const room = roomBelowControls();
    return isFinite(room) ? Math.max(96, Math.min(h, room)) : h;
  }
  function measurePeek(){
    if (!isMobile()) return;
    const search = side.querySelector('.search'), filters = side.querySelector('.filters');
    if (!search || getComputedStyle(search).display === 'none') return;
    const fh = (filters && getComputedStyle(filters).display !== 'none') ? filters.getBoundingClientRect().height + 8 : 0;
    peekH = Math.round(handle.getBoundingClientRect().height + search.getBoundingClientRect().height - fh);
    peekH = Math.max(96, Math.min(peekH, Math.round(vh() * (isLand() ? 0.56 : 0.50))));   // v47: la hoja plegada cubre 6 países + «Más países» (con recuentos de 5 dígitos la fila ocupa 4 líneas en 360 px; el tope 0,50 y capSheet evitan tapar controles/atribución)
    peekH = capSheet(peekH);
  }
  const detailOpen = () => { const d = $('#detail'); return !!(d && !d.hidden); };
  // v53: con una ficha abierta, la posición «peek» de la hoja es la franja pequeña de la tarjeta: asa + cabecera con la X
  // + el nombre (solo ocupa lo justo y deja el mapa libre).
  function cardPeekH(){
    const head = side.querySelector(':scope > .detail-head');
    const hh = handle ? handle.getBoundingClientRect().height : 28;
    const hd = head ? head.getBoundingClientRect().height : 48;
    return Math.max(72, Math.round(hh + hd + 4));   // solo asa + línea del nombre con la X
  }
  function heightFor(st){
    const max = vh() - topH() - 6;
    if (st === 'collapsed' && !isLand()) return COLLAPSED_H;
    if (st === 'peek' && !isLand() && detailOpen()) return Math.min(cardPeekH(), heightFor0Half());
    if (st === 'full' || (st === 'half' && isLand())) return max;
    if (st === 'half'){
      let hh = Math.min(max, Math.max(peekH + 120, Math.round(vh() * 0.5)));
      // tope duro: la atribución queda bajo el último control (antes peek+60 podía anular el tope y taparlo)
      return capSheet(Math.max(hh, peekH));
    }
    return capSheet(peekH);
  }
  function heightFor0Half(){ return Math.min(vh() - topH() - 6, Math.max(peekH + 120, Math.round(vh() * 0.5))); }
  function paintVars(h){
    root.style.setProperty('--top-h', topH() + 'px');
    root.style.setProperty('--sheet-h', (isMobile() && !isLand() ? Math.min(h, Math.max(Math.round(vh() * 0.5), heightFor('half'))) : 0) + 'px');   // v19 ronda 4: con la hoja a media altura (ficha abierta) la atribución y los controles suben con la hoja real, también en pantallas bajas (360×640: la hoja mide 353 px > 50 %)
  }
  function setSheet(st, opts){
    if (!isMobile()){ side.removeAttribute('data-sheet'); side.style.height = ''; paintVars(0); return; }
    if (isLand() && st === 'collapsed') st = 'peek';
    sheet = st; side.dataset.sheet = st;
    if (st === 'peek') measurePeek();
    const h = heightFor(st);
    side.style.height = h + 'px';
    paintVars(h);
    handle.setAttribute('aria-expanded', (st === 'collapsed' || st === 'peek') ? 'false' : 'true');
    const lab = st === 'collapsed' ? `${T('sheetCollapsed')} — ${T('sheetOpen')}` : T('sheetClose');
    handle.setAttribute('aria-label', lab); handle.title = lab;
    syncSideInert();
    if (!(opts && opts.quiet) && window.map) setTimeout(() => map.resize(), 0);
  }
  const tab = $('#panelTab');
  let panelOpen = true;
  function isDesktopPanel(){ return !isMobile(); }
  function reduceMotion(){ return !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }
  function relabelTab(){
    if (!tab) return;
    const open = isDesktopPanel() ? panelOpen : (sheet !== 'collapsed');
    const lab = T(open ? 'panelClose' : 'panelOpen');
    tab.setAttribute('aria-label', lab);
    tab.title = lab;
    tab.setAttribute('aria-expanded', open ? 'true' : 'false');
    tab.hidden = !isDesktopPanel();
  }
  function scheduleResize(){
    const run = () => { if (window.map) map.resize(); };
    if (reduceMotion()){ run(); return; }
    run();
    let n = 0;
    const id = setInterval(() => { run(); if (++n >= 8) clearInterval(id); }, 40);
    setTimeout(run, 320);
  }
  
  function syncSideInert(){
    if (!side) return;
    if (isDesktopPanel()){
      side.inert = !panelOpen;
      for (const el of side.children) el.inert = false;
      return;
    }
    side.inert = false;
    const hide = (sheet === 'collapsed');
    for (const el of side.children){
      if (el === handle || el.id === 'sheetHandle'){ el.inert = false; continue; }
      el.inert = hide;
    }
  }
  function setPanel(open, opts){
    if (!isDesktopPanel()){
      if (!open) setSheet('collapsed', opts);
      else if (sheet === 'collapsed') setSheet(!$('#detail').hidden || ($('#q').value && $('#results').children.length) ? 'half' : 'peek', opts);
      syncSideInert();
      relabelTab();
      return;
    }
    panelOpen = !!open;
    root.classList.toggle('panel-collapsed', !panelOpen);
    side.classList.toggle('panel-collapsed', !panelOpen);
    if (side) side.setAttribute('aria-hidden', panelOpen ? 'false' : 'true');
    syncSideInert();
    relabelTab();
    if (!(opts && opts.quiet)) scheduleResize();
    else if (window.map) map.resize();
  }
  function focusAfterClose(){
    setTimeout(() => {
      if (isDesktopPanel()){
        if (!panelOpen && tab && !tab.hidden){ tab.focus(); return; }
      } else if (sheet === 'collapsed' && handle){ handle.focus(); return; }
      const id = lastStone;
      const b = id && document.querySelector(`#results button[data-id="${CSS.escape(id)}"]`);
      const target = (b && b.offsetParent ? b : $('#q'));
      if (target) target.focus();
    }, 0);
  }
  window.KLUI = {
    // Desplazamiento del vuelo a una placa: en el teléfono, la placa queda en la parte visible del mapa (sobre la hoja).
    offset(){ if (!isMobile()) return [0, 60];
      if (isLand()) return [Math.round(side.getBoundingClientRect().width / 2), Math.round(topH() / 2)]; const sh = Math.max(heightFor('half'), side.getBoundingClientRect().height); return [0, Math.round((topH() - sh) / 2 + 30)]; },
    home(){ return homeCamera(); },
    setSheet, get sheet(){ return sheet; },
    setPanel, get panelOpen(){ return isDesktopPanel() ? panelOpen : sheet !== 'collapsed'; },
    focusAfterClose
  };
  if (tab){
    tab.addEventListener('click', () => setPanel(isDesktopPanel() ? !panelOpen : sheet === 'collapsed'));
  }

  /* ---------- hoja inferior (teléfono) ---------- */
  function toggleTap(){
    if (isLand()) { setSheet(sheet === 'peek' ? 'full' : 'peek'); return; }
    // v53: con la ficha abierta, tocar el asa pasa de una posición a la siguiente: peek → media → completa → peek
    if (detailOpen() && sheet !== 'collapsed'){ setSheet(sheet === 'peek' ? 'half' : sheet === 'half' ? 'full' : 'peek'); return; }
    if (sheet === 'collapsed') setSheet(!$('#detail').hidden || ($('#q').value && $('#results').children.length) ? 'half' : 'peek');
    else setSheet('collapsed');
  }
  handle.addEventListener('click', e => { if (dragMoved) { e.preventDefault(); return; } toggleTap(); });
  handle.addEventListener('keydown', e => {
    if (e.key === 'ArrowUp'){ e.preventDefault(); setSheet(sheet === 'collapsed' ? 'peek' : sheet === 'peek' ? 'half' : 'full'); }
    // v53: con la ficha abierta, bajar desde la franja peek cierra la ficha (igual que deslizar hacia abajo desde peek)
    else if (e.key === 'ArrowDown'){ e.preventDefault(); if (detailOpen() && !isLand() && (sheet === 'peek' || sheet === 'collapsed')) closeDetail(true); else setSheet(sheet === 'full' ? 'half' : sheet === 'half' ? 'peek' : 'collapsed'); }
    else if (e.key === 'Escape' && sheet !== 'collapsed'){ if ($('#detail') && !$('#detail').hidden) return; e.preventDefault(); setSheet('collapsed'); }
  });
  // Arrastrar la hoja (asa o cabecera de búsqueda, sin contar el campo de texto). También se puede con el botón (WCAG 2.5.7).
  let drag = null, dragMoved = false;
  function onDown(e){
    if (!isMobile() || e.button > 0) return;
    if (e.target.closest('input,select,textarea,a,.countries button')) return;
    drag = {y: e.clientY, h: side.getBoundingClientRect().height, t: performance.now(), id: e.pointerId, start: sheet}; dragMoved = false;
  }
  function onMove(e){
    if (!drag || e.pointerId !== drag.id) return;
    const dy = e.clientY - drag.y;
    if (!dragMoved && Math.abs(dy) < 6) return;
    if (!dragMoved){
      dragMoved = true;
      side.classList.add('dragging');
      if (side.dataset.sheet === 'collapsed') side.dataset.sheet = 'drag';
      try { e.target.setPointerCapture(e.pointerId); } catch (_) {}
    }
    const minH = isLand() ? peekH * 0.8 : heightFor('collapsed');
    const h = Math.max(minH, Math.min(heightFor('full'), drag.h - dy));
    side.style.height = h + 'px';
    paintVars(h);
    e.preventDefault();
  }
  // Decide la posición final tras soltar un arrastre (asa, cabecera o cuerpo de la ficha).
  function snapAfterDrag(d, y){
    const h = side.getBoundingClientRect().height, dy = y - d.y, v = dy / Math.max(1, performance.now() - d.t);
    const states = isLand() ? ['peek', 'full'] : ['collapsed', 'peek', 'half', 'full'];
    let st;
    if (v > 0.45){
      if (d.start === 'full' && h > heightFor('half') * 0.85) st = 'half';
      else if (d.start !== 'peek' && h > peekH * 0.82 && !isLand()) st = 'peek';
      else st = isLand() ? 'peek' : 'collapsed';
    } else if (v < -0.45){
      if (d.start === 'collapsed' && h < heightFor('half') * 0.72) st = 'peek';
      else if (h > heightFor('half') + 40) st = 'full';
      else st = isLand() ? 'full' : 'half';
    } else {
      if (!isLand() && d.start === 'peek' && dy >= 28) st = 'collapsed';
      else if (!isLand() && d.start === 'collapsed' && dy <= -28) st = h > heightFor('half') * 0.75 ? (h > heightFor('half') + 40 ? 'full' : 'half') : 'peek';
      else st = states.map(s => [s, Math.abs(heightFor(s) - h)]).sort((a, b) => a[1] - b[1])[0][0];
    }
    // v53: con la ficha abierta, bajar desde la franja peek (o llegar a «plegada») cierra la ficha
    if (detailOpen() && !isLand() && st === 'collapsed' && d.start !== 'peek' && d.start !== 'collapsed') st = 'peek';   // desde media o completa, bajar llega como mucho a peek
    if (st === 'collapsed' && detailOpen() && !isLand()){ closeDetail(true); return; }
    setSheet(st);
  }
  function onUp(e){
    if (!drag || e.pointerId !== drag.id) return;
    const d = drag; drag = null; side.classList.remove('dragging');
    if (!dragMoved) return;
    snapAfterDrag(d, e.clientY);
    setTimeout(() => { dragMoved = false; }, 50);
  }
  for (const el of [handle, side.querySelector('.search'), side.querySelector(':scope > .detail-head')]){
    if (!el) continue;
    el.addEventListener('pointerdown', onDown);
    el.addEventListener('pointermove', onMove);
    el.addEventListener('pointerup', onUp);
    el.addEventListener('pointercancel', onUp);
  }
  // Escribir, ver resultados o abrir una ficha: la hoja sube a la mitad.
  const q = $('#q');
  // v53: desplazamiento anidado estándar de las hojas inferiores (Google Maps / Apple Maps / Material):
  // con la ficha abierta, arrastrar el cuerpo hacia abajo cuando está arriba del todo baja la hoja; arrastrar hacia arriba
  // mientras la hoja no está completa la sube. Si no, el cuerpo se desplaza con normalidad.
  (function nestedScroll(){
    const d = $('#detail'); if (!d) return;
    let bd = null;
    const active = () => isMobile() && !isLand() && detailOpen() && sheet !== 'collapsed';
    d.addEventListener('pointerdown', e => {
      bd = null;
      if (!active() || e.button > 0 || e.isPrimary === false) return;
      bd = {y: e.clientY, y0: e.clientY, h: side.getBoundingClientRect().height, t: performance.now(), id: e.pointerId, start: sheet, top: d.scrollTop <= 0, mode: null, type: e.pointerType};
    });
    d.addEventListener('pointermove', e => {
      if (!bd || e.pointerId !== bd.id) return;
      const dy = e.clientY - bd.y0;
      if (!bd.mode){
        if (Math.abs(dy) < 6) return;
        const down = dy > 0;
        if (down && bd.top && d.scrollTop <= 0) bd.mode = 'sheet';
        else if (!down && bd.start !== 'full') bd.mode = 'sheet';
        else bd.mode = 'scroll';
        if (bd.mode === 'sheet'){
          bd.y = e.clientY; bd.h = side.getBoundingClientRect().height;   // empezar desde aquí, sin salto
          side.classList.add('dragging');
          try { d.setPointerCapture(e.pointerId); } catch (_) {}
        }
      }
      if (bd.mode !== 'sheet') return;
      const m = e.clientY - bd.y;
      const minH = Math.round(heightFor('peek') * 0.5);
      side.style.height = Math.max(minH, Math.min(heightFor('full'), bd.h - m)) + 'px';
      if (e.cancelable) e.preventDefault();
    });
    const end = e => {
      if (!bd || e.pointerId !== bd.id) return;
      const b = bd; bd = null;
      if (b.mode !== 'sheet') return;
      side.classList.remove('dragging');
      snapAfterDrag({y: b.y, t: b.t, start: b.start}, e.clientY);
    };
    d.addEventListener('pointerup', end);
    d.addEventListener('pointercancel', e => { if (bd && e.pointerId === bd.id){ const b = bd; bd = null; if (b.mode === 'sheet'){ side.classList.remove('dragging'); setSheet(b.start); } } });
    // mientras se arrastra la hoja con el dedo, que el navegador no desplace el cuerpo
    d.addEventListener('touchmove', e => { if (bd && bd.mode === 'sheet' && e.cancelable) e.preventDefault(); }, {passive: false});
  })();
  q.addEventListener('focus', () => { if (isMobile() && (sheet === 'peek' || sheet === 'collapsed')) setSheet('half'); });
  const grow = () => { if (isMobile() && (sheet === 'peek' || sheet === 'collapsed')) setSheet('half'); };
  new MutationObserver(() => { const open = !$('#detail').hidden; side.classList.toggle('has-detail', open); if (open){ grow(); setPanel(true); } }).observe($('#detail'), {attributes: true, attributeFilter: ['hidden']});
  // v53: el nombre de la cabecera fija es el título (h2) de lo que muestra la ficha; se copia al repintar #detail.
  const syncDetailTitle = () => { const t = document.getElementById('detailTitle'), d = $('#detail'); if (!t || !d) return;
    const h2 = d.querySelector('h2'); const txt = h2 ? h2.textContent.trim() : ''; if (t.textContent !== txt) t.textContent = txt; t.title = txt; };
  new MutationObserver(syncDetailTitle).observe($('#detail'), {childList: true, subtree: true, characterData: true});
  syncDetailTitle();
  new MutationObserver(() => { if ($('#results').children.length && document.activeElement === q) grow(); }).observe($('#results'), {childList: true});

  /* ---------- menú (teléfono) ---------- */
  function setMenu(open, focusBack){
    top.classList.toggle('menu-open', open);
    menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open){ setLayers(false); const f = menu.querySelector('button,a'); if (f) f.focus(); }
    else if (focusBack) menuBtn.focus();
  }
  menuBtn.addEventListener('click', () => setMenu(!top.classList.contains('menu-open')));
  menu.addEventListener('keydown', e => { if (e.key === 'Escape'){ e.preventDefault(); setMenu(false, true); } });
  menu.addEventListener('click', e => { if (isMobile() && e.target.closest('#remember,#replayIntro,#aboutLink')) setMenu(false); });
  function placeFoot(){
    // En el teléfono, los enlaces del pie (datos, proyecto, mapa 2D…) van dentro del menú; en el escritorio, abajo.
    // Dentro del menú el pie no es un «contentinfo» (axe: landmark-contentinfo-is-top-level).
    if (isMobile()){ if (foot.parentNode !== menu) menu.append(foot); foot.setAttribute('role', 'group'); foot.setAttribute('aria-label', T('menu')); }
    else { if (foot.parentNode === menu) document.body.insertBefore(foot, $('#about')); foot.removeAttribute('role'); foot.removeAttribute('aria-label'); }
  }

  /* ---------- capas (teléfono: un solo botón) ---------- */
  function setLayers(open, focusBack){
    layers.classList.toggle('open', open);
    document.body.classList.toggle('layers-open', open);   // mientras está abierto, los botones de giro no quedan debajo
    layersBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open){ setMenu(false); const f = layers.querySelector('button[aria-pressed=true]') || layers.querySelector('button'); if (f) f.focus(); }
    else if (focusBack) layersBtn.focus();
  }
  layersBtn.addEventListener('click', () => setLayers(!layers.classList.contains('open')));
  layers.addEventListener('keydown', e => { if (e.key === 'Escape' && isMobile()){ e.preventDefault(); setLayers(false, true); } });
  layers.addEventListener('click', e => { if (isMobile() && e.target.closest('#sourcesBtn')) setLayers(false); });
  document.addEventListener('pointerdown', e => {
    if (!isMobile()) return;
    if (layers.classList.contains('open') && !e.target.closest('#basemapsPanel,#layersBtn')) setLayers(false);
    if (top.classList.contains('menu-open') && !e.target.closest('.top')) setMenu(false);
  }, true);

  /* ---------- países ---------- */
  let COUNTRIES = [];
  function buildCountries(){
    // Número por país = registros de data/stones.json (la misma cuenta que «N placas en el mapa»); el encuadre, con las columnas visibles.
    const m = new Map(), get = s => { const cc = (s.cc || 'DE').toUpperCase(); let c = m.get(cc); if (!c) m.set(cc, c = {cc, n: 0, w: 180, s: 90, e: -180, nn: -90}); return c; };
    if (window.KL_OV){   // v38: modo por teselas: cuentas y encuadres ya calculados (data/v38/overview.json), iguales a los de la carga completa
      for (const [cc, n, w, so, e, nn] of window.KL_OV.countries) m.set(cc, {cc, n, w, s: so, e, nn});
    } else {
    for (const s of DATA) get(s).n++;
    for (const s of VISIBLE){
      const c = get(s);
      if (s.lo < c.w) c.w = s.lo; if (s.lo > c.e) c.e = s.lo; if (s.la < c.s) c.s = s.la; if (s.la > c.nn) c.nn = s.la;
    }
    }
    COUNTRIES = [...m.values()].sort((a, b) => b.n - a.n);
    paintCountries();
  }
  function cname(cc){ const names = T('countryName') || {}; return names[cc] || cc; }
  // v20: con ~30 países la fila no cabe en la hoja del teléfono: se muestran los 6 con más placas y un botón «Más países (+N)» (aria-expanded) que abre la lista completa, con scroll propio.
  let countriesOpen = false; const COUNTRIES_SHOWN = 6;
  function paintCountries(){
    const box = $('#countries'); if (!box) return;
    if (COUNTRIES.length < 1){ box.replaceChildren(); return; }
    const more = COUNTRIES.length > COUNTRIES_SHOWN, hidden = COUNTRIES.length - COUNTRIES_SHOWN;
    box.classList.toggle('has-more', more); box.classList.toggle('more-open', more && countriesOpen);
    box.innerHTML = `<span class="countries-t">${esc(T('countries'))}:</span>` + COUNTRIES.map((c, i) =>
      `<button type="button" data-cc="${esc(c.cc)}"${more && i >= COUNTRIES_SHOWN ? ' class="extra"' : ''}><span class="sq" aria-hidden="true"></span>${esc(cname(c.cc))} <span class="n">${fmtNum(c.n)}</span></button>`).join('')
      + (more ? `<button type="button" class="more" data-more="1" aria-expanded="${countriesOpen}" aria-controls="countries">${esc(String(T(countriesOpen ? 'countriesLess' : 'countriesMore')).replace('{n}', hidden))}</button>` : '');
    if (isMobile() && sheet === 'peek' && !countriesOpen) setSheet('peek');   // v19/v47: medir la hoja plegada; abierta, la lista hace scroll dentro de la misma altura
    if (box){
      box.style.maxHeight = '';
      if (isMobile() && countriesOpen && !isLand()){
        const overflow = Math.ceil(box.getBoundingClientRect().bottom - vh());
        if (overflow > 0) box.style.maxHeight = Math.max(96, Math.round(box.getBoundingClientRect().height - overflow)) + 'px';
      }
    }
  }
  // v19: degradado de «hay más países» (solo en horizontal, ver mapui.css): se quita cuando la fila llega al final
  (function(){ const box = $('#countries'); if (!box) return;
    const upd = () => box.classList.toggle('at-end', box.scrollLeft + box.clientWidth >= box.scrollWidth - 4);
    box.addEventListener('scroll', upd, {passive:true}); window.addEventListener('resize', upd); new MutationObserver(upd).observe(box, {childList:true}); upd(); })();
  $('#countries').addEventListener('click', e => {
    const mb = e.target.closest('button[data-more]');
    if (mb){ countriesOpen = !countriesOpen; paintCountries(); const nb = $('#countries button[data-more]'); if (nb) nb.focus(); return; }
    const b = e.target.closest('button[data-cc]'); if (!b || !window.map) return;
    const c = COUNTRIES.find(x => x.cc === b.dataset.cc); if (!c) return;
    if (isMobile() && countriesOpen){ countriesOpen = false; paintCountries(); const nb2 = $('#countries button[data-cc="' + c.cc + '"]'); if (nb2) nb2.focus(); }
    if (document.body.classList.contains('vigil-on') && typeof stopVigil === 'function') stopVigil();
    if (isMobile()) setSheet('peek');
    // Pocas placas juntas (una calle, Dublín): acercarse e inclinar. Pocas placas pero en ciudades lejanas (Suecia: Malmö y Estocolmo, ~500 km): ver todas, sin inclinar (v18).
    const tiny = c.n < 50 && Math.max(c.e - c.w, c.nn - c.s) < 0.02;   // v19: ≈2 km (una calle: Dublín); Jersey (isla de ~12 km) y Helsinki (~5 km) se ven enteras, sin inclinar
    const ext = Math.max(c.e - c.w, c.nn - c.s), pad = tiny ? 0.002 : (ext < 1 ? 0.01 : 0.15);
    const box = [[c.w - pad, c.s - pad], [c.e + pad, c.nn + pad]], spread = c.n < 50 && !tiny;
    let cam = null;
    try { cam = spread ? fitCamera(box) : map.cameraForBounds(box, {padding: padding()}); } catch (err) {}   // spread: cálculo propio (cameraForBounds falla con el mapa inclinado)
    if (!cam || !isFinite(cam.zoom)) return;
    const z = Math.min(tiny ? 16.6 : 12, cam.zoom);
    map.flyTo({center: cam.center, zoom: z, pitch: tiny ? 58 : (spread ? 0 : map.getPitch()), bearing: spread ? 0 : map.getBearing(), duration: reduceMotion ? 0 : 2400, essential: true});
  });
  document.querySelectorAll('.lang button').forEach(b => b.addEventListener('click', () => { applyI18n(); paintCountries(); setSheet(sheet, {quiet: true}); }));

  /* ---------- vista inicial: todos los países ---------- */
  // v20r3 (auditoría C ronda 2, menor): el recuadro de 32 px de una placa no debe quedar bajo los botones de giro ⟲N⟳ (en 320×568 y 667×375 la hoja o la ventana los suben): se mide su posición real
  function rotClear(){
    const rb = document.getElementById('rotBtns'), c = map.getContainer().getBoundingClientRect();
    if (!rb) return 0;
    const bs = [...rb.querySelectorAll('button')].map(b => b.getBoundingClientRect()).filter(r => r.width > 0);
    return bs.length ? Math.max(0, Math.round(c.bottom - Math.min(...bs.map(r => r.top)) + 46)) : 0;
  }
  function padding(){
    if (isLand()) return {top: topH() + 24, bottom: Math.max(106, rotClear()), left: Math.round(side.getBoundingClientRect().width) + 72, right: 84};   // v19 ronda 3: libre de la barra de capas (a la derecha de la lista), de los botones de giro, de la atribución y de los controles de la derecha
    if (isMobile()) return {top: topH() + 16, bottom: Math.max(Math.round(heightFor('peek')) + 104, rotClear()), left: 72, right: 84};   // v20: left 72 (la caja de 32 px de una placa en el borde izquierdo no toca el botón de capas, que llega a x=54, y=108)   // v19 ronda 4: left 40 (a 320 px el recuadro de Hyam Goldman tocaba el botón de capas, que llega a x=54). v19 ronda 3: encima de la hoja van los botones ⟲ N ⟳ (a 46 px de la hoja, 40 px de alto): el país no debe quedar detrás
    return {top: 20, bottom: 100, left: 20, right: 60};   // escritorio: la barra de capas (Noche · Día · Hoy…) ocupa ~70 px abajo; v18: Malmö quedaba tapada
  }

  // Cámara en Mercator (cameraForBounds de MapLibre aleja de más con el mapa inclinado).
  function fitCamera(bounds, pad){
    const el = map.getContainer(), p = pad || padding();
    const W = Math.max(50, el.clientWidth - p.left - p.right), H = Math.max(50, el.clientHeight - p.top - p.bottom);
    const mx = lo => (lo + 180) / 360, my = la => { const r = la * Math.PI / 180; return (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2; };
    const [[w, s], [e, n]] = bounds;
    const dx = Math.max(1e-6, mx(e) - mx(w)), dy = Math.max(1e-6, my(s) - my(n));
    const zoom = Math.log2(Math.min(W / (512 * dx), H / (512 * dy)));
    // centro del rectángulo útil (sin cabecera ni hoja): se desplaza el centro del mapa por la diferencia de márgenes
    const cx = (mx(w) + mx(e)) / 2, cy = (my(n) + my(s)) / 2, scale = 512 * Math.pow(2, zoom);
    const ox = (p.right - p.left) / 2 / scale, oy = (p.bottom - p.top) / 2 / scale;
    const X = cx + ox, Y = cy + oy;
    const lon = X * 360 - 180, lat = Math.atan(Math.sinh(Math.PI * (1 - 2 * Y))) * 180 / Math.PI;
    return {center: [lon, lat], zoom};
  }
  // Encuadre inicial centrado en Europa central/occidental (evita encoger el mapa al mundo entero por extremos en el Ártico o el sur).
  const HOME_BOUNDS = [[-6.4, 45.2], [17.5, 55.6]];
  function homePadding(){
    if (isLand()) return {top: topH() + 16, bottom: 24, left: Math.round(side.getBoundingClientRect().width) + 16, right: 56};
    if (isMobile()) return {top: topH() + 12, bottom: Math.round(heightFor(sheet === 'collapsed' ? 'collapsed' : 'peek')) + 28, left: 14, right: 14};
    return {top: 20, bottom: 80, left: 20, right: 56};
  }
  function homeCamera(){
    if (!window.map) return {};
    let cam = null;
    try { cam = fitCamera(HOME_BOUNDS, homePadding()); } catch (e) {}
    if (!cam || !isFinite(cam.zoom)) return {};
    return {center: cam.center, zoom: Math.max(3.2, Math.min(cam.zoom, 6)), pitch: isMobile() ? 40 : 50, bearing: 0};
  }
  let userMoved = false;
  const deep = () => /#s=/.test(location.hash) || /[?&](q|vigil)=/.test(location.search);
  const introOpen = () => !root.classList.contains('intro-skip');
  if (window.map){
    map.on('movestart', e => { if (e && e.originalEvent) userMoved = true; });
    if (!deep() && !introOpen()) map.jumpTo(homeCamera());
  }
  document.addEventListener('kl:points', () => { try { if (window.map && map.getStyle() && map.getStyle().layers) addClusters(); } catch (e) { console.warn('clusters', e); } });
  document.addEventListener('kl:data', () => {
    try { if (window.map && map.getStyle() && map.getStyle().layers) addClusters(); } catch (e) { console.warn('clusters', e); }
    buildCountries();
    if (isMobile()) setSheet(sheet, {quiet: true});
    if (!deep() && !introOpen() && !userMoved && window.map && !map.isMoving()) map.easeTo(Object.assign(homeCamera(), {duration: reduceMotion ? 0 : 600}));
  });

  /* ---------- placas a cualquier escala: cuadros dorados agrupados ---------- */
  const CLU_MAX = 14.6;   // desde aquí se ven las columnas una a una (columns.js)
  let CLU_FC = null;
  function goldSquare(size){
    const r = 2, px = size * r, c = document.createElement('canvas'); c.width = c.height = px;
    const g = c.getContext('2d'), b = Math.round(1.5 * r);
    g.fillStyle = '#1a140c'; g.fillRect(0, 0, px, px);
    const gr = g.createLinearGradient(0, 0, px, px);
    gr.addColorStop(0, '#f5dc96'); gr.addColorStop(0.55, '#d4af5e'); gr.addColorStop(1, '#9b7536');
    g.fillStyle = gr; g.fillRect(b, b, px - 2 * b, px - 2 * b);
    g.strokeStyle = 'rgba(255,248,220,0.45)'; g.lineWidth = r;
    g.strokeRect(b + r * 0.5, b + r * 0.5, px - 2 * b - r, px - 2 * b - r);
    return {img: g.getImageData(0, 0, px, px), r};
  }
  function addImages(){
    if (!map.hasImage('kl-badge')){ const b = goldSquare(22); map.addImage('kl-badge', b.img, {pixelRatio: b.r}); }
    if (!map.hasImage('kl-one')){ const b = goldSquare(16); map.addImage('kl-one', b.img, {pixelRatio: b.r}); }
  }
  function addClusters(){
    if (!window.map || !((VISIBLE && VISIBLE.length) || window.KL_OV) || map.getSource('kl-clu')) return;
    if (window.KL_OV && !window.KL_OV.ptsReady) return;   // v38: los cuadros esperan a data/v38/points.json (evento kl:points)
    // v38: en modo por teselas los cuadros salen de los puntos del resumen, en el mismo orden (mismo agrupado); sin id: openAt() baja la tesela
    if (!CLU_FC) CLU_FC = window.KL_OV ? {type: 'FeatureCollection', features: POINTS_FC.features} : {type: 'FeatureCollection', features: VISIBLE.map(s => ({type: 'Feature', properties: {id: s.id}, geometry: {type: 'Point', coordinates: [s.lo, s.la]}}))};
    addImages();
    map.addSource('kl-clu', {type: 'geojson', data: CLU_FC, cluster: true, clusterRadius: 56, clusterMaxZoom: 13.5, maxzoom: 14});
    const big = ['coalesce', ['get', 'point_count'], 1];
    // v55: cero números sobre el mapa — cuadros dorados limpios (sin cifras); los totales quedan en el panel.
    map.addLayer({id: 'kl-clu', type: 'symbol', source: 'kl-clu', maxzoom: CLU_MAX,
      filter: ['all', ['has', 'point_count'], ['any', ['<', ['get', 'point_count'], 50], ['>=', ['zoom'], 6]]],
      layout: {'icon-image': 'kl-badge', 'icon-allow-overlap': true, 'icon-ignore-placement': true,
        'icon-size': ['step', big, 0.78, 10, 0.88, 100, 1.0, 1000, 1.12],
        'symbol-sort-key': ['-', 0, big]},
      paint: {'icon-opacity': ['interpolate', ['linear'], ['zoom'], 13.6, 1, CLU_MAX, 0.4]}});
    map.addLayer({id: 'kl-one', type: 'symbol', source: 'kl-clu', maxzoom: CLU_MAX, filter: ['!', ['has', 'point_count']],
      layout: {'icon-image': 'kl-one', 'icon-allow-overlap': true, 'icon-ignore-placement': true, 'icon-size': ['interpolate', ['linear'], ['zoom'], 6, 0.9, 13, 1.1]}});
  }
  if (typeof addOverlays === 'function'){
    const _add = addOverlays;
    addOverlays = function(){ _add.apply(this, arguments); try { addClusters(); } catch (e) { console.warn('clusters', e); } };
  }
  (function wire(){
    if (!window.map){ setTimeout(wire, 200); return; }
    if (map.isStyleLoaded() && ((VISIBLE && VISIBLE.length) || window.KL_OV)) addClusters();
    map.on('click', 'kl-clu', e => { const f = e.features && e.features[0]; if (f) expand(f); });
    async function expand(f){
      const src = map.getSource('kl-clu');
      let z = 0; try { z = await src.getClusterExpansionZoom(f.properties.cluster_id); } catch (_) { z = map.getZoom() + 2; }
      map.easeTo({center: f.geometry.coordinates, zoom: Math.min(Math.max(z + 0.3, map.getZoom() + 1.2), 16.2), duration: reduceMotion ? 0 : 900, essential: true});
    }
    map.on('click', 'kl-one', e => { const f = e.features && e.features[0]; if (!f) return; if (f.properties.id == null) { openAt(f.geometry.coordinates[0], f.geometry.coordinates[1]); return; } (typeof clickStone === 'function' ? clickStone : openStone)(f.properties.id); });
    // Tolerancia de toque: una placa suelta o un grupo a menos de 14 px del dedo también se abre (zona ≥ 28 px; WCAG 2.5.8).
    map.on('click', e => {
      const L = ['kl-one', 'kl-clu'].filter(id => map.getLayer(id)); if (!L.length) return;
      if (map.queryRenderedFeatures(e.point, {layers: L}).length) return;      // ya lo atiende el clic exacto
      const r = 14, fs = map.queryRenderedFeatures([[e.point.x - r, e.point.y - r], [e.point.x + r, e.point.y + r]], {layers: L});
      if (!fs.length) return;
      const d = f => { const p = map.project(f.geometry.coordinates); return Math.hypot(p.x - e.point.x, p.y - e.point.y); };
      const f = fs.sort((a, b) => d(a) - d(b))[0];
      if (f.properties.cluster_id != null) expand(f); else if (f.properties.id == null) openAt(f.geometry.coordinates[0], f.geometry.coordinates[1]); else (typeof clickStone === 'function' ? clickStone : openStone)(f.properties.id);
    });
    for (const id of ['kl-clu', 'kl-one']){
      map.on('mouseenter', id, () => { map.getCanvas().style.cursor = 'pointer'; });
      map.on('mouseleave', id, () => { map.getCanvas().style.cursor = ''; });
    }
    // Clic en el mapa vacío: cierra la ficha (escritorio y teléfono). En el teléfono, si no hay ficha, baja la hoja.
    // Se ignora el botón derecho y Ctrl/Meta+clic para no cerrar al girar el mapa.
    const quiet = new Set(['glow', 'house-lights', 'sel-glow', 'bldg3d']);
    map.on('click', e => {
      if (typeof isRotateClick === 'function' && isRotateClick(e)) return;
      const r = 14;
      let hit = [];
      try {
        const box = [[e.point.x - r, e.point.y - r], [e.point.x + r, e.point.y + r]];
        hit = map.queryRenderedFeatures(box).filter(f => f.layer && !quiet.has(f.layer.id) && f.layer.source !== 'openmaptiles' && f.layer.source !== 'eox');
      } catch (_) {}
      if (hit.length) return;
      if ($('#detail') && !$('#detail').hidden){
        closeDetail(true);
        return;
      }
      if (isDesktopPanel() && panelOpen){ setPanel(false); return; }
      if (!isMobile()) return;
      if ((sheet === 'half' || sheet === 'full') && $('#detail').hidden) setSheet('peek');
    });
    map.on('dragstart', () => { if (isMobile() && sheet === 'full') setSheet('half'); });
  })();

  /* ---------- textos de los controles de MapLibre y del buscador en ES/DE/EN ---------- */
  function relabel(){
    const ml = T('ml') || {};
    if (window.map){
      try { map._locale = Object.assign({}, map._locale || {}, ml); } catch (e) {}   // textos que MapLibre vuelve a poner (p. ej. ubicación)
      const c = map.getContainer(), set = (sel, k) => c.querySelectorAll(sel).forEach(b => { if (ml[k]) { b.setAttribute('aria-label', ml[k]); b.title = ml[k]; } });
      set('.maplibregl-ctrl-zoom-in', 'NavigationControl.ZoomIn'); set('.maplibregl-ctrl-zoom-out', 'NavigationControl.ZoomOut');
      set('.maplibregl-ctrl-compass', 'NavigationControl.ResetBearing'); set('.maplibregl-ctrl-geolocate:not(.maplibregl-ctrl-geolocate-error)', 'GeolocateControl.FindMyLocation');
      set('.maplibregl-ctrl-attrib-button', 'AttributionControl.ToggleAttribution');
      const cv = map.getCanvas(); if (cv && ml['Map.Title']) cv.setAttribute('aria-label', ml['Map.Title']);
    }
    // En pantallas estrechas el texto largo del buscador se cortaba («…calle y ciuda»): versión corta.
    const qi = $('#q'); if (qi && isMobile() && (innerWidth < 480 || isLand())) qi.placeholder = T('searchPhShort');
    relabelTab();
  }
  document.querySelectorAll('.lang button').forEach(b => b.addEventListener('click', () => setTimeout(relabel, 0)));
  if (window.map) map.once('idle', relabel);

  /* ---------- Escape: cierra la ficha (después de un diálogo o menú abierto) ---------- */
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape' || e.defaultPrevented) return;
    if (document.querySelector('dialog[open]')) return;
    if (top.classList.contains('menu-open')){ e.preventDefault(); setMenu(false, true); return; }
    if (layers.classList.contains('open') && isMobile()){ e.preventDefault(); setLayers(false, true); return; }
    if ($('#detail') && !$('#detail').hidden){ e.preventDefault(); closeDetail(true); return; }
    if (isDesktopPanel() && panelOpen){ e.preventDefault(); setPanel(false); if (tab) tab.focus(); return; }
    if (isMobile() && !isLand() && sheet !== 'collapsed'){ e.preventDefault(); setSheet('collapsed'); if (handle) handle.focus(); }
  });

  /* ---------- foco: volver de la ficha y cerrar diálogos (WCAG 2.4.3) ---------- */
  let lastStone = null;
  // El foco al cerrar la ficha lo pone focusAfterClose (pestaña o asa), no el buscador oculto.
  new MutationObserver(() => { if (!$('#detail').hidden && typeof selected !== 'undefined' && selected) lastStone = selected; }).observe($('#detail'), {childList: true});
  let opener = null;
  document.addEventListener('click', e => { const b = e.target.closest('button,a'); if (b && !b.closest('dialog')) opener = b; }, true);
  document.querySelectorAll('dialog').forEach(d => d.addEventListener('close', () => {
    let t = opener;
    if (t && t.closest('#topMenu') && !top.classList.contains('menu-open')) t = isMobile() ? menuBtn : t;
    if (t && t.closest('#basemapsPanel') && !layers.classList.contains('open') && isMobile()) t = layersBtn;
    if (t && t.isConnected && t.getClientRects().length) setTimeout(() => t.focus(), 0);
  }));

  /* ---------- arranque y cambios de tamaño ---------- */
  function layout(){
    placeFoot(); applyI18n(); relabel();
    if (!isMobile()){ setMenu(false); setLayers(false); setSheet('peek', {quiet: true}); setPanel(panelOpen, {quiet: true}); }
    else {
      root.classList.remove('panel-collapsed');
      side.classList.remove('panel-collapsed');
      side.removeAttribute('aria-hidden');
      side.inert = false;
      if (tab) tab.hidden = true;
      setSheet(side.dataset.sheet || 'peek', {quiet: true});
    }
    if (window.map) map.resize();
  }
  for (const m of [mq, lq]) (m.addEventListener ? m.addEventListener('change', layout) : m.addListener(layout));
  window.addEventListener('resize', () => { if (isMobile() && !drag) setSheet(sheet, {quiet: true}); });
  // Al cerrar la introducción aparecen la cabecera y la hoja: medir de nuevo (si no, --top-h quedaría en 0).
  new MutationObserver(() => { if (!introOpen()) setTimeout(() => setSheet(sheet, {quiet: true}), 60); }).observe(root, {attributes: true, attributeFilter: ['class']});
  applyI18n();
  layout();
  if ((VISIBLE && VISIBLE.length) || window.KL_OV) buildCountries();
  /* ---------- v57: contador interactivo y filtro del mapa (Todo · Solo placas · Solo lámparas) ----------
     «N personas en el mapa» = placas en el mapa (los mismos datos que «N placas en el mapa») + lámparas (data/lamparas/index.json, campo n).
     Las dos fichas son botones con aria-pressed: pulsar una deja solo esa capa en el mapa; pulsarla otra vez vuelve a Todo.
     El filtro se aplica con visibility (nunca se quitan capas ni datos) y se vuelve a aplicar cada vez que el estilo cambia
     (Noche/Día, columnas que se montan al acercarse, inscripciones), siempre con el estilo cargado (mapStyleReady). Sin números sobre el mapa. */
  (function(){
    const KT = {
      es: {total: n => n + ' personas en el mapa', hint: 'Toca para filtrar', onlyP: 'Solo placas', onlyL: 'Solo lámparas', p: 'placas', l: 'lámparas', on: 'ACTIVO',
           pT: 'Mostrar solo las placas en el mapa (pulse otra vez para ver todo)', lT: 'Mostrar solo las lámparas en el mapa (pulse otra vez para ver todo)'},
      de: {total: n => n + ' Menschen auf der Karte', hint: 'Zum Filtern tippen', onlyP: 'Nur Steine', onlyL: 'Nur Lampen', p: 'Steine', l: 'Lampen', on: 'AKTIV',
           pT: 'Nur die Stolpersteine auf der Karte zeigen (erneut tippen für alle)', lT: 'Nur die Lampen auf der Karte zeigen (erneut tippen für alle)'},
      en: {total: n => n + ' people on the map', hint: 'Tap to filter', onlyP: 'Stones only', onlyL: 'Lamps only', p: 'stones', l: 'lamps', on: 'ACTIVE',
           pT: 'Show only the stones on the map (tap again to show all)', lT: 'Show only the lamps on the map (tap again to show all)'}
    };
    const kt = () => KT[lang] || KT.es;
    const box = $('#klCount'), st = $('#status'), bP = $('#klcPlaques'), bL = $('#klcLamps');
    if (!box || !st || !bP || !bL) return;
    // capas de las placas (app3d.js, columns.js, mapui.js, plaquetext.js) y de las lámparas (lamparas.js y las luces de ciudad de aquí)
    const PLAQUE_RE = /^(a[0-3]|stone-dots|glow|house-lights|stones|stones-\d+|stones-grooves|kl-clu|kl-one|plaque-text|sel|sel-glow)$/;
    const LAMP_IDS = ['lamp-light'], CUSTOM_PLAQUE = ['plaque-text'];
    const LC_SRC = 'kl-lampc', LC_HALO = 'kl-lampc-halo', LC_DOT = 'kl-lampc', LC_MAX = 14.6;   // desde z 14,6 se dibujan las lámparas 3D (lamparas.js)
    let mode = 'all', nLamps = null, applying = false;
    const nPlaques = () => (typeof TILEMODE !== 'undefined' && TILEMODE && window.KL_OV) ? window.KL_OV.ndata : ((typeof DATA !== 'undefined' && DATA && DATA.length) || 0);
    const readyText = () => { const n = nPlaques(); return n ? T('ready')(fmtNum(n)) : null; };

    function paint(){
      const n = nPlaques(), k = kt();
      if (!n || nLamps == null){ box.hidden = true; st.classList.remove('klc-quiet'); return; }
      $('#klcTotal').textContent = k.total(fmtNum(n + nLamps));
      $('#klcHint').textContent = mode === 'lamps' ? k.onlyL : mode === 'plaques' ? k.onlyP : k.hint;
      $('#klcNP').textContent = fmtNum(n); $('#klcLP').textContent = k.p;
      $('#klcNL').textContent = fmtNum(nLamps); $('#klcLL').textContent = k.l;
      bP.title = k.pT; bL.title = k.lT;
      bP.setAttribute('aria-pressed', String(mode === 'plaques')); bL.setAttribute('aria-pressed', String(mode === 'lamps'));
      box.querySelectorAll('.klc-badge').forEach(b => { b.textContent = k.on; });
      box.hidden = false;
      quietStatus();
    }
    // el aviso «N placas en el mapa. Escriba un nombre…» lo dice ya el contador: se oculta a la vista (sigue para lectores de pantalla);
    // los demás textos de #status (resultados, cargando, sin conexión) se ven como siempre.
    function quietStatus(){ st.classList.toggle('klc-quiet', !box.hidden && st.textContent === readyText()); }
    new MutationObserver(quietStatus).observe(st, {childList: true, characterData: true, subtree: true});

    function cityFC(){
      const list = (window.KLLamps && KLLamps.allCities && KLLamps.allCities()) || ((window.KLLamps && KLLamps.index && KLLamps.index() || {}).ciudades) || [];
      const feats = [];
      for (const e of list) if (e && isFinite(e.la) && isFinite(e.lo)) feats.push({type: 'Feature', properties: {k: e.key || e.k, n: e.n || 1}, geometry: {type: 'Point', coordinates: [e.lo, e.la]}});
      return {type: 'FeatureCollection', features: feats};
    }
    // luces de ciudad (solo con «Solo lámparas» y por debajo de z 14,6): un punto dorado por ciudad con lámparas, sin números
    function ensureCityLights(){
      if (map.getLayer(LC_DOT) || !(window.KLLamps && KLLamps.index && KLLamps.index())) return;
      if (!map.getSource(LC_SRC)) map.addSource(LC_SRC, {type: 'geojson', data: cityFC()});
      const vis = mode === 'lamps' ? 'visible' : 'none', sz = ['interpolate', ['linear'], ['ln', ['max', 1, ['get', 'n']]], 0, 1, 10, 2];
      const zr = (a, b, c) => ['interpolate', ['linear'], ['zoom'], 3, ['*', sz, a], 8, ['*', sz, b], 14, ['*', sz, c]];   // el zoom, arriba del todo (regla de MapLibre)
      map.addLayer({id: LC_HALO, type: 'circle', source: LC_SRC, maxzoom: LC_MAX, layout: {visibility: vis},
        paint: {'circle-radius': zr(3.2, 6, 12), 'circle-color': '#ffd56b', 'circle-opacity': base === 'day' ? 0.35 : 0.3, 'circle-blur': 1}});
      map.addLayer({id: LC_DOT, type: 'circle', source: LC_SRC, maxzoom: LC_MAX, layout: {visibility: vis},
        paint: {'circle-radius': zr(1.3, 2.3, 4.5), 'circle-color': '#f0d48a',
                'circle-stroke-color': base === 'day' ? '#5c4310' : '#1a140c', 'circle-stroke-width': 1}});
    }
    function setVis(id, v){ if (map.getLayer(id) && (map.getLayoutProperty(id, 'visibility') || 'visible') !== v) map.setLayoutProperty(id, 'visibility', v); }
    // el filtro solo deshace lo que él mismo ocultó: así nunca pisa la visibilidad que ponen otros módulos
    // (luces de casa de día, foto aérea de imagery.js, pruebas) ni la fuerza a 'visible' en cada 'idle'/'styledata'
    const hidByFilter = new Set();
    function hide(id){ if (map.getLayer(id) && (map.getLayoutProperty(id, 'visibility') || 'visible') !== 'none'){ map.setLayoutProperty(id, 'visibility', 'none'); hidByFilter.add(id); } }
    function restore(id){ if (!hidByFilter.has(id)) return; hidByFilter.delete(id); if (map.getLayer(id)) map.setLayoutProperty(id, 'visibility', 'visible'); }
    function apply(){
      if (applying || !window.map || typeof mapStyleReady !== 'function' || !mapStyleReady()) return;
      const style = map.getStyle(); if (!style || !style.layers) return;
      applying = true;
      try {
        if (mode === 'lamps') ensureCityLights();
        // las capas WebGL propias (type 'custom': inscripciones, lámparas) no salen en getStyle(): se nombran aparte
        for (const l of style.layers.concat(CUSTOM_PLAQUE.map(id => ({id})))){
          if (PLAQUE_RE.test(l.id)){ if (mode === 'lamps') hide(l.id); else restore(l.id); }
        }
        for (const id of LAMP_IDS){ if (mode === 'plaques') hide(id); else restore(id); }
        setVis(LC_HALO, mode === 'lamps' ? 'visible' : 'none'); setVis(LC_DOT, mode === 'lamps' ? 'visible' : 'none');
      } catch (e) { console.warn('filtro', e); }
      applying = false;
    }
    function setMode(m){
      m = (m === 'lamps' || m === 'plaques') ? m : 'all';
      if (m === mode) return;
      mode = m; paint(); apply();
      if (window.KLLamps && KLLamps.refreshFilter) KLLamps.refreshFilter();
      if (mode === 'lamps' && window.KLLamps && KLLamps.loadIndex) KLLamps.loadIndex().then(() => apply()).catch(() => {});
      if (window.map && map.triggerRepaint) map.triggerRepaint();
    }
    window.KLFilter = {get mode(){ return mode; }, set: setMode, apply, get lamps(){ return nLamps; }};
    bP.addEventListener('click', () => setMode(mode === 'plaques' ? 'all' : 'plaques'));
    bL.addEventListener('click', () => setMode(mode === 'lamps' ? 'all' : 'lamps'));
    // coherencia: abrir una placa (búsqueda, enlace, «Este día», rutas) la deja ver; elegir una lámpara en la búsqueda, también
    new MutationObserver(() => { if (mode === 'lamps' && !$('#detail').hidden) setMode('all'); }).observe($('#detail'), {attributes: true, attributeFilter: ['hidden']});
    $('#results').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.closest('[data-lamp]') || b.dataset.lamp){ if (mode === 'plaques') setMode('all'); } else if (mode === 'lamps') setMode('all'); }, true);
    ['#kl47RutasBtn', '#remember'].forEach(s => { const b = $(s); if (b) b.addEventListener('click', () => { if (mode !== 'all') setMode('all'); }, true); });
    document.querySelectorAll('.lang button').forEach(b => b.addEventListener('click', () => setTimeout(paint, 0)));

    // el número de lámparas sale del índice de las lámparas; se pide cuando el mapa ya está quieto, para no frenar la carga inicial
    function wantCount(){
      if (nLamps != null) return;
      if (!(window.KLLamps && KLLamps.loadIndex)) return void setTimeout(wantCount, 500);
      KLLamps.loadIndex().then(j => { const tot = (KLLamps.totalCount && KLLamps.totalCount()) || (j && isFinite(j.n) ? j.n : null); if (tot != null && isFinite(tot)){ nLamps = tot; paint(); if (mode !== 'all') apply(); } }).catch(() => {});
    }
    function hookMap(){
      if (!window.map || !map.on) return setTimeout(hookMap, 200);
      const onStyle = () => { if (mode !== 'all') apply(); };
      map.on('styledata', onStyle); map.on('style.load', () => { hidByFilter.clear(); setTimeout(onStyle, 0); }); map.on('idle', onStyle);
      map.once('idle', () => setTimeout(wantCount, 1200));
      const go = e => { const f = e.features && e.features[0]; if (!f) return; map.flyTo({center: f.geometry.coordinates, zoom: Math.max(map.getZoom() + 0.01, 15.2), pitch: Math.max(map.getPitch(), 55), duration: reduceMotion ? 0 : 1800, essential: true}); };
      map.on('click', LC_DOT, go);
      map.on('mouseenter', LC_DOT, () => { map.getCanvas().style.cursor = 'pointer'; });
      map.on('mouseleave', LC_DOT, () => { map.getCanvas().style.cursor = ''; });
    }
    hookMap();
    document.addEventListener('kl:data', () => { paint(); setTimeout(wantCount, 4000); });
    paint();
  })();
})();
