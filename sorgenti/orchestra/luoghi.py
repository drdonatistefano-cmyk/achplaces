"""Orchestra, luoghi nuovi per sottocategoria (Stefano 31/12/2026 17:07: «almeno nuovi 100 luoghi per ogni sottocategoria»). Gratis, gira nell'officina.
Per ogni sottocategoria: luoghi d'Italia con punto, comune e foto libera (Wikidata), poi le pagine UFFICIALI che ne parlano: il sito del luogo e i
collegamenti ufficiali della voce di Wikipedia (Comuni, Regioni, parchi, diocesi, ministero, portali del turismo). Wikipedia serve solo per trovarle: mai
come fonte. Nessuna scheda nasce da qui: i testi si leggono e si scrivono a mano.
uso: luoghi.py cerca OUT | luoghi.py leggi CANDIDATI OUT K M"""
import json, sys, re, time, urllib.request, urllib.parse, gzip, collections, html, concurrent.futures as cf, threading
UA = {"User-Agent": "achplaces-orchestra/1.0 (https://achplaces.com; guida turistica gratuita)"}
# sottocategoria -> nomi italiani delle classi di Wikidata
CL = {
 "arch|Preistoria": ["dolmen", "menhir", "sito preistorico", "incisione rupestre", "villaggio palafitticolo", "arte rupestre", "castelliere"],
 "arch|Nuragici": ["nuraghe", "tomba dei giganti", "pozzo sacro", "domus de janas", "villaggio nuragico"],
 "arch|Etruschi": ["necropoli etrusca", "tomba etrusca", "città etrusca", "necropoli"],
 "arch|Greci": ["teatro greco", "tempio greco", "colonia greca", "città antica"], "arch|Fenici": ["tophet", "colonia fenicia", "città fenicia"],
 "arch|Romani": ["villa romana", "teatro romano", "anfiteatro romano", "terme romane", "ponte romano", "acquedotto romano", "domus", "tempio romano", "città romana", "arco di trionfo", "arco trionfale", "mausoleo"],
 "arch|Tardoantichi": ["catacomba", "chiesa rupestre", "basilica paleocristiana"], "arch|Altro": ["sito archeologico", "parco archeologico", "area archeologica"],
 "mon|Fortezze": ["fortezza", "forte", "rocca", "cittadella", "bastione", "batteria"], "mon|Mura": ["mura cittadine", "porta cittadina", "cinta muraria"],
 "mon|Torri": ["torre", "torre costiera", "torre campanaria", "torre dell'orologio", "faro", "casa torre"], "mon|Castelli": ["castello", "castello in rovina"],
 "mon|Palazzi": ["palazzo", "palazzo comunale", "palazzo ducale"], "mon|Ville": ["villa", "villa veneta", "villa medicea"], "mon|Piazze": ["piazza"],
 "mon|Centri": ["centro storico"], "mon|Borghi": ["borgo", "borgo medievale"], "mon|Abbandonati": ["città fantasma", "borgo abbandonato", "villaggio abbandonato", "paese abbandonato"],
 "mon|Portici": ["portico", "loggia", "galleria commerciale"], "mon|Teatri": ["teatro", "teatro d'opera", "teatro all'italiana"], "mon|Ponti": ["ponte", "ponte in pietra", "ponte in muratura", "ponte ad arco", "acquedotto", "viadotto"],
 "mon|Fontane": ["fontana", "lavatoio", "ninfeo"], "mon|Monumenti": ["monumento", "statua", "obelisco", "colonna monumentale", "monumento equestre"], "mon|Memoriali": ["memoriale", "monumento ai caduti", "sacrario militare", "memoriale di guerra", "ossario", "cimitero di guerra", "cimitero militare"],
 "sacro|Pievi": ["pieve"], "sacro|Basiliche": ["basilica", "basilica minore"], "sacro|Duomi": ["cattedrale", "concattedrale", "duomo", "ex cattedrale"], "sacro|Abbazie": ["abbazia"],
 "sacro|Conventi": ["convento", "monastero", "certosa", "eremo", "chiostro"], "sacro|Santuari": ["santuario", "santuario cattolico"], "sacro|Oratori": ["oratorio"], "sacro|Battisteri": ["battistero"],
 "sacro|Sinagoghe": ["sinagoga", "cimitero ebraico", "ghetto ebraico"], "sacro|Monti sacri": ["sacro monte", "via crucis", "calvario"], "sacro|Cimiteri": ["cimitero", "cimitero monumentale", "cripta"], "sacro|Complessi": ["complesso monumentale", "complesso religioso"],
 "musei|Pittura": ["pinacoteca", "galleria d'arte", "museo d'arte"], "musei|Moderna": ["museo di arte contemporanea", "museo d'arte moderna", "museo d'arte contemporanea", "parco di sculture"], "musei|Ceramica": ["museo della ceramica"],
 "musei|Archeologici": ["museo archeologico"], "musei|Scienza": ["museo scientifico", "museo di storia naturale", "osservatorio astronomico", "planetario", "museo universitario", "acquario"], "musei|Storia": ["museo storico", "museo civico", "museo locale"],
 "musei|Dimore": ["casa museo", "casa natale"], "musei|Diocesani": ["museo diocesano", "museo religioso", "museo d'arte sacra", "museo della cattedrale"], "musei|Etnografici": ["museo etnografico", "ecomuseo", "museo a cielo aperto", "museo agricolo"],
 "musei|Tecnica": ["museo tecnico", "museo industriale", "museo ferroviario", "museo dei trasporti", "museo della tecnica", "miniera", "museo minerario"], "musei|Militari": ["museo militare", "museo della guerra"], "musei|Tematici": ["museo specializzato", "museo aziendale", "museo della stampa", "museo della musica", "museo del giocattolo"],
 "nat|Parchi": ["parco naturale", "parco nazionale", "parco regionale", "parco naturale regionale"], "nat|Riserve": ["riserva naturale", "riserva naturale regionale", "riserva naturale statale", "oasi", "zona umida", "area protetta", "area marina protetta"],
 "nat|Giardini": ["giardino", "parco cittadino", "giardino storico", "giardino all'italiana"], "nat|Orti": ["orto botanico", "giardino botanico", "arboreto", "giardino botanico alpino"], "nat|Laghi": ["lago", "lago alpino", "lago vulcanico", "lago artificiale", "laguna", "stagno", "lago glaciale"],
 "nat|Fiumi": ["fiume", "sorgente", "gola", "forra", "canyon", "canale navigabile"], "nat|Cascate": ["cascata"], "nat|Spiagge": ["spiaggia", "baia", "cala", "isola", "scoglio", "faraglione"], "nat|Montagna": ["montagna", "monte", "valico", "altopiano", "ghiacciaio", "rifugio alpino", "massiccio montuoso"],
 "nat|Vulcani": ["vulcano", "cratere vulcanico", "solfatara", "caldera", "vulcano spento", "stratovulcano", "vulcano di fango"], "nat|Grotte": ["grotta", "grotta marina", "grotta carsica", "sistema di grotte", "inghiottitoio", "dolina"],
 "nat|Geositi": ["geosito", "formazione geologica", "arco naturale", "monumento naturale", "calanco", "masso erratico", "piramide di terra", "sito fossilifero"], "nat|Sentieri": ["sentiero", "sentiero escursionistico", "pista ciclabile", "cammino", "sentiero di lunga percorrenza", "via ferrata"],
 "nat|Panorami": ["belvedere", "punto panoramico", "promontorio", "capo", "valle", "torre panoramica"],
 "trad|Mercati": ["mercato coperto", "mercato", "mercato storico"], "trad|Terme": ["terme", "stazione termale", "sorgente termale", "stabilimento termale"], "trad|Sapori": ["cantina", "azienda vinicola", "caffè storico", "museo gastronomico", "museo del vino", "enoteca", "distilleria", "caffè"],
 "trad|Botteghe": ["museo dell'artigianato", "museo tessile", "fornace", "cartiera", "vetreria", "bottega", "negozio storico"], "trad|Motori": ["museo dell'automobile", "museo della motocicletta", "circuito", "autodromo", "museo aeronautico"],
 "trad|Curiosità": ["mulino", "mulino ad acqua", "mulino a vento", "ghiacciaia", "archeologia industriale", "albero monumentale", "meridiana", "murale", "neviera", "labirinto", "villaggio operaio", "tonnara", "salina"]}
def http(u, dati=None, t=60, h=None):
    r = urllib.request.Request(u, data=dati, headers={**UA, **(h or {})})
    with urllib.request.urlopen(r, timeout=t) as f:
        b = f.read(3_000_000)
        return b, f.headers.get("Content-Type") or "", f.geturl()
def sparql(q):
    for k in range(5):
        try:
            b, _, _ = http("https://query.wikidata.org/sparql", urllib.parse.urlencode({"query": q}).encode(), 90, {"Accept": "application/sparql-results+json"})
            return json.loads(b)["results"]["bindings"]
        except Exception as e:
            print("   riprovo", str(e)[:80], flush=True); time.sleep(8 * (k + 1))
    return None
def cerca(out):
    N = {}; falliti = []
    for cat, nomi in CL.items():
        prima = len(N); quante = 0
        for n in nomi:
            cl = sparql('SELECT DISTINCT ?c WHERE { ?c rdfs:label "%s"@it . ?c wdt:P279 [] . FILTER NOT EXISTS{?c wdt:P31 wd:Q4167410} } LIMIT 6' % n)
            if cl is None: falliti.append((cat, n)); continue
            if not cl: continue
            v = " ".join("wd:" + x["c"]["value"].rsplit("/", 1)[1] for x in cl)
            r = sparql("""SELECT ?l ?lLabel (SAMPLE(?q) AS ?p) (SAMPLE(?i) AS ?img) (SAMPLE(?k) AS ?cat) (SAMPLE(?s) AS ?sito) (SAMPLE(?w) AS ?wp) (SAMPLE(?ci) AS ?istat) (SAMPLE(?cn) AS ?com) (SAMPLE(?sl) AS ?n) (SAMPLE(?ch) AS ?chiuso) WHERE {
 VALUES ?c {%s} ?l wdt:P31 ?c ; wdt:P17 wd:Q38 ; wdt:P625 ?q ; wikibase:sitelinks ?sl .
 OPTIONAL{?l wdt:P18 ?i} OPTIONAL{?l wdt:P373 ?k} FILTER(BOUND(?i)||BOUND(?k))
 OPTIONAL{?l wdt:P856 ?s} OPTIONAL{?w schema:about ?l ; schema:isPartOf <https://it.wikipedia.org/>} OPTIONAL{?l wdt:P131 ?co . ?co wdt:P635 ?ci . ?co rdfs:label ?cn . FILTER(LANG(?cn)="it")}
 OPTIONAL{?l wdt:P576|wdt:P3999 ?ch} SERVICE wikibase:label{bd:serviceParam wikibase:language "it,en"} } GROUP BY ?l ?lLabel LIMIT 6000""" % v)
            if r is None: falliti.append((cat, n)); continue
            for x in r:
                g = lambda c: x.get(c, {}).get("value", ""); k = g("l").rsplit("/", 1)[1]; m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", g("p"))
                if not m or re.fullmatch(r"Q\d+", g("lLabel")): continue
                e = N.setdefault(k, {"n": g("lLabel"), "q": [round(float(m[2]), 6), round(float(m[1]), 6)], "img": g("img"), "cat": g("cat"), "sito": g("sito"), "wp": g("wp"), "istat": g("istat"), "com": g("com"), "sl": int(g("n") or 0), "chiuso": g("chiuso")[:10], "t": [], "k": []})
                if cat not in e["k"]: e["k"].append(cat)
                e["t"].append(n); quante += 1
            time.sleep(1)
        print(f"{cat:24} {quante:6} trovati, {len(N)-prima:6} nuovi", flush=True)
    json.dump(N, gzip.open(out + "/candidati.json.gz", "wt"), ensure_ascii=False); print(len(N), "luoghi; classi non lette:", falliti)
NO = re.compile(r"wikipedia|wikidata|wikimedia|tripadvisor|google|booking|airbnb|facebook|instagram|youtube|twitter|x\.com|blog|wordpress|hotel|camping|repubblica|corriere|ilgiornale|lastampa|quotidian|gazzett|archive\.(org|is)|pinterest|amazon|treccani|sapere\.it|geonames|viaf|worldcat|lombardiabeniculturali|catalogo\.beniculturali|cultura\.gov\.it|parcoaveto|parcoantola|myspezia|franciacorta\.wine|getyourguide|viator|\.pdf($|\?)|doi\.org|jstor|books\.", re.I)
UFF = re.compile(r"//(www\.)?(comune\.|comuni|citta|cittametropolitana|provincia\.|regione\.|unione|cm-|comunitamontana|parco|parchi|parks|riserv|visit|turismo|tourism|italia\.it|discover|diocesi|arcidiocesi|chieseitaliane|fondoambiente|unesco|sacrimonti|muse[oi]|fondazione|ente|wwf|lipu|cai\.|ecomuse|abbazia|santuario|basilica|castello|villa|teatro|terme|grott)|\.(gov|edu)\.it|beniculturali\.it|isprambiente|difesa\.it|turismo|cultura|musei|parchi|chiesacattolica|beweb|castelli|trentino|suedtirol|sardegna|sicilia|piemonte|toscana|umbria|marche|emiliaromagna|lazio|puglia|abruzzo|molise|campania|calabria|basilicata|liguria|lombardia|veneto|friuli|fvg|valledaosta|vda", re.I)
def testo(b, ct):
    m = re.search(r"charset=[\"']?([\w-]+)", ct + " " + b[:3000].decode("latin1"), re.I)
    try: h = b.decode(m[1] if m else "utf-8", "replace")
    except LookupError: h = b.decode("utf-8", "replace")
    t = re.search(r"<title[^>]*>(.*?)</title>", h, re.S | re.I); t = html.unescape(re.sub(r"\s+", " ", t[1])).strip() if t else ""
    h = re.sub(r"(?is)<(script|style|nav|header|footer|form|noscript|svg|aside|select)\b.*?</\1>", " ", h)
    h = re.sub(r"(?i)</?(p|div|br|li|h\d|tr|section|article)[^>]*>", "\n", h); x = html.unescape(re.sub(r"<[^>]+>", " ", h))
    r = [re.sub(r"\s+", " ", l).strip() for l in x.split("\n")]
    return t[:160], "\n".join(l for l in r if len(l) > 60)[:9000]
def leggi(cand, out, K, M):
    N = json.load(gzip.open(cand, "rt")); ids = sorted(N)[K::M]; L = collections.defaultdict(list); T = {}
    for k in ids:
        s = N[k].get("sito") or ""
        if s and not NO.search(s): L[k].append(s.replace("http://", "https://"))
        if N[k].get("wp"): T[urllib.parse.unquote(N[k]["wp"].rsplit("/wiki/", 1)[1]).replace("_", " ")] = k
    ti = list(T)
    for i in range(0, len(ti), 40):
        p = {"action": "query", "prop": "extlinks", "ellimit": "500", "elexpandurl": "1", "titles": "|".join(ti[i:i+40]), "format": "json", "formatversion": "2", "redirects": "1", "maxlag": "5"}; via = {}
        for giro in range(12):
            try: d = json.loads(http("https://it.wikipedia.org/w/api.php", urllib.parse.urlencode({**p, **via}).encode(), 40)[0])
            except Exception: time.sleep(5); continue
            if "error" in d: time.sleep(6); continue
            red = {x["to"]: x["from"] for x in d.get("query", {}).get("redirects", [])}
            for a in d.get("query", {}).get("pages", []):
                k = T.get(a["title"]) or T.get(red.get(a["title"], ""))
                for e in a.get("extlinks", []) if k else []:
                    u = e.get("url", "")
                    if u.startswith("//"): u = "https:" + u
                    if UFF.search(u) and not NO.search(u) and len(L[k]) < 6 and len(urllib.parse.urlparse(u).path) > 1: L[k].append(u.replace("http://", "https://"))
            if "continue" not in d: break
            via = d["continue"]
        time.sleep(.3)
        if i % 2000 == 0: print("voci", i, "di", len(ti), "con collegamenti", len(L), flush=True)
    # al massimo una domanda per volta a ogni sito, tre siti fermi e si lascia perdere quel sito
    lock = collections.defaultdict(threading.Lock); male = collections.Counter(); R = {}; UU = collections.defaultdict(list); fine = time.time() + 75 * 60
    for k, us in L.items():
        for u in dict.fromkeys(us): UU[u].append(k)
    print(len(L), "luoghi,", len(UU), "pagine da leggere", flush=True)
    def una(u):
        h = urllib.parse.urlparse(u).netloc
        with lock[h]:
            if male[h] > 5 or time.time() > fine: return
            try:
                b, ct, f = http(u, None, 15)
                if "html" in ct.lower():
                    t, x = testo(b, ct)
                    if len(x) > 300: R[u] = [f, t, x]
                male[h] = 0
            except Exception: male[h] += 1
            time.sleep(.6)
    # siti mescolati: così i fili non aspettano tutti lo stesso
    per = collections.defaultdict(list)
    for u in UU: per[urllib.parse.urlparse(u).netloc].append(u)
    giri = []; j = 0
    while any(j < len(v) for v in per.values()): giri += [v[j] for v in per.values() if j < len(v)]; j += 1
    with cf.ThreadPoolExecutor(48) as P:
        for i, _ in enumerate(P.map(una, giri)):
            if i % 2000 == 0: print("lette", i, "buone", len(R), flush=True)
    o = {k: [R[u] for u in dict.fromkeys(us) if u in R] for k, us in L.items()}; o = {k: v for k, v in o.items() if v}
    json.dump(o, gzip.open(f"{out}/testi-{K}.json.gz", "wt"), ensure_ascii=False); print(len(o), "luoghi con testo ufficiale")
if __name__ == "__main__":
    if sys.argv[1] == "cerca": cerca(sys.argv[2])
    else: leggi(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
