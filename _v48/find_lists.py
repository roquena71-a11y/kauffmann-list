#!/usr/bin/env python3
"""v48: descubre artículos-lista de Stolpersteine en TODAS las Wikipedias:
(1) Wikidata: ítems con P360 (es una lista de) = Q26703203/Q314003, todos sus sitelinks *wiki;
(2) categorías de listas (recursivas) en de/nl/cs/it/... ; (3) prefijos de título por idioma.
Salida: wp-raw/<lang>-titles.json (unión). Cache: wp-raw/find-cache.json"""
import json, os, sys, time, urllib.request, urllib.parse, collections
UA = "KauffmannListBot/0.2 (https://roquena71-a11y.github.io/kauffmann-list/; info@kauffmannlist.com) python-urllib"
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wp-raw")
def get(url):
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"}), timeout=180) as r: return json.load(r)
        except Exception as e: print("retry", i, e, file=sys.stderr); time.sleep(5 * (i + 1))
    raise SystemExit("falla " + url)
titles = collections.defaultdict(set)
# (1) Wikidata
q = """SELECT DISTINCT ?a WHERE { VALUES ?s {wd:Q26703203 wd:Q314003} ?i wdt:P360 ?s . ?a schema:about ?i ; schema:isPartOf ?w . FILTER(CONTAINS(STR(?w), ".wikipedia.org")) }"""
d = get("https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(q))
for b in d["results"]["bindings"]:
    u = b["a"]["value"]; lang = u.split("//")[1].split(".")[0]
    titles[lang].add(urllib.parse.unquote(u.split("/wiki/", 1)[1]).replace("_", " "))
print("wikidata:", {k: len(v) for k, v in titles.items()}, flush=True)
def api(lang, params):
    params = dict(params, format="json", formatversion="2")
    return get("https://%s.wikipedia.org/w/api.php?%s" % (lang, urllib.parse.urlencode(params)))
# (3) prefijos
PREFIXES = {
 "de": ["Liste der Stolpersteine"], "nl": ["Lijst van Stolpersteine", "Lijst van struikelstenen"],
 "cs": ["Seznam kamenů zmizelých", "Stolpersteine v", "Kameny zmizelých v"], "en": ["List of Stolpersteine", "Stolpersteine in"],
 "fr": ["Liste des Stolpersteine", "Liste des pavés de mémoire"], "it": ["Pietre d'inciampo"], "hu": ["Botlatókövek", "Botlatókő"],
 "sk": ["Zoznam kameňov zmiznutých", "Zoznam Stolpersteine", "Stolpersteine v", "Kamene zmiznutých"], "pl": ["Lista Stolpersteine", "Lista kamieni", "Stolpersteine w"],
 "no": ["Liste over snublesteiner", "Snublesteiner i"], "sv": ["Lista över snubbelstenar", "Snubbelstenar i"], "da": ["Snublesten i", "Liste over snublesten"],
 "es": ["Anexo:Stolpersteine", "Stolpersteine en"], "ca": ["Llista de Stolpersteine", "Llista de llambordes", "Stolpersteine a"], "lt": ["Kliuvinių akmenys", "Stolpersteine"],
 "lv": ["Klupšanas akmeņi"], "ru": ["Список камней преткновения", "Камни преткновения в"], "uk": ["Список каменів спотикання", "Камені спотикання в"],
 "sr": ["Списак камена спотицања", "Stolpersteine u"], "hr": ["Popis kamena spoticanja", "Stolpersteine u", "Kamenovi spoticanja"], "sl": ["Seznam spotikavcev", "Spotikavci v", "Stolpersteine v"],
 "ro": ["Lista Stolpersteine", "Stolpersteine în"], "el": ["Stolpersteine"], "he": ["אבני נגף ב", "רשימת אבני נגף"], "fi": ["Kompastuskivet"], "pt": ["Lista de Stolpersteine", "Stolpersteine em"],
 "lb": ["Lëscht vun de Stolpersteng", "Stolpersteng"], "fy": ["List fan stroffelstiennen"], "eo": ["Listo de Stolpersteine"], "be": ["Камяні спатыкнення"],
}
CATS = {"de": ["Kategorie:Liste (Stolpersteine)"], "nl": ["Categorie:Lijsten van struikelstenen", "Categorie:Lijst van Stolpersteine"], "cs": ["Kategorie:Seznamy kamenů zmizelých"], "it": ["Categoria:Pietre d'inciampo"], "en": ["Category:Lists of Stolpersteine"]}
for lang, ps in PREFIXES.items():
    for p in ps:
        cont = {}
        try:
            while True:
                d = api(lang, dict(action="query", list="allpages", apprefix=p, aplimit="max", apnamespace=0, apfilterredir="nonredirects", **cont))
                if "query" not in d: break
                titles[lang].update(x["title"] for x in d["query"]["allpages"]); time.sleep(0.5)
                if "continue" not in d: break
                cont = {"apcontinue": d["continue"]["apcontinue"]}
        except SystemExit as e: print(lang, e)
for lang, cs in CATS.items():
    seen = set(); stack = list(cs)
    while stack:
        c = stack.pop()
        if c in seen: continue
        seen.add(c); cont = {}
        while True:
            try: d = api(lang, dict(action="query", list="categorymembers", cmtitle=c, cmlimit="max", cmtype="page|subcat", **cont))
            except SystemExit: break
            for m in d.get("query", {}).get("categorymembers", []):
                if m["ns"] == 14: stack.append(m["title"])
                elif m["ns"] == 0: titles[lang].add(m["title"])
            time.sleep(0.5)
            if "continue" not in d: break
            cont = {"cmcontinue": d["continue"]["cmcontinue"]}
    print(lang, "cats", len(seen), flush=True)
# (4) búsqueda por título en cada Wikipedia (atrapa espacios de nombres como «Anexo:» y títulos raros)
SEARCH = ["Stolpersteine", "Stolperstein", "struikelstenen", "kamenů zmizelých", "pietre d'inciampo", "snublesteiner", "snubbelstenar", "snublesten", "botlatókövek", "kamieni pamięci", "камни преткновения", "камені спотикання", "kamenovi spoticanja", "spotikavci", "llambordes Stolpersteine", "pavés de mémoire", "kameňov zmiznutých", "klupšanas akmeņi", "suklupimo akmenys"]
LANGS = sorted(set(PREFIXES) | set(titles))
for lang in LANGS:
    for term in SEARCH:
        try: d = api(lang, dict(action="query", list="search", srsearch='intitle:"%s"' % term, srnamespace="0|104", srlimit="500", srwhat="text"))
        except SystemExit: continue
        for m in d.get("query", {}).get("search", []):
            t = m["title"]
            if m.get("wordcount", 0) > 300: titles[lang].add(t)
        time.sleep(0.3)
    print(lang, "search", len(titles[lang]), flush=True)
# resolver redirecciones de wikidata (títulos ya canónicos normalmente)
os.makedirs(D, exist_ok=True)
for lang, ts in titles.items():
    json.dump(sorted(ts), open(os.path.join(D, lang + "-titles.json"), "w"), ensure_ascii=False)
print({k: len(v) for k, v in sorted(titles.items(), key=lambda x: -len(x[1]))})
