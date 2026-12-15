#!/usr/bin/env python3
"""v47: wikitext de las listas «Liste der Stolpersteine …» (y equivalentes nl/cs/en/fr/it/hu/sk) -> filas
(nombre, dirección, coordenadas, inscripción, fechas) con atribución por artículo. CC BY-SA 4.0.
Necesita mwparserfromhell (venv: /workspace/kl-wp-research/venv). Salida: _v47/wp-filas.json"""
import json, re, sys, os, glob, html, collections
import mwparserfromhell as mwp
D = os.path.dirname(os.path.abspath(__file__))

def tname(t): return str(t.name).strip().replace('_', ' ').lower()
def pval(t, *names):
    for n in names:
        if t.has(n):
            v = str(t.get(n).value).strip()
            if v: return v
    return ''

def dms(v):
    v = v.strip()
    try: return float(v)
    except ValueError: pass
    p = [x for x in re.split(r'[/\s]+', v) if x]
    if not p: return None
    sgn = -1 if p[-1].upper() in ('S', 'W') else 1
    nums = []
    for x in p:
        try: nums.append(float(x.replace(',', '.')))
        except ValueError: pass
    if not nums: return None
    val = nums[0] + (nums[1] / 60 if len(nums) > 1 else 0) + (nums[2] / 3600 if len(nums) > 2 else 0)
    return sgn * val

def coord_from_template(t):
    n = tname(t)
    if n in ('coordinate', 'koordinate'):
        la, lo = pval(t, 'NS'), pval(t, 'EW')
        if la and lo:
            a, b = dms(la), dms(lo)
            if a is not None and b is not None: return a, b
    if n in ('coord', 'coördinaten', 'coordinaten', 'souřadnice', 'súradnice', 'koord', 'coordinate decimali', 'coord dec'):
        ps = [str(p.value).strip() for p in t.params if not p.showkey]
        try:
            if len(ps) >= 2 and all(re.fullmatch(r'-?\d+(\.\d+)?', x) for x in ps[:2]) and not (len(ps) > 2 and ps[2].upper() in ('N', 'S', 'E', 'W', 'O')) and not (len(ps) > 3 and ps[3].upper() in ('N', 'S')): return float(ps[0]), float(ps[1])
            # d|m|s|N|d|m|s|E  o d|m|N|d|m|E
            for k in (4, 3, 2):
                if len(ps) >= 2 * k and ps[k - 1].upper() in ('N', 'S') and ps[2 * k - 1].upper() in ('E', 'W', 'O'):
                    def f(xs, h):
                        v = sum(float(x or 0) / 60 ** i for i, x in enumerate(xs)); return -v if h.upper() in ('S', 'W') else v
                    return f(ps[:k - 1], ps[k - 1]), f(ps[k:2 * k - 1], ps[2 * k - 1])
        except ValueError: pass
        la, lo = pval(t, 'lat', 'NS', 'latitude'), pval(t, 'long', 'lon', 'EW', 'longitude')
        if la and lo:
            a, b = dms(la), dms(lo)
            if a is not None and b is not None: return a, b
    return None

class Coord(tuple):
    def __new__(cls, a, b, cc=''):
        o = tuple.__new__(cls, (a, b)); o.cc = cc; return o
OSMLINK = re.compile(r'mlat=(-?\d+\.\d+)&(?:amp;)?mlon=(-?\d+\.\d+)')
GEOHACK = re.compile(r'params=(\d+\.\d+)_N_(\d+\.\d+)_E')
def find_coord(wc):
    for t in wc.filter_templates(recursive=True):
        c = coord_from_template(t)
        if c and 30 < c[0] < 72 and -25 < c[1] < 45:
            reg = pval(t, 'region') or ''
            m = re.search(r'region:([A-Z]{2})', pval(t, 'type', '9', '10') + ' ' + ' '.join(str(p.value) for p in t.params))
            cc = (reg[:2].upper() if re.match(r'[A-Za-z]{2}', reg) else (m.group(1) if m else ''))
            return Coord(c[0], c[1], cc)
    s = str(wc)
    for rx in (OSMLINK, GEOHACK):
        m = rx.search(s)
        if m:
            c = (float(m.group(1)), float(m.group(2)))
            if 30 < c[0] < 72 and -25 < c[1] < 45: return c
    return None

BR = re.compile(r'<br\s*/?>|\n', re.I)
def plain(wc, keep_lines=False):
    s = str(wc)
    s = re.sub(r'<ref[^>]*/>', '', s); s = re.sub(r'<ref.*?</ref>', '', s, flags=re.S | re.I); s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    if keep_lines: s = BR.sub(' ¶ ', s)
    try:
        c = mwp.parse(s)
        for t in c.filter_templates(recursive=False):
            n = tname(t)
            rep = ''
            if n in ('sortnaam', 'sortname'):
                ps = [str(p.value).strip() for p in t.params if not p.showkey]
                rep = ' '.join(x for x in ps[:2] if x)
            elif n == 'personzelle':
                ps = [str(p.value).strip() for p in t.params if not p.showkey]
                rep = ' '.join(x for x in ps[:2] if x)
                if len(ps) > 2 and ps[2]: rep = ps[2] + ' ' + rep
            elif n in ('nowrap', 'nobr', 'lang', 'center', 'smallcaps', 'kapitälchen', 'small'):
                ps = [str(p.value) for p in t.params if not p.showkey]
                rep = ps[-1] if ps else ''
            elif n in ('zitat', 'quote', 'citaat', 'citace', 'citát', 'citation', 'citazione', 'idézet', 'cquote', 'blockquote'):
                rep = pval(t, '1', 'Text', 'text', 'quote')
            elif n in ('datumzelle', 'dts', 'sortdate'):
                ps = [str(p.value).strip() for p in t.params if not p.showkey]
                rep = ps[0] if ps else ''
            try: c.replace(t, rep)
            except ValueError: pass
        s = c.strip_code(normalize=True, collapse=True, keep_template_params=False)
    except Exception:
        s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = html.unescape(re.sub(r'<[^>]+>', ' ', s)).replace('\xad', '')
    if keep_lines:
        parts = [re.sub(r'\s+', ' ', x).strip(" '") for x in s.split('¶')]
        return '|'.join(x for x in parts if x)
    return re.sub(r'\s+', ' ', s).strip()

IMGLINK = re.compile(r'\[\[\s*(?:Datei|File|Bild|Image|Bestand|Soubor|Fájl|Súbor|Fichier|Plik)\s*:(?:[^\[\]]|\[\[[^\]]*\]\])*\]\]', re.I)
def clean_addr(c):
    s = re.sub(r'\[https?://[^\]]*\]', '', str(c)); s = IMGLINK.sub('', s)
    s = re.sub(r'<gallery.*?</gallery>', '', s, flags=re.S | re.I)
    s = re.sub(r'<br\s*/?>|\n', ', ', s, flags=re.I)
    a = plain(s)
    a = re.sub(r'\b\d+(?:x\d+)?px\b', '', a); a = re.sub(r'\(\s*\)', '', a)
    a = re.sub(r'\s*\|.*$', '', a)
    a = re.sub(r'\s*,\s*(,\s*)+', ', ', re.sub(r'\s+', ' ', a))
    a = re.sub(r'-,\s+', '-', a)
    return a.strip(' ,;')

def persons(wc):
    out = []
    for t in wc.filter_templates(recursive=True):
        if tname(t) in ('personzelle', 'sortnaam', 'sortname'):
            ps = [str(p.value).strip() for p in t.params if not p.showkey]
            if tname(t) != 'personzelle': ps = ps[:2]
            if len(ps) >= 2:
                first, last = plain(ps[0]), plain(ps[1])
                title = plain(ps[2]) if len(ps) > 2 else ''
                out.append(' '.join(x for x in (title, first, last) if x))
    return out

ROLE = [
 ('img', r'^(stolperstein|stolpersteine|bild|bilder|foto|fotos|afbeelding|foto\'s|kámen|kameň|obrázek|image|photo|picture|immagine|kép|fotografie|fotka|imagen|imatge|slika|tlakovec spomina|kamen spoticanja)$'),
 ('insc', r'inschrift|übersetzung|inscriptie|tekst|nápis|inscription|iscrizione|felirat|text|inscripci|napis|natpis'),
 ('date', r'verlegedatum|verlege\s*datum|datum|date|data|dátum|plaatsing|uložení|dátum|laid|fecha|posada|postavlj'),
 ('place', r'verlegeort|verlegort|standort|adresse|^ort$|ort,|lage|adres|locatie|místo|adresa|address|location|lieu|luogo|indirizzo|cím|helyszín|umiestnenie|hely|ubicazione|lugar|lloc|naslov|direcci|adreça'),
 ('name', r'name|naam|jméno|nom|nome|név|person|meno|imię|osoba|wie|^ime\b|ime i prezime'),
 ('life', r'leben|leven|život|life|vita|élet|biograf|anmerkung|notes|notizie|poznámk|vida|življenje'),
 ('coord', r'koordinat|coord|souřadn|coordenad'),
]
def role(h):
    h = plain(h).lower()
    if not h: return 'coord?'
    for r, rx in ROLE:
        if re.search(rx, h): return r
    return '?'

def table_rows(tbl):
    """devuelve (cabeceras, filas[list[wikicode|None]]) con rowspan/colspan resueltos"""
    rows = []; loose = []
    for n in tbl.contents.nodes:
        if not isinstance(n, mwp.nodes.Tag): continue
        tg = str(n.tag).lower()
        if tg in ('td', 'th'): loose.append(n)
        elif tg == 'tr':
            if loose: rows.append(loose); loose = []
            rows.append(n)
    if loose: rows.append(loose)
    header = None; grid = []; carry = {}
    for tr in rows:
        nodes = tr if isinstance(tr, list) else tr.contents.nodes
        cells = [n for n in nodes if isinstance(n, mwp.nodes.Tag) and str(n.tag).lower() in ('td', 'th')]
        if not cells: continue
        if all(str(c.tag).lower() == 'th' for c in cells) and header is None:
            header = []
            for c in cells:
                cs = int(re.sub(r'\D', '', str(c.get('colspan').value)) or 1) if c.has('colspan') else 1
                header += [c.contents] * cs
            continue
        out = []; col = 0; it = iter(cells)
        pending = list(cells)
        while pending or col in carry:
            if col in carry:
                wc, left = carry[col]; out.append(wc)
                if left <= 1: del carry[col]
                else: carry[col] = (wc, left - 1)
                col += 1; continue
            c = pending.pop(0)
            def iv(a):
                try: return max(1, int(re.sub(r'[^\d]', '', str(c.get(a).value)) or 1))
                except Exception: return 1
            rs = iv('rowspan') if c.has('rowspan') else 1
            cs = iv('colspan') if c.has('colspan') else 1
            for k in range(cs):
                out.append(c.contents)
                if rs > 1: carry[col] = (c.contents, rs - 1)
                col += 1
            if col > 40: break
        grid.append(out)
    return header, grid

JG = re.compile(r'\b(?:JG\.?|JAHRGANG|GEB(?:OREN)?\.?|NAR\.|ROČ\.?|NATA|NATO|GEBOREN|BORN|NÉE?|SZÜL\.?|ROK NAR\.?)\s*(?:\d{1,2}\.\s*\d{1,2}\.\s*)?((?:18|19)\d\d)\b', re.I)
def mk(rec, page):
    i = rec.get('i') or ''
    m = JG.search(i)
    if m and 'b' not in rec: rec['b'] = m.group(1)
    rec['wp'] = page['lang'] + ':' + page['title']
    return rec

def name_from_insc(i):
    if not i: return ''
    ls = [x.strip() for x in i.split('|') if x.strip()]
    for k, l in enumerate(ls[:3]):
        if re.match(r'(?i)^(hier|zde|tu|itt|qui|ici|here|alhier|in dit huis|hier woonde|hier wohnte|hier lebte|hier lernte|hier arbeitete|hier praktizierte|hier wirkte|hier lehrte|v tomto|w tym|ebben)\b', l):
            rest = re.sub(r'(?i)^(hier|zde|itt|qui|ici|here)\s+(wohnte|lebte|lernte|arbeitete|wirkte|lehrte|praktizierte|woonde|leefde|bydlel[a]?|žil[a]?|lakott|abitava|habitait|lived|wohnten)\s*', '', l).strip()
            if len(re.findall(r'[A-Za-zÀ-ž]{2,}', rest)) >= 2: return rest
            if k + 1 < len(ls):
                nxt = ls[k + 1]
                if k + 2 < len(ls) and len(nxt.split()) == 1 and not re.search(r'\d', ls[k + 2]) and not re.match(r'(?i)(jg|geb|deport|flucht|verhaftet)', ls[k + 2]): nxt += ' ' + ls[k + 2]
                return nxt
    return ''

def titlecase(n):
    if n.isupper(): return ' '.join(w.capitalize() if not re.fullmatch(r'[IVX]+\.?', w) else w for w in n.split())
    return n

def parse_page(page):
    wc = mwp.parse(page['text']); recs = []
    # 1) plantillas de fila (de: Stolpersteinliste Tabellenzeile)
    prev = {}
    for t in wc.filter_templates(recursive=False):
        if tname(t) != 'stolpersteinliste tabellenzeile': continue
        ns, ew = pval(t, 'NS'), pval(t, 'EW')
        ort = pval(t, 'Ort')
        r = {}
        if ns and ew and dms(ns) is not None and dms(ew) is not None:
            r['la'], r['lo'] = dms(ns), dms(ew)
            if re.match(r'[A-Za-z]{2}', pval(t, 'Region')): r['rcc'] = pval(t, 'Region')[:2].upper()
        elif ort in ('0', '') and 'la' in prev:
            r['la'], r['lo'] = prev['la'], prev['lo']
            if prev.get('rcc'): r['rcc'] = prev['rcc']
        a = plain(ort) if ort not in ('0', '') else prev.get('a', '')
        if a: r['a'] = a
        r['n'] = ' '.join(x for x in (plain(pval(t, 'NameTitel')), plain(pval(t, 'Vorname')), plain(pval(t, 'NameArtikel')), plain(pval(t, 'Name'))) if x)
        ins = pval(t, 'Inschrift')
        if ins: r['i'] = plain(ins, keep_lines=True)
        img = pval(t, 'Bild')
        if img: r['img'] = img.replace('_', ' ')
        ld = pval(t, 'Verlegedatum')
        if re.fullmatch(r'\d{4}(-\d\d(-\d\d)?)?', ld): r['laid'] = ld
        prev = r
        recs.append(mk(r, page))
    # 1b) it: {{Pietre d'inciampo|dataN|luogoN|coordinateN|immagineN|scrittaN|cennibiograficiN}} ('unito' = como la anterior)
    for t in wc.filter_templates(recursive=True):
        if tname(t) not in ("pietre d'inciampo", "pietre d'inciampo/aggiungi"): continue
        prev = {}
        for k in range(1, 400):
            if not any(t.has(x + str(k)) for x in ('scritta', 'luogo', 'cennibiografici', 'immagine')):
                if k > 1: break
                continue
            r = {}
            luogo = pval(t, 'luogo%d' % k); co = pval(t, 'coordinate%d' % k)
            if luogo.lower() == 'unito' or (not luogo and prev):
                for x in ('a', 'la', 'lo'):
                    if x in prev: r[x] = prev[x]
            else:
                if luogo: r['a'] = plain(luogo)
                c = find_coord(mwp.parse(co)) if co else None
                if c:
                    r['la'], r['lo'] = round(c[0], 7), round(c[1], 7)
                    if getattr(c, 'cc', ''): r['rcc'] = c.cc
            if 'la' not in r and co and co.lower() != 'unito':
                c = find_coord(mwp.parse(co))
                if c: r['la'], r['lo'] = round(c[0], 7), round(c[1], 7)
            sc = pval(t, 'scritta%d' % k)
            if sc: r['i'] = plain(sc, keep_lines=True)
            cb = pval(t, 'cennibiografici%d' % k)
            m = re.search(r"'''(.+?)'''", cb)
            n = plain(m.group(1)) if m else ''
            if not n and r.get('i'):
                ls = r['i'].split('|'); n = titlecase(ls[1]) if len(ls) > 1 and re.match(r'(?i)qui', ls[0]) else ''
            img = pval(t, 'immagine%d' % k)
            if img: r['img'] = img.replace('_', ' ')
            prev = r
            if n: r['n'] = n; recs.append(mk(dict(r), page))
    # 2) tablas
    for tbl in wc.filter_tags(matches=lambda n: str(n.tag).lower() == 'table', recursive=True):
        try: header, grid = table_rows(tbl)
        except Exception as e: print('tabla', page['title'], e, file=sys.stderr); continue
        roles = [role(h) for h in header] if header else []
        for row in grid:
            if len(row) < 2: continue
            byrole = collections.defaultdict(list)
            for k, c in enumerate(row):
                byrole[roles[k] if k < len(roles) else '?'].append(c)
            rowtxt = mwp.parse(''.join(str(c) for c in row))
            co = None
            for c in byrole.get('place', []) + byrole.get('coord', []) + byrole.get('coord?', []):
                co = find_coord(c) if c is not None else None
                if co: break
            if not co: co = find_coord(rowtxt)
            ps = []
            for c in byrole.get('name', []) + byrole.get('life', []):
                ps = persons(c)
                if ps: break
            if not ps: ps = persons(rowtxt)
            ins = ''
            for c in byrole.get('insc', []):
                ins = plain(c, keep_lines=True)
                if ins: break
            addr = ''
            for c in byrole.get('place', []):
                addr = clean_addr(c)
                if addr: break
            img = ''
            for f in re.findall(r'\[\[\s*(?:Datei|File|Bild|Image|Bestand|Soubor|Fájl|Súbor|Fichier|Plik)\s*:\s*([^|\]]+)', str(rowtxt), flags=re.I):
                img = f.strip().replace('_', ' '); break
            laid = ''
            for c in byrole.get('date', []):
                p = plain(c); m = re.search(r'(\d{4}-\d\d-\d\d)|(\d{1,2})\.\s?(\d{1,2})\.\s?(\d{4})', str(c) + ' ' + p)
                if m: laid = m.group(1) or '%s-%02d-%02d' % (m.group(4), int(m.group(3)), int(m.group(2)))
                break
            if not ps:
                n = ''
                for c in byrole.get('name', []):
                    n = plain(c, keep_lines=True).split('|')[0]
                    n = re.split(r'\s+(?:wurde|was|est|nacque|se narodil|született|werd|kam|lebte|war)\b|[,(;]|\s[–-]\s', n)[0].strip()
                    if n: break
                if not n: n = name_from_insc(ins)
                n = re.sub(r"^(?:dr\.?\s|prof\.?\s)?", lambda m: m.group(0), n)
                ps = [titlecase(n)] if n else []
            if not ps: continue
            if not (co or addr or ins): continue
            for n in ps:
                n = re.sub(r'\s+', ' ', n).strip(" .,;:'\"")
                if len(n) < 3 or len(n) > 80 or not re.search(r'[A-Za-zÀ-ž]', n): continue
                r = {'n': n}
                if co:
                    r['la'], r['lo'] = round(co[0], 7), round(co[1], 7)
                    if getattr(co, 'cc', ''): r['rcc'] = co.cc
                if addr: r['a'] = addr[:200]
                if ins: r['i'] = ins[:600]
                if img: r['img'] = img
                if laid: r['laid'] = laid
                recs.append(mk(r, page))
    return recs

if __name__ == '__main__':
    out = []; stats = collections.Counter()
    files = sys.argv[1:] or sorted(glob.glob(D + '/wp-raw/*.jsonl'))
    pages = {}
    for f in files:
        for l in open(f):
            p = json.loads(l); pages[(p['lang'], p['title'])] = p
    for k, p in sorted(pages.items()):
        try: rs = parse_page(p)
        except Exception as e: print('ERR', k, e, file=sys.stderr); stats[p['lang'], 'err'] += 1; continue
        for r in rs: r['revid'] = p['revid']
        out += rs; stats[p['lang'], 'pages'] += 1; stats[p['lang'], 'rows'] += len(rs); stats[p['lang'], 'coord'] += sum(1 for r in rs if 'la' in r)
    meta = {(p['lang'] + ':' + p['title']): {'revid': p['revid'], 'timestamp': p['timestamp'], 'pageid': p['pageid']} for p in pages.values()}
    json.dump({'pages': meta, 'rows': out}, open(D + '/wp-filas.json', 'w'), ensure_ascii=False)
    for k, v in sorted(stats.items()): print(k, v)
