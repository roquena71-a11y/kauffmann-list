"""Adaptador 'lamparas': lee conjuntos de lámparas por ciudad (data/cdec/ CC BY 4.0, data/lamparas/ CC0, data/wo2/ CC BY-SA 4.0).

Solo lectura: no modifica los archivos de origen. No emite coordenadas de anclas OSM en familias CC0.
Fase 0 (H-01 / A2): eliminado default_fate; exige prueba individual verificada de fallecimiento/persecución
(evidence_file). v63: ni un ID institucional ni una fecha de muerte bastan por sí solos; solo valen las pruebas de
ALLOWED_BASES (ver pipeline/PRUEBA-DE-MUERTE.md).
"""
import glob
import os
import re

from ..prueba_muerte import reglas
from ..util import REPO_ROOT, clean_str, load_json, normalize_date

QID_RE = re.compile(r"^Q[0-9]+$")
LAST_DAY = "1945-05-08"
# Listas cerradas de pruebas admitidas por fuente, con Q-ids explícitos (pipeline/prueba_muerte/listas.json).
ALLOWED_BASES = reglas.ALLOWED
PREFIX_SOURCE = (("wd-", "lamparas_cc0"), ("cdec-", "cdec_italia"), ("wo2-", "wo2_personen"))


def _load_evidence(inp):
    ev_path = inp.get("evidence_file")
    ev_key = inp.get("evidence_key")
    if not ev_path:
        return {}
    full = ev_path if os.path.isabs(ev_path) else os.path.join(REPO_ROOT, ev_path)
    data = load_json(full)  # si falta, el build falla
    groups = data.get(ev_key) if ev_key else data
    if not groups:
        raise ValueError("%s: sin pruebas para %s" % (ev_path, ev_key))
    allowed = ALLOWED_BASES.get(ev_key)
    out = {}
    for basis, ids in groups.items():
        if allowed is None or not allowed.fullmatch(basis):
            raise ValueError("%s: prueba no admitida para %s: %s" % (ev_path, ev_key, basis))
        for pid in ids:
            out[pid] = basis
    return out


def after_war(death_date):
    """Muerte posterior al 8-5-1945. «1945» y «1945-05» no permiten saberlo."""
    return bool(death_date) and death_date > LAST_DAY and death_date != "1945-05"


def _individual_fate(pid, death_date, evidence):
    """Determina fate y fate_basis únicamente con prueba individual por registro (sin default_fate)."""
    basis = evidence.get(pid)
    src = next((s for pre, s in PREFIX_SOURCE if pid.startswith(pre)), None)
    if basis and reglas.valid(src, basis, death_date):
        return "died_in_persecution", basis
    return "unknown", None


def fetch(cfg, ctx):
    if "default_fate" in cfg:
        raise ValueError("default_fate está prohibido en %s (Fase 0 H-01/A2): exige prueba individual" % cfg.get("id"))
    sid = cfg["id"]
    inp = cfg.get("input") or {}
    base_dir = os.path.join(REPO_ROOT, inp["dir"])
    idx_path = os.path.join(base_dir, "index.json")
    idx = load_json(idx_path) if os.path.exists(idx_path) else {}
    retrieved = (inp.get("retrieved") or idx.get("generado") or "")[:10] or None
    strip_prefix = inp.get("strip_prefix") or ""
    url_tpl = cfg.get("record_url_template")
    link_label = cfg.get("link_label") or cfg.get("name")
    evidence = _load_evidence(inp)
    id_prefix = cfg["id_prefix"]
    lic = cfg["license"]
    attr = cfg["attribution"]

    c_dir = os.path.join(base_dir, "c")
    n = 0
    for path in sorted(glob.glob(os.path.join(c_dir, "*.json"))):
        data = load_json(path)
        meta = data.get("meta") or {}
        city = clean_str(meta.get("ciudad"))
        cq = clean_str(meta.get("ciudad_qid"))
        if cq and not QID_RE.match(cq):
            cq = None
        for lamp in data.get("lamps") or []:
            raw_id = clean_str(lamp.get("id"))
            if not raw_id:
                continue
            is_qid = bool(QID_RE.match(raw_id))
            if is_qid:
                pid = "wd-" + raw_id
                record_id = raw_id
                rec_url = "https://www.wikidata.org/wiki/" + raw_id
                identifiers = {"wikidata": raw_id}
                links = [{"type": "wikidata", "url": rec_url, "label": None, "license": None,
                          "text_url": None, "source_id": sid}]
            else:
                record_id = raw_id[len(strip_prefix):] if (strip_prefix and raw_id.startswith(strip_prefix)) else raw_id
                pid = "%s-%s" % (id_prefix, record_id)
                rec_url = url_tpl.format(id=record_id) if url_tpl else None
                identifiers = {}
                links = ([{"type": "described_at", "url": rec_url, "label": link_label,
                           "license": lic, "text_url": None, "source_id": sid}] if rec_url else [])

            is_birth = lamp.get("t") == "n"
            place_label = clean_str(lamp.get("r")) or city
            places = []
            if place_label:
                pl = {"role": "birth" if is_birth else "residence", "label": place_label, "source_id": sid}
                if city:
                    pl["locality"] = city
                if cq:
                    pl["wikidata"] = cq
                places.append(pl)

            death_date = normalize_date(lamp.get("d"))
            fate, fate_basis = _individual_fate(pid, death_date, evidence)

            yield {
                "id": pid,
                "subject_type": "person",
                "name": clean_str(lamp.get("n")),
                "given_name": None,
                "family_name": None,
                "birth_name": None,
                "birth_date": normalize_date(lamp.get("b")),
                "birth_place": city if is_birth else None,
                "death_date": death_date,
                "death_place": None,
                "fate": fate,
                "fate_basis": fate_basis,
                "deportations": [],
                "places": places,
                "memorials": [],
                "links": links,
                "identifiers": identifiers,
                "sources": [{"source_id": sid, "record_id": record_id, "url": rec_url,
                             "license": lic, "attribution": attr, "retrieved": retrieved}],
            }
            n += 1
            if ctx.limit and n >= ctx.limit:
                return
