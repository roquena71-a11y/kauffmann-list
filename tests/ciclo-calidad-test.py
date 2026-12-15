#!/usr/bin/env python3
"""Pruebas sin red del ciclo de calidad (tools/ciclo_calidad.py + tools/ciclo_auditorias.py).
Geocodificador simulado, mapa simulado y carpeta temporal: no toca data/ ni _v48/socios/. Determinista."""
import json, os, sys, tempfile, shutil, math
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TMP = tempfile.mkdtemp(prefix='kl-ciclo-')
os.environ['KL_SOCIOS_DIR'] = TMP
LA, LO = 48.1300, 11.5700
def off(la, lo, dn, de): return la + dn / 111320.0, lo + de / (111320.0 * math.cos(math.radians(la)))
def square(la, lo, half=8):
    k = 111320.0 * math.cos(math.radians(la)); dl, dlo = half / 111320.0, half / k
    return {'type': 'Polygon', 'coordinates': [[[lo - dlo, la - dl], [lo + dlo, la - dl], [lo + dlo, la + dl], [lo - dlo, la + dl], [lo - dlo, la - dl]]]}
# edificios: (calle, número) -> centro
B = {('Teststraße', '1'): (LA, LO), ('Teststraße', '3'): off(LA, LO, 0, 40), ('Teststraße', '5'): off(LA, LO, 0, 80),
     ('Teststraße', '7'): off(LA, LO, 0, 120), ('Teststraße', '9'): off(LA, LO, 0, 160), ('Eckgasse', '2'): off(LA, LO, 300, 0),
     ('Teststraße', '11'): off(LA, LO, 0, 400), ('Teststraße', '13'): off(LA, LO, 0, 800)}
class Geo:
    calls = 0
    def search(self, st, no, pc, city, cc):
        Geo.calls += 1
        if st == 'Teststraße' and no == '99': return [{'lat': str(LA), 'lon': str(LO), 'osm_type': 'way', 'osm_id': 9, 'address': {'road': 'Teststraße', 'house_number': '98'}, 'geojson': square(LA, LO)}]
        c = B.get((st, no))
        if not c: return []
        return [{'lat': str(c[0]), 'lon': str(c[1]), 'osm_type': 'way', 'osm_id': hash((st, no)) % 1000, 'address': {'road': st, 'house_number': no}, 'geojson': square(*c)}]
    def reverse(self, la, lo):
        best = min(B.items(), key=lambda kv: (kv[1][0] - la) ** 2 + (kv[1][1] - lo) ** 2)
        (st, no), c = best
        if st == 'Teststraße' and no == '9': st = 'Querstraße'      # esquina: el inverso da otra calle
        return {'address': {'road': st, 'house_number': no}}
cfg = {'key': 'prueba', 'city': 'München', 'cc': 'DE', 'prefijo': 'pr-', 'candidatos': 'prueba-candidatos.json', 'lector': '-',
       'archivo': TMP + '/data-prueba.json', 'estado_ok': ['verlegt'], 'caja': [48.0, 11.4, 48.3, 11.8], 'lic': 'permiso-escrito',
       'licencia': 'Permiso escrito', 'atribucion': 'Verein Prueba, mit Erlaubnis', 'etiqueta_mapa': 'Prueba', 'url': 'https://example.invalid/',
       'permiso': {'organizacion': 'Verein Prueba', 'persona': 'X', 'fecha': '2026-12-11', 'gmail_id': 'abc', 'texto': 'ja'}, 'nota': 'prueba'}
json.dump([cfg], open(TMP + '/fuentes.json', 'w'))
def S(dn, de, st, no): la, lo = off(*B[(st, no)], dn, de); return la, lo
rows = []
def add(rid, n, a, la, lo, **kw): rows.append(dict(id="pr-" + rid, n=n, a=a, c='München', cc='DE', sla=la, slo=lo, lb="https://example.invalid/" + rid, estado=kw.pop('estado', 'verlegt'), src='prueba', **kw))
add('ok1', 'Anna Beispiel', 'Teststraße 1, 80331 München', *S(-12, 0, 'Teststraße', '1'), b='1890', bd='01.02.1890', i='HIER WOHNTE ANNA BEISPIEL JG. 1890 ???')
add('ok2', 'Łukasz Nowak', 'Teststraße 3, 80331 München', *S(-11, 2, 'Teststraße', '3'))
add('dupmap', 'Moritz Vorhanden', 'Teststraße 5, 80331 München', *S(-12, 0, 'Teststraße', '5'))
add('lejos', 'Berta Lejos', 'Teststraße 7, 80331 München', *S(-60, 0, 'Teststraße', '7'))
add('esquina', 'Carl Ecke', 'Teststraße 9, 80331 München', *S(-12, 0, 'Teststraße', '9'))
add('heute', 'Dora Alt', 'Judengasse 4 (heute Teststraße 1), München', *S(-12, 0, 'Teststraße', '1'))
add('sinnum', 'Emil Ohne', 'Teststraße, München', *S(-12, 0, 'Teststraße', '1'))
add('malnum', 'Fritz Falsch', 'Teststraße 99, München', *S(-12, 0, 'Teststraße', '1'))
add('retirada', 'Gustav Retiriert', 'Teststraße 11, München', *S(-12, 0, 'Teststraße', '11'))
add('fecha', 'Hedwig Gleich', 'Teststraße 13, München', *S(-12, 0, 'Teststraße', '13'), bd='05.06.1901', b='1901')
add('interno1', 'Ida Doppel', 'Eckgasse 2, München', *S(-12, 0, 'Eckgasse', '2'))
add('interno2', 'Ida Doppel', 'Eckgasse 2, München', *S(-12, 1, 'Eckgasse', '2'))
add('noverlegt', 'Jakob Später', 'Teststraße 1, München', *S(-12, 0, 'Teststraße', '1'), estado='noch nicht verlegt')
add('varias', 'Max und Rosa Paar', 'Teststraße 1, München', *S(-12, 0, 'Teststraße', '1'))
json.dump(rows, open(TMP + '/prueba-candidatos.json', 'w'), ensure_ascii=False)
mla, mlo = S(-14, 0, 'Teststraße', '5')
fla, flo = off(LA, LO, 2000, 0)
rla, rlo = S(-13, 0, 'Teststraße', '11')
json.dump({'items': [{'id': 'n1', 'la': mla, 'lo': mlo, 'n': 'Moritz Vorhanden', 'src': 'osm'},
                     {'id': 'n2', 'la': fla, 'lo': flo, 'n': 'Hedwig Gleich', 'bd': '05.06.1901', 'src': 'osm'}],
           'retiradas': [{'id': 'r1', 'la': rla, 'lo': rlo, 'n': 'Gustav Retiriert', 'src': 'wp47'}]}, open(TMP + '/map.json', 'w'))
os.environ['KL_MAP_FIXTURE'] = TMP + '/map.json'
sys.path.insert(0, ROOT + '/tools')
import ciclo_calidad as CC, ciclo_auditorias as AU
fails = []
def check(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond: fails.append(msg)
S1 = CC.streets(cfg)
check(list(S1) == ['Eckgasse', 'Judengasse 4 (heute Teststraße 1)', 'Teststraße'], 'calles en orden alfabético determinista: %s' % list(S1))
for st in S1: CC.run_street('prueba', st, S1[st], cfg, Geo(), commit=False)
state = CC.load_state('prueba'); data = json.load(open(cfg['archivo']))['stones']
ids = sorted(s['id'] for s in data)
check(ids == ['pr-interno1', 'pr-ok1', 'pr-ok2'], 'colocadas solo las verificadas: %s' % ids)
sc = {x['id']: x['motivo'] for x in json.load(open(TMP + '/sin-colocar-prueba.json'))}
ye = {x['id']: x['motivo'] for x in json.load(open(TMP + '/ya-esta-prueba.json'))}
ex = {x['id']: x['motivo'] for x in json.load(open(TMP + '/excluidas-prueba.json'))}
check(sc.get('pr-lejos', '').startswith('discrepancia_'), 'coordenada a >25 m del edificio -> sin colocar (%s)' % sc.get('pr-lejos'))
check(sc.get('pr-heute') == 'direccion_historica_heute', 'dirección «heute» rechazada')
check(sc.get('pr-sinnum') == 'sin_numero', 'sin número -> sin colocar')
check(sc.get('pr-malnum') == 'sin_geocodigo_casa', 'número distinto en el geocódigo -> sin colocar')
check(sc.get('pr-varias') == 'varias_personas', 'varias personas en una fila -> sin colocar')
check(sc.get('pr-esquina', '').startswith('auditoria_C:inverso_calle'), 'auditoría C (inverso) saca la esquina dudosa: %s' % sc.get('pr-esquina'))
check(ye.get('pr-dupmap') == 'nombre_30m', 'duplicado del mapa -> ya está (%s)' % ye.get('pr-dupmap'))
check(ye.get('pr-retirada', '').startswith('coincide_con_retirada'), 'coincide con una retirada -> no se reingresa')
check(ye.get('pr-fecha') == 'misma_fecha_y_apellido', 'misma fecha + apellido a 2 km -> ya está (%s)' % ye.get('pr-fecha'))
check(ye.get('pr-interno2', '').startswith('duplicado_en_la_fuente'), 'duplicado dentro de la fuente -> una sola')
check(ex.get('pr-noverlegt') == 'estado:noch nicht verlegt', 'piedra no colocada -> excluida')
check(all(v['estado'] == 'APROBADO' for v in state['calles'].values()), 'todas las calles APROBADO tras corregir')
check(state['calles']['Teststraße']['vueltas'] == 2, 'Teststraße necesitó 2 vueltas (corrección + reauditoría)')
ok1 = [s for s in data if s['id'] == 'pr-ok1'][0]; src1 = rows[0]
check(ok1['i'] == src1['i'] and '???' in ok1['i'], 'inscripción intacta (incluido «???»)')
check([s for s in data if s['id'] == 'pr-ok2'][0]['n'] == 'Łukasz Nowak', 'nombre con «Ł» intacto')
check(ok1['la'] == src1['sla'] and ok1['lo'] == src1['slo'], 'coordenada de la fuente sin mover')
check(sum(v.get('filas', 0) for v in state['calles'].values()) == len(rows), 'balance: todas las filas de la fuente contadas')
# auditoría A detecta una inscripción cambiada
bad = dict(ok1, i='HIER WOHNTE ANNA BEISPIEL JG. 1890 ?')
ra = AU.audit_a('Teststraße', rows, {'colocar': [bad], 'ya_esta': [], 'sin_colocar': [{'id': r['id']} for r in rows if r['id'] != 'pr-ok1'], 'excluidas': []}, cfg)
check(not ra['ok'] and ra['filas'] == [('pr-ok1', 'inscripcion_cambiada')], 'auditoría A: inscripción cambiada = NO APROBADO')
moved = dict(ok1, la=ok1['la'] + 0.0001)
ra = AU.audit_a('Teststraße', rows, {'colocar': [moved], 'ya_esta': [], 'sin_colocar': [{'id': r['id']} for r in rows if r['id'] != 'pr-ok1'], 'excluidas': []}, cfg)
check(not ra['ok'] and ra['filas'][0][1] == 'coordenada_movida', 'auditoría A: coordenada movida = NO APROBADO')
# auditoría B detecta un duplicado escrito a mano
rb = AU.audit_b(None, cfg, extra_new=[dict(ok1, id='pr-x', n='Moritz Vorhanden', la=mla, lo=mlo + 0.00005)])
check(not rb['ok'], 'auditoría B: duplicado del mapa = NO APROBADO')
# auditoría C: atribución con palabra prohibida
cw = dict(cfg, palabra_prohibida='Stolperstein', atribucion='Stolpersteine Wien')
rc = AU.audit_c({'colocar': []}, rows, cw, Geo())
check(not rc['ok'] and 'atribucion_contiene_Stolperstein' in rc['motivo'], 'auditoría C: «Stolperstein» en la atribución de Wien = NO APROBADO')
cp = dict(cfg, permiso={})
check(not AU.audit_c({'colocar': []}, rows, cp, Geo())['ok'], 'auditoría C: sin permiso registrado = NO APROBADO')
# auditoría completa y determinismo
full = AU.audit_full(cfg, Geo())
check(all(v['ok'] for v in full.values()), 'auditoría completa A/B/C APROBADO: %s' % {k: v['motivo'] for k, v in full.items()})
b1 = open(cfg['archivo'], 'rb').read(); h1 = {k: v.get('huella') for k, v in state['calles'].items()}
for st in S1: CC.run_street('prueba', st, S1[st], cfg, Geo(), commit=False)
b2 = open(cfg['archivo'], 'rb').read(); h2 = {k: v.get('huella') for k, v in CC.load_state('prueba')['calles'].items()}
check(b1 == b2 and h1 == h2, 'determinista: segunda pasada idéntica byte a byte')
check(os.path.exists(TMP + '/SIGUIENTE.md') and 'prueba' in open(TMP + '/SIGUIENTE.md').read(), 'SIGUIENTE.md regenerado')
check(os.path.exists(TMP + '/log/prueba.log'), 'registro escrito')
shutil.rmtree(TMP)
print('ciclo-calidad-test: %d fallos' % len(fails))
sys.exit(1 if fails else 0)
