"""v37 (auditoría A2/M4): las licencias por fuente que dice llms.txt salen de pipeline/sources/*.json, nunca a mano."""
import re
import unittest

from pipeline import agents
from pipeline.config import load_families, load_sources


def licence_lines(txt):
    """{archivo data/*-added-*.json: familia} según la sección «## Licences» de un llms.txt."""
    sec = txt.split("## Licences", 1)[1].split("\n## ", 1)[0]
    out = {}
    for line in sec.splitlines():
        m = re.match(r"- `api/v1/([a-z0-9-]+)/`", line) or re.match(r"- `(partners/[a-z0-9_]+)` \(map only", line)   # v48: permiso escrito
        if not m:
            continue
        for f in re.findall(r"`(data/[a-z0-9]+-added-\*\.json)`", line):
            out.setdefault(f, []).append(m.group(1))
    return out


def partner_errors(txt, fid, f, full=None):
    """v63: una fuente con permiso escrito (partners/) no anuncia su data/*-added-*.json, que no se publica; su línea de
    «## Licences» y el aviso de data/v38/ dicen que esas filas están en data/v38/ solo para el mapa, sin reutilización."""
    errs = []
    sec = txt.split("## Licences", 1)[1].split("\n## ", 1)[0]
    lines = [l for l in sec.splitlines() if l.startswith("- `%s` (map only, not in api/v1)" % fid)]
    if len(lines) != 1:
        errs.append("%s: %d líneas en llms.txt (se esperaba 1)" % (fid, len(lines)))
    else:
        for need in ("`data/v38/`", "contains these partner rows", "this map only", "no reuse permission", "do not copy or redistribute"):
            if need not in lines[0]:
                errs.append("%s: falta «%s»" % (fid, need))
    for name, doc in (("llms.txt", txt), ("llms-full.txt", full)):
        if doc is None:
            continue
        if f.split("*")[0] in doc:
            errs.append("%s cita %s, que no se publica" % (name, f))
        note = [l for l in doc.splitlines() if l.startswith("Carga rápida (v38).")]
        if len(note) != 1 or not all(n in note[0] for n in ("filas de socios", "solo para verse en este mapa", "no tienen permiso de reutilización")):
            errs.append("%s: el aviso de data/v38/ no menciona las filas de socios sin reutilización" % name)
    return errs


class LicencesInLlms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = load_sources()
        cls.families = load_families(sources=cls.sources)
        fam_indexes = {f: {"count_people": 1} for f in cls.families if not f.startswith("partners/")}
        fam_indexes["dl-de-by"] = {"count_people": 0}
        fam_indexes["dl-de-by-odbl"] = {"count_people": 0}   # v47: Leipzig (sin fechas) en su propia familia dl-de-by + ODbL
        fam_indexes["cc-by-4-odbl"] = {"count_people": 0}   # v60: Penzberg (sin fechas) en su propia familia CC BY 4.0 + ODbL
        cls.txt = agents.llms_txt(fam_indexes, cls.families, "2026-11-26", cls.sources)

    def test_every_added_file_under_its_source_family(self):
        got = licence_lines(self.txt)
        expected = {}
        for sid, cfg in self.sources.items():
            m = agents.ADDED_RE.match((cfg.get("input") or {}).get("path") or "")
            if m and cfg["license_family"].startswith("partners/"):
                self.assertEqual(partner_errors(self.txt, cfg["license_family"], "data/%s-added-*.json" % m.group(1)), [])
            elif m:
                expected["data/%s-added-*.json" % m.group(1)] = cfg["license_family"]
        self.assertTrue(expected)
        for f, fam in expected.items():
            self.assertEqual(got.get(f), [fam], "%s: llms.txt %s, pipeline %s" % (f, got.get(f), fam))
        self.assertEqual(sorted(got), sorted(expected))

    def test_den_haag_is_cc_by_4(self):
        self.assertEqual(self.sources["denhaag_opendata"]["license_family"], "cc-by-4")
        self.assertEqual(licence_lines(self.txt)["data/denhaag-added-*.json"], ["cc-by-4"])
        self.assertIn("Gemeente Den Haag", self.txt)

    def test_zero_family_explained_not_advertised(self):
        self.assertNotIn("Search manifest – dl-de-by", self.txt)
        line = [l for l in self.txt.splitlines() if l.startswith("- dl-de-by (")][0]
        self.assertIn("0 person records", line)
        self.assertIn("possibly-living rule", line)
        self.assertIn("data/dresden-added-*.json", line)
        self.assertNotIn("Search manifest – dl-de-by-odbl", self.txt)
        line2 = [l for l in self.txt.splitlines() if l.startswith("- dl-de-by-odbl (")][0]
        self.assertIn("0 person records", line2)
        self.assertIn("data/leipzig-added-*.json", line2)


if __name__ == "__main__":
    unittest.main()
