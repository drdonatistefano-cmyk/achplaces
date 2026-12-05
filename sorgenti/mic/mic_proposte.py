#!/usr/bin/env python3
"""Proposte dai dati del Ministero della Cultura per una provincia (29/11/2026, Stefano 09:01 «Ok» alla prova con la banca
dati DBUnico su una provincia, «solo proposte»; 15:53 «Parti e fa tutte e tre»).

Legge mic-<provincia>.json (scritto da mic_leggi.py nel flusso «Dati del Ministero», ramo «foto») e lo confronta con le
schede di Places della stessa provincia (sorgenti/data/spec-*.txt e, per Bologna città, places-bologna.js).
NON cambia niente: scrive un elenco di proposte da guardare con Stefano.
  A. luoghi del Ministero che sono già una scheda (stesso codice mic=, oppure stesso nome nello stesso comune o nei comuni
     vicini): codice da aggiungere, sito, orari, giorno di chiusura, ingresso libero o a pagamento secondo il Ministero;
  B. luoghi del Ministero che non sono in Places: candidati a una scheda nuova (o a uno «scarto» con motivo).

Uso: python3 sorgenti/mic/mic_proposte.py FILE_MIC.json SIGLA [uscita.md]
     (FILE_MIC.json: git show origin/foto:mic-bologna.json > /tmp/mic-bo.json)
"""
import glob, json, math, os, re, sys, unicodedata

QUI = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.dirname(os.path.dirname(QUI))
D = os.path.join(CASA, "sorgenti", "data")

GENERICHE = set("museo musei civico civica civici comunale comunali nazionale statale archivio biblioteca raccolta collezione "
                "pinacoteca galleria casa palazzo villa chiesa area archeologica archeologico parco della delle dello degli dei "
                "del di da e la il lo le i gli in con per a al alla sul sulla sede storico storica arte sacra d l c g s teatro "
                "santa santo san sant santi maria basilica santuario cappella oratorio rocca castello torre centro visite beata "
                "vergine fondazione istituzione moderna contemporanea memoria documentazione ex the and of ed".split())


def n(s):
    s = unicodedata.normalize("NFD", (s or "").lower().replace("’", "'"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


VUOTE = set("della delle dello degli dei del di da e la il lo le i gli in con per a al alla sul sulla d l ed".split())


def parole(s):
    return {w for w in n(s).split() if w not in GENERICHE and len(w) > 2}


def slugify(s):  # come build.py
    s = s.lower().replace("'", "-").replace("à", "a").replace("è", "e").replace("é", "e").replace("ì", "i").replace("ò", "o").replace("ù", "u")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def cerca(o, fine):
    """Tutti i valori (testi) delle chiavi che finiscono con «fine», a qualunque livello."""
    out = []
    if isinstance(o, dict):
        for k, v in o.items():
            if k.endswith(fine):
                out += [x for x in (v if isinstance(v, list) else [v]) if isinstance(x, str)]
            out += cerca(v, fine)
    elif isinstance(o, list):
        for x in o:
            out += cerca(x, fine)
    return out


def leggi_mic(f):
    out = []
    for cod, v in json.load(open(f, encoding="utf-8")).items():
        acc = v.get(next((k for k in v if k.endswith("hasAccessCondition")), ""), [])
        orari = chiuso = ingresso = ""
        for a in (acc if isinstance(acc, list) else []):
            et = " ".join(cerca(a, "rdf-schema#label"))
            ds = " ".join(cerca(a, "description"))
            if et.startswith("Orari di apertura di"):
                orari = ds
            elif et.startswith("Chiusura di"):
                chiuso = ds
            elif "Booking" in json.dumps(a) or et in ("Ingresso libero", "Ingresso a pagamento", "Su prenotazione"):
                ingresso = et
        sito = next((u for u in cerca(v.get(next((k for k in v if k.endswith("hasOnlineContactPoint")), ""), []), "URL")
                     if u.startswith("http")), "")
        citta = [c.rsplit("/", 1)[-1].replace("_", " ") for c in cerca(v, "hasCity")]
        lat = cerca(v, "wgs84_pos#lat"); lng = cerca(v, "wgs84_pos#long")
        out.append(dict(cod=cod, nome=(cerca({"x": v.get(next((k for k in v if k.endswith("institutionalCISName")), ""), [])}, "x") or [""])[0]
                        or (v.get("http://www.w3.org/2000/01/rdf-schema#label") or [""])[0],
                        tipo=" ".join(v.get(next((k for k in v if k.endswith("/type") and "rdf-syntax" not in k), ""), []) or []),
                        citta=citta[0] if citta else "", indirizzo=(cerca(v, "fullAddress") or [""])[0],
                        lat=float(lat[0]) if lat else None, lng=float(lng[0]) if lng else None,
                        sito=sito, orari=orari, chiuso=chiuso, ingresso=ingresso))
    return out


def schede(sigla):
    """Schede di Places della provincia: [{id, nome, comune, mic, off, orari, scarto}] e i codici scartati."""
    out, scartati = [], {}
    for f in sorted(glob.glob(os.path.join(D, "spec-*.txt"))):
        com = prov = None
        for riga in open(f, encoding="utf-8"):
            if riga.startswith("@ "):
                c = [x.strip() for x in riga[2:].split("|")]
                com, prov = c[0], c[2]
            elif prov == sigla and riga.startswith("scarto:"):
                m = re.match(r"scarto:\s*(DBUnico\.\d+)\s*(.*)", riga)
                if m:
                    scartati[m.group(1)] = (com, m.group(2).strip())
            elif prov == sigla and riga.startswith("- "):
                c = [x.strip() for x in riga[2:].split("|")]   # come build.py
                ex = c[8] if len(c) > 8 else ""
                g = lambda k: (re.search(rf"(?:^| ; ){k}=([^;]+)", ex) or [None, ""])[1].strip()
                out.append(dict(id=slugify(com) + "-" + sigla.lower() + "--" + slugify(c[0])[:40], nome=c[0], comune=com,
                                mic=g("mic"), off=g("off"), orari=g("orari") or g("hours")))
    if sigla == "BO":
        t = open(os.path.join(D, "places-bologna.js"), encoding="utf-8").read()
        for pz in re.split(r"\n\{id:", t)[1:]:
            m = re.match(r'"([^"]+)",name:"([^"]+)"', pz)
            if m:
                g = lambda k: (re.search(rf'{k}:"([^"]*)"', pz) or [None, ""])[1]
                out.append(dict(id=m.group(1), nome=m.group(2), comune="Bologna", mic=g("mic"), off=g("official"),
                                orari=g("hoursUrl")))
    return out, scartati


def centri():
    """Coordinate dei comuni (dal file dei dati della Guida) per trovare il comune attuale di una frazione o di un ex comune."""
    try:
        man = json.load(open(os.path.join(CASA, "manifest.json")))
        K = json.load(open(os.path.join(CASA, man["dati"])))["k"]["ck"]
        c = {K["name"][i]: (K["lat"][i], K["lng"][i]) for i in range(len(K["name"])) if K["lat"][i] is not None}
    except Exception:
        c = {}
    c["Bologna"] = (44.4949, 11.3426)
    return c


def km(a, b):
    return math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111 * math.cos(math.radians(a[0])))


def main():
    fmic, sigla = sys.argv[1], sys.argv[2].upper()
    usc = sys.argv[3] if len(sys.argv) > 3 else None
    M = leggi_mic(fmic)
    S, scartati = schede(sigla)
    C = centri()
    comuni = sorted({s["comune"] for s in S})
    percod = {c: s for s in S for c in (s["mic"] or "").split()}   # una scheda può avere più codici
    import collections
    df = collections.Counter(w for s in S for w in parole(s["nome"]))   # solo i nomi: «Morandi» non è comune per Grizzana Morandi
    rare = lambda nome: {w for w in parole(nome) if df[w] <= 2}
    abb, nuovi, gia = [], [], []
    for m in M:
        if m["cod"] in percod:
            gia.append((m, percod[m["cod"]])); continue
        # comune attuale: quello col nome della città del Ministero, altrimenti i comuni entro 12 km dal luogo
        if m["citta"] in comuni:
            vicini = [m["citta"]]
        elif m["lat"] is not None:
            vicini = [c for c in comuni if c in C and km((m["lat"], m["lng"]), C[c]) < 12]
        else:
            vicini = []
        pm = rare(m["nome"]) - parole(" ".join(vicini))
        cand = []
        for s in S:
            if s["comune"] in vicini:
                ps = rare(s["nome"]) - parole(s["comune"])
                comuni_p = pm & ps
                if comuni_p:
                    cand.append((len(comuni_p) / len(pm | ps), s))
        if not cand:
            # nessun nome proprio in comune (es. «Museo civico archeologico di Bologna»): si confrontano tutte le parole
            tutte = lambda x, com: set(n(x).split()) - VUOTE - set(n(com).split())
            tm = tutte(m["nome"], " ".join(vicini))
            for s in S:
                if s["comune"] in vicini and tm:
                    # 5/12/2026: se il Ministero ha un nome proprio (pm) e la scheda ha solo parole generiche
                    # («Teatro Comunale di Bologna» contro «Teatro Comunale Pinco Pallino»), le sole parole generiche
                    # in comune non bastano: prima risultava «da verificare» (prova_mic_proposte rossa dal 5/12)
                    if pm and not (rare(s["nome"]) - parole(s["comune"])):
                        continue
                    ts = tutte(s["nome"], s["comune"])
                    j = len(tm & ts) / len(tm | ts) if ts else 0
                    if j >= 0.5:
                        cand.append((j + 0.25 if j >= 0.75 else j - 0.25, s))   # 0,75 e più = sicuro; da 0,5 = da verificare
        cand.sort(key=lambda x: -x[0])
        if cand and (len(cand) == 1 or cand[0][0] > cand[1][0]):
            abb.append((m, cand[0][1], "sicuro" if cand[0][0] >= 0.5 else "da verificare"))
        else:
            nuovi.append((m, vicini, [s for _, s in cand[:3]]))
    L = [f"# Proposte dai dati del Ministero della Cultura — provincia {sigla}", "",
         "Scritto da `sorgenti/mic/mic_proposte.py` (achplaces) dai dati aperti del Ministero (DBUnico, dati.beniculturali.it, "
         "letti dal flusso «Dati del Ministero»). **Solo proposte: nessuna scheda è stata cambiata.** I dati del Ministero "
         "possono essere vecchi: orari e prezzi si scrivono nelle schede solo dopo averli visti sul sito ufficiale.", "",
         f"Luoghi del Ministero nella provincia: **{len(M)}**. Già collegati con il codice: {len(gia)}. "
         f"Ritrovati in Places per nome (senza codice): **{len(abb)}** ({sum(1 for x in abb if x[2] == 'sicuro')} sicuri). "
         f"Non presenti in Places: **{len(nuovi)}**"
         + (f" (di cui {sum(1 for m, _, _ in nuovi if m['cod'] in scartati)} già scartati con motivo)." if scartati else "."), ""]
    L += ["## A. Già in Places: aggiungere il codice del Ministero e completare la scheda", "",
          "«Sicuro»: stesso luogo (nomi quasi uguali). «Da verificare»: un nome proprio in comune, ma può essere un luogo "
          "vicino o dentro (per esempio il museo di una chiesa): si guarda prima di aggiungere il codice.", "",
          "| | Scheda di Places | Luogo del Ministero | Proposta |", "|---|---|---|---|"]
    for m, s, grado in sorted(abb, key=lambda x: (x[2] != "sicuro", x[1]["comune"], x[1]["nome"])):
        pr = [f"`mic={m['cod']}`"]
        if m["sito"] and not s["off"]:
            pr.append(f"sito: {m['sito']}")
        if m["orari"] and not s["orari"]:
            pr.append(f"orari secondo il Ministero: {m['orari'].replace('|', ', ')}")
        elif m["orari"] and not s["orari"].startswith("http"):
            # la scheda ha già un orario scritto: si mettono vicini, per vedere se è vecchio
            pr.append(f"orari: scheda «{s['orari'][:80]}» · Ministero «{m['orari'].replace('|', ', ')[:160]}»")
        if m["chiuso"] and m["chiuso"].count("|") < 6:      # tutti e sette i giorni = orario non indicato
            pr.append(f"chiuso: {m['chiuso'].replace('|', ', ')}")
        if m["ingresso"]:
            pr.append(m["ingresso"].lower())
        L.append(f"| {grado} | {s['nome']} ({s['comune']}) | {m['nome']} ({m['citta']}) | {'; '.join(pr)} |")
    L += ["", "## B. Non in Places: scheda nuova o scarto con motivo", "",
          "Regola delle schede (ISTRUZIONI.md): ogni luogo del Ministero di un comune va inserito o scartato con motivo "
          "(per esempio: archivio o biblioteca senza visita, sede chiusa, nessuna fonte ufficiale che lo descriva).", "",
          "| Comune | Luogo del Ministero | Tipo | Sito | Nota |", "|---|---|---|---|---|"]
    for m, vicini, simili in sorted(nuovi, key=lambda x: (x[0]["citta"], x[0]["nome"])):
        nota = []
        if m["cod"] in scartati:
            nota.append("già scartato: " + scartati[m["cod"]][1][:80])
        if m["citta"] not in comuni and vicini:
            nota.append("comune attuale probabile: " + ", ".join(vicini[:3]))
        if simili:
            nota.append("simili in Places: " + ", ".join(s["nome"] for s in simili))
        if m["chiuso"] and re.search(r"chius|tempor|restaur", m["chiuso"], re.I):
            nota.append("Ministero: " + m["chiuso"][:60])
        L.append(f"| {m['citta']} | {m['nome']} (`{m['cod']}`) | {m['tipo']} | {m['sito'] or '—'} | {'; '.join(nota)} |")
    L += ["", f"Già collegati con il codice ({len(gia)}): " + (", ".join(s["nome"] for _, s in gia) or "nessuno") + ".", ""]
    testo = "\n".join(L)
    if usc:
        open(usc, "w", encoding="utf-8").write(testo)
        print("scritto", usc)
    print(f"Ministero {len(M)} · già col codice {len(gia)} · ritrovati per nome {len(abb)} "
          f"({sum(1 for x in abb if x[2] == 'sicuro')} sicuri) · non in Places {len(nuovi)}")


if __name__ == "__main__":
    main()
