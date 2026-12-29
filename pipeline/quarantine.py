"""Cuarentena (pipeline/quarantine/*.json): personas pendientes de revisión manual.

Quien está en cuarentena no sale en el mapa (data/lamparas, data/cdec, data/wo2) ni en api/v1, venga de la fuente que venga.
Lo aplican el build, validate, los generadores de tools/ y las pruebas. Si falta la carpeta o un archivo es incoherente, falla.
"""
import glob
import json
import os

QUARANTINE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quarantine")
SUPPRESSED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "suppressed.json")


REQUIRED_FILES = ("lamparas-sin-respaldo-v62.json", "lamparas-revision-v63.json")


def load_records(path=None, required=None):
    files = sorted(glob.glob(os.path.join(path or QUARANTINE_DIR, "*.json")))
    for name in (REQUIRED_FILES if required is None and path is None else required or ()):
        if not os.path.exists(os.path.join(path or QUARANTINE_DIR, name)):
            raise FileNotFoundError("falta el archivo de cuarentena %s" % name)
    if not files:
        raise FileNotFoundError("falta la cuarentena en %s" % (path or QUARANTINE_DIR))
    out, seen = [], set()
    for f in files:
        with open(f, encoding="utf-8") as fh:
            data = json.load(fh)
        recs = data["records"]
        if data.get("count") != len(recs):
            raise ValueError("%s: count %r distinto de %d registros" % (f, data.get("count"), len(recs)))
        for r in recs:
            if r["id"] in seen:
                raise ValueError("%s: id repetido %s" % (f, r["id"]))
            seen.add(r["id"])
            out.append(r)
    return out


def expand(ids):
    out = set()
    for x in ids:
        out.add(x)
        if x.startswith("wd-Q"):
            out.add(x[3:])
        elif x.startswith("Q") and x[1:].isdigit():
            out.add("wd-" + x)
    return out


def load_quarantine(path=None, required=None):
    return expand(r["id"] for r in load_records(path, required))


def blocked_ids():
    """Ids que ningún generador de lámparas puede publicar: retirados + en cuarentena."""
    with open(SUPPRESSED, encoding="utf-8") as fh:
        return expand(json.load(fh)["ids"]) | load_quarantine()


def quarantined_lamps():
    """Lámparas en cuarentena; los generadores de CDEC y WO2 las siguen usando para deduplicar."""
    return [r["lamp"] for r in load_records() if r.get("lamp")]
