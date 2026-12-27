#!/usr/bin/env python3
"""Abbina gli orari di fonti aperte (orari_cerca.py) alle schede di Places e ai locali di Dinners (25/12/2026).
Regole: 1) l'orario letto a mano sulla fonte ufficiale (orari.json) vince sempre; 2) si abbina solo con il punto vicino E il
nome uguale nelle parole che contano; 3) un orario che non si capisce per intero si scarta; 4) se Ministero e
OpenStreetMap non sono d'accordo su un giorno, quel giorno conta come chiuso (meglio saltare che trovare chiuso).
uso: python3 sorgenti/viaggio/orari_abbina.py CARTELLA (ministero.json.gz, osm.json.gz)   prova: ... --prova"""
import collections, csv, datetime, glob, gzip, json, math, os, re, sys, unicodedata
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.dirname(os.path.dirname(QUI))
GG = ["su", "mo", "tu", "we", "th", "fr", "sa"]; MESI = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
ITA = {"domenica": 0, "lunedi": 1, "martedi": 2, "mercoledi": 3, "giovedi": 4, "venerdi": 5, "sabato": 6}
VUOTE = set("""di del della dello delle dei degli da e ed il lo la le i gli in con per a al alla san santo santa santi l d s ss the of and museo musei civico
civica chiesa basilica palazzo castello parco giardino giardini ristorante trattoria osteria pizzeria locanda antica nuova nuovo villa casa teatro centro
storico area archeologica archeologico nazionale galleria santuario complesso ex rocca torre cattedrale duomo piazza abbazia monumentale""".split())


def piano(s): return "".join(c for c in unicodedata.normalize("NFKD", s.lower().replace("’", "'")) if not unicodedata.combining(c))
def parole(s): return [w for w in re.findall(r"[a-z0-9]+", piano(s)) if len(w) > 1]


def simile(a, b, luogo="", sacro=False):
    """0-1: quanto due nomi dicono la stessa cosa. Contano le parole proprie; quelle comuni solo se non c'è altro."""
    a, b = piano(a), piano(b); A, B = set(parole(a)), set(parole(b)); L = set(parole(luogo)) | {"italia", "borghi", "scavi", "statale", "comunale", "regionale", "diocesano", "arte", "arti"}
    # una biblioteca non è un duomo, il museo di una chiesa non è la chiesa: gli orari sono altri
    for t in ("bibliotec", "archivi", "borghi", "cistern", "scavi", "tesoro") + (("museo", "musei") if sacro else ()):
        if t in b and t not in a: return 0
    for t in ("campanile", "torre", "cripta", "battistero"):
        if t in A and t not in B: return 0
    pa, pb = A - VUOTE - L, B - VUOTE - L
    if not pa or not pb: return 1.0 if A == B and A else (.6 if A and B and (A <= B or B <= A) and len(A & B) > 1 else 0)
    c = pa & pb
    return len(c) / min(len(pa), len(pb)) * (.6 + .4 * len(c) / max(len(pa), len(pb))) if c else 0


def metri(a, b): return math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 111320 * math.cos(math.radians(a[0])))


def fasce(t):
    r = []
    for p in t.split(","):
        m = re.fullmatch(r"\s*(\d{1,2})[:.](\d{2})\s*[-–]\s*(\d{1,2})[:.](\d{2})\+?\s*", p)
        if not m: return None
        a, b = int(m[1]) * 60 + int(m[2]), int(m[3]) * 60 + int(m[4])
        if b <= a: b += 1440
        if b - a < 20 or a >= 1440: return None
        r.append([a, b])
    return sorted(r)


def leggi_osm(t):
    """opening_hours → [[dal MMGG, al MMGG, settimana]] oppure None se c'è qualcosa che non capiamo."""
    t = re.sub(r'"[^"]*"', "", t.lower()).strip().rstrip(";")
    if t in ("24/7",): return [[101, 1231, [[[0, 1440]]] * 7]]
    S = {}
    for reg in re.split(r"\s*;\s*|\s*\|\|\s*", t):
        if not reg or reg.startswith(("ph", "sh", "easter")) and re.search(r"off|closed|\d", reg): continue
        mesi = [(101, 1231)]
        m = re.match(r"((?:(?:%s)(?:\s+\d{1,2}(?![:\d]))?(?:\s*-\s*(?:(?:%s)(?:\s+\d{1,2}(?![:\d]))?|\d{1,2}(?![:\d])))?,?\s*)+):?\s*" % ("|".join(MESI), "|".join(MESI)), reg)
        if m:
            mesi = []; reg = reg[m.end():]
            for p in m[1].split(","):
                p = p.strip()
                if not p: continue
                k = re.fullmatch(r"([a-z]{3})(?:\s+(\d+))?(?:\s*-\s*(?:([a-z]{3})(?:\s+(\d+))?|(\d+)))?", p)
                if not k: return None
                a = MESI.index(k[1]) + 1; b = MESI.index(k[3]) + 1 if k[3] else a
                mesi.append((a * 100 + int(k[2] or 1), b * 100 + int(k[4] or k[5] or (k[2] if not k[3] and k[2] else 31))))
        giorni = list(range(7)); feste = False
        m = re.match(r"((?:(?:su|mo|tu|we|th|fr|sa|ph)(?:\s*-\s*(?:su|mo|tu|we|th|fr|sa))?\s*,?\s*)+)(?=\s|\d|off|closed|$|:)", reg)
        if m:
            giorni = []; reg = reg[m.end():].lstrip(": ")
            for p in re.findall(r"(su|mo|tu|we|th|fr|sa|ph)(?:\s*-\s*(su|mo|tu|we|th|fr|sa))?", m[1]):
                if p[0] == "ph": feste = True; continue
                a = GG.index(p[0]); b = GG.index(p[1]) if p[1] else a
                while True:
                    giorni.append(a)
                    if a == b: break
                    a = (a + 1) % 7
            if not giorni: continue
        reg = reg.strip()
        if reg in ("off", "closed"): f = []
        elif reg in ("open", ""): return None
        else:
            f = fasce(reg)
            if f is None: return None
        for x in mesi:
            w = S.setdefault(x, [None] * 7)
            for g in giorni: w[g] = f
    if not S: return None
    tutto = S.get((101, 1231)); out = []
    for (a, b), w in S.items():
        # i giorni che la regola non nomina sono chiusi; una stagione senza un giorno prende la regola di tutto l'anno
        w = [x if x is not None else (tutto[i] if tutto and tutto is not S[(a, b)] and tutto[i] is not None else []) for i, x in enumerate(w)]
        out.append([a, b, w])
    # vale la prima che contiene il giorno: prima le più corte (27/12/2026: «1 gennaio chiuso» del Colosseo perdeva contro l'inverno)
    lunga = lambda x: ((x[1] // 100 * 31 + x[1] % 100) - (x[0] // 100 * 31 + x[0] % 100)) % 372
    out.sort(key=lunga)
    return out if any(x for _, _, w in out for x in w) else None


def leggi_ministero(m):
    """«Martedì (09:00,13:00)|Giovedì (10:00-13:00,15:00-19:00)» + giorni di chiusura → settimana (None = non si sa)"""
    w = [None] * 7
    for p in (m.get("k") or "").split("|"):
        g = ITA.get(piano(p).strip())
        if g is not None: w[g] = []
    for p in (m.get("a") or "").split("|"):
        k = re.match(r"\s*(\S+)\s*\((.*)\)\s*$", p); g = ITA.get(piano(k[1])) if k else None
        if g is None: continue
        t = k[2].strip(); z = re.fullmatch(r"(\d{1,2}[:.]\d{2})\s*,\s*(\d{1,2}[:.]\d{2})", t)
        f = fasce(z[1] + "-" + z[2] if z else t)
        w[g] = f if f else None
    return w if any(w) else None        # tutto chiuso o solo su prenotazione: non lo sappiamo


def griglia(L, q, passo=.01):
    G = collections.defaultdict(list)
    for x in L: G[(round(q(x)[0] / passo), round(q(x)[1] / passo))].append(x)
    return lambda p: (x for i in (-1, 0, 1) for j in (-1, 0, 1) for x in G.get((round(p[0] / passo) + i, round(p[1] / passo) + j), []))


def pulisci(R):
    """Fasce impossibili per un errore di battitura nella fonte (27/12/2026: «fino alle 37:00» a Velletri, dalle 1 di notte a Roviano):
    quel giorno diventa «non indicato»; se non resta nessun giorno aperto l'orario non si mostra."""
    male = lambda g: bool(g) and any(b > 1680 or b <= a or 0 < a < 300 for a, b in g)
    fuori = {}
    for k, r in list(R.items()):
        S = [r["w"]] if "w" in r else [s[2] for s in r["s"]]
        n = 0
        for w in S:
            for i in range(7):
                if male(w[i]): w[i] = None; n += 1
        if n:
            fuori[k] = n
            if not any(g for w in S for g in w): del R[k]
    return fuori


def main():
    cart = sys.argv[1]; leggi = lambda f: json.load(gzip.open(os.path.join(cart, f), "rt", encoding="utf-8"))
    # il punto dei luoghi del Ministero sta nel suo elenco già in archivio (la stessa domanda al sito dà errore)
    P = {r["Identifier"].split(".")[-1]: r for r in csv.DictReader(open(os.path.join(RADICE, "sorgenti", "data", "archivio", "raw-mic-luoghi.csv"), encoding="utf-8")) if r["Latitudine"]}
    MIN = [dict(m, w=leggi_ministero(m), n=P[k]["Nome_Istituzionale"], q=[float(P[k]["Latitudine"]), float(P[k]["Longitudine"])]) for k, m in leggi("ministero.json.gz").items() if k in P]; letti = sum(1 for m in MIN if m["w"]); MIN = [m for m in MIN if m["w"]]
    O = leggi("osm.json.gz"); OSM = []
    for x in O:
        s = leggi_osm(x[3])
        if s: OSM.append(dict(n=x[0], q=x[1:3], s=s, g=x[4], d=x[5]))
    print(f"Ministero: {letti} luoghi con orario; OpenStreetMap: {len(OSM)} orari capiti su {len(O)}")
    vm = griglia(MIN, lambda m: m["q"]); vo = {g: griglia([o for o in OSM if o["g"] == g], lambda o: o["q"]) for g in ("cultura", "tavola")}
    A = json.load(open(os.path.join(QUI, "orari.json"), encoding="utf-8"))["orari"]; R = {}; c = collections.Counter(); prova = []
    for f in sorted(glob.glob(os.path.join(RADICE, "viaggio", "d", "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        for x in d["l"]:
            # una piazza o una via sono sempre aperte: l'orario trovato lì vicino è di un altro luogo
            if not x[5] or re.match(r"(piazz|via |viale |corso |contrada|quartiere|borgo |centro storico|portic|lungomare)", piano(x[1])): continue
            q = x[3:5]; k = x[0]; ms = max(((simile(x[1], m["n"], x[2], x[6] == 2) - metri(q, m["q"]) / 4000, m) for m in vm(q) if metri(q, m["q"]) < 500), key=lambda z: z[0], default=(0, 0))
            os_ = max(((simile(x[1], o["n"], x[2], x[6] == 2) - metri(q, o["q"]) / 2500, o) for o in vo["cultura"](q) if metri(q, o["q"]) < 300), key=lambda z: z[0], default=(0, 0))
            m = ms[1] if ms[0] >= .66 else None; o = os_[1] if os_[0] >= .66 else None
            if not m and not o: continue
            if o: s = [[a, b, [list(g) for g in w]] for a, b, w in o["s"]]
            else: s = [[101, 1231, m["w"]]]
            if m and o:
                for _, _, w in s:
                    for g in range(7):
                        if m["w"][g] == []: w[g] = []
            if not any(g for _, _, w in s for g in w): c["discordi, scartati"] += 1; continue
            c["luoghi: " + ("due fonti" if m and o else "OpenStreetMap" if o else "Ministero")] += 1; r = {"s": s} if len(s) > 1 or s[0][:2] != [101, 1231] else {"w": s[0][2]}
            r["t"] = "mo" if m and o else "o" if o else "m"      # fonte: m Ministero, o OpenStreetMap
            if k in A: prova.append((k, A[k].get("w") or A[k]["s"][0][2], (m or {}).get("w"), (o or {}).get("s"), x[1], (m or o)["n"]))
            else: R[k] = r
        for x in d["r"]:
            q = x[2:4]; k = f"r:{x[0]}@{x[1]}"; b = max(((simile(x[0], o["n"], x[1]) - metri(q, o["q"]) / 1500, o) for o in vo["tavola"](q) if metri(q, o["q"]) < 200), key=lambda z: z[0], default=(0, 0))
            if b[0] < .6 or k in A: continue
            s = b[1]["s"]; c["locali: OpenStreetMap"] += 1; R[k] = dict({"s": s} if len(s) > 1 or s[0][:2] != [101, 1231] else {"w": s[0][2]}, t="o")
    print(dict(c))
    ok = tot = 0      # confronto con gli orari ufficiali letti a mano: i giorni di chiusura coincidono?
    for k, w, m, s, n1, n2 in prova:
        for nome, v in (("Min", m), ("OSM", s and s[-1][2])):
            if v: diff = [GG[g] for g in range(7) if v[g] is not None and w[g] is not None and bool(v[g]) != bool(w[g])]; tot += 7; ok += 7 - len(diff); print("  ", nome, n1, "=", n2, "giorni diversi:", diff or "nessuno")
    if tot: print(f"giorni giusti rispetto all'ufficiale: {ok} su {tot}")
    print("giorni con orari impossibili tolti:", pulisci(R))
    json.dump({"_nota": "Generato da orari_abbina.py: dati aperti del Ministero della Cultura (dati.beniculturali.it) e © OpenStreetMap (ODbL). Mai a mano, mai Google.", "orari": R}, open(os.path.join(QUI, "orari-aperti.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))


def fidato(e, impronte, oggi):
    """Un orario letto da noi (orari.json) si mostra ancora? (27/12/2026, Stefano: «Se non costa tenere aggiornato procedi»)
    No se la Sentinella ha visto cambiare i paragrafi su orari, prezzi e chiusure dopo la lettura, se la pagina non c'è più,
    se è passato un anno, o sei mesi quando la pagina nessuno la può controllare. Allora vale l'orario di Ministero o
    OpenStreetMap, se c'è; se no la scheda torna al solo collegamento. impronte = {url: voce della Sentinella}."""
    giorni = (datetime.date.fromisoformat(oggi) - datetime.date.fromisoformat(e["l"])).days
    v = impronte.get(e.get("f") or "")
    if giorni > 365 or v and (v.get("o", "") > e["l"] or v.get("c") in (404, 410)): return False
    return giorni <= 182 or bool(v and v.get("v", "") >= (datetime.date.fromisoformat(oggi) - datetime.timedelta(45)).isoformat())


def prova():
    P = lambda t: leggi_osm(t); z = [[540, 720]]
    casi = [("lun-ven con pausa", P("Mo-Fr 09:00-12:00,15:00-18:00; Sa 10:00-13:00")[0][2][0:3] == [[], [[540, 720], [900, 1080]], [[540, 720], [900, 1080]]]), ("chiusura esplicita", P("09:00-12:00; Mo off")[0][2][1] == [] and P("09:00-12:00; Mo off")[0][2][2] == z),
            ("stagioni", sorted(x[:2] for x in P("Apr-Oct 09:00-12:00; Nov-Mar Sa,Su 10:00-12:00")) == [[401, 1031], [1101, 331]]), ("un giorno solo vince sulla stagione", [x[:2] for x in P("Oct 25-Feb 28 08:30-16:30; Jan 1 off; Mar 1-Oct 24 08:30-19:00")][0] == [101, 101]), ("festivi ignorati", P("Mo-Su 09:00-12:00; PH off")[0][2] == [z] * 7), ("alba e tramonto scartati", P("sunrise-sunset") is None),
            ("prima domenica scartata", P("Su[1] 09:00-12:00") is None), ("oltre mezzanotte", P("Fr 19:00-01:00")[0][2][5] == [[1140, 1500]]), ("giorni a cavallo", P("Sa-Mo 09:00-12:00")[0][2][0] == z and P("Sa-Mo 09:00-12:00")[0][2][3] == []),
            ("ministero", leggi_ministero({"a": "Martedì (09:00,12:00)|Giovedì (09:00-12:00,14:30-17:00)|Venerdì (su prenotazione)", "k": "Lunedì"}) == [None, [], z, None, [[540, 720], [870, 1020]], None, None]), ("sempre chiuso = non si sa", leggi_ministero({"k": "Lunedì|Martedì"}) is None),
            ("nomi", simile("Castello Estense", "Castello Estense di Ferrara") > .7 > .3 > simile("Museo Civico Medievale", "Museo Civico Archeologico")), ("nomi di santi", simile("Chiesa di San Francesco", "Chiesa di San Domenico") == 0)]
    e = {"f": "u", "l": "2026-12-27"}; f = lambda v, g: fidato(e, {"u": v} if v else {}, g)
    casi += [("fresco si mostra", f(None, "2027-02-01")), ("pagina cambiata sugli orari: via", not f({"v": "2027-01-06", "o": "2027-01-06", "c": 200}, "2027-01-07")), ("cambiata prima della lettura: resta", f({"v": "2027-01-06", "o": "2026-12-23"}, "2027-01-07")),
             ("cambiato altro testo: resta", f({"v": "2027-01-06", "d": "2027-01-06"}, "2027-01-07")), ("pagina sparita: via", not f({"v": "2026-12-30", "c": 404}, "2027-01-07")), ("sei mesi senza controllo: via", not f(None, "2027-07-15")), ("controllata: resta fino a un anno", f({"v": "2027-07-10"}, "2027-07-15") and not f({"v": "2028-01-05"}, "2028-01-10"))]
    R = {"a": {"w": [[[1080, 2220]]] + [[[540, 780]]] * 6}, "b": {"s": [[101, 1231, [[[60, 1110]]] + [[]] * 6]]}, "c": {"w": [[[1140, 1620]]] * 7}, "d": {"w": [[[0, 1440]]] * 7}}; pulisci(R)
    casi += [("fino alle 37:00: quel giorno non si sa", R["a"]["w"][0] is None and R["a"]["w"][1] == [[540, 780]]), ("solo orari impossibili: via", "b" not in R), ("fino alle 3 di notte e sempre aperto restano", R["c"]["w"][0] == [[1140, 1620]] and R["d"]["w"][3] == [[0, 1440]])]
    for n, k in casi: print(("ok   " if k else "MALE ") + n)
    sys.exit(not all(k for _, k in casi))


if __name__ == "__main__": prova() if "--prova" in sys.argv else main()
