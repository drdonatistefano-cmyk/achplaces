#!/usr/bin/env python3
"""I luoghi più famosi d'Italia secondo fonti libere (1/1/2027, Stefano: «quali sono i cosiddetti luoghi assolutamente da vedere»).
Gira su GitHub (.github/workflows/notorieta.yml). Per ogni posto d'Italia con un punto su Wikidata prende in quante lingue ne parla Wikipedia e che
cos'è; per i titoli italiani e inglesi le letture degli ultimi 60 giorni. Nessun dato di Google. Scrive out/luoghi-N.json:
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
    """solo i codici dei posti con almeno MIN voci: domanda leggera; nomi, tipi e titoli li dà poi l'altra porta di Wikidata, 50 alla volta"""
    q = f"""SELECT ?i ?c ?n WHERE {{ SERVICE wikibase:box {{ ?i wdt:P625 ?c . bd:serviceParam wikibase:cornerSouthWest "Point({c} {a})"^^geo:wktLiteral . bd:serviceParam wikibase:cornerNorthEast "Point({d} {b})"^^geo:wktLiteral . }}
 ?i wikibase:sitelinks ?n . FILTER(?n>={MIN}) }}"""
    r = prendi("https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(q), volte=3)
    if r is None:
        if b - a < .05: persi.append([a, b, c, d]); return
        m, n = (a + b) / 2, (c + d) / 2
        for z in ((a, m, c, n), (a, m, n, d), (m, b, c, n), (m, b, n, d)): riquadro(*z, L, persi)
        return
    for x in r["results"]["bindings"]:
        p = x["c"]["value"]; i = x["i"]["value"].rsplit("/", 1)[1]
        if p.startswith("Point("): lo, la = map(float, p[6:-1].split()); L[i] = [i, "", round(la, 5), round(lo, 5), int(x["n"]["value"]), "", "", [], 0, 0]
    time.sleep(.6)
def completa(L):
    k = list(L)
    for z in range(0, len(k), 50):
        r = prendi("https://www.wikidata.org/w/api.php", urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(k[z:z + 50]), "props": "labels|claims|sitelinks", "languages": "it|en", "sitefilter": "itwiki|enwiki", "format": "json"}).encode())
        for i, e in ((r or {}).get("entities") or {}).items():
            if i not in L: continue
            v = lambda p: [c["mainsnak"]["datavalue"]["value"]["id"] for c in e.get("claims", {}).get(p, []) if c["mainsnak"].get("datavalue")]
            if not set(v("P17")) & {"Q38", "Q237"}: del L[i]; continue
            la = e.get("labels", {}); si = e.get("sitelinks", {}); x = L[i]; x[5] = si.get("itwiki", {}).get("title", ""); x[6] = si.get("enwiki", {}).get("title", ""); x[1] = la.get("it", la.get("en", {})).get("value", "") or x[5]; x[7] = v("P31")
        if z % 1000 == 0: print("nomi", z, "di", len(k), flush=True)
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
    pezzo, pezzi = int(sys.argv[1]), int(sys.argv[2])      # le fasce d'Italia si dividono fra più macchine
    for z, a in enumerate(y / 2 for y in range(70, 95)):
        if z % pezzi != pezzo: continue
        for c in range(6, 19): riquadro(a, a + .5, c, c + 1, L, persi)
        print("fascia", a, len(L), flush=True)
    completa(L)
    for k, lin in ((5, "it"), (6, "en")):
        V = letture(lin, sorted({x[k] for x in L.values() if x[k]})); print("letture", lin, len(V), flush=True)
        for x in L.values(): x[k + 3] = V.get(x[k], 0)
    os.makedirs("out", exist_ok=True); json.dump(list(L.values()), open(f"out/luoghi-{pezzo}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print("posti", len(L), "riquadri persi", persi)
    sys.exit(0 if len(persi) < 5 else 1)
