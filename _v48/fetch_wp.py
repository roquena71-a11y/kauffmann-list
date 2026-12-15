#!/usr/bin/env python3
"""Descarga wikitext de listas de Stolpersteine (MediaWiki API, CC BY-SA 4.0). Reanudable.
Salida: _v47/wp-raw/<lang>.jsonl (una página por línea) y <lang>-titles.json"""
import json, os, sys, time, urllib.request, urllib.parse
UA = "KauffmannListBot/0.1 (https://roquena71-a11y.github.io/kauffmann-list/; info@kauffmannlist.com) python-urllib"
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wp-raw")
PREFIXES = {
 "de": ["Liste der Stolpersteine"],
 "nl": ["Lijst van Stolpersteine", "Lijst van struikelstenen"],
 "cs": ["Seznam kamenů zmizelých", "Stolpersteine v"],
 "en": ["List of Stolpersteine", "Stolpersteine in"],
 "fr": ["Liste des Stolpersteine"],
 "it": ["Pietre d'inciampo"],
 "hu": ["Botlatókövek"],
 "sk": ["Zoznam kameňov zmiznutých", "Zoznam Stolpersteine", "Stolpersteine v"],
 "pl": ["Lista Stolpersteine", "Lista kamieni"],
}
def api(lang, params):
    params = dict(params, format="json", formatversion="2", maxlag="5")
    url = "https://%s.wikipedia.org/w/api.php?%s" % (lang, urllib.parse.urlencode(params))
    for i in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.load(r)
            if "error" in d and d["error"].get("code") == "maxlag":
                time.sleep(5 * (i + 1)); continue
            return d
        except Exception as e:
            print("retry", lang, i, e, file=sys.stderr); time.sleep(5 * (i + 1))
    raise SystemExit("API falla: " + url)
def titles(lang):
    f = os.path.join(D, lang + "-titles.json")
    if os.path.exists(f): return json.load(open(f))
    out = []
    for p in PREFIXES[lang]:
        cont = {}
        while True:
            d = api(lang, dict(action="query", list="allpages", apprefix=p, aplimit="max", apnamespace=0, apfilterredir="nonredirects", **cont))
            out += [x["title"] for x in d["query"]["allpages"]]
            time.sleep(1)
            if "continue" not in d: break
            cont = {"apcontinue": d["continue"]["apcontinue"]}
    out = sorted(set(out)); json.dump(out, open(f, "w"), ensure_ascii=False)
    return out
def fetch(lang):
    T = titles(lang); f = os.path.join(D, lang + ".jsonl"); done = set()
    if os.path.exists(f):
        for l in open(f):
            try: done.add(json.loads(l)["title"])
            except Exception: pass
    todo = [t for t in T if t not in done]
    print(lang, "títulos", len(T), "pendientes", len(todo), flush=True)
    with open(f, "a") as out:
        i = 0
        while i < len(todo):
            batch = todo[i:i + 20]
            d = api(lang, dict(action="query", prop="revisions", rvprop="ids|timestamp|content", rvslots="main", titles="|".join(batch)))
            got = 0
            for p in d.get("query", {}).get("pages", []):
                if "revisions" not in p: continue
                r = p["revisions"][0]
                out.write(json.dumps({"lang": lang, "title": p["title"], "pageid": p["pageid"], "revid": r["revid"], "timestamp": r["timestamp"], "text": r["slots"]["main"]["content"]}, ensure_ascii=False) + "\n"); got += 1
            out.flush()
            if got < len(batch) and "continue" in d:  # contenido truncado: lotes más pequeños
                print("lote truncado, reintento uno a uno", file=sys.stderr)
                for t in batch:
                    if t in done: continue
                # simple: reintentar resto individualmente
                have = {p["title"] for p in d["query"]["pages"] if "revisions" in p}
                for t in batch:
                    if t in have: continue
                    dd = api(lang, dict(action="query", prop="revisions", rvprop="ids|timestamp|content", rvslots="main", titles=t))
                    for p in dd["query"]["pages"]:
                        if "revisions" in p:
                            r = p["revisions"][0]
                            out.write(json.dumps({"lang": lang, "title": p["title"], "pageid": p["pageid"], "revid": r["revid"], "timestamp": r["timestamp"], "text": r["slots"]["main"]["content"]}, ensure_ascii=False) + "\n")
                    time.sleep(1)
                out.flush()
            i += len(batch); time.sleep(1)
            if (i // 20) % 10 == 0: print(lang, i, "/", len(todo), flush=True)
    print(lang, "HECHO", flush=True)
if __name__ == "__main__":
    for l in (sys.argv[1:] or list(PREFIXES)): fetch(l)
