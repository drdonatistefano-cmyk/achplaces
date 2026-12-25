#!/usr/bin/env python3
"""Orari di apertura da fonti aperte per «Organizza il viaggio» (25/12/2026, Stefano «Sì» a completarlo). Niente Google.
  1. Ministero della Cultura, dati.beniculturali.it (DBUnico, dati aperti): orari e giorni di chiusura dei luoghi della cultura
  2. OpenStreetMap (ODbL), voce opening_hours: luoghi da visitare e ristoranti
Gira nel flusso viaggio-orari.yml (da qui i due siti non si raggiungono) e scrive due file compressi; l'abbinamento alle
schede lo fa orari_abbina.py. uso: python3 sorgenti/viaggio/orari_cerca.py CARTELLA"""
import gzip, json, os, sys, time, urllib.parse, urllib.request
FUORI = sys.argv[1]; os.makedirs(FUORI, exist_ok=True)
UA = "AchsPlacesGuide/1.0 (https://achplaces.com)"


def chiedi(url, dati=None, attesa=120, tipo="application/json"):
    for p in range(5):
        try:
            r = urllib.request.Request(url, data=dati, headers={"User-Agent": UA, "Accept": tipo})
            return json.load(urllib.request.urlopen(r, timeout=attesa))
        except Exception as e:
            print("  riprovo:", str(e)[:150], flush=True); time.sleep(20 * (p + 1))
    return None


def salva(nome, x):
    with gzip.open(os.path.join(FUORI, nome), "wt", encoding="utf-8") as f: json.dump(x, f, ensure_ascii=False, separators=(",", ":"))
    print(nome, len(x), flush=True)


def ministero():
    """{codice: {n nome, c comune, q [lat,lng], a orari, k giorni di chiusura}}"""
    P = """PREFIX l0:<https://w3id.org/italia/onto/l0/> PREFIX rdfs:<http://www.w3.org/2000/01/rdf-schema#> PREFIX cis:<http://dati.beniculturali.it/cis/>
PREFIX clv:<https://w3id.org/italia/onto/CLV/> PREFIX ac:<https://w3id.org/italia/onto/AccessCondition/> """
    def pagine(q):
        off = 0
        while True:
            j = chiedi("https://dati.beniculturali.it/sparql?" + urllib.parse.urlencode({"query": P + q + f" LIMIT 5000 OFFSET {off}", "format": "application/sparql-results+json"}), tipo="application/sparql-results+json")
            b = j["results"]["bindings"] if j else []
            yield from ({k: v["value"] for k, v in x.items()} for x in b)
            if len(b) < 5000: return
            off += 5000; time.sleep(1)
    M = {}
    for x in pagine("SELECT ?s ?l ?d WHERE { ?s ac:hasAccessCondition ?a . ?a rdfs:label ?l ; l0:description ?d . FILTER(STRSTARTS(STR(?l),'Orari di apertura') || STRSTARTS(STR(?l),'Chiusura')) } ORDER BY ?s ?l"):
        m = M.setdefault(x["s"].rsplit("/", 1)[-1], {}); m["a" if x["l"].startswith("Orari") else "k"] = x["d"]
        m.setdefault("n", x["l"].split(": ", 1)[-1])
    for x in pagine("SELECT ?s ?a ?o ?c WHERE { ?s ac:hasAccessCondition ?z ; cis:hasSite ?t . ?t clv:hasGeometry ?g . ?g clv:lat ?a ; clv:long ?o . OPTIONAL { ?t cis:siteAddress ?i . ?i clv:hasCity ?c } } GROUP BY ?s ?a ?o ?c ORDER BY ?s"):
        m = M.get(x["s"].rsplit("/", 1)[-1])
        if m:
            m["c"] = urllib.parse.unquote(x.get("c", "").rsplit("/", 1)[-1]).replace("_", " ")
            try: m["q"] = [round(float(x["a"]), 5), round(float(x["o"]), 5)]
            except ValueError: pass
    salva("ministero.json.gz", M)


def osm():
    """[[nome, lat, lng, opening_hours, gruppo, check_date]]"""
    G = {"cultura": ['nwr["tourism"~"^(museum|gallery|attraction|viewpoint|zoo|aquarium|theme_park)$"]["opening_hours"]["name"](area.i);', 'nwr["historic"]["opening_hours"]["name"](area.i);',
                     'nwr["amenity"~"^(place_of_worship|theatre|library|arts_centre|monastery|marketplace|public_bath)$"]["opening_hours"]["name"](area.i);', 'nwr["leisure"~"^(park|garden|nature_reserve)$"]["opening_hours"]["name"](area.i);'],
         "tavola": ['nwr["amenity"~"^(restaurant|pub|bar|cafe|fast_food)$"]["opening_hours"]["name"](area.i);', 'nwr["tourism"~"^(guest_house|hotel|chalet)$"]["opening_hours"]["name"](area.i);']}
    fuori = []
    for g, L in G.items():
        for q in L:
            for srv in ("https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter"):
                j = chiedi(srv, urllib.parse.urlencode({"data": '[out:json][timeout:600];area["ISO3166-1"="IT"][admin_level=2]->.i;(' + q + ');out center tags;'}).encode(), 700)
                if j and j.get("elements"): break
            el = (j or {}).get("elements", []); print("  ", q[:70], len(el), flush=True)
            for e in el:
                t = e["tags"]; c = e.get("center") or e
                if "lat" in c: fuori.append([t["name"], round(c["lat"], 5), round(c["lon"], 5), t["opening_hours"], g, t.get("check_date:opening_hours") or t.get("opening_hours:check_date") or t.get("check_date") or ""])
            time.sleep(5)
    salva("osm.json.gz", fuori)


if __name__ == "__main__":
    ministero(); osm()
