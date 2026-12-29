"""Reglas de prueba de muerte (v63). Listas cerradas en listas.json; explicación en pipeline/PRUEBA-DE-MUERTE.md."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "listas.json"), encoding="utf-8") as _fh:
    LISTAS = json.load(_fh)
ROLES, EVDEATH, MSPEC, CAMPS, MGEN = (set(LISTAS[k]) for k in ("roles", "eventos_muerte", "muerte_especifica", "campos", "muerte_violenta"))
SIGR, SIGE, BAD = set(LISTAS["senal_P2868"]), set(LISTAS["senal_P793"]), set(LISTAS["muerte_incompatible"])
SURVIVOR = "Q12409870"
LANGS = ("en", "de", "cs", "nl", "fr", "it", "pl", "es")

SURV = re.compile(r'surviv|überleb|ueberleb|overlev|rescap|survivant|přeživ|přežil|preživ|prežil|ocalał|ocalon|przeżył|sopravviss|superstit|sobreviv|supravieț|túlélő|överlev|overlever|overlevende|выжив|пережил|уцелев|уціліл|вижил|ניצול|שריד|שארית|liberated|befreit|osvoboz|bevrijd|libéré|after 1945|nach 1945|po roce 1945|hidden child|kindertransport child|zeitzeug', re.I)
COLLAB = re.compile(r'konfident gestap|gestapo[- ]?(informant|informer|agent|spitzel|agentin)|(informant|informer|agent|informateur) (of|for|de|van|dla) (the |la |de )?gestapo|agent(em|ka)? gestap|informateur de la gestapo|nazi collaborator|collaborat(or|eur|rice) (with|of|des|avec)|^(nederlands|belgisch|frans)e? collaborateur|kollaborateur(in)? (der|mit)|kolaborant(ka)?\b|szmalcownik|udavač gestap', re.I)
KILL = r'(murdered|killed|perished|executed|gassed|ermordet|umgekommen|hingerichtet|vergast|zavražděn\w*|zabit[áý]?|zahynul\w*|umučen\w*|popraven\w*|vermoord|omgekomen|assassinée?|tuée?|uccis[oa]|zamordowan\w*|zginął|zginęła|asesinad[oa])'
CTX = r'(holocaust|holokaust|shoah|šoa|auschwitz|osvětim|oswiecim|oświęcim|treblink|sobibor|sobibór|majdanek|mauthausen|dachau|buchenwald|sachsenhausen|ravensbrück|bergen-belsen|terez[ií]n|theresienstadt|concentration camp|extermination camp|konzentrationslager|vernichtungslager|\bkz\b|koncentrační|vyhlazovací|concentratiekamp|vernietigingskamp|camp de concentration|déportation|campo di concentramento|obozie|ghetto|gett|gestapo|by (the )?nazis?\b|von (den )?(nazis|nationalsozialisten)|nacisty|gestapem)'
DKILL = re.compile(r'\b' + KILL + r'\b[^.;]{0,40}?' + CTX + '|' + CTX + r'[^.;]{0,40}?\b(ermordet|umgekommen|vergast|vermoord|omgekomen|zavražděn\w*|umučen\w*)|\bmorte? en déportation|\bumučen[áý]?\b', re.I)
DHOLO = re.compile(r"(holocaust|shoah|holokaust)[ -]?(victim|opfer|slachtoffer)|victim of (the )?(holocaust|shoah)|opfer des (holocaust|nationalsozialistischen völkermord)|oběť (holo[ck]austu|šoa)|slachtoffer van de holocaust|victime de la shoah|vittima dell.olocausto|ofiara (holocaustu|holokaustu)|víctima del holocausto", re.I)
RELATIVE = re.compile(r'\b(son|daughter|child|wife|husband|widow|widower|mother|father|parents?|brother|sister|relative|family|sohn|tochter|witwe|ehemann|ehefrau|syn|dcera|manžel\w*|vdov\w*|fils|fille|épouse|veuve|zoon|dochter|weduwe|figli[oa]|córka|żona)\b|descendant|nachfahr', re.I)
WEAK = re.compile(r'homosexual nazi victim|homosexuelles ns-opfer|prisoner of a nazi regime', re.I)
PATTERNS = (SURV, COLLAB, DKILL, DHOLO, WEAK, re.compile('internačního tábora'))


def wdates(c):
    out = set()
    for v in c.get("P570", []):
        m = re.match(r"\+?(\d{4})-(\d\d)-(\d\d).*/(\d+)$", v)
        if not m or int(m[4]) < 9:
            continue
        p = int(m[4])
        out.add(m[1] if p == 9 else "%s-%s" % (m[1], m[2]) if p == 10 else "%s-%s-%s" % (m[1], m[2], m[3]))
    return sorted(out)


def post(d):
    return bool(d) and d > "1945-05-08" and d != "1945-05"


def inrange(d):
    return bool(d) and "1933" <= d[:4] <= "1945" and not post(d)


def weak(desc):
    return any(WEAK.search(s) for s in desc.values()) and not any(DHOLO.search(s) for s in desc.values())


def strong(c, desc):
    """Reglas 1–4, sin mirar la fecha."""
    w = weak(desc)
    for v in c.get("P2868", []):
        if v in ROLES and not w:
            return "wikidata_victim_role:P2868=" + v
    for v in c.get("P793", []):
        if v in EVDEATH and not w:
            return "wikidata_death_event:P793=" + v
    for p, n in (("P1196", "manner"), ("P509", "cause")):
        for v in c.get(p, []):
            if v in MSPEC:
                return "wikidata_%s_of_death:%s=%s" % (n, p, v)
    for v in c.get("P20", []):
        if v in CAMPS:
            return "wikidata_place_of_death:P20=" + v
    return None


def signal(c, desc):
    if weak(desc) and ROLES & set(c.get("P2868", [])):
        return "P2868=" + sorted(ROLES & set(c["P2868"]))[0]
    for p, ok in (("P2868", SIGR), ("P2632", CAMPS), ("P793", SIGE)):
        for v in c.get(p, []):
            if v in ok:
                return "%s=%s" % (p, v)
    return None


def corroborated(c):
    """Corroboración independiente: muerte en un campo, transporte de deportación (P793/P1344) o muerte violenta."""
    return bool(CAMPS & set(c.get("P20", [])) or c.get("transport")
                or (MSPEC | MGEN) & set(c.get("P1196", []) + c.get("P509", [])))


def proof(c, desc, d):
    if d and not inrange(d):
        return None
    s = strong(c, desc)
    if s:
        return s
    sg = signal(c, desc)
    if sg:
        for p, n in (("P1196", "manner"), ("P509", "cause")):
            for v in c.get(p, []):
                if v in MGEN:
                    return "wikidata_%s_of_death:%s=%s+%s" % (n, p, v, sg)
    if BAD & set(c.get("P1196", []) + c.get("P509", [])):
        return None
    for lang in LANGS:
        t = desc.get(lang, "")
        if DKILL.search(t) and not RELATIVE.search(t):
            return "wikidata_description_killed:" + lang
    return None


def post_war_proof(c, desc, d):
    """Excepción: muerte en 1945 tras el 8 de mayo, con rol de víctima o muerte en un campo."""
    if not (post(d) and d[:4] == "1945") or any(x[:4] != "1945" for x in wdates(c)):
        return None
    if not weak(desc):
        for v in c.get("P2868", []):
            if v in ROLES:
                return "wikidata_1945_victim_role:P2868=" + v
    for v in c.get("P20", []):
        if v in CAMPS:
            return "wikidata_1945_place_of_death:P20=" + v
    return None


def wo2_proof(datasets, d):
    s = set(datasets)
    if s & set(LISTAS["wo2_excluyentes"]) or not d or not "1933" <= d[:4] <= "1945":
        return None
    for x in LISTAS["wo2_conjuntos"]:
        if x in s and (d >= "1940-05-10" or x in LISTAS["wo2_antes_1940_05_10"]):
            return "wo2_victim_dataset:" + x
    return None


def _alt(xs):
    return "(?:%s)" % "|".join(sorted(xs))


_SIG = "(?:P2868=%s|P2632=%s|P793=%s)" % (_alt(SIGR | ROLES), _alt(CAMPS), _alt(SIGE))
_MC = "wikidata_(?:manner_of_death:P1196|cause_of_death:P509)="
ALLOWED = {
    "lamparas_cc0": re.compile("|".join([
        "wikidata_(?:1945_)?victim_role:P2868=" + _alt(ROLES),
        "wikidata_death_event:P793=" + _alt(EVDEATH),
        _MC + _alt(MSPEC),
        "wikidata_(?:1945_)?place_of_death:P20=" + _alt(CAMPS),
        _MC + _alt(MGEN) + r"\+" + _SIG,
        "wikidata_description_killed:" + _alt(LANGS)])),
    "cdec_italia": re.compile("cdec_non_survivor"),
    "wo2_personen": re.compile("wo2_victim_dataset:" + _alt(LISTAS["wo2_conjuntos"])),
}


def valid(src, basis, d, check_date=True):
    rx = ALLOWED.get(src)
    if not rx or not rx.fullmatch(basis or ""):
        return False
    if not check_date:
        return True
    d = d or ""
    if d and not "1933" <= d[:4] <= "1945":
        return False
    if src == "wo2_personen":
        return bool(d) and (d >= "1940-05-10" or basis.split(":")[1] in LISTAS["wo2_antes_1940_05_10"])
    if src == "lamparas_cc0":
        if basis.startswith("wikidata_1945_"):
            return post(d)
        return not post(d)
    return True
