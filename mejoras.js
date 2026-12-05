/* Kauffmann List — v47 (copia local, sin publicar): «Este día», rutas a pie (Hamburgo) y retrato de la persona en la ficha.
   Se carga después de app3d.js, columns.js y mapui.js. Usa map, byId, selected, openStone, closeDetail, detailCloseHtml,
   commonsThumb, commonsPage, esc, T, lang, KLUI. Datos: data/v47/ (los genera _v47/build_*.py a partir de data/v38).
   Si un archivo no llega (sin conexión y sin guardar), el botón no hace nada visible y la ficha queda como siempre. */
(function(){
  'use strict';
  if (typeof map === 'undefined' && typeof initMap === 'undefined') return;
  const Q = new URLSearchParams(location.search);
  const J = {};
  const getJ = u => J[u] || (J[u] = fetch(u).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).catch(e => { delete J[u]; throw e; }));
  const narrow = () => matchMedia('(max-width: 760px)').matches;
  const $d = () => document.getElementById('detail');
  let mode = null;           // null | {k:'dia', ids:Set} | {k:'rutas'} | {k:'ruta', r, ids:Set}
  let markers = [];

  /* ---------- mapa: marcadores y línea ---------- */
  function clearMap(){
    markers.forEach(m => m.remove()); markers = [];
    try { if (map.getLayer('kl47-route')) map.removeLayer('kl47-route'); if (map.getLayer('kl47-route-glow')) map.removeLayer('kl47-route-glow'); if (map.getSource('kl47-route')) map.removeSource('kl47-route'); } catch (e) {}
  }
  function addLine(coords){
    if (!map.getStyle()) return;
    try {
      if (map.getSource('kl47-route')) map.getSource('kl47-route').setData({type:'Feature', properties:{}, geometry:{type:'LineString', coordinates:coords}});
      else {
        map.addSource('kl47-route', {type:'geojson', data:{type:'Feature', properties:{}, geometry:{type:'LineString', coordinates:coords}}});
        map.addLayer({id:'kl47-route-glow', type:'line', source:'kl47-route', layout:{'line-cap':'round','line-join':'round'}, paint:{'line-color':'#f0d48a','line-width':12,'line-opacity':0.22,'line-blur':4}});
        map.addLayer({id:'kl47-route', type:'line', source:'kl47-route', layout:{'line-cap':'round','line-join':'round'}, paint:{'line-color':'#f0d48a','line-width':4,'line-dasharray':[1.2,1.4]}});
      }
    } catch (e) { console.warn('kl47 line', e); }
  }
  // al cambiar el mapa base (Noche/Día/Hoy) MapLibre borra las capas: se vuelve a poner la línea de la ruta
  const reLine = () => { if (mode && mode.k === 'ruta' && !map.getSource('kl47-route')) addLine(mode.r.stops.map(s => [s.lo, s.la])); };
  function marker(lnglat, cls, txt, title, onClick){
    const e = document.createElement('button'); e.type = 'button'; e.className = 'kl47-pin ' + cls; if (txt != null) e.textContent = txt;
    if (title){ e.title = title; e.setAttribute('aria-label', title); }
    e.addEventListener('click', ev => { ev.stopPropagation(); onClick && onClick(); });
    const m = new maplibregl.Marker({element:e}).setLngLat(lnglat).addTo(map); markers.push(m); return m;
  }
  function fit(pts, opts){
    if (!pts.length) return;
    const b = new maplibregl.LngLatBounds(); pts.forEach(p => b.extend(p));
    const pad = narrow() ? {top:80, bottom:Math.round(innerHeight * 0.48), left:30, right:30} : {top:70, bottom:70, left:60, right:90};
    map.fitBounds(b, Object.assign({padding:pad, duration: (typeof reduceMotion !== 'undefined' && reduceMotion) ? 0 : 1600}, opts));
  }

  /* ---------- panel (usa #detail, como la ficha) ---------- */
  function show(html){
    const d = $d(); if (!d) return;
    selected = null; if (typeof refreshSel === 'function') refreshSel();
    if (window.KLCols && KLCols.hideTip) KLCols.hideTip();
    d.innerHTML = detailCloseHtml() + html;
    d.classList.add('kl47'); d.hidden = false; d.scrollTop = 0;
    const r = document.getElementById('results'); if (r) r.hidden = true;
    document.getElementById('back').onclick = close;
    if (window.KLUI && typeof KLUI.setPanel === 'function') KLUI.setPanel(true);
    if (window.KLUI && typeof KLUI.setSheet === 'function' && narrow()) try { KLUI.setSheet('half'); } catch (e) {}
  }
  function close(){ mode = null; clearMap(); const d = $d(); if (d) d.classList.remove('kl47'); closeDetail(true); }
  function bindOpen(root){
    root.querySelectorAll('[data-open]').forEach(b => b.onclick = () => openStone(b.dataset.open));
  }

  /* ---------- paso 2: «Este día» ---------- */
  function today(){
    const q = /^(\d\d)-(\d\d)$/.exec(Q.get('dia') || '');
    if (q) return {m:+q[1], d:+q[2]};
    const n = new Date(); return {m:n.getMonth() + 1, d:n.getDate()};
  }
  const fmtDay = (m, d) => new Date(2000, m - 1, d).toLocaleDateString(lang, {day:'numeric', month:'long'});
  const fmtFull = (y, m, d) => new Date(y, m - 1, d).toLocaleDateString(lang, {day:'numeric', month:'numeric', year:'numeric'});
  async function openDia(){
    const t = today(), mm = String(t.m).padStart(2, '0'), dd = String(t.d).padStart(2, '0');
    let pack; try { pack = await getJ('data/v47/dias/' + mm + '.json'); } catch (e) { return; }
    const L = (pack.d && pack.d[dd]) || [];
    const Y = new Date().getFullYear();
    mode = {k:'dia', ids:new Set(L.map(x => x[0]))};
    clearMap();
    const SHOW = 60;
    const li = x => `<li><button type="button" class="kl47-row" data-open="${esc(x[0])}"><span class="kl47-nm">${esc(x[1])}</span><span class="kl47-meta">${esc([x[3], T('x47Born')(fmtFull(x[2], t.m, t.d))].filter(Boolean).join(' · '))}</span><span class="kl47-ago">${esc(T('x47Ago')(Y - x[2]))}</span></button></li>`;
    show(`<h2>${esc(T('x47DiaTitle')(fmtDay(t.m, t.d)))}</h2>
      <p class="place">${L.length ? esc(T('x47DiaSub')(L.length)) : esc(T('x47DiaNone'))}</p>
      <ol class="kl47-list" id="kl47List">${L.slice(0, SHOW).map(li).join('')}</ol>
      ${L.length > SHOW ? `<button type="button" class="kl47-more" id="kl47More">${esc(T('x47DiaMore')(L.length - SHOW))}</button>` : ''}`);
    bindOpen($d());
    const more = document.getElementById('kl47More');
    if (more) more.onclick = () => { document.getElementById('kl47List').innerHTML = L.map(li).join(''); more.remove(); bindOpen($d()); };
    L.forEach(x => marker([x[4], x[5]], 'dot', null, x[1] + ' * ' + x[2], () => openStone(x[0])));
    if (L.length) fit(L.map(x => [x[4], x[5]]), {maxZoom:11, pitch:25, bearing:0});
  }

  /* ---------- paso 1: rutas a pie ---------- */
  async function openRutas(){
    let R; try { R = await getJ('data/v47/rutas-hamburg.json'); } catch (e) { return; }
    mode = {k:'rutas'}; clearMap();
    show(`<h2>${esc(T('x47RutasTitle'))}</h2><p class="place">${esc(T('x47RutasSub'))}</p>
      <ol class="kl47-list">${R.rutas.map((r, i) => `<li><button type="button" class="kl47-row kl47-route" data-route="${i}">
        <span class="kl47-nm">${esc(r.barrio || r.calle)}</span>
        <span class="kl47-meta">${esc(T('x47RouteFrom')(r.calle))}</span>
        <span class="kl47-tot"><b>${esc(T('x47Stops')(r.stops.length))}</b><b>${esc(T('x47People')(r.p))}</b><b>${esc(T('x47Km')(r.pie))}</b><b>${esc(T('x47Min')(r.min))}</b></span></button></li>`).join('')}</ol>`);
    $d().querySelectorAll('[data-route]').forEach(b => b.onclick = () => openRuta(R.rutas[+b.dataset.route]));
    R.rutas.forEach(r => marker([r.stops[0].lo, r.stops[0].la], 'start', r.barrio || r.calle, r.barrio || r.calle, () => openRuta(r)));   // nombre del barrio (no un número: el mapa ya pinta cifras de placas)
    fit(R.rutas.map(r => [r.stops[0].lo, r.stops[0].la]), {maxZoom:13, pitch:30, bearing:0});
  }
  function gmaps(r){
    const p = s => s.la + ',' + s.lo, st = r.stops;
    return 'https://www.google.com/maps/dir/?api=1&travelmode=walking&origin=' + p(st[0]) + '&destination=' + p(st[st.length - 1]) +
      (st.length > 2 ? '&waypoints=' + encodeURIComponent(st.slice(1, -1).slice(0, 9).map(p).join('|')) : '');
  }
  function openRuta(r){
    mode = {k:'ruta', r, ids:new Set(r.stops.flatMap(s => s.ids))};
    clearMap();
    show(`<button type="button" class="kl47-backlink" id="kl47BackAll">${esc(T('x47BackRoutes'))}</button>
      <h2>${esc(r.barrio || r.calle)}</h2><p class="place">${esc(T('x47RouteFrom')(r.calle))} · Hamburg</p>
      <div class="kl47-totals"><div><b>${r.stops.length}</b>${esc(T('x47Stops')(r.stops.length).replace(/^\d+\s*/, ''))}</div><div><b>${r.p}</b>${esc(T('x47People')(r.p).replace(/^\d+\s*/, ''))}</div><div><b>${esc(T('x47Km')(r.pie))}</b>&nbsp;</div><div><b>${esc(T('x47Min')(r.min))}</b>&nbsp;</div></div>
      <div class="actions"><a href="${esc(gmaps(r))}" target="_blank" rel="noopener noreferrer">${esc(T('x47RouteStart'))}</a></div>
      <ol class="kl47-stops">${r.stops.map((s, i) => `<li><span class="kl47-num">${i + 1}</span><span class="kl47-who"><b>${esc(s.a)}</b>${s.n.slice(0, 4).map((n, k) => `<button type="button" class="kl47-name" data-open="${esc(s.ids[k])}">${esc(n)}</button>`).join(', ')}${s.n.length > 4 ? ' <span class="kl47-meta">' + esc(T('x47More')(s.n.length - 4)) + '</span>' : ''}</span><span class="kl47-dist">${i ? '+' + esc(T('x47Km')(Math.round(s.m * 1.3))) : ''}</span></li>`).join('')}</ol>
      <p class="note">${esc(T('x47RutasSub'))}</p>`);
    bindOpen($d());
    document.getElementById('kl47BackAll').onclick = openRutas;
    addLine(r.stops.map(s => [s.lo, s.la]));
    r.stops.forEach((s, i) => marker([s.lo, s.la], 'num', String(i + 1), s.a, () => openStone(s.ids[0])));
    fit(r.stops.map(s => [s.lo, s.la]), {maxZoom:16.6, pitch:50, bearing:-18});
  }

  /* ---------- paso 5: retrato (P18 de Wikidata) en la ficha ---------- */
  function portrait(s){
    const qs = [s, ...(s._also || [])].map(r => r.p).filter(Boolean);
    if (!qs.length) return;
    getJ('data/v47/retratos.json').then(pack => {
      const rec = qs.map(q => pack.p[q]).find(Boolean);
      if (!rec || selected !== s.id) return;
      const d = $d(); if (!d || d.querySelector('figure.kl47-portrait')) return;
      const anchor = d.querySelector('#inscDates') || d.querySelector('.place');
      if (!anchor) return;
      const fig = document.createElement('figure'); fig.className = 'kl47-portrait';
      const lname = /^public domain$/i.test(rec.l) ? T('x47PD') : rec.l;
      const lic = rec.u ? `<a href="${esc(rec.u)}" target="_blank" rel="noopener noreferrer license">${esc(lname)}</a>` : esc(lname);
      const who = /^(unknown|anonym|photographer not credited|author of this photo is unknown|unbekannt|ungenannt|not credited)/i.test(rec.a || '') ? '' : rec.a;   // «autor desconocido» en el idioma de la página
      const cap = esc(T('x47Portrait')(who, '\u0000')).replace('\u0000', lic);
      fig.innerHTML = `<a href="${commonsPage(rec.f)}" target="_blank" rel="noopener noreferrer"><img src="${commonsThumb(rec.f, 360)}" srcset="${commonsThumb(rec.f, 360)} 1x, ${commonsThumb(rec.f, 720)} 2x" alt="${esc(T('x47PortraitAlt')(s._n || s.n || ''))}" decoding="async"></a><figcaption>${cap}</figcaption>`;
      fig.hidden = true;   // solo aparece si la imagen carga de verdad; si no (sin conexión, archivo borrado), la ficha queda como siempre
      const img = fig.querySelector('img');
      img.onload = () => { fig.hidden = false; };
      img.onerror = () => fig.remove();
      anchor.parentNode.insertBefore(fig, anchor.nextSibling);
    }).catch(() => {});
  }

  /* ---------- enganches ---------- */
  function onDetail(s){
    const d = $d(); if (d) d.classList.remove('kl47');
    portrait(s);
    if (mode && (mode.k === 'dia' || mode.k === 'ruta') && mode.ids && mode.ids.has(s.id) && d){
      const b = document.createElement('button'); b.type = 'button'; b.className = 'kl47-backlink';
      b.textContent = T(mode.k === 'ruta' ? 'x47BackRoute' : 'x47Back');
      const m = mode; b.onclick = () => { if (m.k === 'ruta') openRuta(m.r); else openDia(); };
      const head = d.querySelector('.detail-head'); (head ? head.parentNode : d).insertBefore(b, head ? head.nextSibling : d.firstChild);
    }
  }
  function rerender(){ if (!mode) return; if (mode.k === 'dia' && !selected) openDia(); else if (mode.k === 'rutas') openRutas(); else if (mode.k === 'ruta' && !selected) openRuta(mode.r); }
  window.KLMejoras = {onDetail, openDia, openRutas, openRuta, close, state: () => ({mode: mode && mode.k, markers: markers.length, line: !!(map && map.getSource && map.getSource('kl47-route'))})};
  const bDia = document.getElementById('kl47DiaBtn'), bRutas = document.getElementById('kl47RutasBtn');
  if (bDia) bDia.onclick = openDia;
  if (bRutas) bRutas.onclick = openRutas;
  document.querySelectorAll('.lang button').forEach(b => b.addEventListener('click', () => setTimeout(rerender, 0)));
  const boot = () => { if (!window.map || !map.on) return setTimeout(boot, 300); map.on('style.load', reLine); map.on('styledata', reLine);
    if (Q.get('ver') === 'dia') setTimeout(openDia, 400); if (Q.get('ver') === 'rutas') setTimeout(openRutas, 400); };
  boot();
})();
