#!/usr/bin/env python3
"""Mutaciones sobre copias de fichas reales: tests/prueba-muerte-check.py tiene que rechazarlas todas."""
import copy
import glob
import importlib.util
import os
import shutil
import sys
import tempfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
spec = importlib.util.spec_from_file_location("pmc", os.path.join(ROOT, "tests", "prueba-muerte-check.py"))
pmc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pmc)


def find(fam, pred):
    for f in sorted(glob.glob(os.path.join(ROOT, "api/v1", fam, "people/by-surname/*.json"))):
        for p in pmc.load(f)["people"]:
            if pred(p):
                return p
    sys.exit(f"prueba-muerte-mutation-check: FALLA — no hay ficha de muestra en {fam}")


def main():
    raw = pmc.load("pipeline/lamparas_evidence.json")
    ev, err = pmc.load_evidence(raw)
    lamp = find("cc0", lambda p: p["fate"] == "died_in_persecution" and p.get("death_date"))
    unk = find("cc0", lambda p: p["fate"] == "unknown" and [s["source_id"] for s in p["sources"]] == ["lamparas_cc0"])
    mur = find("cc0", lambda p: p["fate"] == "murdered" and p.get("death_date"))
    wo2 = find("cc-by-sa-4", lambda p: p["fate"] == "died_in_persecution")
    for p, fam in ((lamp, "cc0"), (unk, "cc0"), (mur, "cc0"), (wo2, "cc-by-sa-4")):
        if err or pmc.check_person(p, fam, ev):
            sys.exit("prueba-muerte-mutation-check: FALLA — falso positivo sin mutar")

    def mut(p, **kw):
        m = copy.deepcopy(p)
        fs = kw.pop("fs", None)
        m.update(kw)
        if fs:
            m["field_sources"] = dict(m.get("field_sources") or {}, fate=fs)
        return m

    def planted(p, src, b):
        """La prueba falsa está a la vez en la lista y en la ficha."""
        e2 = dict(ev, **{src: {p["id"]: b}})
        return pmc.check_person(mut(p, fate_basis=b), "cc-by-sa-4" if src == "wo2_personen" else "cc0", e2)

    tmp = tempfile.mkdtemp()
    try:
        shutil.copy(os.path.join(ROOT, "pipeline/quarantine/lamparas-sin-respaldo-v62.json"), tmp)
        lost = bool(pmc.check_quarantine(tmp))
    finally:
        shutil.rmtree(tmp)
    W = "lamparas_cc0"
    cases = {
        "P1196 causas naturales": planted(lamp, W, "wikidata_manner_of_death:P1196=Q3739104"),
        "P20 Nueva York": planted(lamp, W, "wikidata_place_of_death:P20=Q60"),
        "señal superviviente": planted(lamp, W, "wikidata_manner_of_death:P1196=Q149086+P2868=Q12409870"),
        "señal Segunda Guerra Mundial": planted(lamp, W, "wikidata_manner_of_death:P1196=Q149086+P1344=Q362"),
        "unknown → murdered": pmc.check_person(mut(unk, fate="murdered", fate_basis="wikidata_manner_of_death"), "cc0", ev),
        "unknown → murdered (field_sources ajeno)": pmc.check_person(mut(unk, fate="murdered", fate_basis="wikidata_manner_of_death", fs=["wikidata_holocaust_victims"]), "cc0", ev),
        "murdered en 1999": pmc.check_person(mut(mur, death_date="1999"), "cc0", ev),
        "source_field ajeno": pmc.check_person(mut(lamp, fate_basis="source_field", fs=["penzberg_opendata"]), "cc0", ev),
        "source_field ajeno con fuente añadida": pmc.check_person(mut(lamp, fate_basis="source_field", fs=["penzberg_opendata"], sources=lamp["sources"] + [{"source_id": "penzberg_opendata"}]), "cc0", ev),
        "WO2 1939 no admitido": planted(mut(wo2, death_date="1939-06-03"), "wo2_personen", "wo2_victim_dataset:personen_kamp_westerbork"),
        "WO2 anne_frank_stichting": planted(wo2, "wo2_personen", "wo2_victim_dataset:anne_frank_stichting"),
        "regla 7": planted(lamp, W, "death_date+victim_signal:P2868=Q2026714"),
        "falta archivo de cuarentena": lost,
    }
    bad = [k for k, v in cases.items() if not v]
    if bad:
        sys.exit("prueba-muerte-mutation-check: FALLA — no detectadas: " + ", ".join(bad))
    print(f"prueba-muerte-mutation-check: OK — {len(cases)} mutaciones detectadas")


if __name__ == "__main__":
    main()
