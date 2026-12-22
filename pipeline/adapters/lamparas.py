"""Adaptador 'lamparas': lee conjuntos de lámparas por ciudad (data/cdec/ CC BY 4.0 y data/lamparas/ CC0).

Solo lectura: no modifica los archivos de origen. No emite coordenadas de anclas OSM en familias CC0.
"""
import glob
import os
import re

from ..util import REPO_ROOT, clean_str, load_json, normalize_date

QID_RE = re.compile(r"^Q[0-9]+$")


def fetch(cfg, ctx):
    sid = cfg["id"]
    inp = cfg.get("input") or {}
    base_dir = os.path.join(REPO_ROOT, inp["dir"])
    idx_path = os.path.join(base_dir, "index.json")
    idx = load_json(idx_path) if os.path.exists(idx_path) else {}
    retrieved = (inp.get("retrieved") or idx.get("generado") or "")[:10] or None
    strip_prefix = inp.get("strip_prefix") or ""
    url_tpl = cfg.get("record_url_template")
    link_label = cfg.get("link_label") or cfg.get("name")
    default_fate = cfg.get("default_fate") or "unknown"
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

            yield {
                "id": pid,
                "subject_type": "person",
                "name": clean_str(lamp.get("n")),
                "given_name": None,
                "family_name": None,
                "birth_name": None,
                "birth_date": normalize_date(lamp.get("b")),
                "birth_place": city if is_birth else None,
                "death_date": normalize_date(lamp.get("d")),
                "death_place": None,
                "fate": default_fate,
                "fate_basis": None,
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
