#!/usr/bin/env python3
"""Scorri diventa la pagina principale di achplaces.com (Stefano 3/12/2026 20:50: «Scorri deve diventare il sito
principale e l'altro lo possiamo cancellare o archiviare precauzionalmente»).

Non cambia niente nel repository: i programmi di ogni giorno continuano a scrivere index.html (la guida «classica»)
e scorri/index.html (costruisci.py). Questo programma gira SOLO sulla copia che si pubblica (pubblica.yml, cartella
_site) e scambia le pagine:
  - _site/index.html          ← Scorri, con titolo, descrizione, anteprima e contatore delle visite della guida,
                                 indicizzabile (niente noindex);
  - _site/classica/index.html ← la guida di prima, archiviata (noindex), uguale a com'era: <base href="/"> perché i suoi
                                 file restano alla radice; i suoi link interni «#comune» restano dentro /classica/;
  - _site/scorri/index.html   ← rimanda alla pagina principale (stesso #comune o #luogo-ID);
  - _site/sw.js e _site/coord.json ← quelli di Scorri (la memoria locale serve tutto il sito).
Chi arriva in inglese (scelta salvata, ?lang=en, telefono senza italiano) va alla guida classica, che è tradotta;
così anche i vecchi link #metodo e #fonti. I programmi automatici e i motori di ricerca vedono Scorri.

Uso: python3 sorgenti/scorri/radice.py _site       Prova: python3 sorgenti/scorri/prova_radice.py
Per tornare indietro basta togliere la riga che lo chiama in .github/workflows/pubblica.yml.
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


# Prima di tutto il resto: inglese e vecchi indirizzi della guida → guida classica (stesso ?… e #…).
SMISTA = """<script>/* radice.py: chi vuole l'inglese e i vecchi #metodo/#fonti vanno alla guida classica (tradotta) */
(function(){try{var L=null;try{L=localStorage.getItem("lang")}catch(e){}
var q=location.search.match(/[?&]lang=(it|en)\\b/);if(q){L=q[1];try{localStorage.setItem("lang",L)}catch(e){}}
if(L!=="it"&&L!=="en"&&(navigator.webdriver||/bot|crawl|spider|slurp|lighthouse/i.test(navigator.userAgent||"")))L="it";
if(L!=="it"&&L!=="en"){var ls=navigator.languages&&navigator.languages.length?navigator.languages:[navigator.language||"it"];L="en";
  for(var i=0;i<ls.length;i++)if(/^it\\b/i.test(ls[i]||"")){L="it";break}}
var h=location.hash;if(L==="en"||h==="#metodo"||h==="#fonti")location.replace("/classica/"+location.search+h)}catch(e){}})();</script>"""

# Nella guida classica: la sua <base href="/"> farebbe uscire i link «#comune» verso la pagina principale.
RESTA_QUI = """<script>/* radice.py: con <base href="/"> i link e gli indirizzi «#…» restano in /classica/ */
(function(){var P=location.pathname;function fix(u){return typeof u==="string"&&u.charAt(0)==="#"?P+location.search+u:u}
["pushState","replaceState"].forEach(function(n){var f=history[n];history[n]=function(s,t,u){return f.call(history,s,t,fix(u))}});
document.addEventListener("click",function(e){var a=e.target&&e.target.closest&&e.target.closest("a[href^='#']");
  if(!a||e.defaultPrevented||a.target)return;var h=a.getAttribute("href");e.preventDefault();if(h==="#"){return}
  if(location.hash!==h)location.hash=h.slice(1);else window.dispatchEvent(new HashChangeEvent("hashchange"))},true)})();</script>"""

AVANTI = """<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<link rel="canonical" href="https://achplaces.com/"><title>Ach's Places</title>
<script>location.replace("/"+location.search+location.hash)</script></head>
<body><p><a href="/">Ach's Places</a></p></body></html>
"""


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

    # 1. la guida classica, archiviata
    cl = guida.replace("<head>", '<head>\n<base href="/">\n<meta name="robots" content="noindex">\n' + RESTA_QUI, 1)
    (site / "classica").mkdir(exist_ok=True)
    (site / "classica" / "index.html").write_text(cl, encoding="utf-8")

    # 2. Scorri alla radice: testata della guida al posto di quella del prototipo
    n = re.sub(r'<meta name="robots" content="noindex[^"]*">\n?', "", nuovo, count=1)
    n = re.sub(r"<title>.*?</title>", "", n, count=1, flags=re.S)
    n = n.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + SEGNO + "\n" + SMISTA + "\n" + testa, 1)
    n = n.replace("</head>", conta + "\n" + elenco_dati(site) + "\n</head>", 1)
    if 'name="robots"' in n or "noindex" in n[:n.index("</head>")]:
        raise SystemExit("radice: è rimasto un noindex nella nuova pagina principale")
    radice.write_text(n, encoding="utf-8")

    # 3. memoria locale e posizioni della mappa alla radice; /scorri/ rimanda alla pagina principale
    for f in ("sw.js", "coord.json", "carboncini.json"):
        if (site / "scorri" / f).exists():   # carboncini.json dal 5/12/2026
            shutil.copyfile(site / "scorri" / f, site / f)
    for pref in ("datis", "fotoa"):   # 7/12/2026: i file leggeri di Scorri (costruisci.py)
        for f in (site / "scorri").glob(pref + ".*.json"):
            shutil.copyfile(f, site / f.name)
    scorri.write_text(AVANTI, encoding="utf-8")
    return n, cl


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    scambia(sys.argv[1])
    print("radice: Scorri è la pagina principale; la guida di prima è in /classica/")
