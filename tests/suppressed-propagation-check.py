#!/usr/bin/env python3
"""Prueba automatizada (Fase 0 H-07): ningún ID de pipeline/suppressed.json ni de pipeline/quarantine/ puede aparecer en los datos del sitio.

Lee la estructura REAL de cada archivo y FALLA si un archivo no tiene esa estructura o si falta un árbol obligatorio:
  - data/{lamparas,cdec,wo2}/c/*.json (lamps[].id) y buscar/*.json (p[][0])
  - data/v38: search.json (columnas id y p), ids/*.json (claves), tiles/*.json (stones/added: id, p, wd…)
  - data/stones.json y data/*-added-*.json (stones[]), data/search/*.json (columns + rows)
  - data/bio, data/v47 y archivos auxiliares de data/ (claves y valores exactos)
  - api/v1/<familia>/: people/by-surname (mismas claves que pipeline.policy.record_keys), person/, search/, find/**,
    places/**, ids/ (external_id + person_id) y quality/
Formatos: wd-Q123 / Q123, st-n123 / n123, cdec-…, wo2-…, <esquema>:<id>, <fuente>:<registro>.
Uso: suppressed-propagation-check.py [--root DIR]
"""
import argparse
import glob
import json
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, ROOT)
from pipeline.policy import record_keys  # noqa: E402
from pipeline.quarantine import REQUIRED_FILES, load_quarantine  # noqa: E402

FAMILIES = ("cc-by", "cc-by-4", "cc-by-4-odbl", "cc-by-sa", "cc-by-sa-4", "cc-by-sa-odbl", "cc0", "cc0-opendata", "dl-de-zero", "odbl")
LAMP_SOURCES = {"lamparas_cc0": "", "cdec_italia": "cdec-", "wo2_personen": "wo2-"}

ID_COLS = ("id", "person_id", "stone_id", "memorial_id")
STONE_ID_FIELDS = ("id", "p", "wd", "wdx")
STONE_EXT = {"gb": "gedenkbuch", "yv": "yad_vashem", "us": "ushmm"}
SKIP_AUX = {"photo-credits-v25.json"}
REQUIRED = ("data/lamparas/c", "data/lamparas/buscar", "data/cdec/c", "data/cdec/buscar", "data/wo2/c", "data/wo2/buscar",
            "data/v38/ids", "data/v38/tiles", "data/search", "data/bio", "data/v47", "api/v1/*/people/by-surname",
            "api/v1/*/person", "api/v1/*/search", "api/v1/*/find/name", "api/v1/*/find/city", "api/v1/*/find/year", "api/v1/*/ids")


def expand_suppressed(raw_ids):
    """Formas equivalentes: wd-Q123 <-> Q123, st-n123 -> n123, wikidata:Q123 -> Q123, osm:n123 -> n123."""
    out = set()
    for x in raw_ids:
        if not isinstance(x, str) or not x.strip():
            continue
        s = x.strip()
        out.add(s)
        src, _, rid = s.partition(":")
        if src in LAMP_SOURCES and rid:
            s = LAMP_SOURCES[src] + rid
            out.add(s)
        m = re.fullmatch(r"(?:wd-|st-|wikidata:)?(Q\d+)", s)
        if m:
            q = m.group(1)
            out |= {q, "wd-" + q, "wikidata:" + q}
        m = re.fullmatch(r"(?:st-|osm:)([nwr]\d+)", s)
        if m:
            out.add(m.group(1))
    return out


def _vals(v):
    if isinstance(v, list):
        return [str(x) for x in v if x not in (None, "")]
    return [] if v in (None, "") else [str(v)]


def stone_keys(s):
    ks = [x for f in STONE_ID_FIELDS for x in _vals(s.get(f))]
    for f, scheme in STONE_EXT.items():
        ks += ["%s:%s" % (scheme, x) for x in _vals(s.get(f))]
    return ks


def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "meta":
                continue
            yield k
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)
    elif isinstance(o, str):
        yield o


class Scan:
    def __init__(self, root, supp):
        self.root, self.supp, self.hits, self.n = root, supp, [], 0

    def files(self, pat):
        return sorted(glob.glob(os.path.join(self.root, pat), recursive=True))

    def load(self, p):
        self.n += 1
        with open(p, encoding="utf-8") as fh:
            return os.path.relpath(p, self.root), json.load(fh)

    def test(self, rel, keys):
        for k in keys:
            if k in self.supp:
                self.hits.append(f"{rel}: {k}")

    def need(self, rel, j, key, typ=list):
        v = j.get(key) if isinstance(j, dict) else None
        if not isinstance(v, typ):
            self.hits.append(f"{rel}: estructura desconocida (falta «{key}»)")
            return typ()
        return v

    def table(self, p, allow_index=False):
        rel, j = self.load(p)
        if allow_index and os.path.basename(p) in ("index.json", "manifest.json"):
            self.test(rel, walk(j))
            return
        cols, rows = self.need(rel, j, "columns"), self.need(rel, j, "rows")
        idx = [i for i, c in enumerate(cols) if c in ID_COLS]
        if not idx:
            self.hits.append(f"{rel}: estructura desconocida (sin columna de id en {cols})")
            return
        ext = cols.index("external_id") if "external_id" in cols else None
        scheme = j.get("scheme") or os.path.basename(p)[:-5]
        for r in rows:
            self.test(rel, [str(r[i]) for i in idx if r[i] is not None])
            if ext is not None:
                self.test(rel, ["%s:%s" % (scheme, r[ext])])

    def run(self):
        for d in ("lamparas", "cdec", "wo2"):
            for p in self.files(f"data/{d}/c/*.json"):
                rel, j = self.load(p)
                self.test(rel, [str(x.get("id")) for x in self.need(rel, j, "lamps")])
            for p in self.files(f"data/{d}/buscar/*.json"):
                rel, j = self.load(p)
                self.test(rel, [str(r[0]) for r in self.need(rel, j, "p")])
        for p in self.files("data/v38/search.json"):
            rel, j = self.load(p)
            self.test(rel, _vals(self.need(rel, j, "id")) + _vals(self.need(rel, j, "p")))
        for p in self.files("data/v38/ids/*.json"):
            rel, j = self.load(p)
            self.test(rel, list(j))
        for p in self.files("data/v38/tiles/*.json"):
            rel, j = self.load(p)
            for g in ("stones", "added"):
                for s in self.need(rel, j, g):
                    self.test(rel, stone_keys(s))
        for p in self.files("data/*.json"):
            if os.path.basename(p) in SKIP_AUX:
                continue
            rel, j = self.load(p)
            if isinstance(j.get("stones"), list):
                for s in j["stones"]:
                    self.test(rel, stone_keys(s))
            elif os.path.basename(p) == "stones.json":
                self.hits.append(f"{rel}: estructura desconocida (falta «stones»)")
            else:
                self.test(rel, walk(j))
        for p in self.files("data/search/*.json"):
            self.table(p, allow_index=True)
        for p in self.files("data/bio/**/*.json") + self.files("data/v47/**/*.json"):
            rel, j = self.load(p)
            self.test(rel, [os.path.basename(p)[:-5]])
            self.test(rel, walk(j))
        for p in self.files("api/v1/*/people/by-surname/*.json"):
            rel, j = self.load(p)
            for person in self.need(rel, j, "people"):
                self.test(rel, record_keys(person))
        for sub in ("person", "search", "ids"):
            for p in self.files(f"api/v1/*/{sub}/*.json"):
                self.table(p)
        for sub in ("find", "places"):
            for p in self.files(f"api/v1/*/{sub}/**/*.json"):
                self.table(p, allow_index=True)
        for p in self.files("api/v1/*/quality/*.json"):
            rel, j = self.load(p)
            if "rows" in j:
                self.table(p)
            else:
                for g in self.need(rel, j, "groups" if "groups" in j else "items"):
                    self.test(rel, _vals(g.get("ids")))
                    k = g.get("key")
                    if isinstance(k, list) and len(k) == 2:
                        self.test(rel, ["%s:%s" % tuple(k)])


def missing_families(root):
    return [f"falta la familia api/v1/{f}" for f in FAMILIES
            if not glob.glob(os.path.join(root, "api", "v1", f, "people", "by-surname", "*.json"))
            or not glob.glob(os.path.join(root, "api", "v1", f, "person", "*.json"))]


def check_all(root=ROOT, require_trees=True):
    supp_path = os.path.join(root, "pipeline", "suppressed.json")
    if not os.path.exists(supp_path):
        return ["falta pipeline/suppressed.json"]
    with open(supp_path, encoding="utf-8") as fh:
        supp = expand_suppressed(json.load(fh).get("ids") or [])
    try:
        supp |= load_quarantine(os.path.join(root, "pipeline", "quarantine"), REQUIRED_FILES if require_trees else ())
    except (OSError, ValueError, KeyError) as e:
        return [f"cuarentena ilegible: {e}"]
    sc = Scan(root, supp)
    if require_trees:
        sc.hits += missing_families(root)
        sc.hits += [f"falta el árbol de datos {t}" for t in REQUIRED if not glob.glob(os.path.join(root, t))]
        sc.hits += [f"falta {f}" for f in ("data/stones.json", "data/v38/search.json") if not os.path.exists(os.path.join(root, f))]
    if supp:
        sc.run()
    return sc.hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=ROOT)
    root = ap.parse_args().root
    hits = check_all(root)
    if hits:
        print(f"suppressed-propagation-check: FALLA — {len(hits)} apariciones de IDs retirados o errores:")
        for h in hits[:30]:
            print("  ", h)
        sys.exit(1)
    with open(os.path.join(root, "pipeline", "suppressed.json"), encoding="utf-8") as fh:
        n = len(json.load(fh).get("ids") or [])
    print(f"suppressed-propagation-check: OK — {n} IDs en pipeline/suppressed.json + {len(load_quarantine(os.path.join(root, 'pipeline', 'quarantine'))) // 2} en cuarentena, 0 apariciones en api/v1 (fichas, person, search, "
          "find, places, ids, quality), data/lamparas, data/cdec, data/wo2, data/v38, data/search, data/stones.json, data/bio y data/v47")


if __name__ == "__main__":
    main()
