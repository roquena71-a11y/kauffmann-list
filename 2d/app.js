const norm = s => String(s||'').toLowerCase().replace(/ß/g,'ss').replace(/ä/g,'a').replace(/ö/g,'o').replace(/ü/g,'u')
  .normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,' ').trim();
const $ = s => document.querySelector(s);
let DATA = [], byId = new Map();
const map = L.map('map', {zoomControl:true}).setView([51.1, 10.4], 6);
const resizeMap = () => { try { map.invalidateSize(); } catch (e) {} };
window.addEventListener('resize', resizeMap);
if (window.visualViewport) visualViewport.addEventListener('resize', resizeMap);
setTimeout(resizeMap, 0);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
  maxZoom: 19,
  attribution: '&copy; OpenStreetMap'
}).addTo(map);
function clusterLabel(){
  let L='es';
  try { L = (localStorage.getItem('lang') || (navigator.language||'es')).slice(0,2); } catch (e) {}
  if (L==='de') return 'Gruppe von Stolpersteinen';
  if (L==='en') return 'Group of Stolpersteine';
  return 'Grupo de placas';
}
const cluster = L.markerClusterGroup({
  chunkedLoading:true,
  maxClusterRadius:48,
  spiderfyOnMaxZoom:true,
  iconCreateFunction(c){
    const n = c.getChildCount();
    const sz = n >= 1000 ? 40 : n >= 200 ? 34 : n >= 20 ? 28 : 24; // ≥ 24 px (WCAG 2.5.8)
    const tier = n >= 1000 ? 'xl' : n >= 200 ? 'lg' : n >= 20 ? 'md' : 'sm';
    return L.divIcon({
      className:'marker-cluster kl-cluster',
      iconSize:[sz,sz],
      iconAnchor:[sz/2,sz/2],
      html:'<span class="kl-cluster-sq kl-cluster-'+tier+'" aria-hidden="true"></span><span class="sr-only">'+esc(clusterLabel())+'</span>'
    });
  }
});
const icon = L.divIcon({className:'', iconSize:[12,12], iconAnchor:[6,6],
  html:'<span style="display:block;width:12px;height:12px;background:linear-gradient(135deg,#f0d48a,#c6a15b);border:1px solid #6b5424"></span>'});

function fixLabel(){
  let L='es';
  try { L = (localStorage.getItem('lang') || (navigator.language||'es')).slice(0,2); } catch (e) {}
  if (L==='de') return 'Korrigieren / entfernen';
  if (L==='en') return 'Correct / remove';
  return 'Corregir / retirar';
}
function popup(s){
  const name = plainTxt(s.n) || '—';
  const place = [plainTxt(s.a), s.c || s.cd, s.cc && s.cc!=='DE' ? s.cc : ''].filter(Boolean).join(', ');
  const fq = new URLSearchParams();
  if (s.id) fq.set('id', s.id);
  if (name && name!=='—') fq.set('name', name);
  if (place) fq.set('place', place);
  try { const L=(localStorage.getItem('lang')||'').slice(0,2); if (L) fq.set('lang', L); } catch (e) {}
  return '<strong>'+esc(name)+'</strong><br>'+esc(place)+
    (s.gm ? '<br><small>Posición aproximada (del edificio, por su dirección en OpenStreetMap)</small>' : '')+
    (s.disc ? '<br><small>Las fuentes no coinciden en la dirección (OpenStreetMap: «'+esc(plainTxt(s.a))+'»; otras fuentes: «'+esc(plainTxt(s.disc.alt))+'»). Ver la ficha en el mapa 3D.</small>' : '')+
    '<br><a href="../#s='+encodeURIComponent(s.id)+'">Abrir en el mapa 3D</a>'+
    '<br><a class="fix-link" href="../correcciones.html?'+esc(fq.toString())+'" target="_blank" rel="noopener">'+esc(fixLabel())+'</a>';
}
// v33: sin marcado HTML/wiki al mostrar (../dedupe.js, KLDedupe.inscInline); los datos no cambian
function plainTxt(t){ return t == null || t === '' ? '' : (window.KLDedupe && KLDedupe.inscInline ? KLDedupe.inscInline(t) : String(t)); }
function esc(s){ return String(s??'').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }

// Posición de DIBUJO (v19): dla/dlo si existen (columna sacada de un edificio hacia la acera); la de origen (la/lo) no se toca y es la que usan los enlaces de ruta y los datos.
const dpos = s => [s.dla ?? s.la, s.dlo ?? s.lo];
// v48 (auditoría): cada marcador es un botón (Leaflet le pone role=button): se le da nombre accesible (nombre y dirección),
// sin title para no añadir un globo nuevo al pasar el ratón.
const KLMarker = L.Marker.extend({
  _initIcon(){ L.Marker.prototype._initIcon.call(this); if (this._icon && this.options.klLabel) this._icon.setAttribute('aria-label', this.options.klLabel); }
});
const markerLabel = s => [plainTxt(s.n) || '—', plainTxt(s.a), s.c || s.cd].filter(Boolean).join(', ');
// v48 (auditoría): el marcador de la placa elegida en la lista se reutiliza; antes se añadía uno nuevo en cada clic y se quedaban todos.
let selMarker = null;
function show(s){
  if (selMarker) map.removeLayer(selMarker);
  selMarker = new KLMarker(dpos(s), {icon, klLabel: markerLabel(s)}).bindPopup(popup(s));
  map.flyTo(dpos(s), 17);
  selMarker.addTo(map).openPopup();
}
function search(){
  const q = norm($('#q').value);
  const list = $('#results');
  if (!q) { list.innerHTML=''; $('#status').textContent = DATA.length.toLocaleString('es')+' placas.'; return; }
  const words = q.split(' ');
  const out = [];
  for (const s of DATA) {
    const t = s._t;
    if (words.every(w => t.some(tok => tok.startsWith(w) || tok===w))) out.push(s);
    if (out.length >= 200) break;
  }
  $('#status').textContent = out.length + ' resultados';
  list.innerHTML = out.map(s => '<li><button data-id="'+esc(s.id)+'"><b>'+esc(plainTxt(s.n)||'—')+'</b><br><small>'+esc(plainTxt(s.a)||s.c||'')+'</small></button></li>').join('');
}
$('#q').addEventListener('input', () => { clearTimeout(search._t); search._t = setTimeout(search, 160); });
$('#results').addEventListener('click', e => { const b = e.target.closest('button'); if (b) show(byId.get(b.dataset.id)); });

// Fase 0: las placas con permiso escrito (solo para verse en este mapa) se leen de las teselas de ../data/v38, no de su archivo de origen.
const MAP_ONLY_FILES = {'../data/muenchen-added-20261213.json':'muenchen', '../data/wiensde-added-20261213.json':'wien_sde',
  '../data/leipzigab-added-20261213.json':'leipzig_ab', '../data/hamburg-added-20261220.json':'hamburg'};
const mapOnlyJson = u => fetch(u).then(r => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); });
async function mapOnlyStones(){
  const ov = await mapOnlyJson('../data/v38/lite.json');
  const ix = ov && ov.map_only;
  if (!ix || !ix.ranges || !Array.isArray(ix.tiles)) throw new Error('data/v38/lite.json: falta map_only');
  const tiles = await Promise.all(ix.tiles.map(i => mapOnlyJson('../data/v38/tiles/t' + String(i).padStart(4, '0') + '.json')));
  const found = new Map();
  for (const t of tiles){ const k = t.stones.length; t.added.forEach((s, i) => found.set(t.ix[k + i], s)); }
  const lists = {};
  for (const key of Object.keys(ix.ranges)){
    const [a, n] = ix.ranges[key], list = [];
    for (let i = a; i < a + n; i++){
      const s = found.get(i);
      if (!s || s.src !== key) throw new Error('data/v38: faltan placas de ' + key);
      list.push(s);
    }
    lists[key] = list;
  }
  return {ov, lists};
}
function mapOnlyList(m, key){
  if (!m.lists[key]) throw new Error('data/v38: falta la fuente ' + key);
  return {stones: m.lists[key], meta: null};
}
const mapOnlyP = mapOnlyStones();
mapOnlyP.catch(() => {});

Promise.all([
  '../data/stones.json',
  '../data/berlin-added-20261121.json',
  '../data/koeln-added-20261121.json',
  '../data/moenchengladbach-added-20261121.json',
  '../data/denhaag-added-20261121.json',
  '../data/krefeld-added-20261121.json',
  '../data/monza-added-20261121.json',
  '../data/viersen-added-20261121.json',
  '../data/memmingen-added-20261121.json',
  '../data/moers-added-20261121.json',
  '../data/grevenbroich-added-20261121.json',
  '../data/firenze-added-20261121.json',
  '../data/xanten-added-20261121.json',
  '../data/dresden-added-20261121.json',
  '../data/erkrath-added-20261121.json',
  '../data/dormagen-added-20261121.json',
  '../data/osm47-added-20261206.json',
  '../data/wd47-added-20261206.json',
  '../data/leipzig-added-20261206.json',
  '../data/wp47-added-20261206.json',
  '../data/wpgeo47-added-20261206.json',
  '../data/essen-added-20261210.json',
  '../data/duisburg-added-20261210.json',
  '../data/madrid-added-20261210.json',
  '../data/muenchen-added-20261213.json',
  '../data/wiensde-added-20261213.json',
  '../data/leipzigab-added-20261213.json',
  '../data/kiel-added-20261216.json',
  '../data/wesel-added-20261216.json',
  '../data/hamburg-added-20261220.json',
  '../data/penzberg-added-20261221.json'
].map(u => MAP_ONLY_FILES[u] ? mapOnlyP.then(m => mapOnlyList(m, MAP_ONLY_FILES[u])) : fetch(u).then(r => r.json()))).then(parts => {
  DATA = parts.reduce((acc, p) => acc.concat((p && p.stones) || []), []);
  for (const s of DATA) {
    s._t = norm([s.n, s.a, s.c, s.cd].join(' ')).split(' ');
    byId.set(s.id, s);
    cluster.addLayer(new KLMarker(dpos(s), {icon, klLabel: markerLabel(s)}).bindPopup(popup(s)));
  }
  map.addLayer(cluster);
  $('#status').textContent = DATA.length.toLocaleString('es') + ' placas. Escriba un nombre.';
  const m = /[#?]s=([^&]+)/.exec(location.hash + location.search);
  if (m && byId.has(decodeURIComponent(m[1]))) show(byId.get(decodeURIComponent(m[1])));
}).catch(() => { $('#status').textContent = 'No se pudieron cargar las placas.'; });

(function(){
  let L='es';
  try { L = (localStorage.getItem('lang') || (navigator.language||'es')).slice(0,2); } catch (e) {}
  const priv = {de:'Datenschutz', es:'Privacidad', en:'Privacy'};
  const corr = {de:'Korrekturen', es:'Correcciones', en:'Corrections'};
  const p = document.getElementById('legalPrivacy');
  const c = document.getElementById('legalCorrections');
  if (p && priv[L]) p.textContent = priv[L];
  if (c && corr[L]) c.textContent = corr[L];
})();
