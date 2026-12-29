#!/usr/bin/env python3
"""Fase 0 (B1/B2): nadie figura como died_in_persecution solo por un ID institucional o solo por una fecha de muerte.

Comprobación independiente del adaptador (lista cerrada propia; reglas en pipeline/PRUEBA-DE-MUERTE.md):
  1. pipeline/lamparas_evidence.json solo contiene pruebas admitidas para cada fuente.
  2. Cada lámpara, pasada por el adaptador, solo sale died_in_persecution con su prueba; sin prueba sale unknown.
  3. Cada ficha died_in_persecution de api/v1 lleva una prueba válida que coincide con la registrada para esa persona.
     Las placas (inscription_text) y las listas municipales (source_field) se aceptan solo si no vienen de una fuente de lámparas.
  4. CDEC y WO2: cada una solo admite su propia prueba (cdec_non_survivor; wo2_victim_dataset:<conjunto de víctimas>).
  5. Ninguna lámpara de Wikidata muere después del 1945-05-08; los casos de la auditoría siguen fuera; ciudades_n y LICENCIAS.md al día.
  6. Autoprueba: los casos inválidos se rechazan.
"""
import collections
import glob
import json
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, ROOT)
from pipeline.adapters import lamparas  # noqa: E402
from pipeline.config import load_sources  # noqa: E402

SIGNAL = r"(?:P2868|P2632|P793|P1344)=Q\d+"
WD = re.compile(r"wikidata_victim_role:P2868=(?:Q5883980|Q113980000|Q111510085)"
                r"|wikidata_death_event:P793=(?:Q105070530|Q5883980)"
                r"|wikidata_manner_of_death:P1196=Q\d+(?:\+(?:" + SIGNAL + r"|desc))?"
                r"|wikidata_cause_of_death:P509=Q\d+(?:\+(?:" + SIGNAL + r"|desc))?"
                r"|wikidata_place_of_death:P20=Q\d+"
                r"|wikidata_description_killed:[a-z-]+"
                r"|death_date\+victim_signal:(?:" + SIGNAL + r"|desc|desc-[a-z-]+)")
WO2_SETS = set("joods_monument joodse_raadkleur personen_kamp_westerbork joden_bergenbelsen kazerne_dossin kinderen_loods24 anne_frank_stichting kamp_theresienstadt romaensinti kindertransporten_kampvught razzia_amsterdam transporten_cosel joodse_invalide centraal_israelitisch_weeshuis kamp_amersfoort its_amersfoort kamp_neuengamme its_vught crowdsourcing_vught kamp_sachsenhausen kamp_sachsenhausenreinie kamp_buchenwaldits kzgedenkstatte_buchenwald kzgedenkstatte_dachau kamp_dachau kampdachau_verzetsmuseum kamp_ravensbruck kzgedenkstatte_mittelbaudora gedenkboek_mauthausen doodenboeken_oranjehotel personen_oranjehotel razzia_putten razzia_merwede cap_arcona struikelstenen_achttiensept herdenkingsstenen_amersfoort kamp_erika kamp_schoorl kamp_stmichielsgestel".split())
PREFIX = {"lamparas_cc0": "wd-Q", "cdec_italia": "cdec-", "wo2_personen": "wo2-"}
AUDIT = "Q136376280 Q106470829 Q106472038 Q106782982 Q125342805 Q130383349 Q108919512 Q131471625 Q87040".split()


def valid(src, basis, death=None, check_date=True):
    basis, d = basis or "", death or ""
    if check_date and d and not "1933" <= d[:4] <= "1945":
        return False
    if src == "cdec_italia":
        return basis == "cdec_non_survivor"
    if src == "wo2_personen":
        kind, _, ds = basis.partition(":")
        return kind == "wo2_victim_dataset" and ds in WO2_SETS and (bool(d) or not check_date)
    if src == "lamparas_cc0":
        if not WD.fullmatch(basis):
            return False
        if check_date and ((d > "1945-05-08" and d != "1945-05") or (basis.startswith("death_date+") and not d)):
            return False
        return True
    return False


def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as fh:
        return json.load(fh)


def main():
    err = []

    def bad(m):
        err.append(m)

    for src in PREFIX:
        for b in ("death_date", "institutional_registry:arolsen", "institutional_registry:holocaust_cz", "", "P9109",
                  "death_date+victim_signal:P7571=Q1", "wikidata_victim_role:P2868=Q2026714", "wo2_victim_dataset:collaboratie"):
            if valid(src, b, "1942") or lamparas._individual_fate("x", "1942", {"x": b})[0] != "unknown":
                bad(f"autoprueba: se acepta {b!r} en {src}")
    if valid("lamparas_cc0", "cdec_non_survivor") or valid("lamparas_cc0", "wikidata_place_of_death:P20=Q7341", "1945-05-09"):
        bad("autoprueba: prueba de otra fuente o fecha posterior aceptada")
    if lamparas._individual_fate("x", "1942-05-01", {})[0] != "unknown":
        bad("autoprueba: la fecha sola basta en el adaptador")

    raw = load("pipeline/lamparas_evidence.json")
    ev = {}
    for src, pre in PREFIX.items():
        ev[src] = {}
        if not raw.get(src):
            bad(f"sin pruebas para {src}")
        for b, ids in (raw.get(src) or {}).items():
            if not valid(src, b, check_date=False):
                bad(f"{src}: prueba no admitida {b}")
            for i in ids:
                if not i.startswith(pre) or i in ev[src]:
                    bad(f"{src}: id inválido o repetido {i}")
                ev[src][i] = b

    class Ctx:
        limit = None
    srcs = load_sources()
    stats = collections.Counter()
    for src in PREFIX:
        try:
            for r in lamparas.fetch(srcs[src], Ctx()):
                stats[src] += 1
                if r["fate"] == "unknown":
                    stats[src + " unknown"] += 1
                elif r["fate_basis"] != ev[src].get(r["id"]) or not valid(src, r["fate_basis"], r["death_date"]):
                    bad(f"lámpara {r['id']}: {r['fate']} sin prueba válida ({r['fate_basis']})")
                d = r["death_date"] or ""
                if src == "lamparas_cc0" and d > "1945-05-08" and d != "1945-05":
                    bad(f"lámpara {r['id']}: muerte {d} posterior al 1945-05-08")
        except (ValueError, OSError) as e:
            bad(f"{src}: {e}")
        if not stats[src]:
            bad(f"{src}: 0 lámparas")

    n = 0
    for f in glob.glob(os.path.join(ROOT, "api/v1/**/people/by-surname/*.json"), recursive=True):
        for p in load(f)["people"]:
            n += 1
            if p.get("fate") != "died_in_persecution":
                continue
            b = p.get("fate_basis")
            from_ = (p.get("field_sources") or {}).get("fate") or [s["source_id"] for s in p["sources"]]
            lamp = [s for s in from_ if s in PREFIX]
            if lamp:
                ids = [p["id"]] + (p.get("alternate_ids") or [])
                if not any(valid(s, b, p.get("death_date")) and any(ev[s].get(i) == b for i in ids) for s in lamp):
                    bad(f"api {p['id']}: died_in_persecution sin prueba válida ({b})")
            elif b not in ("inscription_text", "source_field"):
                bad(f"api {p['id']}: died_in_persecution con base no admitida ({b})")
    if not n:
        bad("api/v1 sin fichas")

    supp = set(load("pipeline/suppressed.json")["ids"])
    err += [f"wd-{q} debe seguir en suppressed.json" for q in AUDIT if "wd-" + q not in supp]
    why = load("pipeline/retiradas-motivos-v63.json")["reasons"]
    err += [f"{i}: motivo sin retirada" for i in why if i not in supp or not why[i]]

    ix = load("data/lamparas/index.json")
    inf = load("_v52/lamparas-informe.json")
    nc = len(ix["ciudades"])
    if ix.get("ciudades_n") != nc or inf.get("ciudades_n") != nc:
        bad(f"ciudades_n desactualizado: índice {ix.get('ciudades_n')}, informe {inf.get('ciudades_n')}, real {nc}")
    with open(os.path.join(ROOT, "LICENCIAS.md"), encoding="utf-8") as fh:
        m = re.search(r"([\d.]+) personas CC0 en ([\d.]+) ciudades", fh.read())
    if not m or (int(m[1].replace(".", "")), int(m[2].replace(".", ""))) != (ix["n"], nc):
        bad("LICENCIAS.md: cifra de lámparas CC0 desactualizada")
    for g in ("lamparas_v50", "lamparas_v51", "lamparas_v52", "lamparas_cdec", "lamparas_wo2"):
        with open(os.path.join(ROOT, "tools", g + ".py"), encoding="utf-8") as fh:
            if "blocked_ids()" not in fh.read():
                bad(f"tools/{g}.py no aplica retiradas y cuarentena")

    if err:
        print(f"prueba-muerte-check: FALLA ({len(err)})")
        print("\n".join("  " + e for e in err[:30]))
        return 1
    print("prueba-muerte-check: OK — " + ", ".join(f"{s}: {stats[s]} lámparas ({stats[s + ' unknown']} unknown)" for s in PREFIX)
          + f"; {n} fichas de api/v1 revisadas, 0 died_in_persecution sin prueba")
    return 0


if __name__ == "__main__":
    sys.exit(main())
