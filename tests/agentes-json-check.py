#!/usr/bin/env python3
"""Comprueba que el JSON para agentes está completo, coherente y al día.

  python3 tests/agentes-json-check.py --site .                      # sobre los archivos generados (CI, antes de publicar)
  python3 tests/agentes-json-check.py --site . --full               # además parsea TODOS los .json de api/ (≈1 min)
  python3 tests/agentes-json-check.py --live URL --max-age-days 8   # sobre el sitio en vivo (vigilante)
  python3 tests/agentes-json-check.py --live URL --expect-commit SHA --retries 12   # tras publicar

Sale con código 1 si algo falla. No escribe nada, no publica nada.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.request

errors, warns = [], []


def err(msg):
    errors.append(msg)
    print("✗ " + msg)


def ok(msg):
    print("✓ " + msg)


def parse_ts(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


# ----------------------------------------------------------------- sitio local
def check_site(root, full, max_age_days):
    def rd(rel):
        with open(os.path.join(root, rel), encoding="utf-8") as f:
            return f.read()

    p = os.path.join(root, "api", "index.json")
    if not os.path.exists(p):
        err("falta api/index.json (¿se ejecutó tools/agentes_manifest.py?)")
        return
    idx = json.loads(rd("api/index.json"))
    for k in ("schema", "generated_at", "data_date", "site_version", "commit", "counts", "snapshots", "entry_points", "files", "digest_sha256"):
        if k not in idx:
            err("api/index.json: falta el campo %s" % k)
    # 1. sha256 y tamaño de cada archivo listado
    bad = 0
    for rel, info in idx["files"].items():
        fp = os.path.join(root, rel)
        if not os.path.exists(fp):
            err("listado pero no existe: " + rel); bad += 1; continue
        h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
        if h != info["sha256"] or os.path.getsize(fp) != info["bytes"]:
            err("sha256/tamaño no coincide: " + rel); bad += 1
    d = hashlib.sha256("\n".join("%s %s" % (k, idx["files"][k]["sha256"]) for k in sorted(idx["files"])).encode()).hexdigest()
    if d != idx["digest_sha256"]:
        err("digest_sha256 no coincide con los archivos listados")
    if not bad:
        ok("api/index.json: %d archivos con sha256 correcto" % len(idx["files"]))
    # 2. JSON parseable
    n = 0
    targets = [r for r in idx["files"] if r.endswith(".json") or r in ("kauffmann-list.jsonld", ".well-known/api-catalog")]
    targets.append("api/index.json")
    if full:
        for r, _, fs in os.walk(os.path.join(root, "api")):
            for f in fs:
                if f.endswith(".json"):
                    targets.append(os.path.relpath(os.path.join(r, f), root))
    for rel in sorted(set(targets)):
        try:
            json.loads(rd(rel)); n += 1
        except Exception as e:
            err("JSON no válido %s: %s" % (rel, str(e)[:80]))
    ok("%d archivos JSON parseados%s" % (n, " (api/ completo)" if full else ""))
    # 3. coherencia de recuentos
    api = json.loads(rd("api/v1/index.json"))
    fams = api["families"]
    tot = sum(f["count_people"] for f in fams.values())
    stats = json.loads(rd("api/v1/stats.json"))
    if tot != stats["people_total"] or tot != idx["counts"]["people_total_all_families"]:
        err("people_total %s ≠ suma de familias %s ≠ api/index.json %s" % (stats["people_total"], tot, idx["counts"]["people_total_all_families"]))
    else:
        ok("people_total = suma de familias = %d" % tot)
    for fid, f in fams.items():
        fi = json.loads(rd("api/v1/%s/find/index.json" % f["path"].rstrip("/"))) if os.path.exists(os.path.join(root, "api/v1/%s/find/index.json" % f["path"].rstrip("/"))) else None
        if fi is not None and fi.get("count_people") != f["count_people"]:
            err("familia %s: find/index count_people %s ≠ catálogo %s" % (fid, fi.get("count_people"), f["count_people"]))
    lite = json.loads(rd("data/v38/lite.json"))
    if lite["ndata"] != lite["meta"]["count"] or lite["ndata"] != idx["counts"]["plaques"]:
        err("placas: lite.ndata %s, lite.meta.count %s, api/index.json %s" % (lite["ndata"], lite["meta"]["count"], idx["counts"]["plaques"]))
    else:
        ok("placas en el mapa = %d (lite.json = api/index.json)" % lite["ndata"])
    if "lamps" in idx:                                   # v51/v52: lámparas de todas las ciudades (data/lamparas/index.json); v52: residencia + nacimiento
        lm = idx["lamps"]
        lix = json.loads(rd("data/lamparas/index.json"))
        byk = {c["k"]: c["n"] for c in lix["ciudades"]}
        top = dict(sorted(byk.items(), key=lambda kv: (-kv[1], kv[0]))[:20])
        tot = sum(byk.values())
        nac = sum(c.get("nn", 0) for c in lix["ciudades"])
        if (lm.get("by_city") != top or lm.get("total") != tot or lix.get("n") != tot or lm.get("cities") != len(byk)
                or lm.get("people_on_map") != lite["ndata"] + tot or lm.get("birth_town") != nac or lm.get("residence") != tot - nac):
            err("lámparas: api/index.json %s ≠ data/lamparas/index.json (total %d, %d ciudades)" % ({k: lm.get(k) for k in ("total", "cities", "people_on_map")}, tot, len(byk)))
        else:
            ok("lámparas = %d en %d ciudades (residencia %d, nacimiento %d; %s…), personas en el mapa = %d" % (tot, len(byk), tot - nac, nac, ", ".join("%s %d" % kv for kv in list(top.items())[:5]), lm["people_on_map"]))
    srch = json.loads(rd("data/v38/search.json"))
    if len(srch["n"]) != len(srch["id"]) or len(srch["n"]) != lite["n"]:
        err("search.json nombres=%s, ids=%s, lite.n=%s" % (len(srch["n"]), len(srch["id"]), lite["n"]))
    html = rd("index.html")
    nd = lite["ndata"]
    if not any(s in html for s in ("{:,}".format(nd), "{:,}".format(nd).replace(",", "."), str(nd))):
        err("index.html no muestra el total de placas (%s)" % nd)
    else:
        ok("index.html muestra el mismo total de placas")
    # 4. fechas coherentes
    gen = stats["generated"]
    for rel in ("llms.txt", "llms-full.txt"):
        m = re.search(r"Data date: (\d{4}-\d{2}-\d{2})", rd(rel))
        if not m or m.group(1) != gen:
            err("%s: «Data date» %s ≠ %s" % (rel, m.group(1) if m else None, gen))
    if idx["data_date"] != gen:
        err("api/index.json data_date %s ≠ %s" % (idx["data_date"], gen))
    lm = set(re.findall(r"<lastmod>([^<]+)</lastmod>", rd("sitemap.xml")))
    if max(lm) != gen:
        err("sitemap.xml: la lastmod más reciente %s ≠ %s" % (max(lm), gen))
    else:
        ok("fechas de llms.txt, llms-full.txt, sitemap.xml y API = %s" % gen)
    # 5. versión de la app
    ver = json.loads(rd("tests/app-version.json"))["version"] if os.path.exists(os.path.join(root, "tests/app-version.json")) else idx["site_version"]
    if str(ver) != str(idx["site_version"]) or ("kauffmann-v%s-" % ver) not in rd("sw.js") or ("v=%s" % ver) not in html:
        err("versión de la app incoherente (app-version %s, sw.js, index.html)" % ver)
    else:
        ok("versión de la app v%s coincide en app-version.json, sw.js e index.html" % ver)
    # 6. llms.txt apunta al índice
    if "/api/index.json" not in rd("llms.txt"):
        err("llms.txt no enlaza /api/index.json")
    # 7. antigüedad
    if max_age_days is not None:
        age = (dt.datetime.now(dt.timezone.utc) - parse_ts(idx["generated_at"])).total_seconds() / 86400
        (err if age > max_age_days else ok)("generated_at tiene %.1f días (máx. %s)" % (age, max_age_days))


# ----------------------------------------------------------------- sitio en vivo
def get(url, tries=1, wait=20):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "KauffmannList-vigilante/1.0", "Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, dict((k.lower(), v) for k, v in r.headers.items()), r.read()
        except Exception as e:
            last = e
            time.sleep(wait)
    raise last


def check_live(base, max_age_days, expect_commit, retries):
    base = base.rstrip("/")
    idx = None
    for attempt in range(max(1, retries)):
        try:
            st, h, body = get(base + "/api/index.json?x=%d" % time.time())
            idx = json.loads(body)
            if not expect_commit or idx.get("commit") == expect_commit:
                break
            print("… en vivo todavía commit %s, espero %s (%d/%d)" % (str(idx.get("commit"))[:8], expect_commit[:8], attempt + 1, retries))
        except Exception as e:
            print("… intento %d: %s" % (attempt + 1, str(e)[:80]))
        time.sleep(20)
    if idx is None:
        err("%s/api/index.json no responde o no es JSON" % base); return
    if expect_commit and idx.get("commit") != expect_commit:
        err("en vivo está el commit %s, no el publicado %s" % (str(idx.get("commit"))[:8], expect_commit[:8])); return
    ok("api/index.json en vivo: generado %s, datos %s, commit %s, v%s, %s placas" % (
        idx["generated_at"], idx["data_date"], str(idx["commit"])[:8], idx["site_version"], idx["counts"]["plaques"]))
    if max_age_days is not None:
        age = (dt.datetime.now(dt.timezone.utc) - parse_ts(idx["generated_at"])).total_seconds() / 86400
        (err if age > max_age_days else ok)("antigüedad %.1f días (máx. %s)" % (age, max_age_days))
    # cada archivo listado: 200, sha256 igual, CORS, content-type
    def one(item):
        rel, info = item
        try:
            st, h, body = get(base + "/" + rel + "?x=%d" % time.time(), tries=3, wait=5)
        except Exception as e:
            return "%s: %s" % (rel, str(e)[:60])
        if hashlib.sha256(body).hexdigest() != info["sha256"]:
            return "%s: sha256 en vivo ≠ api/index.json" % rel
        if h.get("access-control-allow-origin") != "*":
            return "%s: sin CORS *" % rel
        ct = h.get("content-type", "")
        if rel.endswith(".json") and "json" not in ct:
            return "%s: content-type %s" % (rel, ct)
        return None
    with cf.ThreadPoolExecutor(6) as ex:
        res = [r for r in ex.map(one, idx["files"].items()) if r]
    for r in res:
        err(r)
    if not res:
        ok("%d archivos en vivo: 200, sha256 = índice, CORS *, content-type correcto" % len(idx["files"]))
    return idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site")
    ap.add_argument("--live")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--max-age-days", type=float)
    ap.add_argument("--expect-commit")
    ap.add_argument("--retries", type=int, default=1)
    a = ap.parse_args()
    if not a.site and not a.live:
        ap.error("indica --site o --live")
    if a.site:
        check_site(a.site, a.full, a.max_age_days)
    if a.live:
        check_live(a.live, a.max_age_days, a.expect_commit, a.retries)
    print("\n%s: %d fallos" % ("FALLO" if errors else "OK", len(errors)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
