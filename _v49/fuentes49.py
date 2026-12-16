"""v49: lectores de las fuentes abiertas nuevas. Solo campos de la fuente; coordenadas de la fuente sin tocar; inscripciones literales.
Kiel: Landeshauptstadt Kiel / Stadtarchiv Kiel, «Stolpersteine in Kiel», CC BY 4.0 (WFS ims.kiel.de en mantenimiento el 14 y 16-12-2026;
      copia íntegra del mismo recurso en el Internet Archive, captura 2026-07-20 05:31:33 UTC).
Geodatenkatalog Niederrhein (KRZN / Stadt Wesel), dl-de/zero-2-0 según el ISO de cada conjunto (raw/iso-*.xml):
      Moers, Krefeld, Xanten, Erkrath (WFS geoservices.krzn.de) y Wesel (geoportal.wesel.de/opendata). Bottrop NO: «Nutzung der Daten nur
      nach Rücksprache mit dem Dateneigentümer» (no es licencia abierta)."""
import json, os, re, datetime
D = os.path.dirname(os.path.abspath(__file__)); RAW = D + '/raw'
def yr(v):
    m = re.search(r'(18|19|20)\d\d', str(v or '')); return m.group(0) if m else None
def iso(v):
    v = str(v or '').strip().lstrip('*')
    m = re.fullmatch(r'(\d{1,2})\.(\d{1,2})\.(\d{4})', v)
    if m:
        d, mo, y = map(int, m.groups()); datetime.date(y, mo, d); return '%04d-%02d-%02d' % (y, mo, d)
    if re.fullmatch(r'\d{4}(-\d{2}(-\d{2})?)?', v): return v
    return None
def sp(s): return re.sub(r'\s+', ' ', str(s or '')).strip()
def clean(r): return {k: v for k, v in r.items() if v not in (None, '', [])}
def geb(n, g):
    g = sp(g)
    if not g or g.lower() in ('null', 'none'): return n
    g = re.sub(r'^(geb\.?|gab\.|geborene)\s*', '', g, flags=re.I)   # «gab.» = errata de «geb.» en Wesel nº 43
    return '%s, geb. %s' % (n, g) if g and ('geb. ' + g) not in n else n
SRC = {
 'kiel': dict(city='Kiel', prefijo='ki-', archivo='data/kiel-added-20261216.json', licencia='Creative Commons Namensnennung 4.0 International (CC BY 4.0)',
              licencia_url='https://creativecommons.org/licenses/by/4.0/', lic='CC-BY-4.0', fam='cc-by-4',
              atribucion='Landeshauptstadt Kiel, Stadtarchiv Kiel, «Stolpersteine in Kiel» (CC BY 4.0, data.gov.de/suche/daten/stolpersteine-in-kiel); Daten verändert: nur Name, Adresse, Jahre, Verlegedatum, Lage, Link',
              etiqueta='Landeshauptstadt Kiel, Stadtarchiv Kiel, Stolpersteine in Kiel (CC BY 4.0)',
              url='https://data.gov.de/suche/daten/stolpersteine-in-kiel', raw='kiel-wfs-20260720.geojson',
              origen='https://ims.kiel.de/geodatenextern/services/Stadtplan/LHKielWmsWfs/MapServer/WFSServer?request=GetFeature&service=WFS&typeName=Stolpersteine&outputFormat=geoJSON',
              copia='https://web.archive.org/web/20260720053133/https://ims.kiel.de/geodatenextern/services/Stadtplan/LHKielWmsWfs/MapServer/WFSServer?request=GetFeature&service=WFS&typeName=Stolpersteine&outputFormat=geoJSON',
              contacto='Stadtarchiv Kiel, Dr. Johannes Rosenplänter, stadtarchiv@kiel.de'),
 'moers': dict(city='Moers', prefijo='mo-', archivo='data/moers-added-20261121.json', raw='moers-20261216.geojson', iso='iso-moers.xml',
              origen='https://geoservices.krzn.de/security-proxy/services/wfs_moer_stolpersteine?REQUEST=getfeature&SERVICE=WFS&VERSION=1.1.0&TYPENAME=gis:moer_stolpersteine&outputformat=application/geo%2bjson',
              url='https://geodatenkatalog-niederrhein.de/trefferanzeige?docuuid=a6096575-73d5-4850-a32f-37f120977a3a'),
 'krefeld': dict(city='Krefeld', prefijo='kr-', archivo='data/krefeld-added-20261121.json', raw='krefeld-20261216.geojson', iso='iso-krefeld.xml',
              origen='https://geoservices.krzn.de/security-proxy/services/wfs_skre_stolpersteine?SERVICE=WFS&REQUEST=GetFeature&VERSION=2.0.0&TYPENAMES=gis:skre_stolpersteine&outputFormat=application%2Fgeo%2Bjson',
              url='https://geodatenkatalog-niederrhein.de/trefferanzeige?docuuid=d9117aa8-cc77-4cf3-8888-99a83c8e25eb'),
 'xanten': dict(city='Xanten', prefijo='xa-', archivo='data/xanten-added-20261121.json', raw='xanten-20261216.geojson', iso='iso-xanten.xml',
              origen='https://geoservices.krzn.de/security-proxy/services/wfs_xant_stolpersteine?SERVICE=WFS&REQUEST=GetFeature&VERSION=2.0.0&TYPENAMES=gis:xant_stolpersteine&outputFormat=application%2Fgeo%2Bjson',
              url='https://geodatenkatalog-niederrhein.de/trefferanzeige?docuuid=62484f28-baea-4a2f-af4e-29a89808556c'),
 'erkrath': dict(city='Erkrath', prefijo='erk-', archivo='data/erkrath-added-20261121.json', raw='erkrath-20261216.geojson', iso='iso-erkrath.xml',
              origen='https://geoservices.krzn.de/security-proxy/services/wfs_erkr_stolpersteine?SERVICE=WFS&REQUEST=GetFeature&VERSION=2.0.0&TYPENAMES=gis:erkr_stolpersteine&outputFormat=application%2Fgeo%2Bjson',
              url='https://geodatenkatalog-niederrhein.de/trefferanzeige?docuuid=2e2f43c2-7cd4-42d4-8287-3c4931d8b21d'),
 'wesel': dict(city='Wesel', prefijo='we-', archivo='data/wesel-added-20261216.json', raw='wesel-20261216.geojson', iso='iso-wesel.xml',
              licencia='Datenlizenz Deutschland – Zero – Version 2.0', licencia_url='https://www.govdata.de/dl-de/zero-2-0', lic='dl-de-zero', fam='dl-de-zero',
              atribucion='Stadt Wesel, Stolpersteine in Wesel (Datenlizenz Deutschland – Zero – Version 2.0, geoportal.wesel.de/opendata)',
              etiqueta='Stadt Wesel, Stolpersteine in Wesel (dl-de/zero-2-0)',
              origen='https://geoportal.wesel.de/opendata/Stolpersteine/Stolpersteine.geojson',
              url='https://geodatenkatalog-niederrhein.de/trefferanzeige?docuuid=7d96b38d-768a-4c15-a8d4-933c9f6113f3'),
}
def feats(key): return json.load(open(RAW + '/' + SRC[key]['raw'], encoding='utf-8-sig'))['features']
def kiel():
    for f in feats('kiel'):
        p = f['properties']; lo, la = f['geometry']['coordinates']; a = sp(p.get('Adresse')); z = sp(p.get('Zusatz'))
        yield clean(dict(id='ki-%s' % p['OBJECTID'], la=la, lo=lo, n=sp(re.sub(r'^\s*Stolpersteine?\s+f(ü|ue)r\s+', '', p.get('Titel') or '', flags=re.I)),
                    a=('%s, Kiel' % a) if a else None, c='Kiel', cc='DE', b=yr(p.get('Geburt')), d=yr(p.get('Tod')), laid=iso(p.get('verlegt_am')),
                    lb=sp(p.get('Biografie')) or None, ah=None if z.lower() in ('', 'null') else z))
def krzn(key):
    pre = SRC[key]['prefijo']; city = SRC[key]['city']
    for f in feats(key):
        p = f['properties']; lo, la = f['geometry']['coordinates']
        vn, nn = sp(p.get('VORNAMEN')), sp(p.get('NACHNAME'))
        n = geb(sp('%s %s' % (vn, nn)), p.get('GEBURTSNAME'))
        hn = p.get('HAUSNUMMER'); hz = sp(p.get('HAUSNUMMER_ZUSATZ'))
        st = sp(p.get('STRASSE'))
        a = (st + (' %s%s' % (hn, hz) if hn not in (None, 0, '0', '') else '')) if st else None
        w = [sp(p[k]) for k in ('WIKI_PERSON', 'WIKI_STEIN') if sp(p.get(k))]
        yield clean(dict(id='%s%s' % (pre, str(f['id']).split('.')[-1]), la=la, lo=lo, n=n, a=a, c=city, cc='DE',
                    b=yr(p.get('GEBURTSDATUM')), d=iso(p.get('STERBEDATUM')) or yr(p.get('STERBEDATUM')), laid=iso(p.get('DATUM_VERLEGUNG')),
                    lb=sp(p.get('DOKLINK_OEFFENTLICH')) or None, w=list(dict.fromkeys(w)) or None,   # sin «i»: la INSCHRIFT de KRZN no es el texto literal de la placa (regla v22, tests/v22-added-test.cjs)
                    _colectiva=(vn == nn)))
def wesel():
    for f in feats('wesel'):
        p = f['properties']; lo, la = f['geometry']['coordinates']
        nm = sp(p.get('name')); parts = [x.strip() for x in nm.split(',', 1)]
        n = sp('%s %s' % (parts[1], parts[0])) if len(parts) == 2 else nm
        n = sp(re.sub(r'\(\d+\)', '', n))   # «Salomon (2)»: marca interna de registro de la fuente, no parte del nombre
        n = geb(n, p.get('geburtsname'))
        st, hn, hz = sp(p.get('strasse')), sp(p.get('hausnummer')), sp(p.get('hausnummernzusatz'))
        yield clean(dict(id='we-%s' % sp(p['datensatznummer']), la=la, lo=lo, n=n, a=(st + (' %s%s' % (hn, hz) if hn else '')) if st else None,
                    c='Wesel', cd=sp(p.get('wohnplatz')) or None, cc='DE', b=yr(p.get('geburtsdatum')), lb=sp(p.get('linkwesel')) or None))
GEN = {'kiel': kiel, 'moers': lambda: krzn('moers'), 'krefeld': lambda: krzn('krefeld'), 'xanten': lambda: krzn('xanten'),
       'erkrath': lambda: krzn('erkrath'), 'wesel': wesel}
