#!/usr/bin/env python3
"""v56: corre tools/ciclo_calidad.py SIN cambiar sus reglas, solo reutilizando entre calles los índices de duplicados del mapa
(dupes.Index del mapa entero y de las retiradas). Dentro de una misma pasada el mapa en memoria no cambia (map_items() ya está
en caché en ciclo_calidad), así que el resultado es idéntico; solo se evita reconstruir 103.599 registros por cada calle.
El índice «seen» (duplicados dentro de la propia fuente) se sigue creando nuevo en cada calle, como en el original.
Uso: python3 _v56/ciclo_rapido.py --fuente hamburg --todas"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT + '/tools')
import ciclo_calidad as CC
_orig_init = CC.Dedupe.__init__
_cache = {}
def _init(self, own_prefix, cfg):
    k = own_prefix
    if k not in _cache:
        _orig_init(self, own_prefix, cfg)
        _cache[k] = (self.IX, self.RX, self.near)
    else:
        self.IX, self.RX, self.near = _cache[k]
    self.seen = CC.dupes.Index([])
CC.Dedupe.__init__ = _init

# v56: nombres con variante entre paréntesis («Julia Alice (Egele) Windmüller», «Paula Panofsky (Panowski)»).
# dupes.namekey quita el paréntesis, así que «Egele Windmüller» (la placa que ya está a 21 m) no se reconocía.
# Regla MÁS estricta (solo puede marcar más filas como «ya está», nunca menos): se prueba también cada variante del nombre
# (el paréntesis en lugar de la palabra anterior, y el paréntesis + apellido) contra el mapa entero y las retiradas.
import re as _re
def variants(n):
    n = n or ''; out = []
    for m in _re.finditer(r'\(([^)]+)\)', n):
        alt = m.group(1).strip(); pre = n[:m.start()].rstrip(); post = n[m.end():].strip()
        pw = pre.split()
        if pw: out.append(' '.join(pw[:-1] + [alt] + ([post] if post else [])))
        last = (post.split() or pw or [''])[-1]
        if alt.split() and last: out.append(alt + ' ' + last)
    return [v for v in dict.fromkeys(_re.sub(r'\s+', ' ', v).strip() for v in out) if v and v != n]
_orig_check = CC.Dedupe.check
import json as _json
_REV = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'revision-manual.json'), encoding='utf-8'))['filas']
def _check(self, c):
    r = _REV.get(c.get('id'))
    if r: return 'revision_manual:' + r['motivo'], r['existente']   # _v56/revision-manual.json (misma persona ya en el mapa)
    why, ex = _orig_check(self, c)
    if why: return why, ex
    for v in variants(c.get('n')):
        q = dict(c, n=v, la=c['sla'], lo=c['slo'])
        w2 = self.IX.find(q, r=150)
        if w2: return 'variante_entre_parentesis:%s:%s' % (v, w2), self._which(q, self.IX)
        w2 = self.RX.find(q, r=150)
        if w2: return 'coincide_con_retirada:variante_entre_parentesis:%s:%s' % (v, w2), self._which(q, self.RX)
    return None, None
CC.Dedupe.check = _check

# v56: piedras que el colocador no puede dibujar fuera de un edificio (_v56/revision-manual.json «sin_colocar») -> «sin colocar».
_SIN = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'revision-manual.json'), encoding='utf-8')).get('sin_colocar', {})
_orig_verify = CC.verify_geo
def _verify(geo, row, cfg):
    r = _SIN.get(row.get('id'))
    if r: return False, 'revision_manual:' + r['motivo'], {}
    return _orig_verify(geo, row, cfg)
CC.verify_geo = _verify
if __name__ == '__main__': sys.exit(CC.main())
