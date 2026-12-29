#!/bin/sh
# Ejecuta todas las pruebas locales (no publica nada).
set -e
cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-python3}
CHROME=${CHROME_BIN:-/usr/bin/google-chrome}
# v48 (auditoría): los servidores http de la batería se paran SIEMPRE al salir (antes quedaban huérfanos si una prueba fallaba
# y la pasada siguiente chocaba con el puerto ocupado: run-all-final7). Y un puerto ocupado se detecta ANTES de empezar.
SRV=; SRV20=; SRV21=
trap 'for p in $SRV $SRV20 $SRV21; do kill "$p" 2>/dev/null || true; done' EXIT
port_busy(){ "$PYTHON" -c "import socket,sys; s=socket.socket(); sys.exit(0 if s.connect_ex(('127.0.0.1', int(sys.argv[1]))) == 0 else 1)" "$1"; }
for p in "${KL_HTTP_PORT:-8899}" "${KL_HTTP_PORT_V20:-8970}" "${KL_HTTP_PORT_V21:-8971}"; do
  if port_busy "$p"; then echo "run-all: FALLA — el puerto $p ya está ocupado (¿un servidor huérfano?). Use otro con KL_HTTP_PORT/KL_HTTP_PORT_V20/KL_HTTP_PORT_V21."; exit 1; fi
done
for f in source-links.js dedupe.js counter.js app3d.js people.js columns.js lamparas.js imagery.js mapui.js mejoras.js plaquetext.js sw.js; do node --check "$f"; done
node tests/source-links-test.mjs
node tests/dedupe-test.cjs
node tests/wd-added-test.cjs
node tests/ie-added-test.cjs
node tests/se-added-test.cjs
node tests/jefiro-added-test.cjs
node tests/v20-added-test.cjs
node tests/v21-added-test.cjs
node tests/v22-added-test.cjs
"$PYTHON" tests/v20r2-data-check.py
"$PYTHON" tests/v20r4-checks.py
node tests/sidewalk-test.cjs
node tests/v25-plaque-text-unit.cjs
node tests/counter-sw-test.cjs
node tests/update-flow-test.cjs
# v48: la subida de versión (bump-version.py) se hace SOLO al publicar, con permiso de Carlos. Antes de publicar, KL_PREPUBLICACION=1 deja
# constancia y omite únicamente esta puerta; sin la variable (valor por defecto) la prueba falla como siempre.
if [ "${KL_PREPUBLICACION:-0}" = 1 ]; then echo "AVISO: puerta de versión omitida (KL_PREPUBLICACION=1): hay que correr tests/bump-version.py al publicar"; else node tests/version-test.cjs; fi
# v63 (auditoría B1): si la app cambió respecto de origin/main, la versión tiene que haber subido
"$PYTHON" tests/version-vs-main-check.py
# v40: páginas legales y enlace de correcciones (estático; no publica nada).
"$PYTHON" tests/v40-legal-check.py
# v48: ciclo de calidad calle por calle (fuentes con permiso): pruebas sin red, deterministas.
"$PYTHON" tests/ciclo-calidad-test.py > /tmp/kl-ciclo.log 2>&1 || { tail -30 /tmp/kl-ciclo.log; exit 1; }
tail -1 /tmp/kl-ciclo.log
"$PYTHON" tests/fuente-wien-test.py
"$PYTHON" tests/fuente-leipzig-test.py
# v38: carga rápida — el resumen data/v38 (lite, points, search, ids, teselas) coincide con los datos de origen (sha256) y se regenera
# idéntico byte a byte (teselas e índice de ids desde data/stones.json + listas + align); sin Chrome. También en publicar.yml.
"$PYTHON" tests/v38/split.py check
# v50: lámparas de München y Wien (CC0 + ancla OSM): formato, ≥ 60 m de toda placa, 0 duplicados con las placas, 0 excluidas
"$PYTHON" tests/lamparas-check.py
"$PYTHON" tests/cdec-check.py
"$PYTHON" tests/wo2-check.py
"$PYTHON" tests/suppressed-propagation-check.py
"$PYTHON" tests/suppressed-mutation-check.py
# Fase 0 B1/B2: nadie figura como muerto en la persecución solo por un ID institucional o solo por una fecha
"$PYTHON" tests/prueba-muerte-check.py
"$PYTHON" tests/prueba-muerte-mutation-check.py
"$PYTHON" -m pipeline.prueba_muerte.generar --check
# Fase 0: las 2.045 placas de socios siguen en 2D y en loadFull() (desde data/v38) sin publicar sus archivos de origen; < 103.614 falla
"$PYTHON" tests/socios-mapa-check.py
# v63: actualización desde el service worker de v62 (SW activo) y respaldo del 3D si falta lite.json
"$PYTHON" tests/sw-actualizacion-check.py
"$PYTHON" tests/respaldo-lite-check.py
# Pipeline y puerta para IA (find/, OpenAPI, llms.txt, robots, JSON-LD). Si fallan, el script falla.
"$PYTHON" -m unittest discover -s pipeline/tests -t . > /tmp/kl-unittest.log 2>&1 || { tail -40 /tmp/kl-unittest.log; exit 1; }
tail -3 /tmp/kl-unittest.log
# Con el sitio ya generado (python3 -m pipeline build …): comprobaciones sobre los archivos reales y simulación de una IA.
if [ -f api/v1/openapi.json ] && [ -f llms-full.txt ]; then
  "$PYTHON" tests/ai-door-check.py
  "$PYTHON" tests/v37-auditoria-check.py | tail -1   # v37: licencias por fuente en llms.txt, dl-de-by, fechas/totales, 404, og:image
  "$PYTHON" tests/ai-sim.py . --n 10 --seed 1 | tail -1
  "$PYTHON" tests/ai-sim.py . --n 10 --seed 2 | tail -1
else
  echo "(omitido: ai-door-check y ai-sim necesitan el sitio generado: python3 -m pipeline build --strict --sources stolpersteine_de,wikidata_holocaust_victims,berlin_opendata,koeln_opendata)"
fi
# v19+: columnas DIBUJADAS fuera de los edificios de OSM (necesita playwright + Chrome; si no hay, se omite con aviso)
if [ -x "$CHROME" ] && "$PYTHON" -c "import playwright" 2>/dev/null; then
  if ! "$PYTHON" -c "import shapely" 2>/dev/null && [ -d /workspace/venv-se/lib/python3.13/site-packages ]; then
    export PYTHONPATH="/workspace/venv-se/lib/python3.13/site-packages${PYTHONPATH:+:$PYTHONPATH}"
  fi
  PORT=${KL_HTTP_PORT:-8899}
  "$PYTHON" -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 & SRV=$!
  sleep 1
  "$PYTHON" tests/sidewalk-render-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-sidewalk.log 2>&1 || { tail -15 /tmp/kl-sidewalk.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-sidewalk.log
  "$PYTHON" tests/sidewalk-render-check20.py http://127.0.0.1:${PORT}/ > /tmp/kl-sidewalk20.log 2>&1 || { tail -15 /tmp/kl-sidewalk20.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-sidewalk20.log
  "$PYTHON" tests/map2d-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-map2d.log 2>&1 || { tail -15 /tmp/kl-map2d.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-map2d.log
  "$PYTHON" tests/map2d-mobile-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-map2d-mobile.log 2>&1 || { tail -15 /tmp/kl-map2d-mobile.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-map2d-mobile.log
  # v21: las 72.110 placas de v20 deben dibujarse igual que en b142fa48; las nuevas, en su dla/dlo de archivo.
  V20_ROOT=${V20_CLIENT:-/workspace/countries-proto-v20r4}
  if [ -d "$V20_ROOT" ]; then
    V20PORT=${KL_HTTP_PORT_V20:-8970}
    "$PYTHON" -m http.server "$V20PORT" --bind 127.0.0.1 --directory "$V20_ROOT" >/dev/null 2>&1 & SRV20=$!
    sleep 1
    "$PYTHON" tests/v21-v20-render-compare.py http://127.0.0.1:${PORT}/ http://127.0.0.1:${V20PORT}/ > /tmp/kl-v20cmp.log 2>&1 || { tail -30 /tmp/kl-v20cmp.log; kill $SRV20; kill $SRV; exit 1; }
    tail -8 /tmp/kl-v20cmp.log
    SHAPELY_PP=""
    if ! "$PYTHON" -c "import shapely" 2>/dev/null && [ -d /workspace/venv-se/lib/python3.13/site-packages ]; then
      SHAPELY_PP="/workspace/venv-se/lib/python3.13/site-packages${PYTHONPATH:+:$PYTHONPATH}"
    fi
    PYTHONPATH="${SHAPELY_PP:-${PYTHONPATH:-}}" \
      V20_DATA="${V20_DATA:-/workspace/v21-data/place}" \
      V20_RENDERED_JSON="${V20_RENDERED_JSON:-/workspace/v21-data/out/v20-rendered-vis.json}" \
      "$PYTHON" tests/v21-new-render-placement.py http://127.0.0.1:${PORT}/ --v20-url http://127.0.0.1:${V20PORT}/ > /tmp/kl-v21place.log 2>&1 || { tail -40 /tmp/kl-v21place.log; kill $SRV20; kill $SRV; exit 1; }
    tail -12 /tmp/kl-v21place.log
    kill $SRV20
  else
    echo "(omitido: v21-v20-render-compare y v21-new-render-placement necesitan V20_CLIENT=$V20_ROOT)"
  fi
  # v22: las 73.950 placas de v21 deben dibujarse igual que en 990ddc10; las nuevas, en su dla/dlo de archivo.
  if [ -n "${V21_CLIENT:-}" ] && [ -d "$V21_CLIENT" ]; then
    V21PORT=${KL_HTTP_PORT_V21:-8971}
    "$PYTHON" -m http.server "$V21PORT" --bind 127.0.0.1 --directory "$V21_CLIENT" >/dev/null 2>&1 & SRV21=$!
    sleep 1
    "$PYTHON" tests/v22-render-compare.py http://127.0.0.1:${PORT}/ http://127.0.0.1:${V21PORT}/ > /tmp/kl-v22cmp.log 2>&1 || { tail -30 /tmp/kl-v22cmp.log; kill $SRV21; kill $SRV; exit 1; }
    tail -6 /tmp/kl-v22cmp.log
    kill $SRV21
  else
    echo "(omitido: tests/v22-render-compare.py necesita V21_CLIENT apuntando a un checkout limpio de 990ddc10)"
  fi
  # v22: holgura de columna, calzada, relación multipolygon y 1,55 m entre grupos en la posición DIBUJADA de Lote 1
  if { [ -n "${V22_NEAR_DIR:-}" ] && [ -d "$V22_NEAR_DIR" ]; } || { [ -n "${V22_DATA:-}" ] && [ -d "$V22_DATA/near" ]; }; then
    if "$PYTHON" -c "import shapely" 2>/dev/null; then
      "$PYTHON" tests/v22-new-render-placement.py http://127.0.0.1:${PORT}/ > /tmp/kl-v22place.log 2>&1 || { tail -40 /tmp/kl-v22place.log; kill $SRV; exit 1; }
      tail -6 /tmp/kl-v22place.log
    else
      echo "(omitido: tests/v22-new-render-placement.py necesita shapely)"
    fi
  else
    echo "(omitido: tests/v22-new-render-placement.py necesita V22_DATA o V22_NEAR_DIR con los pickles OSM)"
  fi
  # v29: alineación con la calle (data/align-v24.json): reglas de colocación sobre las 74.979 visibles + histograma de paralelismo.
  # Geometría OSM local (V24_V20_NEAR, V24_V21_NEAR, V24_V22_NEAR; por defecto /workspace/v2x-data/near). Si falta, la prueba FALLA (no se omite).
  "$PYTHON" tests/v24-align-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v24align.log 2>&1 || { tail -30 /tmp/kl-v24align.log; kill $SRV; exit 1; }
  grep -E "histograma|v29 <2|reglas:|^OK" /tmp/kl-v24align.log
  "$PYTHON" tests/country-row-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-row.log 2>&1 || { tail -15 /tmp/kl-row.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-row.log
  "$PYTHON" tests/disc-card-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-disc.log 2>&1 || { tail -15 /tmp/kl-disc.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-disc.log
  "$PYTHON" tests/attribution-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-attr.log 2>&1 || { tail -15 /tmp/kl-attr.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-attr.log
  # v48 (auditoría): los presupuestos de carga (DCL, overview, overlays, calle) se miden con la máquina en calma. Si otro trabajo la
  # ocupa (render de otro agente), se ESPERA a que la carga de 1 min baje de la mitad de los núcleos en dos lecturas seguidas (30 s),
  # hasta 120 min. Los presupuestos NO cambian; si no llega la calma, se mide igual y puede fallar.
  NCPU=$(nproc 2>/dev/null || echo 8); W=0; OKN=0
  while [ "$W" -lt 240 ] && [ "$OKN" -lt 2 ]; do
    if [ "$(awk -v n="$NCPU" '{print ($1 < n/2) ? 1 : 0}' /proc/loadavg)" = 1 ]; then OKN=$((OKN+1)); else OKN=0; fi
    [ "$OKN" -lt 2 ] || break
    [ "$W" = 0 ] && echo "(esperando calma para medir presupuestos: carga $(cut -d' ' -f1 /proc/loadavg), núcleos $NCPU)"
    sleep 30; W=$((W+1))
  done
  echo "presupuestos medidos con carga $(cut -d' ' -f1 /proc/loadavg) (espera $((W*30)) s)"
  "$PYTHON" tests/v23-ux-and-perf-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v23ux.log 2>&1 || { tail -20 /tmp/kl-v23ux.log; kill $SRV; exit 1; }
  tail -3 /tmp/kl-v23ux.log
  "$PYTHON" tests/v40-panel-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v40panel.log 2>&1 || { tail -20 /tmp/kl-v40panel.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v40panel.log
  "$PYTHON" tests/v41-giro-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v41giro.log 2>&1 || { tail -20 /tmp/kl-v41giro.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v41giro.log
  "$PYTHON" tests/v43-logo-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v43logo.log 2>&1 || { tail -20 /tmp/kl-v43logo.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v43logo.log
  "$PYTHON" tests/v44-logo-cabecera-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v44logo.log 2>&1 || { tail -20 /tmp/kl-v44logo.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v44logo.log
  # v38: carga rápida. Resumen al día (la carga completa vuelve a dar data/v38 idéntico), paridad de TODA la base tesela a tesela contra la
  # carga completa (?tiles=0, la de v37) y la interfaz en modo rápido (vista inicial, búsquedas, fichas, columnas, sin conexión).
  "$PYTHON" tests/v38-regen-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v38regen.log 2>&1 || { tail -30 /tmp/kl-v38regen.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v38regen.log
  "$PYTHON" tests/v38-parity-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v38parity.log 2>&1 || { tail -30 /tmp/kl-v38parity.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v38parity.log
  "$PYTHON" tests/v38-tiles-ui-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v38ui.log 2>&1 || { tail -30 /tmp/kl-v38ui.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v38ui.log
  "$PYTHON" tests/v40-legal-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v40legal.log 2>&1 || { tail -30 /tmp/kl-v40legal.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v40legal.log
  "$PYTHON" tests/v24-plaque-contrast-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v24plaque.log 2>&1 || { tail -30 /tmp/kl-v24plaque.log; kill $SRV; exit 1; }
  tail -3 /tmp/kl-v24plaque.log
  # v25: remates — esquinas redondas, marco uniforme, surcos sobre la cara (geometría real del cliente, cuantización simulada)
  "$PYTHON" tests/v25-corner-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v25corner.log 2>&1 || { tail -30 /tmp/kl-v25corner.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v25corner.log
  # v25 paso 3: inscripción escrita en la placa (capa WebGL perezosa; texto solo del campo i)
  "$PYTHON" tests/v25-plaque-text-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v25text.log 2>&1 || { tail -30 /tmp/kl-v25text.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v25text.log
  # v33: ningún texto de datos se pinta con marcado HTML/wiki (fichas 3D de las placas con marcado, listas, ventanas 2D)
  "$PYTHON" tests/v33-markup-render-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v33markup.log 2>&1 || { tail -30 /tmp/kl-v33markup.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v33markup.log
  # v34: fechas en conflicto (inscripción principal + «otra fuente») y fotos añadidas (créditos CC, aviso en las 299)
  "$PYTHON" tests/v34-photos-dates-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v34.log 2>&1 || { tail -30 /tmp/kl-v34.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v34.log
  # v35: nombres en la placa al seleccionar (C1), umbrales del teléfono (C2), primer plano inclinado (C3)
  "$PYTHON" tests/v26-nombres-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v26nombres.log 2>&1 || { tail -30 /tmp/kl-v26nombres.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-v26nombres.log
  # v48 (auditoría): sin JavaScript (texto, cabecera, pie y enlaces pulsables) y WCAG 2.2 AA con axe en TODAS las páginas publicadas
  "$PYTHON" tests/noscript-check.py http://127.0.0.1:${PORT}/index.html > /tmp/kl-noscript.log 2>&1 || { tail -15 /tmp/kl-noscript.log; exit 1; }
  tail -1 /tmp/kl-noscript.log
  "$PYTHON" tests/axe-pages-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-axe.log 2>&1 || { tail -25 /tmp/kl-axe.log; exit 1; }
  tail -1 /tmp/kl-axe.log
  # v48 (auditoría): la capa de inscripciones se monta aunque sigan llegando teselas (fallo intermitente de v26 C2)
  "$PYTHON" tests/plaquetext-install-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-pti.log 2>&1 || { tail -15 /tmp/kl-pti.log; exit 1; }
  tail -1 /tmp/kl-pti.log
  # v48 (auditoría): regresión de la vigilia (pausa en la vista general + seguir)
  "$PYTHON" tests/vigil-pausa-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-vigil.log 2>&1 || { tail -15 /tmp/kl-vigil.log; exit 1; }
  tail -1 /tmp/kl-vigil.log
  # v48 (auditoría, hallazgo 26): sin placas montadas en la vista general y caché de polígonos con tope (Target crashed en v33)
  "$PYTHON" tests/columnas-memoria-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-colmem.log 2>&1 || { tail -15 /tmp/kl-colmem.log; exit 1; }
  tail -1 /tmp/kl-colmem.log
  # v53: en el teléfono, la X de cerrar la ficha no deja una barra atravesada que tape la información al desplazarla
  "$PYTHON" tests/cierre-ficha-movil-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-cierreficha.log 2>&1 || { tail -15 /tmp/kl-cierreficha.log; exit 1; }
  tail -1 /tmp/kl-cierreficha.log
  # v53: la X de cerrar sigue cerrando tras cualquier repintado de la ficha (reabrir, cambiar de placa, idioma, «Este día») y con Escape;
  # con la hoja plegada la cabecera fija de la X queda oculta por diseño
  "$PYTHON" tests/cierre-ficha-reabrir-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-cierrereabrir.log 2>&1 || { tail -25 /tmp/kl-cierrereabrir.log; exit 1; }
  tail -1 /tmp/kl-cierrereabrir.log
  # v54: enlace directo #p= en carga fría (móvil/escritorio), hashchange, Atrás y Adelante (#p= y #s=)
  "$PYTHON" tests/person-deeplink-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-pdeeplink.log 2>&1 || { tail -25 /tmp/kl-pdeeplink.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-pdeeplink.log
  # v53: en el teléfono la ficha es una hoja inferior estándar con posiciones peek / media / completa (asa, arrastres, X, Escape)
  "$PYTHON" tests/ficha-hoja-snap-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-hojasnap.log 2>&1 || { tail -25 /tmp/kl-hojasnap.log; exit 1; }
  tail -1 /tmp/kl-hojasnap.log
  # v55: cero números sobre el mapa (cuadros dorados limpios) y lámparas 3D estables sobre Hamburgo
  "$PYTHON" tests/v55-sin-numeros-lamparas-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v55.log 2>&1 || { tail -25 /tmp/kl-v55.log; kill $SRV 2>/dev/null || true; exit 1; }
  tail -1 /tmp/kl-v55.log
  # v57: contador interactivo (personas = placas + lámparas) y filtro Todo ↔ Solo lámparas ↔ Solo placas (escritorio y 412×915,
  # aria-pressed, Noche↔Día y zoom con el filtro activo, ES/DE/EN, 0 errores de consola, 0 infracciones axe)
  KL_V57_SHOTS=/tmp/kl-v57-check "$PYTHON" tests/v57-contador-filtro-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-v57.log 2>&1 || { tail -25 /tmp/kl-v57.log; kill $SRV 2>/dev/null || true; exit 1; }
  tail -1 /tmp/kl-v57.log
  # v54: solo las vistas Noche y Día (ES/DE/EN, escritorio y móvil); «Hoy» y «2016» ocultas y fallback limpio a Noche
  "$PYTHON" tests/vistas-noche-dia-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-vistas.log 2>&1 || { tail -25 /tmp/kl-vistas.log; kill $SRV; exit 1; }
  tail -1 /tmp/kl-vistas.log
  # encuadre de países (9 tamaños + 320x568; ~7 min). SKIP_COUNTRY_BUTTONS=1 lo omite en iteraciones rápidas.
  if [ -z "$SKIP_COUNTRY_BUTTONS" ]; then
    "$PYTHON" tests/country-buttons-check.py http://127.0.0.1:${PORT}/ > /tmp/kl-cb.log 2>&1 || { tail -25 /tmp/kl-cb.log; kill $SRV; exit 1; }
    tail -1 /tmp/kl-cb.log
  fi
  kill $SRV
else
  echo "(omitido: tests/sidewalk-render-check.py necesita playwright y Chrome)"
fi
echo "run-all: OK"
