const I18N = {
  es: {
    title:'Lista Kauffmann', subtitle:'Stolpersteine en Alemania y otros 26 países de Europa · Un nombre, una vida.',
    searchLabel:'Buscar por nombre', searchPh:'Nombre, apellido o calle…', cityLabel:'Lugar', cityPh:'Filtrar por lugar (opcional)',
    loading:'Cargando las placas…', offlineArea:'Sin conexión: esta zona todavía no está guardada en este aparato.', offSave:n=>`Guardar el mapa para usarlo sin conexión (unos ${n} MB)`, offSaving:(a,b)=>`Guardando el mapa… ${a} de ${b} archivos`, offDone:'Mapa guardado: funciona sin conexión en este aparato.', offFail:'No se pudo guardar todo. Inténtelo de nuevo con conexión.', offNoSW:'Este navegador no permite guardar el mapa sin conexión.', ready:n=>`${n} placas en el mapa. Escriba un nombre para buscar.`,
    results:(n,more)=>`${n}${more?'+':''} resultado${n===1?'':'s'}`, none:'Sin resultados. Pruebe otra grafía, solo el apellido, o quite el filtro de lugar.',
    similar:'(grafías parecidas)', back:'← Volver a los resultados', inscription:'Inscripción de la placa', address:'Dirección', country:'País', countryName:{DE:'Alemania',NL:'Países Bajos',FR:'Francia',AT:'Austria',NO:'Noruega',CZ:'Chequia',IT:'Italia',ES:'España',BE:'Bélgica',LU:'Luxemburgo',HU:'Hungría',LT:'Lituania',CH:'Suiza',PL:'Polonia',SK:'Eslovaquia',JE:'Jersey',HR:'Croacia',DK:'Dinamarca',GG:'Guernsey',FI:'Finlandia',AD:'Andorra',IE:'Irlanda',SE:'Suecia',LV:'Letonia',RO:'Rumanía',GB:'Reino Unido',LI:'Liechtenstein',SI:'Eslovenia',UA:'Ucrania',GR:'Grecia'}, place:'Lugar', district:'Barrio',
    born:'Nacimiento', died:'Muerte', laid:'Placa colocada', type:'Tipo', threshold:'Stolperschwelle (umbral conmemorativo)',
    photo:'Foto de la placa: Wikimedia Commons — ver autor y licencia', bio:'Biografía y fuentes', research:'Buscar en las fuentes',
    researchNote:'Enlaces externos; la Lista Kauffmann no copia sus datos.',
    gb:'Libro Conmemorativo del Archivo Federal Alemán (Gedenkbuch)', yv:'Yad Vashem — Base central de nombres de víctimas de la Shoá', ushmm:'USHMM — Base de sobrevivientes y víctimas', arolsen:'Arolsen Archives',
    gbSearch:'Buscar en el Gedenkbuch', yvSearch:'Buscar en Yad Vashem', ushmmSearch:'Buscar en USHMM', arolsenSearch:'Buscar en Arolsen Archives',
    gbSearchPage:'Gedenkbuch (Bundesarchiv): abrir la página de búsqueda (el nombre no se rellena solo)',
    arolsenSearchName:n=>`Buscar «${n}» en Arolsen Archives`,
    yvSearchName:n=>`Buscar «${n}» en Yad Vashem (Base central de nombres de víctimas de la Shoá)`,
    ushmmSearchName:n=>`Buscar «${n}» en USHMM (base de sobrevivientes y víctimas)`,
    hhSearchName:n=>`Buscar «${n}» en Stolpersteine Hamburg`,
    beSearchName:n=>`Buscar «${n}» en Stolpersteine Berlin`,
    share:'Copiar enlace a esta placa', copied:'Enlace copiado', copyName:'Copiar nombre', nameCopied:'Nombre copiado',
    directions:'Cómo llegar (Google Maps)', osmDir:'Cómo llegar (OpenStreetMap)', sources:'Fuentes de esta ficha', derived:'(lugar deducido de placas cercanas)', posApprox:'Posición aproximada (del edificio, por su dirección en OpenStreetMap)', posApproxPhoto:'Posición aproximada (la de la foto de la placa en Wikimedia Commons, comprobada con la dirección en OpenStreetMap)', posLabel:'Posición',
    discTitle:'Las fuentes no coinciden', discBody:(a,alt)=>`Esta ficha muestra la dirección y la posición de OpenStreetMap («${a}»; el punto está en esa calle). Otras fuentes dan «${alt}» (a unos 250–330 m). No se sabe con certeza dónde está la piedra. El punto de la fuente no se ha tocado; solo el dibujo se desplaza unos 0,85 m hacia la acera, para que no quede sobre la fachada.`, discAlt:alt=>`Dan «${alt}»:`, discMain:a=>`Dan «${a}»:`,
    about:'Acerca de los datos', close:'Cerrar', noinsc:'No hay transcripción de la inscripción en las fuentes.',
    attribution:'Datos: © <a href="https://www.openstreetmap.org/copyright">colaboradores de OpenStreetMap</a> (ODbL), <a href="https://www.wikidata.org">Wikidata</a> (CC0), Koordinierungsstelle Stolpersteine Berlin (CC BY) y conjuntos municipales abiertos (dl-de/zero-2-0, dl-de/by-2-0, CC BY 4.0, CC0). Mapa base © OpenStreetMap.',
    aboutHtml:m=>`<h2>Acerca de este mapa</h2><p>Los <em>Stolpersteine</em> («piedras de tropiezo») son placas de latón del artista Gunter Demnig, colocadas frente al último domicilio elegido libremente por personas perseguidas, deportadas o asesinadas por el nazismo.</p>
      <p>Este mapa reúne <strong>${m.count}</strong> placas en Alemania, Países Bajos, Francia, Austria, Noruega, Chequia, Italia, España, Bélgica, Luxemburgo, Hungría, Lituania, Suiza, Polonia, Eslovaquia, Jersey, Croacia, Dinamarca, Guernsey, Finlandia, Andorra, Irlanda, Suecia, Letonia, Rumanía, Reino Unido y Liechtenstein. De ellas, <strong>${m.odbl_count}</strong> proceden de OpenStreetMap (instantánea ${m.osm_snapshot.slice(0,10)} para Alemania, Irlanda, Suecia, Jersey, Finlandia y Rumanía; ${(m.v20_added||{}).snapshot_osm.slice(0,10)}, refrescada el 2026-11-20, para el resto) y Wikidata (${(m.wikidata_added||{}).snapshot||m.wikidata_snapshot} para esos países; ${(m.v20_added||{}).snapshot_wikidata} para el resto); <strong>${m.berlin_count}</strong> de la lista abierta de Stolpersteine de Berlín (Creative Commons Attribution, cc-by); <strong>${m.koeln_count}</strong> de la de Colonia (Datenlizenz Deutschland – Zero – Version 2.0); y <strong>${m.v22_count}</strong> de trece conjuntos municipales abiertos añadidos en v22: Den Haag, Krefeld, Mönchengladbach, Monza e Brianza, Viersen, Firenze, Moers (GDI-DE), Xanten, Grevenbroich, Memmingen, Erkrath, Dresden y Dormagen (Aachen y Schwalmtal también comprobadas, sin placas nuevas). <strong>No están todas</strong>: según la Stiftung Spuren – Gunter Demnig hay más de 116.000 Stolpersteine en Europa, la mayoría en Alemania, y muchas aún no están registradas en datos abiertos. Si no encuentra a su familiar, consulte también <a href="https://www.stolpersteine.eu">stolpersteine.eu</a> y las iniciativas locales (p. ej. <a href="https://www.stolpersteine-berlin.de">Berlín</a>, <a href="https://www.stolpersteine-hamburg.de">Hamburgo</a>).</p>
      <p>Ningún dato ha sido inventado: cada campo procede de las fuentes citadas. Pueden existir errores o duplicados; las correcciones de las placas de OpenStreetMap o Wikidata se hacen en esas fuentes, y las de las listas municipales abiertas (Berlín, Colonia, Den Haag, Krefeld, Mönchengladbach, Monza e Brianza, Viersen, Firenze, Moers, Xanten, Grevenbroich, Memmingen, Erkrath, Dresden y Dormagen) en los portales de origen o avisándonos.</p>
      <p>Posición en el mapa: las columnas se dibujan, en general, sobre la acera. Si el punto registrado cae dentro de un edificio de OpenStreetMap o a menos de medio metro de su fachada, solo se desplaza el dibujo hacia la calle: normalmente menos de 25 m; en 294 placas (grupos grandes o calles sin hueco tras la regla de calzada de v20r4) el dibujo queda más lejos, hasta unos 47 m (lista en «excepciones-25m-v20.csv»), y en 109 no se ha podido dejar medio metro libre (lista en «residuales-acera-v20.csv»). Las que quedarían sobre la calzada de una vía rodada sin hueco de acera se listan en «calzada-v20.csv». Las coordenadas de los datos y de los enlaces «Cómo llegar» siguen siendo las originales.</p>
      <p>Licencias: las placas de OpenStreetMap y Wikidata (<a href="data/stones.json">data/stones.json</a>, <a href="api/v1/odbl/index.json">api/v1/odbl</a>) están bajo <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>. Las añadidas de la lista abierta de Berlín (<a href="data/berlin-added-20261121.json">data/berlin-added-20261121.json</a>, <a href="api/v1/cc-by/index.json">api/v1/cc-by</a>) son <a href="https://opendefinition.org/licenses/cc-by/">Creative Commons Attribution (cc-by)</a>, atribución: Koordinierungsstelle Stolpersteine Berlin; no se copian las biografías de stolpersteine-berlin.de. Las de Colonia, Mönchengladbach, Krefeld, Viersen, Moers (GDI-DE), Xanten, Erkrath y Dormagen (<a href="api/v1/dl-de-zero/index.json">api/v1/dl-de-zero</a>) están bajo la <a href="https://www.govdata.de/dl-de/zero-2-0">Datenlizenz Deutschland – Zero – Version 2.0</a>; Dresden (<a href="api/v1/dl-de-by/index.json">api/v1/dl-de-by</a>) bajo <a href="https://www.govdata.de/dl-de/by-2-0">dl-de/by-2-0</a> (Datenquelle: Landeshauptstadt Dresden, dl-de/by-2-0, opendata.dresden.de); Den Haag, Memmingen (Geodaten Stadt Memmingen) y Firenze (<a href="api/v1/cc-by-4/index.json">api/v1/cc-by-4</a>) bajo <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; Monza e Brianza (Provincia di Monza e della Brianza) y Grevenbroich (<a href="api/v1/cc0-opendata/index.json">api/v1/cc0-opendata</a>) bajo <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. Las placas añadidas en v47 de OpenStreetMap (<a href="data/osm47-added-20261206.json">data/osm47-added-20261206.json</a>) están bajo la <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a> (© colaboradores de OpenStreetMap), las de Wikidata (<a href="data/wd47-added-20261206.json">data/wd47-added-20261206.json</a>) bajo <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a> y las de Leipzig (<a href="data/leipzig-added-20261206.json">data/leipzig-added-20261206.json</a>; <a href="api/v1/dl-de-by-odbl/index.json">api/v1/dl-de-by-odbl</a>; Datenquelle: Stadt Leipzig, dl-de/by-2-0, datos modificados) bajo <a href="https://www.govdata.de/dl-de/by-2-0">dl-de/by-2-0</a> <strong>y</strong> <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a> (posición geocodificada con Nominatim, © colaboradores de OpenStreetMap). Las añadidas de las listas de Stolpersteine de Wikipedia (<a href="data/wp47-added-20261206.json">data/wp47-added-20261206.json</a>, <a href="api/v1/cc-by-sa/index.json">api/v1/cc-by-sa</a>; autores de Wikipedia, cada placa enlaza su artículo y la versión usada) están bajo <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; las de esas mismas listas sin coordenadas propias (<a href="data/wpgeo47-added-20261206.json">data/wpgeo47-added-20261206.json</a>, <a href="api/v1/cc-by-sa-odbl/index.json">api/v1/cc-by-sa-odbl</a>) llevan una posición geocodificada por dirección con Nominatim y están bajo <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> (autores de Wikipedia) <strong>y</strong> <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a> (© colaboradores de OpenStreetMap). Lámparas conmemorativas de víctimas italianas de la Shoah (<a href="data/cdec/index.json">data/cdec/index.json</a>): <a href="https://digital-library.cdec.it/" target="_blank" rel="noopener noreferrer">Fondazione CDEC — I nomi della Shoah Italiana</a> (<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>). Lámparas conmemorativas de víctimas de la Shoah y persecución nazi en los Países Bajos (<a href="data/wo2/index.json">data/wo2/index.json</a>): <a href="https://data.oorlogsbronnen.nl/datasets" target="_blank" rel="noopener noreferrer">WO2 Personen Oorlogsbronnen (Stichting WO2Net)</a> (<a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener noreferrer">CC BY-SA 4.0</a>) y WO2 Thesaurus (<a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener noreferrer">CC0 1.0</a>). Fotos: Wikimedia Commons, cada una con su propia licencia. Detalle en <a href="LICENCIAS.md">LICENCIAS.md</a>.</p>`
  },
  de: {
    title:'Kauffmann-Liste', subtitle:'Stolpersteine in Deutschland und 26 weiteren Ländern Europas · Ein Name, ein Leben.',
    searchLabel:'Nach Namen suchen', searchPh:'Vorname, Nachname oder Straße…', cityLabel:'Ort', cityPh:'Nach Ort filtern (optional)',
    loading:'Stolpersteine werden geladen…', offlineArea:'Keine Verbindung: Dieser Bereich ist auf diesem Gerät noch nicht gespeichert.', offSave:n=>`Karte für die Nutzung ohne Verbindung speichern (etwa ${n} MB)`, offSaving:(a,b)=>`Karte wird gespeichert… ${a} von ${b} Dateien`, offDone:'Karte gespeichert: funktioniert auf diesem Gerät ohne Verbindung.', offFail:'Nicht alles konnte gespeichert werden. Bitte mit Verbindung erneut versuchen.', offNoSW:'Dieser Browser kann die Karte nicht für die Nutzung ohne Verbindung speichern.', ready:n=>`${n} Stolpersteine auf der Karte. Geben Sie einen Namen ein.`,
    results:(n,more)=>`${n}${more?'+':''} Treffer`, none:'Keine Treffer. Versuchen Sie eine andere Schreibweise, nur den Nachnamen oder entfernen Sie den Ortsfilter.',
    similar:'(ähnliche Schreibweisen)', back:'← Zurück zu den Treffern', inscription:'Inschrift', address:'Adresse', country:'Land', countryName:{DE:'Deutschland',NL:'Niederlande',FR:'Frankreich',AT:'Österreich',NO:'Norwegen',CZ:'Tschechien',IT:'Italien',ES:'Spanien',BE:'Belgien',LU:'Luxemburg',HU:'Ungarn',LT:'Litauen',CH:'Schweiz',PL:'Polen',SK:'Slowakei',JE:'Jersey',HR:'Kroatien',DK:'Dänemark',GG:'Guernsey',FI:'Finnland',AD:'Andorra',IE:'Irland',SE:'Schweden',LV:'Lettland',RO:'Rumänien',GB:'Vereinigtes Königreich',LI:'Liechtenstein',SI:'Slowenien',UA:'Ukraine',GR:'Griechenland'}, place:'Ort', district:'Stadtteil',
    born:'Geboren', died:'Gestorben', laid:'Verlegt', type:'Art', threshold:'Stolperschwelle',
    photo:'Foto des Steins: Wikimedia Commons — Urheber und Lizenz ansehen', bio:'Biografie und Quellen', research:'In den Quellen suchen',
    researchNote:'Externe Links; die Kauffmann-Liste kopiert deren Daten nicht.',
    gb:'Gedenkbuch des Bundesarchivs', yv:'Yad Vashem — Zentrale Datenbank der Namen der Holocaustopfer', ushmm:'USHMM — Holocaust Survivors and Victims Database', arolsen:'Arolsen Archives',
    gbSearch:'Im Gedenkbuch suchen', yvSearch:'Bei Yad Vashem suchen', ushmmSearch:'Beim USHMM suchen', arolsenSearch:'In den Arolsen Archives suchen',
    gbSearchPage:'Gedenkbuch (Bundesarchiv): Suchseite öffnen (der Name wird nicht vorausgefüllt)',
    arolsenSearchName:n=>`„${n}“ in den Arolsen Archives suchen`,
    yvSearchName:n=>`„${n}“ bei Yad Vashem suchen (Zentrale Datenbank der Namen der Holocaustopfer)`,
    ushmmSearchName:n=>`„${n}“ beim USHMM suchen (Holocaust Survivors and Victims Database)`,
    hhSearchName:n=>`„${n}“ bei Stolpersteine Hamburg suchen`,
    beSearchName:n=>`„${n}“ bei Stolpersteine Berlin suchen`,
    share:'Link zu diesem Stein kopieren', copied:'Link kopiert', copyName:'Namen kopieren', nameCopied:'Name kopiert',
    directions:'Route (Google Maps)', osmDir:'Route (OpenStreetMap)', sources:'Quellen dieses Eintrags', derived:'(Ort aus benachbarten Steinen abgeleitet)', posApprox:'Ungefähre Position (Gebäude laut Adresse in OpenStreetMap)', posApproxPhoto:'Ungefähre Position (die des Fotos des Steins auf Wikimedia Commons, mit der Adresse in OpenStreetMap geprüft)', posLabel:'Position',
    discTitle:'Die Quellen widersprechen sich', discBody:(a,alt)=>`Dieser Eintrag zeigt Adresse und Position aus OpenStreetMap („${a}“; der Punkt liegt an dieser Straße). Andere Quellen nennen „${alt}“ (etwa 250–330 m entfernt). Wo der Stein wirklich liegt, ist nicht sicher. Der Quellpunkt ist unverändert; nur die Darstellung ist etwa 0,85 m auf den Gehweg versetzt, damit sie nicht auf der Fassade liegt.`, discAlt:alt=>`Nennen „${alt}“:`, discMain:a=>`Nennen „${a}“:`,
    about:'Über die Daten', close:'Schließen', noinsc:'Für diesen Stein ist in den Quellen keine Inschrift erfasst.',
    attribution:'Daten: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap-Mitwirkende</a> (ODbL), <a href="https://www.wikidata.org">Wikidata</a> (CC0), Koordinierungsstelle Stolpersteine Berlin (CC BY) und offene kommunale Datensätze (dl-de/zero-2-0, dl-de/by-2-0, CC BY 4.0, CC0). Kartengrundlage © OpenStreetMap.',
    aboutHtml:m=>`<h2>Über diese Karte</h2><p>Stolpersteine sind Gedenktafeln aus Messing des Künstlers Gunter Demnig, verlegt vor dem letzten frei gewählten Wohnort von Menschen, die im Nationalsozialismus verfolgt, deportiert oder ermordet wurden.</p>
      <p>Diese Karte zeigt <strong>${m.count}</strong> Steine in Deutschland, Niederlande, Frankreich, Österreich, Norwegen, Tschechien, Italien, Spanien, Belgien, Luxemburg, Ungarn, Litauen, Schweiz, Polen, Slowakei, Jersey, Kroatien, Dänemark, Guernsey, Finnland, Andorra, Irland, Schweden, Lettland, Rumänien, Vereinigtes Königreich und Liechtenstein. Davon stammen <strong>${m.odbl_count}</strong> aus OpenStreetMap (Stand ${m.osm_snapshot.slice(0,10)} für Deutschland, Irland, Schweden, Jersey, Finnland und Rumänien; ${(m.v20_added||{}).snapshot_osm.slice(0,10)}, am 2026-11-20 aufgefrischt, für die übrigen) und Wikidata (${(m.wikidata_added||{}).snapshot||m.wikidata_snapshot} für diese Länder; ${(m.v20_added||{}).snapshot_wikidata} für die übrigen); <strong>${m.berlin_count}</strong> aus der offenen Berliner Stolperstein-Liste (Creative Commons Attribution, cc-by); <strong>${m.koeln_count}</strong> aus der Kölner Liste (Datenlizenz Deutschland – Zero – Version 2.0); sowie <strong>${m.v22_count}</strong> aus dreizehn in v22 ergänzten offenen kommunalen Datensätzen: Den Haag, Krefeld, Mönchengladbach, Monza e Brianza, Viersen, Florenz, Moers (GDI-DE), Xanten, Grevenbroich, Memmingen, Erkrath, Dresden und Dormagen (Aachen und Schwalmtal ebenfalls geprüft, ohne neue Steine). <strong>Sie ist unvollständig</strong>: Laut Stiftung Spuren – Gunter Demnig liegen über 116.000 Stolpersteine in Europa, die meisten in Deutschland. Finden Sie einen Namen nicht, sehen Sie bitte auch bei <a href="https://www.stolpersteine.eu">stolpersteine.eu</a> und den lokalen Initiativen nach (z. B. <a href="https://www.stolpersteine-berlin.de">Berlin</a>, <a href="https://www.stolpersteine-hamburg.de">Hamburg</a>).</p>
      <p>Es wurden keine Angaben erfunden; jedes Feld stammt aus den genannten Quellen. Fehler oder Doppelungen sind möglich; Korrekturen an Einträgen aus OpenStreetMap oder Wikidata gehören dorthin, Korrekturen an den kommunalen offenen Listen (Berlin, Köln, Den Haag, Krefeld, Mönchengladbach, Monza e Brianza, Viersen, Florenz, Moers, Xanten, Grevenbroich, Memmingen, Erkrath, Dresden und Dormagen) in die jeweiligen Quellportale oder an uns.</p>
      <p>Position auf der Karte: Die Säulen stehen in der Regel auf dem Gehweg. Liegt ein erfasster Punkt in einem OpenStreetMap-Gebäude oder weniger als einen halben Meter von dessen Fassade entfernt, wird nur die Darstellung zur Straße hin verschoben: normalerweise weniger als 25 m; bei 294 Steinen (große Gruppen oder Straßen ohne freie Stelle nach der Fahrbahnregel von v20r4) liegt die Darstellung weiter entfernt, bis etwa 47 m (Liste in „excepciones-25m-v20.csv“), und bei 109 ließ sich kein halber Meter Abstand freihalten (Liste in „residuales-acera-v20.csv“). Steine auf der Fahrbahn ohne Gehwegplatz stehen in „calzada-v20.csv“. Die Koordinaten in den Daten und in den Routenlinks bleiben die ursprünglichen.</p>
      <p>Lizenzen: Die Stolpersteine aus OpenStreetMap und Wikidata (<a href="data/stones.json">data/stones.json</a>, <a href="api/v1/odbl/index.json">api/v1/odbl</a>) stehen unter der <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>. Die zusätzlich übernommenen Einträge der Berliner Open-Data-Liste (<a href="data/berlin-added-20261121.json">data/berlin-added-20261121.json</a>, <a href="api/v1/cc-by/index.json">api/v1/cc-by</a>) stehen unter <a href="https://opendefinition.org/licenses/cc-by/">Creative Commons Attribution (cc-by)</a>, Namensnennung: Koordinierungsstelle Stolpersteine Berlin; die biografischen Texte von stolpersteine-berlin.de werden nicht übernommen. Die Einträge für Köln, Mönchengladbach, Krefeld, Viersen, Moers (GDI-DE), Xanten, Erkrath und Dormagen (<a href="api/v1/dl-de-zero/index.json">api/v1/dl-de-zero</a>) stehen unter <a href="https://www.govdata.de/dl-de/zero-2-0">dl-de/zero-2-0</a>; Dresden (<a href="api/v1/dl-de-by/index.json">api/v1/dl-de-by</a>) unter <a href="https://www.govdata.de/dl-de/by-2-0">dl-de/by-2-0</a> (Datenquelle: Landeshauptstadt Dresden, dl-de/by-2-0, opendata.dresden.de); Den Haag, Memmingen (Geodaten Stadt Memmingen) und Florenz (<a href="api/v1/cc-by-4/index.json">api/v1/cc-by-4</a>) unter <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; Monza e Brianza (Provincia di Monza e della Brianza) sowie Grevenbroich (<a href="api/v1/cc0-opendata/index.json">api/v1/cc0-opendata</a>) unter <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. Die in v47 ergänzten Einträge aus OpenStreetMap (<a href="data/osm47-added-20261206.json">data/osm47-added-20261206.json</a>) stehen unter der <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a> (© OpenStreetMap-Mitwirkende), die aus Wikidata (<a href="data/wd47-added-20261206.json">data/wd47-added-20261206.json</a>) unter <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a> und die aus Leipzig (<a href="data/leipzig-added-20261206.json">data/leipzig-added-20261206.json</a>; <a href="api/v1/dl-de-by-odbl/index.json">api/v1/dl-de-by-odbl</a>; Datenquelle: Stadt Leipzig, dl-de/by-2-0, Daten verändert) unter <a href="https://www.govdata.de/dl-de/by-2-0">dl-de/by-2-0</a> <strong>und</strong> <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a> (Position per Nominatim geokodiert, © OpenStreetMap-Mitwirkende). Die aus den Stolperstein-Listen der Wikipedia übernommenen (<a href="data/wp47-added-20261206.json">data/wp47-added-20261206.json</a>, <a href="api/v1/cc-by-sa/index.json">api/v1/cc-by-sa</a>; Wikipedia-Autoren, jeder Stein verlinkt Artikel und verwendete Version) stehen unter <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; die aus denselben Listen ohne eigene Koordinaten (<a href="data/wpgeo47-added-20261206.json">data/wpgeo47-added-20261206.json</a>, <a href="api/v1/cc-by-sa-odbl/index.json">api/v1/cc-by-sa-odbl</a>) haben eine per Adresse mit Nominatim geocodierte Position und stehen unter <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> (Wikipedia-Autoren) <strong>und</strong> <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a> (© OpenStreetMap-Mitwirkende). Gedenklampen für italienische Opfer der Schoah (<a href="data/cdec/index.json">data/cdec/index.json</a>): <a href="https://digital-library.cdec.it/" target="_blank" rel="noopener noreferrer">Fondazione CDEC — I nomi della Shoah Italiana</a> (<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>). Gedenklampen für Opfer der Schoah und nationalsozialistischer Verfolgung in den Niederlanden (<a href="data/wo2/index.json">data/wo2/index.json</a>): <a href="https://data.oorlogsbronnen.nl/datasets" target="_blank" rel="noopener noreferrer">WO2 Personen Oorlogsbronnen (Stichting WO2Net)</a> (<a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener noreferrer">CC BY-SA 4.0</a>) und WO2 Thesaurus (<a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener noreferrer">CC0 1.0</a>). Fotos: Wikimedia Commons mit jeweils eigener Lizenz. Einzelheiten in <a href="LICENCIAS.md">LICENCIAS.md</a>.</p>`
  },
  en: {
    title:'Kauffmann List', subtitle:'Stolpersteine in Germany and 26 other European countries · One name, one life.',
    searchLabel:'Search by name', searchPh:'First name, surname or street…', cityLabel:'Place', cityPh:'Filter by place (optional)',
    loading:'Loading stones…', offlineArea:'Offline: this area is not saved on this device yet.', offSave:n=>`Save the map for offline use (about ${n} MB)`, offSaving:(a,b)=>`Saving the map… ${a} of ${b} files`, offDone:'Map saved: it works offline on this device.', offFail:'Not everything could be saved. Please try again when online.', offNoSW:'This browser cannot save the map for offline use.', ready:n=>`${n} stones on the map. Type a name to search.`,
    results:(n,more)=>`${n}${more?'+':''} result${n===1?'':'s'}`, none:'No results. Try another spelling, the surname only, or clear the place filter.',
    similar:'(similar spellings)', back:'← Back to results', inscription:'Inscription', address:'Address', country:'Country', countryName:{DE:'Germany',NL:'Netherlands',FR:'France',AT:'Austria',NO:'Norway',CZ:'Czechia',IT:'Italy',ES:'Spain',BE:'Belgium',LU:'Luxembourg',HU:'Hungary',LT:'Lithuania',CH:'Switzerland',PL:'Poland',SK:'Slovakia',JE:'Jersey',HR:'Croatia',DK:'Denmark',GG:'Guernsey',FI:'Finland',AD:'Andorra',IE:'Ireland',SE:'Sweden',LV:'Latvia',RO:'Romania',GB:'United Kingdom',LI:'Liechtenstein',SI:'Slovenia',UA:'Ukraine',GR:'Greece'}, place:'Place', district:'District',
    born:'Born', died:'Died', laid:'Stone laid', type:'Type', threshold:'Stolperschwelle (memorial threshold)',
    photo:'Photo of the stone: Wikimedia Commons — see author and licence', bio:'Biography and sources', research:'Search the sources',
    researchNote:'External links; the Kauffmann List does not copy their data.',
    gb:'German Federal Archives Memorial Book (Gedenkbuch)', yv:'Yad Vashem — Central Database of Shoah Victims’ Names', ushmm:'USHMM — Holocaust Survivors and Victims Database', arolsen:'Arolsen Archives',
    gbSearch:'Search the Gedenkbuch', yvSearch:'Search Yad Vashem', ushmmSearch:'Search USHMM', arolsenSearch:'Search Arolsen Archives',
    gbSearchPage:'Gedenkbuch (Bundesarchiv): open the search page (the name is not pre-filled)',
    arolsenSearchName:n=>`Search “${n}” in the Arolsen Archives`,
    yvSearchName:n=>`Search “${n}” in Yad Vashem (Central Database of Shoah Victims’ Names)`,
    ushmmSearchName:n=>`Search “${n}” in the USHMM Holocaust Survivors and Victims Database`,
    hhSearchName:n=>`Search “${n}” on Stolpersteine Hamburg`,
    beSearchName:n=>`Search “${n}” on Stolpersteine Berlin`,
    share:'Copy link to this stone', copied:'Link copied', copyName:'Copy name', nameCopied:'Name copied',
    directions:'Directions (Google Maps)', osmDir:'Directions (OpenStreetMap)', sources:'Sources for this record', derived:'(place inferred from nearby stones)', posApprox:'Approximate position (the building, from its address in OpenStreetMap)', posApproxPhoto:'Approximate position (that of the stone’s photo on Wikimedia Commons, checked against the address in OpenStreetMap)', posLabel:'Position',
    discTitle:'Sources disagree', discBody:(a,alt)=>`This record shows the address and position from OpenStreetMap (“${a}”; the point lies on that street). Other sources give “${alt}” (about 250–330 m away). It is not certain where the stone is. The source point is untouched; only the drawing is shifted about 0.85 m onto the pavement so it does not sit on the façade.`, discAlt:alt=>`Give “${alt}”:`, discMain:a=>`Give “${a}”:`,
    about:'About the data', close:'Close', noinsc:'No transcription of the inscription in the sources.',
    attribution:'Data: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a> (ODbL), <a href="https://www.wikidata.org">Wikidata</a> (CC0), Koordinierungsstelle Stolpersteine Berlin (CC BY) and municipal open datasets (dl-de/zero-2-0, dl-de/by-2-0, CC BY 4.0, CC0). Base map © OpenStreetMap.',
    aboutHtml:m=>`<h2>About this map</h2><p>Stolpersteine (“stumbling stones”) are brass plaques by the artist Gunter Demnig, set in front of the last freely chosen home of people persecuted, deported or murdered under National Socialism.</p>
      <p>This map shows <strong>${m.count}</strong> stones in Germany, Netherlands, France, Austria, Norway, Czechia, Italy, Spain, Belgium, Luxembourg, Hungary, Lithuania, Switzerland, Poland, Slovakia, Jersey, Croatia, Denmark, Guernsey, Finland, Andorra, Ireland, Sweden, Latvia, Romania, United Kingdom and Liechtenstein. Of these, <strong>${m.odbl_count}</strong> come from OpenStreetMap (snapshot ${m.osm_snapshot.slice(0,10)} for Germany, Ireland, Sweden, Jersey, Finland and Romania; ${(m.v20_added||{}).snapshot_osm.slice(0,10)}, refreshed on 2026-11-20, for the rest) and Wikidata (${(m.wikidata_added||{}).snapshot||m.wikidata_snapshot} for those countries; ${(m.v20_added||{}).snapshot_wikidata} for the rest); <strong>${m.berlin_count}</strong> from Berlin’s open Stolpersteine list (Creative Commons Attribution, cc-by); <strong>${m.koeln_count}</strong> from the Cologne list (Data licence Germany – Zero – Version 2.0); and <strong>${m.v22_count}</strong> from thirteen municipal open datasets added in v22: Den Haag, Krefeld, Mönchengladbach, Monza e Brianza, Viersen, Florence, Moers (GDI-DE), Xanten, Grevenbroich, Memmingen, Erkrath, Dresden and Dormagen (Aachen and Schwalmtal also checked, 0 new stones). <strong>It is incomplete</strong>: according to Stiftung Spuren – Gunter Demnig there are over 116,000 Stolpersteine in Europe, most of them in Germany. If you cannot find a name, please also check <a href="https://www.stolpersteine.eu">stolpersteine.eu</a> and local initiatives (e.g. <a href="https://www.stolpersteine-berlin.de">Berlin</a>, <a href="https://www.stolpersteine-hamburg.de">Hamburg</a>).</p>
      <p>No data has been invented; every field comes from the cited sources. Errors or duplicates are possible; corrections to OpenStreetMap or Wikidata plaques belong there, and corrections to the municipal open-data lists (Berlin, Cologne, Den Haag, Krefeld, Mönchengladbach, Monza e Brianza, Viersen, Florence, Moers, Xanten, Grevenbroich, Memmingen, Erkrath, Dresden and Dormagen) belong in their source portals or with us.</p>
      <p>Position on the map: the columns are, in general, drawn on the pavement. If a recorded point falls inside an OpenStreetMap building or less than half a metre from its façade, only the drawing is moved towards the street: normally less than 25 m; for 294 stones (large groups or streets with no free spot after the v20r4 roadway rule) the drawing ends up further away, up to about 47 m (list in “excepciones-25m-v20.csv”), and for 109 half a metre of clearance could not be kept (list in “residuales-acera-v20.csv”). Stones that would sit on a carriageway with no sidewalk spot are listed in “calzada-v20.csv”. The coordinates in the data and in the directions links stay the original ones.</p>
      <p>Licences: plaques from OpenStreetMap and Wikidata (<a href="data/stones.json">data/stones.json</a>, <a href="api/v1/odbl/index.json">api/v1/odbl</a>) are under <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a>. Those added from Berlin’s open list (<a href="data/berlin-added-20261121.json">data/berlin-added-20261121.json</a>, <a href="api/v1/cc-by/index.json">api/v1/cc-by</a>) are under <a href="https://opendefinition.org/licenses/cc-by/">Creative Commons Attribution (cc-by)</a>, attribution: Koordinierungsstelle Stolpersteine Berlin; biographies from stolpersteine-berlin.de are not copied. Entries for Cologne, Mönchengladbach, Krefeld, Viersen, Moers (GDI-DE), Xanten, Erkrath and Dormagen (<a href="api/v1/dl-de-zero/index.json">api/v1/dl-de-zero</a>) are under <a href="https://www.govdata.de/dl-de/zero-2-0">dl-de/zero-2-0</a>; Dresden (<a href="api/v1/dl-de-by/index.json">api/v1/dl-de-by</a>) under <a href="https://www.govdata.de/dl-de/by-2-0">dl-de/by-2-0</a> (Datenquelle: Landeshauptstadt Dresden, dl-de/by-2-0, opendata.dresden.de); Den Haag, Memmingen (Geodaten Stadt Memmingen) and Florence (<a href="api/v1/cc-by-4/index.json">api/v1/cc-by-4</a>) under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; Monza e Brianza (Provincia di Monza e della Brianza) and Grevenbroich (<a href="api/v1/cc0-opendata/index.json">api/v1/cc0-opendata</a>) under <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. Plaques added in v47 from OpenStreetMap (<a href="data/osm47-added-20261206.json">data/osm47-added-20261206.json</a>) are under the <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a> (© OpenStreetMap contributors), those from Wikidata (<a href="data/wd47-added-20261206.json">data/wd47-added-20261206.json</a>) under <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a> and those from Leipzig (<a href="data/leipzig-added-20261206.json">data/leipzig-added-20261206.json</a>; <a href="api/v1/dl-de-by-odbl/index.json">api/v1/dl-de-by-odbl</a>; Datenquelle: Stadt Leipzig, dl-de/by-2-0, data modified) under <a href="https://www.govdata.de/dl-de/by-2-0">dl-de/by-2-0</a> <strong>and</strong> <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a> (position geocoded with Nominatim, © OpenStreetMap contributors). Those added from Wikipedia’s Stolpersteine lists (<a href="data/wp47-added-20261206.json">data/wp47-added-20261206.json</a>, <a href="api/v1/cc-by-sa/index.json">api/v1/cc-by-sa</a>; Wikipedia contributors, each plaque links its article and the revision used) are under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>; those from the same lists without coordinates of their own (<a href="data/wpgeo47-added-20261206.json">data/wpgeo47-added-20261206.json</a>, <a href="api/v1/cc-by-sa-odbl/index.json">api/v1/cc-by-sa-odbl</a>) carry a position geocoded from the address with Nominatim and are under <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> (Wikipedia contributors) <strong>and</strong> <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL 1.0</a> (© OpenStreetMap contributors). Memorial lamps for Italian victims of the Shoah (<a href="data/cdec/index.json">data/cdec/index.json</a>): <a href="https://digital-library.cdec.it/" target="_blank" rel="noopener noreferrer">Fondazione CDEC — I nomi della Shoah Italiana</a> (<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">CC BY 4.0</a>). Memorial lamps for victims of the Shoah and Nazi persecution in the Netherlands (<a href="data/wo2/index.json">data/wo2/index.json</a>): <a href="https://data.oorlogsbronnen.nl/datasets" target="_blank" rel="noopener noreferrer">WO2 Personen Oorlogsbronnen (Stichting WO2Net)</a> (<a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener noreferrer">CC BY-SA 4.0</a>) and WO2 Thesaurus (<a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener noreferrer">CC0 1.0</a>). Photos: Wikimedia Commons, each under its own licence. Details in <a href="LICENCIAS.md">LICENCIAS.md</a>.</p>`
  }
};
/* ---- additions for the 3D view ---- */
const EXTRA = {
  es:{ remember:'Recordar a todos', baseNight:'Noche', baseDay:'Día', baseHoy:'Hoy', baseSat:'2016', sourcesBtn:'Fuentes', pause:'Pausar', resume:'Continuar', exit:'Salir',
       replay:'Introducción', project:'Sobre el proyecto', dlGeo:'Descargar GeoJSON', dlKml:'Descargar KML',
       classic:'Mapa clásico 2D', dataapi:'Datos abiertos y API', legalPrivacy:'Privacidad', legalCorrections:'Correcciones', legalLinksHtml:'<a href="impressum.html">Impressum</a> · <a href="datenschutz.html">Privacidad</a> · <a href="correcciones.html">Correcciones</a>', searchPh:'Nombre, apellido o dirección (calle y ciudad)…',
       vigilCount:n=>`${n} nombres`, vigilText:'Cada columna dorada recuerda a una persona, frente a la casa donde vivió. En silencio, recordamos sus nombres.',
       vigilPlace:(p,n)=>`${p} · ${n} placas`,
       nogl:'Este dispositivo no puede mostrar el mapa 3D. <a href="2d/">Abrir el mapa clásico 2D</a>.',
       aggHint:'Acerque el mapa para ver cada placa',
       story:'Su historia', archives:'Archivos', perInscription:'según la inscripción',
       otherSource:(v,src)=>'otra fuente: '+v+' ('+src+')', noPhoto:'Sin foto todavía',
       photoCredit:(a,l)=>a?(l?('Foto: '+a+' · '+l):('Foto: '+a)):(l?('Foto: '+l):'Wikimedia Commons'),
       photoNotStone:'Aviso: puede que esta foto no muestre la placa (quizá es un retrato o la casa).',
       noStory:'Todavía no tenemos su historia.', helpUs:'¿La conoce? Ayúdenos',
       anonNote:'Esta placa está anonimizada. No añadimos nada que no esté escrito en la piedra.',
       wpCite:'Texto de Wikipedia, sin cambios.', wpAuthors:'Autores de Wikipedia', wpRev:'revisión',
       berlinBio:'Biografía oficial, Stolpersteine Berlin', hamburgBio:'Biografía oficial, Stolpersteine Hamburg', bremenBio:'Biografía oficial, Stolpersteine Bremen',
       describedAt:'Enlace citado en Wikidata', contribNote:'El formulario para aportar o corregir una historia todavía no está abierto. Esta página no se ha publicado.',
       attribution3d:'Datos: © <a href="https://www.openstreetmap.org/copyright">colaboradores de OpenStreetMap</a> (ODbL), <a href="https://www.wikidata.org">Wikidata</a> (CC0), Koordinierungsstelle Stolpersteine Berlin (CC BY) y conjuntos municipales abiertos (dl-de/zero-2-0, dl-de/by-2-0, CC BY 4.0, CC0). Mapa base: <a href="https://openfreemap.org">OpenFreeMap</a> © OpenMapTiles.' },
  de:{ remember:'Aller gedenken', baseNight:'Nacht', baseDay:'Tag', baseHoy:'Heute', baseSat:'2016', sourcesBtn:'Quellen', pause:'Anhalten', resume:'Fortsetzen', exit:'Beenden',
       replay:'Einführung', project:'Über das Projekt', dlGeo:'GeoJSON herunterladen', dlKml:'KML herunterladen',
       classic:'Klassische 2D-Karte', dataapi:'Offene Daten und API', legalPrivacy:'Datenschutz', legalCorrections:'Korrekturen', legalLinksHtml:'<a href="impressum.html">Impressum</a> · <a href="datenschutz.html">Datenschutz</a> · <a href="correcciones.html">Korrekturen</a>', searchPh:'Vorname, Nachname oder Adresse (Straße und Ort)…',
       vigilCount:n=>`${n} Namen`, vigilText:'Jede goldene Säule erinnert an einen Menschen, vor dem Haus, in dem er lebte. In Stille gedenken wir ihrer Namen.',
       vigilPlace:(p,n)=>`${p} · ${n} Steine`,
       nogl:'Dieses Gerät kann die 3D-Karte nicht anzeigen. <a href="2d/">Klassische 2D-Karte öffnen</a>.',
       aggHint:'Hineinzoomen, um jeden Stein zu sehen',
       story:'Die Geschichte', archives:'Archive', perInscription:'laut Inschrift',
       otherSource:(v,src)=>'andere Quelle: '+v+' ('+src+')', noPhoto:'Noch kein Foto',
       photoCredit:(a,l)=>a?(l?('Foto: '+a+' · '+l):('Foto: '+a)):(l?('Foto: '+l):'Wikimedia Commons'),
       photoNotStone:'Hinweis: Dieses Foto zeigt möglicherweise nicht den Stein (vielleicht ein Porträt oder das Haus).',
       noStory:'Wir haben die Geschichte noch nicht.', helpUs:'Kennen Sie sie? Helfen Sie uns',
       anonNote:'Dieser Stein ist anonymisiert. Wir fügen nichts hinzu, was nicht auf dem Stein steht.',
       wpCite:'Wikipedia-Text, unverändert.', wpAuthors:'Wikipedia-Autorinnen und Autoren', wpRev:'Version',
       berlinBio:'Offizielle Biografie, Stolpersteine Berlin', hamburgBio:'Offizielle Biografie, Stolpersteine Hamburg', bremenBio:'Offizielle Biografie, Stolpersteine Bremen',
       describedAt:'Bei Wikidata genannter Link', contribNote:'Das Formular für Ergänzungen und Korrekturen ist noch nicht geöffnet. Diese Seite ist nicht veröffentlicht.',
       attribution3d:'Daten: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap-Mitwirkende</a> (ODbL), <a href="https://www.wikidata.org">Wikidata</a> (CC0), Koordinierungsstelle Stolpersteine Berlin (CC BY) und offene kommunale Datensätze (dl-de/zero-2-0, dl-de/by-2-0, CC BY 4.0, CC0). Karte: <a href="https://openfreemap.org">OpenFreeMap</a> © OpenMapTiles.' },
  en:{ remember:'Remember them all', baseNight:'Night', baseDay:'Day', baseHoy:'Today', baseSat:'2016', sourcesBtn:'Sources', pause:'Pause', resume:'Resume', exit:'Exit',
       replay:'Introduction', project:'About the project', dlGeo:'Download GeoJSON', dlKml:'Download KML',
       classic:'Classic 2D map', dataapi:'Open data and API', legalPrivacy:'Privacy', legalCorrections:'Corrections', legalLinksHtml:'<a href="impressum.html">Impressum</a> · <a href="datenschutz.html">Privacy</a> · <a href="correcciones.html">Corrections</a>', searchPh:'First name, surname or address (street and city)…',
       vigilCount:n=>`${n} names`, vigilText:'Each golden column remembers one person, in front of the home where they lived. In silence, we remember their names.',
       vigilPlace:(p,n)=>`${p} · ${n} stones`,
       nogl:'This device cannot display the 3D map. <a href="2d/">Open the classic 2D map</a>.',
       aggHint:'Zoom in to see each stone',
       story:'Their story', archives:'Archives', perInscription:'as on the inscription',
       otherSource:(v,src)=>'other source: '+v+' ('+src+')', noPhoto:'No photo yet',
       photoCredit:(a,l)=>a?(l?('Photo: '+a+' · '+l):('Photo: '+a)):(l?('Photo: '+l):'Wikimedia Commons'),
       photoNotStone:'Note: this photo may not show the stone (it may be a portrait or the house).',
       noStory:'We do not yet have their story.', helpUs:'Do you know it? Help us',
       anonNote:'This plaque is anonymised. We add nothing that is not written on the stone.',
       wpCite:'Wikipedia text, unchanged.', wpAuthors:'Wikipedia authors', wpRev:'revision',
       berlinBio:'Official biography, Stolpersteine Berlin', hamburgBio:'Official biography, Stolpersteine Hamburg', bremenBio:'Official biography, Stolpersteine Bremen',
       describedAt:'Link recorded in Wikidata', contribNote:'The form for contributions and corrections is not open yet. This site has not been published.',
       attribution3d:'Data: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a> (ODbL), <a href="https://www.wikidata.org">Wikidata</a> (CC0), Koordinierungsstelle Stolpersteine Berlin (CC BY) and municipal open datasets (dl-de/zero-2-0, dl-de/by-2-0, CC BY 4.0, CC0). Base map: <a href="https://openfreemap.org">OpenFreeMap</a> © OpenMapTiles.' }
};
for (const l in EXTRA) Object.assign(I18N[l], EXTRA[l]);
Object.assign(I18N.es, {pitchTo3d:'3D: ver en ángulo', pitchTo2d:'2D: ver desde arriba', pitchFlatOnly:'La foto de 1945 se ve solo desde arriba', rotLeft:'Girar a la izquierda', rotNorth:'Mirar al norte', rotNorthDeg:d=>`Mirar al norte (${d}°)`, rotRight:'Girar a la derecha', sheetCollapsed:'Buscar · Países'});
Object.assign(I18N.de, {pitchTo3d:'3D: schräg ansehen', pitchTo2d:'2D: von oben ansehen', pitchFlatOnly:'Das Luftbild von 1945 gibt es nur von oben', rotLeft:'Nach links drehen', rotNorth:'Nach Norden ausrichten', rotNorthDeg:d=>`Nach Norden ausrichten (${d}°)`, rotRight:'Nach rechts drehen', sheetCollapsed:'Suche · Länder'});
Object.assign(I18N.en, {pitchTo3d:'3D: view at an angle', pitchTo2d:'2D: view from above', pitchFlatOnly:'The 1945 photo can only be viewed from above', rotLeft:'Rotate left', rotNorth:'Face north', rotNorthDeg:d=>`Face north (${d}°)`, rotRight:'Rotate right', sheetCollapsed:'Search · Countries'});
// Privacy note in «Acerca de»: honest in both states of the visit counter (counter.js; own counter in contador/, on since v13).
Object.assign(I18N.es, {privacyHtml:on=>on
  ? '<p><strong>Privacidad.</strong> Sin cookies, sin publicidad y sin perfiles. Contamos las visitas con un contador propio (código abierto, en una cuenta personal de Cloudflare): solo se envía la sección visitada, nunca el nombre buscado ni la ficha abierta. Como cualquier servidor, Cloudflare recibe la dirección IP y el navegador para entregar la petición; nuestro contador no los lee ni los guarda, no tiene registros activados y solo guarda el número de visitas por día. Si su navegador pide «no rastrear», su visita no se cuenta.</p>'
  : '<p><strong>Privacidad.</strong> Sin cookies, sin publicidad, sin rastreadores y sin contador de visitas.</p>'});
Object.assign(I18N.de, {privacyHtml:on=>on
  ? '<p><strong>Datenschutz.</strong> Keine Cookies, keine Werbung, keine Profile. Besuche zählen wir mit einem eigenen Zähler (offener Code, in einem persönlichen Cloudflare-Konto): Übermittelt wird nur der besuchte Bereich, nie der gesuchte Name oder die geöffnete Karte. Wie jeder Server erhält Cloudflare IP-Adresse und Browser, um die Anfrage zuzustellen; unser Zähler liest und speichert sie nicht, hat keine Protokolle eingeschaltet und speichert nur die Zahl der Besuche pro Tag. Wenn Ihr Browser „Do Not Track“ sendet, wird Ihr Besuch nicht gezählt.</p>'
  : '<p><strong>Datenschutz.</strong> Keine Cookies, keine Werbung, keine Tracker und kein Besucherzähler.</p>'});
Object.assign(I18N.en, {privacyHtml:on=>on
  ? '<p><strong>Privacy.</strong> No cookies, no ads, no profiles. We count visits with our own counter (open code, in a personal Cloudflare account): only the section visited is sent, never the name searched or the record opened. Like any server, Cloudflare receives the IP address and browser in order to deliver the request; our counter does not read or store them, has logging switched off and stores only the number of visits per day. If your browser sends “Do Not Track”, your visit is not counted.</p>'
  : '<p><strong>Privacy.</strong> No cookies, no ads, no trackers and no visit counter.</p>'});
// Source links (audits A/B/C, 17-11-2026): accurate wording, neutral scope note, no claim about OSM/Wikidata.
Object.assign(I18N.es, {
  researchNote:'Enlaces a archivos e iniciativas externos. La Lista Kauffmann no copia sus datos: solo enlaza. Al abrir un enlace de búsqueda, el nombre se envía a ese sitio.',
  scopeNote:'Yad Vashem y el Gedenkbuch registran a las víctimas judías de la persecución nazi; las personas perseguidas por otros motivos pueden no figurar allí.',
  berlinBio:'Biografía de la iniciativa Stolpersteine in Berlin', hamburgBio:'Biografía de la iniciativa Stolpersteine Hamburg', bremenBio:'Biografía de la iniciativa Stolpersteine Bremen'});
Object.assign(I18N.de, {
  researchNote:'Links zu externen Archiven und Initiativen. Die Kauffmann-Liste kopiert deren Daten nicht, sie verlinkt nur. Beim Öffnen eines Such-Links wird der Name an diese Website übermittelt.',
  scopeNote:'Yad Vashem und das Gedenkbuch verzeichnen die jüdischen Opfer der NS-Verfolgung; aus anderen Gründen verfolgte Menschen sind dort möglicherweise nicht erfasst.',
  yv:'Yad Vashem — Central Database of Shoah Victims’ Names',
  yvSearchName:n=>`„${n}“ bei Yad Vashem suchen (Central Database of Shoah Victims’ Names)`,
  berlinBio:'Biografie bei Stolpersteine in Berlin', hamburgBio:'Biografie bei Stolpersteine Hamburg', bremenBio:'Biografie bei Stolpersteine Bremen'});
Object.assign(I18N.en, {
  researchNote:'Links to external archives and initiatives. The Kauffmann List does not copy their data; it only links to them. When you open a search link, the name is sent to that site.',
  scopeNote:'Yad Vashem and the Gedenkbuch record the Jewish victims of Nazi persecution; people persecuted for other reasons may not be listed there.',
  berlinBio:'Biography by the Stolpersteine in Berlin initiative', hamburgBio:'Biography by the Stolpersteine Hamburg initiative', bremenBio:'Biography by the Stolpersteine Bremen initiative'});

// v47 (local, sin publicar): textos de «Este día», rutas a pie y retrato de la persona
Object.assign(I18N.es, {
  x47Dia:'Este día', x47Rutas:'Rutas a pie', x47Back:'← Volver',
  x47DiaTitle:(d)=>`Este día: ${d}`, x47DiaSub:(n)=>`${n} ${n===1?'persona de la lista nació':'personas de la lista nacieron'} un día como hoy. Solo se muestran las fechas exactas de nacimiento.`,
  x47DiaNone:'Ninguna fecha exacta de nacimiento para este día en los datos.', x47Ago:(y)=>y===1?'cumpliría 1 año':`cumpliría ${y} años`, x47Born:(d)=>`nació el ${d}`, x47DiaMore:(n)=>`Ver ${n} más`,
  x47RutasTitle:'Rutas a pie · Hamburgo', x47RutasSub:'Paseos de placa en placa. Distancia aproximada a pie (línea recta entre placas × 1,3) y tiempo a 4,5 km/h, sin contar las paradas.',
  x47Stops:(n)=>`${n} paradas`, x47People:(n)=>`${n} ${n===1?'persona':'personas'}`, x47Min:(m)=>`~${m} min`, x47Km:(m)=>m>=1000?`${(m/1000).toFixed(1).replace('.',',')} km`:`${m} m`,
  x47RouteStart:'Abrir en Google Maps (a pie)', x47RouteFrom:(a)=>`Empieza en ${a}`, x47More:(n)=>`y ${n} más`, x47BackRoute:'← Volver a la ruta', x47BackRoutes:'← Todas las rutas',
  x47Portrait:(a,l)=>`Retrato: ${a||'autor desconocido'} · ${l} · Wikimedia Commons (vía Wikidata)`, x47PortraitAlt:(n)=>`Retrato de ${n}`, x47PD:'dominio público'});
Object.assign(I18N.de, {
  x47Dia:'An diesem Tag', x47Rutas:'Rundgänge', x47Back:'← Zurück',
  x47DiaTitle:(d)=>`An diesem Tag: ${d}`, x47DiaSub:(n)=>`${n} ${n===1?'Person der Liste wurde':'Personen der Liste wurden'} an einem Tag wie heute geboren. Nur genaue Geburtsdaten werden gezeigt.`,
  x47DiaNone:'Für diesen Tag gibt es in den Daten kein genaues Geburtsdatum.', x47Ago:(y)=>y===1?'würde 1 Jahr alt werden':`würde ${y} Jahre alt werden`, x47Born:(d)=>`geboren am ${d}`, x47DiaMore:(n)=>`${n} weitere zeigen`,
  x47RutasTitle:'Rundgänge · Hamburg', x47RutasSub:'Zu Fuß von Stein zu Stein. Ungefähre Wegstrecke (Luftlinie zwischen den Steinen × 1,3) und Gehzeit bei 4,5 km/h, ohne Halte.',
  x47Stops:(n)=>`${n} Stationen`, x47People:(n)=>`${n} ${n===1?'Person':'Personen'}`, x47Min:(m)=>`~${m} Min.`, x47Km:(m)=>m>=1000?`${(m/1000).toFixed(1).replace('.',',')} km`:`${m} m`,
  x47RouteStart:'In Google Maps öffnen (zu Fuß)', x47RouteFrom:(a)=>`Start: ${a}`, x47More:(n)=>`und ${n} weitere`, x47BackRoute:'← Zurück zum Rundgang', x47BackRoutes:'← Alle Rundgänge',
  x47Portrait:(a,l)=>`Porträt: ${a||'unbekannt'} · ${l} · Wikimedia Commons (über Wikidata)`, x47PortraitAlt:(n)=>`Porträt von ${n}`, x47PD:'gemeinfrei'});
Object.assign(I18N.en, {
  x47Dia:'On this day', x47Rutas:'Walking routes', x47Back:'← Back',
  x47DiaTitle:(d)=>`On this day: ${d}`, x47DiaSub:(n)=>`${n} ${n===1?'person on the list was born':'people on the list were born'} on a day like today. Only exact birth dates are shown.`,
  x47DiaNone:'No exact birth date for this day in the data.', x47Ago:(y)=>y===1?'would be 1 year old':`would be ${y} years old`, x47Born:(d)=>`born on ${d}`, x47DiaMore:(n)=>`Show ${n} more`,
  x47RutasTitle:'Walking routes · Hamburg', x47RutasSub:'Walks from stone to stone. Approximate walking distance (straight line between stones × 1.3) and time at 4.5 km/h, not counting stops.',
  x47Stops:(n)=>`${n} stops`, x47People:(n)=>`${n} ${n===1?'person':'people'}`, x47Min:(m)=>`~${m} min`, x47Km:(m)=>m>=1000?`${(m/1000).toFixed(1)} km`:`${m} m`,
  x47RouteStart:'Open in Google Maps (walking)', x47RouteFrom:(a)=>`Starts at ${a}`, x47More:(n)=>`and ${n} more`, x47BackRoute:'← Back to the route', x47BackRoutes:'← All routes',
  x47Portrait:(a,l)=>`Portrait: ${a||'unknown author'} · ${l} · Wikimedia Commons (via Wikidata)`, x47PortraitAlt:(n)=>`Portrait of ${n}`, x47PD:'public domain'});

let lang = (new URLSearchParams(location.search).get('lang') || localStorage.getItem('lang') || (navigator.language||'es').slice(0,2));
if (!I18N[lang]) lang = 'es';
const T = k => I18N[lang][k];
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmtNum = n => n.toLocaleString(lang === 'en' ? 'en' : lang === 'de' ? 'de' : 'es');
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

function applyI18n(){
  document.documentElement.lang = lang;
  document.querySelectorAll('[data-i18n]').forEach(el => { const v=T(el.dataset.i18n); if (typeof v==='string') el.textContent=v; });
  document.querySelectorAll('[data-i18n-ph]').forEach(el => el.placeholder = T(el.dataset.i18nPh));
  document.querySelectorAll('[data-i18n-html]').forEach(el => el.innerHTML = T(el.dataset.i18nHtml));
  document.querySelectorAll('[data-i18n-aria]').forEach(el => { const v=T(el.dataset.i18nAria); if (typeof v==='string' && v) { el.setAttribute('aria-label', v); if (el.tagName === 'BUTTON') el.title = v; } });
  document.querySelectorAll('.lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === lang));
  document.title = T('title');
  if (typeof updatePitchBtn === 'function') updatePitchBtn();
  if (window.KLCols && KLCols.relabel) KLCols.relabel();
}

/* ---------- search (same rules as the 2D map) ---------- */
const COUNTRY_WORDS = {NL:'paises bajos niederlande netherlands holanda holland nederland', FR:'francia frankreich france', AT:'austria osterreich oesterreich', NO:'noruega norwegen norway norge', CZ:'chequia tschechien czechia republica checa czech republic cesko', IT:'italia italien italy', ES:'espana spanien spain', BE:'belgica belgien belgium belgique belgie', LU:'luxemburgo luxemburg luxembourg letzebuerg', HU:'hungria ungarn hungary magyarorszag', LT:'lituania litauen lithuania lietuva', CH:'suiza schweiz switzerland suisse svizzera', PL:'polonia polen poland polska', SK:'eslovaquia slowakei slovakia slovensko', JE:'jersey', HR:'croacia kroatien croatia hrvatska', DK:'dinamarca danemark denmark danmark', GG:'guernsey', FI:'finlandia finnland finland suomi', AD:'andorra', IE:'irlanda irland ireland', SE:'suecia schweden sweden', LV:'letonia lettland latvia latvija', RO:'rumania rumanien romania', GB:'reino unido vereinigtes konigreich united kingdom uk gran bretana great britain england escocia scotland', LI:'liechtenstein'};
function norm(s){
  return String(s||'').toLowerCase().replace(/ß/g,'ss').replace(/ä/g,'a').replace(/ö/g,'o').replace(/ü/g,'u')
    .normalize('NFD').replace(/[\u0300-\u036f]/g,'')
    .replace(/ae/g,'a').replace(/oe/g,'o').replace(/ue/g,'u')
    .replace(/str\b/g,'strasse')                       // "Ritterstr" = "Ritterstraße"
    .replace(/[^a-z0-9]+/g,' ').trim();
}
function lev(a,b,max){
  if (Math.abs(a.length-b.length)>max) return max+1;
  let prev=Array.from({length:b.length+1},(_,i)=>i);
  for (let i=1;i<=a.length;i++){
    const cur=[i]; let best=i;
    for (let j=1;j<=b.length;j++){ cur[j]=Math.min(prev[j]+1,cur[j-1]+1,prev[j-1]+(a[i-1]===b[j-1]?0:1)); if (cur[j]<best) best=cur[j]; }
    if (best>max) return max+1; prev=cur;
  }
  return prev[b.length];
}

/* ---------- state ---------- */
var map; let DATA=[], META={}, byId=new Map(), VISIBLE=[], selected=null, base='night', AGG=[], STONES_FC=null, POINTS_FC=null, LIGHTS_FC=null, CITY_STATS=[], DATE_CONFLICTS={}, ADDED_PHOTOS={}, PHOTO_CREDITS=null;
const cityOf = s => s.c || s.cd || '';
const countryLabel = s => { const cc=(s.cc||'DE').toUpperCase(); const names=T('countryName')||{}; return names[cc] || cc; };

/* ---------- geometry ---------- */
const M_LAT = 111320;
function square(lo, la, halfM, ang){
  const mLa = 1/M_LAT, mLo = 1/(M_LAT*Math.cos(la*Math.PI/180));
  const cA = Math.cos(ang||0), sA = Math.sin(ang||0);
  const pts = [[-halfM,-halfM],[halfM,-halfM],[halfM,halfM],[-halfM,halfM],[-halfM,-halfM]];
  return [pts.map(([x,y]) => [lo + (x*cA - y*sA)*mLo, la + (x*sA + y*cA)*mLa])];
}
// Píxeles CSS del contenedor del mapa (el mismo espacio que map.project y el overlay #kl-plaque-fb).
// coordinatePoint(..., z en metros) usa la matriz 3D de MapLibre (ya escala z con pixelPerMeter).
function projectPlaque(lng, lat, elev){
  const g = map.project([lng, lat]);
  const h = +elev || 0;
  try {
    const t = map.transform, mc = maplibregl.MercatorCoordinate.fromLngLat([lng, lat]);
    if (t && typeof t.coordinatePoint === 'function'){
      const z0 = t.coordinatePoint(mc, 0), z1 = t.coordinatePoint(mc, h);
      if (z0 && z1 && isFinite(z1.x) && isFinite(z1.y)){
        if (Math.abs(z0.x - g.x) < 2 && Math.abs(z0.y - g.y) < 2) return z1;
        const pr = (typeof map.getPixelRatio === 'function' ? map.getPixelRatio() : 0) || window.devicePixelRatio || 1;
        if (Math.abs(z0.x / pr - g.x) < 2 && Math.abs(z0.y / pr - g.y) < 2) return {x: z1.x / pr, y: z1.y / pr};
        return {x: g.x + (z1.x - z0.x), y: g.y + (z1.y - z0.y)};
      }
    }
  } catch (e) {}
  const mpp = 156543.03392 * Math.cos(lat * Math.PI / 180) / Math.pow(2, map.getZoom());
  return {x: g.x, y: g.y - (h / mpp) * Math.sin(map.getPitch() * Math.PI / 180)};
}
// Individual columns: stones of the same house are laid out as a neat grid around the true point
// (same size everywhere: 1.20 m wide, 16 m tall). The detail panel and directions still use the recorded coordinates.
const COL_HALF = 0.60, COL_STEP = 1.85, COL_H = 16, COL_GAP_MIN = 1.55;
const SEL_LIFT = 1;   // v40: la columna elegida sube 1 m (el marco anterior solo sobresalía 0,50 m sobre los 16 m)
const DE_COLLATOR = typeof Intl !== 'undefined' ? new Intl.Collator('de') : null;
const _foldAddr = t => (t||'').toLowerCase().replace(/ß/g,'ss').replace(/ä/g,'ae').replace(/ö/g,'oe').replace(/ü/g,'ue');
function addrKey(s){
  if (s._ak !== undefined) return s._ak;
  let a = _foldAddr(s.a)
    .replace(/\b\d{5}\b/g,'')
    .replace(/\b(deutschland|germany)\b/g,'')
    .replace(/[.,;/]/g,' ')
    .replace(/\bstr(?:asse)?\./g,'strasse ')
    .replace(/([a-z])str\b/g,'$1strasse')
    .replace(/\bstr\b/g,'strasse')
    .replace(/\s+/g,' ').trim();
  // Keep street + house number; drop trailing place names so "… 14, Berlin-Tempelhof" matches "… 14".
  const m = a.match(/^(.*?)(\d+\s*[a-z]?)(?:\s+|$)/);
  if (m) a = (m[1]+m[2]).replace(/\s+/g,' ').trim();
  return (s._ak = a);
}
function streetKey(s){ return addrKey(s).replace(/\d+\s*[a-z]?$/i,'').trim(); }
function distM(la1,lo1,la2,lo2){
  const mid = (la1+la2)/2 * Math.PI/180;
  return Math.hypot((la1-la2)*M_LAT, (lo1-lo2)*M_LAT*Math.cos(mid));
}
function clusterByDist(list, maxD){
  const n = list.length;
  if (!n) return [];
  if (n === 1) return [list.slice()];
  const parent = list.map((_,i)=>i);
  const find = i => parent[i]===i ? i : (parent[i]=find(parent[i]));
  if (n <= 40){
    for (let i=0;i<n;i++) for (let j=i+1;j<n;j++)
      if (distM(list[i].la,list[i].lo,list[j].la,list[j].lo) <= maxD){
        const a=find(i), b=find(j); if (a!==b) parent[a]=b;
      }
  } else {
    const cell = Math.max(maxD / M_LAT * 3.5, 0.0001);
    const grid = new Map();
    for (let i=0;i<n;i++){
      const k = Math.floor(list[i].la / cell) + ':' + Math.floor(list[i].lo / cell);
      let arr = grid.get(k); if (!arr){ arr = []; grid.set(k, arr); }
      arr.push(i);
    }
    for (let i=0;i<n;i++){
      const a0 = Math.floor(list[i].la / cell), b0 = Math.floor(list[i].lo / cell);
      for (let di=-1;di<=1;di++) for (let dj=-1;dj<=1;dj++){
        const arr = grid.get((a0+di) + ':' + (b0+dj));
        if (!arr) continue;
        for (const j of arr) if (j > i && distM(list[i].la,list[i].lo,list[j].la,list[j].lo) <= maxD){
          const a=find(i), b=find(j); if (a!==b) parent[a]=b;
        }
      }
    }
  }
  const m = new Map();
  list.forEach((s,i)=> (m.get(find(i)) || m.set(find(i),[]).get(find(i))).push(s));
  return [...m.values()];
}
// Name/date comparison for the display-only merge lives in dedupe.js (KLDedupe), tested in tests/dedupe-test.mjs.
const samePerson = (a,b) => KLDedupe.samePerson(a,b);
function richness(s){
  let n=0;
  if (s.i) n+=3; if (s.img) n+=2; if (s.b) n+=2; if (s.d) n+=1;
  if (s.wd) n+=2; if (s.src && String(s.src).includes('osm')) n+=1;
  if (s.w && s.w.length) n+=1; if (s.wp) n+=1; if (s.p) n+=1;
  return n;
}
function fillFrom(pri, o){
  if (!pri.b && o.b) pri.b = o.b;
  if (!pri.d && o.d) pri.d = o.d;
  if (!pri.i && o.i) pri.i = o.i;
  if (!pri.img && o.img) pri.img = o.img;
  if (!pri.wd && o.wd) pri.wd = o.wd;
  if (!pri.p && o.p) pri.p = o.p;
  if (!pri.a && o.a){ pri.a = o.a; delete pri._ak; }
  if (!pri.c && o.c) pri.c = o.c;
  if (!pri.laid && o.laid) pri.laid = o.laid;
  if (!pri.wp && o.wp) pri.wp = o.wp;
  if ((!pri.w || !pri.w.length) && o.w && o.w.length) pri.w = o.w;
  if ((o.n||'').length > (pri._n||pri.n||'').length) pri._n = o.n;
}
function principalAngle(pts){
  if (pts.length<2) return null;
  const la0=pts.reduce((t,p)=>t+p.la,0)/pts.length, lo0=pts.reduce((t,p)=>t+p.lo,0)/pts.length;
  const cos=Math.cos(la0*Math.PI/180);
  const xy=pts.map(p=>({x:(p.lo-lo0)*M_LAT*cos, y:(p.la-la0)*M_LAT}));
  let xx=0, yy=0, xyC=0;
  for (const p of xy){ xx+=p.x*p.x; yy+=p.y*p.y; xyC+=p.x*p.y; }
  const n=xy.length, tr=xx+yy, disc=Math.sqrt(Math.max(0,(xx-yy)*(xx-yy)/4 + xyC*xyC));
  const ev1=tr/2+disc, ev2=tr/2-disc;
  const lenMaj=Math.sqrt(Math.max(0,ev1)/n)*2, lenMin=Math.sqrt(Math.max(0,ev2)/n)*2;
  if (lenMaj<4 || lenMaj<2.2*Math.max(lenMin,0.8)) return null;
  let ang=0.5*Math.atan2(2*xyC, xx-yy);
  if (ang<0) ang+=Math.PI;
  return ang;
}

const ADDED_SRCS = new Set([
  'berlin', 'koeln', 'moenchengladbach', 'denhaag', 'krefeld', 'monza', 'viersen',
  'memmingen', 'moers', 'grevenbroich', 'firenze', 'xanten', 'dresden', 'erkrath', 'dormagen',
  'osm47', 'wd47', 'leipzig47', 'wp47', 'wpgeo47', 'essen', 'duisburg', 'madrid', 'muenchen', 'wien_sde', 'leipzig_ab', 'kiel', 'wesel', 'hamburg', 'penzberg'
]);
const ADDED_ID_RE = /^(ber-|koeln-|mg-|dh-|kr-|mz-|vie-|mm-|mo-|gv-|fi-|xa-|dr-|erk-|dor-|es-|du-|md-|mu-|sde-|abl-|ki-|we-|hh-|pb-)/;
const ADDED_SOURCE_META = {
  berlin: { label: 'Liste der Stolpersteine Berlin (Open Data, CC BY)', url: 'https://daten.berlin.de/datensaetze/liste-der-stolpersteine-berlin', lbLabel: 'berlinBio' },
  koeln: { label: 'Stolpersteine Köln (Open.NRW, dl-de/zero-2-0)', url: 'https://open.nrw/dataset/stolpersteine-koln-k', lbName: 'NS-Dokumentationszentrum der Stadt Köln' },
  moenchengladbach: { label: 'Stolpersteine Mönchengladbach (Open.NRW, dl-de/zero-2-0)', url: 'https://ckan.open.nrw.de/dataset/59e9bcd1-8096-42da-83ff-10d84f867093' },
  denhaag: { label: 'Stolpersteine Den Haag (CC BY 4.0)', url: 'https://data.overheid.nl/dataset/stolpersteine' },
  krefeld: { label: 'Stolpersteine Krefeld (Offene Geodaten, dl-de/zero-2-0)', url: 'https://www.krefeld.de/de/vermessung/digitale-geodaten/', lbName: 'Stadt Krefeld' },
  monza: { label: "Pietre d'inciampo Monza e Brianza (Provincia di Monza e della Brianza, CC0 1.0)", url: 'https://www.dati.lombardia.it/d/42ik-bq75', lbName: 'Provincia di Monza e della Brianza' },
  viersen: { label: 'Stolpersteine Viersen (GDI-DE, dl-de/zero-2-0)', url: 'https://registry.gdi-de.org/id/de.nw/e90f5c3f-ab6b-4c12-a392-b06d617bed83' },
  memmingen: { label: 'Geodaten Stadt Memmingen', url: 'https://open.bydata.de/api/hub/repo/datasets/stolpersteine_01' },
  moers: { label: 'Stolpersteine Moers (GDI-DE, dl-de/zero-2-0)', url: 'https://registry.gdi-de.org/id/de.nw/eaf69e88-5199-46d4-ae77-574fa5c9a0d4' },
  grevenbroich: { label: 'Stolpersteine Grevenbroich (Rhein-Kreis Neuss, CC0 1.0)', url: 'https://opendata.rhein-kreis-neuss.de/explore/dataset/grevenbroich-stolpersteine-gv-18012023/' },
  firenze: { label: "Pietre d'Inciampo Firenze (Comune di Firenze, CC BY 4.0)", url: 'https://dati.toscana.it/dataset/pietre-d-inciampo' },
  xanten: { label: 'Stolpersteine Xanten (GovData, dl-de/zero-2-0)', url: 'https://www.govdata.de/suche/daten/stolpersteine-xanten138aa' },
  dresden: { label: 'Datenquelle: Landeshauptstadt Dresden, dl-de/by-2-0, opendata.dresden.de', url: 'https://opendata.dresden.de/', lbName: 'Stolpersteine Dresden' },
  erkrath: { label: 'Stolpersteine Erkrath (GDI-DE, dl-de/zero-2-0)', url: 'https://registry.gdi-de.org/id/de.nw/6e74ad36-9ad0-488a-a5e1-95352a55b974' },
  dormagen: { label: 'Stolpersteine Dormagen (Rhein-Kreis Neuss, dl-de/zero-2-0)', url: 'https://opendata.rhein-kreis-neuss.de/explore/dataset/dormagen-stolpersteine/' },
  osm47: { label: '© OpenStreetMap contributors (ODbL 1.0)', url: 'https://www.openstreetmap.org/copyright' },
  wd47: { label: 'Wikidata (CC0 1.0)', url: 'https://www.wikidata.org/wiki/Wikidata:Licensing' },
  leipzig47: { label: 'Datenquelle: Stadt Leipzig, Stolpersteine (dl-de/by-2-0) + posición geocodificada con Nominatim, © OpenStreetMap contributors (ODbL 1.0)', url: 'https://opendata.leipzig.de/' },
  wp47: { label: 'Wikipedia, «Liste der Stolpersteine» (CC BY-SA 4.0)', url: 'https://creativecommons.org/licenses/by-sa/4.0/', lbName: 'Wikipedia: versión usada del artículo / verwendete Version / revision used' },
  wpgeo47: { label: 'Wikipedia, «Liste der Stolpersteine» (CC BY-SA 4.0) + posición geocodificada con Nominatim, © OpenStreetMap contributors (ODbL 1.0)', url: 'https://www.openstreetmap.org/copyright', lbName: 'Wikipedia: versión usada del artículo / verwendete Version / revision used' },
  essen: { label: 'Datenquelle: Stadt Essen, Stolpersteine (dl-de/by-2-0, opendata.essen.de)', url: 'https://opendata.essen.de/dataset/stolpersteine', lbName: 'Stadt Essen / Alte Synagoge' },
  duisburg: { label: 'Stadt Duisburg, Stolpersteine (Geoportal Duisburg, CC BY 3.0 DE)', url: 'https://geoportal.duisburg.de/' },
  madrid: { label: 'Ayuntamiento de Madrid, Placas Stolpersteine (datos.madrid.es, CC BY 4.0)', url: 'https://datos.madrid.es/dataset/300453-0-placas-stolpersteine' },
  muenchen: { label: 'Initiative Stolpersteine für München e.V. (con permiso)', url: 'https://www.stolpersteine-muenchen.de/muenchen/alle-stolpersteine/', lbName: 'Initiative Stolpersteine für München e.V.' },
  wien_sde: { label: 'Steine der Erinnerung, Wien (con permiso)', url: 'https://steinedererinnerung.net/karte/', lbName: 'Verein Steine der Erinnerung' },
  leipzig_ab: { label: 'AG Stolpersteine Leipzig, Archiv Bürgerbewegung Leipzig e.V. (con permiso)', url: 'https://www.stolpersteine-leipzig.de/', lbName: 'Archiv Bürgerbewegung Leipzig e.V.' },
  kiel: { label: 'Landeshauptstadt Kiel, Stadtarchiv Kiel, Stolpersteine in Kiel (CC BY 4.0)', url: 'https://data.gov.de/suche/daten/stolpersteine-in-kiel', lbName: 'Stadtarchiv Kiel (kiel.de)' },
  wesel: { label: 'Stadt Wesel, Stolpersteine in Wesel (dl-de/zero-2-0)', url: 'https://geodatenkatalog-niederrhein.de/trefferanzeige?docuuid=7d96b38d-768a-4c15-a8d4-933c9f6113f3', lbName: 'Stadt Wesel, Stadtarchiv' },
  hamburg: { label: 'Stolpersteine in Hamburg (con permiso)', url: 'https://stolpersteine-hamburg.de/', lbName: 'Stolpersteine in Hamburg' },
  penzberg: { label: 'Stadt Penzberg, Stolpersteine der Stadt Penzberg (CC BY 4.0) + posición geocodificada con Nominatim, © OpenStreetMap contributors (ODbL 1.0)', url: 'https://www.govdata.de/suche/daten/stolpersteine-der-stadt-penzberg' }
};
function isAddedStone(s){
  return !!(s._added || ADDED_SRCS.has(s.src) || ADDED_ID_RE.test(String(s.id||'')));
}

function buildStones(){
  // v21: el layout de las 72.110 placas de v20 se calcula SOLO con ese conjunto, igual que en
  // b142fa48. Las placas municipales no entran en agrupación, ángulo, cuadrícula ni desplazamiento,
  // y se dibujan exactamente en el dla/dlo (o la/lo) del archivo.
  const baseAll = DATA.filter(s => !isAddedStone(s));
  const addedAll = DATA.filter(isAddedStone);
  for (const s of addedAll){
    delete s._aliasOf; delete s._also; delete s._ids; delete s._n;
  }

  const byAddr = new Map(), noAddr = [];
  for (const s of baseAll){
    const k = addrKey(s);
    if (!k) noAddr.push(s);
    else (byAddr.get(k) || byAddr.set(k,[]).get(k)).push(s);
  }
  let clusters = [];
  for (const [k, list] of byAddr) clusters.push(...clusterByDist(list, /\d/.test(k) ? 15 : 8));
  clusters.push(...clusterByDist(noAddr, 3.5));
  // Same recorded point, different wording of the address (or a shared wrong coordinate):
  // join them so the columns form one grid instead of sitting on top of each other.
  {
    const parent=clusters.map((_,i)=>i);
    const find=i=>parent[i]===i?i:(parent[i]=find(parent[i]));
    const cents=clusters.map(g=>({la:g.reduce((t,s)=>t+s.la,0)/g.length, lo:g.reduce((t,s)=>t+s.lo,0)/g.length}));
    const cell=0.00002, grid=new Map(); // ~2 m cells
    const key=(la,lo)=>Math.floor(la/cell)+':'+Math.floor(lo/cell);
    cents.forEach((c,i)=>{ const k=key(c.la,c.lo); (grid.get(k)||grid.set(k,[]).get(k)).push(i); });
    cents.forEach((c,i)=>{
      const a0=Math.floor(c.la/cell), b0=Math.floor(c.lo/cell);
      for (let di=-1;di<=1;di++) for (let dj=-1;dj<=1;dj++)
        for (const j of (grid.get((a0+di)+':'+(b0+dj))||[])){
          if (j<=i) continue;
          if (distM(c.la,c.lo,cents[j].la,cents[j].lo)<0.8){ const a=find(i), b=find(j); if (a!==b) parent[a]=b; }
        }
    });
    const m=new Map();
    clusters.forEach((g,i)=> (m.get(find(i))||m.set(find(i),[]).get(find(i))).push(...g));
    clusters=[...m.values()];
  }

  // Display-only merge: same person (same name at the same house, dates not in conflict).
  // stones.json is not changed; aliases stay in DATA/byId so a link to either id still opens the ficha.
  // Merge on the address group with a 25 m cap (OSM and Wikidata of the same house are often 15–20 m apart).
  let mergeGroups=0, mergeExtra=0; const mergeDoubt=[];
  function mergePeople(list, maxD){
    if (list.length<2) return;
    const parent=list.map((_,i)=>i);
    const find=i=>parent[i]===i?i:(parent[i]=find(parent[i]));
    const tryPair=(i,j)=>{
      if (samePerson(list[i], list[j]) && distM(list[i].la,list[i].lo,list[j].la,list[j].lo)<=maxD){
        const a=find(i), b=find(j); if (a!==b) parent[a]=b;
      }
    };
    if (list.length<=40){
      for (let i=0;i<list.length;i++) for (let j=i+1;j<list.length;j++) tryPair(i,j);
    } else {
      const cell=0.00015, grid=new Map();
      const key=(la,lo)=>Math.floor(la/cell)+':'+Math.floor(lo/cell);
      list.forEach((s,i)=>{ const k=key(s.la,s.lo); (grid.get(k)||grid.set(k,[]).get(k)).push(i); });
      list.forEach((s,i)=>{
        const a=Math.floor(s.la/cell), b=Math.floor(s.lo/cell);
        for (let di=-1;di<=1;di++) for (let dj=-1;dj<=1;dj++)
          for (const j of (grid.get((a+di)+':'+(b+dj))||[])) if (j>i) tryPair(i,j);
      });
    }
    const buckets=new Map();
    list.forEach((s,i)=> (buckets.get(find(i))||buckets.set(find(i),[]).get(find(i))).push(s));
    for (const recs of buckets.values()){
      if (recs.length<2) continue;
      // Chained matches (A~B, B~C) must also hold for every pair; otherwise, when in doubt, show them all.
      let ok=true;
      for (let i=0;i<recs.length && ok;i++) for (let j=i+1;j<recs.length;j++) if (!samePerson(recs[i],recs[j])){ ok=false; break; }
      if (!ok){ mergeDoubt.push(recs.map(s=>s.id)); continue; }
      recs.sort((a,b)=> richness(b)-richness(a) || String(a.id).localeCompare(String(b.id)));
      const pri=recs[0];
      pri._also=recs.slice(1);
      pri._ids=recs.map(s=>s.id);
      pri._n=pri.n;
      for (const o of pri._also){ o._aliasOf=pri.id; fillFrom(pri, o); }
      mergeGroups++; mergeExtra+=recs.length-1;
    }
  }
  for (const list of byAddr.values()) mergePeople(list, 25);
  mergePeople(noAddr, 8);

  const groups = clusters.map(g => {
    const vis=g.filter(s=>!s._aliasOf);
    if (vis.length > 1) vis.sort((a,b)=> (DE_COLLATOR ? DE_COLLATOR.compare((a._n||a.n)||'', (b._n||b.n)||'') : ((a._n||a.n)||'').localeCompare((b._n||b.n)||'','de')) || String(a.id).localeCompare(String(b.id)));
    const la0 = g.reduce((t,s)=>t+s.la,0)/g.length;
    const lo0 = g.reduce((t,s)=>t+s.lo,0)/g.length;
    // v20: grupo «fijo» = todas sus placas traen posición de dibujo calculada en el servidor (dla/dlo, ya fuera de los edificios): la separación de grupos no lo mueve ni lo encoge.
    return {g:vis, all:g, la0, lo0, origLa:la0, origLo:lo0, step:COL_STEP, ang:0, sk:streetKey(g[0]), pinned:!!(typeof META!=='undefined' && META && META.layout_pinned) || g.every(s=>s.sla!=null)};
  });

  // Street direction from our own coordinates (not live OSM tiles: those are only in the current view
  // after the style loads, so they cannot lay out the whole country at start).
  // 1) Principal axis of other houses on the same street within 180 m (needs 3 points, or 2 if >12 m apart).
  // 2) If that fails, the elongated cloud of this house's own recorded points.
  // 3) Smooth with the circular mean of neighbouring angles on the same street (80 m), then north–south if still none.
  function neighbors(pg, i, radius, cell, near){
    const pts=[], idxs=[];
    if (!pg.sk) return {pts, idxs};
    const sm = near.get(pg.sk);
    if (!sm) return {pts, idxs};
    const a0=Math.floor(pg.la0/cell), b0=Math.floor(pg.lo0/cell);
    for (let di=-2;di<=2;di++){
      const row=(a0+di+500000)*1000000;
      for (let dj=-2;dj<=2;dj++){
        const bucket=sm.get(row+(b0+dj+500000));
        if (!bucket) continue;
        for (let k=0;k<bucket.length;k++){
          const j=bucket[k], o=groups[j];
          if (distM(pg.la0,pg.lo0,o.la0,o.lo0)<=radius){ pts.push({la:o.la0, lo:o.lo0}); idxs.push(j); }
        }
      }
    }
    return {pts, idxs};
  }
  function meanAngle(angs){
    if (!angs.length) return null;
    let x=0,y=0;
    for (const a of angs){ x+=Math.cos(2*a); y+=Math.sin(2*a); }
    let m=0.5*Math.atan2(y,x); if (m<0) m+=Math.PI; return m;
  }
  const cellA=0.001, near=new Map();
  groups.forEach((pg,i)=>{
    if (!pg.sk) return;
    let sm=near.get(pg.sk); if (!sm){ sm=new Map(); near.set(pg.sk, sm); }
    const k=(Math.floor(pg.la0/cellA)+500000)*1000000 + (Math.floor(pg.lo0/cellA)+500000);
    let b=sm.get(k); if (!b){ b=[]; sm.set(k,b); }
    b.push(i);
  });
  groups.forEach((pg,i)=>{
    let ang=null;
    if (pg.sk){
      const {pts}=neighbors(pg,i,180,cellA,near);
      if (pts.length>=3) ang=principalAngle(pts);
      else if (pts.length===2 && distM(pts[0].la,pts[0].lo,pts[1].la,pts[1].lo)>12) ang=principalAngle(pts);
    }
    if (ang==null) ang=principalAngle(pg.all);
    pg._rawAng = ang;
  });
  groups.forEach((pg,i)=>{
    let ang=pg._rawAng;
    if (pg.sk){
      const {idxs}=neighbors(pg,i,80,cellA,near);
      const angs=idxs.map(j=>groups[j]._rawAng).filter(a=>a!=null);
      if (angs.length>=2) ang=meanAngle(angs);
    }
    pg.ang = ang||0;
    for (const s of pg.all) s._ang=pg.ang;
  });

  function layout(pg){
    const n=pg.g.length, cols=Math.ceil(Math.sqrt(n));
    const rows=Math.ceil(n/cols)||1;
    const cos=Math.cos(pg.la0*Math.PI/180), cA=Math.cos(pg.ang||0), sA=Math.sin(pg.ang||0);
    pg.g.forEach((s,i)=>{
      const cx=(i%cols)-(cols-1)/2, cy=Math.floor(i/cols)-(rows-1)/2;
      const east=cx*pg.step*cA - cy*pg.step*sA;
      const north=cx*pg.step*sA + cy*pg.step*cA;
      s._dla = pg.la0 + north/M_LAT;
      s._dlo = pg.lo0 + east/(M_LAT*cos);
    });
  }
  for (const pg of groups) layout(pg);

  // If two houses sit very close, shrink the grid a little and nudge the smaller field so columns never overlap.
  // Do not move a field more than 8 m from its recorded point.
  const maxShift = 8;
  if (groups.some(pg => !pg.pinned)) for (let iter=0; iter<16; iter++){
    const cell=0.0002, grid=new Map();
    const key=(la,lo)=>Math.floor(la/cell)+':'+Math.floor(lo/cell);
    groups.forEach((pg,gi)=> pg.g.forEach(s=>{
      const k=key(s._dla,s._dlo); (grid.get(k)||grid.set(k,[]).get(k)).push({s,gi});
    }));
    const shift = groups.map(()=>({dy:0,dx:0,hits:0}));
    const shrink = groups.map(()=>false);
    let moved=false;
    groups.forEach((pg,gi)=> pg.g.forEach(s=>{
      const a=Math.floor(s._dla/cell), b=Math.floor(s._dlo/cell);
      for (let di=-1;di<=1;di++) for (let dj=-1;dj<=1;dj++)
        for (const o of (grid.get((a+di)+':'+(b+dj))||[])){
          if (o.gi<=gi) continue;
          const d=distM(s._dla,s._dlo,o.s._dla,o.s._dlo);
          if (d>=COL_GAP_MIN) continue;
          const A=groups[gi], B=groups[o.gi];
          let dy=(A.la0-B.la0)*M_LAT, dx=(A.lo0-B.lo0)*M_LAT*Math.cos(A.la0*Math.PI/180);
          let L=Math.hypot(dx,dy);
          if (L<0.2){ dx=1; dy=0; L=1; }
          const push=(COL_GAP_MIN-d+0.12)/2;
          const uy=dy/L, ux=dx/L;
          if (A.pinned && B.pinned) continue;   // v20: dos grupos fijos no se mueven (el servidor ya los separó)
          const moveA = B.pinned ? true : (A.pinned ? false : A.g.length<=B.g.length);
          if (moveA){ shift[gi].dy+=uy*push; shift[gi].dx+=ux*push; shift[gi].hits++; }
          else { shift[o.gi].dy-=uy*push; shift[o.gi].dx-=ux*push; shift[o.gi].hits++; }
          if (L<5 && (A.g.length>1 || B.g.length>1)){ if (!A.pinned) shrink[gi]=true; if (!B.pinned) shrink[o.gi]=true; }
          moved=true;
        }
    }));
    if (!moved) break;
    groups.forEach((pg,i)=>{
      if (shrink[i] && pg.step>1.50) pg.step=Math.max(1.50, pg.step-0.08);
      if (shift[i].hits){
        const mLa=1/M_LAT, mLo=1/(M_LAT*Math.cos(pg.la0*Math.PI/180));
        let nla=pg.la0+shift[i].dy*mLa, nlo=pg.lo0+shift[i].dx*mLo;
        const sh=distM(nla,nlo,pg.origLa,pg.origLo);
        if (sh>maxShift){ const k=maxShift/sh; nla=pg.origLa+(nla-pg.origLa)*k; nlo=pg.origLo+(nlo-pg.origLo)*k; }
        pg.la0=nla; pg.lo0=nlo;
      }
      if (shrink[i] || shift[i].hits) layout(pg);
    });
  }

  for (const s of baseAll){
    if (s._aliasOf){ const p=byId.get(s._aliasOf); if (p){ s._dla=p._dla; s._dlo=p._dlo; s._ang=p._ang; } }
  }

  // Placas municipales: alias de una ya publicada (sin alterar el primário) o clavadas al dla/dlo del archivo.
  const baseVis = baseAll.filter(s=>!s._aliasOf);
  const baseByAddr = new Map();
  for (const p of baseVis){
    const k=addrKey(p);
    if (k) (baseByAddr.get(k)||baseByAddr.set(k,[]).get(k)).push(p);
  }
  const baseNoAddr = baseVis.filter(p=>!addrKey(p));
  for (const s of addedAll){
    let pri=null, priD=1e9;
    const ak=addrKey(s);
    const cands = ak ? (baseByAddr.get(ak)||[]) : baseNoAddr;
    for (const p of cands){
      if (!samePerson(s,p)) continue;
      const d=distM(s.la,s.lo,p.la,p.lo);
      if (d>25) continue;
      if (d<priD){ pri=p; priD=d; }
    }
    if (pri){
      s._aliasOf=pri.id;
      s._dla=pri._dla; s._dlo=pri._dlo; s._ang=pri._ang||0;
      fillFrom(pri, s);
      pri._also=(pri._also||[]).concat([s]);
      pri._ids=(pri._ids||[pri.id]).concat([s.id]);
    } else {
      s._dla=s.la; s._dlo=s.lo; s._ang=0;
    }
  }

  VISIBLE = DATA.filter(s=>!s._aliasOf);
  STONES_FC = (typeof window !== 'undefined' && window.KLCols) ? null : {type:'FeatureCollection', features:VISIBLE.map(s => ({type:'Feature', properties:{id:s.id}, geometry:{type:'Polygon', coordinates:square(s._dlo,s._dla,COL_HALF,s._ang)}}))};
  POINTS_FC = {type:'FeatureCollection', features: VISIBLE.map(s=>({type:'Feature', properties:{}, geometry:{type:'Point', coordinates:[s.lo,s.la]}}))};
  LIGHTS_FC = {type:'FeatureCollection', features: groups.map(pg=>({type:'Feature', properties:{n:pg.g.length}, geometry:{type:'Point', coordinates:[pg.lo0, pg.la0]}}))};
  const ise69 = VISIBLE.filter(s => /Isestr/i.test(s.a||'') && /\b69\b/.test(s.a||'')).length;
  groups.forEach((pg,i)=>{ for (const s of pg.g) s._gi=i; });   // v29: grupo de dibujo de cada placa visible de la base (comprobación de data/align-v24.json)
  if (typeof window!=='undefined') window.KLGroups = groups;   // v29: solo lectura (pruebas y herramienta de alineación con la acera)
  var KLMerge = {groups:mergeGroups, extra:mergeExtra, doubtful:mergeDoubt, visible:VISIBLE.length, source:DATA.length, isestr69:ise69};
  if (typeof window!=='undefined') window.KLMerge = KLMerge;
}

// Aggregated columns per grid cell, one level per zoom band. Height ~ sqrt(count) so Berlin does not hide small towns.
const LEVELS = [
  {id:'a0', dLa:0.25,  dLo:0.40,   min:0,    max:7.5,  k:1500, half:1500},
  {id:'a1', dLa:0.06,  dLo:0.095,  min:7.5,  max:9.5,  k:750,  half:420},
  {id:'a2', dLa:0.015, dLo:0.024,  min:9.5,  max:11.8, k:320,  half:110},
  {id:'a3', dLa:0.004, dLo:0.0064, min:11.8, max:14.6, k:70,   half:28},
];
function buildAgg(levels, rowsArg){
  const rows = rowsArg || ((VISIBLE && VISIBLE.length) ? VISIBLE : DATA);
  AGG = (levels || LEVELS).map(L=>{
    const cells = new Map();
    for (const s of rows){
      const k = Math.floor(s.la/L.dLa)+':'+Math.floor(s.lo/L.dLo);
      let c = cells.get(k); if (!c) cells.set(k, c={n:0,la:0,lo:0});
      c.n++; c.la+=s.la; c.lo+=s.lo;
    }
    const feats = [...cells.values()].map(c=>{
      const la=c.la/c.n, lo=c.lo/c.n;
      return {type:'Feature', properties:{n:c.n, h:Math.round(L.k*Math.sqrt(c.n)), la, lo},
              geometry:{type:'Polygon', coordinates:square(lo,la,L.half*Math.min(1.3,0.6+0.1*Math.log(c.n+1)))}};
    });
    return {L, fc:{type:'FeatureCollection', features:feats}};
  });
}

/* ---------- base maps ---------- */
/* Vistas extra del selector «Mapa base»: «Hoy» (ortofoto oficial) y «2016» (satélite Sentinel-2 de EOX).
   Carlos, 2026-12-10 / 2026-12-19: dejar solo «Noche» y «Día»; el satélite vuelve «el día que tengamos una mejor».
   El código de ambas sigue aquí. Para restaurarlas: KL_EXTRA_BASES = true (los botones se muestran solos). */
const KL_EXTRA_BASES = false;
window.KL_EXTRA_BASES = KL_EXTRA_BASES;
function baseAllowed(b){ return b === 'night' || b === 'day' || (KL_EXTRA_BASES && (b === 'sat' || b === 'hoy')); }
function syncExtraBaseButtons(){
  document.querySelectorAll('.basemaps button[data-base=hoy], .basemaps button[data-base=sat]').forEach(x => { x.hidden = !KL_EXTRA_BASES; });
}
const OFM = 'https://tiles.openfreemap.org/styles/';
function satStyle(){
  return {version:8, glyphs:'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
    sources:{eox:{type:'raster', tileSize:256, maxzoom:15,
      tiles:['https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/GoogleMapsCompatible/{z}/{y}/{x}.jpg'],
      attribution:'<a href="https://s2maps.eu">Sentinel-2 cloudless</a> by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016), CC BY 4.0'}},
    layers:[{id:'bg',type:'background',paint:{'background-color':'#111'}},{id:'sat',type:'raster',source:'eox',paint:{'raster-saturation':-0.35,'raster-brightness-max':0.8}}]};
}
function styleFor(b){ return b==='sat' ? satStyle() : OFM + (b==='day' ? 'positron' : 'dark'); }

/* v27 contrast: GOLD z5/z12 stops unchanged since 9025a3c0. Street-level #f0d48a
   sat too close to day buildings #e7e0d2; z17 is #e0b020 so the shaft reads against
   the façade. Light is restored to 9025a3c0 (polar 35°, intensity 0.5) instead of
   d1df0526's more lateral light (polar 62°, intensity 0.62), which flattened the top. */
const GOLD = ['interpolate',['linear'],['zoom'], 5,'#c6a15b', 12,'#e0bc62', 17,'#e8b628', 18.5,'#f0c238'];
// v47 «más 4K»: misma luz (polar 35°, intensidad 0,5: la cara de arriba sigue clara) con un blanco algo más limpio, y el oro de
// calle un punto más luminoso desde z17 hasta z18,5 para que el fuste no se apague a contraluz ni de noche.
const LIGHT = {anchor:'map', position:[1.35, 210, 35], color:'#fff4dc', intensity:0.5};
function setBuildingsVisible(on){
  if (mapStyleReady() && map.getLayer('bldg3d')) map.setLayoutProperty('bldg3d', 'visibility', on ? 'visible' : 'none');
}
function tryAddOverlays(){
  if (!mapStyleReady() || !map.getStyle() || !map.getStyle().layers || !POINTS_FC || (!STONES_FC && !(typeof window!=='undefined' && window.KLCols)) || !AGG || !AGG.length){ if (map) map._pendingOverlays=true; return; }
  if (map.getSource('pts')) return;
  try { addOverlays(); map._pendingOverlays=false; }
  catch (e) { console.warn('addOverlays', e); map._pendingOverlays=true; }
}
function addOverlays(){
  // v21: no montar capas hasta que load() haya construido POINTS_FC/STONES_FC/AGG.
  // Con tres archivos de datos, style.load puede dispararse después de asignar DATA
  // y antes de buildStones(); si no, se añade 'pts' con undefined (aviso de GeoJSON) y las capas quedan a medias.
  if (!POINTS_FC || (!STONES_FC && !(typeof window!=='undefined' && window.KLCols)) || typeof AGG==='undefined' || !AGG){ if (map) map._pendingOverlays=true; return; }
  if (map.getSource('pts')) return;
  const firstSymbol = (map.getStyle().layers.find(l=>l.type==='symbol')||{}).id;
  const narrow = matchMedia('(max-width: 760px)').matches;
  if (map.getSource('openmaptiles')){
    map.addLayer({id:'bldg3d', type:'fill-extrusion', source:'openmaptiles', 'source-layer':'building', minzoom: narrow ? 14.2 : 13.6,
      paint:{'fill-extrusion-color': base==='day' ? '#e7e0d2' : '#46536c',
             'fill-extrusion-height':['coalesce',['get','render_height'],8], 'fill-extrusion-base':['coalesce',['get','render_min_height'],0],
             'fill-extrusion-opacity': base==='day' ? 0.72 : 0.9}}, firstSymbol);
  }
  // soft golden light on the ground under the columns (a "field of light" at country/city scale)
  map.addSource('pts',{type:'geojson', data:POINTS_FC, maxzoom:14});
  map.addLayer({id:'stone-dots', type:'circle', source:'pts', minzoom:14, maxzoom:17.4,
    paint:{'circle-radius':['interpolate',['linear'],['zoom'],14,3,16,9,17.2,14],
           'circle-color':'#f0d48a','circle-opacity':0.55,'circle-blur':0.75,'circle-pitch-alignment':'map'}}, firstSymbol);
  map.addLayer({id:'glow', type:'heatmap', source:'pts', maxzoom:15,
    paint:{'heatmap-radius':['interpolate',['linear'],['zoom'],4,6,8,14,12,28,15,40],
           'heatmap-intensity':['interpolate',['linear'],['zoom'],4,0.25,9,0.6,14,1],
           'heatmap-weight':0.5,
           'heatmap-color':['interpolate',['linear'],['heatmap-density'],0,'rgba(0,0,0,0)',0.15,'rgba(150,110,40,0.25)',0.5,'rgba(210,165,70,0.45)',1,'rgba(255,225,150,0.7)'],
           'heatmap-opacity': base==='day' ? 0.5 : 0.85}}, firstSymbol);
  // Night: one soft light per house (not per stone). Cheap circle layer; hidden by day.
  if (LIGHTS_FC){
    map.addSource('house-lights',{type:'geojson', data:LIGHTS_FC, maxzoom:14});
    map.addLayer({id:'house-lights', type:'circle', source:'house-lights', minzoom:4, maxzoom:14.2,
      layout:{visibility: base==='day' ? 'none' : 'visible'},
      paint:{'circle-radius':['interpolate',['linear'],['zoom'],4,1.15,8,2.1,12,3.4,14,5],
             'circle-color':'#ffe2a0',
             'circle-opacity':['interpolate',['linear'],['zoom'],4,0.4,9,0.75,13.5,0.2],
             'circle-blur':0.65, 'circle-pitch-alignment':'map'}}, firstSymbol);
  }
  for (const {L,fc} of AGG){
    if (L.min >= 7.5 && map.getZoom() < 6.5) continue;
    map.addSource(L.id,{type:'geojson', data:fc});
    map.addLayer({id:L.id, type:'fill-extrusion', source:L.id, minzoom:L.min, maxzoom:L.max,
      paint:{'fill-extrusion-color':GOLD, 'fill-extrusion-height':['get','h'], 'fill-extrusion-opacity':0.92, 'fill-extrusion-vertical-gradient':true}});
  }
  map.addSource('sel',{type:'geojson', data:selFC()});
  refreshSel && setTimeout(refreshSel,0);
  map.addLayer({id:'sel-glow', type:'circle', source:'sel', filter:['==',['geometry-type'],'Point'],
    paint:{'circle-radius':['interpolate',['linear'],['zoom'],8,16,14.6,28,18,44], 'circle-color':'#ffd56b', 'circle-opacity':0.45, 'circle-blur':1, 'circle-pitch-alignment':'map'}});
  // v35 C1 / v40: marco de oro alrededor de la columna (hueco: la cara queda libre). Altura 16,50+SEL_LIFT m. Sin fuste pálido de 34/400 m.
  map.addLayer({id:'sel', type:'fill-extrusion', source:'sel', filter:['==',['geometry-type'],'Polygon'],
    paint:{'fill-extrusion-color':'#f0c44a', 'fill-extrusion-height':['get','h'], 'fill-extrusion-base':0, 'fill-extrusion-opacity':0.92, 'fill-extrusion-vertical-gradient':true}});
  // columnas individuales (modelos en columns.js); si no carga, la columna simple de antes
  if (window.KLCols) KLCols.add(firstSymbol);
  else {
    if (!STONES_FC) STONES_FC = {type:'FeatureCollection', features:VISIBLE.map(s => ({type:'Feature', properties:{id:s.id}, geometry:{type:'Polygon', coordinates:square(s._dlo,s._dla,COL_HALF,s._ang)}}))};
    map.addSource('stones',{type:'geojson', data:STONES_FC, maxzoom:16, buffer:16, tolerance:0});
    map.addLayer({id:'stones', type:'fill-extrusion', source:'stones', minzoom:14.6,
      paint:{'fill-extrusion-color':GOLD, 'fill-extrusion-height':COL_H, 'fill-extrusion-opacity':1, 'fill-extrusion-vertical-gradient':true}}, 'sel-glow');
  }
  map.setLight(LIGHT);
  try { map.setSky(base==='day'
      ? {'sky-color':'#d5e2f0','horizon-color':'#f4f1ea','fog-color':'#efe6d4','sky-horizon-blend':0.6,'horizon-fog-blend':0.55,'fog-ground-blend':0.55,'atmosphere-blend':0.4}
      : {'sky-color':'#07111f','horizon-color':'#1a3358','fog-color':'#101820','sky-horizon-blend':0.55,'horizon-fog-blend':0.55,'fog-ground-blend':0.65,'atmosphere-blend':0.55}); } catch(e){}
  if (window.KLImagery) KLImagery.onStyle();
}
function selFC(){
  const s = selected && byId.get(selected); if (!s) return {type:'FeatureCollection', features:[]};
  const zoomed = map && map.getZoom() >= 14.6;
  const feats = [{type:'Feature', properties:{kind:'halo'}, geometry:{type:'Point', coordinates:[s._dlo,s._dla]}}];
  if (zoomed){
    // marco fino de oro por fuera del rim (0,51 m): la placa y el texto se siguen viendo
    const outer = square(s._dlo, s._dla, 0.62, s._ang)[0];
    const inner = square(s._dlo, s._dla, 0.535, s._ang)[0].slice().reverse();
    feats.push({type:'Feature', properties:{kind:'frame', h:16.50 + SEL_LIFT}, geometry:{type:'Polygon', coordinates:[outer, inner]}});
  }
  return {type:'FeatureCollection', features:feats};
}
let selPulseT = 0, selPulseId = 0;
function mapStyleReady(){
  return !!(map && map.style && (map.style._loaded || map.isStyleLoaded()));
}
function stopSelPulse(){
  if (selPulseId){ cancelAnimationFrame(selPulseId); selPulseId = 0; }
  if (mapStyleReady() && map.getLayer('sel-glow')){
    map.setPaintProperty('sel-glow', 'circle-radius', ['interpolate',['linear'],['zoom'],8,16,14.6,28,18,44]);
    map.setPaintProperty('sel-glow', 'circle-opacity', 0.45);
  }
}
function tickSelPulse(){
  selPulseId = 0;
  if (!mapStyleReady() || !map.getLayer('sel-glow') || !selected || map.getZoom() >= 14.6){ stopSelPulse(); return; }
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches){ stopSelPulse(); return; }
  selPulseT += 0.05;
  const k = 0.5 + 0.5 * Math.sin(selPulseT);
  map.setPaintProperty('sel-glow', 'circle-radius', 22 + k * 26);
  map.setPaintProperty('sel-glow', 'circle-opacity', 0.28 + k * 0.37);
  selPulseId = requestAnimationFrame(tickSelPulse);
}
function refreshSel(){
  const ready = mapStyleReady();
  const src = ready && map.getSource('sel'); if (src) src.setData(selFC());
  if (window.KLCols) KLCols.filterSel();
  else if (ready && map.getLayer('stones')){
    map.setFilter('stones', null);
    map.setPaintProperty('stones', 'fill-extrusion-height',
      ['+', COL_H, ['case', ['==', ['to-string', ['get','id']], selected ? String(selected) : ''], SEL_LIFT, 0]]);
  }
  if (selected && map && map.getZoom() < 14.6){ if (!selPulseId) tickSelPulse(); }
  else stopSelPulse();
}

function paintBaseButtons(){
  document.body.classList.toggle('dark', base!=='day');
  document.querySelectorAll('.basemaps button[data-base]').forEach(x=>x.setAttribute('aria-pressed', x.dataset.base===base));
}
function ensureVectorStyle(done){
  if (map.getSource('openmaptiles')) { done(); return; }
  map.setStyle(styleFor('night'), {diff:false});
  map.once('style.load', () => { addOverlays(); done(); });
}
function ensureAllAgg(){ if (TILEMODE){ if (AGG && AGG.length === 1 && OVROWS){ const a0 = AGG[0]; buildAgg(LEVELS.slice(1), OVROWS); AGG = [a0, ...AGG]; } return; }
  if (AGG && AGG.length === 1 && DATA && DATA.length){ const a0 = AGG[0]; buildAgg(LEVELS.slice(1)); AGG = [a0, ...AGG]; } }
function setBase(b){ if (!baseAllowed(b)) b = 'night'; ensureAllAgg();
  if (b==='hoy') {
    base = 'hoy'; localStorage.setItem('base', base); paintBaseButtons();
    ensureVectorStyle(() => { if (window.KLImagery) KLImagery.setHoy(true); });
    return;
  }
  base = b; localStorage.setItem('base', b); paintBaseButtons();
  if (window.KLImagery) KLImagery.setHoy(false);
  map.setStyle(styleFor(b), {diff:false});
  map.once('style.load', addOverlays);
}

/* ---------- map ---------- */
function shouldIntro(){
  const q = new URLSearchParams(location.search);
  if (q.get('intro') === '0' || location.hash.startsWith('#s=') || location.hash.startsWith('#p=') || q.get('vigil') || q.get('q')) return false;
  if (q.get('intro') === '1') return true;
  try { return localStorage.getItem('kauffmann.introSeen') !== '1'; } catch (e) { return false; }
}
const narrowScreen = matchMedia('(max-width: 760px)').matches;
/* ---------- 3D angle button ----------
   Fix: the compass (NavigationControl, visualizePitch) only resets to north AND flat (pitch 0),
   and there was no control to tilt back. This button always reflects the real pitch (also after
   touch / ctrl-drag gestures) and toggles between flat and the last used angle. */
const PITCH_FLAT = 8;                       // below this the map counts as "seen from above"
let lastAngle = null;                       // last angle the user had (restored by the button)
const defaultAngle = () => narrowScreen ? 42 : 52;
function flatOnly(){                        // 1945 photo / compare mode keeps the map flat on purpose
  try { const st = window.KLImagery && KLImagery.status(); return !!(st && st.aerial && st.region === 'BHV' && (st.epoch === '1945' || st.epoch === 'swipe')); }
  catch(e){ return false; }
}
function tiltBack(north){
  if (!map) return;
  const target = Math.min(Math.max(lastAngle || defaultAngle(), 30), 65);
  const v = north ? {pitch:target, bearing:0} : {pitch:target};
  if (reduceMotion) map.jumpTo(v); else map.easeTo({...v, duration:700, essential:true});
}
function updatePitchBtn(){
  const btn = document.querySelector('.kl-pitch-btn'); if (!btn || !map) return;
  const tilted = map.getPitch() >= PITCH_FLAT;
  const locked = !tilted && flatOnly();
  btn.textContent = tilted ? '2D' : '3D';
  btn.setAttribute('aria-pressed', String(tilted));
  btn.disabled = locked;
  const label = locked ? T('pitchFlatOnly') : (tilted ? T('pitchTo2d') : T('pitchTo3d'));
  btn.setAttribute('aria-label', label); btn.title = label;
}
class PitchControl {
  onAdd(m){
    this._c = document.createElement('div');
    this._c.className = 'maplibregl-ctrl maplibregl-ctrl-group';
    const btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'kl-pitch-btn';
    btn.addEventListener('click', () => {
      if (m.getPitch() >= PITCH_FLAT) {
        lastAngle = m.getPitch();
        if (reduceMotion) m.jumpTo({pitch:0}); else m.easeTo({pitch:0, duration:700, essential:true});
      } else if (!flatOnly()) tiltBack();
    });
    this._c.append(btn);
    const remember = () => { const p = m.getPitch(); if (p >= PITCH_FLAT + 10) lastAngle = p; };
    m.on('pitch', updatePitchBtn); m.on('pitchend', () => { remember(); updatePitchBtn(); });
    m.on('moveend', updatePitchBtn);
    setTimeout(updatePitchBtn, 0);
    return this._c;
  }
  onRemove(){ this._c.remove(); }
}
/* Compass: when the map is flat, a press turns it north AND tilts it back (instead of doing nothing). */
function fixCompassTilt(){
  const cb = map.getContainer().querySelector('.maplibregl-ctrl-compass'); if (!cb) return;
  cb.addEventListener('click', e => {
    if (map.getPitch() < PITCH_FLAT && !flatOnly()) {
      e.stopImmediatePropagation(); e.preventDefault(); tiltBack(true);
    }
  }, true);
}

// v47: fluidez en el móvil. Mide los fotogramas mientras el mapa se mueve; si la media baja de ~30 fps a 3×, pasa a 2× (una vez).
function kl47AdaptRatio(){
  if (!map || typeof map.setPixelRatio !== 'function' || map.getPixelRatio() <= 2) return;
  let n = 0, t0 = 0, last = 0, slow = 0, done = false;
  const onRender = () => {
    if (done || !map.isMoving()) { last = 0; return; }
    const t = performance.now();
    if (last){ const dt = t - last; if (dt < 500){ n++; t0 += dt; } }
    last = t;
    if (n >= 45){ const avg = t0 / n; n = 0; t0 = 0; if (avg > 34){ if (++slow >= 2){ done = true; map.setPixelRatio(2); map.off('render', onRender); } } else slow = 0; }
  };
  map.on('render', onRender);
}
function initMap(){
  const intro = shouldIntro();
  const qBase = new URLSearchParams(location.search).get('base');
  base = intro ? 'night' : (qBase || localStorage.getItem('base') || 'night');
  // Preferencia guardada (localStorage «base») o ?base= con una vista quitada → Noche. No se borra lo guardado.
  if (!baseAllowed(base)) base = 'night';
  syncExtraBaseButtons();
  paintBaseButtons();
  const styleKey = (base === 'hoy' || base === 'sat') ? (base === 'sat' ? 'sat' : 'night') : base;
  const mapOpts = {
    container:'map', style:styleFor(styleKey),
    center: intro ? [10, 28] : [6.5, 50.2],
    zoom: intro ? 1.05 : (narrowScreen ? 3.7 : 4.8),
    pitch: intro ? 0 : (narrowScreen ? 40 : 50),
    bearing: intro ? -18 : 0,
    maxPitch:70, attributionControl:{compact:true}, hash:false,
    fadeDuration: narrowScreen ? 0 : 250,
    // v47 «más 4K»: hasta 3× también en el móvil (antes 2×) y lienzo de hasta 8192 px en escritorio (MapLibre recortaba a 4096:
    // una pantalla 2× de 2560 px se quedaba en 1,6×). Antialias (MSAA) también en móviles de hasta 2,5×; a 3× el píxel ya es invisible.
    // Si el teléfono no llega a ~30 fps al moverse, kl47AdaptRatio() baja sola a 2× (ver más abajo).
    antialias: !narrowScreen || (window.devicePixelRatio || 1) < 2.5,
    pixelRatio: Math.min(window.devicePixelRatio || 1, 3),
    maxCanvasSize: narrowScreen ? [4096, 4096] : [8192, 8192],
    projection: intro ? 'globe' : 'mercator',
    canvasContextAttributes:{antialias: !narrowScreen || (window.devicePixelRatio || 1) < 2.5}
  };
  if (new URLSearchParams(location.search).has('captura')) mapOpts.maxCanvasSize = [8192, 8192];   // solo para imágenes 8K
  try { map = new maplibregl.Map(mapOpts); }
  catch (err) { console.warn('map', err); delete mapOpts.projection; map = new maplibregl.Map(mapOpts); }
  kl47AdaptRatio();
  map.addControl(new maplibregl.NavigationControl({visualizePitch:true}), 'top-right');
  map.addControl(new PitchControl(), 'top-right');
  fixCompassTilt();
  map.addControl(new maplibregl.GeolocateControl({trackUserLocation:false}), 'top-right');
  map.on('error', e => console.warn('map error', e && e.error && e.error.message));
  map.once('style.load', ()=>{
    tryAddOverlays();
    if (!intro && base === 'hoy' && window.KLImagery) KLImagery.setHoy(true);
  });
  // Clic en la columna, la placa o el nombre (capas stones*): abrir; si ya está abierta, cerrar.
  // Se ignora el botón derecho y Ctrl/Meta+clic para no interferir con el giro del mapa (arrastre derecho o Ctrl+arrastre).
  map.on('click', e => {
    if (isRotateClick(e)) return;
    const layers = stoneClickLayers(); if (!layers.length) return;
    const fs = map.queryRenderedFeatures(e.point, {layers});
    const id = fs[0] && fs[0].properties && fs[0].properties.id;
    if (id != null) clickStone(id);
  });
  for (const L of LEVELS){
    map.on('click', L.id, e => { const p=e.features[0].properties; map.flyTo({center:[p.lo,p.la], zoom:Math.min(L.max+0.6,17.2), pitch:Math.max(map.getPitch(),55), duration:2200, essential:true}); });
    map.on('mouseenter', L.id, ()=>map.getCanvas().style.cursor='pointer');
    map.on('mouseleave', L.id, ()=>map.getCanvas().style.cursor='');
  }
  map.on('mouseenter','stones',()=>map.getCanvas().style.cursor='pointer');
  map.on('mouseleave','stones',()=>map.getCanvas().style.cursor='');
  map.on('zoomend', refreshSel);
  bindMapRotateGestures();
}

let searchIndexed = false, citiesBuilt = false;
// v38: carga rápida por teselas
var TILEMODE = false, OVROWS = null, OV = null; const RAW = new Map(), ALIGN_E = new Map(), TILE_STATE = new Map(); const TILE_Z = 12;
function ensureSearchIndex(){
  if (!searchIndexed && DATA && DATA.length){
    searchIndexed = true;
    for (const s of DATA) searchTokens(s);
  }
  if (!citiesBuilt && VISIBLE && VISIBLE.length){
    citiesBuilt = true;
    const cities = new Map();
    for (const s of VISIBLE){
      const c = cityOf(s); if (c){ const o = cities.get(c) || cities.set(c,{n:0,ids:[]}).get(c); o.n++; o.ids.push(s.id); }
    }
    CITY_STATS = [...cities.entries()].sort((a,b)=>b[1].n-a[1].n);
    $('#cities').innerHTML = [...cities.entries()].sort((a,b)=>a[0].localeCompare(b[0],'de')).map(([c,o])=>`<option value="${esc(c)}">${esc(c)} (${o.n})</option>`).join('');
  }
}

/* ---------- v38: carga rápida (resumen + teselas por zona) ---------- */
// Al abrir solo se baja data/v38/lite.json (META, países, ciudades, columnas a0, índice de teselas): las primeras columnas doradas salen enseguida.
// Después data/v38/points.json (luz dorada, luces de casa y cuadros agrupados) y, al acercarse (zoom >= TILE_Z), las teselas de la zona
// con las placas completas: el diseño de columnas se rehace con las MISMAS funciones de la carga completa (buildStones + applyAlign).
// Búsqueda: data/v38/search.json (al escribir). Enlace #s=<id>: data/v38/ids/NN.json → su tesela. «Recordar a todos» y las descargas
// GeoJSON/KML usan la carga completa de siempre (data/stones.json); ?tiles=0 fuerza la carga completa.
let FULL_P = null, SIDX = null, SIDX_MAP = null, SIDX_P = null, POINTS_P = null;
const TILE_P = new Map(), IDSHARD_P = new Map();
// placa por id para la lista de resultados (people.js): la cargada o, en modo teselas, su fila del índice de búsqueda
function stoneRow(id){ return byId.get(id) || (TILEMODE && SIDX_MAP ? SIDX_MAP.get(id) : undefined); }
function ensureFull(){ if (!TILEMODE) return Promise.resolve(); if (!FULL_P) FULL_P = loadFull(); return FULL_P; }
const v38Json = u => fetch(u).then(r => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); });
function v38Offline(){ $('#status').textContent = T('offlineArea'); paintOffToast(); }
function paintOffToast(){
  const el = $('#offToast'), st = $('#status'); if (!el || !st) return;
  const show = st.textContent === T('offlineArea') && !st.offsetParent;
  if (show){ el.textContent = T('offlineArea'); el.hidden = false; }
  else { el.hidden = true; el.textContent = ''; }
}
(function bindOffToast(){
  const st = $('#status'), side = $('#side');
  if (st) new MutationObserver(paintOffToast).observe(st, {childList:true, characterData:true, subtree:true});
  if (side) new MutationObserver(paintOffToast).observe(side, {attributes:true, attributeFilter:['data-sheet','class']});
})();
async function load(){
  if (window.__klTiled !== true || typeof fetch !== 'function') return loadFull();
  try { await loadTiled(); } catch (err) { console.warn('v38', err); if (!DATA.length && !FULL_P) { TILEMODE = false; FULL_P = loadFull(); return FULL_P; } }
}
async function loadTiled(){
  $('#status').textContent = T('loading');
  const pre = (typeof window !== 'undefined' && window.__klPre) || {};
  const ov = (pre['data/v38/lite.json'] && await Promise.resolve(pre['data/v38/lite.json']).catch(() => null)) || await v38Json('data/v38/lite.json');
  OV = ov; window.KL_OV = ov; META = ov.meta; TILEMODE = true;
  // columnas a0: mismos valores que buildAgg() de la carga completa (n y centro de cada celda vienen calculados; altura y cuadrado, igual que buildAgg)
  const L0 = LEVELS[0];
  AGG = [{L:L0, fc:{type:'FeatureCollection', features:ov.a0.map(([n, la, lo]) => ({type:'Feature', properties:{n, h:Math.round(L0.k*Math.sqrt(n)), la, lo},
    geometry:{type:'Polygon', coordinates:square(lo, la, L0.half*Math.min(1.3, 0.6+0.1*Math.log(n+1)))}}))}}];
  POINTS_FC = {type:'FeatureCollection', features:[]}; LIGHTS_FC = {type:'FeatureCollection', features:[]};
  STONES_FC = window.KLCols ? null : {type:'FeatureCollection', features:[]};
  CITY_STATS = ov.cities.map(([c, k]) => [c, {n:k, ids:[]}]); citiesBuilt = true;
  $('#cities').innerHTML = [...ov.cities].sort((a,b)=>a[0].localeCompare(b[0],'de')).map(([c,k])=>`<option value="${esc(c)}">${esc(c)} (${k})</option>`).join('');
  tryAddOverlays();
  if (!map.getSource('pts')) { map.once('style.load', tryAddOverlays); requestAnimationFrame(tryAddOverlays); }
  $('#status').textContent = T('ready')(fmtNum(ov.ndata));
  document.dispatchEvent(new CustomEvent('kl:data'));
  KLAlign.ready = false;
  const wantText = () => { const z0 = narrowScreen ? 19.0 : 19.5; if (map.getZoom() >= z0 && !window.KLPlaqueText && !document.getElementById('kl-plaquetext')) loadPlaqueText(); };
  map.on('zoomend', wantText); map.on('moveend', wantText);
  map.on('zoom', () => { if (map.getZoom() >= 6.5) mountRestAgg(); });
  map.on('moveend', tileTick);
  POINTS_P = loadPoints();
  route();
  tileTick();
}
let mountRestPending = false;
function mountRestAgg(){
  ensureAllAgg();
  if (!map || !map.getStyle() || !AGG || AGG.length < 2) return;
  // 'zoom' llega dentro del cuadro de animación de MapLibre (flyTo): si el estilo aún no terminó de cargar,
  // addSource/addLayer lanzan «Style is not done loading.» y dejan la cola de render atascada; se reintenta en 'idle'.
  if (!map.isStyleLoaded()){
    if (!mountRestPending){ mountRestPending = true; map.once('idle', () => { mountRestPending = false; mountRestAgg(); }); }
    return;
  }
  for (const {L, fc} of AGG) if (!map.getSource(L.id)) {
    if (L.min >= 7.5 && map.getZoom() < 6.5) continue;
    map.addSource(L.id, {type:'geojson', data:fc});
    map.addLayer({id:L.id, type:'fill-extrusion', source:L.id, minzoom:L.min, maxzoom:L.max,
      paint:{'fill-extrusion-color':GOLD, 'fill-extrusion-height':['get','h'], 'fill-extrusion-opacity':0.92, 'fill-extrusion-vertical-gradient':true}});
  }
}
async function loadPoints(){
  const pj = await v38Json('data/v38/points.json');
  if (!TILEMODE) return;
  const Q = pj.q, P = pj.pts, n = P.length / 2, px = new Map(pj.px.map(([k, a, o]) => [k, [a, o]]));
  const rows = new Array(n), feats = new Array(n);
  let la = 0, lo = 0;
  for (let i = 0; i < n; i++){
    la += P[2*i]; lo += P[2*i+1];
    const e = px.get(i), a = e ? e[0] : la / Q, o = e ? e[1] : lo / Q;
    rows[i] = {la:a, lo:o};
    feats[i] = {type:'Feature', properties:{}, geometry:{type:'Point', coordinates:[o, a]}};
  }
  const L = pj.lights, g = [];
  for (let i = 0; i < L.length; i += 3) g.push({type:'Feature', properties:{n:L[i+2]}, geometry:{type:'Point', coordinates:[L[i+1]/Q, L[i]/Q]}});
  OVROWS = rows; POINTS_FC = {type:'FeatureCollection', features:feats}; LIGHTS_FC = {type:'FeatureCollection', features:g};
  OV.ptsReady = true;
  const setPts = () => {
    if (!map || !map.getSource('pts')) return false;
    map.getSource('pts').setData(POINTS_FC);
    if (map.getSource('house-lights')) map.getSource('house-lights').setData(LIGHTS_FC);
    document.dispatchEvent(new CustomEvent('kl:points'));   // mapui.js: cuadros agrupados (kl-clu)
    setTimeout(mountRestAgg, 0);
    return true;
  };
  if (!setPts()) { const again = () => { if (!setPts()) setTimeout(again, 200); }; again(); }
}
let tileTimer = 0;
function tileTick(){
  if (!TILEMODE || !map) return;
  clearTimeout(tileTimer); tileTimer = setTimeout(tileLoad, 120);
}
// Baja (una sola vez) las teselas pedidas y las mete en el mapa. Devuelve true si todas llegaron.
async function fetchTiles(idxs){
  const want = idxs.filter(i => !TILE_P.has(i));
  for (const i of want) TILE_P.set(i, v38Json('data/v38/tiles/t' + String(i).padStart(4, '0') + '.json').then(j => ({i, j})).catch(err => { TILE_P.delete(i); throw err; }));
  const res = await Promise.allSettled(idxs.map(i => TILE_P.get(i)));
  const fresh = res.filter((r, k) => r.status === 'fulfilled' && want.includes(idxs[k]) && !r.value.done).map(r => r.value);
  fresh.forEach(v => { v.done = true; });
  if (TILEMODE && fresh.length) ingestTiles(fresh.map(v => v.j));
  const ok = res.every(r => r.status === 'fulfilled');
  if (!ok) v38Offline();
  return ok;
}
async function tileLoad(){
  if (!TILEMODE || !map || map.getZoom() < TILE_Z) return;
  const b = map.getBounds(), c = map.getCenter();
  const dw = (b.getEast() - b.getWest()) * 0.25, dh = (b.getNorth() - b.getSouth()) * 0.25;
  const w = b.getWest() - dw, e = b.getEast() + dw, so = b.getSouth() - dh, no = b.getNorth() + dh;
  const need = [];
  OV.tiles.forEach((t, i) => { if (!TILE_P.has(i) && t[2] >= w && t[0] <= e && t[3] >= so && t[1] <= no) need.push(i); });
  if (!need.length) return;
  const d = i => { const t = OV.tiles[i]; return Math.hypot((t[0]+t[2])/2 - c.lng, (t[1]+t[3])/2 - c.lat); };
  need.sort((x, y) => d(x) - d(y));
  await fetchTiles(need.slice(0, 40));
  if (need.length > 40) tileTick();
}
function tileAt(lo, la){ return OV.tiles.findIndex(t => lo >= t[0] && lo < t[2] && la >= t[1] && la < t[3]); }
// Placa suelta del resumen (cuadro «kl-one», sin id): se baja su tesela y se abre la misma ficha que en la carga completa.
async function openAt(lo, la){
  const k = tileAt(lo, la);
  if (k >= 0) await fetchTiles([k]);
  let best = null, bd = 1e9;
  for (const s of VISIBLE){ const dd = Math.abs(s.lo - lo) + Math.abs(s.la - la); if (dd < bd){ bd = dd; best = s; } }
  if (best && bd < 1e-6) openStone(best.id);
  else map.easeTo({center:[lo, la], zoom:Math.max(map.getZoom() + 1.5, 16.2), duration:reduceMotion ? 0 : 900, essential:true});
}
function idShard(id){ let h = 0x811c9dc5; for (let i = 0; i < id.length; i++){ h ^= id.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return h % OV.nshard; }
async function tileOfId(id){
  const k = idShard(String(id));
  if (!IDSHARD_P.has(k)) IDSHARD_P.set(k, v38Json('data/v38/ids/' + String(k).padStart(2, '0') + '.json').catch(err => { IDSHARD_P.delete(k); throw err; }));
  const m = await IDSHARD_P.get(k);
  return Object.prototype.hasOwnProperty.call(m, id) ? m[id] : -1;
}
async function ensureStone(id){
  if (byId.has(id)) return true;
  try { const t = await tileOfId(id); if (t < 0) return false; await fetchTiles([t]); } catch (err) { v38Offline(); return false; }
  return byId.has(id);
}
function searchTokens(s){
  s._t = norm([s.n, s.a, s.sub, cityOf(s), s.cc && s.cc !== 'DE' ? (COUNTRY_WORDS[s.cc] || '') : ''].join(' ')).split(' ');
  s._c = norm(cityOf(s));
}
function loadSearchIndex(){
  if (!SIDX_P) SIDX_P = v38Json('data/v38/search.json').then(j => {
    const rows = new Array(j.id.length);
    for (let i = 0; i < rows.length; i++){
      const r = {id:j.id[i], n:j.n[i], a:j.a[i], sub:j.sub[i], c:j.c[i], cc:j.cc[i], b:j.b[i], p:j.p[i], _tile:j.t[i]};
      searchTokens(r); rows[i] = r;
    }
    SIDX = rows; SIDX_MAP = new Map(rows.map(r => [r.id, r])); return rows;
  }).catch(err => { SIDX_P = null; throw err; });
  return SIDX_P;
}
function ingestTiles(list){
  let fresh = 0;
  for (const t of list){
    const k = t.stones.length;
    t.stones.forEach((s, i) => { const ix = t.ix[i]; if (!RAW.has(ix)){ RAW.set(ix, {s, a:0}); fresh++; } });
    t.added.forEach((s, i) => { const ix = t.ix[k + i]; if (!RAW.has(ix)){ RAW.set(ix, {s, a:1}); fresh++; } });
    for (const g of t.align) ALIGN_E.set(g.slice(4).find(x => x !== null), g);   // v48: g[4] puede ser null (hueco de una placa retirada); la clave es la primera placa real
  }
  if (!fresh) return;
  // Diseño con las placas cargadas: mismas funciones que la carga completa, sobre copias limpias y en el mismo orden que stones.json + listas.
  DATA = [...RAW.keys()].sort((a, b) => a - b).map(k => { const r = RAW.get(k), s = structuredClone(r.s); if (r.a) s._added = true; return s; });
  byId = new Map();
  for (const s of DATA){
    if (s.dla != null && s.dlo != null){ s.sla = s.la; s.slo = s.lo; s.la = s.dla; s.lo = s.dlo; }
    byId.set(s.id, s);
  }
  const keepP = POINTS_FC, keepL = LIGHTS_FC;
  buildStones();
  POINTS_FC = keepP; LIGHTS_FC = keepL;
  if (!window.KLCols){ STONES_FC = {type:'FeatureCollection', features:VISIBLE.map(s => ({type:'Feature', properties:{id:s.id}, geometry:{type:'Polygon', coordinates:square(s._dlo,s._dla,COL_HALF,s._ang)}}))}; if (map.getSource('stones')) map.getSource('stones').setData(STONES_FC); }
  sidecarsStart();
  if (SIDECARS_READY) applyAddedPhotos();
  applyAlign({step:OV.align_step, g:[...ALIGN_E.values()]});
  // sin conexión el mapa base no carga (como en v37) y MapLibre no deja añadir capas: los datos siguen (búsqueda, fichas, lista)
  try { if (window.KLCols) KLCols.add(undefined, map.getZoom() >= 12.5); } catch (err) { console.warn('v38 columnas', err && err.message); }
  try { if (window.KLImagery) KLImagery.onData(); } catch (err) { console.warn('v38 imagery', err && err.message); }
  try { if (selected && byId.has(selected)) refreshSel(); } catch (err) { console.warn('v38 sel', err && err.message); }
  KLAlign.ready = true; document.dispatchEvent(new CustomEvent('kl:align'));
}

// Fase 0: las placas con permiso escrito (solo para verse en este mapa) no se publican como archivo masivo. La carga completa las lee
// de las teselas de data/v38 (índice map_only de lite.json), en el mismo orden original, y falla si falta alguna.
const MAP_ONLY_SRCS = new Set(['muenchen', 'wien_sde', 'leipzig_ab', 'hamburg']);
const MAP_ONLY_ID_RE = /^(mu-|sde-|abl-|hh-)/;
let DL_LICENSE = null;
const isMapOnly = s => MAP_ONLY_SRCS.has(s.src) || s.lic === 'permiso-escrito' || MAP_ONLY_ID_RE.test(String(s.id));
const downloadable = () => DATA.filter(s => !isMapOnly(s));   // las descargas GeoJSON/KML no incluyen placas de socios
// v63: respaldo si lite.json no está disponible (como en v62, la carga completa sigue adelante). Las placas de socios se localizan
// por el índice data/v38/ids/ y se leen de sus teselas en el orden original (ix); nunca se piden sus archivos de origen.
const MAP_ONLY_NSHARD = 64;   // = NSHARD de tests/v38/split.py (lo comprueba tests/respaldo-lite-check.py)
async function mapOnlyWithoutLite(){
  const shards = await Promise.all(Array.from({length: MAP_ONLY_NSHARD}, (_, k) => v38Json('data/v38/ids/' + String(k).padStart(2, '0') + '.json')));
  const want = new Set(), tileIds = new Set();
  for (const sh of shards) for (const id of Object.keys(sh)) if (MAP_ONLY_ID_RE.test(id)){ want.add(id); tileIds.add(sh[id]); }
  if (!want.size) throw new Error('data/v38/ids: sin placas de socios');
  const tiles = await Promise.all([...tileIds].map(i => v38Json('data/v38/tiles/t' + String(i).padStart(4, '0') + '.json')));
  const found = new Map();
  for (const t of tiles){ const k = t.stones.length; t.added.forEach((s, i) => { if (want.has(String(s.id)) && MAP_ONLY_SRCS.has(s.src)) found.set(t.ix[k + i], s); }); }
  if (found.size !== want.size) throw new Error('data/v38: faltan placas de socios en las teselas');
  const lists = {};
  for (const key of MAP_ONLY_SRCS) lists[key] = [];
  for (const i of [...found.keys()].sort((a, b) => a - b)) lists[found.get(i).src].push(found.get(i));
  return {ov: null, lists};
}
async function mapOnlyFallback(err){
  console.warn('v38 respaldo', err && err.message);
  try { return await mapOnlyWithoutLite(); }
  catch (err2){
    // sin data/v38 utilizable: el mapa abre con data/stones.json y las listas abiertas en vez de quedarse cargando
    console.warn('v38 respaldo: sin placas de socios', err2 && err2.message);
    const lists = {};
    for (const key of MAP_ONLY_SRCS) lists[key] = [];
    return {ov: null, lists};
  }
}
async function mapOnlyStones(){
  let ov;
  try { ov = await v38Json('data/v38/lite.json'); } catch (err) { return mapOnlyFallback(err); }
  const ix = ov && ov.map_only;
  if (!ix || !ix.ranges || !Array.isArray(ix.tiles)) throw new Error('data/v38/lite.json: falta map_only');
  const tiles = await Promise.all(ix.tiles.map(i => v38Json('data/v38/tiles/t' + String(i).padStart(4, '0') + '.json')));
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

async function loadFull(){
  // v38: si veníamos del modo por teselas, se pasa a la carga completa (búsqueda, «Recordar a todos», descargas, enlaces a una placa)
  TILEMODE = false; window.KL_OV = null; RAW.clear(); ALIGN_E.clear(); searchIndexed = false; citiesBuilt = false;
  $('#status').textContent = T('loading');
  // v21+v22: listas municipales abiertas en archivos y licencias aparte (no se mezclan en stones.json / ODbL).
  const addedFiles = [
    ['berlin', 'data/berlin-added-20261121.json'],
    ['koeln', 'data/koeln-added-20261121.json'],
    ['moenchengladbach', 'data/moenchengladbach-added-20261121.json'],
    ['denhaag', 'data/denhaag-added-20261121.json'],
    ['krefeld', 'data/krefeld-added-20261121.json'],
    ['monza', 'data/monza-added-20261121.json'],
    ['viersen', 'data/viersen-added-20261121.json'],
    ['memmingen', 'data/memmingen-added-20261121.json'],
    ['moers', 'data/moers-added-20261121.json'],
    ['grevenbroich', 'data/grevenbroich-added-20261121.json'],
    ['firenze', 'data/firenze-added-20261121.json'],
    ['xanten', 'data/xanten-added-20261121.json'],
    ['dresden', 'data/dresden-added-20261121.json'],
    ['erkrath', 'data/erkrath-added-20261121.json'],
    ['dormagen', 'data/dormagen-added-20261121.json'],
    ['osm47', 'data/osm47-added-20261206.json'],
    ['wd47', 'data/wd47-added-20261206.json'],
    ['leipzig47', 'data/leipzig-added-20261206.json'],
    ['wp47', 'data/wp47-added-20261206.json'],
    ['wpgeo47', 'data/wpgeo47-added-20261206.json'],
    ['essen', 'data/essen-added-20261210.json'],
    ['duisburg', 'data/duisburg-added-20261210.json'],
    ['madrid', 'data/madrid-added-20261210.json'],
    ['muenchen', 'data/muenchen-added-20261213.json'],
    ['wien_sde', 'data/wiensde-added-20261213.json'],
    ['leipzig_ab', 'data/leipzigab-added-20261213.json'],
    ['kiel', 'data/kiel-added-20261216.json'],
    ['wesel', 'data/wesel-added-20261216.json'],
    ['hamburg', 'data/hamburg-added-20261220.json'],
    ['penzberg', 'data/penzberg-added-20261221.json']
  ];
  const pre = (typeof window !== 'undefined' && window.__klPre) || {};
  const fetchJson = u => fetch(u).then(r => { if (!r.ok) throw new Error(u+' '+r.status); return r.json(); });
  const getJson = u => pre[u] ? Promise.resolve(pre[u]).catch(() => fetchJson(u)) : fetchJson(u);
  // v34: los sidecars (fechas en conflicto, fotos añadidas) se piden en paralelo pero NO retrasan el mapa; la ficha y la búsqueda los esperan.
  sidecarsStart();
  const mapOnlyP = mapOnlyStones();
  const [j, mapOnly, ...added] = await Promise.all([getJson('data/stones.json'), mapOnlyP,
    ...addedFiles.map(([key, u]) => MAP_ONLY_SRCS.has(key) ? mapOnlyP.then(m => mapOnlyList(m, key)) : getJson(u))]);
  META = j.meta; DATA = j.stones;
  // misma licencia y atribución de colección mixta que la carga por teselas; la descarga conserva la de data/stones.json
  DL_LICENSE = META.license;
  if (mapOnly.ov){ META.license = mapOnly.ov.meta.license; META.attribution = mapOnly.ov.meta.attribution; }
  const odblLen = j.stones.length;
  const addedCounts = {}, addedMeta = {};
  added.forEach((part, idx) => {
    const key = addedFiles[idx][0];
    const list = (part && Array.isArray(part.stones)) ? part.stones : [];
    for (let i = 0; i < list.length; i++){ list[i]._added = true; DATA.push(list[i]); }
    addedCounts[key] = list.length;
    addedMeta[key] = (part && part.meta) || null;
  });
  META.odbl_count = odblLen;
  META.berlin_count = addedCounts.berlin || 0;
  META.koeln_count = addedCounts.koeln || 0;
  META.v22_new_count = DATA.length - odblLen - META.berlin_count - META.koeln_count;
  META.count = DATA.length;
  META.v21_added = {
    berlin: addedMeta.berlin,
    koeln: addedMeta.koeln,
    records: META.berlin_count + META.koeln_count
  };
  META.v22_added = {
    counts: addedCounts,
    records: DATA.length - odblLen
  };
  // v19: posición de DIBUJO. Si el archivo trae dla/dlo (placa dentro de un edificio de OSM o a menos de 1 m de la fachada), la columna se dibuja ahí
  // (en la acera, hacia la calle); la coordenada de origen queda en sla/slo y es la que usan «Cómo llegar» y las descargas.
  for (const s of DATA){
    if (s.dla != null && s.dlo != null){ s.sla = s.la; s.slo = s.lo; s.la = s.dla; s.lo = s.dlo; }
    byId.set(s.id, s);
  }
  // Pintar la vista general (luz dorada y columnas a0) en cuanto llega el JSON, antes de buildStones().
  POINTS_FC = {type:'FeatureCollection', features: DATA.map(s => ({type:'Feature', properties:{}, geometry:{type:'Point', coordinates:[s.lo, s.la]}}))};
  buildAgg([LEVELS[0]]);
  let agg0 = AGG[0];
  tryAddOverlays();
  await new Promise(r => setTimeout(r, 0));
  buildStones();
  // Sustituir el a0/pts provisional (todo DATA) por VISIBLE, sin los alias.
  buildAgg([LEVELS[0]]);
  agg0 = AGG[0];
  AGG = [agg0];
  if (map && map.getSource('pts')) {
    if (POINTS_FC) map.getSource('pts').setData(POINTS_FC);
    if (map.getSource('a0')) map.getSource('a0').setData(agg0.fc);
    // Añadir a1..a3, luces de casas, clusters y columnas de calle.
    for (const {L, fc} of AGG) {
      if (L.min >= 7.5 && map.getZoom() < 6.5) continue;
      if (map.getSource(L.id)) { map.getSource(L.id).setData(fc); continue; }
      map.addSource(L.id, {type:'geojson', data:fc});
      map.addLayer({id:L.id, type:'fill-extrusion', source:L.id, minzoom:L.min, maxzoom:L.max,
        paint:{'fill-extrusion-color':GOLD, 'fill-extrusion-height':['get','h'], 'fill-extrusion-opacity':0.92, 'fill-extrusion-vertical-gradient':true}});
    }
    if (LIGHTS_FC && !map.getSource('house-lights')) {
      const firstSymbol = (map.getStyle().layers.find(l => l.type === 'symbol') || {}).id;
      map.addSource('house-lights', {type:'geojson', data:LIGHTS_FC, maxzoom:14});
      map.addLayer({id:'house-lights', type:'circle', source:'house-lights', minzoom:4, maxzoom:14.2,
        layout:{visibility: base==='day' ? 'none' : 'visible'},
        paint:{'circle-radius':['interpolate',['linear'],['zoom'],4,1.15,8,2.1,12,3.4,14,5],
               'circle-color':'#ffe2a0',
               'circle-opacity':['interpolate',['linear'],['zoom'],4,0.4,9,0.75,13.5,0.2],
               'circle-blur':0.65, 'circle-pitch-alignment':'map'}}, firstSymbol);
    }
    if (window.KLCols) KLCols.add();
    else if (!map.getSource('stones')) {
      map.addSource('stones',{type:'geojson', data:STONES_FC, maxzoom:16, buffer:16, tolerance:0});
      map.addLayer({id:'stones', type:'fill-extrusion', source:'stones', minzoom:14.6,
        paint:{'fill-extrusion-color':GOLD, 'fill-extrusion-height':COL_H, 'fill-extrusion-opacity':1, 'fill-extrusion-vertical-gradient':true}}, 'sel-glow');
    }
  } else {
    tryAddOverlays();
    if (!map.getSource('pts')) map.once('style.load', tryAddOverlays);
    if (!map.getSource('pts')) requestAnimationFrame(tryAddOverlays);
  }
  if (window.KLImagery) KLImagery.onData();
  $('#status').textContent = T('ready')(fmtNum(DATA.length));
  route();
  document.dispatchEvent(new CustomEvent('kl:data'));   // mapui.js: países, vista inicial con todos los países y clusters
  startAlign();
  // v31: la inscripción escrita en la placa (plaquetext.js) se pide solo al acercarse (zoom >= 19,5), nunca en la carga inicial.
  const wantText = () => { const z0 = narrowScreen ? 19.0 : 19.5; if (map.getZoom() >= z0 && !window.KLPlaqueText && !document.getElementById('kl-plaquetext')) loadPlaqueText(); };
  map.on('zoomend', wantText); map.on('moveend', wantText);
  map.on('zoom', () => { if (map.getZoom() >= 6.5) mountRestAgg(); });
  setTimeout(mountRestAgg, 350);
  setTimeout(ensureSearchIndex, 60);
}

// v29: cada grupo de columnas mira a su calle de OSM y se dispone en 1–2 filas paralelas al bordillo (pipeline/tools/align24.py).
// Solo DIBUJO: data/align-v24.json fija _dla/_dlo/_ang; la/lo registrados, el mapa 2D, «Cómo llegar» y las descargas no cambian.
// Se pide DESPUÉS de montar los cuadros (kl-clu) para no retrasar la carga; los grupos que no están en el archivo se quedan como estaban.
const KLAlign = {ready:false, applied:0, entries:0, skipped:0, file:'data/align-v24.json', off:/[?&]alignoff=1\b/.test(location.search)};
if (typeof window!=='undefined') window.KLAlign = KLAlign;
function applyAlign(j){
  const step = +j.step || COL_STEP, list = Array.isArray(j.g) ? j.g : [];
  let n = 0, skipped = 0;
  for (const e of list){
    const k = e.length - 4;
    // v48: null = hueco de la cuadrícula (casilla de una placa retirada de un grupo que no estaba alineado): ocupa su sitio y no se dibuja,
    // así las placas que quedan siguen exactamente donde estaban en v47.
    const kr = e.slice(4).filter(x => x !== null).length;
    const first = e.slice(4).find(x => x !== null);
    let ok = kr > 0;
    const gi = (byId.get(first)||{})._gi;
    for (let i = 4; ok && i < e.length; i++){ if (e[i] === null) continue; const s = byId.get(e[i]); if (!s || s._aliasOf || s._gi !== gi) ok = false; }
    // Un grupo de la base solo se recoloca si la entrada trae TODAS sus placas visibles (si los datos cambian sin rehacer el archivo, se queda como estaba).
    // v48: una entrada de UNA sola placa solo fija esa placa (no recoloca el grupo), así que vale aunque el grupo tenga más placas:
    // se usa para dejar una placa exactamente donde se dibujaba en v47 cuando su grupo cambió de miembros.
    if (ok && kr > 1 && gi !== undefined && window.KLGroups && KLGroups[gi].g.length !== kr) ok = false;
    if (!ok){ skipped++; continue; }
    const la0 = e[0]/1e7, lo0 = e[1]/1e7, ang = e[2]*Math.PI/1800, cols = e[3];
    const rows = Math.ceil(k/cols)||1, cos = Math.cos(la0*Math.PI/180), cA = Math.cos(ang), sA = Math.sin(ang);
    for (let i = 0; i < k; i++){
      const s = byId.get(e[4+i]);
      if (e[4+i] === null || !s) continue;
      const cx = (i%cols)-(cols-1)/2, cy = Math.floor(i/cols)-(rows-1)/2;
      const east = cx*step*cA - cy*step*sA;
      const north = cx*step*sA + cy*step*cA;
      s._dla = la0 + north/M_LAT;
      s._dlo = lo0 + east/(M_LAT*cos);
      s._ang = ang;
      n++;
    }
  }
  for (const s of DATA) if (s._aliasOf){ const p = byId.get(s._aliasOf); if (p){ s._dla = p._dla; s._dlo = p._dlo; s._ang = p._ang||0; } }
  KLAlign.applied = n; KLAlign.entries = list.length; KLAlign.skipped = skipped;
  if (typeof window !== 'undefined' && window.KLCols){ if (KLCols.relayout) KLCols.relayout(); }
  else if (STONES_FC){
    STONES_FC = {type:'FeatureCollection', features:VISIBLE.map(s => ({type:'Feature', properties:{id:s.id}, geometry:{type:'Polygon', coordinates:square(s._dlo,s._dla,COL_HALF,s._ang)}}))};
    if (map && map.getSource('stones')) map.getSource('stones').setData(STONES_FC);
  }
  if (selected && map) refreshSel();
}
function loadPlaqueText(){
  if (new URLSearchParams(location.search).has('textooff')) return;   // ?textooff=1: placas en blanco como v30
  const v = ((document.querySelector('script[src*="columns.js"]') || {}).src || '').match(/[?&]v=(\d+)/);
  const el = document.createElement('script'); el.id = 'kl-plaquetext'; el.async = true;
  el.src = 'plaquetext.js' + (v ? '?v=' + v[1] : '');
  el.onerror = () => {   // v35 C5: el script no cargó; etiquetas con el nombre en la cara (misma proyección que projectPlaque), sin pedir nada a la red
    if (window.KLPlaqueText) return;
    const FACE_H = 16.42, FACE_M = 0.86;
    const boxOf = () => { let b = document.getElementById('kl-plaque-fb'); if (b) return b;
      b = document.createElement('div'); b.id = 'kl-plaque-fb'; b.style.cssText = 'position:absolute;inset:0;pointer-events:none;z-index:4;overflow:hidden;';
      (map.getCanvasContainer() || map.getContainer()).appendChild(b); return b; };
    const draw = () => { const b = boxOf(); b.innerHTML = '';
      const z0 = (typeof narrowScreen !== 'undefined' && narrowScreen) ? 19.0 : 19.5;
      if (map.getZoom() < z0) return;
      const bs = map.getBounds(), pad = 0.15 + 0.9 * Math.max(0, Math.tan(map.getPitch() * Math.PI / 180));
      const pl = (bs.getEast() - bs.getWest()) * pad, pa = (bs.getNorth() - bs.getSouth()) * pad;
      const w = bs.getWest() - pl, e = bs.getEast() + pl, so = bs.getSouth() - pa, nBound = bs.getNorth() + pa;
      const rows = (typeof VISIBLE !== 'undefined' && VISIBLE.length) ? VISIBLE : DATA; let n = 0;
      const lat0 = map.getCenter().lat;
      const mLo0 = 1/(111320 * Math.cos(lat0 * Math.PI / 180));
      const mid = projectPlaque(map.getCenter().lng, lat0, FACE_H), edge = projectPlaque(map.getCenter().lng + FACE_M * mLo0, lat0, FACE_H);
      const facePx = Math.max(24, Math.round(Math.hypot(edge.x - mid.x, edge.y - mid.y)));
      const fs = Math.max(9, Math.min(22, Math.round(facePx / 5)));
      for (const s of rows){ if (s._aliasOf || s._dla === undefined) continue;
        if (s._dla < so || s._dla > nBound || s._dlo < w || s._dlo > e) continue;
        const name = (s.n || '').toLocaleUpperCase('de-DE'); if (!name) continue;
        const p = projectPlaque(s._dlo, s._dla, FACE_H);
        const el2 = document.createElement('div');
        el2.dataset.id = s.id;
        el2.style.cssText = 'position:absolute;left:'+p.x+'px;top:'+p.y+'px;transform:translate(-50%,-50%);color:#3a2a10;font:700 '+fs+'px/1.15 sans-serif;text-align:center;text-shadow:0 0 4px #d6b25a;white-space:pre-wrap;max-width:'+facePx+'px;box-sizing:border-box;';
        el2.textContent = name; b.appendChild(el2); if (++n >= 60) break; }
    };
    map.on('move', draw); map.on('moveend', draw); draw();
  };
  document.head.appendChild(el);
}
function startAlign(){
  if (KLAlign.off){ KLAlign.ready = true; return; }
  const t0 = Date.now();
  const go = () => fetch(KLAlign.file).then(r => { if (!r.ok) throw new Error(KLAlign.file+' '+r.status); return r.json(); })
    .then(j => { applyAlign(j); }).catch(e => { KLAlign.error = String(e); console.warn('align', e); })
    .finally(() => { KLAlign.ready = true; document.dispatchEvent(new CustomEvent('kl:align')); });
  const wait = () => { if ((map && map.getSource && map.getSource('kl-clu')) || Date.now() - t0 > 15000) go(); else setTimeout(wait, 250); };
  wait();
}

function search(){
  // v38: en modo por teselas se busca en data/v38/search.json (mismos campos y misma puntuación; sin bajar las 75.122 placas)
  if (TILEMODE && !SIDX){ $('#status').textContent = T('loading'); loadSearchIndex().then(search, () => v38Offline()); return; }
  if (!SIDECARS_READY){ sidecarsStart().then(search); return; }   // v34: año de la inscripción como principal también en la lista
  if (!TILEMODE) ensureSearchIndex();
  const q = norm($('#q').value), cq = norm($('#city').value), list = $('#results');
  closeDetail(false);
  if (!q && !cq){ list.innerHTML=''; $('#status').textContent=T('ready')(fmtNum(TILEMODE ? OV.ndata : DATA.length)); return; }
  const qt = q ? q.split(' ') : [], out=[], LIMIT=300;
  for (const s of (TILEMODE ? SIDX : DATA)){
    if (s._aliasOf) continue;
    if (cq && !s._c.startsWith(cq) && !s._c.includes(' '+cq)) continue;
    let score=0, ok=true, minTok=3;
    for (const w of qt){
      let best=0;
      for (const t of s._t){
        if (t===w){best=3;break}
        if (t.startsWith(w)) best=Math.max(best,2);
        else if (w.length>=4 && best<1){ const mx=w.length>=8?2:1; if (lev(w,t,mx)<=mx) best=1; }
      }
      if (!best){ok=false;break} score+=best; if (best<minTok) minTok=best;
    }
    if (ok) out.push([score,s,minTok]);
  }
  const strong = out.filter(x=>x[2]>=2), fuzzyOnly = !strong.length && out.length>0;
  const res = strong.length ? strong : out;
  res.sort((a,b)=>b[0]-a[0] || (a[1].n||'').localeCompare(b[1].n||'','de'));
  const more = res.length>LIMIT, shown = res.slice(0,LIMIT);
  $('#status').textContent = res.length ? T('results')(fmtNum(shown.length),more)+(fuzzyOnly?' '+T('similar'):'') : T('none');
  list.innerHTML = shown.map(([,s])=>`<li><button data-id="${esc(s.id)}"><div class="nm">${esc(s.n||'—')}</div>
    <div class="meta">${esc((()=>{ const by=dateFactValue(s,'birth',s.b).primary; return [plainTxt(s.a)||cityOf(s), by?('* '+plainTxt(by)):''].filter(Boolean).join(' · '); })())}</div></button></li>`).join('');
}

function commonsThumb(f,w){ return 'https://commons.wikimedia.org/wiki/Special:FilePath/'+encodeURIComponent(f.replace(/ /g,'_'))+'?width='+w; }
function commonsPage(f){ return 'https://commons.wikimedia.org/wiki/File:'+encodeURIComponent(f.replace(/ /g,'_')); }
function looksLikeStonePhoto(fn){
  return /stolperstein|stolperschwelle|pietra.?d.?inciampo|struikelsteen|stumble.?stone|pierre.?d.?achoppement|snublestein|snubbelstein|kamen.?u.?tla[cč]ovatele|k[aá]men.?zmizel|stolpersteine/i.test(fn||'');
}
function loadPhotoCredits(){
  if (!PHOTO_CREDITS) PHOTO_CREDITS = fetch('data/photo-credits-v25.json').then(r => r.ok ? r.json() : {credits:{}}).catch(() => ({credits:{}}));
  return PHOTO_CREDITS;
}
function photoCaptionText(fn, credits){
  const rec = (credits && (credits[fn] || credits[fn && fn.replace(/_/g,' ')])) || {};
  return T('photoCredit')(rec.a||'', rec.l||'');
}
function photoHtml(s){
  if (!s.img) return '';   // sin foto: como antes (nada); decisión de Carlos: no se añade «Sin foto todavía»
  // aviso SOLO en las fotos añadidas en v34 cuyo nombre no habla de la placa (las 299); las fotos ya publicadas no cambian
  const flag = (s._imgAdded && !looksLikeStonePhoto(s.img)) ? `<p class="photo-warn" role="note">${esc(T('photoNotStone'))}</p>` : '';
  return `<figure class="photo" id="photoSlot">${flag}<a href="${commonsPage(s.img)}" target="_blank" rel="noopener noreferrer"><img loading="lazy" src="${commonsThumb(s.img,480)}" alt="${esc(s.n||'')}"></a><figcaption><a href="${commonsPage(s.img)}" target="_blank" rel="noopener noreferrer">${esc(T('photo'))}</a></figcaption></figure>`;
}
function paintPhotoCredit(s){
  if (!s || !s.img) return Promise.resolve();
  return loadPhotoCredits().then(pack => {
    const fig = document.querySelector('#detail figure.photo figcaption');
    if (!fig || selected !== s.id) return;
    const credits = (pack && pack.credits) || pack || {};
    const rec = credits[s.img] || credits[s.img.replace(/_/g,' ')];
    if (!rec || (!rec.a && !rec.l)) return;   // sin crédito en Commons (p. ej. las 680 cuyo archivo ya no existe): el pie queda como antes
    const txt = photoCaptionText(s.img, credits);
    fig.innerHTML = `<a href="${commonsPage(s.img)}" target="_blank" rel="noopener noreferrer">${esc(txt)}</a>`;
  }).catch(() => {});
}
function wpUrl(v){ if (/^https?:\/\//i.test(String(v||''))) return String(v); const m=/^([a-z-]+):(.+)$/.exec(v); return m?`https://${m[1]}.wikipedia.org/wiki/${encodeURIComponent(m[2].replace(/ /g,'_'))}`:''; }
function osmUrl(s){ return /^[nw]\d+$/.test(s.id)?`https://www.openstreetmap.org/${s.id[0]==='n'?'node':'way'}/${s.id.slice(1)}`:''; }

const ANON_NAME = /\b(sinto|sinti|sintiza|romni|rommni|roma|rom|unbekannt\w*|anonym\w*|namenlos\w*)\b|^\s*n\.?\s*n\.?\s*$/i;
function isAnonStone(s){ const n=(s.n||'').trim(); return !n || n.length<3 || ANON_NAME.test(n); }
function citySlug(city){
  let s = (city||'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[^\x00-\x7F]/g,'') // eslint-disable-line no-control-regex -- quita todo lo que no es ASCII (deliberado);
  s = s.replace(/[^a-zA-Z0-9]+/g,'-').replace(/^-+|-+$/g,'').toLowerCase();
  return s.slice(0,80) || 'sin-lugar';
}
let bioManifest = null, bioPacks = {};
function loadManifest(){
  if (!bioManifest) bioManifest = fetch('data/bio/manifest.json').then(r => r.ok ? r.json() : {files:[]}).catch(() => ({files:[]}));
  return bioManifest;
}
function loadCityPack(slug){
  if (!bioPacks[slug]) bioPacks[slug] = fetch('data/bio/'+slug+'.json').then(r => r.ok ? r.json() : {}).catch(() => ({}));
  return bioPacks[slug];
}
async function recordFor(s){
  const man = await loadManifest();
  const slug = citySlug(cityOf(s) || 'sin-lugar');
  if (!(man.files||[]).includes(slug)) return null;
  const pack = await loadCityPack(slug);
  return pack[s.id] || null;
}
function extLink(href, label){
  return `<li><a href="${esc(href)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a></li>`;
}
function sourceSearchLabel(it){
  const fn = I18N[lang] && I18N[lang][it.key];
  if (typeof fn === 'function') return fn(it.q || '');
  return T(it.key);
}
function sourceSearchItems(s, rec, opts){
  const items = [];
  const add = (href, label) => { if (href && label) items.push(extLink(href, label)); };
  const list = (typeof KLSourceLinks !== 'undefined' && KLSourceLinks.sourceSearchList)
    ? KLSourceLinks.sourceSearchList(s, rec, lang, Object.assign({anon: isAnonStone(s)}, opts||{}))
    : [];
  const seen = new Set();
  list.forEach(it => { if (!seen.has(it.href)){ seen.add(it.href); add(it.href, sourceSearchLabel(it)); } });
  const links = (rec && rec.links) || {};
  const safe = (typeof KLSourceLinks !== 'undefined' && KLSourceLinks.safeUrl) ? KLSourceLinks.safeUrl : (u => /^https?:\/\//i.test(String(u||'')) ? String(u) : '');
  (links.describedAt||[]).forEach(u0 => { const u=safe(u0); if (!u || seen.has(u)) return; seen.add(u); let h=u; try{h=new URL(u).hostname.replace(/^www\./,'')}catch(e){} add(u, T('describedAt')+' · '+h); });
  // OpenStreetMap and Wikidata are NOT repeated here: they are in «Fuentes de esta ficha» (their data is used, under ODbL/CC0).
  sourceSearchItems.lastKeys = list.map(it => it.key);
  return items;
}
function renderSourceSearch(s, rec, opts){
  const box = document.getElementById('sourceSearch');
  if (!box) return;
  const items = sourceSearchItems(s, rec, opts);
  const keys = sourceSearchItems.lastKeys || [];
  const scope = keys.some(k => /^(yv|gb)/.test(k)) ? ` ${T('scopeNote')}` : '';
  box.innerHTML = (items.length ? `<ul class="links">${items.join('')}</ul>` : '') + `<p class="note">${T('researchNote')}${scope}</p>`;
}
function archiveItems(s, rec){ return sourceSearchItems(s, rec); }
function paintStory(s, rec){
  const slot = $('#storySlot'); if (!slot || selected !== s.id) return;
  const dates = $('#inscDates');
  const insc = rec && rec.insc;
  if (dates){
    const bits = [];
    // v33: trozos de la inscripción (data/bio) sin marcado (<br />, &#8218;…) y en una sola línea; los datos no cambian
    if (insc && insc.birth) bits.push(T('born')+': '+plainTxt(insc.birth));
    if (insc && insc.deportation) bits.push(plainTxt(insc.deportation));
    if (insc && insc.death) bits.push(plainTxt(insc.death));
    if (bits.length){ dates.hidden = false; dates.innerHTML = esc(bits.join(' · '))+' <span class="src-tag">'+esc(T('perInscription'))+'</span>'; }
    else dates.hidden = true;
  }
  const anon = isAnonStone(s);
  const parts = [];
  const links = (rec && rec.links) || {};
  const official = links.berlin || links.hamburg || links.bremen;
  if (rec && rec.wp && rec.wp.text){
    const w = rec.wp;
    parts.push(`<div class="section-t">${T('story')}</div>`);
    parts.push(`<div class="story">${esc(KLDedupe.cleanMarkup(w.text))}</div>`);
    parts.push(`<p class="cite">${esc(T('wpCite'))} <a href="${esc(w.permalink)}" target="_blank" rel="noopener noreferrer">${esc(w.title)}</a>, ${esc(T('wpRev'))} ${esc(w.revid)}. <a href="${esc(w.authors)}" target="_blank" rel="noopener noreferrer">${esc(T('wpAuthors'))}</a>. <a href="${esc(w.licenseUrl)}" target="_blank" rel="noopener noreferrer">${esc(w.license)}</a>.</p>`);
  } else if (anon) {
    parts.push(`<p class="help">${esc(T('anonNote'))}</p>`);
  } else if (!official) {
    parts.push(`<p class="help">${esc(T('noStory'))} <a href="#contribuir" id="contrib">${esc(T('helpUs'))}</a></p>`);
  }
  slot.innerHTML = parts.join('');
  renderSourceSearch(s, rec);
  const c = $('#contrib');
  if (c) c.onclick = e => { e.preventDefault(); $('#contribNote').textContent = T('contribNote'); $('#contribDlg').showModal(); };
}
function loadStory(s){
  const slot = $('#storySlot');
  if (slot) slot.innerHTML = '<p class="story-wait">…</p>';
  return recordFor(s).then(async rec => {
    if (rec && rec.wp && !rec.wp.text){
      try {
        const t = await fetch('data/bio/text/'+encodeURIComponent(s.id)+'.json');
        if (t.ok) rec.wp.text = (await t.json()).text;
      } catch (e) {}
    }
    paintStory(s, rec);
  }).catch(() => paintStory(s, null));
}
function hostLinks(urls){ return urls.filter(u=>/^https:\/\//i.test(u)).map(u=>{ let h=u; try{h=new URL(u).hostname.replace(/^www\./,'')}catch(e){} return `<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(h)}</a>`; }).join(', '); }
// v19: las fuentes discrepan sobre la dirección (campo disc de data/stones.json): aviso visible en la ficha, con enlaces
// v33: texto de datos para mostrar en una línea, sin marcado HTML/wiki (KLDedupe.inscInline); los datos no cambian
function plainTxt(t){ return t == null || t === '' ? '' : (window.KLDedupe && KLDedupe.inscInline ? KLDedupe.inscInline(t) : String(t)); }
function discHtml(s){
  const d = s.disc; if (!d || !d.alt) return '';
  const osm = osmUrl(s) ? [osmUrl(s)] : [];
  return `<div class="disc" role="note"><strong>${esc(T('discTitle'))}.</strong> ${esc(T('discBody')(plainTxt(s.a), plainTxt(d.alt)))}`+
    `<br>${esc(T('discAlt')(plainTxt(d.alt)))} ${hostLinks(d.alt_src||[])}`+
    `<br>${esc(T('discMain')(plainTxt(s.a)))} ${hostLinks([...osm, ...(d.main_src||[])])}</div>`;
}
// v34: sidecars de v25-data, cargados aparte (no cuentan en la carga inicial).
// - data/date-conflicts-v25.json: la fecha de la inscripción es la principal; la otra se muestra como «otra fuente».
// - data/photos-added-v25.json: 1.621 fotos legales de Commons para placas SIN foto (nunca sustituyen una img existente);
//   299 cuyo nombre de archivo no habla de la placa llevan un aviso visible (decisión de Carlos, 24-11-2026 19:10).
// - Las 680 fotos ya publicadas cuyo archivo ya no está en Commons se dejan como están (decisión de Carlos).
let SIDECARS = null, SIDECARS_READY = false;
function sidecarsStart(){
  if (SIDECARS) return SIDECARS;
  const get = u => fetch(u).then(r => r.ok ? r.json() : null).catch(() => null);
  SIDECARS = Promise.all([get('data/date-conflicts-v25.json'), get('data/photos-added-v25.json')]).then(async ([dc, ph]) => {
    DATE_CONFLICTS = (dc && dc.conflicts) || {};
    ADDED_PHOTOS = (ph && ph.photos) || {};
    while (!VISIBLE.length && !TILEMODE) await new Promise(r => setTimeout(r, 50));   // v38: en modo teselas se aplica al llegar cada tesela   // tras la fusión de duplicados: no cambia qué registro es el principal
    applyAddedPhotos();
    SIDECARS_READY = true;
  });
  return SIDECARS;
}
function applyAddedPhotos(){
  // Solo si el registro no tiene img; si el registro es un alias fusionado (dedupe), la foto pasa a su principal si este no tiene.
  for (const s of DATA){
    const f = ADDED_PHOTOS[s.id]; if (!f || s.img) continue;
    s.img = f; s._imgAdded = true;
    if (s._aliasOf){ const p = byId.get(s._aliasOf); if (p && !p.img){ p.img = f; p._imgAdded = true; } }
  }
}
function dateFactValue(s, field, structured){
  const conf = (DATE_CONFLICTS[s.id] || {})[field];
  if (!conf) return {primary: structured, note: ''};
  if (conf.ambiguous && !conf.insc) return {primary: structured, note: ''};
  const primary = conf.insc || structured;
  const note = (conf.other && conf.other_src) ? T('otherSource')(conf.other, conf.other_src) : '';
  return {primary: primary, note: note};
}
function openStone(id, fromMap){
  if (TILEMODE && !byId.has(id)){   // v38: primero su tesela
    // v52: en un enlace #s= en frío, las fechas, la foto, la historia y el índice de biografías se piden A LA VEZ que la tesela
    // (antes, uno tras otro: la ficha quedaba incompleta «…» más de un segundo después de abrirse; caso Q44430510)
    loadManifest(); sidecarsStart();
    ensureStone(id).then(ok => {
      if (!ok) return;
      const s0 = byId.get(id), p0 = s0 && s0._aliasOf ? (byId.get(s0._aliasOf) || s0) : s0;
      if (p0){ recordFor(p0).catch(() => null); if (p0.img || ADDED_PHOTOS[p0.id]) loadPhotoCredits(); }
      openStone(id, fromMap);
    });
    return;
  }
  if (!SIDECARS_READY){ sidecarsStart().then(() => openStone(id, fromMap)); return; }   // v34: nunca se elige la fecha en silencio
  let s = byId.get(id); if (!s) return;
  if (s._aliasOf) s = byId.get(s._aliasOf) || s;
  if (document.body.classList.contains('vigil-on')) stopVigil();
  selected = s.id; refreshSel();
  const targetZoom = 17.6;
  if (!fromMap || map.getZoom() < 16.5)
    map.flyTo({center:[s._dlo,s._dla], zoom:targetZoom, pitch:58, offset:(window.KLUI && KLUI.offset) ? KLUI.offset() : [0, 60], bearing: map.getBearing() || -20, duration: reduceMotion ? 0 : 3200, essential:true, curve:1.5});
  map.once('moveend', refreshSel);
  history.replaceState(null,'','#s='+encodeURIComponent(id));
  // Merged records (same person, e.g. a second stone or a second Wikidata item): show every distinct inscription.
  const inscSeen = new Set(), inscList = [];
  for (const r of [s, ...(s._also||[])]){ if (!r.i) continue; const t = KLDedupe.inscDisplay(r.i), k = KLDedupe.fold(t).replace(/[^a-z0-9]+/g,''); if (!inscSeen.has(k)){ inscSeen.add(k); inscList.push(t); } }
  const insc = inscList.map(t => esc(t).replace(/\s*\|\s*/g,'\n').split(/\n/).filter(Boolean).join('<br>')).join('</div><div class="brassplate">');
  const bShow = dateFactValue(s, 'birth', s.b), dShow = dateFactValue(s, 'death', s.d);
  const facts=[[T('address'),s.a,''],[T('place'),cityOf(s)+(s.cd&&!s.c?' '+T('derived'):''),''],[T('country'),countryLabel(s),''],[T('district'),s.sub,''],[T('born'),bShow.primary,bShow.note],[T('died'),dShow.primary,dShow.note],[T('laid'),s.laid,''],[T('posLabel'),s.gm?T(/^commons/.test(s.gm)?'posApproxPhoto':'posApprox'):'',''],[T('type'),s.kind==='stolperschwelle'?T('threshold'):'','',]]
    .filter(x=>x[1]).map(([k,v,note])=>`<dt>${esc(k)}</dt><dd>${esc(plainTxt(v))}${note?` <span class="src-tag">${esc(plainTxt(note))}</span>`:''}</dd>`).join('');
  const bio=[]; (s.w||[]).filter(u=>/^https?:\/\//i.test(String(u||''))).forEach(u=>{ let h=u; try{h=new URL(u).hostname.replace(/^www\./,'')}catch(e){} bio.push(`<li><a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(h)}</a></li>`); });
  if (s.wp) bio.push(`<li><a href="${esc(wpUrl(s.wp))}" target="_blank" rel="noopener noreferrer">Wikipedia: ${esc(s.wp.replace(/^[a-z]+:/,''))}</a></li>`);
  if (s.desc) bio.unshift(`<li>${esc(plainTxt(s.desc))}</li>`);
  const recs = [s, ...(s._also||[])];
  const src=[]; const seenSrc=new Set();
  for (const r of recs){ const u=osmUrl(r); if (u && !seenSrc.has(u)){ seenSrc.add(u); src.push(`<li><a href="${u}" target="_blank" rel="noopener noreferrer">OpenStreetMap</a></li>`); } }
  for (const r of recs){ if (r.wd && !seenSrc.has('wd:'+r.wd)){ seenSrc.add('wd:'+r.wd); src.push(`<li><a href="https://www.wikidata.org/wiki/${esc(r.wd)}" target="_blank" rel="noopener noreferrer">Wikidata ${esc(r.wd)}</a></li>`); } }
  for (const r of recs){ if (r.p && !seenSrc.has('p:'+r.p)){ seenSrc.add('p:'+r.p); src.push(`<li><a href="https://www.wikidata.org/wiki/${esc(r.p)}" target="_blank" rel="noopener noreferrer">Wikidata (persona/Person) ${esc(r.p)}</a></li>`); } }
  for (const r of recs){
    const am = ADDED_SOURCE_META[r.src];
    if (am){
      if (!seenSrc.has('od:'+r.src)){
        seenSrc.add('od:'+r.src);
        src.push(`<li><a href="${esc(am.url)}" target="_blank" rel="noopener noreferrer">${esc(am.label)}</a></li>`);
      }
      if (r.lb && /^https?:\/\//i.test(String(r.lb)) && !seenSrc.has('lb:'+r.lb)){
        seenSrc.add('lb:'+r.lb);
        const lbTxt = am.lbLabel ? T(am.lbLabel) : (am.lbName || am.label);
        src.push(`<li><a href="${esc(r.lb)}" target="_blank" rel="noopener noreferrer">${esc(lbTxt)}</a></li>`);
      }
    }
  }
  const photo = photoHtml(s);
  const d = $('#detail');
  d.innerHTML = `${detailCloseHtml()}
    <h2>${esc(s._n||s.n||'—')}</h2><p class="place">${esc([plainTxt(s.a), s.a&&s.a.includes(cityOf(s))?'':cityOf(s), countryLabel(s)].filter(Boolean).join(', '))}</p>
    ${discHtml(s)}
    <p class="dates" id="inscDates" hidden></p>
    <div class="section-t">${T('inscription')}</div>
    ${insc?`<div class="brassplate">${insc}</div>`:`<p class="note">${T('noinsc')}</p>`}
    ${photo}
    <dl class="facts">${facts}</dl>
    <div class="actions">
      <button id="share">${T('share')}</button>
      <a href="https://www.google.com/maps/dir/?api=1&destination=${s.sla ?? s.la},${s.slo ?? s.lo}" target="_blank" rel="noopener noreferrer">${T('directions')}</a>
      <a href="https://www.openstreetmap.org/directions?to=${s.sla ?? s.la}%2C${s.slo ?? s.lo}#map=19/${s.sla ?? s.la}/${s.slo ?? s.lo}" target="_blank" rel="noopener noreferrer">${T('osmDir')}</a>
    </div>
    <div id="storySlot"><p class="story-wait">…</p></div>
    ${bio.length?`<div class="section-t">${T('bio')}</div><ul class="links">${bio.join('')}</ul>`:''}
    <div class="section-t">${T('research')}</div>
    <div id="sourceSearch"></div>
    <div class="section-t">${T('sources')}</div><ul class="links">${src.join('')}</ul>
    <p class="note">${T('attribution')}</p>`;
  $('#results').hidden = true; d.hidden = false; d.scrollTop = 0;
  $('#back').onclick = ()=>closeDetail(true);
  $('#share').onclick = e=>{ navigator.clipboard?.writeText(location.href); e.target.textContent=T('copied'); };
  renderSourceSearch(s, null);
  // v52: data-ready="1" en #detail cuando la historia, las fechas de la inscripción y el pie de la foto ya están pintados
  d.dataset.ready = '0';
  Promise.all([loadStory(s), paintPhotoCredit(s)]).then(() => { if (selected === s.id) d.dataset.ready = '1'; });
  if (window.KLMejoras) KLMejoras.onDetail(s);   // v47: retrato (P18) y «volver a la ruta»
  if (window.KLUI && typeof KLUI.setPanel === 'function') KLUI.setPanel(true);
}

function bindMapRotateGestures(){
  if (!map) return;
  // Pellizco: lo sigue haciendo MapLibre. El giro con dos dedos lo hacemos aquí
  // (MapLibre ya lo trae, pero lo apagamos para no girar dos veces).
  if (map.touchZoomRotate){
    map.touchZoomRotate.enable();
    if (typeof map.touchZoomRotate.disableRotation === 'function') map.touchZoomRotate.disableRotation();
    // El pellizco y el giro los hacemos nosotros (un solo gesto de dos dedos). Si MapLibre también
    // aplicara el zoom, en un teléfono se duplicaría; por eso se apaga solo el zoom táctil suyo.
    if (map.touchZoomRotate._touchZoom && typeof map.touchZoomRotate._touchZoom.disable === 'function') map.touchZoomRotate._touchZoom.disable();
  }
  const el = map.getCanvasContainer();
  const ang = (a, b) => Math.atan2(b.y - a.y, b.x - a.x);
  const dist = (a, b) => Math.hypot(b.x - a.x, b.y - a.y);
  const pts = e => Array.from(e.touches || []).map(t => ({id:t.identifier, x:t.clientX, y:t.clientY}));
  let twist = null;
  el.addEventListener('touchstart', e => {
    const ts = pts(e);
    if (ts.length === 2) twist = {a:ts[0], b:ts[1], bearing:map.getBearing(), ang:ang(ts[0], ts[1]), zoom:map.getZoom(), dist:dist(ts[0], ts[1]) || 1};
    else twist = null;
  }, {passive:true});
  el.addEventListener('touchmove', e => {
    if (!twist || (e.touches && e.touches.length !== 2)) return;
    const ts = pts(e);
    const a = ts.find(t => t.id === twist.a.id) || ts[0];
    const b = ts.find(t => t.id === twist.b.id) || ts[1];
    const d = dist(a, b);
    // MapLibre: el rumbo crece en sentido antihorario (90 = este arriba). Un giro de dedos horario debe bajar el rumbo para que el mapa siga los dedos (como TwoFingersTouchRotateHandler).
    const next = {bearing: twist.bearing - (ang(a, b) - twist.ang) * 180 / Math.PI};
    if (d > 0 && twist.dist > 0) next.zoom = twist.zoom + Math.log2(d / twist.dist);
    map.jumpTo(next);
  }, {passive:true});
  el.addEventListener('touchend', e => { if (!e.touches || e.touches.length !== 2) twist = null; }, {passive:true});
  el.addEventListener('touchcancel', () => { twist = null; }, {passive:true});

  // Safari / macOS: el trackpad manda gesturestart/gesturechange (rotación y escala).
  // En iOS esas mismas señas llegan junto al toque; no las usamos ahí para no girar dos veces.
  const desktop = !window.matchMedia || matchMedia('(hover: hover) and (pointer: fine)').matches;
  if (desktop){
    let gBear = 0, gZoom = 0;
    el.addEventListener('gesturestart', e => {
      e.preventDefault();
      gBear = map.getBearing(); gZoom = map.getZoom();
    }, {passive:false});
    el.addEventListener('gesturechange', e => {
      e.preventDefault();
      const next = {bearing: gBear + (typeof e.rotation === 'number' ? e.rotation : 0)};
      if (typeof e.scale === 'number' && e.scale > 0) next.zoom = gZoom + Math.log2(e.scale);
      map.jumpTo(next);
    }, {passive:false});
  }

  // Chrome / Linux / Windows: el trackpad no manda un giro nativo. Un desliz horizontal de dos
  // dedos (rueda con |deltaX| dominante, deltaMode píxel, sin Ctrl) gira el rumbo; no hace falta Mayús.
  // Un desliz vertical sigue como hasta ahora (MapLibre). El pellizco sigue siendo rueda+Ctrl.
  // Si el desliz horizontal desplazaba el mapa, ahora gira. La rueda vertical del ratón no se toca.
  const YAW_PER_PX = 0.3;
  el.addEventListener('wheel', e => {
    if (e.ctrlKey || e.metaKey) return;
    if (e.deltaMode !== 0) return;
    const dx = e.deltaX, dy = e.deltaY;
    if (!(Math.abs(dx) > Math.abs(dy)) || Math.abs(dx) < 0.5) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    map.setBearing(map.getBearing() - dx * YAW_PER_PX);
  }, {passive:false, capture:true});
}

function isRotateClick(e){
  const o = e && e.originalEvent;
  if (!o) return false;
  if (typeof o.button === 'number' && o.button !== 0) return true;   // botón derecho/medio: giro o menú, no abrir/cerrar
  if (o.ctrlKey || o.metaKey) return true;                         // Ctrl+arrastre gira el mapa en el escritorio
  return false;
}
function stoneClickLayers(){
  const ids = ['stones', 'stone-dots', 'stones-grooves'];
  for (let i = 1; i <= 8; i++) ids.push('stones-' + i);
  return ids.filter(id => map.getLayer(id));
}
function canonicalStoneId(id){
  let s = byId.get(id); if (!s) return id;
  if (s._aliasOf) s = byId.get(s._aliasOf) || s;
  return s.id;
}
function clickStone(id){
  if (id == null) return;
  if (selected && canonicalStoneId(id) === selected && $('#detail') && !$('#detail').hidden){
    closeDetail(true);
    return;
  }
  openStone(id, true);
}
// v53: la X de cerrar (#back) ya no se pinta dentro de #detail. Es un único botón fijo en la cabecera
// .detail-head de index.html, hermana de #detail dentro de .side: fila superior que no se desplaza, con el cuerpo
// de la ficha (#detail, flex:1; overflow:auto) debajo. Así nunca hay dos #back y cada repintado de #detail deja
// intacto el botón (y el onclick que le asigna cada vista). El nombre accesible sigue el idioma (data-i18n-aria).
function detailCloseHtml(){ return ''; }
function closeDetail(restore){
  const wasOpen = $('#detail') && !$('#detail').hidden;
  $('#detail').hidden = true; $('#results').hidden = false;
  selected = null; if (map) refreshSel();
  const hideStoneTip = () => {
    if (window.KLCols && typeof KLCols.hideTip === 'function') KLCols.hideTip();
    else { const tip = $('#stoneTip'); if (tip) tip.hidden = true; }
  };
  hideStoneTip();
  requestAnimationFrame(() => { if (!selected) hideStoneTip(); });
  if (restore) history.replaceState(null,'',location.pathname+location.search);
  if (wasOpen && window.KLUI && typeof KLUI.setPanel === 'function') KLUI.setPanel(false);
  if (wasOpen && window.KLUI && typeof KLUI.focusAfterClose === 'function') KLUI.focusAfterClose();
}
function route(fromHash){
  const m = /#s=([^&]+)/.exec(location.hash);
  if (m && (TILEMODE || byId.has(decodeURIComponent(m[1])))) { openStone(decodeURIComponent(m[1])); return; }   // v38: en modo teselas openStone baja la tesela
  if (fromHash && $('#detail') && !$('#detail').hidden) { closeDetail(false); return; }
  const p = new URLSearchParams(location.search);
  if (p.get('q')){ $('#q').value = p.get('q'); search(); }
  if (p.get('vigil')) startVigil();
}

/* ---------- "Recordar a todos": calm remembrance tour ---------- */
let vigil = {on:false, paused:false, stop:0, timers:[], names:[], ni:0};
function vclear(){ vigil.timers.forEach(clearTimeout); vigil.timers=[]; clearInterval(vigil.nameTimer); map.stop(); }
function startVigil(){
  if (TILEMODE){ ensureFull().then(startVigil); return; }
  if (!DATA.length) return;
  ensureSearchIndex();
  closeDetail(true);
  vigil.on = true; vigil.paused = false; vigil.stop = -1;
  document.body.classList.add('vigil-on'); $('#vigil').hidden = false;
  $('#vigilCount').textContent = T('vigilCount')(fmtNum(DATA.length));
  $('#vigilText').textContent = T('vigilText');
  $('#vigilPause').textContent = T('pause');
  setTimeout(()=>map.resize(), 50);
  overview();
}
function overview(){
  vclear(); $('#vigilPlace').textContent=''; showNames(DATA.map(s=>s.id));
  map.flyTo({center:[10.45,51.0], zoom:window.innerWidth<760?4.9:5.5, pitch:55, bearing:-20, duration: reduceMotion?0:6000, essential:true});
  if (reduceMotion) return;
  vigil.timers.push(setTimeout(()=>{ rotate(40, 24000); vigil.timers.push(setTimeout(nextStop, 25000)); }, 6200));
}
function rotate(deg, ms){ map.easeTo({bearing: map.getBearing()+deg, duration: ms, easing: t=>t, essential:true}); }
function nextStop(){
  if (!vigil.on || vigil.paused) return;
  vigil.stop++;
  const tour = CITY_STATS.slice(0, 10);
  // v48 (auditoría): pausa durante la vista general y «Seguir» dejaba stop en -1 → tour[-1] no existe (TypeError): se vuelve a la vista general
  if (vigil.stop < 0 || vigil.stop >= tour.length){ vigil.stop=-1; overview(); return; }
  const [city, o] = tour[vigil.stop];
  // centre on the densest small cell of that city (real stone positions only)
  const cells = new Map();
  for (const id of o.ids){ const s=byId.get(id); const k=Math.floor(s.la/0.003)+':'+Math.floor(s.lo/0.0048); const c=cells.get(k)||cells.set(k,{n:0,la:0,lo:0}).get(k); c.n++; c.la+=s._dla; c.lo+=s._dlo; }
  const best = [...cells.values()].sort((a,b)=>b.n-a.n)[0];
  vclear();
  $('#vigilPlace').textContent = T('vigilPlace')(city, fmtNum(o.n));
  showNames(o.ids);
  map.flyTo({center:[best.lo/best.n, best.la/best.n], zoom:16.4, pitch:64, bearing: map.getBearing()+30, duration:9000, curve:1.6, essential:true});
  vigil.timers.push(setTimeout(()=>{ rotate(35, 22000); vigil.timers.push(setTimeout(nextStop, 23000)); }, 9200));
}
function showNames(ids){
  const el = $('#vigilNames'); const pool = ids.slice();
  for (let i=pool.length-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)); [pool[i],pool[j]]=[pool[j],pool[i]]; }
  let i = 0;
  const step = ()=>{ if (vigil.paused) return; const s = byId.get(pool[i++ % pool.length]); if (!s) return; el.style.opacity=0;   // v48: id ausente (modo teselas) → se salta, sin TypeError
    setTimeout(()=>{ el.textContent = (s.n||'') + (s.b ? ' · ' + String(s.b).slice(0,4) : ''); el.style.opacity=1; }, 1200); };
  step(); vigil.nameTimer = setInterval(step, 4200);
}
function stopVigil(){
  vigil.on=false; vclear(); document.body.classList.remove('vigil-on'); $('#vigil').hidden = true; setTimeout(()=>map.resize(), 50);
}
$('#remember').onclick = ()=> vigil.on ? stopVigil() : startVigil();
$('#vigilExit').onclick = stopVigil;
$('#vigilPause').onclick = e=>{
  vigil.paused = !vigil.paused; e.target.textContent = vigil.paused ? T('resume') : T('pause');
  if (vigil.paused) { vigil.timers.forEach(clearTimeout); vigil.timers=[]; map.stop(); }
  else { vigil.stop--; nextStop(); }
};

/* ---------- wiring ---------- */
let tmr; const debounced=()=>{clearTimeout(tmr); tmr=setTimeout(search,180);};
$('#q').addEventListener('focus',ensureSearchIndex,{once:true}); $('#city').addEventListener('focus',ensureSearchIndex,{once:true});
$('#q').addEventListener('input',debounced); $('#city').addEventListener('input',debounced);
$('#results').addEventListener('click',e=>{const b=e.target.closest('button[data-id]'); if(b) openStone(b.dataset.id);});
document.querySelectorAll('.lang button').forEach(b=>b.onclick=()=>{lang=b.dataset.lang; localStorage.setItem('lang',lang); applyI18n(); if (window.KLImagery) KLImagery.refresh(); if(selected) openStone(selected,true); else search();});
document.querySelectorAll('.basemaps button[data-base]').forEach(b=>b.onclick=()=>setBase(b.dataset.base));
$('#aboutLink').onclick=e=>{e.preventDefault(); paintOffSave(); $('#aboutBody').innerHTML=T('aboutHtml')({...META,count:fmtNum(META.count||DATA.length),odbl_count:fmtNum(META.odbl_count||0),berlin_count:fmtNum(META.berlin_count||0),koeln_count:fmtNum(META.koeln_count||0),v22_count:fmtNum(META.v22_new_count||0)})+T('privacyHtml')(typeof KLCounter!=='undefined' && KLCounter.isOn())+'<p>'+T('legalLinksHtml')+'</p>'; $('#about').showModal();};
window.addEventListener('hashchange', () => route(true));
function stoneProps(s){
  return {id:s.id, name:s.n||'', inscription:s.i||'', address:s.a||'', city:s.c||'', city_derived:s.cd||'', country:s.cc||'DE',
    district:s.sub||'', birth:s.b||'', death:s.d||'', laid:s.laid||'', wikidata:s.wd||'', person:s.p||''};
}
function downloadText(name, mime, text){
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], {type:mime}));
  a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2500);
}
// v38: «Guardar el mapa para usarlo sin conexión» (opcional, solo si la persona lo pide): baja resumen, búsqueda, ids y todas las teselas
// a una caché propia de esta versión (el service worker la conserva hasta la próxima versión y la usa sin conexión).
const OFF_VER = (((document.querySelector('script[src*="app3d.js"]') || {}).src || '').match(/[?&]v=(\d+)/) || [])[1] || '0';
const OFF_CACHE = 'kauffmann-offline-v' + OFF_VER;
function paintOffSave(){
  const b = $('#offSave'); if (!b) return;
  b.textContent = T('offSave')(OV && OV.offline_mb ? String(OV.offline_mb).replace('.', lang === 'en' ? '.' : ',') : '8');
  b.hidden = window.__klTiled !== true;
  let saved = false; try { saved = localStorage.getItem('kauffmann.offline') === OFF_CACHE; } catch (e) {}
  if (saved && !$('#offStatus').textContent) $('#offStatus').textContent = T('offDone');
}
$('#offSave').onclick = async () => {
  const st = $('#offStatus'), btn = $('#offSave');
  if (!('caches' in window) || !('serviceWorker' in navigator)) { st.textContent = T('offNoSW'); return; }
  btn.disabled = true;
  try {
    const ov = OV || await v38Json('data/v38/lite.json');
    const urls = ['data/v38/lite.json', 'data/v38/points.json', 'data/v38/search.json'];
    for (let k = 0; k < ov.nshard; k++) urls.push('data/v38/ids/' + String(k).padStart(2, '0') + '.json');
    ov.tiles.forEach((t, i) => urls.push('data/v38/tiles/t' + String(i).padStart(4, '0') + '.json'));
    // v47: «Este día» (12 meses), rutas a pie y retratos también sin conexión (~1 MB)
    for (let m = 1; m <= 12; m++) urls.push('data/v47/dias/' + String(m).padStart(2, '0') + '.json');
    urls.push('data/v47/rutas-hamburg.json', 'data/v47/retratos.json');
    const c = await caches.open(OFF_CACHE);
    let done = 0, fail = 0, next = 0;
    st.textContent = T('offSaving')(0, urls.length);
    const worker = async () => {
      while (next < urls.length){
        const u = new URL(urls[next++], location.href).href;
        try { const r = await fetch(u, {cache:'no-cache'}); if (!r.ok) throw new Error(r.status); await c.put(u, r); } catch (e) { fail++; }
        done++; if (done % 25 === 0 || done === urls.length) st.textContent = T('offSaving')(done, urls.length);
      }
    };
    await Promise.all([worker(), worker(), worker(), worker(), worker(), worker()]);
    if (fail) { st.textContent = T('offFail'); }
    else { st.textContent = T('offDone'); try { localStorage.setItem('kauffmann.offline', OFF_CACHE); } catch (e) {} }
  } catch (e) { st.textContent = T('offFail'); }
  btn.disabled = false;
};
$('#dlGeo').onclick = function dlGeoClick(){
  if (TILEMODE){ ensureFull().then(dlGeoClick); return; }
  if (!DATA.length) return;
  const fc = {type:'FeatureCollection', name:'stolpersteine_germany', license: DL_LICENSE || META.license,
    features: downloadable().map(s => ({type:'Feature', geometry:{type:'Point', coordinates:[s.slo ?? s.lo, s.sla ?? s.la]}, properties:stoneProps(s)}))};
  downloadText('stolpersteine_germany.geojson', 'application/geo+json', JSON.stringify(fc));
};
$('#dlKml').onclick = function dlKmlClick(){
  if (TILEMODE){ ensureFull().then(dlKmlClick); return; }
  if (!DATA.length) return;
  const xe = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const parts = ['<?xml version="1.0" encoding="UTF-8"?>','<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>Stolpersteine in Europa (Deutschland, Niederlande, Frankreich, Österreich, Norwegen, Tschechien, Italien, Spanien, Belgien, Luxemburg, Ungarn, Litauen, Schweiz, Polen, Slowakei, Jersey, Kroatien, Dänemark, Guernsey, Finnland, Andorra, Irland, Schweden, Lettland, Rumänien, Vereinigtes Königreich und Liechtenstein)</name>'];
  for (const s of downloadable()) {
    const p = stoneProps(s);
    const desc = [p.address, p.city, p.birth && ('* '+p.birth), p.death && ('† '+p.death), p.inscription].filter(Boolean).join(' · ');
    parts.push('<Placemark><name>'+xe(p.name)+'</name><description>'+xe(desc)+'</description><Point><coordinates>'+(s.slo ?? s.lo)+','+(s.sla ?? s.la)+',0</coordinates></Point></Placemark>');
  }
  parts.push('</Document></kml>');
  downloadText('stolpersteine_germany.kml', 'application/vnd.google-earth.kml+xml', parts.join('\n'));
};

const INTRO = {
  es:[
    {k:'Lista Kauffmann', t:'Cada placa, cada nombre, cada historia.', b:'Nunca olvidar.', c:'Continuar'},
    {k:'Lista Kauffmann', t:'Una columna, una persona.', b:'Cada columna dorada está frente a la casa donde alguien vivió. No es un edificio de entonces: es el memorial, hoy.', c:'Continuar'},
    {k:'Lista Kauffmann', t:'1945 y hoy, solo con fotografías reales.', b:'Donde hay una ortofoto oficial abierta, el mapa la muestra al acercarse. La fotografía de 1945, solo en Bremerhaven, donde está verificada. En las demás ciudades lo decimos con claridad.', c:'Entrar en el mapa'}
  ],
  de:[
    {k:'Kauffmann-Liste', t:'Jede Platte, jeder Name, jede Geschichte.', b:'Nie vergessen.', c:'Weiter'},
    {k:'Kauffmann-Liste', t:'Eine Säule, ein Mensch.', b:'Jede goldene Säule steht vor dem Haus, in dem jemand lebte. Sie ist kein Gebäude von damals: sie ist das Mahnmal, heute.', c:'Weiter'},
    {k:'Kauffmann-Liste', t:'1945 und heute, nur mit echten Fotografien.', b:'Wo ein amtliches offenes Orthophoto vorliegt, zeigt die Karte es beim Hineinzoomen. Das Luftbild von 1945 nur in Bremerhaven, wo es geprüft ist. Für die anderen Städte sagen wir das klar.', c:'Karte öffnen'}
  ],
  en:[
    {k:'Kauffmann List', t:'Every plaque, every name, every story.', b:'Never forget.', c:'Continue'},
    {k:'Kauffmann List', t:'One column, one person.', b:'Each golden column stands in front of the home where someone lived. It is not a building from that time: it is the memorial, today.', c:'Continue'},
    {k:'Kauffmann List', t:'1945 and today, only real photographs.', b:'Where an official open orthophoto exists, the map shows it as you zoom in. The 1945 aerial photograph only in Bremerhaven, where it is verified. For every other city we say so plainly.', c:'Enter the map'}
  ]
};
let introOn = false, introStep = 0, introSpin = 0;
function introSteps(){ return INTRO[lang] || INTRO.es; }
function paintIntro(){
  const s = introSteps()[introStep];
  $('#introTitle').textContent = s.t;
  $('#introBody').textContent = s.b;
  $('#introNext').textContent = s.c;
  document.querySelector('.intro-kicker').textContent = s.k;
  $('#introSkip').textContent = lang==='de' ? 'Überspringen' : lang==='en' ? 'Skip' : 'Omitir';
  const dots = $('#introDots');
  dots.replaceChildren();
  introSteps().forEach((_, i) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', String(i+1));
    if (i===introStep) b.setAttribute('aria-current','true');
    b.onclick = () => { introStep = i; paintIntro(); };
    dots.append(b);
  });
}
function spinIntro(){
  if (!introOn || reduceMotion) return;
  clearTimeout(introSpin);
  map.easeTo({bearing: map.getBearing()+10, duration:9000, easing:t=>t, essential:true});
  introSpin = setTimeout(spinIntro, 9000);
}
function armGlobe(){
  try { map.setProjection({type:'globe'}); } catch (e) { console.warn('globe', e); }
  try { map.getCanvas().style.background = 'transparent'; map.getContainer().style.background = '#070b14'; } catch (e) {}
  try { map.setSky({'sky-color':'#070b14','horizon-color':'#163056','fog-color':'#070b14','atmosphere-blend':0.85,'sky-horizon-blend':0.35,'horizon-fog-blend':0.4,'fog-ground-blend':0.2}); } catch (e) {}
  map.jumpTo({center:[10, 22], zoom: narrowScreen ? 0.85 : 1.05, pitch:0, bearing:-20});
}
function openIntro(){
  introOn = true; introStep = 0;
  document.documentElement.classList.remove('intro-skip');
  paintIntro();
  setTimeout(() => map.resize(), 40);
  const go = () => { armGlobe(); spinIntro(); };
  if (map.isStyleLoaded()) go(); else map.once('style.load', go);
}
function closeIntro(fly){
  introOn = false; clearTimeout(introSpin); map.stop();
  try { localStorage.setItem('kauffmann.introSeen','1'); } catch (e) {}
  document.documentElement.classList.add('intro-skip');
  setTimeout(() => map.resize(), 40);
  if (!fly) {
    try { map.setProjection({type:'mercator'}); } catch (e) {}
    map.jumpTo(Object.assign({center:[6.5,50.2], zoom:narrowScreen?3.7:4.8, pitch:narrowScreen?40:50, bearing:0}, (window.KLUI && KLUI.home) ? KLUI.home() : {}));
    return;
  }
  const dur = reduceMotion ? 0 : 5200;
  map.flyTo(Object.assign({center:[6.5, 50.2], zoom:narrowScreen?3.7:4.8, pitch:narrowScreen?40:50, bearing:0}, (window.KLUI && KLUI.home) ? KLUI.home() : {}, {duration:dur, essential:true, curve:1.4}));
  const toMerc = () => { try { map.setProjection({type:'mercator'}); } catch (e) {} };
  if (dur === 0) toMerc(); else map.once('moveend', toMerc);
}
$('#introSkip').onclick = () => closeIntro(false);
$('#introNext').onclick = () => {
  if (introStep < introSteps().length - 1) { introStep++; paintIntro(); return; }
  closeIntro(true);
};
$('#replayIntro').onclick = () => openIntro();

applyI18n();
try {
  initMap();
  KLImagery.init({
    getMap: () => map,
    getData: () => DATA,
    getLang: () => lang,
    reduce: () => reduceMotion,
    buildings: setBuildingsVisible,
    markHoy: () => { if (!baseAllowed('hoy')) return; base = 'hoy'; localStorage.setItem('base','hoy'); paintBaseButtons(); },
    needNightStyle: () => ensureVectorStyle(() => KLImagery.onStyle())
  });
  load();
  if (shouldIntro()) openIntro();
}
catch(e){ console.error(e); document.documentElement.classList.add('intro-skip'); $('#nogl').hidden=false; $('#nogl').innerHTML=T('nogl'); }

