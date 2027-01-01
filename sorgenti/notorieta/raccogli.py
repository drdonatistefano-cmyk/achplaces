#!/usr/bin/env python3
"""I luoghi più famosi d'Italia secondo fonti libere (1/1/2027, Stefano: «quali sono i cosiddetti luoghi assolutamente da vedere»).
Gira su GitHub (.github/workflows/notorieta.yml). Per ogni posto d'Italia con un punto su Wikidata prende in quante lingue ne parla Wikipedia e che
cos'è; per i titoli italiani e inglesi le letture degli ultimi 60 giorni. Nessun dato di Google. Scrive out/luoghi.json:
[id wikidata, nome, lat, lon, lingue, titolo it, titolo en, [tipi], letture it, letture en]. Gli abbinamenti li fa sceglie.py."""
import json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
UA = {"User-Agent": "AchPlaces/1.0 (https://achplaces.com; redazione@achplaces.com)"}
MIN = 4
def prendi(u, dati=None, volte=6):
    for k in range(volte):
        try:
            r = urllib.request.Request(u, data=dati, headers={**UA, "Accept": "application/json"}); return json.load(urllib.request.urlopen(r, timeout=90))
        except Exception as x:
            print("riprovo", k, type(x).__name__, str(x)[:90], flush=True); time.sleep(4 * (k + 1))
    return None
def riquadro(a, b, c, d, L, persi):
    q = f"""SELECT ?i (SAMPLE(?c) AS ?p) (SAMPLE(?n) AS ?s) (SAMPLE(?l) AS ?nome) (SAMPLE(?ti) AS ?it) (SAMPLE(?te) AS ?en) (GROUP_CONCAT(DISTINCT ?k;separator=" ") AS ?tipi) WHERE {{
 SERVICE wikibase:box {{ ?i wdt:P625 ?c . bd:serviceParam wikibase:cornerSouthWest "Point({c} {a})"^^geo:wktLiteral . bd:serviceParam wikibase:cornerNorthEast "Point({d} {b})"^^geo:wktLiteral . }}
 ?i wikibase:sitelinks ?n . FILTER(?n>={MIN}) ?i wdt:P17 ?st . FILTER(?st IN (wd:Q38,wd:Q237)) OPTIONAL {{ ?i wdt:P31 ?t . BIND(STRAFTER(STR(?t),"entity/") AS ?k) }}
 OPTIONAL {{ ?i rdfs:label ?l . FILTER(LANG(?l)="it") }} OPTIONAL {{ ?w schema:about ?i; schema:isPartOf <https://it.wikipedia.org/>; schema:name ?ti }} OPTIONAL {{ ?e schema:about ?i; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?te }} }} GROUP BY ?i"""
    r = prendi("https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(q), volte=3)
    if r is None:
        if b - a < .1: persi.append([a, b, c, d]); return
        m, n = (a + b) / 2, (c + d) / 2
        for z in ((a, m, c, n), (a, m, n, d), (m, b, c, n), (m, b, n, d)): riquadro(*z, L, persi)
        return
    for x in r["results"]["bindings"]:
        v = lambda k: x.get(k, {}).get("value", ""); lo, la = map(float, v("p")[6:-1].split()); i = v("i").rsplit("/", 1)[1]
        L[i] = [i, v("nome") or v("it"), round(la, 5), round(lo, 5), int(v("s")), v("it"), v("en"), v("tipi").split(), 0, 0]
    time.sleep(1)
def letture(lingua, titoli):
    V = {}
    def blocco(l):
        base = {"action": "query", "prop": "pageviews", "pvipdays": "60", "format": "json", "formatversion": "2", "titles": "|".join(l)}; seg = {}
        for _ in range(40):
            r = prendi(f"https://{lingua}.wikipedia.org/w/api.php", urllib.parse.urlencode({**base, **seg}).encode())
            if not r: return
            for p in r.get("query", {}).get("pages", []):
                if p.get("pageviews"): V[p["title"]] = sum(n or 0 for n in p["pageviews"].values())
            if not r.get("continue"): return
            seg = r["continue"]
    with ThreadPoolExecutor(4) as ex: list(ex.map(blocco, [titoli[i:i + 50] for i in range(0, len(titoli), 50)]))
    return V
if __name__ == "__main__":
    L, persi = {}, []
    for a in range(35, 48):
        for c in range(6, 19): riquadro(a, a + 1, c, c + 1, L, persi)
        print("fino a", a + 1, len(L), flush=True)
    for k, lin in ((5, "it"), (6, "en")):
        V = letture(lin, sorted({x[k] for x in L.values() if x[k]})); print("letture", lin, len(V), flush=True)
        for x in L.values(): x[k + 3] = V.get(x[k], 0)
    os.makedirs("out", exist_ok=True); json.dump(list(L.values()), open("out/luoghi.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print("posti", len(L), "riquadri persi", persi)
    sys.exit(0 if len(L) > 5000 and len(persi) < 5 else 1)
