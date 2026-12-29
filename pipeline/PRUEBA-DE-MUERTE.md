# Prueba de muerte en la persecución (v63)

Nadie figura como \`died_in_persecution\` solo por tener un ID institucional (Gedenkbuch, Yad Vashem, USHMM, Arolsen, holocaust.cz…) ni solo por haber muerto entre 1933 y 1945. La prueba de cada persona está en \`pipeline/lamparas_evidence.json\` y se publica en \`fate_basis\`. Sin prueba válida, \`fate\` es \`unknown\`. Datos de Wikidata consultados el 2026-12-29.

## Wikidata (lamparas_cc0)

Si hay fecha de muerte, debe estar entre 1933 y el 1945-05-08. «1945» y «1945-05» se admiten porque no indican un día posterior. Se usa la primera prueba disponible:

1. \`wikidata_victim_role\`: P2868 = Q5883980 (víctima del Holocausto, definida en Wikidata como «person killed…»), Q113980000 (víctima de la eutanasia nazi) o Q111510085 (víctima del Porajmos).
2. \`wikidata_death_event\`: P793 = Q105070530 (murió en el Holocausto) o Q5883980.
3. \`wikidata_manner_of_death\` / \`wikidata_cause_of_death\`: P1196 o P509 específica: Q100159 (euthanasia), Q142314817 (homicidal gassing), Q152081 (concentration camp), Q153813 (extermination camp), Q25391961 (gas chamber), Q2763 (The Holocaust), Q29472029 (mort en déportation), Q314979 (Bernburg Euthanasia Centre), Q379693 (deportation), Q41397 (genocide), Q5883980 (Holocaust victim), Q750215 (mass murder).
4. \`wikidata_place_of_death\`: P20 en un campo o gueto. Tipos: Q104901283 (euthanasia centre in Nazi Germany), Q124126697 (Jewish ghetto), Q152081 (concentration camp), Q153813 (extermination camp), Q1719244 (subcamp), Q2466233 (U-Verlagerung), Q2583015 (ghetto in Nazi-occupied Europe), Q2935245 (concentration camp in France), Q328468 (Nazi concentration camp), Q55118208 (internment Camp for Romani people). Lugares concretos: Q132677971 (Theresienstadt concentration camp), Q152081 (concentration camp), Q153813 (extermination camp), Q318861 (Theresienstadt Small Fortress), Q3490678 (Kobylisy Shooting Range), Q3492840 (Zmievskaya Balka). Los campos de internamiento, trabajo o tránsito genéricos cuentan solo si su nombre o descripción los sitúa en el nazismo o la Segunda Guerra Mundial. Se excluyen el campo de posguerra de Terezín y el gueto de Shanghái. Una ciudad (Łódź, Oświęcim, Terezín…) no cuenta.
5. Manera o causa violenta genérica más una señal de víctima: Q12363003 (decapitation by guillotine), Q132781 (torture), Q132821 (murder), Q149086 (homicide), Q15747939 (execution by shooting), Q175111 (hanging to death), Q204933 (decapitation), Q2140674 (gunshot wound), Q216169 (execution by firing squad), Q2717573 (extra-judicial killing), Q3966286 (execution), Q4676786 (deliberate murder), Q73153647 (murder victim), Q8454 (capital punishment).
6. \`wikidata_description_killed\`: la descripción dice que la persona fue asesinada, ejecutada o murió en el Holocausto, en un campo o gueto, o a manos de los nazis.
7. \`death_date+victim_signal\`: fecha de muerte en el intervalo más una señal de víctima.

Señal de víctima: P2868 = Q1397808 (resistance fighter), Q1719325 (prisoner of a Nazi concentration camp), Q2026714 (victim of the Nazi regime), Q217105 (political prisoner), Q6498826 (martyr), Q73169841 (torture victim); P2632 en un campo o gueto (o en Oranjehotel, Rodgau-Dieburg, SS Donau, campo de Westerbork); P793/P1344 de tipo Q140668840 (deportation of jews from Norway), Q379693 (deportation), Q494497 (Nazi roundup), Q61927259 (Holocaust train journey), Q6983405 (Nazi crime), o Q108857066 (execution on February 2, 1943, of ten men from Haarlem and Velsen), Q111450545 (Novemberpogrome 1938 in Osnabrück), Q112029888 (persecution of Jews in the Nazi era), Q117571 (Porajmos), Q152081 (concentration camp), Q160161 (Warsaw Ghetto Uprising), Q1623144 (1938 expulsion of Polish Jews from Germany), Q1668049 (internment), Q17986818 (imprisonment at Auschwitz concentration camp), Q2763 (The Holocaust), Q450260 (Schutzhaft), Q48136 (persecution of Jews), Q4997775 (Bunker Tragedy), Q5023193 (death march), Q7039209 (Ninth Fort massacres of November 1941), Q718858 (persecution of homosexuals in Nazi Germany); o una descripción de víctima del Holocausto o del nazismo, preso, deportado, resistente o mártir. Los ID institucionales nunca son señal.

Excepción: si la descripción solo dice «Homosexual Nazi victim» o «prisoner of a Nazi regime» y ninguna dice víctima del Holocausto, el rol Q5883980 vale solo como señal de víctima.

## Retiradas y cuarentena

- \`pipeline/suppressed.json\` (motivos en \`pipeline/retiradas-motivos-v63.json\`): supervivientes confirmados (P2868 = Q12409870 o descripción de superviviente en cualquier idioma, sin contradicción) y perpetradores, nazis y colaboradores confirmados tras revisión manual.
- \`pipeline/quarantine/\`: fuera del mapa y de api/v1 hasta revisión manual. Incluye muertes posteriores al 1945-05-08; señales de supervivencia que contradicen una señal de víctima mortal o una muerte hasta el 1945-05-08; afiliación nazi, fascista o a la Wehrmacht en personas presas en campos o marcadas como víctimas; e indicios de vida en posguerra (registros de la StB, liberación de un campo, juicios de posguerra, campo de internamiento de posguerra de Terezín).
- La cuarentena se aplica en el build, en \`validate\`, en los generadores \`tools/lamparas_*.py\` y en \`tests/suppressed-propagation-check.py\`. \`python3 tools/lamparas_v52.py --depurar\` la aplica sobre los datos actuales sin mover lámparas.
- \`pipeline/lamparas_restauradas.json\`: personas devueltas al mapa con prueba explícita.

## CDEC y WO2

- CDEC (\`cdec_non_survivor\`): cada ficha del LOD de «I nomi della Shoah Italiana» tiene tipo «vittima della Shoah» y \`shoahSurvivor=false\`, el campo con el que CDEC distingue a las víctimas mortales de los supervivientes. Se excluyen además los eventos con «sopravv» y las muertes desde 1946.
- WO2 (\`wo2_victim_dataset:<conjunto>\`): WO2 Personen en general no prueba persecución. La prueba es por persona: \`picom:deceased=true\`, fecha de muerte 1933–1945 y pertenencia a uno de los conjuntos de víctimas de la Shoah (Joods Monument, Westerbork, Kazerne Dossin…) o de campos y prisiones nazis. Se excluye el conjunto \`collaboratie\` y, en el grupo de campos, los conjuntos militares y de bombardeos. Antes del 1940-05-10 solo valen Joods Monument y los campos alemanes ya existentes.
- En estas dos fuentes no se aplica el corte del 1945-05-08, porque son registros curados de víctimas. La prueba \`tests/prueba-muerte-check.py\` las distingue por fuente: cada una admite solo su propia clase de prueba, y la de WO2 debe nombrar un conjunto de la lista cerrada.

## Efecto en el mapa y en la API

- 342 lámparas de Wikidata pasan de died_in_persecution a unknown (249 con fecha y 93 sin fecha). Siguen en el mapa y en api/v1: las que no tienen fecha nacieron en 1916 o antes, así que possibly_living() no las excluye. En total quedan 2.537 lámparas de Wikidata con unknown.
- 803 lámparas sin fecha que antes eran unknown tienen ahora prueba explícita.
- 11 lámparas de WO2 pasan a unknown y siguen en el mapa y en la API.
- Salen del mapa y de la API 203 retiradas y 388 enviadas a cuarentena. Otras 82 retiradas ya estaban en cuarentena.
- Vuelven 72 personas desde la cuarentena.
- Lámparas de Wikidata: 112.347 → 111.828. Ciudades: 4.206 → 4.159. api/v1: 334.632 → 334.107 (cc0: 141.344 → 140.819).
