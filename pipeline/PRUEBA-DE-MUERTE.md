# Prueba de muerte en la persecución (v63)

Principio: en caso de duda, `unknown` o cuarentena. Nadie figura como `died_in_persecution` solo por tener un ID institucional (Gedenkbuch, Yad Vashem, USHMM, Arolsen, holocaust.cz…) ni solo por haber muerto entre 1933 y 1945, aunque además tenga una señal de víctima. La prueba de cada persona está en `pipeline/lamparas_evidence.json` y se publica en `fate_basis`. Sin prueba válida, `fate` es `unknown`.

## Generador reproducible

`pipeline/prueba_muerte/` contiene todo lo necesario:

- `listas.json`: listas cerradas de Q-ids y de conjuntos WO2. No se infiere nada por tipo o subclase al validar.
- `reglas.py`: reglas de prueba y validación (`valid`), usada por el adaptador, el build y las pruebas.
- `generar.py`: clasificación y generación. `python3 -m pipeline.prueba_muerte.generar` reescribe `lamparas_evidence.json`; con `--check` verifica que reproduce la evidencia, las retiradas, la cuarentena, las restauradas y las lámparas del mapa.
- `instantanea.json.gz`: datos de Wikidata del 2026-12-29 con las redirecciones resueltas, reducidos a los valores de las listas y a las descripciones que activan algún patrón; CDEC no supervivientes; conjuntos WO2 por persona fallecida.
- `decisiones.json`: decisiones manuales con su motivo.

`tests/prueba-muerte-check.py` fija la huella sha256 de `listas.json`: cambiar una lista exige actualizar la prueba.

## Wikidata (lamparas_cc0)

Si hay fecha de muerte, debe estar entre 1933 y el 1945-05-08. «1945» y «1945-05» se admiten porque no indican un día posterior. Se usa la primera prueba disponible:

1. `wikidata_victim_role`: P2868 = Q5883980 (Holocaust victim), Q111510085 (Porajmos victim), Q113980000 (Nazi euthanasia victim).
2. `wikidata_death_event`: P793 = Q5883980 (Holocaust victim), Q105070530 (perished in the Holocaust).
3. `wikidata_manner_of_death` / `wikidata_cause_of_death` específica: P1196 o P509 = Q2763 (The Holocaust), Q41397 (genocide), Q152081 (concentration camp), Q153813 (extermination camp), Q314979 (Bernburg Euthanasia Centre), Q750215 (mass murder), Q5883980 (Holocaust victim), Q25391961 (gas chamber), Q29472029 (mort en déportation), Q142314817 (homicidal gassing).
4. `wikidata_place_of_death`: P20 en uno de los 166 campos, guetos y lugares de ejecución de `listas.json` → `campos`. Una ciudad no cuenta. Se retiró la desambiguación Q132677971.
5. Manera o causa violenta genérica (Q8454 (capital punishment), Q132781 (torture), Q132821 (murder), Q149086 (homicide), Q175111 (hanging to death), Q204933 (decapitation), Q216169 (execution by firing squad), Q2717573 (extra-judicial killing), Q3966286 (execution), Q4676786 (deliberate murder), Q12363003 (decapitation by guillotine), Q15747939 (execution by shooting), Q73153647 (murder victim)) más una señal de víctima.
6. `wikidata_description_killed:<idioma>`: la descripción (en, de, cs, nl, fr, it, pl, es) dice que la persona fue asesinada o murió en el Holocausto, en un campo o gueto, o a manos de los nazis. No vale si menciona a un familiar ni con una manera de muerte incompatible (Q678146 (bombardment), Q2380335 (airstrike), Q3739104 (natural causes), Q17912683 (aerial bombing), Q18663901 (death in battle), Q21142718 (accidental death)).

La antigua regla 7 (`death_date+victim_signal`) ya no existe: esas fichas son `unknown`.

Señal de víctima (solo para la regla 5): P2868 = Q1719325 (prisoner of a Nazi concentration camp), Q2026714 (victim of the Nazi regime); P2632 en uno de los lugares de `campos`; P793 = Q2763 (The Holocaust), Q117571 (Porajmos), Q160161 (Warsaw Ghetto Uprising), Q450260 (Schutzhaft), Q675228 (Vel' d'Hiv Roundup), Q718858 (persecution of homosexuals in Nazi Germany), Q5023193 (death march), Q7039209 (Ninth Fort massacres of November 1941), Q17986818 (imprisonment at Auschwitz concentration camp), Q61927259 (Holocaust train journey), Q106450243 (Deportations from Brunswick), Q108857066 (execution on February 2, 1943, of ten men from Haarlem and Velsen), Q111450545 (Novemberpogrome 1938 in Osnabrück), Q112029888 (persecution of Jews in the Nazi era), Q140676875 (Transport Donau from Oslo, Oslo, Norway to Auschwitz Birkenau, Extermination Camp, Poland on 26/11/1942). P1344, las descripciones y los ID institucionales no son señal.

Si la descripción solo dice «Homosexual Nazi victim» o «prisoner of a Nazi regime» y ninguna dice víctima del Holocausto, las reglas 1 y 2 no se aplican y el rol vale solo como señal.

Excepción posterior al 8 de mayo (`wikidata_1945_victim_role`, `wikidata_1945_place_of_death`): lámpara del mapa original con fecha de muerte en 1945 posterior al 8 de mayo, todas sus fechas de Wikidata en 1945, sin motivo de duda, y rol de la regla 1 o lugar de la regla 4.

## Retiradas, cuarentena y restauraciones

- `pipeline/suppressed.json` (motivos en `pipeline/retiradas-motivos-v63.json`): supervivientes confirmados (P2868 = Q12409870 o descripción de superviviente, sin contradicción) y los casos manuales de `decisiones.json`.
- `pipeline/quarantine/`: fuera del mapa y de api/v1 hasta revisión manual. Los dos archivos son obligatorios; si falta uno, fallan el build y las pruebas. Motivos: supervivencia contradictoria; afiliación o colaboración (Q7320 (Nazi Party), Q38791 (Hitler Youth), Q44687 (Schutzstaffel), Q128781 (Wehrmacht), Q135010 (war crime), Q150793 (Sturmabteilung), Q153626 (Waffen-SS), Q161112 (Obersturmführer), Q444116 (WWII Axis collaboration in France), Q650203 (Deutsches Jungvolk), Q701923 (German Army), Q844787 (Organization of Ukrainian Nationalists), Q1450567 (National Fascist Community), Q1801712 (Lamprechtshausener NS-Putsch), Q2070956 (Carpathian Sich), Q4335770 (Organization of Ukrainian Nationalists (Banderite)), Q17856046 (member of the Reichstag of Nazi Germany)) o una mención de colaboración en la descripción, aplicada igual a todos; muerte anterior a 1933; indicios de posguerra (registros StB, liberación de un campo, juicios, partido de posguerra, campo de internamiento de posguerra de Terezín); redirección a una persona que ya está en el mapa; muerte posterior al 1945-05-08 sin la excepción.
- La cuarentena se aplica en el build, en `validate`, en los generadores `tools/lamparas_*.py` y en `tests/suppressed-propagation-check.py`. `--depurar` en `tools/lamparas_v52.py` y `tools/lamparas_wo2.py` la aplica sin mover lámparas.
- `pipeline/lamparas_restauradas.json`: `restaurada_v62` (revisadas en la primera ronda, con prueba); `restaurada_v62_corroborada` (reglas 1–4 y corroboración independiente: muerte en un campo, transporte de deportación en P793/P1344 o muerte violenta); `restaurada_retirada` (reglas 1–4; el build descarta la fecha de muerte obsoleta de la caché SPARQL, que Wikidata ya había retirado); `restaurada_1945` (excepción anterior).

## Fichas cc0 `murdered`

Vienen de `wikidata_holocaust_victims` con base `wikidata_manner_of_death`. El build las pasa a `unknown` si la fecha queda fuera de 1933 … 1945-05-08 o si tienen rol de superviviente. La prueba rechaza cualquier otra base de `murdered` o `died_in_persecution` en cc0 y cualquier `field_sources` ajeno.

## CDEC y WO2

- CDEC (`cdec_non_survivor`): cada ficha del LOD de «I nomi della Shoah Italiana» tiene tipo «vittima della Shoah» y `shoahSurvivor=false`, el campo con el que CDEC distingue a las víctimas mortales de los supervivientes. Se excluyen además los eventos con «sopravv» y las muertes desde 1946.
- WO2 (`wo2_victim_dataset:<conjunto>`): `picom:deceased=true`, fecha de muerte 1933–1945 y pertenencia a uno de estos conjuntos: `joods_monument`, `personen_kamp_westerbork`, `joden_bergenbelsen`, `kazerne_dossin`, `kinderen_loods24`, `kamp_theresienstadt`, `romaensinti`, `kindertransporten_kampvught`, `razzia_amsterdam`, `transporten_cosel`, `joodse_invalide`, `centraal_israelitisch_weeshuis`, `kamp_amersfoort`, `its_amersfoort`, `kamp_neuengamme`, `its_vught`, `crowdsourcing_vught`, `kamp_sachsenhausen`, `kamp_sachsenhausenreinie`, `kamp_buchenwaldits`, `kzgedenkstatte_buchenwald`, `kzgedenkstatte_dachau`, `kamp_dachau`, `kampdachau_verzetsmuseum`, `kamp_ravensbruck`, `kzgedenkstatte_mittelbaudora`, `gedenkboek_mauthausen`, `doodenboeken_oranjehotel`, `personen_oranjehotel`, `razzia_putten`, `razzia_merwede`, `cap_arcona`, `herdenkingsstenen_amersfoort`, `kamp_erika`, `kamp_stmichielsgestel`.
- Conjuntos retirados por no ser estrictamente de víctimas: `anne_frank_stichting`, `joodse_raadkleur`, `struikelstenen_achttiensept`, `kamp_schoorl`.
- Conjuntos que excluyen la prueba en todos los casos (colaboración, militares, bombardeos): `collaboratie`, `verlieslijst_mei_1940_nimh`, `interneringskaarten_knil`, `krijgsgevangen_fukuoka`, `bombardement_rotterdam`, `bombardement_blauwburgwal`, `oorlogsvliegers_nimh`, `gedenkteken_luchtvarenden`, `koopvaardij_nimh`.
- Antes del 1940-05-10 solo valen: `gedenkboek_mauthausen`, `joods_monument`, `kamp_buchenwaldits`, `kamp_dachau`, `kamp_ravensbruck`, `kamp_sachsenhausen`, `kamp_sachsenhausenreinie`, `kampdachau_verzetsmuseum`, `kzgedenkstatte_buchenwald`, `kzgedenkstatte_dachau`.
- En estas dos fuentes no se aplica el corte del 1945-05-08, porque son registros curados de víctimas.

## Cifras de esta revisión (frente a ae221b072)

`unknown` cuenta aquí las lámparas sin prueba propia; tras el merge algunas toman el destino de `wikidata_holocaust_victims`.

- Lámparas de Wikidata: 111.828 → 112.116. Con prueba: 109.287 → 108.679. `unknown`: 2.541 → 3.437. Ciudades: 4.159 → 4.160.
- Lámparas de WO2: 106.212 → 106.208. Con prueba: 106.201 → 105.871. `unknown`: 11 → 337.
- Retiradas: 330 → 332. Cuarentena: 1.157 → 871. Restauradas acumuladas: 72 → 380.

## Ajustes tras la tercera auditoría (frente a ce50a1613)

Solo datos, sin cambiar reglas. Las decisiones manuales van en `decisiones.json` → `manual` y por eso figuran en la categoría `indicio_posguerra`; el motivo real está en `reason`. Las correcciones constan en `correcciones_auditoria_3`.

- Lámparas de Wikidata: 112.116 → 112.112. Con prueba: 108.679 → 108.675. `unknown`: 3.437. Ciudades: 4.160 → 4.158.
- Lámparas de WO2: 106.208. Con prueba: 105.871 → 105.872. `unknown`: 337 → 336.
- Retiradas: 332 → 333 (Q104219603, duplicado; su lámpara pasa a Q95127038). Cuarentena: 871 → 875.
- Q1120847 vuelve al mapa. No se suma a `lamparas_restauradas.json` (380), porque el generador solo registra ahí los grupos previstos.
