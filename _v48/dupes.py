#!/usr/bin/env python3
"""v48: detección de duplicados (misma persona dos veces en el mapa). Usado por limpieza48.py, auditoria_b.py y el actualizador.
Regla (estricta para fusionar, amplia para auditar):
  - nombre normalizado (minúsculas, sin acentos, ß→ss, sin «geb./née/nata…» ni títulos, sin paréntesis);
  - año de nacimiento: campo b o «Jg./geb./nato/nar./born … AAAA» de la inscripción;
  - DUPLICADO SEGURO: mismo nombre normalizado (o mismo conjunto de palabras), ≤150 m, y años iguales o falta en uno;
    o mismo id externo (Qid en wd/wdx, nodo OSM) en dos registros.
  - DUDOSO (solo auditoría): parecido ≥0,88 (difflib) a ≤150 m y años compatibles → se revisa a mano.
  Si ambos tienen año y difieren → NO es duplicado (padre e hijo con el mismo nombre)."""
import re, math, unicodedata, collections, difflib
def tokens(s): return set(t for t in fold(s or "").split() if len(t) > 1)
def fold(t):
    t = (t or '').lower().replace('ß', 'ss').replace('ł', 'l').replace('ø', 'o').replace('æ', 'ae')
    t = unicodedata.normalize('NFKD', t); t = ''.join(c for c in t if not unicodedata.combining(c))
    return t
def namekey(n):
    n = fold(n)
    n = re.sub(r'^\s*(?:stolperstein[e]?|stolperschwelle|pietra d.inciampo|struikelsteen|kamen zmizelych)\s*(?:fur|for|dedicated to|voor|per|pour|til|di|de|pro)?\s*:?\s*', '', n)
    n = re.sub(r'\(.*?\)', ' ', n)
    n = re.split(r'\b(?:geb|geborene|geboren|nee|nata|nato|roz|rozena|rozená|z domu|born|verh|verw|gesch|alias|genannt)\b\.?', n)[0]
    n = re.sub(r'\b(?:dr|prof|med|jur|phil|rabbi|rabbiner|ing|mudr|judr|sig|mr|mrs|frau|herr)\b\.?', ' ', n)
    n = re.sub(r'[^a-z ]+', ' ', n)
    return ' '.join(w for w in n.split() if len(w) > 1)
YR = re.compile(r'(?i)\b(?:jg|jahrgang|geb(?:oren)?|nat[oa]|nar(?:\.|ozen[aá]?)|born|geboren|ur\.|n\.|°|\*)\s*\.?\s*(?:am\s*)?(?:\d{1,2}\s*[./]\s*\d{1,2}\s*[./]\s*|\d{1,2}\.?\s*[a-zäéèû]+\.?\s*)?((?:18|19)\d\d)\b')
def byear(s):
    b = str(s.get('b') or '')
    m = re.search(r'(18|19)\d\d', b)
    if m: return int(m.group(0))
    m = YR.search(s.get('i') or '')
    return int(m.group(1)) if m else None
def addrkey(a):
    a = fold(a or '')
    a = re.split(r'[,(;/]', a)[0]
    m = re.search(r'(\d+)\s*([a-z])?\b', a)
    st = re.sub(r'[^a-z]', '', re.sub(r'\d.*$', '', a))
    st = re.sub(r'(strasse|str|straat|ulice|utca|via|weg|gasse|platz|plein|gracht|laan)$', '', st)
    return (st, m.group(1) if m else '') if st else None
def same_place(s, t):
    """False si las dos tienen dirección con calle+número y son distintas (dos piedras reales de la misma persona)."""
    a, b = addrkey(s.get('a')), addrkey(t.get('a'))
    if a and b and a[1] and b[1] and (a[0][:8] != b[0][:8] or a[1] != b[1]): return False
    return True
def lev(a, b):
    if a == b: return 0
    if abs(len(a) - len(b)) > 2: return 9
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]
def phon(k):
    """clave fonética simple para variantes de escritura (Löwenthal/Loewenthal, Helena/Helene, Jacob/Jakob, Bertha/Berta)."""
    out = []
    for w in k.split():
        w = w.replace('ae', 'a').replace('oe', 'o').replace('ue', 'u').replace('th', 't').replace('ph', 'f').replace('ck', 'k').replace('c', 'k').replace('y', 'i').replace('w', 'v').replace('z', 's').replace('h', '')
        w = re.sub(r'(.)\1+', r'\1', w)
        w = re.sub(r'ova$', '', w)          # apellido femenino checo/eslovaco
        w = re.sub(r'[aeiou]$', '', w) if len(w) > 4 else w   # Helena/Helene, Frida/Frieda
        w = w.replace('ie', 'i')
        out.append(w)
    return ' '.join(out)
MULTI_SEP = re.compile(r';|\bund\b|\band\b|&|\s\be\b\s|\s\ben\b\s|\bu\.\s')
def multi(n):
    n = n or ''
    if MULTI_SEP.search(n): return True
    parts = [p.strip() for p in n.split(',') if p.strip()]
    big = [p for p in parts if len(p.split()) >= 2 and not re.match(r'(?i)(geb|verh|verw|gesch|dr|prof|née|nee|geborene|gen|genannt|jg)\b', p)]
    return len(big) >= 2
def pts(s): return [(s['la'], s['lo'])]
def dist(a, b, c, d): return math.hypot((a - c) * 111320, (b - d) * 111320 * math.cos(math.radians(a)))
PRIO = {'osm+wd': 0, 'osm': 1, 'osm47': 1, 'wd': 2, 'wd47': 2}
def prio(s):
    p = PRIO.get(s['src'], 3 if not s['src'].startswith('wp') else (4 if s['src'].startswith('wp4') and 'geo' not in s['src'] else 5))
    return (p, 0 if s.get('img') else 1, 0 if s.get('i') else 1, s['id'])
def pairs(items, r=150, fuzzy=False):
    """devuelve lista de (tipo, a, b, metros). tipo: 'seguro' | 'id' | 'dudoso'"""
    CELL = 0.0015
    G = collections.defaultdict(list)
    K = []
    for idx, s in enumerate(items):
        k = namekey(s.get('n'))
        K.append((k, frozenset(k.split()), byear(s)))
        G[(int(s['la'] // CELL), int(s['lo'] // (CELL * 1.6)))].append(idx)
    out = []
    for idx, s in enumerate(items):
        k, ks, y = K[idx]
        if len(ks) < 2: continue
        cx, cy = int(s['la'] // CELL), int(s['lo'] // (CELL * 1.6))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for jdx in G.get((cx + i, cy + j), []):
                    if jdx <= idx: continue
                    t = items[jdx]; k2, ks2, y2 = K[jdx]
                    if len(ks2) < 2: continue
                    m = dist(s['la'], s['lo'], t['la'], t['lo'])
                    if m > r: continue
                    if y and y2 and y != y2: continue
                    if not same_place(s, t): continue
                    if k == k2 or ks == ks2: out.append(('seguro', s, t, m)); continue
                    sur = k.split()[-1] == k2.split()[-1] or phon(k.split()[-1]) == phon(k2.split()[-1])
                    both = bool(y and y2)
                    # misma clave fonética (variante de escritura): años iguales, o falta uno y ≤30 m
                    if phon(k) == phon(k2) and (both or m <= 30): out.append(('seguro', s, t, m)); continue
                    # nombre completo contenido en el otro (segundo nombre añadido), mismo apellido, mismo año (los dos)
                    pk, pk2 = set(phon(k).split()), set(phon(k2).split())
                    if sur and both and (pk < pk2 or pk2 < pk): out.append(('seguro', s, t, m)); continue
                    # errata de una letra (Soyka/Sojka, Stokvisch/Stokvich), mismo año (los dos), ≤80 m
                    if both and m <= 80 and lev(k, k2) <= 1: out.append(('seguro', s, t, m)); continue
                    if fuzzy:
                        rat = difflib.SequenceMatcher(None, k, k2).ratio()
                        # mismo apellido (última palabra) y nombre de pila parecido, o parecido global alto
                        if rat >= 0.88 or (k.split()[-1] == k2.split()[-1] and (ks <= ks2 or ks2 <= ks)):
                            out.append(('dudoso', s, t, m))
    # mismo id externo
    by = collections.defaultdict(list)
    for s in items:
        ids = set()
        if s.get('wd'): ids.add(s['wd'])
        if s['id'].startswith('Q'): ids.add(s['id'])
        w = s.get('wdx'); ids.update([w] if isinstance(w, str) else (w or []))
        for q in ids: by[q].append(s)
    for q, l in by.items():
        if len(l) > 1:
            for t in l[1:]:
                a = frozenset(namekey(l[0].get('n')).split()); b = frozenset(namekey(t.get('n')).split())
                if len(a & b) >= 2 and (a <= b or b <= a): out.append(('id', l[0], t, dist(l[0]['la'], l[0]['lo'], t['la'], t['lo'])))
    return out

class Index:
    """Índice de las placas actuales para decidir si un candidato NUEVO ya está (misma regla para todas las fuentes v48).
    find(c) -> motivo (str) si ya está, o None si es nuevo. c: {'la','lo','n', opcional 'a','b','i'}"""
    def __init__(self, items, extra_ids=()):
        self.CELL = 0.003; self.G = collections.defaultdict(list); self.A = collections.defaultdict(list)
        self.ids = set(extra_ids)
        for s in items: self.add(s)
    def add(self, s):
        k = namekey(s.get('n')); ki = namekey(s.get('i'))
        rec = (s, k, frozenset(k.split()), frozenset(ki.split()), phon(k), byear(s))
        self.G[(int(s['la'] // self.CELL), int(s['lo'] // (self.CELL * 1.5)))].append(rec)
        ak = addrkey(s.get('a'))
        if ak and ak[1]: self.A[(ak[0][:8], ak[1])].append(rec)
        self.ids.add(s['id'])
        if s.get('wd'): self.ids.add(s['wd'])
        w = s.get('wdx'); self.ids.update([w] if isinstance(w, str) else (w or []))
    def find(self, c, r=300):
        if c.get('id') in self.ids: return 'mismo_id'
        if c.get('wd') and c['wd'] in self.ids: return 'mismo_qid'
        k = namekey(c.get('n')); ks = frozenset(k.split()); pk = phon(k); y = byear(c)
        if len(ks) < 1: return 'sin_nombre'
        ak = addrkey(c.get('a'))
        if ak and ak[1]:
            for s, k2, ks2, ki2, pk2, y2 in self.A.get((ak[0][:8], ak[1]), []):
                if (ks & ks2) and (len(ks & ks2) >= 2 or ks <= ks2 or ks2 <= ks or pk == pk2) and not (y and y2 and y != y2): return 'misma_direccion_y_nombre'
        if 'la' not in c: return None
        cx, cy = int(c['la'] // self.CELL), int(c['lo'] // (self.CELL * 1.5))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for s, k2, ks2, ki2, pk2, y2 in self.G.get((cx + i, cy + j), []):
                    m = dist(c['la'], c['lo'], s['la'], s['lo'])
                    if s.get('dla'): m = min(m, dist(c['la'], c['lo'], s['dla'], s['dlo']))
                    if m > r: continue
                    if y and y2 and y != y2 and k != k2: continue
                    if m <= 30:
                        kk = ks2 | ki2
                        if len(ks & kk) >= 2 or (ks and ks <= kk) or (ks2 and ks2 <= ks) or pk == pk2 or lev(k, k2) <= 1: return 'nombre_30m'
                        a, b = k.split(), k2.split()
                        if a and b and a[-1] == b[-1] and a[0][:1] == b[0][:1] and (len(a[0]) == 1 or len(b[0]) == 1): return 'inicial_y_apellido_30m'
                    if k == k2 or ks == ks2 or pk == pk2: return 'mismo_nombre_300m'
                    if len(ks & ks2) >= 2 and (ks <= ks2 or ks2 <= ks): return 'nombre_contenido_300m'
                    if m <= 80 and lev(k, k2) <= 1: return 'errata_80m'
        return None
