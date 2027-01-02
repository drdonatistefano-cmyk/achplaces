#!/usr/bin/env python3
"""Prototipo «Scorri» di Places (3/12/2026, Stefano: «vedi le regole per fare il nuovo prototipo su events e procedi»).

Regole: ristoranti-archivio/coordinamento/MODELLO-SCORRI.md, punto 4.1. Il prototipo è scorri/index.html, una pagina
generata: si corregge qui e in sorgenti/scorri/modello.html, mai a mano.

MODELLO-SCORRI 2.7: «stessi file di dati della guida, e le regole della guida copiate parola per parola dal suo
index.html». Questo programma prende dall'index.html pubblicato, tali e quali, i pezzi che decidono che cosa si vede:
  - categorie e tipi (CATS, FVM, fvTag, FVG), ingresso, «ideale per», tempo (PRICE, IDEAL, idealOk, TIME);
  - i luoghi di Bologna scritti nella pagina (PLACES);
  - la lettura di dati.<impronta>.json (COLONNE, DECODIFICA e il primo blocco di AVVIO);
  - l'elenco dei comuni e delle viste per zona (REGIONI, COMUNI, multiView, parseView);
  - i filtri e i loro numeri (priceOk, pass, contaFiltri, distOf, QOK).
e li mette nel modello al posto di /*@@MOTORE@@*/. prova_scorri.py controlla che siano ancora uguali alla guida.

Uso: python3 sorgenti/scorri/costruisci.py   (dalla cartella di achplaces)
"""
import hashlib, json, pathlib
import re
import sys

QUI = pathlib.Path(__file__).resolve().parent
RADICE = QUI.parent.parent


def tra(s, inizio, fine, compreso=False):
    """Il testo da `inizio` (compreso) a `fine` (escluso, o compreso se richiesto)."""
    a = s.find(inizio)
    if a < 0:
        raise SystemExit(f"costruisci: non trovo {inizio!r} nell'index.html della guida")
    b = s.find(fine, a + len(inizio))
    if b < 0:
        raise SystemExit(f"costruisci: non trovo la fine {fine!r} dopo {inizio!r}")
    return s[a:b + (len(fine) if compreso else 0)]


def righe(s, inizio, ultima):
    """Da `inizio` fino alla fine della riga in cui comincia `ultima` (cercata dopo `inizio`)."""
    a = s.find(inizio)
    if a < 0:
        raise SystemExit(f"costruisci: non trovo {inizio!r} nell'index.html della guida")
    b = s.find(ultima, a)
    if b < 0:
        raise SystemExit(f"costruisci: non trovo {ultima!r} dopo {inizio!r}")
    return s[a:s.find("\n", b)]


def _slug(s):
    """Lo stesso sl() di DECODIFICA nella guida (nome → pezzo dell'id quando i dati scrivono 0)."""
    import unicodedata
    if re.search(r"[^\x00-\x7f]", s):
        s = re.sub(r"[\u0300-\u036f]", "", unicodedata.normalize("NFD", s))
    s = re.sub(r"[^a-z0-9]+", "-", s.lower())
    s = re.sub(r"^-+|-+$", "", s)[:40]
    return re.sub(r"-+$", "", s)


def foto_compatte(dati, fotom):
    """7/12/2026 (Stefano «Velocizza il sito»): fotom (id → «#colore» o «#colore @sostituta», 1 MB) riscritto per Scorri
    come un valore per luogo nell'ordine dei dati, senza gli id (~60 KB compresso invece di ~270). h è l'impronta FNV-1a
    degli id in quell'ordine: la pagina (fotoDaA) la ricalcola e, se non torna, usa fotom. r: le voci fuori dai dati."""
    K = dati["k"]
    a, h, visti, g = [], 2166136261, set(), 0
    for i, n in enumerate(K["n"]):
        slug = K["ck"]["slug"][i]
        for _ in range(n):
            a0 = K["p"][0][g]
            pid = slug + "--" + (_slug(K["p"][1][g]) if a0 == 0 else a0)
            for cu in pid.encode("utf-16-le")[::2] if pid.isascii() else [int.from_bytes(pid.encode("utf-16-le")[k:k + 2], "little") for k in range(0, len(pid.encode("utf-16-le")), 2)]:
                h = ((h ^ cu) * 16777619) & 0xFFFFFFFF
            h = ((h ^ 10) * 16777619) & 0xFFFFFFFF
            v = fotom.get(pid, "")
            if v and not v.startswith("#"):
                raise SystemExit(f"costruisci: valore di fotom inatteso per {pid}: {v!r}")
            a.append(v[1:])
            visti.add(pid)
            g += 1
    r = {k: v for k, v in fotom.items() if k not in visti}
    return {"a": a, "h": h, "r": r}


def pezzi(guida):
    """[(nome, testo)]: i pezzi della guida, nell'ordine in cui servono."""
    avvio = tra(guida, "async function AVVIO(D){\n", "\nawait PAUSA();")
    avvio = avvio[len("async function AVVIO(D){\n"):]
    rk = tra(guida, "{const sc=p=>{", "RKALL=tutti;}}", compreso=True)
    return [
        ("categorie", tra(guida, "const CATS={", "\nconst IC={")),
        ("icone", tra(guida, "const IC={", "\nconst PLACES = [")),
        ("luoghi di Bologna", tra(guida, "const PLACES = [", "\n];", compreso=True)),
        ("lettura dei dati", tra(guida, "function DECODIFICA(D){", "\n/* 19/11/2026 velocità")
         + "\n" + tra(guida, "function COLONNE(D){", "\nasync function AVVIO")),
        ("avvio", avvio),
        ("ordine", rk),
        ("comuni e zone", tra(guida, "const REGIONI=", "\nconst viewProvs")),
        ("filtri", tra(guida, "const esc=s=>", "\nconst tog=")),
        ("conteggi", tra(guida, "function contaFiltri(){", "\nfunction renderFilters")),
        ("distanza", tra(guida, "const KM_PER_MIN=", "\nconst effKm")),
        ("tempo in minuti", righe(guida, "const fmtMin=", "const fmtMin=")),
        ("etichette", righe(guida, "function priceTag(", "function ctags(")),
        ("etichette della scheda", righe(guida, "function tags(p)", "function tags(p)")),
        ("link della scheda", tra(guida, "function dom(u)", "/*naviga*/")),
        ("biglietti", tra(guida, "var AFF=", "\n/* 20/11/2026: clic") + "\n" + righe(guida, "function gcPar(", "function gcPar(") + "\n" +
         # 27/12/2026: senza queste due righe i tasti Tiqets, GetYourGuide e TicketOne aprivano il sito senza il codice partner
         righe(guida, "function affUrl(", "function affUrl(") + "\n" + righe(guida, 'document.addEventListener("click",e=>{const a=e.target.closest&&e.target.closest("a[href^=', 'const v=affUrl(a.href)')),
        ("eventi qui", righe(guida, "const evqUrl=", "function evqRow(")),
        ("zone", tra(guida, "window.ZONE_ACH=", "</script>")),
        ("aree", righe(guida, "const AREE_G=", "const areaDi")),
        ("nomi dei tipi", righe(guida, "const NM={", "const nm=")),
        ("ricerca", tra(guida, "function QOK(p){", "\nconst precarica")),
    ]


def motore(guida):
    p = dict(pezzi(guida))
    # i pezzi tali e quali; intorno solo le cornici che li fanno girare fuori dalla guida (nessuna riga dei pezzi cambia)
    return "\n".join([
        "/* ===== da qui: pezzi copiati tali e quali dall'index.html di Places (costruisci.py) ===== */",
        p["categorie"],
        p["icone"],
        p["luoghi di Bologna"],
        p["lettura dei dati"],
        "/* cornice: il primo blocco di AVVIO(D), che trasforma le righe dei dati in luoghi */",
        "async function AVVIO_LUOGHI(D){",
        p["avvio"],
        "}",
        "/* cornice: l'ordine della guida (rk), dall'avvio */",
        "function ORDINA(D,COMUNI_EXTRA){let RKALL=null;",
        p["ordine"],
        "return RKALL;}",
        "/* cornice: comuni e zone, con i comuni dei dati */",
        "function COSTRUISCI(COMUNI_EXTRA,BO_GEO,RKALL){",
        p["comuni e zone"],
        "return {COMUNI,REGIONI,ALLP,REGN,regProvs,provLong,listIt,multiView,parseView};}",
        p["filtri"],
        p["conteggi"],
        p["distanza"],
        p["ricerca"],
        p["tempo in minuti"],
        p["etichette"],
        p["etichette della scheda"],
        p["link della scheda"],
        p["biglietti"],
        "let EVQ={};",
        p["eventi qui"],
        p["zone"],
        p["aree"],
        p["nomi dei tipi"],
        "/* ===== fine dei pezzi copiati ===== */",
    ])


def lingua(guida):
    """9/12/2026 (Stefano: «la guida classica la devi cancellare … Scorri diventa la guida classica»): lo script della
    lingua della guida (en-boot, scritto da sorgenti/traduci/en_build.py: ?lang=, scelta salvata, lingua del browser; in
    inglese carica il motore e le traduzioni dei testi per provincia), copiato tale e quale. I file dell'inglese stanno
    nella cartella principale: qui con «../», che dalla pagina principale del sito porta comunque lì."""
    m = re.search(r'<script id="en-boot">.*?</script>\s*<style id="en-boot-css">.*?</style>', guida, re.S)
    if not m:
        raise SystemExit("costruisci: nell'index.html della guida non trovo lo script della lingua (en-boot)")
    s = m.group(0)
    man = re.search(r"window\.ACH_EN_MAN=(\{.*?\});", s)
    if not man or 's.src="en.' not in s:
        raise SystemExit("costruisci: lo script della lingua è cambiato (ACH_EN_MAN o il motore en.*.js)")
    d = json.loads(man.group(1))
    d = {"ui": "../" + d["ui"], "det": {k: "../" + v for k, v in d["det"].items()}}
    s = s.replace(man.group(0), "window.ACH_EN_MAN=" + json.dumps(d, separators=(",", ":")) + ";", 1)
    s = s.replace('s.src="en.', 's.src="../en.', 1)
    # le frasi di Scorri e delle pagine Metodo/Fonti che il dizionario della guida non ha (sorgenti/scorri/scorri_en.json)
    piu = json.loads((QUI / "scorri_en.json").read_text(encoding="utf-8"))
    piu.pop("_nota", None)
    # 16/12/2026 (Stefano 13:58 «deve essere tutto tradotto in inglese»): le descrizioni e i cenni storici di regioni,
    # province e zone (aree.json) con il loro inglese (aree_en.json): il motore traduce il testo uguale
    aree = json.loads((QUI / "aree.json").read_text(encoding="utf-8"))
    en = json.loads((QUI / "aree_en.json").read_text(encoding="utf-8"))
    for k, v in aree.items():
        if isinstance(v, str) and k != "_nota" and en.get(k):
            piu.setdefault("D", {})[v] = en[k]
        elif k.startswith("fn:") and isinstance(en.get(k), list):   # i titoli delle fonti
            for (titolo, _), t_en in zip(v, en[k]):
                piu.setdefault("D", {})[titolo] = t_en
    return "<script>window.ACH_EN_PIU=" + json.dumps(piu, ensure_ascii=False, separators=(",", ":")) + ";</script>\n" + s


def lingua_a_parte(guida, cartella, prefisso):
    """Lo script della lingua con le frasi inglesi (circa 100 KB) in un file a parte, scritto in «cartella» e chiesto con «prefisso» davanti:
    lo scarica solo chi legge in inglese. Lo usano la guida e, dal 30/12/2026, Metodo, Fonti e Manda una foto (pagine_metodo.py)."""
    frasi, boot = lingua(guida).split("</script>\n", 1)
    frasi = frasi.split("<script>", 1)[1]
    file = "enp." + hashlib.sha1(frasi.encode()).hexdigest()[:10] + ".js"
    for vecchio in cartella.glob("enp.*.js"):
        if vecchio.name != file:
            vecchio.unlink()
    cartella.mkdir(parents=True, exist_ok=True); (cartella / file).write_text(frasi, encoding="utf-8")
    nome = prefisso + file
    if boot.count("s.async=true;") != 1 or boot.count("prova(0);}") != 1:
        raise SystemExit("costruisci: lo script della lingua è cambiato (avvio del motore)")
    boot = boot.replace("s.async=true;", "s.async=false;").replace("prova(0);}", 'var w=document.createElement("script");w.async=false;w.src="' + nome + '";/* ACH_EN_PIU */document.head.appendChild(w);prova(0);}')
    return boot


def cerchi_regioni(dati):
    """[[angolo, angolo], [[lat, lon, luoghi] per regione]]: quanti luoghi ha ogni regione e il loro centro, dai punti di coord-luoghi.json."""
    K, Z = dati["k"], dati["dz"]["regione"]
    punti = {}
    for k, v in json.loads((RADICE / "sorgenti" / "data" / "coord-luoghi.json").read_text()).items():
        punti.setdefault(k.split("--", 1)[0], []).append(v)
    salta = set(K["cm"].get("regione", []))
    com = [(s, Z[r], n) for i, (s, r, n) in enumerate(zip(K["ck"]["slug"], K["ck"]["regione"], K["n"])) if i not in salta]
    com.append(("bologna-bo", "emilia-romagna", len(dati.get("rb") or [])))   # Bologna sta nel programma, non nei dati
    reg, tutti = {}, []
    for s, r, n in com:
        e = reg.setdefault(r, [0, 0, 0, 0]); e[2] += n
        for q in punti.get(s, []):
            e[0] += q[0]; e[1] += q[1]; e[3] += 1; tutti.append(q)
    la, lo = sorted(q[0] for q in tutti), sorted(q[1] for q in tutti)
    return [[[round(la[0], 3), round(lo[0], 3)], [round(la[-1], 3), round(lo[-1], 3)]], [[round(e[0] / e[3], 3), round(e[1] / e[3], 3), e[2]] for e in reg.values() if e[3]]]


def main():
    guida = (RADICE / "index.html").read_text(encoding="utf-8")
    modello = (QUI / "modello.html").read_text(encoding="utf-8")
    if "/*@@MOTORE@@*/" not in modello:
        raise SystemExit("costruisci: manca /*@@MOTORE@@*/ in modello.html")
    uscita = modello.replace("/*@@MOTORE@@*/", motore(guida))
    # un dato che non risponde è un errore dopo 12 secondi, mai un'attesa senza fine: lo stesso pezzo di viaggio/ (31/12/2026)
    assert "/*@@RETE@@*/" in uscita
    uscita = uscita.replace("/*@@RETE@@*/", (QUI.parent / "viaggio" / "rete.js").read_text(encoding="utf-8").strip())
    # 3/12/2026: le icone moderne (Lucide, ISC) preparate da icone.py
    uscita = uscita.replace("/*@@ICONE@@*/{}", (QUI / "icone.json").read_text(encoding="utf-8").strip())
    # 3/12/2026: le descrizioni di regioni, province e zone per le loro schede
    aree = json.loads((QUI / "aree.json").read_text(encoding="utf-8"))
    aree.pop("_nota", None)
    uscita = uscita.replace("/*@@DINNERS@@*/[]", (QUI / "dinners-citta.json").read_text(encoding="utf-8").strip())
    uscita = uscita.replace("/*@@AREE@@*/{}", json.dumps(aree, ensure_ascii=False, separators=(",", ":")))
    man = json.loads((RADICE / "manifest.json").read_text())
    dest = RADICE / "scorri" / "index.html"
    dest.parent.mkdir(exist_ok=True)
    # 7/12/2026 (Stefano «Velocizza il sito»): i file leggeri di Scorri, col nome che cambia col contenuto (sw.js li tiene
    # per sempre): i dati senza tf (i link agli uffici turistici, che Scorri non usa: -60 KB compressi) e le foto compatte
    # (foto_compatte: -210 KB compressi). La pagina li usa solo se il manifest dice ancora questi dati.
    import hashlib
    leggeri = {}
    if man.get("dati") and man.get("fotom"):
        dati = json.loads((RADICE / man["dati"]).read_text(encoding="utf-8"))
        comp = foto_compatte(dati, json.loads((RADICE / man["fotom"]).read_text(encoding="utf-8")))
        x = {}
        for k, v in dati["k"]["x"].items():
            v = {a: b for a, b in v.items() if a != "tf" and not (a == "borgo" and not b)}   # 29/12/2026: «borgo: no» era scritto 22.000 volte
            if v:
                x[k] = v
        dati["k"]["x"] = x
        for chiave, pref, obj in (("s", "datis", dati), ("f", "fotoa", comp)):
            testo = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
            nome = pref + "." + hashlib.sha1(testo.encode()).hexdigest()[:10] + ".json"
            for vecchio in dest.parent.glob(pref + ".*.json"):   # file generati delle costruzioni precedenti
                if vecchio.name != nome:
                    vecchio.unlink()
            (dest.parent / nome).write_text(testo, encoding="utf-8")
            leggeri[chiave] = nome
        leggeri["d"] = man["dati"]
        uscita = uscita.replace("/*@@LEGGERI@@*/null", json.dumps(leggeri), 1)
    # 29/12/2026 (Stefano: videata iniziale più elegante e più veloce): le prime schede e le categorie sono già scritte nella
    # pagina (prima.json, preso da prima.py dalla pagina stessa); i dati si chiedono dopo le loro foto, senza preload
    primi = json.loads((QUI / "primi.json").read_text(encoding="utf-8"))["l"]
    prima = json.loads((QUI / "prima.json").read_text(encoding="utf-8")) if (QUI / "prima.json").exists() else {"schede": [], "sezioni": ""}
    uscita = uscita.replace("/*@@PRIMI@@*/[]", json.dumps(primi, ensure_ascii=False, separators=(",", ":")), 1)
    uscita = uscita.replace("<!--SEZIONI-->", prima["sezioni"], 1)
    uscita = uscita.replace("<!--PRIMI-->", '<div class="pagina elenco-pag prima">' + "".join(x if i < 4 else x.replace(" srcset=", " data-srcset=").replace(" src=", " data-src=") for i, x in enumerate(prima["schede"])) + "</div>", 1)
    # 29/12/2026: le frasi inglesi (97 KB) in un file a parte, chiesto solo da chi legge in inglese, prima del motore e nello stesso momento
    boot = lingua_a_parte(guida, dest.parent, "")
    # 29/12/2026: l'assistente «Chiedi ad Ach», chiesto al primo tocco
    ach = (QUI / "ach.js").read_text(encoding="utf-8")
    ach_nome = "ach." + hashlib.sha1(ach.encode()).hexdigest()[:10] + ".js"
    for vecchio in dest.parent.glob("ach.*.js"):
        if vecchio.name != ach_nome:
            vecchio.unlink()
    (dest.parent / ach_nome).write_text(ach, encoding="utf-8")
    uscita = uscita.replace("/*@@ACH@@*/", ach_nome, 1)
    # 29/12/2026: le icone dei tipi (icone_tipi.py) e, in un file a parte, le sagome di regioni e province (sagome.py)
    uscita = uscita.replace("/*@@ICOTIPI@@*/{}", (QUI / "icone_tipi.json").read_text(encoding="utf-8"), 1)
    sag = "/* confini ISTAT, CC BY, da openpolis/geojson-italy */window.ACH_SAGOME=" + (QUI / "sagome.json").read_text(encoding="utf-8")
    sag_nome = "sagome." + hashlib.sha1(sag.encode()).hexdigest()[:10] + ".js"
    for vecchio in dest.parent.glob("sagome.*.js"):
        if vecchio.name != sag_nome:
            vecchio.unlink()
    (dest.parent / sag_nome).write_text(sag, encoding="utf-8")
    uscita = uscita.replace("/*@@SAGOME@@*/", sag_nome, 1)
    # 30/12/2026: i cerchi delle regioni per la mappa toccata appena si apre la guida (mappaPresto in modello.html)
    uscita = uscita.replace("/*@@MAPPA0@@*/[]", json.dumps(cerchi_regioni(json.loads((RADICE / man["dati"]).read_text(encoding="utf-8"))), separators=(",", ":")), 1)
    uscita = uscita.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + boot, 1)
    dest.write_text(uscita, encoding="utf-8")
    # 3/12/2026 19:00: le posizioni dei luoghi per la mappa, compatte (4 decimali ≈ 11 m, raggruppate per comune):
    # la fonte è sorgenti/data/coord-luoghi.json, scritta da sorgenti/geolocalizza.py (ramo claude/places-geo)
    sorg = RADICE / "sorgenti" / "data" / "coord-luoghi.json"
    if sorg.exists():
        g = {}
        # 10/12/2026 (Stefano 15:46): i punti che cadono fuori dal loro comune (sorgenti/punti_fuori_comune.py) sono luoghi
        # omonimi trovati altrove: non vanno sulla mappa, il luogo resta sul centro del suo comune
        fc = RADICE / "sorgenti" / "data" / "coord-fuori-comune.json"
        # 22/12/2026: prima l'elenco si rifà sui punti di adesso, se serve (il 21/12 la mappa era stata rifatta con
        # l'elenco vecchio e 2 punti scartati erano finiti in mappa: prova notturna prova_punti_fuori_comune caduta)
        sys.path.insert(0, str(RADICE / "sorgenti"))
        import punti_fuori_comune
        if not punti_fuori_comune.aggiorna_se_serve():
            print("!!! ATTENZIONE: elenco dei punti fuori comune VECCHIO e non rifatto: la mappa può avere punti sbagliati."
                  " Lanciare python3 sorgenti/punti_fuori_comune.py (serve shapely) e ricostruire.")
        scarta = set(json.loads(fc.read_text())["punti"]) if fc.exists() else set()
        for k, v in json.loads(sorg.read_text()).items():
            if k in scarta:
                continue
            a, b = k.split("--", 1)
            g.setdefault(a, {})[b] = [round(v[0], 4), round(v[1], 4)]
        (dest.parent / "coord.json").write_text(json.dumps(g, separators=(",", ":")))
        (dest.parent / "coordc.json").write_text(json.dumps(posizioni_compatte(g, id_della_guida((RADICE / man["dati"]).read_text(encoding="utf-8"))), separators=(",", ":")))
    # 5/12/2026: l'elenco dei luoghi col carboncino artistico (c/<luogo>.webp, sorgenti/foto/integra13.py)
    car = QUI / "carboncini.json"
    if car.exists():
        (dest.parent / "carboncini.json").write_text(json.dumps(json.loads(car.read_text(encoding="utf-8")), separators=(",", ":")), encoding="utf-8")
    # 3/12/2026 19:00: la memoria locale del prototipo (l'anteprima risponde «no-store» a ogni file)
    (dest.parent / "sw.js").write_text((QUI / "sw.js").read_text(encoding="utf-8"), encoding="utf-8")
    print(f"scorri/index.html scritta ({len(uscita)//1024} KB)")


def sigla(nome, n):
    """la sigla di un luogo dentro il suo comune: la stessa funzione sta in modello.html (siglaM)"""
    h = 7
    for c in nome:
        h = (h * 31 + ord(c)) & 0xFFFFFFFF
    s = ""
    for _ in range(n):
        s += "0123456789abcdefghijklmnopqrstuvwxyz"[h % 36]
        h //= 36
    return s


def id_della_guida(testo):
    """{comune: nomi dei suoi luoghi} di tutta la guida, anche quelli senza un punto preciso"""
    out = {}
    for a, b in re.findall(r'"([a-z0-9-]+?)--([a-z0-9-]+)"', testo):
        out.setdefault(a, set()).add(b)
    return out


def posizioni_compatte(g, tutti=None):
    """2/1/2027 (Cobra, Stefano «Ok» alle pagine pesanti): le stesse posizioni di coord.json in meno della metà dei byte, per aprire
    prima la mappa. {comune: [sigle attaccate, latitudini, longitudini]}: gradi per 10.000, la prima intera e le altre come
    differenza dalla precedente. Al posto del nome c'è una sigla di 2 lettere (3 oltre i 20 luoghi), più lunga dove due luoghi si
    confonderebbero, compresi quelli senza punto, che altrimenti prenderebbero il punto di un altro:
    se la guida e questo file non sono della stessa versione un luogo sconosciuto sta sul centro del comune, come prima."""
    out = {}
    for com, luoghi in g.items():
        nomi = set(luoghi) | (tutti or {}).get(com, set())
        n = next(k for k in range(3 if len(nomi) > 20 else 2, 8) if len({sigla(x, k) for x in nomi}) == len(nomi))
        riga = ["".join(sigla(x, n) for x in luoghi)]
        for i in (0, 1):
            v = [round(q[i] * 10000) for q in luoghi.values()]
            riga.append([v[0]] + [b - a for a, b in zip(v, v[1:])])
        out[com] = riga
    return {"v": 1, "c": out}


if __name__ == "__main__":
    sys.exit(main())
