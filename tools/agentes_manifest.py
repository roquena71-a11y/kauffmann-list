#!/usr/bin/env python3
"""Índice estable para agentes: escribe api/index.json (fecha y hora de generación, versión, commit, recuentos,
snapshots de las fuentes y sha256 de los archivos de entrada).

Se ejecuta DESPUÉS de "python3 -m pipeline build" y ANTES de montar el sitio (lo hace publicar.yml).
No cambia ningún dato de personas ni de placas: solo lee y describe.

Uso:  python3 tools/agentes_manifest.py [--root .] [--now 2026-12-13T12:00:00Z]
"""
import argparse
import glob
import hashlib
import json
import os
import subprocess
import sys
import time

SITE = "https://roquena71-a11y.github.io/kauffmann-list"
SCHEMA = "kauffmann-list/agent-index/1"

ENTRY_FILES = [
    "llms.txt", "llms-full.txt", "robots.txt", "sitemap.xml", "kauffmann-list.jsonld", ".well-known/api-catalog",
    "api/v1/index.json", "api/v1/openapi.json", "api/v1/stats.json", "api/v1/schema/person.schema.json",
    "data/stones.json", "data/v38/lite.json", "data/v38/points.json", "data/v38/search.json",
    "data/lamparas/index.json",
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def git(*args):
    try:
        return subprocess.check_output(("git",) + args, stderr=subprocess.DEVNULL).decode().strip()
    except Exception:
        return None


def wikidata_cache_dates(root):
    dates = []
    for f in glob.glob(os.path.join(root, "pipeline", "cache", "wikidata_holocaust_victims", "*", "*.meta.json")):
        try:
            dates.append(load(f).get("fetched", ""))
        except Exception:
            pass
    dates = sorted(d for d in dates if d)
    return {"min": dates[0], "max": dates[-1], "entries": len(dates)} if dates else None


def build(root, now):
    api = load(os.path.join(root, "api/v1/index.json"))
    stats = load(os.path.join(root, "api/v1/stats.json"))
    lite = load(os.path.join(root, "data/v38/lite.json"))
    stones = load(os.path.join(root, "data/stones.json"))
    fams = api["families"]
    files = {}
    for rel in ENTRY_FILES:
        p = os.path.join(root, rel)
        if os.path.exists(p):
            files[rel] = {"bytes": os.path.getsize(p), "sha256": sha256_file(p)}
    for fid in sorted(fams):
        for rel in ("%s/index.json" % fams[fid]["path"].rstrip("/"), "%s/stats.json" % fams[fid]["path"].rstrip("/"),
                    "%s/find/index.json" % fams[fid]["path"].rstrip("/")):
            rel = "api/v1/" + rel
            p = os.path.join(root, rel)
            if os.path.exists(p):
                files[rel] = {"bytes": os.path.getsize(p), "sha256": sha256_file(p)}
    digest = hashlib.sha256("\n".join("%s %s" % (k, files[k]["sha256"]) for k in sorted(files)).encode()).hexdigest()
    version = load(os.path.join(root, "tests/app-version.json"))["version"] if os.path.exists(
        os.path.join(root, "tests/app-version.json")) else None
    commit = os.environ.get("GITHUB_SHA") or git("rev-parse", "HEAD")
    run_url = None
    if os.environ.get("GITHUB_RUN_ID") and os.environ.get("GITHUB_REPOSITORY"):
        run_url = "https://github.com/%s/actions/runs/%s" % (os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_RUN_ID"])
    meta = lite.get("meta", {})
    lamps, lamp_cities, lamp_total, lamp_birth = {}, 0, 0, 0   # v52: lámparas (personas CC0 de Wikidata sin placa): residencia y nacimiento
    p = os.path.join(root, "data", "lamparas", "index.json")
    if os.path.exists(p):
        lix = load(p)["ciudades"]
        lamp_cities, lamp_total = len(lix), sum(c["n"] for c in lix)
        lamp_birth = sum(c.get("nn", 0) for c in lix)
        lamps = {c["k"]: c["n"] for c in sorted(lix, key=lambda c: (-c["n"], c["k"]))[:20]}
    out = {
        "schema": SCHEMA,
        "about": "Índice estable y legible por máquinas de la Lista Kauffmann. Empieza aquí: fecha y hora de generación, "
                 "recuentos, antigüedad de las fuentes y sha256 de los archivos de entrada. Si generated_at tiene más de "
                 "8 días, los datos pueden estar desfasados: indícalo al citar.",
        "site": SITE + "/",
        "generated_at": now,
        "data_date": stats["generated"],
        "site_version": version,
        "commit": commit,
        "run_url": run_url,
        "counts": {
            "plaques": lite["ndata"],
            "plaques_visible_search": lite["n"],
            "plaques_in_data_stones_json": len(stones["stones"]),
            "people_total_all_families": stats["people_total"],
            "people_by_family": {fid: fams[fid]["count_people"] for fid in sorted(fams)},
            "note": "plaques = placas en el mapa (fuente: data/v38/lite.json); people = fichas de la API (api/v1), "
                    "una persona puede estar en varias familias.",
        },
        "lamps": {
            "by_city": lamps,
            "by_city_scope": "las 20 ciudades con más lámparas (todas en data/lamparas/index.json)",
            "cities": lamp_cities,
            "total": lamp_total,
            "residence": lamp_total - lamp_birth,
            "birth_town": lamp_birth,
            "people_on_map": lite["ndata"] + lamp_total,
            "note": "v52: lámparas = personas de Wikidata (CC0) sin placa en el mapa, en la ciudad de su residencia (P551, «Vivió en»; "
                    "barrios y distritos consolidados en su ciudad, p. ej. Praha I…XX → Praha) o, si Wikidata no da ninguna residencia, "
                    "en su ciudad de nacimiento (P19, «Nació en»; residence + birth_town = total); la lámpara marca la ciudad (sobre el ayuntamiento, ancla OSM, "
                    "ODbL; o el centro de la ciudad según Wikidata, CC0), no la casa. Cada persona una sola vez. "
                    "people_on_map = placas + lámparas. Datos: data/lamparas/index.json → data/lamparas/c/<k>.json.",
        },
        "snapshots": {
            "stones_json_generated": stones["meta"].get("generated"),
            "osm_snapshot": meta.get("osm_snapshot"),
            "wikidata_snapshot": meta.get("wikidata_snapshot"),
            "v38_generated": meta.get("generated"),
            "wikidata_victims_cache_fetched": wikidata_cache_dates(root),
        },
        "entry_points": {
            "agent_guide": SITE + "/llms.txt",
            "agent_guide_full": SITE + "/llms-full.txt",
            "api_catalog": SITE + "/api/v1/index.json",
            "openapi": SITE + "/api/v1/openapi.json",
            "stats": SITE + "/api/v1/stats.json",
            "person_schema": SITE + "/api/v1/schema/person.schema.json",
            "plaques_odbl": SITE + "/data/stones.json",
            "plaques_map_lite": SITE + "/data/v38/lite.json",
            "sitemap": SITE + "/sitemap.xml",
            "well_known_api_catalog": SITE + "/.well-known/api-catalog",
            "json_ld": SITE + "/kauffmann-list.jsonld",
            "lamps_index": SITE + "/data/lamparas/index.json",
            "lamps_city_template": SITE + "/data/lamparas/c/{k}.json",
        },
        "files": files,
        "digest_sha256": digest,
    }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--now", default=None, help="ISO UTC (solo para pruebas)")
    a = ap.parse_args()
    now = a.now or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out = build(a.root, now)
    path = os.path.join(a.root, "api", "index.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=False)
        f.write("\n")
    print("api/index.json: %d plaques, %d people, %d archivos con sha256, digest %s" % (
        out["counts"]["plaques"], out["counts"]["people_total_all_families"], len(out["files"]), out["digest_sha256"][:12]))


if __name__ == "__main__":
    sys.exit(main())
