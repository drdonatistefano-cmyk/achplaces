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
import json, pathlib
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
        ("biglietti", tra(guida, "var AFF=", "\n/* 20/11/2026: clic") + "\n" + righe(guida, "function gcPar(", "function gcPar(")),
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


def main():
    guida = (RADICE / "index.html").read_text(encoding="utf-8")
    modello = (QUI / "modello.html").read_text(encoding="utf-8")
    if "/*@@MOTORE@@*/" not in modello:
        raise SystemExit("costruisci: manca /*@@MOTORE@@*/ in modello.html")
    uscita = modello.replace("/*@@MOTORE@@*/", motore(guida))
    # 3/12/2026: le icone moderne (Lucide, ISC) preparate da icone.py
    uscita = uscita.replace("/*@@ICONE@@*/{}", (QUI / "icone.json").read_text(encoding="utf-8").strip())
    # 3/12/2026: le descrizioni di regioni, province e zone per le loro schede
    aree = json.loads((QUI / "aree.json").read_text(encoding="utf-8"))
    aree.pop("_nota", None)
    uscita = uscita.replace("/*@@DINNERS@@*/[]", (QUI / "dinners-citta.json").read_text(encoding="utf-8").strip())
    uscita = uscita.replace("/*@@AREE@@*/{}", json.dumps(aree, ensure_ascii=False, separators=(",", ":")))
    # 3/12/2026 19:00: i due file grandi dell'avvio partono subito, mentre la pagina si legge
    man = json.loads((RADICE / "manifest.json").read_text())
    pre = "".join(f'<link rel="preload" as="fetch" crossorigin href="../{man[k]}">' for k in ("dati", "fotom") if man.get(k))
    uscita = uscita.replace("<head>", "<head>" + pre, 1)
    dest = RADICE / "scorri" / "index.html"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(uscita, encoding="utf-8")
    # 3/12/2026 19:00: le posizioni dei luoghi per la mappa, compatte (4 decimali ≈ 11 m, raggruppate per comune):
    # la fonte è sorgenti/data/coord-luoghi.json, scritta da sorgenti/geolocalizza.py (ramo claude/places-geo)
    sorg = RADICE / "sorgenti" / "data" / "coord-luoghi.json"
    if sorg.exists():
        g = {}
        for k, v in json.loads(sorg.read_text()).items():
            a, b = k.split("--", 1)
            g.setdefault(a, {})[b] = [round(v[0], 4), round(v[1], 4)]
        (dest.parent / "coord.json").write_text(json.dumps(g, separators=(",", ":")))
    # 5/12/2026: i ritratti disegnati a mano dei luoghi senza foto propria (sorgenti/scorri/ritratti_fonte.py)
    rit = QUI / "ritratti.json"
    if rit.exists():
        (dest.parent / "ritratti.json").write_text(json.dumps(json.loads(rit.read_text(encoding="utf-8")), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # 3/12/2026 19:00: la memoria locale del prototipo (l'anteprima risponde «no-store» a ogni file)
    (dest.parent / "sw.js").write_text((QUI / "sw.js").read_text(encoding="utf-8"), encoding="utf-8")
    print(f"scorri/index.html scritta ({len(uscita)//1024} KB)")


if __name__ == "__main__":
    sys.exit(main())
