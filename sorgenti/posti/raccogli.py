#!/usr/bin/env python3
"""I fatti dei comuni per le loro schede (Stefano 1/1/2027 18:37: «con tutte le informazioni possibili»): abitanti, superficie, altitudine, patrono, CAP, prefisso, nome degli abitanti e
sito del Comune, da Wikidata (CC0, gratis). Gira nell'officina di GitHub (.github/workflows/posti-fatti.yml); il risultato va in sorgenti/data/comuni-fatti.json.
uso: python3 sorgenti/posti/raccogli.py USCITA.json"""
import json, re, sys, time, urllib.parse, urllib.request
UA = {"User-Agent": "AchPlacesGuide/1.0 (https://achplaces.com)", "Accept": "application/sparql-results+json"}
def chiedi(q):
    for n in range(6):
        try:
            r = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q}).encode(), headers=UA)
            return json.load(urllib.request.urlopen(r, timeout=120))["results"]["bindings"]
        except Exception as e: print("  riprovo", n + 1, str(e)[:120], flush=True); time.sleep(20 * (n + 1))
    sys.exit("Wikidata non risponde")
F = {}
def metti(nome, q, leggi=lambda b: b["v"]["value"]):
    l = chiedi(q); n = 0
    for b in l:
        i = b["istat"]["value"].strip().zfill(6)
        if not re.fullmatch(r"\d{6}", i): continue
        v = leggi(b)
        if v not in (None, ""): F.setdefault(i, {}).setdefault(nome, []).append(v); n += 1
    print(nome, n, flush=True); time.sleep(3)
num = lambda b: [round(float(b["v"]["value"]), 2), (b.get("d") or {}).get("value", "")[:10]]
metti("ab", "SELECT ?istat ?v ?d WHERE{?c wdt:P635 ?istat; p:P1082 ?s. ?s ps:P1082 ?v; wikibase:rank ?r. FILTER(?r!=wikibase:DeprecatedRank) OPTIONAL{?s pq:P585 ?d}}", num)
metti("kmq", "SELECT ?istat ?v WHERE{?c wdt:P635 ?istat; p:P2046/psn:P2046/wikibase:quantityAmount ?v}", lambda b: round(float(b["v"]["value"]) / 1e6, 2))
metti("alt", "SELECT ?istat ?v WHERE{?c wdt:P635 ?istat; p:P2044/psn:P2044/wikibase:quantityAmount ?v}", lambda b: round(float(b["v"]["value"])))
metti("sito", "SELECT ?istat ?v WHERE{?c wdt:P635 ?istat; wdt:P856 ?v}")
metti("cap", "SELECT ?istat ?v WHERE{?c wdt:P635 ?istat; wdt:P281 ?v}")
metti("pref", "SELECT ?istat ?v WHERE{?c wdt:P635 ?istat; wdt:P473 ?v}")
metti("patrono", "SELECT ?istat ?v WHERE{?c wdt:P635 ?istat; wdt:P417 ?p. ?p rdfs:label ?v. FILTER(lang(?v)='it')}")
metti("gente", "SELECT ?istat ?v WHERE{?c wdt:P635 ?istat; wdt:P1549 ?v. FILTER(lang(?v)='it')}")
metti("q", "SELECT ?istat ?v WHERE{?c wdt:P635 ?istat. BIND(STRAFTER(STR(?c),'entity/') AS ?v)}")
U = {}
for i, f in F.items():
    o = {}
    if "ab" in f: o["ab"] = max(f["ab"], key=lambda x: x[1]); o["ab"] = [int(o["ab"][0]), o["ab"][1][:4]]
    for k in ("kmq", "alt"):
        if k in f: o[k] = sorted(f[k])[len(f[k]) // 2]
    for k in ("sito", "patrono", "gente", "pref", "q"):
        if k in f: o[k] = sorted(set(f[k]), key=lambda x: (len(x), x))[:2] if k in ("patrono", "gente") else sorted(set(f[k]), key=lambda x: (not x.startswith("https"), len(x)))[0]
    if "cap" in f: o["cap"] = sorted(set(f["cap"]))[:6]
    U[i] = o
assert len(U) > 7000, len(U)
json.dump(U, open(sys.argv[1], "w"), ensure_ascii=False, separators=(",", ":"), sort_keys=True); print(len(U), "comuni")
