#!/usr/bin/env python3
"""Fase 0: nadie figura como died_in_persecution (ni como murdered en cc0) sin prueba válida.

  1. Las listas cerradas de pipeline/prueba_muerte/listas.json no contienen valores prohibidos y coinciden con su huella.
  2. Cada lámpara, pasada por el adaptador, solo sale died_in_persecution con su prueba.
  3. Cada ficha de api/v1: died_in_persecution con prueba válida registrada para esa persona; murdered en cc0 solo con
     wikidata_manner_of_death, fuente wikidata_holocaust_victims y fecha 1933 … 1945-05-08. Una ficha de lámparas no puede
     tomar su destino de una fuente ajena.
  4. Existen los dos archivos de cuarentena; los casos de las auditorías siguen fuera; cifras al día.
Reglas en pipeline/PRUEBA-DE-MUERTE.md.
"""
import collections
import glob
import hashlib
import json
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, ROOT)
from pipeline.adapters import lamparas  # noqa: E402
from pipeline.config import load_sources  # noqa: E402
from pipeline.prueba_muerte import reglas  # noqa: E402
from pipeline.prueba_muerte.generar import murdered_doubtful  # noqa: E402
from pipeline.quarantine import REQUIRED_FILES, load_quarantine  # noqa: E402

PREFIX = {"lamparas_cc0": "wd-Q", "cdec_italia": "cdec-", "wo2_personen": "wo2-"}
AUDIT = "Q136376280 Q106470829 Q106472038 Q106782982 Q125342805 Q130383349 Q108919512 Q131471625 Q87040 Q105655153".split()
AUDIT_WO2 = ["wo2-98c18d0d-3f23-4fdd-9a77-138b34508470", "wo2-a85b6bda-f1fc-4291-8fad-1c69f7dbe393",
             "wo2-5731f1de-ba3a-4f3f-9e24-8a8f07e6641e", "wo2-77c74667-2dc7-4fc2-a84e-acf4533ad4f4"]
AUDIT_Q = "Q92467161 Q2847231 Q115495016 Q96654543 Q9263106 Q12173306 Q557855 Q4077247 Q2344364 Q4352153 Q9208010 Q438872 Q123126235".split()
# Valores que nunca pueden ser prueba: causas naturales, combate, superviviente, Segunda Guerra Mundial, Nueva York, desambiguación.
FORBIDDEN = {"Q3739104", "Q18663901", "Q12409870", "Q362", "Q60", "Q132677971", "Q1668073", "Q10737"}
LISTS_SHA = "a4b3b5c417d875aa35931b96832689d47fda259c7654a0c18eb23f35259092a5"


def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as fh:
        return json.load(fh)


def check_lists(raw):
    err = []
    if hashlib.sha256(raw).hexdigest() != LISTS_SHA:
        err.append("listas.json cambió sin actualizar la huella de la prueba")
    L = json.loads(raw)
    for k in ("roles", "eventos_muerte", "muerte_especifica", "campos", "muerte_violenta", "senal_P2868", "senal_P793"):
        err += [f"{k}: {q} prohibido" for q in FORBIDDEN & set(L[k])]
    err += [f"conjunto WO2 prohibido {x}" for x in set(L["wo2_conjuntos"]) & ({"anne_frank_stichting", "collaboratie"} | set(L["wo2_excluyentes"]))]
    return err


def load_evidence(raw):
    ev, err = {}, []
    for src, pre in PREFIX.items():
        ev[src] = {}
        if not raw.get(src):
            err.append(f"sin pruebas para {src}")
        for b, ids in (raw.get(src) or {}).items():
            if not reglas.valid(src, b, None, check_date=False):
                err.append(f"{src}: prueba no admitida {b}")
            for i in ids:
                if not i.startswith(pre) or i in ev[src]:
                    err.append(f"{src}: id inválido o repetido {i}")
                ev[src][i] = b
    return ev, err


def check_person(p, fam, ev):
    fate, b, d = p.get("fate"), p.get("fate_basis"), p.get("death_date") or ""
    if fate not in ("died_in_persecution", "murdered"):
        return None
    own = [s["source_id"] for s in p["sources"]]
    frm = (p.get("field_sources") or {}).get("fate") or own
    if not set(frm) <= set(own):
        return f"api {p['id']}: field_sources ajeno {frm}"
    lamp = [s for s in frm if s in PREFIX]
    if lamp:
        ids = [p["id"]] + (p.get("alternate_ids") or [])
        if fate != "died_in_persecution" or not any(reglas.valid(s, b, d) and any(ev[s].get(i) == b for i in ids) for s in lamp):
            return f"api {p['id']}: {fate} sin prueba válida ({b})"
        return None
    if fam == "cc0":
        if fate != "murdered" or b != "wikidata_manner_of_death" or frm != ["wikidata_holocaust_victims"]:
            return f"api {p['id']}: {fate} con base no admitida en cc0 ({b})"
        if murdered_doubtful(p["id"], d):
            return f"api {p['id']}: murdered con muerte {d} o rol de superviviente"
        return None
    if any(s in PREFIX for s in own):
        return f"api {p['id']}: ficha de lámparas con destino de otra fuente ({b})"
    if fate == "died_in_persecution" and b not in ("inscription_text", "source_field"):
        return f"api {p['id']}: died_in_persecution con base no admitida ({b})"
    return None


def check_quarantine(path=None):
    try:
        q = load_quarantine(path, REQUIRED_FILES)
    except (OSError, ValueError, KeyError) as e:
        return [str(e)]
    return [f"{x} debe seguir en cuarentena" for x in AUDIT_Q if x not in q]


def main():
    with open(os.path.join(ROOT, "pipeline/prueba_muerte/listas.json"), "rb") as fh:
        err = check_lists(fh.read())
    for src in PREFIX:
        for b in ("death_date", "institutional_registry:arolsen", "institutional_registry:holocaust_cz", "", "P9109",
                  "death_date+victim_signal:P7571=Q1", "death_date+victim_signal:P2868=Q2026714",
                  "wikidata_victim_role:P2868=Q2026714", "wo2_victim_dataset:collaboratie", "wo2_victim_dataset:anne_frank_stichting"):
            if reglas.valid(src, b, "1942") or lamparas._individual_fate(PREFIX[src] + "1", "1942", {PREFIX[src] + "1": b})[0] != "unknown":
                err.append(f"autoprueba: se acepta {b!r} en {src}")
    if reglas.valid("lamparas_cc0", "cdec_non_survivor", "1942") or reglas.valid("lamparas_cc0", "wikidata_place_of_death:P20=Q7341", "1945-05-09"):
        err.append("autoprueba: prueba de otra fuente o fecha posterior aceptada")
    if lamparas._individual_fate("wd-Q1", "1942-05-01", {})[0] != "unknown":
        err.append("autoprueba: la fecha sola basta en el adaptador")
    ev, e2 = load_evidence(load("pipeline/lamparas_evidence.json"))
    err += e2

    class Ctx:
        limit = None
    srcs = load_sources()
    stats = collections.Counter()
    for src in PREFIX:
        try:
            for r in lamparas.fetch(srcs[src], Ctx()):
                stats[src] += 1
                d = r["death_date"] or ""
                if r["fate"] == "unknown":
                    stats[src + " unknown"] += 1
                elif r["fate_basis"] != ev[src].get(r["id"]) or not reglas.valid(src, r["fate_basis"], d):
                    err.append(f"lámpara {r['id']}: {r['fate']} sin prueba válida ({r['fate_basis']})")
                if src == "lamparas_cc0" and reglas.post(d) and r["fate"] == "unknown":
                    err.append(f"lámpara {r['id']}: muerte {d} posterior al 1945-05-08 sin prueba")
        except (ValueError, OSError) as e:
            err.append(f"{src}: {e}")
        if not stats[src]:
            err.append(f"{src}: 0 lámparas")

    n = nm = 0
    for f in glob.glob(os.path.join(ROOT, "api/v1/**/people/by-surname/*.json"), recursive=True):
        fam = os.path.relpath(f, os.path.join(ROOT, "api/v1")).split("/people/")[0]
        for p in load(f)["people"]:
            n += 1
            nm += fam == "cc0" and p.get("fate") == "murdered"
            e = check_person(p, fam, ev)
            if e:
                err.append(e)
    if not n or not nm:
        err.append("api/v1 sin fichas")

    supp = set(load("pipeline/suppressed.json")["ids"])
    err += [f"{i} debe seguir en suppressed.json" for i in ["wd-" + q for q in AUDIT] + AUDIT_WO2 if i not in supp]
    why = load("pipeline/retiradas-motivos-v63.json")["reasons"]
    err += [f"{i}: motivo sin retirada" for i in why if i not in supp or not why[i]]
    err += check_quarantine(os.path.join(ROOT, "pipeline", "quarantine"))

    ix = load("data/lamparas/index.json")
    inf = load("_v52/lamparas-informe.json")
    nc = len(ix["ciudades"])
    if ix.get("ciudades_n") != nc or inf.get("ciudades_n") != nc:
        err.append(f"ciudades_n desactualizado: índice {ix.get('ciudades_n')}, informe {inf.get('ciudades_n')}, real {nc}")
    with open(os.path.join(ROOT, "LICENCIAS.md"), encoding="utf-8") as fh:
        m = re.search(r"([\d.]+) personas CC0 en ([\d.]+) ciudades", fh.read())
    if not m or (int(m[1].replace(".", "")), int(m[2].replace(".", ""))) != (ix["n"], nc):
        err.append("LICENCIAS.md: cifra de lámparas CC0 desactualizada")
    for g in ("lamparas_v50", "lamparas_v51", "lamparas_v52", "lamparas_cdec", "lamparas_wo2"):
        with open(os.path.join(ROOT, "tools", g + ".py"), encoding="utf-8") as fh:
            if "blocked_ids()" not in fh.read():
                err.append(f"tools/{g}.py no aplica retiradas y cuarentena")
    if err:
        print(f"prueba-muerte-check: FALLA ({len(err)})")
        print("\n".join("  " + e for e in err[:30]))
        return 1
    print("prueba-muerte-check: OK — " + ", ".join(f"{s}: {stats[s]} lámparas ({stats[s + ' unknown']} unknown)" for s in PREFIX)
          + f"; {n} fichas de api/v1 revisadas ({nm} murdered en cc0), 0 sin prueba")
    return 0


if __name__ == "__main__":
    sys.exit(main())
