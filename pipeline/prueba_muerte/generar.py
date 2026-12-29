"""Genera pipeline/lamparas_evidence.json y las decisiones de retirada, cuarentena y restauración.

Entrada: instantanea.json.gz (Wikidata del 2026-12-29 con redirecciones resueltas, CDEC y WO2) y decisiones.json.
Uso: python3 -m pipeline.prueba_muerte.generar [--check]
"""
import collections
import glob
import gzip
import json
import os
import re
import sys

from . import reglas as R

PIPE = os.path.dirname(R.HERE)
REPO = os.path.dirname(PIPE)


_DOUBT = []


def drop_stale_deaths(records):
    """Descarta fechas de muerte de la caché SPARQL que Wikidata ya había retirado el 2026-12-29."""
    stale = load(os.path.join(R.HERE, "decisiones.json"))["fecha_muerte_obsoleta_en_cache"]
    for r in records:
        if r["id"] in stale and r.get("death_date") == stale[r["id"]]:
            r["death_date"] = None


def murdered_doubtful(pid, d):
    """Un homicidio genérico de Wikidata no se publica como murdered fuera de 1933 … 1945-05-08 ni con rol de superviviente."""
    if not _DOUBT:
        _DOUBT.append(set(load(os.path.join(R.HERE, "decisiones.json"))["cc0_murdered_con_rol_superviviente"]))
    return pid in _DOUBT[0] or bool(d and not R.inrange(d))


def load(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def snapshot():
    with gzip.open(os.path.join(R.HERE, "instantanea.json.gz"), "rt", encoding="utf-8") as fh:
        return json.load(fh)


def _first(desc, rx):
    for lang in ["en", "de", "cs"] + sorted(desc):
        s = desc.get(lang, "")
        m = rx.search(s)
        if m:
            return s[max(0, m.start() - 50):m.end() + 50].strip()
    return None


def doubt(rec, dec):
    """(categoría, motivo) si hay motivo de duda; None si no."""
    i, c, desc, d = rec["id"], rec["c"], rec["desc"], rec["d"]
    roles = set(c.get("P2868", []))
    dates = ([d] if d else []) + R.wdates(c)
    sd = None if i in dec["no_superviviente"] else _first(desc, R.SURV)
    if R.SURVIVOR in roles or sd:
        why = "P2868=Q12409870 (Holocaust survivor)" if R.SURVIVOR in roles else "descripción: «%s»" % sd
        if roles & R.ROLES or any(R.inrange(x) for x in dates) or R.CAMPS & set(c.get("P20", [])) \
                or any(R.DHOLO.search(s) or R.DKILL.search(s) for s in desc.values()):
            return "superviviente_contradictorio", why + "; también consta como víctima mortal o muerte ≤ 1945-05-08"
        return "retirar", "Superviviente: " + why
    for p in ("P102", "P241", "P410", "P463", "P39", "P1399", "P1416", "P1344", "P793"):
        for v in c.get(p, []):
            if v in R.LISTAS["afiliacion"]:
                return "afiliacion_ambigua", "señal de afiliación o colaboración: %s=%s (%s)" % (p, v, R.LISTAS["afiliacion"][v])
    cd = _first(desc, R.COLLAB)
    if cd:
        return "afiliacion_ambigua", "señal de colaboración en la descripción: «%s»" % cd
    if any(x < "1933" for x in dates):
        return "muerte_anterior_1933", "muerte " + dates[0]
    for v in c.get("P2868", []):
        if v in R.LISTAS["stb"]:
            return "indicio_posguerra", "registro StB de posguerra (P2868=%s)" % v
    for v in c.get("P793", []) + c.get("P1344", []):
        if v in R.LISTAS["eventos_posguerra"]:
            return "indicio_posguerra", "evento de posguerra o rescate: " + R.LISTAS["eventos_posguerra"][v]
    for v in c.get("P102", []):
        if v in R.LISTAS["partidos_posguerra"]:
            return "indicio_posguerra", "miembro de un partido de posguerra: " + R.LISTAS["partidos_posguerra"][v]
    if "Q1668073" in c.get("P2632", []) + c.get("P20", []) or any("internačního tábora" in s for s in desc.values()):
        return "indicio_posguerra", "preso del campo de internamiento de posguerra de Terezín"
    if i in dec["manual"]:
        return "indicio_posguerra", dec["manual"][i]
    return None


def classify(rec, dec):
    """Devuelve (estado, motivo_o_prueba, categoría). estado: retirar | cuarentena | mapa."""
    i, c, desc, d = rec["id"], rec["c"], rec["desc"], rec["d"]
    if i in dec["retirar"]:
        return "retirar", dec["retirar"][i], None
    if not c:
        return "cuarentena", "sin datos en Wikidata", "sin_datos"
    if rec.get("dup"):
        return "cuarentena", "redirección a %s, que ya está en el mapa" % rec["to"], "redireccion_duplicada"
    q = doubt(rec, dec)
    if q and q[0] == "retirar":
        return "retirar", q[1], None
    if q:
        return "cuarentena", q[1], q[0]
    dates = ([d] if d else []) + R.wdates(c)
    late = [x for x in dates if R.post(x)]
    if late:
        p = R.post_war_proof(c, desc, d) if rec["origen"] == "mapa" else None
        return ("mapa", p, "restaurada_1945") if p else ("cuarentena", "muerte " + late[0], "muerte_posterior_1945-05-08")
    if rec["origen"] == "mapa":
        p = R.proof(c, desc, d)
        if not p and not d and (not rec["b"] or rec["b"][:4] > "1916"):
            return "cuarentena", "sin fecha de muerte ni prueba", "sin_prueba_posiblemente_vivo"
        return "mapa", p, None
    if rec["origen"] == "cuarentena_v62_revisada":
        p = R.proof(c, desc, d)
        return ("mapa", p, "restaurada_v62") if p else ("cuarentena", None, "v62")
    p = R.strong(c, desc)
    if p and rec["origen"] == "retirada_antigua":
        return "mapa", p, "restaurada_retirada"
    if p and R.corroborated(c):
        return "mapa", p, "restaurada_v62_corroborada"
    return "cuarentena", None, "v62"


def generate():
    snap, dec = snapshot(), load(os.path.join(R.HERE, "decisiones.json"))
    res = {r["id"]: classify(r, dec) for r in snap["wikidata"]}
    ev = {"lamparas_cc0": {"wd-" + i: v[1] for i, v in res.items() if v[0] == "mapa" and v[1]},
          "cdec_italia": {i: "cdec_non_survivor" for i in snap["cdec"]}, "wo2_personen": {}}
    for i, (d, idx) in snap["wo2"].items():
        if i in dec["retirar"] or i in dec["wo2_unknown"]:
            continue
        p = R.wo2_proof([snap["wo2_sets"][k] for k in idx], d)
        if p:
            ev["wo2_personen"][i] = p
    out = {"_comment": "Generado por python3 -m pipeline.prueba_muerte.generar. Formato: {fuente: {prueba: [ids]}}. Reglas en pipeline/PRUEBA-DE-MUERTE.md.",
           "retrieved": "2026-12-29"}
    names = {q: n for v in R.LISTAS.values() if isinstance(v, dict) for q, n in v.items()}
    out["labels"] = {q: names[q] for q in sorted({q for b in ev["lamparas_cc0"].values() for q in re.findall(r"Q\d+", b)})}
    for src, m in ev.items():
        g = collections.defaultdict(list)
        for i, b in m.items():
            g[b].append(i)
        out[src] = {b: sorted(g[b]) for b in sorted(g)}
    return out, res, dec


def dumps(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":")) + "\n"


def check():
    out, res, dec = generate()
    err = []
    with open(os.path.join(PIPE, "lamparas_evidence.json"), encoding="utf-8") as fh:
        if fh.read() != dumps(out):
            err.append("lamparas_evidence.json no coincide con el generador")
    supp = set(load(os.path.join(PIPE, "suppressed.json"))["ids"])
    want = {"wd-" + i for i, v in res.items() if v[0] == "retirar"} | {i for i in dec["retirar"] if i.startswith("wo2-")}
    if want != set(load(os.path.join(PIPE, "retiradas-motivos-v63.json"))["reasons"]) or not want <= supp:
        err.append("las retiradas no coinciden con el generador")
    quar = {r["qid"] for f in glob.glob(os.path.join(PIPE, "quarantine", "*.json")) for r in load(f)["records"]}
    if quar != {i for i, v in res.items() if v[0] == "cuarentena"}:
        err.append("la cuarentena no coincide con el generador")
    rest = {r["qid"] for r in load(os.path.join(PIPE, "lamparas_restauradas.json"))["records"]}
    if rest != {i for i, v in res.items() if v[0] == "mapa" and v[2]}:
        err.append("las restauradas no coinciden con el generador")
    lamps = {x["id"]: x["d"] for f in glob.glob(os.path.join(REPO, "data/lamparas/c/*.json")) for x in load(f)["lamps"]}
    if set(lamps) != {i for i, v in res.items() if v[0] == "mapa"}:
        err.append("las lámparas del mapa no coinciden con el generador")
    if any(r["id"] in lamps and lamps[r["id"]] != r["d"] for r in snapshot()["wikidata"]):
        err.append("fechas del mapa distintas de la instantánea")
    return err


if __name__ == "__main__":
    if "--check" in sys.argv:
        e = check()
        print("prueba-muerte-generador: " + ("FALLA — " + "; ".join(e) if e else "OK — el generador reproduce lamparas_evidence.json, retiradas, cuarentena, restauradas y mapa"))
        sys.exit(1 if e else 0)
    with open(os.path.join(PIPE, "lamparas_evidence.json"), "w", encoding="utf-8") as fh:
        fh.write(dumps(generate()[0]))
