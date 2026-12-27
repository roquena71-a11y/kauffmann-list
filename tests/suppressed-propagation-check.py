#!/usr/bin/env python3
"""Prueba literal automatizada (Fase 0 H-07): ningún ID de pipeline/suppressed.json puede aparecer
en ningún artefacto del sitio: api/v1/, data/lamparas/, data/cdec/, data/wo2/, data/v38/ ni data/search/.
"""
import glob
import json
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def expand_suppressed(raw_ids):
    """Devuelve el conjunto normalizado de formas equivalentes (wd-Q123 <-> Q123, etc.)."""
    out = set()
    for x in raw_ids:
        if not isinstance(x, str) or not x.strip():
            continue
        s = x.strip()
        out.add(s)
        if s.startswith("wd-Q"):
            out.add(s[3:])
        elif s.startswith("Q") and s[1:].isdigit():
            out.add("wd-" + s)
    return out


def check_all(root=ROOT):
    supp_path = os.path.join(root, "pipeline", "suppressed.json")
    if not os.path.exists(supp_path):
        return ["falta pipeline/suppressed.json"]
    raw_ids = (json.load(open(supp_path, encoding="utf-8")).get("ids")) or []
    supp = expand_suppressed(raw_ids)
    if not supp:
        return []

    hits = []

    # 1. data/lamparas, data/cdec, data/wo2 (c/*.json y buscar/*.json)
    for dname in ("lamparas", "cdec", "wo2"):
        base = os.path.join(root, "data", dname)
        for p in sorted(glob.glob(os.path.join(base, "c", "*.json"))):
            for lamp in (json.load(open(p, encoding="utf-8")).get("lamps") or []):
                lid = str(lamp.get("id") or "")
                if lid in supp or ("wd-" + lid) in supp:
                    hits.append(f"data/{dname}/c/{os.path.basename(p)}: {lid}")
        for p in sorted(glob.glob(os.path.join(base, "buscar", "*.json"))):
            for row in (json.load(open(p, encoding="utf-8")).get("p") or []):
                lid = str(row[0]) if row else ""
                if lid in supp or ("wd-" + lid) in supp:
                    hits.append(f"data/{dname}/buscar/{os.path.basename(p)}: {lid}")

    # 2. data/v38 (search.json, ids/*.json, tiles/*.json)
    v38 = os.path.join(root, "data", "v38")
    sp = os.path.join(v38, "search.json")
    if os.path.exists(sp):
        sr = json.load(open(sp, encoding="utf-8"))
        for sid in sr.get("id") or []:
            if str(sid) in supp:
                hits.append(f"data/v38/search.json: {sid}")
    for p in sorted(glob.glob(os.path.join(v38, "ids", "*.json"))):
        shard = json.load(open(p, encoding="utf-8"))
        for sid in shard:
            if str(sid) in supp:
                hits.append(f"data/v38/ids/{os.path.basename(p)}: {sid}")
    for p in sorted(glob.glob(os.path.join(v38, "tiles", "*.json"))):
        tj = json.load(open(p, encoding="utf-8"))
        for group in ("stones", "added"):
            for s in tj.get(group) or []:
                sid = str(s.get("id") or "")
                if sid in supp:
                    hits.append(f"data/v38/tiles/{os.path.basename(p)}: {sid}")

    # 3. data/search (si existe)
    for p in sorted(glob.glob(os.path.join(root, "data", "search", "*.json"))):
        j = json.load(open(p, encoding="utf-8"))
        rows = j if isinstance(j, list) else (j.get("entries") or j.get("people") or j.get("items") or [])
        for r in rows:
            rid = str(r.get("id") if isinstance(r, dict) else (r[0] if isinstance(r, list) and r else ""))
            if rid in supp:
                hits.append(f"data/search/{os.path.basename(p)}: {rid}")

    # 4. api/v1 (people/by-surname/*.json, person/*.json, search/*.json, find/name/*.json)
    apiv1 = os.path.join(root, "api", "v1")
    if os.path.isdir(apiv1):
        for fam in sorted(os.listdir(apiv1)):
            fdir = os.path.join(apiv1, fam)
            if not os.path.isdir(fdir):
                continue
            for p in sorted(glob.glob(os.path.join(fdir, "people", "by-surname", "*.json"))):
                for person in (json.load(open(p, encoding="utf-8")).get("people") or []):
                    pid = str(person.get("id") or "")
                    q = ((person.get("identifiers") or {}).get("wikidata")) or ""
                    if pid in supp or (q and q in supp):
                        hits.append(f"api/v1/{fam}/people/by-surname/{os.path.basename(p)}: {pid}")
            for p in sorted(glob.glob(os.path.join(fdir, "person", "*.json"))):
                j = json.load(open(p, encoding="utf-8"))
                mp = j.get("people") if isinstance(j, dict) and isinstance(j.get("people"), dict) else (j if isinstance(j, dict) else {})
                for pid in mp:
                    if str(pid) in supp:
                        hits.append(f"api/v1/{fam}/person/{os.path.basename(p)}: {pid}")
            for p in sorted(glob.glob(os.path.join(fdir, "search", "*.json"))):
                j = json.load(open(p, encoding="utf-8"))
                for row in (j.get("entries") or j.get("items") or []):
                    pid = str(row.get("id") if isinstance(row, dict) else (row[0] if isinstance(row, list) and row else ""))
                    if pid in supp:
                        hits.append(f"api/v1/{fam}/search/{os.path.basename(p)}: {pid}")
            for p in sorted(glob.glob(os.path.join(fdir, "find", "name", "*.json"))):
                j = json.load(open(p, encoding="utf-8"))
                for row in (j.get("people") or j.get("items") or []):
                    pid = str(row.get("id") if isinstance(row, dict) else "")
                    if pid in supp:
                        hits.append(f"api/v1/{fam}/find/name/{os.path.basename(p)}: {pid}")

    return hits


def main():
    supp_path = os.path.join(ROOT, "pipeline", "suppressed.json")
    raw_ids = (json.load(open(supp_path, encoding="utf-8")).get("ids")) or []
    hits = check_all(ROOT)
    if hits:
        print(f"suppressed-propagation-check: FALLA — {len(hits)} apariciones de IDs retirados:")
        for h in hits[:30]:
            print("  ", h)
        sys.exit(1)
    print(f"suppressed-propagation-check: OK — {len(raw_ids)} IDs en pipeline/suppressed.json, 0 apariciones en api/v1, data/lamparas, data/cdec, data/wo2, data/v38 y data/search")


if __name__ == "__main__":
    main()
