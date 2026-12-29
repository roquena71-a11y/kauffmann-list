#!/usr/bin/env python3
"""Prueba de mutación de tests/suppressed-propagation-check.py: copia un archivo REAL de cada árbol a un directorio temporal,
inyecta un ID retirado y exige que la comprobación lo detecte. También exige fallo con una estructura desconocida y con un
árbol vacío. No modifica el repositorio."""
import copy, glob, importlib.util, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CHK = os.path.join(ROOT, "tests", "suppressed-propagation-check.py")
spec = importlib.util.spec_from_file_location("spc", CHK)
spc = importlib.util.module_from_spec(spec); spec.loader.exec_module(spc)
PID, QID = "wd-Q999999991", "Q999999991"


def col(c, v=PID):
    def f(j):
        j["rows"][0][j["columns"].index(c)] = v
    return f


CASES = [
    ("data/lamparas/c/*.json", lambda j: j["lamps"][0].update(id=QID)),
    ("data/lamparas/buscar/*.json", lambda j: j["p"][0].__setitem__(0, QID)),
    ("data/cdec/c/*.json", lambda j: j["lamps"][0].update(id="cdec-mut")),
    ("data/wo2/buscar/*.json", lambda j: j["p"][0].__setitem__(0, "wo2-mut")),
    ("data/v38/search.json", lambda j: j["id"].__setitem__(0, QID)),
    ("data/v38/search.json", lambda j: j["p"].__setitem__(0, QID)),
    ("data/v38/ids/*.json", lambda j: j.update({QID: 1})),
    ("data/v38/tiles/*.json", lambda j: j["stones"].append({"id": "n1", "p": QID})),
    ("data/stones.json", lambda j: j["stones"][0].update(id="n999999999991")),
    ("data/berlin-added-*.json", lambda j: j["stones"][0].update(p=QID)),
    ("data/search/index-*.json", col("stone_id", QID)),
    ("data/search/index-*.json", col("person_id")),
    ("data/bio/verl.json", lambda j: j.update({QID: {}})),
    ("data/v47/retratos.json", lambda j: j["p"].update({QID: {}})),
    ("data/v47/dias/*.json", lambda j: next(iter(j["d"].values()))[0].__setitem__(0, QID)),
    ("api/v1/cc0/people/by-surname/*.json", lambda j: j["people"][0].update(id=PID)),
    ("api/v1/cc0/people/by-surname/*.json", lambda j: j["people"][0].setdefault("identifiers", {}).update(gedenkbuch=["mut1"])),
    ("api/v1/odbl/people/by-surname/*.json", lambda j: j["people"][0].update(memorials=[{"memorial_id": "n999999999991"}])),
    ("api/v1/cc0/person/*.json", col("id")),
    ("api/v1/cc0/search/*.json", col("id")),
    ("api/v1/cc0/find/name/*.json", col("id")),
    ("api/v1/cc0/find/city/*/*.json", col("id")),
    ("api/v1/cc0/find/year/death/*.json", col("id")),
    ("api/v1/odbl/places/*/*.json", col("id")),
    ("api/v1/cc0/ids/gedenkbuch.json", col("person_id")),
    ("api/v1/cc0/ids/gedenkbuch.json", col("external_id", "mut1")),
    ("api/v1/odbl/quality/date-flags.json", col("id")),
    ("api/v1/odbl/quality/possible-duplicates.json", lambda j: j["groups"][0]["ids"].append(PID)),
    ("data/lamparas/c/*.json", lambda j: j["lamps"][0].update(id="Q999999992")),   # en cuarentena
    ("api/v1/cc0/person/*.json", col("id", "wd-Q999999992")),
    ("data/lamparas/c/*.json", lambda j: j["lamps"][0].update(id="Q999999993")),
    ("data/wo2/c/*.json", lambda j: j["lamps"][0].update(id="wo2-mut2")),
    ("api/v1/cc0/person/*.json", lambda j: j.update(people=j.pop("rows"))),   # estructura desconocida
]


def main():
    fails = []
    tmp = tempfile.mkdtemp(prefix="kl-supp-mut-")
    try:
        os.makedirs(os.path.join(tmp, "pipeline"))
        with open(os.path.join(tmp, "pipeline", "suppressed.json"), "w") as fh:
            json.dump({"ids": [PID, "cdec-mut", "wo2-mut", "st-n999999999991", "gedenkbuch:mut1", "lamparas_cc0:Q999999993", "wo2_personen:mut2"]}, fh)
        os.makedirs(os.path.join(tmp, "pipeline", "quarantine"))
        with open(os.path.join(tmp, "pipeline", "quarantine", "q.json"), "w") as fh:
            json.dump({"count": 1, "records": [{"id": "wd-Q999999992"}]}, fh)
        if not spc.check_all(tmp):
            fails.append("un árbol vacío no falla")
        for pat, mut in CASES:
            src = sorted(glob.glob(os.path.join(ROOT, pat)))[0]
            rel = os.path.relpath(src, ROOT)
            dst = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(src, encoding="utf-8") as fh:
                j = json.load(fh)
            for k in ("rows", "lamps", "stones", "people", "groups", "id", "p"):
                if isinstance(j.get(k), list):
                    j[k] = j[k][:20]
            with open(dst, "w", encoding="utf-8") as fh:
                json.dump(j, fh)
            if spc.check_all(tmp, require_trees=False):
                fails.append(f"{rel}: falso positivo sin mutar")
            m = copy.deepcopy(j); mut(m)
            with open(dst, "w", encoding="utf-8") as fh:
                json.dump(m, fh)
            hits = spc.check_all(tmp, require_trees=False)
            if not any(h.startswith(rel + ":") for h in hits):
                fails.append(f"{rel}: la mutación no se detectó")
            os.remove(dst)
        os.remove(os.path.join(tmp, "pipeline", "quarantine", "q.json"))
        shutil.copy(os.path.join(ROOT, "pipeline", "quarantine", spc.REQUIRED_FILES[0]), os.path.join(tmp, "pipeline", "quarantine"))
        if not any(spc.REQUIRED_FILES[1] in h for h in spc.check_all(tmp)):
            fails.append("no detecta que falta un archivo de cuarentena")
        fam = os.path.join(tmp, "fam")
        os.makedirs(os.path.join(fam, "api", "v1"))
        for f in spc.FAMILIES[1:]:
            os.symlink(os.path.join(ROOT, "api", "v1", f), os.path.join(fam, "api", "v1", f))
        if spc.missing_families(fam) != [f"falta la familia api/v1/{spc.FAMILIES[0]}"]:
            fails.append("no detecta que falta una familia de la API")
        os.symlink(os.path.join(ROOT, "api", "v1", spc.FAMILIES[0]), os.path.join(fam, "api", "v1", spc.FAMILIES[0]))
        if spc.missing_families(fam):
            fails.append("falso positivo con todas las familias de la API")
        shutil.rmtree(fam)
        r = subprocess.run([sys.executable, CHK, "--root", tmp], capture_output=True)
        if r.returncode == 0:
            fails.append("el programa salió con 0 ante un fallo")
    finally:
        shutil.rmtree(tmp)
    if fails:
        print("suppressed-mutation-check: FALLA\n  " + "\n  ".join(fails)); sys.exit(1)
    print(f"suppressed-mutation-check: OK — {len(CASES)} mutaciones detectadas y árbol vacío rechazado")


if __name__ == "__main__":
    main()
