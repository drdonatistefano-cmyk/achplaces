#!/usr/bin/env python3
"""Wikipedia nella «Scheda» di Places (29/11/2026, Stefano: «Recuperiamo quello spazio per una descrizione e il loro link a
Wikipedia», dopo aver tolto i riquadri dei numeri).

Per ogni comune, provincia, regione e zona tradizionale della guida trova la voce di Wikipedia (italiana e inglese) e ne
prende l'inizio (le prime frasi dell'introduzione), con il titolo per il link diretto alla voce. Testo di Wikipedia, licenza
CC BY-SA 4.0: la Scheda lo mostra citando la fonte con il link alla voce.

Come trova la voce, senza tirare a indovinare:
  comuni     Wikidata, dal codice ISTAT del comune (proprietà P635) → voce di it.wikipedia e di en.wikipedia
  province   titolo ufficiale dal tipo di ente della guida («Provincia di …», «Città metropolitana di …», «Libero consorzio
             comunale di …», «Provincia autonoma di …», «Ente di decentramento regionale di …»), controllato su Wikipedia
  regioni    nome della regione, controllato su Wikipedia
  zone       nome della zona, controllato su Wikipedia
Una voce che non esiste o è una pagina di disambiguazione si scarta (la Scheda torna al link di ricerca).
Voce inglese: il collegamento interlinguistico della voce italiana.

Scrive, nella cartella del sito, wiki/<sigla>.json (comuni e provincia di una provincia, caricato solo quando si apre la
Scheda di quella provincia o di un suo comune) e wiki/g.json (regioni e zone). Ogni voce: [titolo it, testo it, titolo en,
testo en]. Gira su GitHub (la rete arriva a Wikipedia e Wikidata), gratis; le voci cambiano poco: basta rifarlo ogni tanto.
Uso: python3 sorgenti/scheda/wiki.py [CARTELLA_DEL_SITO] [--prova N]
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UA = {"User-Agent": "AchPlacesGuide/1.0 (https://achplaces.com; scheda dei territori)"}
REGIONI = {"abruzzo": "Abruzzo", "basilicata": "Basilicata", "calabria": "Calabria", "campania": "Campania",
           "emilia-romagna": "Emilia-Romagna", "friuli-venezia-giulia": "Friuli-Venezia Giulia", "lazio": "Lazio",
           "liguria": "Liguria", "lombardia": "Lombardia", "marche": "Marche", "molise": "Molise", "piemonte": "Piemonte",
           "puglia": "Puglia", "sardegna": "Sardegna", "sicilia": "Sicilia", "toscana": "Toscana",
           "trentino-alto-adige": "Trentino-Alto Adige", "umbria": "Umbria", "valle-d-aosta": "Valle d'Aosta",
           "veneto": "Veneto"}
TIPO_PROV = {"Città metropolitana": ["Città metropolitana di {}", "Provincia di {}"],
             "Provincia": ["Provincia di {}", "Provincia del {}", "Provincia dell'{}"],
             "Libero consorzio": ["Libero consorzio comunale di {}", "Provincia di {}"],
             "Provincia autonoma": ["Provincia autonoma di {}"],
             "Ente di decentramento": ["Ente di decentramento regionale di {}", "Provincia di {}"],
             "Regione": []}
MAX_TESTO = 460


def get(url, dati=None, prove=5):
    for i in range(prove):
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode(dati).encode() if dati else None, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # rete lenta o limite di frequenza: si aspetta e si riprova
            print("  riprovo", url[:60], type(e).__name__, flush=True)
            time.sleep(4 + 6 * i)
    return None


def pulisci(t):
    """Le prime frasi, senza pronuncia, note fonetiche e parentesi vuote; tagliate a fine frase."""
    t = re.sub(r"\s*\((?:AFI|IPA|pronuncia|listen|ascolta)[^()]*(?:\([^()]*\)[^()]*)*\)", "", t or "", flags=re.I)
    # inglese: pronuncia fra parentesi quadre e nomi in altre lingue «(Italian: …; Latin: …)»
    t = re.sub(r"\s*\[[^\[\]]*\]", "", t)
    # parentesi di pronuncia, anche annidate («( TUSS-ee-ə, TUSH-(ee-)ə, Italian:)»): dalla più interna, finché ce ne sono
    PRON = re.compile(r"[əˈˌːʃʒθðŋɛɔʎɲ]|\b(?:Italian|Latin|pronounced|pronunciation|dialect|US also|UK also)\b|:\s*$|ee-|^[a-z-]{1,4}$")
    while True:
        n = re.sub(r"\s*\(([^()]*)\)", lambda m: "" if PRON.search(m.group(1)) or not m.group(1).strip(" ;,") else m.group(0), t)
        if n == t:
            break
        t = n
    t = re.sub(r"\s+([,.;])", r"\1", t)
    t = re.sub(r"\(\s*[;,]?\s*\)", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= MAX_TESTO:
        return t
    taglio = t[:MAX_TESTO]
    p = max(taglio.rfind(". "), taglio.rfind("! "), taglio.rfind("? "))
    return taglio[:p + 1] if p > 120 else taglio.rsplit(" ", 1)[0] + "…"


def voci(lingua, titoli):
    """{titolo chiesto: (titolo vero, testo, titolo inglese)} per i titoli che esistono e non sono disambiguazioni."""
    out, titoli = {}, list(dict.fromkeys(t for t in titoli if t))
    for i in range(0, len(titoli), 20):
        blocco = titoli[i:i + 20]
        q = {"action": "query", "format": "json", "formatversion": 2, "redirects": 1, "prop": "extracts|pageprops|langlinks",
             "exintro": 1, "explaintext": 1, "exsentences": 3, "exlimit": 20, "ppprop": "disambiguation",
             "lllang": "en", "lllimit": 500, "titles": "|".join(blocco)}
        r = get(f"https://{lingua}.wikipedia.org/w/api.php", q)
        if not r or "query" not in r:
            continue
        Q = r["query"]
        mappa = {t: t for t in blocco}
        for x in Q.get("normalized", []):
            mappa = {k: (x["to"] if v == x["from"] else v) for k, v in mappa.items()}
        for x in Q.get("redirects", []):
            mappa = {k: (x["to"] if v == x["from"] else v) for k, v in mappa.items()}
        pag = {p["title"]: p for p in Q.get("pages", [])}
        for chiesto, vero in mappa.items():
            p = pag.get(vero) or {}
            if p.get("missing") or p.get("invalid") or "disambiguation" in (p.get("pageprops") or {}):
                continue
            testo = pulisci(p.get("extract") or "")
            if len(testo) < 40:
                continue
            en = next((l.get("title") for l in p.get("langlinks") or [] if l.get("lang") == "en"), "")
            out[chiesto] = (p["title"], testo, en)
        time.sleep(0.3)
    return out


def da_wikidata(istat):
    """{codice ISTAT: (voce it, voce en)} da Wikidata (P635)."""
    out = {}
    for i in range(0, len(istat), 300):
        v = " ".join(f'"{x}"' for x in istat[i:i + 300])
        q = ("SELECT ?i ?it ?en WHERE { VALUES ?i { %s } ?c wdt:P635 ?i . FILTER NOT EXISTS { ?c wdt:P576 [] } "
             "OPTIONAL { ?it schema:about ?c ; schema:isPartOf <https://it.wikipedia.org/> } "
             "OPTIONAL { ?en schema:about ?c ; schema:isPartOf <https://en.wikipedia.org/> } }") % v
        r = get("https://query.wikidata.org/sparql", {"query": q, "format": "json"})
        for b in (r or {}).get("results", {}).get("bindings", []):
            t = lambda k: urllib.parse.unquote(b[k]["value"].rsplit("/wiki/", 1)[1]).replace("_", " ") if k in b else ""  # noqa: E731
            if t("it") and b["i"]["value"] not in out:
                out[b["i"]["value"]] = (t("it"), t("en"))
        time.sleep(1)
    return out


def elenchi(sito):
    sys.path.insert(0, os.path.join(sito, "sorgenti"))
    from leggi_dati import righe
    m = json.load(open(os.path.join(sito, "manifest.json")))
    d = json.load(open(os.path.join(sito, m["dati"])))
    r, Z = righe(d), d["dz"]
    val = lambda c, k: Z[k][c[k]] if isinstance(c.get(k), int) else c.get(k)  # noqa: E731
    com, prov = [], {}
    for c in r["c"]:
        com.append((c["slug"], c["name"], c.get("istat", ""), c["prov"]))
        prov.setdefault(c["prov"], (val(c, "provName"), val(c, "provKind"), val(c, "regione")))
    zone = {}
    t = open(os.path.join(sito, "index.html"), encoding="utf-8").read()
    mz = re.search(r'ZONE_ACH=(\{"n":\{.*?\})', t)
    if mz:
        zone = json.loads(mz.group(1) + "}")["n"]
    return com, prov, zone


def main(argv):
    sito = next((a for a in argv if not a.startswith("--") and os.path.isdir(a)), RAD)
    prova = int(argv[argv.index("--prova") + 1]) if "--prova" in argv else 0
    com, prov, zone = elenchi(sito)
    if prova:
        com, prov = com[:prova], dict(list(prov.items())[:3])
        zone = dict(list(zone.items())[:3])
    print(len(com), "comuni,", len(prov), "province,", len(zone), "zone", flush=True)
    wd = da_wikidata(sorted({c[2] for c in com if c[2]}))
    print("Wikidata:", len(wd), "comuni con voce", flush=True)
    # province: titolo dal tipo di ente; la Valle d'Aosta (ente «Regione») prende la voce della regione
    cand = {s: [f.format(n) for f in TIPO_PROV.get(k, ["Provincia di {}"])] or [REGIONI.get(rg, n)] for s, (n, k, rg) in prov.items()}
    ti = [c for c in (wd.get(x[2], ("", ""))[0] for x in com) if c] + [t for l in cand.values() for t in l] \
        + list(REGIONI.values()) + list(zone.values())
    IT = voci("it", ti)
    EN = voci("en", list({v[2] for v in IT.values() if v[2]} | {e for _, e in wd.values() if e}))
    def voce(titolo, en_wd=""):
        v = IT.get(titolo)
        if not v:
            return None
        e = EN.get(v[2] or en_wd)
        return [v[0], v[1], e[0] if e else "", e[1] if e else ""]
    per_prov = {}
    for slug, nome, istat, sig in com:
        it, en = wd.get(istat, ("", ""))
        x = voce(it, en)
        if x:
            per_prov.setdefault(sig, {"c": {}})["c"][slug] = x
    for sig, l in cand.items():
        x = next((voce(t) for t in l if voce(t)), None)
        if x:
            per_prov.setdefault(sig, {"c": {}})["v"] = x
    g = {"r": {k: voce(n) for k, n in REGIONI.items() if voce(n)}, "z": {k: voce(n) for k, n in zone.items() if voce(n)}}
    usc = os.path.join(sito, "wiki")
    os.makedirs(usc, exist_ok=True)
    for sig, v in per_prov.items():
        json.dump(v, open(os.path.join(usc, sig.lower() + ".json"), "w", encoding="utf-8"), ensure_ascii=False,
                  separators=(",", ":"))
    json.dump(g, open(os.path.join(usc, "g.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    nc = sum(len(v["c"]) for v in per_prov.values())
    print(f"Wikipedia: comuni {nc} su {len(com)}, province {sum('v' in v for v in per_prov.values())} su {len(prov)}, "
          f"regioni {len(g['r'])} su 20, zone {len(g['z'])} su {len(zone)}; in inglese "
          f"{sum(1 for v in per_prov.values() for x in v['c'].values() if x[2])} comuni")
    manca = [n for k, n in zone.items() if k not in g["z"]]
    if manca:
        print("zone senza voce (resta il link di ricerca):", ", ".join(manca))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
