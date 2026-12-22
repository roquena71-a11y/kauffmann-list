#!/usr/bin/env python3
"""v61 — comprobación permanente del conjunto WO2 Personen Oorlogsbronnen (data/wo2/, CC BY-SA 4.0).
Determinista: comprueba separación de data/lamparas/ (CC0) y data/cdec/ (CC BY 4.0), licencia CC BY-SA 4.0,
integridad de índice/ciudades/búsqueda, sin muerte >= 1946 ni supervivientes, distancia >= 60 m a placas
y >= 8 m a lámparas (CC0, CDEC y WO2), y atribución en UI/créditos/impressum."""
import collections
import glob
import json
import math
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(REPO, "data", "wo2")
BAD = []


def bad(msg):
    BAD.append(msg)


def hav(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(a))


def main():
    idx_path = os.path.join(D, "index.json")
    if not os.path.isfile(idx_path):
        print("FALLO: falta data/wo2/index.json")
        sys.exit(1)
    idx = json.load(open(idx_path, encoding="utf-8"))
    lic_p = (idx.get("licencia") or {}).get("personas", "")
    if "CC BY-SA 4.0" not in lic_p or "WO2" not in lic_p:
        bad("index.json: falta licencia CC BY-SA 4.0 / WO2")
    if "NC-SA" in json.dumps(idx):
        bad("index.json: referencia prohibida a CC BY-NC-SA")

    C = idx.get("ciudades") or []
    files = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(D, "c", "*.json")))
    keys = sorted(c["k"] for c in C)
    if keys != files:
        bad(f"índice ({len(keys)}) y data/wo2/c ({len(files)}) no coinciden")

    # Separation from data/lamparas/ (CC0) and data/cdec/ (CC BY 4.0)
    lidx = json.load(open(os.path.join(REPO, "data", "lamparas", "index.json"), encoding="utf-8"))
    if "WO2" in json.dumps(lidx):
        bad("data/lamparas/index.json no debe mezclar WO2 (CC BY-SA 4.0) con CC0")
    cidx = json.load(open(os.path.join(REPO, "data", "cdec", "index.json"), encoding="utf-8"))
    if "WO2" in json.dumps(cidx):
        bad("data/cdec/index.json no debe mezclar WO2 (CC BY-SA 4.0) con CC BY 4.0")

    # Spatial grid (0.005 deg ~ 550m for plaques, 0.0005 deg ~ 55m for lamps)
    p_grid = collections.defaultdict(list)
    for f in [f"{REPO}/data/stones.json"] + sorted(glob.glob(f"{REPO}/data/*-added-*.json")):
        d = json.load(open(f, encoding="utf-8"))
        for k in ("stones", "items", "records", "added"):
            for r in d.get(k) or []:
                if isinstance(r, dict) and isinstance(r.get("la"), (int, float)) and isinstance(r.get("lo"), (int, float)):
                    la, lo = float(r["la"]), float(r["lo"])
                    p_grid[(int(math.floor(la * 200)), int(math.floor(lo * 200)))].append((la, lo))

    l_grid = collections.defaultdict(list)
    for sub in ("lamparas", "cdec"):
        for f in glob.glob(f"{REPO}/data/{sub}/c/*.json"):
            for x in json.load(open(f, encoding="utf-8")).get("lamps") or []:
                la, lo = float(x["la"]), float(x["lo"])
                l_grid[(int(math.floor(la * 2000)), int(math.floor(lo * 2000)))].append((la, lo))

    tot_n, tot_nn = 0, 0
    seen_ids = set()
    min_p_dist = 1e9
    min_l_dist = 1e9
    wo2_grid = collections.defaultdict(list)

    for c in C:
        p = os.path.join(D, "c", f"{c['k']}.json")
        d = json.load(open(p, encoding="utf-8"))
        meta = d.get("meta") or {}
        lamps = d.get("lamps") or []
        if len(lamps) != c["n"]:
            bad(f"{c['k']}: n={c['n']} != len(lamps)={len(lamps)}")
        if "CC BY-SA 4.0" not in ((meta.get("licencia") or {}).get("personas", "")):
            bad(f"{c['k']}: falta licencia CC BY-SA 4.0 en meta")
        nn = 0
        for x in lamps:
            lid = x.get("id", "")
            if not lid.startswith("wo2-"):
                bad(f"{c['k']}: id inválido {lid}")
            if lid in seen_ids:
                bad(f"{c['k']}: id duplicado {lid}")
            seen_ids.add(lid)
            dd = x.get("d", "")
            m = re.match(r"^(\d{4})", dd)
            if not m or int(m.group(1)) < 1933 or int(m.group(1)) > 1945:
                bad(f"{c['k']}: fecha muerte fuera de 1933–1945: {lid} ({dd})")
            if x.get("t") == "n":
                nn += 1
            la, lo = float(x["la"]), float(x["lo"])
            # Check >= 60m to plaques
            pcx, pcy = int(math.floor(la * 200)), int(math.floor(lo * 200))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for pla, plo in p_grid.get((pcx + dx, pcy + dy), ()):
                        dist = hav(la, lo, pla, plo)
                        if dist < min_p_dist:
                            min_p_dist = dist
                        if dist < 59.8:
                            bad(f"{c['k']}: {lid} a {dist:.1f}m < 60m de placa")
                            break
            # Check >= 8m to CC0/CDEC lamps and other WO2 lamps
            lcx, lcy = int(math.floor(la * 2000)), int(math.floor(lo * 2000))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for lla, llo in l_grid.get((lcx + dx, lcy + dy), ()):
                        dist = hav(la, lo, lla, llo)
                        if dist < min_l_dist:
                            min_l_dist = dist
                        if dist < 7.8:
                            bad(f"{c['k']}: {lid} a {dist:.1f}m < 8m de lámpara existente")
                            break
                    for lla, llo in wo2_grid.get((lcx + dx, lcy + dy), ()):
                        dist = hav(la, lo, lla, llo)
                        if dist < min_l_dist:
                            min_l_dist = dist
                        if dist < 7.8:
                            bad(f"{c['k']}: {lid} a {dist:.1f}m < 8m de otra lámpara WO2")
                            break
            wo2_grid[(lcx, lcy)].append((la, lo))
        tot_n += len(lamps)
        tot_nn += nn

    if tot_n != idx.get("n"):
        bad(f"total lámparas {tot_n} != index.n {idx.get('n')}")
    if tot_nn != idx.get("nn"):
        bad(f"total nacimientos {tot_nn} != index.nn {idx.get('nn')}")

    # Check search shards
    sh_files = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(D, "buscar", "*.json")))
    if sh_files != sorted(idx.get("buscar") or []):
        bad(f"buscar shards {sh_files} != index.buscar {idx.get('buscar')}")
    sh_ids = set()
    for ch in sh_files:
        rows = json.load(open(os.path.join(D, "buscar", f"{ch}.json"), encoding="utf-8")).get("p") or []
        for r in rows:
            sh_ids.add(r[0])
    if sh_ids != seen_ids:
        bad(f"buscar ids ({len(sh_ids)}) != c/*.json ids ({len(seen_ids)})")

    # Check attributions in impressum.html, LICENCIAS.md, lamparas.js, app3d.js
    for rel, needles in [
        ("impressum.html", ["WO2 Personen Oorlogsbronnen (Stichting WO2Net)", "CC BY-SA 4.0"]),
        ("LICENCIAS.md", ["WO2 Personen Oorlogsbronnen", "CC BY-SA 4.0", "cc-by-sa-4"]),
        ("lamparas.js", ["data/wo2/index.json", "oorlogsbronnen.nl/person/", "CC BY-SA 4.0"]),
        ("app3d.js", ["data/wo2/index.json", "WO2 Personen Oorlogsbronnen (Stichting WO2Net)", "CC BY-SA 4.0"]),
    ]:
        txt = open(os.path.join(REPO, rel), encoding="utf-8").read()
        for nd in needles:
            if nd not in txt:
                bad(f"{rel}: falta '{nd}'")

    if BAD:
        for b in BAD[:20]:
            print("FALLO:", b)
        print(f"TOTAL FALLOS: {len(BAD)}")
        sys.exit(1)
    print(
        f"OK wo2-check: {tot_n} lámparas ({tot_n - tot_nn} residencia, {tot_nn} nacimiento) en {len(C)} ciudades, "
        f"min_dist_plaque={min_p_dist:.1f}m (>=60m), min_dist_lamp={min_l_dist:.1f}m (>=8m), CC BY-SA 4.0 OK"
    )


if __name__ == "__main__":
    main()
