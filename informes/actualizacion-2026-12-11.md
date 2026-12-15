# Actualización de Stolpersteine · 2026-12-11

Solo fuentes libres (OSM ODbL, Wikidata CC0, Wikipedia CC BY-SA, portales municipales con licencia abierta). Commit solo local; nada publicado.

## Totales

- Placas en el mapa: **101.491** (101.490 visibles)
- Base `origin/main`: 101.305 · retiradas en la limpieza: 1.572 · altas nuevas: 1.758

### Altas por fuente

| Fuente | Altas |
|---|---:|
| wp47 | 770 |
| osm47 | 596 |
| wpgeo47 | 199 |
| berlin | 115 |
| madrid | 47 |
| essen | 26 |
| duisburg | 10 |
| wd47 | 6 |

### Altas por país

| País | Altas |
|---|---:|
| NL | 682 |
| CZ | 638 |
| DE | 205 |
| AT | 62 |
| ES | 58 |
| HR | 40 |
| FR | 25 |
| BE | 15 |
| NO | 10 |
| IT | 6 |
| DK | 5 |
| BA | 4 |
| HU | 3 |
| PL | 3 |
| CH | 2 |

### Ciudades con más altas

| Ciudad | País | Altas |
|---|---|---:|
| ? | CZ | 624 |
| Amsterdam | NL | 535 |
| Berlin | DE | 114 |
| Madrid | ES | 46 |
| Zagreb | HR | 30 |
| Essen | DE | 25 |
| ? | DE | 22 |
| ? | NL | 18 |
| Rotterdam-Noord | NL | 14 |
| Lille | FR | 11 |
| Groningen | NL | 9 |
| Duisburg | DE | 9 |
| ? | BE | 8 |
| Pekela | NL | 8 |
| ? | HR | 7 |
| Beek | NL | 7 |
| Emmen | NL | 7 |
| Enschede | NL | 7 |
| Meppel | NL | 7 |
| (Wandtafel) | AT | 6 |

### Mapa completo por país (top 20)

| País | Placas |
|---|---:|
| DE | 79.159 |
| NL | 11.294 |
| CZ | 2.609 |
| IT | 2.202 |
| AT | 1.605 |
| FR | 1.271 |
| BE | 706 |
| NO | 700 |
| ES | 593 |
| HU | 531 |
| LU | 146 |
| SK | 130 |
| PL | 96 |
| SI | 90 |
| DK | 83 |
| LT | 74 |
| CH | 61 |
| HR | 57 |
| JE | 20 |
| UA | 10 |

### Mapa completo por fuente

| Fuente | Placas |
|---|---:|
| osm+wd | 29.415 |
| osm | 21.149 |
| wd | 20.326 |
| wp47 | 15.337 |
| wpgeo47 | 11.427 |
| koeln | 1.248 |
| osm47 | 823 |
| berlin | 386 |
| denhaag | 306 |
| krefeld | 173 |
| moenchengladbach | 170 |
| monza | 162 |
| viersen | 122 |
| wd47 | 107 |
| firenze | 95 |
| moers | 50 |
| madrid | 46 |
| xanten | 43 |
| grevenbroich | 35 |
| essen | 25 |
| leipzig47 | 21 |
| duisburg | 9 |
| memmingen | 7 |
| erkrath | 4 |
| dresden | 3 |
| dormagen | 2 |

## Limpieza (marcado, nada borrado en silencio)

- Registros retirados del mapa (guardados íntegros con su motivo en `_v48/limpieza/retiradas-*.json`): 1.583 — duplicado 1.420, nodo vacío 93, otro 56, registro de grupo 14
- marcados como no-persona (se quedan, marcados): 303 (`_v48/limpieza/no-persona.csv`)
- pares dudosos revisados (no se tocan): 159 (`_v48/limpieza/duplicados.csv`)
- nombres corregidos (grupos, nombres duplicados, URLs genid de Wikidata): 206 (`_v48/limpieza/cambios-nombre.csv`)
- pares parecidos revisados como personas/piedras distintas: 243 (`tools/revisados-distintos.csv`)

### Candidatos descartados por ya estar en el mapa (dedupe)

| Fuente | nuevas | ya estaban |
|---|---:|---:|
| osm | 0 | 4 |
| osmrec | 0 | 1.240 |
| wd | 0 | 233 |
| opendata | 0 | 11 |
| wp | 1 | 10 |
| wpgeo | 2 | 7 |
| wpcorr | 1 | 0 |
| wdgeo | 39 | 741 |

## Auditorías

- **A · recuento independiente: APROBADO** — actual 101.491, balance base−retiradas+altas comprobado
- **B · duplicados difusos: APROBADO** — 101.491 registros, 243 pares candidatos, 243 revisados distintos, 0 sin revisar
- **C · cotejo con la fuente: APROBADO** — muestra 120 de 1.758 altas (semilla 20261210), verificadas 120

## Tiempos de carga

- overview (puntos, 412x915 gzip 4G 20 Mbps CPU×2): 1437 ms (límite 8500)
- overlays: 3115 ms (límite 11500)
- FCP: 188 ms
- DCL: 1129 ms
- zoom de calle: 5 ms / 1097 ms
- datos: 101.488 placas
- prueba: tests/v23-ux-and-perf-check.py, contador bloqueado; log informes/perf-2026-12-11.log

## Para fundaciones y ciudades

`colaboracion/para-fundaciones.csv`: 2.428 filas. no_en_lista_de_la_ciudad 1.196, variante_de_nombre 521, problema_de_datos 458, posible_doble_registro 234, permiso_necesario 19

## Fuentes que necesitan permiso (no importadas)

| Fuente | Lugar | Piedras declaradas | Contacto |
|---|---|---|---|
| stolpersteine.app | Amsterdam, NL | 4.910 piedras en 1.641 direcciones (stolpersteine.app) | info@stolpersteine.app |
| stolpersteine-amsterdam.nl | Amsterdam, NL | no declarado | formulario de contacto del sitio |
| Struikelstenen Eindhoven | Eindhoven, NL | 235 | formulario de contacto del sitio |
| stolpersteine-hamburg.de | Hamburg, DE | «mehrere tausend» (sin cifra) | kontakt@stolpersteine-hamburg.de |
| Initiative Stolpersteine Frankfurt am Main e.V. | Frankfurt am Main, DE | no declarado | info@stolpersteine-frankfurt.de |
| Stolpersteine Bremen (Erinnern für die Zukunft e.V.) | Bremen, DE | 853 | info@erinnernfuerdiezukunft.de |
| Landeshauptstadt Hannover | Hannover, DE | 521 (julio 2026) | ZeitZentrum Zivilcourage (página citada) |
| Stadt Leipzig | Leipzig, DE | «más de 570 en 202 lugares» | info@leipzig.de |
| NS-Dokumentationszentrum Köln (base biográfica) | Köln, DE | no declarado | nsdok@stadt-koeln.de |
| stolpersteinecz.cz (Kameny zmizelých) | Praha y otras ciudades, CZ | Praha 1.009; Beroun 35; Jičín 16; … | formulario https://www.stolpersteinecz.cz/kontakt |
| holocaust.cz (Institut Terezínské iniciativy) | CZ | no es una lista de piedras | ver https://www.holocaust.cz/databaze-obeti/help/jak-citovat-a-reprodukovat-dokumenty-z-databaze-2/ |
| Stadt Wien | Wien, AT | no declarado | data.gv.at / Stadt Wien Open Government |
| Verein Steine der Erinnerung | Wien, AT | no declarado | info@steinedererinnerung.net |
| Stiftung SPUREN – Gunter Demnig / stolpersteine.eu | DE / Europa | no declarado | info@stolpersteine.eu |
| Initiative Stolpersteine für München e.V. | München, DE | no declarado | initiative@stolpersteine-muenchen.de |
| Bochum (GovData/Open.NRW) | Bochum, DE | no declarado | Stadt Bochum (ficha GovData) |
| Wesel (GovData) | Wesel, DE | no declarado | Stadt Wesel (ficha GovData) |
| Moers (other-closed) | Moers, DE | no declarado | Stadt Moers Open Data |
| Landeshauptstadt Kiel (WFS) | Kiel, DE | no declarado | stadtarchiv@kiel.de |

---
Rama `actualizacion-placas-2026-12-11`, commit previo `0e1fedaec` (el commit de esta actualización se crea después de este informe). Nada se ha publicado.
