/* Lista Kauffmann — capa «Lámparas» (v52): una lámpara pequeña flotante por persona de Wikidata (CC0) que vivió en una ciudad
   (residencia P551; barrios y distritos consolidados en su ciudad: Praha I…XX → Praha) y NO tiene placa en el mapa; desde la v52
   también quien no tiene ninguna residencia en Wikidata, en su ciudad de NACIMIENTO (P19; lámpara con t = 'n', «Nació en»).
   Wikidata solo da la ciudad, no la calle: la lámpara marca la CIUDAD, no la casa.
   Modo «todos» (aprobado por Carlos, v50): de lejos, una lámpara grande de la ciudad sobre el ayuntamiento (ancla OSM, ODbL; si OSM no
   tiene ayuntamiento, el centro de la ciudad según Wikidata, CC0); al acercarse (z 16,1–16,9, transición suave de tamaño y brillo) se abre
   un cielo ordenado con la lámpara de cada persona, por apellido, en anillos alrededor del ancla, a ≥ 60 m (en planta) de cualquier placa.
   Las placas y sus columnas doradas no se tocan.
   Se carga después de columns.js. Usa map, base, lang, I18N, esc, M_LAT, reduceMotion y sourceSearchItems de app3d.js.
   Datos (tools/lamparas_v52.py), nada en la carga inicial:
     data/lamparas/index.json      índice compacto de ciudades (desde z 11 o al buscar) → las lámparas de ciudad;
     data/lamparas/c/<ciudad>.json las lámparas de una ciudad (al acercarse a z ≥ 14,6, al abrir su lista o al elegir un resultado);
     data/lamparas/buscar/<a>.json índice de búsqueda por inicial de palabra (solo al escribir en la búsqueda). */
(function(){
  'use strict';
  const Z_MIN = 14.6;                                   // igual que las columnas
  const LAYER_ID = 'lamp-light';
  const SKY_Z0 = 16.1, SKY_Z1 = 16.9;                   // el cielo aparece poco a poco entre 16,1 y 16,9 (centro 16,5)
  const CITY_Z0 = 16.6, CITY_Z1 = 17.3;                 // la lámpara de la ciudad se va poco a poco entre 16,6 y 17,3
  const NAMES_Z = 18.2, NAMES_MAX = 6, SKY_SC = 0.45, REBASE_M = 15000;
  const IDX_URL = 'data/lamparas/index.json', CDIR = 'data/lamparas/c/', SDIR = 'data/lamparas/buscar/';
  const CDEC_IDX_URL = 'data/cdec/index.json', CDEC_CDIR = 'data/cdec/c/', CDEC_SDIR = 'data/cdec/buscar/';
  const WO2_IDX_URL = 'data/wo2/index.json', WO2_CDIR = 'data/wo2/c/', WO2_SDIR = 'data/wo2/buscar/';
  const IDX_Z = 11, CITY_LOAD_Z = 14.6;                  // índice de ciudades desde z 11; lámparas de una ciudad desde z 14,6 (cuando se dibujan)
  const CITIES = [];                                    // del índice: {key, file, la, lo, n, r (grados), meta, state}

  // ---------- textos (ES/DE/EN, los idiomas de la interfaz) ----------
  const S = {
    es:{ lampLamparas:'Lámparas conmemorativas',
      lampLabel:(n,a)=>`Lámpara conmemorativa de ${n}, vivió en ${a}. Pulse Intro para abrir la placa.`,
      lampLabelBorn:(n,a)=>`Lámpara conmemorativa de ${n}, nació en ${a}. Pulse Intro para abrir la placa.`,
      cityTip:(c)=>c, cityLabel:(c,n)=>`Lámpara de la ciudad de ${c}: ${n} personas. Pulse Intro para ver la lista.`,
      listKicker:'Lámpara de la ciudad',
      listNote:(c,n)=>`${n} personas de Wikidata (CC0) que vivieron en ${c} y no tienen placa en el mapa, por apellido. Wikidata solo da la ciudad, no la calle: la lámpara marca la ciudad, no la casa.`,
      filterPh:'Filtrar nombres…', listCount:(k,n)=>`${k} de ${n}`, resHead:(n)=>`Lámparas (vivieron o nacieron en la ciudad, sin dirección): ${n}`,
      resMeta:(c)=>`Vivió en ${c} · su lámpara en el cielo sobre el ayuntamiento`, resMore:(n)=>`y ${n} más: escriba más letras`,
      plaqueKicker:'Placa conmemorativa digital', hereLived:'Vivió en', hereBorn:'Nació en', rowBorn:'nació aquí',
      plaqueCity:'La lámpara marca la ciudad, no la casa: Wikidata solo da la ciudad de residencia, no la calle. Por eso su lámpara está en el cielo, sobre el ayuntamiento.',
      plaqueNote:'Esta es una placa digital conmemorativa. No es un Stolperstein ni sustituye a la piedra real: esta persona no tiene placa en el mapa.',
      plaqueFuture:'Cuando se coloque una piedra real, la lámpara se convertirá en una columna dorada.',
      plaqueSrc:'Datos: Wikidata (CC0). Lugar de la lámpara: ayuntamiento, © OpenStreetMap contributors (ODbL).',
      resMetaWd:(c)=>`Vivió en ${c} · su lámpara en el cielo sobre el centro de la ciudad`,
      resMetaBorn:(c)=>`Nació en ${c} · su lámpara en el cielo sobre el ayuntamiento`,
      resMetaBornWd:(c)=>`Nació en ${c} · su lámpara en el cielo sobre el centro de la ciudad`,
      listNoteMix:(c,n,nv,nn)=>`${n} personas de Wikidata (CC0) sin placa en el mapa, por apellido: ${nv} vivieron en ${c} y ${nn} nacieron allí (Wikidata no da dónde vivieron). Wikidata solo da la ciudad, no la calle: la lámpara marca la ciudad, no la casa.`,
      plaqueBirth:'La lámpara marca su ciudad de nacimiento, no su casa: Wikidata no da dónde vivió esta persona, solo dónde nació. Por eso su lámpara está en el cielo, sobre el ayuntamiento de su ciudad natal.',
      plaqueBirthWd:'La lámpara marca su ciudad de nacimiento, no su casa: Wikidata no da dónde vivió esta persona, solo dónde nació. Por eso su lámpara está en el cielo, sobre el centro de su ciudad natal.',
      plaqueCityWd:'La lámpara marca la ciudad, no la casa: Wikidata solo da la ciudad de residencia, no la calle. Por eso su lámpara está en el cielo, sobre el centro de la ciudad.',
      plaqueSrcWd:'Datos: Wikidata (CC0). Lugar de la lámpara: centro de la ciudad según Wikidata (CC0).',
      cdecLabel:'Fondazione CDEC — I nomi della Shoah Italiana',
      plaqueCityCdec:'La lámpara marca la ciudad, no la casa: la Fondazione CDEC solo da la ciudad de residencia, no la calle. Por eso su lámpara está en el cielo, sobre la ciudad.',
      plaqueBirthCdec:'La lámpara marca su ciudad de nacimiento, no su casa: la Fondazione CDEC no da dónde vivió esta persona, solo dónde nació. Por eso su lámpara está en el cielo, sobre su ciudad natal.',
      plaqueSrcCdec:'Datos: Fondazione CDEC — I nomi della Shoah Italiana (CC BY 4.0). Lugar de la lámpara: centro de la ciudad.',
      plaqueSrcCdecOsm:'Datos: Fondazione CDEC — I nomi della Shoah Italiana (CC BY 4.0). Lugar de la lámpara: ayuntamiento, © OpenStreetMap contributors (ODbL).',
      listNoteCdec:(c,n)=>`${n} personas de la Fondazione CDEC (CC BY 4.0) vinculadas a ${c} sin placa en el mapa, por apellido. La lámpara marca la ciudad, no la casa.`,
      listNoteBoth:(c,n)=>`${n} personas de Wikidata (CC0) y Fondazione CDEC (CC BY 4.0) vinculadas a ${c} sin placa en el mapa, por apellido. La lámpara marca la ciudad, no la casa.`,
      wo2Label:'WO2 Personen Oorlogsbronnen (Stichting WO2Net)',
      plaqueCityWo2:'La lámpara marca la ciudad, no la casa: WO2 Personen Oorlogsbronnen solo da la ciudad de residencia, no la calle. Por eso su lámpara está en el cielo, sobre la ciudad.',
      plaqueBirthWo2:'La lámpara marca su ciudad de nacimiento, no su casa: WO2 Personen Oorlogsbronnen no da dónde vivió esta persona, solo dónde nació. Por eso su lámpara está en el cielo, sobre su ciudad natal.',
      plaqueSrcWo2:'Datos: WO2 Personen Oorlogsbronnen — Stichting WO2Net (CC BY-SA 4.0). Lugar de la lámpara: centro de la ciudad (WO2 Thesaurus / Wikidata, CC0 1.0).',
      plaqueSrcWo2Osm:'Datos: WO2 Personen Oorlogsbronnen — Stichting WO2Net (CC BY-SA 4.0). Lugar de la lámpara: ayuntamiento, © OpenStreetMap contributors (ODbL).',
      listNoteWo2:(c,n)=>`${n} personas de WO2 Personen Oorlogsbronnen (CC BY-SA 4.0) vinculadas a ${c} sin placa en el mapa, por apellido. La lámpara marca la ciudad, no la casa.`,
      listNoteMulti:(c,n,srcs)=>`${n} personas (${srcs}) vinculadas a ${c} sin placa en el mapa, por apellido. La lámpara marca la ciudad, no la casa.`,
      tapHint:'Toca otra vez para ver la placa', plaqueClose:'Cerrar la placa' },
    de:{ lampLamparas:'Gedenklampen',
      lampLabel:(n,a)=>`Gedenklampe für ${n}, wohnte in ${a}. Eingabetaste öffnet die Gedenktafel.`,
      lampLabelBorn:(n,a)=>`Gedenklampe für ${n}, geboren in ${a}. Eingabetaste öffnet die Gedenktafel.`,
      cityTip:(c)=>c, cityLabel:(c,n)=>`Lampe der Stadt ${c}: ${n} Personen. Eingabetaste öffnet die Liste.`,
      listKicker:'Lampe der Stadt',
      listNote:(c,n)=>`${n} Personen aus Wikidata (CC0), die in ${c} wohnten und keinen Stein auf der Karte haben, nach Nachnamen. Wikidata nennt nur die Stadt, keine Straße: Die Lampe markiert die Stadt, nicht das Haus.`,
      filterPh:'Namen filtern…', listCount:(k,n)=>`${k} von ${n}`, resHead:(n)=>`Lampen (wohnten oder geboren in der Stadt, ohne Adresse): ${n}`,
      resMeta:(c)=>`Wohnte in ${c} · ihre Lampe im Himmel über dem Rathaus`, resMore:(n)=>`und ${n} weitere: mehr Buchstaben eingeben`,
      plaqueKicker:'Digitale Gedenktafel', hereLived:'Wohnte in', hereBorn:'Geboren in', rowBorn:'hier geboren',
      plaqueCity:'Die Lampe markiert die Stadt, nicht das Haus: Wikidata nennt nur den Wohnort, keine Straße. Deshalb schwebt ihre Lampe im Himmel über dem Rathaus.',
      plaqueNote:'Dies ist eine digitale Gedenktafel. Sie ist kein Stolperstein und ersetzt den echten Stein nicht: Für diese Person gibt es keinen Stein auf der Karte.',
      plaqueFuture:'Sobald ein echter Stein verlegt wird, wird die Lampe zu einer goldenen Säule.',
      plaqueSrc:'Daten: Wikidata (CC0). Ort der Lampe: Rathaus, © OpenStreetMap contributors (ODbL).',
      resMetaWd:(c)=>`Wohnte in ${c} · ihre Lampe im Himmel über der Stadtmitte`,
      resMetaBorn:(c)=>`Geboren in ${c} · ihre Lampe im Himmel über dem Rathaus`,
      resMetaBornWd:(c)=>`Geboren in ${c} · ihre Lampe im Himmel über der Stadtmitte`,
      listNoteMix:(c,n,nv,nn)=>`${n} Personen aus Wikidata (CC0) ohne Stein auf der Karte, nach Nachnamen: ${nv} wohnten in ${c}, ${nn} wurden dort geboren (Wikidata nennt keinen Wohnort). Wikidata nennt nur die Stadt, keine Straße: Die Lampe markiert die Stadt, nicht das Haus.`,
      plaqueBirth:'Die Lampe markiert den Geburtsort, nicht das Haus: Wikidata nennt keinen Wohnort dieser Person, nur den Geburtsort. Deshalb schwebt ihre Lampe im Himmel über dem Rathaus ihrer Geburtsstadt.',
      plaqueBirthWd:'Die Lampe markiert den Geburtsort, nicht das Haus: Wikidata nennt keinen Wohnort dieser Person, nur den Geburtsort. Deshalb schwebt ihre Lampe im Himmel über der Mitte ihrer Geburtsstadt.',
      plaqueCityWd:'Die Lampe markiert die Stadt, nicht das Haus: Wikidata nennt nur den Wohnort, keine Straße. Deshalb schwebt ihre Lampe im Himmel über der Stadtmitte.',
      plaqueSrcWd:'Daten: Wikidata (CC0). Ort der Lampe: Stadtmitte laut Wikidata (CC0).',
      cdecLabel:'Fondazione CDEC — I nomi della Shoah Italiana',
      plaqueCityCdec:'Die Lampe markiert die Stadt, nicht das Haus: Die Fondazione CDEC nennt nur den Wohnort, keine Straße. Deshalb schwebt ihre Lampe im Himmel über der Stadt.',
      plaqueBirthCdec:'Die Lampe markiert den Geburtsort, nicht das Haus: Die Fondazione CDEC nennt keinen Wohnort dieser Person, nur den Geburtsort. Deshalb schwebt ihre Lampe im Himmel über ihrer Geburtsstadt.',
      plaqueSrcCdec:'Daten: Fondazione CDEC — I nomi della Shoah Italiana (CC BY 4.0). Ort der Lampe: Stadtmitte.',
      plaqueSrcCdecOsm:'Daten: Fondazione CDEC — I nomi della Shoah Italiana (CC BY 4.0). Ort der Lampe: Rathaus, © OpenStreetMap contributors (ODbL).',
      listNoteCdec:(c,n)=>`${n} Personen aus der Fondazione CDEC (CC BY 4.0) mit Bezug zu ${c} ohne Stein auf der Karte, nach Nachnamen. Die Lampe markiert die Stadt, nicht das Haus.`,
      listNoteBoth:(c,n)=>`${n} Personen aus Wikidata (CC0) und Fondazione CDEC (CC BY 4.0) mit Bezug zu ${c} ohne Stein auf der Karte, nach Nachnamen. Die Lampe markiert die Stadt, nicht das Haus.`,
      wo2Label:'WO2 Personen Oorlogsbronnen (Stichting WO2Net)',
      plaqueCityWo2:'Die Lampe markiert die Stadt, nicht das Haus: WO2 Personen Oorlogsbronnen nennt nur den Wohnort, keine Straße. Deshalb schwebt ihre Lampe im Himmel über der Stadt.',
      plaqueBirthWo2:'Die Lampe markiert den Geburtsort, nicht das Haus: WO2 Personen Oorlogsbronnen nennt keinen Wohnort dieser Person, nur den Geburtsort. Deshalb schwebt ihre Lampe im Himmel über ihrer Geburtsstadt.',
      plaqueSrcWo2:'Daten: WO2 Personen Oorlogsbronnen — Stichting WO2Net (CC BY-SA 4.0). Ort der Lampe: Stadtmitte (WO2 Thesaurus / Wikidata, CC0 1.0).',
      plaqueSrcWo2Osm:'Daten: WO2 Personen Oorlogsbronnen — Stichting WO2Net (CC BY-SA 4.0). Ort der Lampe: Rathaus, © OpenStreetMap contributors (ODbL).',
      listNoteWo2:(c,n)=>`${n} Personen aus WO2 Personen Oorlogsbronnen (CC BY-SA 4.0) mit Bezug zu ${c} ohne Stein auf der Karte, nach Nachnamen. Die Lampe markiert die Stadt, nicht das Haus.`,
      listNoteMulti:(c,n,srcs)=>`${n} Personen (${srcs}) mit Bezug zu ${c} ohne Stein auf der Karte, nach Nachnamen. Die Lampe markiert die Stadt, nicht das Haus.`,
      tapHint:'Erneut tippen für die Gedenktafel', plaqueClose:'Gedenktafel schließen' },
    en:{ lampLamparas:'Memorial lamps',
      lampLabel:(n,a)=>`Memorial lamp for ${n}, lived in ${a}. Press Enter to open the plaque.`,
      lampLabelBorn:(n,a)=>`Memorial lamp for ${n}, born in ${a}. Press Enter to open the plaque.`,
      cityTip:(c)=>c, cityLabel:(c,n)=>`City lamp of ${c}: ${n} people. Press Enter to open the list.`,
      listKicker:'City lamp',
      listNote:(c,n)=>`${n} people from Wikidata (CC0) who lived in ${c} and have no plaque on the map, by surname. Wikidata gives only the city, not the street: the lamp marks the city, not the house.`,
      filterPh:'Filter names…', listCount:(k,n)=>`${k} of ${n}`, resHead:(n)=>`Lamps (lived or born in the city, no address): ${n}`,
      resMeta:(c)=>`Lived in ${c} · their own lamp in the sky above the City Hall`, resMore:(n)=>`and ${n} more: type more letters`,
      plaqueKicker:'Digital memorial plaque', hereLived:'Lived in', hereBorn:'Born in', rowBorn:'born here',
      plaqueCity:'The lamp marks the city, not the house: Wikidata gives only the city of residence, not the street. That is why their lamp floats in the sky above the City Hall.',
      plaqueNote:'This is a digital memorial plaque. It is not a Stolperstein and does not replace the real stone: this person has no plaque on the map.',
      plaqueFuture:'When a real stone is laid, the lamp becomes a golden column.',
      plaqueSrc:'Data: Wikidata (CC0). Lamp location: City Hall, © OpenStreetMap contributors (ODbL).',
      resMetaWd:(c)=>`Lived in ${c} · their own lamp in the sky above the city centre`,
      resMetaBorn:(c)=>`Born in ${c} · their own lamp in the sky above the City Hall`,
      resMetaBornWd:(c)=>`Born in ${c} · their own lamp in the sky above the city centre`,
      listNoteMix:(c,n,nv,nn)=>`${n} people from Wikidata (CC0) with no plaque on the map, by surname: ${nv} lived in ${c} and ${nn} were born there (Wikidata gives no place of residence). Wikidata gives only the city, not the street: the lamp marks the city, not the house.`,
      plaqueBirth:'The lamp marks their town of birth, not their house: Wikidata gives no place where this person lived, only where they were born. That is why their lamp floats in the sky above the City Hall of their birthplace.',
      plaqueBirthWd:'The lamp marks their town of birth, not their house: Wikidata gives no place where this person lived, only where they were born. That is why their lamp floats in the sky above the centre of their birthplace.',
      plaqueCityWd:'The lamp marks the city, not the house: Wikidata gives only the city of residence, not the street. That is why their lamp floats in the sky above the city centre.',
      plaqueSrcWd:'Data: Wikidata (CC0). Lamp location: city centre from Wikidata (CC0).',
      cdecLabel:'Fondazione CDEC — I nomi della Shoah Italiana',
      plaqueCityCdec:'The lamp marks the city, not the house: Fondazione CDEC gives only the city of residence, not the street. That is why their lamp floats in the sky above the city.',
      plaqueBirthCdec:'The lamp marks their town of birth, not their house: Fondazione CDEC gives no place where this person lived, only where they were born. That is why their lamp floats in the sky above their birthplace.',
      plaqueSrcCdec:'Data: Fondazione CDEC — I nomi della Shoah Italiana (CC BY 4.0). Lamp location: city centre.',
      plaqueSrcCdecOsm:'Data: Fondazione CDEC — I nomi della Shoah Italiana (CC BY 4.0). Lamp location: City Hall, © OpenStreetMap contributors (ODbL).',
      listNoteCdec:(c,n)=>`${n} people from Fondazione CDEC (CC BY 4.0) linked to ${c} with no plaque on the map, by surname. The lamp marks the city, not the house.`,
      listNoteBoth:(c,n)=>`${n} people from Wikidata (CC0) and Fondazione CDEC (CC BY 4.0) linked to ${c} with no plaque on the map, by surname. The lamp marks the city, not the house.`,
      wo2Label:'WO2 Personen Oorlogsbronnen (Stichting WO2Net)',
      plaqueCityWo2:'The lamp marks the city, not the house: WO2 Personen Oorlogsbronnen gives only the city of residence, not the street. That is why their lamp floats in the sky above the city.',
      plaqueBirthWo2:'The lamp marks their town of birth, not their house: WO2 Personen Oorlogsbronnen gives no place where this person lived, only where they were born. That is why their lamp floats in the sky above their birthplace.',
      plaqueSrcWo2:'Data: WO2 Personen Oorlogsbronnen — Stichting WO2Net (CC BY-SA 4.0). Lamp location: city centre (WO2 Thesaurus / Wikidata, CC0 1.0).',
      plaqueSrcWo2Osm:'Data: WO2 Personen Oorlogsbronnen — Stichting WO2Net (CC BY-SA 4.0). Lamp location: City Hall, © OpenStreetMap contributors (ODbL).',
      listNoteWo2:(c,n)=>`${n} people from WO2 Personen Oorlogsbronnen (CC BY-SA 4.0) linked to ${c} with no plaque on the map, by surname. The lamp marks the city, not the house.`,
      listNoteMulti:(c,n,srcs)=>`${n} people (${srcs}) linked to ${c} with no plaque on the map, by surname. The lamp marks the city, not the house.`,
      tapHint:'Tap again to open the plaque', plaqueClose:'Close the plaque' }
  };
  for (const k of Object.keys(S)) if (typeof I18N !== 'undefined' && I18N[k]) Object.assign(I18N[k], S[k]);
  const tr = k => (I18N[lang] && I18N[lang][k]) || I18N.es[k];

  // ---------- luz y lámpara: capa personalizada de WebGL ----------
  // v2: la lámpara es GEOMETRÍA 3D de verdad (pantalla de latón/oro en cúpula con borde, cuello, bombilla interior), con normales,
  // reflejo metálico de un entorno (cielo/horizonte), brillo especular y bombilla emisiva, dibujada con instancias y con la profundidad
  // del mapa (los edificios la tapan). Haz recto de ancho fijo en píxeles (no se abre con el zoom), halo suave y mancha de luz en el suelo.
  // Las posiciones van en metros relativos a un origen (precisión de 32 bits).
  const VS = `
    uniform mat4 u_m; uniform vec2 u_vp; uniform float u_hs; uniform float u_skyK, u_cityK, u_cityS; uniform float u_ratio, u_beamPx, u_haloPx, u_spotM, u_ringM, u_topOff, u_haloOff, u_bloomPull, u_bloomPx; uniform vec3 u_eye;
    attribute vec3 a_p0; attribute vec3 a_p1; attribute vec2 a_c; attribute float a_kind; attribute float a_hl;
    varying vec2 v_c; varying float v_kind; varying float v_hl; varying float v_f; varying float v_fade; varying float v_isSky;
    void main(){
      float F = floor(a_hl / 128.0), r0 = a_hl - 128.0 * F;
      float Sc = floor(r0 * 0.5); float hl = r0 - 2.0 * Sc;
      float isSky = (Sc > 0.5 && Sc < 1.5) ? 1.0 : 0.0;
      float fd = Sc < 0.5 ? 1.0 : (Sc < 1.5 ? u_skyK : (Sc > 2.5 ? u_cityK : 1.0));
      float S = Sc < 0.5 ? 1.0 : (Sc < 1.5 ? 0.45 : (Sc > 2.5 ? u_cityS : Sc)); S *= max(fd, 0.02);
      vec3 P1 = vec3(a_p1.xy, a_p1.z * mix(1.0, u_hs, F));
      v_c = a_c; v_kind = a_kind; v_hl = hl; v_f = F; v_fade = fd; v_isSky = isSky;
      vec3 p1 = P1 + vec3(0.0, 0.0, u_topOff * S);
      vec4 pos;
      if (a_kind < 0.5){
        vec4 c0 = u_m * vec4(a_p0, 1.0), c1 = u_m * vec4(p1, 1.0);
        vec2 s0 = c0.xy / c0.w * u_vp * 0.5, s1 = c1.xy / c1.w * u_vp * 0.5;
        vec2 d = s1 - s0; float L = length(d); d = L > 0.0001 ? d / L : vec2(0.0, 1.0);
        vec2 nrm = vec2(-d.y, d.x);
        vec4 c = mix(c0, c1, a_c.y);
        float topW = u_beamPx * S;
        float spread = isSky > 0.5 ? 2.6 : 3.4;
        float hw = mix(topW * spread, topW, a_c.y) * u_ratio * (1.0 + 0.28 * hl);
        pos = c; pos.xy += nrm * a_c.x * hw / (u_vp * 0.5) * c.w;
      } else if ((a_kind > 4.5 && a_kind < 5.5) || a_kind > 6.5){   // brillo de la bombilla por delante de su pantalla (hacia la cámara)
        vec3 b = P1 + vec3(0.0, 0.0, u_topOff * S); b += normalize(u_eye - b) * u_bloomPull * S;
        vec4 c = u_m * vec4(b, 1.0);
        pos = c; pos.xy += a_c * u_bloomPx * S * u_ratio / (u_vp * 0.5) * c.w;
      } else if ((a_kind < 2.5 && a_kind > 1.5) || (a_kind > 5.5 && a_kind < 6.5)){         // halo
        vec4 c = u_m * vec4(P1 + vec3(0.0, 0.0, u_haloOff * S), 1.0);
        pos = c; pos.xy += a_c * u_haloPx * S * u_ratio / (u_vp * 0.5) * c.w;
      } else {
        float R = (a_kind < 1.5 ? u_spotM : u_ringM) * S;
        pos = u_m * vec4(a_p0 + vec3(a_c * R, 0.0), 1.0);
      }
      gl_Position = pos;
    }`;
  const FS = `
    precision mediump float;
    uniform vec3 u_core, u_glow, u_ink; uniform float u_night;
    varying vec2 v_c; varying float v_kind; varying float v_hl; varying float v_f; varying float v_fade; varying float v_isSky;
    void main(){
      vec3 col = vec3(0.0); float a = 0.0;
      if (v_kind > 6.5){                                  // «todos»: brillo pequeño y tenue, igual para todas
        float r = length(v_c);
        col = mix(u_glow, vec3(1.0, 0.97, 0.88), exp(-r * r * 50.0));
        a = (exp(-r * r * 9.0) * 0.16 + exp(-r * r * 70.0) * 0.38) * (1.0 - smoothstep(0.8, 1.0, r)) * mix(0.55, 0.9, u_night);
      } else if (v_kind > 5.5){                                  // «buscar»: un brillo tenue sobre el Rathaus, sin lámpara
        float r = length(v_c);
        col = mix(u_glow, vec3(1.0, 0.96, 0.85), exp(-r * r * 20.0));
        a = (exp(-r * r * 4.0) * 0.22 + exp(-r * r * 22.0) * 0.18) * (1.0 - smoothstep(0.85, 1.0, r)) * mix(0.6, 1.0, u_night);
      } else if (v_kind < 0.5){                                  // haz cónico cálido hacia el suelo
        float x = abs(v_c.x);
        float cone = pow(max(0.0, 1.0 - x), 1.65);
        float core = exp(-x * x * 12.0);
        float vert = v_isSky > 0.5
          ? mix(0.08, 1.0, pow(clamp(v_c.y, 0.0, 1.0), 1.35))
          : mix(0.28, 1.0, pow(clamp(v_c.y, 0.0, 1.0), 0.72));
        col = mix(u_glow, u_core, core * 0.75);
        col = mix(col, vec3(1.0), v_hl * core * 0.35);
        float baseA = v_isSky > 0.5
          ? mix(0.10, 0.095, u_night) * (1.0 + 2.8 * v_hl)
          : mix(0.58, 0.56, u_night) * (1.0 + 0.3 * v_hl);
        a = (cone * 0.65 + core * 0.45) * vert * baseA;
      } else if (v_kind < 1.5){                           // mancha de luz cálida en el suelo
        float r = length(v_c);
        float core = 1.0 - smoothstep(0.08, 0.30, r);
        float halo = exp(-r * r * 3.8) * (1.0 - smoothstep(0.65, 1.0, r));
        col = mix(u_glow, u_core, core * 0.7);
        a = clamp((core * 0.42 + halo * 0.48) * mix(0.65, 0.92, u_night), 0.0, 0.85);
      } else if (v_kind > 4.5){                           // brillo de la bombilla (se ve desde arriba y de lado)
        float r = length(v_c);
        float g = exp(-r * r * 9.0) * 0.45 + exp(-r * r * 70.0) * 0.75;
        col = mix(u_glow, vec3(1.0, 0.97, 0.88), exp(-r * r * 50.0));
        a = g * (1.0 - smoothstep(0.8, 1.0, r)) * mix(0.55, 0.9, u_night);
      } else if (v_kind < 2.5){                           // halo suave de la bombilla
        float r = length(v_c);
        float g = exp(-r * r * 6.0) * 0.5 + exp(-r * r * 40.0) * 0.5;
        col = mix(u_glow, vec3(1.0, 0.96, 0.82), exp(-r * r * 30.0));
        a = g * (1.0 - smoothstep(0.8, 1.0, r)) * mix(0.45, 0.85, u_night);
      } else {                                            // anillo de selección en el suelo
        float r = length(v_c);
        a = smoothstep(0.80, 0.86, r) * (1.0 - smoothstep(0.94, 1.0, r)); col = u_ink;
      }
      a *= clamp(v_fade, 0.0, 1.0);
      if (a < 0.004) discard;
      gl_FragColor = vec4(col, a);
    }`;
  // malla de la lámpara (instanciada): atributos posición, normal y material; z hacia arriba, radio del borde = 1
  const VS3 = `
    uniform mat4 u_m; uniform float u_s; uniform float u_hs; uniform float u_skyK, u_cityK, u_cityS;
    attribute vec3 a_pos; attribute vec3 a_nrm; attribute float a_mat; attribute vec4 a_inst;
    varying vec3 v_n; varying vec3 v_w; varying float v_mat; varying float v_hl; varying float v_h;
    void main(){
      float F = floor(a_inst.w / 128.0), r0 = a_inst.w - 128.0 * F;
      float S = floor(r0 * 0.5); float hl = r0 - 2.0 * S; float fd = S < 0.5 ? 1.0 : (S < 1.5 ? u_skyK : (S > 2.5 ? u_cityK : 1.0)); S = S < 0.5 ? 1.0 : (S < 1.5 ? 0.45 : (S > 2.5 ? u_cityS : S)); S *= max(fd, 0.02);
      vec3 w = vec3(a_inst.xy, a_inst.z * mix(1.0, u_hs, F)) + vec3(a_pos.x, -a_pos.y, a_pos.z) * u_s * S;     // y del mapa crece hacia el sur
      v_n = vec3(a_nrm.x, -a_nrm.y, a_nrm.z); v_w = w; v_mat = a_mat; v_hl = hl; v_h = a_pos.z;
      gl_Position = u_m * vec4(w, 1.0);
    }`;
  const FS3 = `
    precision highp float;
    uniform vec3 u_eye; uniform float u_night;
    varying vec3 v_n; varying vec3 v_w; varying float v_mat; varying float v_hl; varying float v_h;
    vec3 env(vec3 r){                                   // entorno: cielo, horizonte con brillo de ciudad, suelo
      float up = r.z;
      vec3 top = mix(vec3(0.50, 0.66, 0.96), vec3(0.03, 0.05, 0.12), u_night);
      vec3 hor = mix(vec3(0.97, 0.94, 0.86), vec3(0.62, 0.44, 0.24), u_night);
      vec3 gnd = mix(vec3(0.34, 0.29, 0.22), vec3(0.05, 0.04, 0.035), u_night);
      vec3 c = up > 0.0 ? mix(hor, top, pow(up, 0.5)) : mix(hor * 0.55, gnd, pow(-up, 0.45));
      vec3 L = normalize(vec3(-0.45, -0.30, 0.84));                      // softbox principal
      c += vec3(1.0, 0.96, 0.88) * pow(max(dot(r, L), 0.0), 18.0) * mix(1.1, 2.4, u_night);
      c += vec3(1.0, 0.72, 0.38) * pow(max(-r.z, 0.0), 2.0) * 0.55 * u_night;   // luz cálida del suelo
      return c;
    }
    void main(){
      vec3 N = normalize(v_n), V = normalize(u_eye - v_w), col;
      float m = v_mat, ndv = max(dot(N, V), 0.0);
      if (m > 3.5){                                                     // bombilla: emisiva
        float f = pow(1.0 - ndv, 2.0);
        col = mix(vec3(1.0, 0.99, 0.92) * 1.55, vec3(1.0, 0.78, 0.38), f);
      } else if (m > 0.5 && m < 1.5){                                   // cara interior de la pantalla, iluminada por la bombilla
        float lit = clamp(1.0 - abs(v_h - 0.10) * 1.3, 0.0, 1.0);
        col = mix(vec3(0.82, 0.42, 0.12), vec3(1.0, 0.88, 0.58), pow(lit, 1.3)) * (0.85 + 0.6 * lit);
        col += vec3(1.0, 0.9, 0.7) * pow(max(dot(reflect(-V, N), vec3(0.0, 0.0, -1.0)), 0.0), 6.0) * 0.25;
      } else {                                                          // metal: oro/latón con reflejo del entorno
        vec3 F0 = (m > 1.5 && m < 2.5) ? vec3(0.98, 0.84, 0.48) : vec3(1.0, 0.76, 0.32);
        float fr = pow(1.0 - ndv, 5.0);
        vec3 F = F0 + (vec3(1.0) - F0) * fr;
        vec3 R = reflect(-V, N);
        vec3 Lk = normalize(vec3(-0.45, -0.30, 0.84));
        float dif = max(dot(N, Lk), 0.0);
        col = env(R) * F * 1.05 + F0 * (0.05 + 0.20 * dif) * mix(1.0, 0.55, u_night);
        vec3 H = normalize(Lk + V);
        col += vec3(1.0, 0.95, 0.80) * pow(max(dot(N, H), 0.0), 110.0) * 1.1;
        col += vec3(1.0, 0.62, 0.24) * smoothstep(0.55, 0.0, v_h) * (0.25 + 0.35 * max(-N.z, 0.0)) * u_night;   // reflejo cálido de la bombilla en el borde
      }
      col = mix(col, vec3(1.0, 0.95, 0.8), v_hl * 0.22);
      col = col / (1.0 + 0.18 * col);
      gl_FragColor = vec4(col, 1.0);
    }`;
  function shader(gl, type, src){ const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; }
  function program(gl, vs, fs){
    const p = gl.createProgram(); gl.attachShader(p, shader(gl, gl.VERTEX_SHADER, vs)); gl.attachShader(p, shader(gl, gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); return p;
  }
  // Superficies de revolución (alrededor de z). Perfil [radio, altura]; normales del perfil (o explícitas).
  function buildMesh(lo, micro){      // lo = true: versión sencilla para cuando las lámparas se ven pequeñas (muchas a la vez)
    // micro (Wien, 12.002 lámparas): la MISMA silueta v3 (pantalla abierta, borde, interior) con 8 lados y sin vástago ni bombilla
    // (la bombilla la pone el brillo); solo cuando la pantalla mide ≤ 6 px de radio, donde no se distingue (vista de ciudad)
    const NS = micro ? 8 : lo ? 12 : 24, RS = micro ? 120 : lo ? 90 : 45, BS = lo ? 60 : 30, P = [], Nn = [], Mt = [], I = [];
    const lathe = (prof, mat, flip, nrm) => {
      const base = P.length / 3, n = prof.length;
      const pn = prof.map((p, i) => {
        if (nrm) return nrm[i];
        const a = prof[Math.max(0, i - 1)], b = prof[Math.min(n - 1, i + 1)], dr = b[0] - a[0], dh = b[1] - a[1], L = Math.hypot(dr, dh) || 1;
        const s = flip ? -1 : 1; return [s * dh / L, -s * dr / L];
      });
      for (let i = 0; i < n; i++) for (let j = 0; j <= NS; j++){
        const t = j / NS * Math.PI * 2, c = Math.cos(t), s = Math.sin(t);
        P.push(prof[i][0] * c, prof[i][0] * s, prof[i][1]); Nn.push(pn[i][0] * c, pn[i][0] * s, pn[i][1]); Mt.push(mat);
      }
      for (let i = 0; i < n - 1; i++) for (let j = 0; j < NS; j++){
        const a = base + i * (NS + 1) + j, b = a + 1, c = a + NS + 1, d = c + 1; I.push(a, c, b, b, c, d);
      }
    };
    // v3: pantalla abierta y plana (tronco de cono un poco acampanado, como la silueta de la v1), abierta por arriba:
    // desde arriba se ve la bombilla por el hueco; desde un lado, por debajo del borde.
    const shade = micro ? [[1.0, 0.0], [0.40, 0.86]] : lo ? [[1.0, 0.0], [0.70, 0.42], [0.40, 0.86]] : [[1.0, 0.0], [0.91, 0.12], [0.82, 0.25], [0.73, 0.38], [0.64, 0.51], [0.55, 0.64], [0.47, 0.76], [0.40, 0.86]];
    lathe(shade, 0, false);                                                     // pantalla (exterior)
    lathe(shade.map(([q, h]) => [q * 0.965 - 0.01, h]), 1, true);               // pantalla (interior, mira a la bombilla)
    const torus = (R0, h0, tr) => { const p = [], n = []; for (let a = 0; a <= 360; a += RS){ const t = a * Math.PI / 180; p.push([R0 + tr * Math.cos(t), h0 + tr * Math.sin(t)]); n.push([Math.cos(t), Math.sin(t)]); } return [p, n]; };
    const [rp, rn] = torus(1.0, 0.0, 0.045); lathe(rp, 2, false, rn);          // borde de abajo
    if (!micro){
    const [tp, tn] = torus(0.40, 0.86, 0.03); lathe(tp, 2, false, tn);         // aro de arriba
    lathe([[0.0, 0.40], [0.12, 0.42], [0.12, 0.64], [0.07, 0.68], [0.03, 0.70], [0.03, 1.75], [0.0, 1.77]], 3, false);   // portalámparas y vástago
    const bulb = [], bn = []; for (let a = -90; a <= 90; a += BS){ const t = a * Math.PI / 180; bulb.push([0.32 * Math.cos(t), 0.10 + 0.32 * Math.sin(t)]); bn.push([Math.cos(t), Math.sin(t)]); }
    lathe(bulb, 4, false, bn);                                                  // bombilla
    }
    const pos = new Float32Array(P), nrm = new Float32Array(Nn), mat = new Float32Array(Mt), idx = new Uint16Array(I);
    const inter = new Float32Array(P.length / 3 * 7);
    for (let i = 0; i < P.length / 3; i++){ inter.set([pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2], nrm[i * 3], nrm[i * 3 + 1], nrm[i * 3 + 2], mat[i]], i * 7); }
    return {data: inter, idx, count: idx.length};
  }

  // ---------- estado ----------
  const MC = () => maplibregl.MercatorCoordinate;
  const LAMPS = [], BYID = new Map(), CITYL = [], CITY = {};      // CITY[key] = {meta, people (por apellido), lamp}
  const H_REF = 140; let HS = 1, CITY_SC = 4.5;
  let ORG = null, MU0 = 1, lastM = null, dirty = true, nA = 0, nC = 0, nInst = 0, nInstB = 0, glObj = null, MESHES = null;
  // v57: con el filtro «Solo placas» del contador (mapui.js, window.KLFilter) las lámparas no se dibujan ni se pueden pulsar
  const lampsOff = () => !!(window.KLFilter && window.KLFilter.mode === 'plaques');
  let loaded = false, hoverId = null, focusId = null, openId = null, tapId = null, raf = 0, listKey = '', glLayer = null, litKey = null, litEl = null;
  const touchOnly = () => matchMedia('(hover: none)').matches;
  const isNight = () => (typeof base === 'undefined') || base !== 'day';
  const fmtN = n => Number(n).toLocaleString(lang === 'en' ? 'en-US' : 'de-DE');
  const nrm = t => String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/ß/g, 'ss').replace(/[^a-z0-9]+/g, ' ').trim();
  const cityName = m => (lang === 'en' && m.ciudad_en) || m.ciudad || '';
  const cityOf = l => cityName(l._meta || {});
  const osmOf = l => (l._meta || {})._osm !== false;                // ancla: ayuntamiento de OSM (true) o centro de Wikidata (false)
  const mpp = (la, z) => 78271.51696 * Math.cos(la * Math.PI / 180) / Math.pow(2, z);   // metros por píxel (teselas de 512)
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const skyK = z => smooth(SKY_Z0, SKY_Z1, z), cityK = z => 1 - smooth(CITY_Z0, CITY_Z1, z);
  const BULB_UP = 0.10;
  const SC = l => l._isCity ? CITY_SC : l._S === 1 ? SKY_SC : (l._S || 1);   // escala de una lámpara

  function projectLamps(L){
    for (const l of L){ const m = MC().fromLngLat([l._lo, l._la]); l._x = (m.x - ORG.x) / MU0; l._y = (m.y - ORG.y) / MU0; l._zs = m.meterInMercatorCoordinateUnits() / MU0; }
  }
  function maybeRebaseOrigin(){
    if (!window.map || !map.getCenter) return false;
    const c = map.getCenter(), m = MC().fromLngLat([c.lng, c.lat]);
    if (ORG && Math.hypot((m.x - ORG.x) / MU0, (m.y - ORG.y) / MU0) <= REBASE_M) return false;
    ORG = m; MU0 = m.meterInMercatorCoordinateUnits();
    if (CITYL.length) projectLamps(CITYL);
    if (LAMPS.length) projectLamps(LAMPS);
    dirty = true;
    return true;
  }
  function placeNew(L){
    if (!L.length) return;
    if (!ORG){
      if (window.map && map.getCenter){ const c = map.getCenter(); ORG = MC().fromLngLat([c.lng, c.lat]); }
      else ORG = MC().fromLngLat([L[0]._lo, L[0]._la]);
      MU0 = ORG.meterInMercatorCoordinateUnits();
    }
    projectLamps(L);
  }
  function inView(){
    const b = map.getBounds(), padLa = (b.getNorth() - b.getSouth()) * 0.3, padLo = (b.getEast() - b.getWest()) * 0.3;
    const s = b.getSouth() - padLa, n = b.getNorth() + padLa, w = b.getWest() - padLo, e = b.getEast() + padLo;
    const ok = l => l._la > s && l._la < n && l._lo > w && l._lo < e;
    const z = map.getZoom(), v = [];
    if (z < CITY_Z1) for (const c of CITYL) if (ok(c)) v.push(c);
    if (z >= SKY_Z0){ for (const l of LAMPS) if (ok(l)) v.push(l); }
    else if (litKey){ const l = BYID.get(litKey); if (l && ok(l)) v.push(l); }
    return v;
  }
  const hlId = () => hoverId || focusId || openId;
  function build(){ dirty = true; if (map) map.triggerRepaint(); }
  const paintHighlight = build;
  function sizes(){
    const la = map.getCenter().lat, m = mpp(la, map.getZoom()), k = MC().fromLngLat([map.getCenter().lng, la]).meterInMercatorCoordinateUnits() / MU0;
    const head = clamp(3.4 / m, 5.5, 32);                       // radio de la pantalla en píxeles CSS (5,5–32)
    return { head, k, sM: head * m * k };
  }
  function fillGeometry(gl){
    const A = [], C = [], INST = [], INSTB = [], id = hlId();
    const quad = (arr, p0, p1, kind, hl, unitY) => {
      const c = unitY ? [[-1,0],[1,0],[1,1],[-1,0],[1,1],[-1,1]] : [[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]];
      for (const q of c) arr.push(p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], q[0], q[1], kind, hl);
    };
    for (const l of inView()){
      const g = [l._x, l._y, 0], t = [l._x, l._y, l._h * l._zs], hl = (l._k === id ? 1 : 0) + 2 * (l._isCity ? 3 : (l._S || 0)) + 128;
      if (l._sky && l._S === 1 && l._k !== id){ quad(A, g, t, 0, hl, true); quad(C, g, t, 7, hl, false); INST.push(t[0], t[1], t[2], hl); continue; }   // cielo: haz cónico suave + brillo
      quad(A, g, t, 0, hl, true);         // haz cónico cálido hacia el suelo
      quad(A, g, t, 1, hl, false);        // mancha de luz cálida en el suelo
      quad(A, g, t, 2, hl, false);        // halo de la bombilla
      quad(C, g, t, 5, hl, false);        // brillo de la bombilla (después de la malla)
      (l._hi ? INSTB : INST).push(t[0], t[1], t[2], hl);              // _hi: lámpara grande (ciudad / persona buscada) con la malla fina
    }
    nInstB = INSTB.length / 4;
    if (glObj.ibufB){ gl.bindBuffer(gl.ARRAY_BUFFER, glObj.ibufB); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(INSTB), gl.DYNAMIC_DRAW); }
    const data = new Float32Array(A.length + C.length); data.set(A, 0); data.set(C, A.length);
    nA = A.length / 10; nC = C.length / 10; nInst = INST.length / 4;
    gl.bindBuffer(gl.ARRAY_BUFFER, glObj.buf); gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW);
    if (glObj.ibuf){ gl.bindBuffer(gl.ARRAY_BUFFER, glObj.ibuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(INST), gl.DYNAMIC_DRAW); }
    dirty = false;
  }
  const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
  // posición de la cámara en el espacio del modelo (metros de Mercator, z arriba): es el punto donde x, y y w de la matriz valen 0
  function eyeOf(M){
    const r = k => [M[k], M[4 + k], M[8 + k], M[12 + k]], A = [r(0), r(1), r(3)];
    const det = (a, b, c) => a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]);
    const D = det(A[0], A[1], A[2]) || 1e-12, bb = A.map(a => -a[3]);
    const col = (i) => det(...A.map((a, k) => a.slice(0, 3).map((v, j) => j === i ? bb[k] : v)));
    return [col(0) / D, col(1) / D, col(2) / D];
  }
  const ATTR = ['a_p0','a_p1','a_c','a_kind','a_hl'];
  function vao3(gl, a, M3, ib){
    const vao = gl.createVertexArray(), vb = gl.createBuffer(), eb = gl.createBuffer();
    gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER, vb); gl.bufferData(gl.ARRAY_BUFFER, M3.data, gl.STATIC_DRAW);
    gl.enableVertexAttribArray(a.a_pos); gl.vertexAttribPointer(a.a_pos, 3, gl.FLOAT, false, 28, 0);
    gl.enableVertexAttribArray(a.a_nrm); gl.vertexAttribPointer(a.a_nrm, 3, gl.FLOAT, false, 28, 12);
    gl.enableVertexAttribArray(a.a_mat); gl.vertexAttribPointer(a.a_mat, 1, gl.FLOAT, false, 28, 24);
    gl.bindBuffer(gl.ARRAY_BUFFER, ib);
    gl.enableVertexAttribArray(a.a_inst); gl.vertexAttribPointer(a.a_inst, 4, gl.FLOAT, false, 16, 0); gl.vertexAttribDivisor(a.a_inst, 1);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, eb); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, M3.idx, gl.STATIC_DRAW);
    gl.bindVertexArray(null);
    return {vao, vb, eb, count: M3.count};
  }
  function makeLayer(){
    return {
      id: LAYER_ID, type: 'custom', renderingMode: '3d',
      onAdd(m, gl){
        try {
          const p = program(gl, VS, FS);
          glObj = {gl, p, buf: gl.createBuffer(), u: {}, a: {}};
          for (const n of ['u_m','u_vp','u_ratio','u_beamPx','u_haloPx','u_spotM','u_ringM','u_topOff','u_haloOff','u_bloomPull','u_bloomPx','u_eye','u_core','u_glow','u_ink','u_night','u_hs','u_skyK','u_cityK','u_cityS']) glObj.u[n] = gl.getUniformLocation(p, n);
          for (const n of ATTR) glObj.a[n] = gl.getAttribLocation(p, n);
          if (gl.drawElementsInstanced && gl.createVertexArray){           // WebGL2: malla 3D instanciada
            MESHES = MESHES || [buildMesh(false), buildMesh(true), buildMesh(true, true)];
            const p3 = program(gl, VS3, FS3), u = {}, a = {};
            for (const n of ['u_m','u_s','u_eye','u_night','u_hs','u_skyK','u_cityK','u_cityS']) u[n] = gl.getUniformLocation(p3, n);
            for (const n of ['a_pos','a_nrm','a_mat','a_inst']) a[n] = gl.getAttribLocation(p3, n);
            const ib = gl.createBuffer(), ibB = gl.createBuffer();
            const meshes = MESHES.map(M3 => vao3(gl, a, M3, ib));
            meshes.push(Object.assign(vao3(gl, a, MESHES[0], ibB), {big: true}));   // malla fina para las lámparas grandes
            Object.assign(glObj, {p3, u3: u, ibuf: ib, ibufB: ibB, meshes});
          }
          dirty = true;
        } catch (e){ console.warn('lamparas: WebGL', e); glObj = null; }
      },
      render(gl, args){
        if (!glObj || !(LAMPS.length + CITYL.length)) return;
        maybeRebaseOrigin();
        const P = args.defaultProjectionData.mainMatrix, mu = MU0, M = new Float64Array(16);
        for (let c = 0; c < 3; c++) for (let r = 0; r < 4; r++) M[c * 4 + r] = P[c * 4 + r] * mu;
        for (let r = 0; r < 4; r++) M[12 + r] = P[r] * ORG.x + P[4 + r] * ORG.y + P[12 + r];
        lastM = M;
        const z = map.getZoom(), night = isNight(), u = glObj.u, a = glObj.a, ratio = map.getPixelRatio ? map.getPixelRatio() : (window.devicePixelRatio || 1);
        if (dirty) fillGeometry(gl);
        if (z < Z_MIN || lampsOff() || !(nA + nC + nInst + nInstB)) return;
        const sz = sizes(), Mf = new Float32Array(M), kS = skyK(z), kC = cityK(z);
        const cityPx = clamp(22 + (z - Z_MIN) * 8, 20, 38);       // crecimiento suave al acercarse, sin deformación
        CITY_SC = clamp(cityPx / sz.head, 1.8, 7.6);
        // 1) luz: haz cónico, mancha en el suelo y halo (aditivos de noche)
        gl.useProgram(glObj.p);
        gl.uniformMatrix4fv(u.u_m, false, Mf);
        gl.uniform2f(u.u_vp, gl.drawingBufferWidth, gl.drawingBufferHeight);
        gl.uniform1f(u.u_ratio, ratio); gl.uniform1f(u.u_beamPx, sz.head * 0.85); gl.uniform1f(u.u_haloPx, sz.head * 2.1); gl.uniform1f(u.u_topOff, BULB_UP * sz.sM); gl.uniform1f(u.u_haloOff, BULB_UP * sz.sM); gl.uniform1f(u.u_bloomPull, 1.6 * sz.sM); gl.uniform1f(u.u_bloomPx, sz.head * 1.15);
        const EYE = new Float32Array(eyeOf(M)); gl.uniform3fv(u.u_eye, EYE);
        HS = clamp(0.45 * (EYE[2] / sz.k) / H_REF, 0.12, 1); gl.uniform1f(u.u_hs, HS);
        gl.uniform1f(u.u_skyK, kS); gl.uniform1f(u.u_cityK, kC); gl.uniform1f(u.u_cityS, CITY_SC);
        gl.uniform1f(u.u_spotM, sz.sM * 3.2); gl.uniform1f(u.u_ringM, sz.sM * 1.8); gl.uniform1f(u.u_night, night ? 1 : 0);
        gl.uniform3fv(u.u_core, night ? hex('#fff3cf') : hex('#f5b82e')); gl.uniform3fv(u.u_glow, night ? hex('#ffd36e') : hex('#c47605'));
        gl.uniform3fv(u.u_ink, night ? hex('#ffffff') : hex('#2b1d00'));
        gl.bindBuffer(gl.ARRAY_BUFFER, glObj.buf);
        const ST = 40, set = (n, size, off) => { gl.enableVertexAttribArray(a[n]); gl.vertexAttribPointer(a[n], size, gl.FLOAT, false, ST, off); };
        set('a_p0', 3, 0); set('a_p1', 3, 12); set('a_c', 2, 24); set('a_kind', 1, 32); set('a_hl', 1, 36);
        gl.enable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(false);
        gl.blendFuncSeparate(gl.SRC_ALPHA, night ? gl.ONE : gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
        if (nA) gl.drawArrays(gl.TRIANGLES, 0, nA);
        for (const n of ATTR) gl.disableVertexAttribArray(a[n]);
        gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
        gl.depthMask(true);
        // 2) lámparas: malla 3D opaca con profundidad, DESPUÉS del halo
        if (glObj.meshes && (nInst || nInstB)){
          gl.useProgram(glObj.p3); const u3 = glObj.u3;
          gl.uniformMatrix4fv(u3.u_m, false, Mf); gl.uniform1f(u3.u_s, sz.sM); gl.uniform3fv(u3.u_eye, EYE); gl.uniform1f(u3.u_night, night ? 1 : 0); gl.uniform1f(u3.u_hs, HS);
          gl.uniform1f(u3.u_skyK, kS); gl.uniform1f(u3.u_cityK, kC); gl.uniform1f(u3.u_cityS, CITY_SC);
          gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true);
          const hE = sz.head * SKY_SC * kS, mh = glObj.meshes[hE <= 6 ? 2 : hE < 12 ? 1 : 0];            // lejos: malla sencilla; cerca: malla fina
          if (nInst){ gl.bindVertexArray(mh.vao); gl.drawElementsInstanced(gl.TRIANGLES, mh.count, gl.UNSIGNED_SHORT, 0, nInst); gl.bindVertexArray(null); }
          if (nInstB){ const mb = glObj.meshes[3]; gl.bindVertexArray(mb.vao); gl.drawElementsInstanced(gl.TRIANGLES, mb.count, gl.UNSIGNED_SHORT, 0, nInstB); gl.bindVertexArray(null); }
        }
        // 3) brillo de la bombilla, por delante de su propia pantalla
        if (nC){
          gl.useProgram(glObj.p); gl.bindBuffer(gl.ARRAY_BUFFER, glObj.buf);
          set('a_p0', 3, 0); set('a_p1', 3, 12); set('a_c', 2, 24); set('a_kind', 1, 32); set('a_hl', 1, 36);
          gl.enable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(false);
          gl.blendFuncSeparate(gl.SRC_ALPHA, night ? gl.ONE : gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
          gl.drawArrays(gl.TRIANGLES, nA, nC);
          for (const n of ATTR) gl.disableVertexAttribArray(a[n]);
          gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(true);
        }
        gl.enable(gl.BLEND);
      },
      onRemove(m, gl){ if (glObj){ gl.deleteBuffer(glObj.buf); gl.deleteProgram(glObj.p); if (glObj.p3){ gl.deleteProgram(glObj.p3); gl.deleteBuffer(glObj.ibuf); gl.deleteBuffer(glObj.ibufB); for (const h of glObj.meshes){ gl.deleteBuffer(h.vb); gl.deleteBuffer(h.eb); gl.deleteVertexArray(h.vao); } } glObj = null; } }
    };
  }
  // posición en pantalla (px CSS, relativa al mapa) de un punto del suelo o del centro de la lámpara, con la misma matriz que dibuja
  function screenOf(l, up){
    if (!lastM){ const p = map.project([l._lo, l._la]); return {x: p.x, y: p.y - (up ? (l._h / mpp(l._la, map.getZoom())) * Math.sin(map.getPitch() * Math.PI / 180) : 0), w: 1}; }
    const lift = up ? 0.55 * sizes().sM * SC(l) : 0;
    const x = l._x, y = l._y, z = up ? l._h * l._zs * HS + lift : 0, M = lastM;
    const cx = M[0] * x + M[4] * y + M[8] * z + M[12], cy = M[1] * x + M[5] * y + M[9] * z + M[13], cw = M[3] * x + M[7] * y + M[11] * z + M[15];
    const cv = map.getCanvas();
    return {x: (cx / cw + 1) / 2 * cv.clientWidth, y: (1 - cy / cw) / 2 * cv.clientHeight, w: cw};
  }
  const headPx = l => screenOf(l, true);
  function add(){
    if (map.getLayer(LAYER_ID)) map.removeLayer(LAYER_ID);
    glLayer = makeLayer(); map.addLayer(glLayer); build(); renderList(true);
  }

  // ---------- nombre al pasar / tocar (mismo estilo que el de las columnas) ----------
  let tip = null, tipFor = null;
  function tipEl(){
    if (tip) return tip;
    tip = document.createElement('div'); tip.id = 'lampTip'; tip.hidden = true; tip.setAttribute('role', 'status');
    tip.addEventListener('click', () => { if (tipFor) openPlaque(tipFor); });
    map.getContainer().appendChild(tip); return tip;
  }
  function showTip(l, hint){
    const el = tipEl();
    el.classList.toggle('tap', !!hint);
    const name = l._isCity ? tr('cityTip')(cityOf(l)) : (String(l.n).trim() || '—');
    const html = esc(name) + (l._isCity ? '' : `<small>${esc(fmtDate(l.b))} – ${esc(fmtDate(l.d))} · ${esc(tr(l.t === 'n' ? 'hereBorn' : 'hereLived'))} ${esc(cityOf(l))}</small>`) + (hint ? `<small>${esc(tr('tapHint'))}</small>` : '');
    if (el.dataset.k !== name + hint + lang){ el.innerHTML = html; el.dataset.k = name + hint + lang; }
    tipFor = l._k; el.hidden = false;
    const W = map.getContainer().clientWidth, H = map.getContainer().clientHeight, p = headPx(l);
    const tw = el.offsetWidth || 160, th = el.offsetHeight || 28;
    el.style.left = clamp(p.x - tw / 2, 6, W - tw - 6) + 'px';
    el.style.top = clamp(p.y - sizes().head * SC(l) - th - 6, 6, H - th - 6) + 'px';
  }
  function hideTip(){ if (tip){ tip.hidden = true; tipFor = null; if (tip.innerHTML) tip.innerHTML = ''; tip.dataset.k = ''; } }   // oculto = vacío: nunca queda el nombre de otra lámpara
  // la lámpara del tooltip sigue a la vista (su cabeza dentro del mapa): si el mapa se fue a otra ciudad, no se muestra su nombre
  function lampInView(l){
    const W = map.getContainer().clientWidth, H = map.getContainer().clientHeight, p = headPx(l);
    if (!(p.w > 0 && p.x >= 0 && p.x <= W && p.y >= 0 && p.y <= H)) return false;
    const b = map.getBounds(), padLa = (b.getNorth() - b.getSouth()) * 0.35, padLo = (b.getEast() - b.getWest()) * 0.35;
    return l._la > b.getSouth() - padLa && l._la < b.getNorth() + padLa && l._lo > b.getWest() - padLo && l._lo < b.getEast() + padLo;
  }
  function refreshTip(){
    const id = hoverId || focusId || tapId, l = id && BYID.get(id);
    if (l && !lampsOff() && map.getZoom() >= Z_MIN && lampInView(l)) showTip(l, id === tapId && !hoverId && !focusId && touchOnly()); else hideTip();
  }
  function setHover(id){ if (hoverId === id) return; hoverId = id; paintHighlight(); refreshTip(); }

  // ---------- detección de lámparas bajo el cursor / el dedo ----------
  function hitAt(pt){
    const z = map.getZoom();
    if (z < Z_MIN || !glLayer || lampsOff()) return null;
    const pad = touchOnly() ? 18 : 9, sz = sizes(), kS = skyK(z), kC = cityK(z);
    let best = null, bd = 1e9;
    for (const l of inView()){
      const small = l._sky && l._k !== litKey;
      if (l._isCity ? kC < 0.35 : (small && kS < 0.35)) continue;   // aún casi invisible: no se puede pulsar
      const h = headPx(l), r = sz.head * 0.7 * SC(l);
      const d = small ? Math.hypot(pt.x - h.x, pt.y - h.y) - r : Math.min(segDist(pt, screenOf(l, false), h), Math.hypot(pt.x - h.x, pt.y - h.y) - r);
      if (d < pad && d < bd){ bd = d; best = l; }
    }
    return best && best._k;
  }
  function segDist(p, a, b){
    const dx = b.x - a.x, dy = b.y - a.y, L = dx * dx + dy * dy;
    const t = L ? clamp(((p.x - a.x) * dx + (p.y - a.y) * dy) / L, 0, 1) : 0;
    return Math.hypot(p.x - (a.x + t * dx), p.y - (a.y + t * dy));
  }
  function bindMap(){
    if (map._klLampBound) return; map._klLampBound = true;
    let pend = null;
    map.on('mousemove', e => {
      if (touchOnly() || !(LAMPS.length + CITYL.length)) return; pend = e.point;
      if (!raf) raf = requestAnimationFrame(() => { raf = 0; const id = hitAt(pend); const was = hoverId; setHover(id); const cv = map.getCanvas(); if (id) cv.style.cursor = 'pointer'; else if (was && cv.style.cursor === 'pointer') cv.style.cursor = ''; });
    });
    map.getCanvas().addEventListener('mouseleave', () => setHover(null));
    map.on('click', e => {
      if (!(LAMPS.length + CITYL.length)) return;
      const id = hitAt(e.point);
      if (!id){ if (tapId){ tapId = null; refreshTip(); } return; }
      if (touchOnly()){
        if (tapId === id) openPlaque(id); else { tapId = id; refreshTip(); }   // 1.er toque: nombre · 2.º toque: placa
      } else openPlaque(id);
    });
    const upd = () => { if (tip && (!tip.hidden || tapId || focusId)) refreshTip(); };   // también oculto: un toque o foco cuya lámpara vuelve a la vista
    map.on('move', upd); map.on('render', paintLit); map.on('render', paintNames);
    map.on('moveend', () => { build(); renderList(false); pickNames(); checkLazy(); refreshTip(); });
    let zone = -1;
    map.on('zoom', () => {                    // al cruzar un umbral se rehace la lista de lámparas visibles; el tamaño y el brillo cambian poco a poco
      const z = map.getZoom(), k = (z >= SKY_Z0 ? 1 : 0) + (z >= CITY_Z1 ? 2 : 0);
      if (k !== zone){ zone = k; build(); }
      if (z < NAMES_Z && names.length){ names = []; paintNames(); }
    });
    map.on('zoomend', () => { if (map.getZoom() < Z_MIN){ tapId = null; setHover(null); } });
  }

  // ---------- teclado y lectores de pantalla: una lista de botones (fuera de la vista) que sigue a las lámparas visibles ----------
  function renderList(force){
    let ul = document.getElementById('lampList');
    if (!ul){
      ul = document.createElement('ul'); ul.id = 'lampList'; ul.className = 'lamp-sr';
      ul.addEventListener('focusin', e => { const b = e.target.closest('button'); if (!b) return; focusId = b.dataset.id; const l = BYID.get(focusId);
        const bnd = map.getBounds(); if (l && !bnd.contains([l._lo, l._la])) map.easeTo({center:[l._lo, l._la], duration: reduceMotion ? 0 : 600});
        paintHighlight(); refreshTip(); });
      ul.addEventListener('focusout', () => { focusId = null; paintHighlight(); refreshTip(); });
      ul.addEventListener('click', e => { const b = e.target.closest('button'); if (b) openPlaque(b.dataset.id, true); });
      map.getContainer().appendChild(ul);
    }
    ul.setAttribute('aria-label', tr('lampLamparas'));
    const z = map.getZoom(), show = z >= Z_MIN && !lampsOff() && (LAMPS.length + CITYL.length) > 0;
    ul.hidden = !show; if (!show){ listKey = ''; return; }
    const v = inView().filter(l => l._isCity ? cityK(z) >= 0.35 : (l._k === litKey || skyK(z) >= 0.35)).slice(0, 80), key = v.map(l => l._k).join() + '|' + lang;
    if (!force && key === listKey) return;
    if (ul.contains(document.activeElement)) return;
    listKey = key;
    ul.innerHTML = v.map(l => `<li><button type="button" data-id="${esc(l._k)}" aria-label="${esc(l._isCity ? tr('cityLabel')(cityOf(l), fmtN(l._cnt)) : tr(l.t === 'n' ? 'lampLabelBorn' : 'lampLabel')(l.n, cityOf(l)))}">${esc(l._isCity ? cityOf(l) : l.n)}</button></li>`).join('');
  }

  // ---------- placa conmemorativa digital ----------
  let card = null, lastFocus = null;
  const LAMP_SVG = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path d="M12 2v3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><path d="M8 6h8l2 6H6z" fill="currentColor"/><rect x="10.8" y="12.6" width="2.4" height="2.4" rx="1.2" fill="#fff"/><path d="M12 16v6" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg>';
  function cardEl(){
    if (card) return card;
    card = document.createElement('section'); card.id = 'lampPlaque'; card.hidden = true; card.tabIndex = -1;
    card.setAttribute('role', 'dialog'); card.setAttribute('aria-labelledby', 'lampPlaqueName');
    card.addEventListener('keydown', e => { if (e.key === 'Escape'){ e.stopPropagation(); closePlaque(true); } });
    return card;
  }
  // teléfono: la tarjeta va en <body> (por encima de la hoja inferior, que está fuera del contexto de apilado del mapa); escritorio: junto al mapa
  const isPhone = () => matchMedia('(max-width: 760px)').matches;
  function placeCard(el){
    const parent = isPhone() ? document.body : (map.getContainer().parentElement || document.body);
    if (el.parentElement !== parent) parent.appendChild(el);
  }
  function fmtDate(v){ const m = /^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?$/.exec(v || ''); if (!m) return '—'; return [m[3], m[2], m[1]].filter(Boolean).join('.'); }   // solo el dato de Wikidata, con su precisión
  const closeBtn = () => `<button type="button" class="lp-close" id="lampPlaqueClose" aria-label="${esc(tr('plaqueClose'))}"><span aria-hidden="true">×</span></button>`;
  function plaqueHtml(l){
    const place = cityOf(l);
    const items = (typeof sourceSearchItems === 'function') ? sourceSearchItems({n:l.n, a:place, c:'', la:l._la, lo:l._lo, id:l.id}, null, {}) : [];
    return closeBtn() + `
      <div class="lp-body"><div class="lp-plate">
        <p class="lp-kicker"><span class="lp-ico">${LAMP_SVG}</span>${esc(tr('plaqueKicker'))}</p>
        <h2 id="lampPlaqueName">${esc(l.n)}</h2>
        <div class="lp-rule" aria-hidden="true"><i></i></div>
        <dl class="lp-dates"><div><dt>${esc(I18N[lang].born)}</dt><dd>${esc(fmtDate(l.b))}</dd></div><div><dt>${esc(I18N[lang].died)}</dt><dd>${esc(fmtDate(l.d))}</dd></div></dl>
        <p class="lp-place"><span class="lp-here">${esc(tr(l.t === 'n' ? 'hereBorn' : 'hereLived'))}</span> ${esc(place)}${l.r ? ' · ' + esc(l.r) : ''}</p>
        <p class="lp-wd">${l._src === 'cdec'
          ? `<a href="https://dati.cdec.it/lod/shoah/person/${esc(String(l.id).replace(/^cdec-/, ''))}" target="_blank" rel="noopener">${esc(tr('cdecLabel'))}</a> · <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>`
          : l._src === 'wo2'
            ? `<a href="https://www.oorlogsbronnen.nl/person/${esc(String(l.id).replace(/^wo2-/, ''))}" target="_blank" rel="noopener">${esc(tr('wo2Label'))}</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>`
            : `<a href="https://www.wikidata.org/wiki/${esc(l.id)}" target="_blank" rel="noopener">Wikidata ${esc(l.id)} (CC0)</a>`}</p>
      </div>
      <p class="lp-note lp-city">${esc(tr(l._src === 'cdec' ? (l.t === 'n' ? 'plaqueBirthCdec' : 'plaqueCityCdec') : l._src === 'wo2' ? (l.t === 'n' ? 'plaqueBirthWo2' : 'plaqueCityWo2') : (l.t === 'n' ? (osmOf(l) ? 'plaqueBirth' : 'plaqueBirthWd') : (osmOf(l) ? 'plaqueCity' : 'plaqueCityWd'))))}</p>
      <p class="lp-note">${esc(tr('plaqueNote'))} <span>${esc(tr('plaqueFuture'))}</span></p>
      <h3 class="lp-h">${esc(I18N[lang].research)}</h3>
      <div class="lp-src">${items.length ? `<ul class="links">${items.join('')}</ul>` : ''}<p class="lp-small">${esc(I18N[lang].researchNote)}</p><p class="lp-small">${esc(tr(l._src === 'cdec' ? (osmOf(l) ? 'plaqueSrcCdecOsm' : 'plaqueSrcCdec') : l._src === 'wo2' ? (osmOf(l) ? 'plaqueSrcWo2Osm' : 'plaqueSrcWo2') : (osmOf(l) ? 'plaqueSrc' : 'plaqueSrcWd')))}</p></div></div>`;
  }
  function openPlaque(id, fromKey){
    const l = BYID.get(id); if (!l) return;
    if (l._isCity){ loadCity(l._city).then(() => openList(l._city, fromKey)).catch(() => {}); return; }
    const el = cardEl(); lastFocus = fromKey ? document.activeElement : null;
    openId = id; tapId = null; hideTip();
    placeCard(el); el.innerHTML = plaqueHtml(l); el.style.setProperty('--lp-h', map.getContainer().clientHeight + 'px'); el.hidden = false;
    el.querySelector('#lampPlaqueClose').addEventListener('click', () => closePlaque(true));
    paintHighlight();
    requestAnimationFrame(() => {                    // dejar la lámpara a la vista, fuera de la tarjeta
      const mr = map.getContainer().getBoundingClientRect(), cr = el.getBoundingClientRect();
      const pad = {top: mr.width < 760 ? 64 : 0, right:0, bottom:0, left:0};
      if (cr.left > mr.left + mr.width * 0.4) pad.right = Math.max(0, mr.right - cr.left + 12);
      else pad.bottom = Math.max(0, Math.min(mr.height * 0.7, mr.bottom - cr.top + 8));
      if (pad.top + pad.bottom > mr.height - 40) pad.top = 0;
      flyToLamp(l, {padding: pad, duration: reduceMotion ? 0 : 700, keepZoom: true});
    });
    el.focus({preventScroll:true});
  }
  function closePlaque(restoreFocus){
    if (!card || card.hidden) return;
    card.hidden = true; const was = openId; openId = null; paintHighlight();
    map.easeTo({padding:{top:0, right:0, bottom:0, left:0}, duration: reduceMotion ? 0 : 400});
    if (restoreFocus){ const b = was && document.querySelector(`#lampList button[data-id="${CSS.escape(was)}"]`); (lastFocus && document.contains(lastFocus) ? lastFocus : b || map.getCanvas()).focus({preventScroll:true}); }
  }
  function relabel(){
    listKey = ''; renderList(true);
    if (openId && card && !card.hidden){ const l = BYID.get(openId); if (l && l._isCity) openList(l._city, false); else if (l){ card.innerHTML = plaqueHtml(l); card.querySelector('#lampPlaqueClose').addEventListener('click', () => closePlaque(true)); } }
    if (tip && !tip.hidden){ tip.dataset.k = ''; refreshTip(); }
    if (litEl) litEl.dataset.k = '';
    if ((document.getElementById('q') || {}).value) injectResults();
  }
  function ensure(){
    if (!loaded || !map || !map.getLayer || map.getLayer(LAYER_ID) || !map.getLayer('sel-glow')) return;
    add();
  }

  // ---------- la persona buscada: su lámpara, en su sitio, más grande y con su luz ----------
  function light(key){
    const prev = litKey && BYID.get(litKey); if (prev){ prev._S = 1; prev._hi = false; }
    const l = BYID.get(key); if (!l) return;
    litKey = key; l._S = 2; l._hi = true; build(); paintLit();
  }
  function paintLit(){
    if (!litEl){ litEl = document.createElement('div'); litEl.id = 'lampLit'; litEl.setAttribute('aria-hidden', 'true'); map.getContainer().appendChild(litEl); }
    const l = litKey && BYID.get(litKey), show = !!l && !lampsOff() && map.getZoom() >= Z_MIN && !(openId && openId === litKey) && hoverId !== litKey;
    litEl.hidden = !show; if (!show) return;
    if (litEl.dataset.k !== litKey){ litEl.textContent = l.n; litEl.dataset.k = litKey; }
    const p = headPx(l), hd = sizes().head * SC(l);
    litEl.style.transform = `translate(${Math.round(p.x)}px, ${Math.round(p.y - hd - 10)}px) translate(-50%, -100%)`;
  }
  // centrar la cabeza de la lámpara (que cuelga a l._h·HS metros) y no su punto del suelo
  function flyToLamp(l, o){
    o = o || {};
    const z = o.keepZoom ? clamp(map.getZoom(), 17.2, 18.4) : Math.max(map.getZoom(), 17.6), pit = Math.max(map.getPitch(), 50), b = map.getBearing() * Math.PI / 180, H = map.getContainer().clientHeight;
    const alt = 1.5 * H * mpp(l._la, z) * Math.cos(pit * Math.PI / 180), hs = clamp(0.45 * alt / H_REF, 0.12, 1);
    const d = l._h * hs * Math.tan(pit * Math.PI / 180) * 0.8;
    const la = l._la + d * Math.cos(b) / M_LAT, lo = l._lo + d * Math.sin(b) / (M_LAT * Math.cos(l._la * Math.PI / 180));
    const e = {center: [lo, la], zoom: z, pitch: pit, duration: o.duration != null ? o.duration : (reduceMotion ? 0 : 900), essential: true};
    if (o.padding) e.padding = o.padding;
    else if (isPhone()){
      const sd = document.getElementById('side'), mr = map.getContainer().getBoundingClientRect(), sr = sd && sd.getBoundingClientRect();
      const ov = sr ? Math.max(0, Math.min(mr.height * 0.6, mr.bottom - sr.top)) : 0;
      e.padding = {top: 0, right: 0, bottom: ov, left: 0};
    }
    map.easeTo(e);
  }

  // ---------- búsqueda: la caja del sitio (#q) busca en las placas; aquí se añaden las personas de las lámparas, sin tocar app3d.js ----------
  let sTmr = 0, injecting = false;
  const SH = {};                                                     // índice de búsqueda: inicial → {p: promesa, rows}
  const qTokens = qs => { const t = nrm(qs).split(' ').filter(Boolean); return (!t.length || t.join('').length < 2) ? null : t; };
  const shardOf = t => /[a-z]/.test(t[0][0]) ? t[0][0] : '0';
  function loadShard(ch){
    if (SH[ch]) return SH[ch].p;
    const e = SH[ch] = {rows: null};
    e.p = loadIndex().then(ix => {
      const pWd = (ix.buscar || []).includes(ch)
        ? fetch(SDIR + ch + '.json').then(r => { if (!r.ok) throw new Error(SDIR + ch + ' ' + r.status); return r.json(); }).then(j => (j.p || []).map(r => ({id: r[0], n: r[1], ci: r[2], b: r[3], d: r[4], t: r[5] === 1 ? 'n' : '', _src: 'wd', _nn: nrm(r[1]), _s: nrm(sk(r[1]))})))
        : Promise.resolve([]);
      const pCdec = (CDEC_IDX && (CDEC_IDX.buscar || []).includes(ch))
        ? fetch(CDEC_SDIR + ch + '.json').then(r => r.ok ? r.json() : null).then(j => j ? (j.p || []).map(r => ({id: r[0], n: r[1], ci: r[2], b: r[3], d: r[4], t: r[5] === 1 ? 'n' : '', _src: 'cdec', _nn: nrm(r[1]), _s: nrm(sk(r[1]))})) : []).catch(() => [])
        : Promise.resolve([]);
      const pWo2 = (WO2_IDX && (WO2_IDX.buscar || []).includes(ch))
        ? fetch(WO2_SDIR + ch + '.json').then(r => r.ok ? r.json() : null).then(j => j ? (j.p || []).map(r => ({id: r[0], n: r[1], ci: r[2], b: r[3], d: r[4], t: r[5] === 1 ? 'n' : '', _src: 'wo2', _nn: nrm(r[1]), _s: nrm(sk(r[1]))})) : []).catch(() => [])
        : Promise.resolve([]);
      return Promise.all([pWd, pCdec, pWo2]).then(([a, b, c]) => {
        e.rows = a.concat(b, c).sort((x, y) => x._s < y._s ? -1 : x._s > y._s ? 1 : (x.id < y.id ? -1 : 1));
        return e.rows;
      });
    }).catch(err => { delete SH[ch]; console.warn('lamparas', err); return []; });
    return e.p;
  }
  function matches(qs){
    const toks = qTokens(qs); if (!toks) return [];
    const e = SH[shardOf(toks)]; if (!e || !e.rows) return [];
    return e.rows.filter(l => { const w = l._nn.split(' '); return toks.every(t => w.some(x => x.startsWith(t))); });
  }
  const rowCity = l => { const ix = l._src === 'cdec' ? CDEC_IDX : l._src === 'wo2' ? WO2_IDX : IDX; return ix && ix.ciudades[l.ci]; };
  const rowCityName = l => { const c = rowCity(l); return c ? ((lang === 'en' && c.en) || c.c) : ''; };
  function injectResults(){
    const list = document.getElementById('results'); if (!list) return;
    injecting = true;
    list.querySelectorAll('li.lamp-res').forEach(e => e.remove());
    const qv = (document.getElementById('q') || {}).value || '';
    const m = IDX ? matches(qv) : [];
    if (m.length){
      const top = m.slice(0, 12);
      const html = `<li class="lamp-res lamp-res-h">${esc(tr('resHead')(fmtN(m.length)))}</li>` + top.map(l => { const c = rowCity(l) || {};
        return `<li class="lamp-res"><button type="button" data-lamp="${esc(l.id)}" data-city="${esc(c.k || '')}"><div class="nm">${esc(l.n)}</div><div class="meta">${esc(tr(l.t === 'n' ? (c.a === 'osm' ? 'resMetaBorn' : 'resMetaBornWd') : (c.a === 'osm' ? 'resMeta' : 'resMetaWd'))(rowCityName(l)))} · ${esc(fmtDate(l.b))} – ${esc(fmtDate(l.d))}</div></button></li>`; }).join('')
        + (m.length > top.length ? `<li class="lamp-res lamp-res-more">${esc(tr('resMore')(fmtN(m.length - top.length)))}</li>` : '');
      list.insertAdjacentHTML('beforeend', html); list.hidden = false;   // después de las placas: los resultados del sitio no cambian de orden
    }
    tidyWd();
    injecting = false; fixStatus(m.length);
  }
  // v51: la sección del sitio «Personas registradas en Wikidata (sin placa)» (people.js) llega después y se añade al final; muchas de
  // esas personas tienen ya su lámpara y saldrían dos veces. Se quitan de esa sección las que tienen lámpara (mismo Q-id) y el grupo de
  // lámparas vuelve a quedar al final, así las placas conservan su orden y cada persona sale una sola vez.
  function tidyWd(){
    const list = document.getElementById('results'); if (!list) return;
    const qv = (document.getElementById('q') || {}).value || '', t = qTokens(qv);
    const e = t && SH[shardOf(t)];
    if (e && e.rows && list.querySelector('li.wd-hit')){
      if (!e.ids) e.ids = new Set(e.rows.map(r => r.id));
      let gone = 0;
      list.querySelectorAll('li.wd-hit').forEach(li => { const b = li.querySelector('button[data-pid]'); if (b && e.ids.has(String(b.dataset.pid).replace(/^wd-/, ''))){ li.remove(); gone++; } });
      const sep = list.querySelector('li.wd-sep');
      if (sep){
        if (!list.querySelector('li.wd-hit')) sep.remove();
        else if (gone){ const st = sep.querySelector('.section-t') || sep; const mm = /^(.*·\s*)([\d.,]+)(\+?)$/.exec(st.textContent.trim());
          if (mm && !mm[3]){ const n = Math.max(0, +mm[2].replace(/[.,]/g, '') - gone); st.textContent = mm[1] + fmtN(n); } }
      }
    }
    const lamps = [...list.querySelectorAll(':scope > li.lamp-res')];
    if (lamps.length && list.lastElementChild !== lamps[lamps.length - 1]) for (const li of lamps) list.appendChild(li);
  }
  function bindSearch(){
    const qi = document.getElementById('q'), list = document.getElementById('results'); if (!qi || !list) return;
    const go = () => {
      const v = qi.value, t = qTokens(v);
      clearTimeout(sTmr); sTmr = setTimeout(injectResults, 230);
      if (t) loadShard(shardOf(t)).then(() => { if (qi.value === v){ clearTimeout(sTmr); injectResults(); } });
    };
    qi.addEventListener('input', go); qi.addEventListener('focus', () => { loadIndex().catch(() => {}); });
    new MutationObserver(() => { if (injecting) return;
      if (qi.value && !list.querySelector('li.lamp-res')){ clearTimeout(sTmr); sTmr = setTimeout(injectResults, 30); }
      else if (qi.value){ injecting = true; tidyWd(); injecting = false; } }).observe(list, {childList: true});
    const st = document.getElementById('status'); if (st) new MutationObserver(() => { if (st.textContent !== stOut) fixStatus(); }).observe(st, {childList: true, characterData: true, subtree: true});
    list.addEventListener('click', e => {
      const b = e.target.closest('button[data-lamp]'); if (!b) return;
      const id = b.dataset.lamp;
      loadCity(b.dataset.city).then(() => { const l = BYID.get(id); if (!l) return; closePlaque(false); light(l._k); flyToLamp(l); }).catch(() => {});
    });
  }
  // «N resultados» del sitio: se suman las personas de las lámparas encontradas (el texto lo escribe app3d.js; aquí solo se corrige el número)
  let stOut = null, stBase = null, stM = 0;
  function fixStatus(m){
    const st = document.getElementById('status'); if (!st) return;
    if (m != null) stM = m;
    if (st.textContent !== stOut) stBase = st.textContent;
    const R = I18N[lang] && I18N[lang].results; if (!R || stBase == null) return;
    let txt = stBase;
    if (stM > 0 && (document.getElementById('q') || {}).value){
      const mm = /^([\d.,]+)(\+?)\s+\S+/.exec(stBase);
      const num = n => n === 1 ? 1 : fmtN(n);           // R() decide singular/plural con n === 1
      if (mm){ const n0 = +mm[1].replace(/[.,]/g, ''); txt = R(num(n0 + stM), mm[2] === '+') + stBase.slice(mm[0].length); }
      else txt = R(num(stM), false);
    }
    if (st.textContent !== txt){ stOut = txt; st.textContent = txt; } else stOut = txt;
  }
  // nombres fijos solo muy cerca, como mucho NAMES_MAX, los más cercanos al centro de la pantalla (se eligen al parar)
  let namesEl = null, names = [];
  function pickNames(){
    names = [];
    if (map.getZoom() >= NAMES_Z){
      const W = map.getContainer().clientWidth, Hh = map.getContainer().clientHeight, cx = W / 2, cy = Hh * 0.42;
      const c = [];
      for (const l of inView()){ if (!l._sky || l._k === litKey) continue; const p = headPx(l); if (p.w > 0 && p.x > 40 && p.x < W - 40 && p.y > 40 && p.y < Hh - 40) c.push([Math.hypot(p.x - cx, p.y - cy), l, p]); }
      c.sort((a, b) => a[0] - b[0]);
      const keep = [];
      for (const [, l, p] of c){ if (keep.every(k => Math.abs(k[1].x - p.x) > 150 || Math.abs(k[1].y - p.y) > 34)) keep.push([l, p]); if (keep.length >= NAMES_MAX) break; }
      names = keep.map(k => k[0]);
    }
    paintNames();
  }
  function paintNames(){
    if (!namesEl){ namesEl = document.createElement('div'); namesEl.id = 'lampNames'; namesEl.setAttribute('aria-hidden', 'true'); map.getContainer().appendChild(namesEl); }
    const show = names.length > 0 && !lampsOff() && map.getZoom() >= NAMES_Z; namesEl.hidden = !show; if (!show) return;
    const key = names.map(l => l._k).join();
    if (namesEl.dataset.k !== key){ namesEl.innerHTML = names.map(l => `<span>${esc(l.n)}</span>`).join(''); namesEl.dataset.k = key; }
    const hd = sizes().head * SKY_SC;
    names.forEach((l, i) => { const p = headPx(l), el = namesEl.children[i]; const hide = l._k === hoverId || l._k === openId; el.style.display = hide ? 'none' : ''; el.style.transform = `translate(${Math.round(p.x)}px, ${Math.round(p.y - hd - 6)}px) translate(-50%, -100%)`; });
  }
  // lista de la ciudad (lámpara grande): virtualizada, con filtro
  const ROW = 46;
  function openList(key, fromKey){
    const C = CITY[key]; if (!C || !C.people || !C.people.length) return;
    const el = cardEl(); lastFocus = fromKey ? document.activeElement : null;
    openId = C.lamp._k; tapId = null; hideTip();
    const cn = cityName(C.meta), N = C.people.length, NN = C.people.filter(l => l.t === 'n').length;
    el.innerHTML = closeBtn() + `
      <div class="lp-body lp-listbody"><div class="lp-plate">
        <p class="lp-kicker"><span class="lp-ico">${LAMP_SVG}</span>${esc(tr('listKicker'))}</p>
        <h2 id="lampPlaqueName">${esc(cn)}</h2>
        <div class="lp-rule" aria-hidden="true"><i></i></div>
        <p class="lp-lnote">${esc((() => { const srcs = []; if (C.hasWd) srcs.push('Wikidata, CC0'); if (C.hasCdec) srcs.push('Fondazione CDEC, CC BY 4.0'); if (C.hasWo2) srcs.push('WO2 Personen Oorlogsbronnen, CC BY-SA 4.0'); if (srcs.length > 1) return tr('listNoteMulti')(cn, fmtN(N), srcs.join(' + ')); if (C.hasWo2) return tr('listNoteWo2')(cn, fmtN(N)); if (C.hasCdec) return tr('listNoteCdec')(cn, fmtN(N)); return NN ? tr('listNoteMix')(cn, fmtN(N), fmtN(N - NN), fmtN(NN)) : tr('listNote')(cn, fmtN(N)); })())}</p>
      </div>
      <label class="lp-filter"><span class="lamp-sr">${esc(tr('filterPh'))}</span><input id="lampFilter" type="search" autocomplete="off" spellcheck="false" placeholder="${esc(tr('filterPh'))}"></label>
      <p class="lp-lcount" id="lampLCount" aria-live="polite"></p>
      <div class="lp-vlist" id="lampVList" role="list" aria-label="${esc(cn)}"><div class="lp-vspace"></div></div></div>`;
    placeCard(el); el.style.setProperty('--lp-h', map.getContainer().clientHeight + 'px'); el.hidden = false;
    el.querySelector('#lampPlaqueClose').addEventListener('click', () => closePlaque(true));
    const box = el.querySelector('#lampVList'), space = box.firstElementChild, cnt = el.querySelector('#lampLCount'), fi = el.querySelector('#lampFilter');
    let rows = C.people;
    const paint = () => {
      space.style.height = rows.length * ROW + 'px';
      const a = Math.max(0, Math.floor(box.scrollTop / ROW) - 6), b = Math.min(rows.length, a + Math.ceil((box.clientHeight || 400) / ROW) + 12);
      let h = '';
      for (let i = a; i < b; i++){ const l = rows[i]; h += `<button type="button" role="listitem" class="lp-row" data-k="${esc(l._k)}" style="top:${i * ROW}px"><span class="lp-rn">${esc(l.n)}</span><span class="lp-rd">${esc(fmtDate(l.b))} – ${esc(fmtDate(l.d))}${l.t === 'n' ? ' · ' + esc(tr('rowBorn')) : ''}</span></button>`; }
      space.innerHTML = h;
      cnt.textContent = tr('listCount')(fmtN(rows.length), fmtN(N));
    };
    box.addEventListener('scroll', () => requestAnimationFrame(paint), {passive: true});
    fi.addEventListener('input', () => { const t = nrm(fi.value).split(' ').filter(Boolean); rows = t.length ? C.people.filter(l => { const w = l._nn.split(' '); return t.every(x => w.some(y => y.startsWith(x))); }) : C.people; box.scrollTop = 0; paint(); });
    space.addEventListener('click', e => { const b = e.target.closest('button[data-k]'); if (!b) return; closePlaque(false); light(b.dataset.k); flyToLamp(BYID.get(b.dataset.k)); });
    paint(); paintHighlight();
    el.focus({preventScroll: true});
  }

  // ---------- datos ----------
  const coll = new Intl.Collator('de', {sensitivity: 'base'}), sk = n => { const p = String(n).trim().split(/\s+/); return p[p.length - 1] + ' ' + p.slice(0, -1).join(' '); };
  const bySurname = (a, b) => coll.compare(sk(a.n), sk(b.n)) || (a.id < b.id ? -1 : 1);
  let IDX = null, CDEC_IDX = null, WO2_IDX = null, idxP = null;
  function loadIndex(){
    if (idxP) return idxP;
    const pWd = fetch(IDX_URL).then(r => { if (!r.ok) throw new Error(IDX_URL + ' ' + r.status); return r.json(); });
    const pCdec = fetch(CDEC_IDX_URL).then(r => r.ok ? r.json() : null).catch(() => null);
    const pWo2 = fetch(WO2_IDX_URL).then(r => r.ok ? r.json() : null).catch(() => null);
    idxP = Promise.all([pWd, pCdec, pWo2]).then(([j, cj, wj]) => {
      const add = [];
      for (const e of j.ciudades || []){
        if (!e || !e.k || !isFinite(e.la) || !isFinite(e.lo) || CITY[e.k]) continue;
        const meta = {ciudad: e.c, ciudad_en: e.en, ciudad_qid: e.q, lat: e.la, lon: e.lo, _osm: e.a === 'osm'};
        const c = {key: e.k, file: CDIR + e.k + '.json', cdecFile: null, wo2File: null, la: e.la, lo: e.lo, n: e.n, r: ((e.r || 0) + 200) / M_LAT, meta, state: null, p: null};
        CITIES.push(c);
        const lamp = {id: 'ciudad-' + c.key, _k: 'ciudad-' + c.key, n: e.c, _isCity: true, _city: c.key, _cnt: e.n, _F: 1, _hi: true, _meta: meta, _la: e.la, _lo: e.lo, _h: 140};
        BYID.set(lamp._k, lamp); CITYL.push(lamp); add.push(lamp);
        CITY[c.key] = {meta, people: null, lamp, hasWd: true, hasCdec: false, hasWo2: false};
      }
      for (const e of (cj && cj.ciudades) || []){
        if (!e || !e.k || !isFinite(e.la) || !isFinite(e.lo)) continue;
        if (CITY[e.k]){
          const c = cityByKey(e.k);
          if (c && !c.cdecFile){
            c.cdecFile = CDEC_CDIR + e.k + '.json'; c.n += e.n;
            c.r = Math.max(c.r, ((e.r || 0) + 200) / M_LAT);
            CITY[e.k].lamp._cnt += e.n; CITY[e.k].hasCdec = true;
          }
          continue;
        }
        const meta = {ciudad: e.c, ciudad_en: e.en, ciudad_qid: e.q, lat: e.la, lon: e.lo, _osm: e.a === 'osm'};
        const c = {key: e.k, file: null, cdecFile: CDEC_CDIR + e.k + '.json', wo2File: null, la: e.la, lo: e.lo, n: e.n, r: ((e.r || 0) + 200) / M_LAT, meta, state: null, p: null};
        CITIES.push(c);
        const lamp = {id: 'ciudad-' + c.key, _k: 'ciudad-' + c.key, n: e.c, _isCity: true, _city: c.key, _cnt: e.n, _F: 1, _hi: true, _meta: meta, _la: e.la, _lo: e.lo, _h: 140};
        BYID.set(lamp._k, lamp); CITYL.push(lamp); add.push(lamp);
        CITY[c.key] = {meta, people: null, lamp, hasWd: false, hasCdec: true, hasWo2: false};
      }
      for (const e of (wj && wj.ciudades) || []){
        if (!e || !e.k || !isFinite(e.la) || !isFinite(e.lo)) continue;
        if (CITY[e.k]){
          const c = cityByKey(e.k);
          if (c && !c.wo2File){
            c.wo2File = WO2_CDIR + e.k + '.json'; c.n += e.n;
            c.r = Math.max(c.r, ((e.r || 0) + 200) / M_LAT);
            CITY[e.k].lamp._cnt += e.n; CITY[e.k].hasWo2 = true;
          }
          continue;
        }
        const meta = {ciudad: e.c, ciudad_en: e.en, ciudad_qid: e.q, lat: e.la, lon: e.lo, _osm: e.a === 'osm'};
        const c = {key: e.k, file: null, cdecFile: null, wo2File: WO2_CDIR + e.k + '.json', la: e.la, lo: e.lo, n: e.n, r: ((e.r || 0) + 200) / M_LAT, meta, state: null, p: null};
        CITIES.push(c);
        const lamp = {id: 'ciudad-' + c.key, _k: 'ciudad-' + c.key, n: e.c, _isCity: true, _city: c.key, _cnt: e.n, _F: 1, _hi: true, _meta: meta, _la: e.la, _lo: e.lo, _h: 140};
        BYID.set(lamp._k, lamp); CITYL.push(lamp); add.push(lamp);
        CITY[c.key] = {meta, people: null, lamp, hasWd: false, hasCdec: false, hasWo2: true};
      }
      placeNew(add);
      IDX = j; CDEC_IDX = cj; WO2_IDX = wj; loaded = true; ensure(); build(); renderList(true); checkLazy();
      if ((document.getElementById('q') || {}).value) injectResults();
      return j;
    }).catch(e => { idxP = null; console.warn('lamparas', e); throw e; });
    return idxP;
  }
  const cityByKey = k => CITIES.find(c => c.key === k);
  function loadCity(key){
    return loadIndex().then(() => {
      const c = cityByKey(key); if (!c) throw new Error('lamparas: ciudad ' + key);
      if (!c.p){
        c.state = 'loading';
        const p1 = c.file ? fetch(c.file).then(r => { if (!r.ok) throw new Error(c.file + ' ' + r.status); return r.json(); }) : Promise.resolve(null);
        const p2 = c.cdecFile ? fetch(c.cdecFile).then(r => { if (!r.ok) throw new Error(c.cdecFile + ' ' + r.status); return r.json(); }) : Promise.resolve(null);
        const p3 = c.wo2File ? fetch(c.wo2File).then(r => { if (!r.ok) throw new Error(c.wo2File + ' ' + r.status); return r.json(); }) : Promise.resolve(null);
        c.p = Promise.all([p1, p2, p3]).then(([j1, j2, j3]) => {
          addCity(c, j1, j2, j3); c.state = 'done'; build(); renderList(true);
        }).catch(e => { c.state = null; c.p = null; console.warn('lamparas', e); throw e; });
      }
      return c.p;
    });
  }
  function addCity(c, j1, j2, j3){
    const primary = j1 || j2 || j3 || {};
    const meta = Object.assign({}, c.meta, primary.meta || {}); meta._osm = /ODbL/.test(((primary.meta || {}).licencia || {}).ancla || '');
    const fresh = [];
    for (const [j, src] of [[j1, 'wd'], [j2, 'cdec'], [j3, 'wo2']]){
      if (!j) continue;
      const L = (j.lamps || []).filter(l => l && l.id && l.n && isFinite(l.la) && isFinite(l.lo) && isFinite(l.h));
      for (const l of L){ if (BYID.has(l.id)) continue; l._src = src; l._meta = meta; l._la = l.la; l._lo = l.lo; l._h = l.h; l._k = l.id; l._sky = true; l._S = 1; l._F = 1; l._nn = nrm(l.n); BYID.set(l._k, l); LAMPS.push(l); fresh.push(l); }
    }
    const C = CITY[c.key]; C.meta = meta; C.lamp._meta = meta; C.lamp._cnt = fresh.length; C.people = fresh.slice().sort(bySurname);
    placeNew(fresh);
  }
  function checkLazy(){
    if (!map || !map.getBounds) return;
    const z = map.getZoom();
    if (!IDX){ if (z >= IDX_Z) loadIndex().catch(() => {}); return; }
    if (z < CITY_LOAD_Z) return;
    const b = map.getBounds();
    for (const c of CITIES){
      if (c.state) continue;
      const near = b.getSouth() < c.la + c.r && b.getNorth() > c.la - c.r && b.getWest() < c.lo + c.r * 1.6 && b.getEast() > c.lo - c.r * 1.6;
      if (near) loadCity(c.key).catch(() => {});
    }
  }
  function boot(){
    if (!window.map || !map.on) return setTimeout(boot, 200);
    const wait = () => (map.getLayer && map.getLayer('sel-glow')) ? go() : setTimeout(wait, 250);
    const go = () => {
      bindMap(); bindSearch();
      map.on('style.load', () => setTimeout(ensure, 0));
      map.on('idle', ensure);
      checkLazy();
      document.addEventListener('click', e => { if (e.target.closest('.lang button')) setTimeout(relabel, 0); });
      document.addEventListener('keydown', e => { if (e.key === 'Escape'){ if (openId) closePlaque(true); else if (tapId){ tapId = null; refreshTip(); } } });
      window.KLLamps = {open: openPlaque, close: closePlaque, light, fly: flyToLamp, lamps: LAMPS, cities: CITY, hit: hitAt, headPx, inView, skyK, cityK,
        loadIndex, loadCity, loadShard, matches, index: () => IDX, cdecIndex: () => CDEC_IDX, wo2Index: () => WO2_IDX, allCities: () => CITIES, totalCount: () => (IDX && isFinite(IDX.n) ? IDX.n : 0) + (CDEC_IDX && isFinite(CDEC_IDX.n) ? CDEC_IDX.n : 0) + (WO2_IDX && isFinite(WO2_IDX.n) ? WO2_IDX.n : 0),
        get openId(){ return openId; }, get litKey(){ return litKey; },
        // v57: el filtro del contador cambió: rehacer lo que no es WebGL (nombre al pasar, lista accesible, luz y nombres fijos)
        refreshFilter(){ if (lampsOff()){ tapId = null; hoverId = null; focusId = null; if (openId) closePlaque(false); } paintHighlight(); renderList(true); refreshTip(); paintLit(); paintNames(); if (map.triggerRepaint) map.triggerRepaint(); },
        state: () => (IDX ? 'index:done ' : 'index:no ') + CITIES.filter(c => c.state).map(c => c.key + ':' + c.state).join(' ')};
    };
    wait();
  }
  boot();
})();
