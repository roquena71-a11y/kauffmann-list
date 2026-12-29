#!/usr/bin/env python3
"""
v61 — Generador determinista de data/wo2/ (WO2 Personen Oorlogsbronnen, Stichting WO2Net, CC BY-SA 4.0).
Lee /workspace/v61-wo2-personen/wo2-v61.sqlite (extraído EXCLUSIVAMENTE de los grafos
personen [CC BY-SA 4.0] y thesaurus [CC0 1.0]; nunca collecties [CC BY-NC-SA 4.0]).

Garantías:
- Separación total de data/lamparas/ (CC0) y data/cdec/ (CC BY 4.0).
- Solo víctimas fallecidas 1933–1945 (sin supervivientes ni colaboradores ni militares/bombardeos sin persecución).
- Deduplicación estricta contra 103.615 placas, 113.315 lámparas CC0 (incluyendo P9155 y P13306) y 6.794 lámparas CDEC.
- Separación espacial: >= 60 m de toda placa y >= 8 m de toda lámpara (CC0, CDEC y WO2).
"""
import collections
import glob
import json
import math
import os
import re
import shutil
import sqlite3
import sys
import time
import unicodedata

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTD = os.path.join(REPO, "data", "wo2")
DB_PATH = "/workspace/v61-wo2-personen/wo2-v61.sqlite"
P9155_PATH = "/workspace/v61-wo2-personen/wd_p9155_jm.json"
P13306_PATH = "/workspace/v61-wo2-personen/wd_p13306_ob.json"

VERSION = 61
FUENTE = "WO2 Personen Oorlogsbronnen — Stichting WO2Net"
FUENTE_URL = "https://data.oorlogsbronnen.nl/datasets"
LIC_URL = "https://creativecommons.org/licenses/by-sa/4.0/"
M_LAT = 111320.0
SP = 8.0
CLEAR = 60.0
R_IN = 40.0
H = 100.0


def norm_text(s: str) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    s = re.sub(r"\s*\{[a-z]{2,3}\}\s*$", "", s)
    s = re.sub(r"\s*\(\s*\d{4}[^)]*\)\s*$", "", s)
    s = re.sub(r"\bv\.?\s*d\.?\b", "van der", s)
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def norm_name_tokens(s: str) -> str:
    return " ".join(sorted(norm_text(s).split()))


def norm_city(s: str) -> str:
    if not s:
        return ""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower().strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    s = re.sub(r"[^a-z0-9\s'-]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def nrm_js(t):
    t = unicodedata.normalize("NFD", str(t or ""))
    t = re.sub("[\u0300-\u036f]", "", t).lower().replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def slug(s):
    s = (s or "").replace("ł", "l").replace("Ł", "L").replace("ß", "ss")
    s = s.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("Ä", "Ae").replace("Ö", "Oe").replace("Ü", "Ue")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "x"


def sort_key(name):
    toks = [t for t in nrm_js(name).split() if t]
    if not toks:
        return ""
    return toks[-1] + " " + " ".join(toks)


def hav(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(a))


ADDR_ALIASES = {
    "a'dam": "Amsterdam", "adam": "Amsterdam", "amsterdam": "Amsterdam",
    "r'dam": "Rotterdam", "rotterdam": "Rotterdam",
    "'s-gravenhage": "Den Haag", "'s gravenhage": "Den Haag",
    "s-gravenhage": "Den Haag", "s gravenhage": "Den Haag",
    "den haag": "Den Haag", "the hague": "Den Haag",
    "'s-hertogenbosch": "'s-Hertogenbosch", "'s hertogenbosch": "'s-Hertogenbosch",
    "den bosch": "'s-Hertogenbosch",
    "leeuwarden": "Leeuwarden",
    "berlijn": "Berlijn", "berlin": "Berlijn",
    "wenen": "Wenen", "vienna": "Wenen",
    "keulen": "Keulen", "koln": "Keulen",
    "antwerpen": "Antwerpen", "brussel": "Brussel",
    "parijs": "Parijs", "londen": "Londen",
    "frankfurt am main": "Frankfurt am Main", "frankfurt a/m": "Frankfurt am Main",
    "frankfurt": "Frankfurt am Main",
}

NL_TO_EN = {
    "Den Haag": "The Hague",
    "Berlijn": "Berlin",
    "Wenen": "Vienna",
    "Keulen": "Cologne",
    "Antwerpen": "Antwerp",
    "Brussel": "Brussels",
    "Parijs": "Paris",
    "Londen": "London",
    "Warschau": "Warsaw",
    "Praag": "Prague",
    "Boedapest": "Budapest",
    "Boekarest": "Bucharest",
    "Kopenhagen": "Copenhagen",
    "Milaan": "Milan",
    "Venetië": "Venice",
    "Turijn": "Turin",
    "Genua": "Genoa",
    "Napels": "Naples",
    "München": "Munich",
    "Neurenberg": "Nuremberg",
    "Keulen": "Cologne",
    "Aken": "Aachen",
    "Kleef": "Kleve",
    "Emmerik": "Emmerich",
    "Brugge": "Bruges",
    "Gent": "Ghent",
    "Luik": "Liège",
    "Leuven": "Leuven",
    "Mechelen": "Mechelen",
    "Oostende": "Ostend",
}

EXCLUDED_PLACES = {
    "nederland", "netherlands", "holland", "duitsland", "germany", "polen", "poland",
    "belgie", "belgium", "frankrijk", "france", "oostenrijk", "austria",
    "tsjechoslowakije", "czechoslovakia", "tsjechie", "rusland", "russia",
    "sovjet-unie", "nederlands-indie", "indonesie", "suriname", "curacao",
    "onbekend", "unknown", "buitenland", "vow", "cbr", "europa", "midden-europa",
    "oost-europa", "west-europa", "noord-holland", "zuid-holland", "gelderland",
    "limburg", "overijssel", "friesland", "drenthe", "zeeland", "noord-brabant",
    "flevoland", "hongarije", "roemenie", "litouwen", "letland", "estland",
    "oekraine", "italie", "zwitserland", "verenigd koninkrijk", "engeland",
    "groot-brittannie", "verenigde staten", "usa", "amerika", "denemarken",
    "zweden", "noorwegen", "spanje", "portugal", "griekenland", "joegoslavie",
    "bulgarije", "luxemburg", "belgisch congo", "palestina", "israel",
    "pruisen", "silezie", "beieren", "saksen", "westfalen", "rijnland",
    "galicie", "bohemen", "moravie", "elzas", "lotharingen", "pommeren",
    "oost-pruisen", "hannover", "baden", "wurttemberg", "hessen", "thuringen",
    "westerbork", "kamp westerbork", "hooghalen", "auschwitz", "auschwitz-birkenau",
    "birkenau", "sobibor", "treblinka", "belzec", "chelmno", "majdanek",
    "bergen-belsen", "theresienstadt", "terezin", "dachau", "buchenwald",
    "sachsenhausen", "neuengamme", "ravensbruck", "mauthausen", "flossenburg",
    "gross-rosen", "stutthof", "natzweiler", "mittelbau-dora", "dora",
    "kamp vught", "kamp amersfoort", "kamp erika", "kamp schoorl",
    "dossinkazerne", "kazerne dossin", "drancy", "oranjehotel",
    "blechhammer", "monowitz", "buna", "tröbitz", "trobitz",
    "barneveld", "de schaffelaar",
}


def place_ring_fast(la0, lo0, n, near_plaques, near_lamps):
    """Colocación rápida en anillos con grilla espacial local en metros.
    Garantiza >= 60 m a toda placa (CLEAR) y >= 8 m a toda lámpara (SP)."""
    cos0 = math.cos(math.radians(la0))
    # Index plaques in 64m grid cells
    p_cell = CLEAR + 2.0
    p_grid = collections.defaultdict(list)
    for pla, plo in near_plaques:
        px = (plo - lo0) * M_LAT * cos0
        py = (pla - la0) * M_LAT
        p_grid[(int(math.floor(px / p_cell)), int(math.floor(py / p_cell)))].append((px, py))

    # Index existing lamps in 10m grid cells
    l_cell = SP + 2.0
    l_grid = collections.defaultdict(list)
    for lla, llo in near_lamps:
        lx = (llo - lo0) * M_LAT * cos0
        ly = (lla - la0) * M_LAT
        l_grid[(int(math.floor(lx / l_cell)), int(math.floor(ly / l_cell)))].append((lx, ly))

    c2 = (CLEAR + 0.15) ** 2   # 60.15m margin against float rounding
    s2 = (SP + 0.10) ** 2      # 8.10m margin against float rounding
    pts = []
    r = R_IN
    max_r = 3500.0
    while len(pts) < n and r <= max_r:
        cnt = max(6, int(math.floor(2 * math.pi * r / (SP + 0.15))))
        for i in range(cnt):
            if len(pts) >= n:
                break
            ang = 2 * math.pi * i / cnt
            x, y = r * math.cos(ang), r * math.sin(ang)

            # Check plaques
            pcx, pcy = int(math.floor(x / p_cell)), int(math.floor(y / p_cell))
            ok = True
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for px, py in p_grid.get((pcx + dx, pcy + dy), ()):
                        if (x - px) ** 2 + (y - py) ** 2 < c2:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if not ok:
                continue

            # Check lamps
            lcx, lcy = int(math.floor(x / l_cell)), int(math.floor(y / l_cell))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for lx, ly in l_grid.get((lcx + dx, lcy + dy), ()):
                        if (x - lx) ** 2 + (y - ly) ** 2 < s2:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if ok:
                pts.append((la0 + y / M_LAT, lo0 + x / (M_LAT * cos0), r))
                l_grid[(lcx, lcy)].append((x, y))
        r += SP + 0.15
    return pts


def depurar():
    """Quita retiradas y cuarentena de data/wo2 sin mover el resto de lámparas."""
    sys.path.append(REPO)
    from pipeline.quarantine import blocked_ids
    blocked = blocked_ids()
    ip = os.path.join(OUTD, "index.json")
    idx = json.load(open(ip, encoding="utf-8"))
    for e in idx["ciudades"]:
        p = os.path.join(OUTD, "c", e["k"] + ".json")
        d = json.load(open(p, encoding="utf-8"))
        keep = [x for x in d["lamps"] if x["id"] not in blocked]
        if len(keep) == len(d["lamps"]):
            continue
        if not keep:
            raise SystemExit(e["k"] + ": la ciudad quedaría vacía; regenera data/wo2")
        nn = sum(1 for x in keep if x.get("t") == "n")
        d["lamps"] = keep
        d["meta"].update(n=len(keep), nn=nn)
        e["n"] = len(keep)
        if nn:
            e["nn"] = nn
        else:
            e.pop("nn", None)
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    for ch in idx["buscar"]:
        p = os.path.join(OUTD, "buscar", ch + ".json")
        d = json.load(open(p, encoding="utf-8"))
        rows = [r for r in d["p"] if r[0] not in blocked]
        if len(rows) != len(d["p"]):
            d["p"] = rows
            json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    idx["n"] = sum(e["n"] for e in idx["ciudades"])
    idx["nn"] = sum(e.get("nn", 0) for e in idx["ciudades"])
    json.dump(idx, open(ip, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(idx["n"], "lámparas WO2")


def main():
    if "--depurar" in sys.argv:
        return depurar()
    t0 = time.time()
    wd_to_jm = json.load(open(P9155_PATH, encoding="utf-8"))
    wd_to_ob = json.load(open(P13306_PATH, encoding="utf-8"))

    # 1. Index ALL 103,615 plaques (for dedup AND spatial clearance)
    plaque_qids = set()
    plaque_jm_ids = set()
    plaque_ob_uuids = set()
    plaque_name_by_dy = set()
    plaque_name_by_city = set()
    plaque_toks_by_city = set()
    plaque_name_by_nl = set()
    plaque_pts = []

    v38s = json.load(open(os.path.join(REPO, "data", "v38", "search.json"), encoding="utf-8"))
    for i in range(len(v38s["id"])):
        pid = v38s["id"][i] or ""
        name = v38s["n"][i] or ""
        addr = v38s["a"][i] or ""
        city = v38s["c"][i] or ""
        cc = (v38s["cc"][i] or "").upper()
        by = (v38s["b"][i] or "")[:4]
        if pid.startswith("Q"):
            plaque_qids.add(pid)
            for jm in wd_to_jm.get(pid, []):
                plaque_jm_ids.add(jm)
            for ob in wd_to_ob.get(pid, []):
                plaque_ob_uuids.add(ob.lower())
        nn = norm_text(name)
        nt = norm_name_tokens(name)
        cities = set()
        if city and not city.isdigit():
            cities.add(norm_city(city))
        if addr:
            parts = [p.strip() for p in addr.split(",") if p.strip()]
            if parts:
                cities.add(norm_city(parts[-1]))
        if nn and by.isdigit():
            if cc == "NL":
                plaque_name_by_nl.add((nn, by))
            for nc in cities:
                if nc:
                    plaque_name_by_city.add((nn, by, nc))
                    plaque_toks_by_city.add((nt, by, nc))

    plaque_files = [os.path.join(REPO, "data", "stones.json")] + sorted(glob.glob(os.path.join(REPO, "data", "*-added-*.json")))
    for pf in plaque_files:
        d = json.load(open(pf, encoding="utf-8"))
        rows = []
        if isinstance(d, dict):
            for k in ("stones", "items", "records", "added"):
                if isinstance(d.get(k), list):
                    rows = d[k]
                    break
        elif isinstance(d, list):
            rows = d
        for r in rows:
            if not isinstance(r, dict):
                continue
            la, lo = r.get("la"), r.get("lo")
            if isinstance(la, (int, float)) and isinstance(lo, (int, float)):
                plaque_pts.append((float(la), float(lo)))
            qid = r.get("wd") or (r.get("id") if str(r.get("id", "")).startswith("Q") else None)
            if qid and str(qid).startswith("Q"):
                plaque_qids.add(qid)
                for jm in wd_to_jm.get(qid, []):
                    plaque_jm_ids.add(jm)
                for ob in wd_to_ob.get(qid, []):
                    plaque_ob_uuids.add(ob.lower())
            nn = norm_text(r.get("n") or "")
            by = str(r.get("b") or "")[:4]
            dy = str(r.get("d") or "")[:4]
            if nn and by.isdigit() and dy.isdigit():
                plaque_name_by_dy.add((nn, by, dy))

    # 2. Index ALL 113,315 WD CC0 lamps + 6,794 CDEC lamps (dedup + spatial clearance + existing city keys)
    wd_lamp_qids = set()
    wd_lamp_jm_ids = set()
    wd_lamp_ob_uuids = set()
    wd_lamp_name_by_dy = set()
    wd_lamp_toks_by_dy = set()
    wd_lamp_name_bd = set()
    wd_lamp_name_dd = set()
    wd_lamp_name_by_city = set()
    existing_lamp_pts = []

    lidx = json.load(open(os.path.join(REPO, "data", "lamparas", "index.json"), encoding="utf-8"))
    cidx = json.load(open(os.path.join(REPO, "data", "cdec", "index.json"), encoding="utf-8"))

    existing_cities = []
    existing_keys = set()
    for c in lidx["ciudades"]:
        existing_cities.append(c)
        existing_keys.add(c["k"])
    for c in cidx["ciudades"]:
        if c["k"] not in existing_keys:
            existing_cities.append(c)
            existing_keys.add(c["k"])

    sys.path.append(REPO)
    from pipeline.quarantine import blocked_ids, quarantined_lamps
    blocked = blocked_ids()
    for qid in sorted(x for x in blocked if x.startswith("Q")):
        wd_lamp_qids.add(qid)
        wd_lamp_jm_ids.update(wd_to_jm.get(qid, []))
        wd_lamp_ob_uuids.update(ob.lower() for ob in wd_to_ob.get(qid, []))
    lamp_docs = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(REPO, "data", "lamparas", "c", "*.json"))]
    for d in lamp_docs + [{"meta": {}, "lamps": quarantined_lamps()}]:
        meta = d.get("meta", {})
        c_nl = norm_city(meta.get("ciudad", ""))
        c_en = norm_city(meta.get("ciudad_en", ""))
        for r in d.get("lamps", []):
            existing_lamp_pts.append((float(r["la"]), float(r["lo"])))
            qid = r.get("id", "")
            if qid.startswith("Q"):
                wd_lamp_qids.add(qid)
                for jm in wd_to_jm.get(qid, []):
                    wd_lamp_jm_ids.add(jm)
                for ob in wd_to_ob.get(qid, []):
                    wd_lamp_ob_uuids.add(ob.lower())
            nn = norm_text(r.get("n", ""))
            nt = norm_name_tokens(r.get("n", ""))
            bd = r.get("b", "") or ""
            dd = r.get("d", "") or ""
            by = bd[:4] if len(bd) >= 4 else ""
            dy = dd[:4] if len(dd) >= 4 else ""
            if nn and by.isdigit() and dy.isdigit():
                wd_lamp_name_by_dy.add((nn, by, dy))
                wd_lamp_toks_by_dy.add((nt, by, dy))
            if nn and len(bd) == 10:
                wd_lamp_name_bd.add((nn, bd))
            if nn and len(dd) == 10:
                wd_lamp_name_dd.add((nn, dd))
            if nn and by.isdigit():
                if c_nl: wd_lamp_name_by_city.add((nn, by, c_nl))
                if c_en: wd_lamp_name_by_city.add((nn, by, c_en))

    cdec_name_by_dy = set()
    cdec_name_bd = set()
    cdec_name_dd = set()
    cdec_name_by_city = set()
    for f in glob.glob(os.path.join(REPO, "data", "cdec", "c", "*.json")):
        d = json.load(open(f, encoding="utf-8"))
        meta = d.get("meta", {})
        c_it = norm_city(meta.get("ciudad", ""))
        for r in d.get("lamps", []):
            existing_lamp_pts.append((float(r["la"]), float(r["lo"])))
            nn = norm_text(r.get("n", ""))
            bd = r.get("b", "") or ""
            dd = r.get("d", "") or ""
            by = bd[:4] if len(bd) >= 4 else ""
            dy = dd[:4] if len(dd) >= 4 else ""
            if nn and by.isdigit() and dy.isdigit():
                cdec_name_by_dy.add((nn, by, dy))
            if nn and len(bd) == 10:
                cdec_name_bd.add((nn, bd))
            if nn and len(dd) == 10:
                cdec_name_dd.add((nn, dd))
            if nn and by.isdigit() and c_it:
                cdec_name_by_city.add((nn, by, c_it))

    print(f"Indexed spatial points: plaques={len(plaque_pts)}, existing_lamps={len(existing_lamp_pts)} ({time.time()-t0:.1f}s)", flush=True)

    # Spatial grids (0.05 deg cells ~ 5.5 km) for fast neighborhood lookup
    p_grid = collections.defaultdict(list)
    for la, lo in plaque_pts:
        p_grid[(int(math.floor(la * 20)), int(math.floor(lo * 20)))].append((la, lo))
    l_grid = collections.defaultdict(list)
    for la, lo in existing_lamp_pts:
        l_grid[(int(math.floor(la * 20)), int(math.floor(lo * 20)))].append((la, lo))

    def query_grid(g, la, lo):
        cx, cy = int(math.floor(la * 20)), int(math.floor(lo * 20))
        out = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for pla, plo in g.get((cx + dx, cy + dy), ()):
                    if abs(pla - la) < 0.05 and abs(plo - lo) < 0.07:
                        out.append((pla, plo))
        return out

    # 3. Load WO2 Thesaurus places (CC0 1.0)
    conn = sqlite3.connect(DB_PATH)
    places_by_uri = {}
    places_by_norm_name = {}
    for uri, lnl, len_, lat, lon, em, br in conn.execute("SELECT * FROM thesaurus_places"):
        if "/kampen/" in uri or lat is None or lon is None:
            continue
        if not (34.0 <= lat <= 72.0 and -11.0 <= lon <= 45.0):
            continue
        label = lnl or len_ or ""
        nc = norm_city(label)
        if not nc or nc in EXCLUDED_PLACES:
            continue
        en_name = len_ or NL_TO_EN.get(label, "") or label
        info = {"uri": uri, "label": label, "label_en": en_name, "lat": lat, "lon": lon, "norm": nc}
        places_by_uri[uri] = info
        if nc not in places_by_norm_name or "/locations/" in uri:
            places_by_norm_name[nc] = info

    # Match WO2 city label to existing v60 city key (lamparas or cdec)
    existing_by_norm = collections.defaultdict(list)
    for c in existing_cities:
        for nm in (c.get("c", ""), c.get("en", "")):
            nc = norm_city(nm)
            if nc:
                existing_by_norm[nc].append(c)

    used_keys = set(existing_keys)
    city_meta = {}

    def resolve_city_key(place):
        lbl = place["label"]
        if lbl in city_meta:
            return city_meta[lbl]["k"]
        la, lo = place["lat"], place["lon"]
        en = place["label_en"]
        cands = []
        for nm in (lbl, en, NL_TO_EN.get(lbl, "")):
            nc = norm_city(nm)
            if nc in existing_by_norm:
                cands.extend(existing_by_norm[nc])
        best, best_d = None, 15000.0
        for ex in cands:
            d = hav(la, lo, ex["la"], ex["lo"])
            if d < best_d:
                best, best_d = ex, d
        if best:
            k = best["k"]
            city_meta[lbl] = {
                "k": k, "q": best.get("q", ""), "c": best["c"], "en": best.get("en", ""),
                "la": best["la"], "lo": best["lo"], "a": best.get("a", "wikidata"), "shared": True,
            }
            return k
        base = slug(lbl)
        k = base
        if k in used_keys:
            k = base + "-wo2"
        n_suf = 2
        while k in used_keys:
            k = f"{base}-wo2-{n_suf}"
            n_suf += 1
        used_keys.add(k)
        city_meta[lbl] = {
            "k": k, "q": "", "c": lbl, "en": en if (en and en != lbl) else "",
            "la": round(la, 6), "lo": round(lo, 6), "a": "wo2", "shared": False,
        }
        return k

    # 4. Filter & deduplicate Option B (tier <= 2) — exact same logic as dedup_analyze.py
    seen_jm = set()
    seen_person_key = set()
    by_city = collections.defaultdict(list)
    meta_by_key = {}
    stats = collections.Counter()

    rows = conn.execute("""
        SELECT uri, uuid, tier, name, birth_date, death_date,
               birth_place_uri, birth_place_str, death_place_str,
               datasets_json, jm_url, jm_id, wd_qid, addresses_json
        FROM persons WHERE tier <= 2 ORDER BY tier ASC, jm_id DESC, uri ASC
    """).fetchall()

    for (uri, uuid, tier, name, bd, dd, bp_uri, bp_str, dp_str, ds_json, jm_url, jm_id, wd_qid, addr_json) in rows:
        if not name or not name.strip():
            continue
        if "wo2-" + uuid.lower() in blocked:
            stats["excl_retirada_cuarentena"] += 1
            continue
        dy = (dd or "")[:4]
        by = (bd or "")[:4]
        if not (dy.isdigit() and 1933 <= int(dy) <= 1945):
            stats["excl_1946"] += 1
            continue

        place = None
        place_type = None
        if addr_json and addr_json != "[]":
            for raw_a in json.loads(addr_json):
                na = norm_city(raw_a)
                if not na or na in EXCLUDED_PLACES:
                    continue
                mapped = ADDR_ALIASES.get(na)
                lookup_key = norm_city(mapped) if mapped else na
                if lookup_key in EXCLUDED_PLACES:
                    continue
                if lookup_key in places_by_norm_name:
                    place = places_by_norm_name[lookup_key]
                    place_type = "r"
                    break

        if not place and bp_uri and bp_uri in places_by_uri:
            place = places_by_uri[bp_uri]
            place_type = "n"
        if not place and bp_str:
            nb = norm_city(bp_str)
            mapped = ADDR_ALIASES.get(nb)
            lookup_key = norm_city(mapped) if mapped else nb
            if lookup_key and lookup_key not in EXCLUDED_PLACES and lookup_key in places_by_norm_name:
                place = places_by_norm_name[lookup_key]
                place_type = "n"

        if not place:
            stats["excl_no_city"] += 1
            continue

        nn = norm_text(name)
        nt = norm_name_tokens(name)
        nc = place["norm"]
        uuid_l = (uuid or "").lower()

        # Dedup vs Plaques
        if ((jm_id and jm_id in plaque_jm_ids) or (uuid_l and uuid_l in plaque_ob_uuids) or (wd_qid and wd_qid in plaque_qids)
                or (by.isdigit() and dy.isdigit() and (nn, by, dy) in plaque_name_by_dy)
                or (by.isdigit() and ((nn, by, nc) in plaque_name_by_city or (nt, by, nc) in plaque_toks_by_city or (nn, by) in plaque_name_by_nl))):
            stats["dup_plaque"] += 1
            continue

        # Dedup vs WD CC0 lamps
        if ((jm_id and jm_id in wd_lamp_jm_ids) or (uuid_l and uuid_l in wd_lamp_ob_uuids) or (wd_qid and wd_qid in wd_lamp_qids)
                or (by.isdigit() and dy.isdigit() and ((nn, by, dy) in wd_lamp_name_by_dy or (nt, by, dy) in wd_lamp_toks_by_dy))
                or (bd and len(bd) == 10 and (nn, bd) in wd_lamp_name_bd)
                or (dd and len(dd) == 10 and (nn, dd) in wd_lamp_name_dd)
                or (by.isdigit() and (nn, by, nc) in wd_lamp_name_by_city)):
            stats["dup_wd"] += 1
            continue

        # Dedup vs CDEC lamps
        if ((by.isdigit() and dy.isdigit() and (nn, by, dy) in cdec_name_by_dy)
                or (bd and len(bd) == 10 and (nn, bd) in cdec_name_bd)
                or (dd and len(dd) == 10 and (nn, dd) in cdec_name_dd)
                or (by.isdigit() and (nn, by, nc) in cdec_name_by_city)):
            stats["dup_cdec"] += 1
            continue

        # Internal dedup
        if jm_id and jm_id in seen_jm:
            stats["dup_int"] += 1
            continue
        pkey = (nt, bd or by, dd or dy)
        if pkey in seen_person_key:
            stats["dup_int"] += 1
            continue
        if jm_id:
            seen_jm.add(jm_id)
        seen_person_key.add(pkey)

        ck = resolve_city_key(place)
        meta_by_key[ck] = city_meta[place["label"]]
        rec = {
            "id": f"wo2-{uuid_l}",
            "n": name.strip(),
            "b": (bd or "")[:10],
            "d": (dd or "")[:10],
        }
        if place_type == "n":
            rec["t"] = "n"
        by_city[ck].append(rec)
        stats["kept"] += 1

    print(f"Filtered & deduped: kept={stats['kept']}, cities={len(by_city)}, stats={dict(stats)} ({time.time()-t0:.1f}s)", flush=True)

    # 5. Place rings and write data/wo2/
    if os.path.exists(OUTD):
        shutil.rmtree(OUTD)
    os.makedirs(os.path.join(OUTD, "c"), exist_ok=True)
    os.makedirs(os.path.join(OUTD, "buscar"), exist_ok=True)

    ciudades_idx = []
    search_shards = collections.defaultdict(list)
    total_lamps, total_born, shared_cities, new_cities = 0, 0, 0, 0

    for k in sorted(by_city, key=lambda x: (-len(by_city[x]), x)):
        cm = meta_by_key[k]
        people = sorted(by_city[k], key=lambda r: (sort_key(r["n"]), r["id"]))
        near_p = query_grid(p_grid, cm["la"], cm["lo"])
        near_l = query_grid(l_grid, cm["la"], cm["lo"])
        pts = place_ring_fast(cm["la"], cm["lo"], len(people), near_p, near_l)
        if len(pts) != len(people):
            raise RuntimeError(f"{k}: solo cupieron {len(pts)} de {len(people)} lámparas")

        lamps_out = []
        rmax = 0.0
        for rec, (la, lo, r) in zip(people, pts):
            la, lo = round(la, 6), round(lo, 6)
            item = {"id": rec["id"], "n": rec["n"], "b": rec["b"], "d": rec["d"], "la": la, "lo": lo, "h": H}
            if rec.get("t"):
                item["t"] = rec["t"]
            lamps_out.append(item)
            if r > rmax:
                rmax = r
            l_grid[(int(math.floor(la * 20)), int(math.floor(lo * 20)))].append((la, lo))

        nn = sum(1 for x in lamps_out if x.get("t") == "n")
        total_lamps += len(lamps_out)
        total_born += nn
        if cm["shared"]:
            shared_cities += 1
        else:
            new_cities += 1

        ci = len(ciudades_idx)
        entry = {"k": k, "q": cm["q"], "c": cm["c"], "la": cm["la"], "lo": cm["lo"], "n": len(lamps_out), "r": round(rmax, 1), "a": cm["a"]}
        if cm["en"]:
            entry["en"] = cm["en"]
        if nn:
            entry["nn"] = nn
        ciudades_idx.append(entry)

        anc_lic = "© OpenStreetMap contributors, ODbL 1.0" if cm["a"] == "osm" else (
            "Wikidata P625 (CC0 1.0)" if cm["a"] == "wikidata" else "WO2 Thesaurus — NIOD / Stichting WO2Net (CC0 1.0)"
        )
        cfile = {
            "meta": {
                "ciudad": cm["c"], "ciudad_en": cm["en"] or cm["c"], "ciudad_qid": cm["q"],
                "n": len(lamps_out), "nn": nn, "lat": cm["la"], "lon": cm["lo"],
                "r_max": round(rmax, 1), "clear": CLEAR, "modo": "todos",
                "fuente": FUENTE, "fuente_url": FUENTE_URL,
                "licencia": {"personas": f"CC BY-SA 4.0 ({FUENTE}, {LIC_URL})", "ancla": anc_lic},
            },
            "lamps": lamps_out,
        }
        json.dump(cfile, open(os.path.join(OUTD, "c", f"{k}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

        for rec in lamps_out:
            row = [rec["id"], rec["n"], ci, rec["b"], rec["d"]] + ([1] if rec.get("t") == "n" else [])
            seen_ch = set()
            for w in nrm_js(rec["n"]).split():
                ch = w[0] if ("a" <= w[0] <= "z") else "0"
                if ch not in seen_ch:
                    seen_ch.add(ch)
                    search_shards[ch].append(row)

    for ch, rows in sorted(search_shards.items()):
        json.dump({"p": rows}, open(os.path.join(OUTD, "buscar", f"{ch}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

    idx_out = {
        "v": VERSION,
        "generado": time.strftime("%Y-%m-%d"),
        "fuente": FUENTE,
        "fuente_url": FUENTE_URL,
        "n": total_lamps,
        "nn": total_born,
        "ciudades_n": len(ciudades_idx),
        "ciudades_compartidas": shared_cities,
        "ciudades_nuevas": new_cities,
        "buscar": sorted(search_shards.keys()),
        "licencia": {
            "personas": f"CC BY-SA 4.0 ({FUENTE}, {LIC_URL})",
            "anclas": "© OpenStreetMap contributors, ODbL 1.0; Wikidata P625 (CC0 1.0); WO2 Thesaurus — NIOD / Stichting WO2Net (CC0 1.0)",
        },
        "ciudades": ciudades_idx,
    }
    json.dump(idx_out, open(os.path.join(OUTD, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"DONE data/wo2/: n={total_lamps} (nv={total_lamps-total_born}, nn={total_born}), cities={len(ciudades_idx)} (shared={shared_cities}, new={new_cities}), elapsed={time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
