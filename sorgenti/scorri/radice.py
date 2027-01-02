#!/usr/bin/env python3
"""Scorri è la pagina principale di achplaces.com (Stefano 3/12/2026 20:50: «Scorri deve diventare il sito
principale e l'altro lo possiamo cancellare o archiviare precauzionalmente»; 9/12/2026 16:43: «La guida classica la
devi cancellare definitivamente e devi farlo dopo aver fatto tutto quello che serve su Scorri»).

Non cambia niente nel repository: i programmi di ogni giorno continuano a scrivere index.html (la guida «classica», da
cui Scorri copia le regole dei filtri e la lingua) e scorri/index.html (costruisci.py). Questo programma gira SOLO sulla
copia che si pubblica (pubblica.yml, cartella _site):
  - _site/index.html          ← Scorri, con titolo, descrizione, anteprima e contatore delle visite della guida;
  - la guida classica NON si pubblica più (dal 9/12/2026): _site/classica/index.html e _site/filtri.html (la sua
    pagina Mappa) rimandano a Scorri con lo stesso ?… e #… (filtri.html alla vista Mappa);
  - i vecchi /#metodo e /#fonti vanno alle pagine /metodo/ e /fonti/ (sorgenti/pagine_metodo.py);
  - _site/scorri/index.html   ← rimanda alla pagina principale (stesso #comune o #luogo-ID);
  - _site/sw.js e _site/coord.json ← quelli di Scorri (la memoria locale serve tutto il sito).
L'inglese (?lang=en, scelta salvata, telefono senza italiano) è in Scorri stessa: lo script della lingua della guida
è copiato da costruisci.py.

Uso: python3 sorgenti/scorri/radice.py _site       Prova: python3 sorgenti/scorri/prova_radice.py
"""
import json
import pathlib
import re
import shutil
import sys

SEGNO = "<!--ACH-RADICE-SCORRI-->"


def testa_guida(guida):
    """Le righe della testata della guida da riusare: titolo, descrizione, anteprima, icone, app."""
    h = guida[guida.index("<head"):guida.index("</head>")]
    pezzi = []
    for pat in (r"<title>.*?</title>", r'<meta name="description"[^>]*>', r'<meta property="og:[^>]*>',
                r'<meta name="twitter:[^>]*>', r'<link rel="icon"[^>]*>', r'<link rel="manifest"[^>]*>',
                r'<link rel="apple-touch-icon"[^>]*>', r'<meta name="apple-mobile-web-app[^>]*>',
                r'<meta name="mobile-web-app[^>]*>'):
        pezzi += re.findall(pat, h, re.S)
    if not any(p.startswith("<title>") for p in pezzi) or not any('name="description"' in p for p in pezzi):
        raise SystemExit("radice: nella guida non trovo titolo o descrizione")
    m = re.search(r"<script>\s*/\* statistiche \(GoatCounter.*?</script>", h, re.S)
    if not m:
        raise SystemExit("radice: nella guida non trovo il contatore delle visite (GoatCounter)")
    return "\n".join(pezzi), m.group(0)


# Prima di tutto il resto: i vecchi #metodo/#fonti della guida → le loro pagine (stesso ?…, per la lingua).
SMISTA = """<script>/* radice.py: i vecchi indirizzi #metodo e #fonti della guida classica vanno alle loro pagine */
(function(){var h=location.hash;if(h==="#metodo"||h==="#fonti")location.replace("/"+h.slice(1)+"/"+location.search)})();</script>"""

# 9/12/2026: la guida classica e la sua pagina Mappa non ci sono più; chi ha un vecchio link arriva a Scorri, nello
# stesso punto (#comune, #luogo-…, ?lang=…); #metodo e #fonti alle loro pagine; filtri.html alla vista Mappa.
RIMANDO = """<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<link rel="canonical" href="https://achplaces.com/"><title>Ach's Places</title>
<script>(function(){var h=location.hash,s=location.search;
if(h==="#metodo"||h==="#fonti")location.replace("/"+h.slice(1)+"/"+s);else location.replace("/"+s+(h||"__HASH__"))})()</script></head>
<body><p><a href="/">Ach's Places</a></p></body></html>
"""

AVANTI = """<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<link rel="canonical" href="https://achplaces.com/"><title>Ach's Places</title>
<script>location.replace("/"+location.search+location.hash)</script></head>
<body><p><a href="/">Ach's Places</a></p></body></html>
"""


# 9/12/2026 (Stefano 17:25 «la classica deve essere cancellata, fa solo casino ed appesantisce»): voci del manifest
# lette solo dalla guida classica (Scorri usa dati, fotom, det, cr, en e i suoi file leggeri)
SOLO_CLASSICA = ("cerca", "testi", "foto", "luoghi", "mappa", "mappan", "mappax", "meta", "fonti")


def elenco_dati(site):
    """I file dei dati che Scorri usa, scritti nella pagina: il controllo di ogni pubblicazione e di ogni mattina
    (eventi-bologna/scripts/verifica.py) li cerca nella pagina principale e verifica che esistano."""
    m = json.loads((site / "manifest.json").read_text(encoding="utf-8"))
    nomi = [m["dati"], m["fotom"]] + [m[k]["BO"] for k in ("det", "cr") if isinstance(m.get(k), dict) and m[k].get("BO")]
    return "<!-- file dei dati di questa pagina (dal manifest.json): " + " ".join(nomi) + " -->"


def scambia(site):
    site = pathlib.Path(site)
    radice, scorri = site / "index.html", site / "scorri" / "index.html"
    guida = radice.read_text(encoding="utf-8")
    if SEGNO in guida:
        raise SystemExit("radice: la pagina principale è già Scorri (programma lanciato due volte?)")
    if 'id="en-boot"' not in guida:
        raise SystemExit("radice: index.html non sembra la guida di Places")
    nuovo = scorri.read_text(encoding="utf-8")
    if "SCORRI_T" not in nuovo:
        raise SystemExit("radice: scorri/index.html non sembra Scorri")
    testa, conta = testa_guida(guida)

    # 1. la guida classica non si pubblica più (9/12/2026): i suoi indirizzi rimandano a Scorri
    (site / "classica").mkdir(exist_ok=True)
    (site / "classica" / "index.html").write_text(RIMANDO.replace("__HASH__", ""), encoding="utf-8")
    (site / "filtri.html").write_text(RIMANDO.replace("__HASH__", "#mappa"), encoding="utf-8")

    # 1b. i file dei dati che servivano solo alla guida classica (ricerca, testi, foto grandi, luoghi di Bologna, mappe
    #     della pagina Mappa, Metodo e Fonti ora scritti nelle loro pagine): ~15 MB che non si pubblicano più. Si toglie
    #     solo ciò che Scorri non nomina (controllo sotto) e anche dal manifest della copia pubblicata.
    nuovo_txt = scorri.read_text(encoding="utf-8")
    man_p = site / "manifest.json"
    man = json.loads(man_p.read_text(encoding="utf-8"))
    for k in SOLO_CLASSICA:
        n = man.get(k)
        if isinstance(n, str) and n not in nuovo_txt and "MAN." + k + ")" not in nuovo_txt:
            f = site / n
            if f.is_symlink() or f.exists():
                f.unlink()
            man.pop(k)
    man_p.unlink() if man_p.is_symlink() else None
    man_p.write_text(json.dumps(man, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # 2. Scorri alla radice: testata della guida al posto di quella del prototipo
    n = re.sub(r'<meta name="robots" content="noindex[^"]*">\n?', "", nuovo, count=1)
    n = re.sub(r"<title>.*?</title>", "", n, count=1, flags=re.S)
    n = n.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + SEGNO + "\n" + SMISTA + "\n" + testa, 1)
    n = n.replace("</head>", conta + "\n" + elenco_dati(site) + "\n</head>", 1)
    if 'name="robots"' in n or "noindex" in n[:n.index("</head>")]:
        raise SystemExit("radice: è rimasto un noindex nella nuova pagina principale")
    radice.write_text(n, encoding="utf-8")

    # 3. memoria locale e posizioni della mappa alla radice; /scorri/ rimanda alla pagina principale
    for f in ("sw.js", "coord.json", "coordc.json", "carboncini.json"):
        if (site / "scorri" / f).exists():   # carboncini.json dal 5/12/2026
            shutil.copyfile(site / "scorri" / f, site / f)
    for pref in ("datis", "fotoa"):   # 7/12/2026: i file leggeri di Scorri (costruisci.py)
        for f in (site / "scorri").glob(pref + ".*.json"):
            shutil.copyfile(f, site / f.name)
    for f in [*(site / "scorri").glob("enp.*.js"), *(site / "scorri").glob("ach.*.js"), *(site / "scorri").glob("sagome.*.js")]:   # 29/12/2026: le frasi inglesi di Scorri e «Chiedi ad Ach»
        shutil.copyfile(f, site / f.name)
    scorri.write_text(AVANTI, encoding="utf-8")
    return n


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    scambia(sys.argv[1])
    print("radice: Scorri è la pagina principale; la guida classica non si pubblica più (/classica/ e filtri.html rimandano a Scorri)")
