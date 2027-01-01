#!/usr/bin/env python3
"""18/12/2026 (Stefano 11:42, «questa esce nella versione in inglese… fai una verifica dell'inglese di Places»).
Prova senza browser che la versione inglese non rimandi a pagine italiane e che le correzioni restino:
 1. Scorri: in inglese schede, comuni e regioni portano a /en/ (baseP); Chi siamo, Privacy e Sostenitori a /en/ (enInfo).
 2. scorri_en.json: «Provincia di X · Regione», «Città metropolitana…», «Circa N € (stima)», «Chiuso ora» tradotti.
 3. en_build.pulisci: «Emperor Tito» → «Emperor Titus», «Common on/in…» → «Town on/in…»; pagine_en.py le usa.
 4. info_en.py: le tre pagine inglesi si fanno dalle italiane senza testi italiani rimasti e con i collegamenti in /en/.
Uso: python3 sorgenti/scorri/prova_scorri_inglese.py
"""
import os, re, sys, json, subprocess, tempfile, shutil

QUI = os.path.dirname(os.path.abspath(__file__))
SORG = os.path.dirname(QUI)
RAD = os.path.dirname(SORG)
ok = tot = 0
def prova(nome, cond):
    global ok, tot
    tot += 1; ok += bool(cond)
    print(("ok  " if cond else "NO  ") + nome)

m = open(os.path.join(QUI, "modello.html"), encoding="utf-8").read()
prova("Scorri: baseP manda a /en/ in inglese", 'function baseP(){return window.ACH_LANG==="en"?"https://achplaces.com/en/"' in m)
prova("Scorri: schede e comuni usano baseP", 'baseP()+"luogo/"' in m and 'baseP()+"comune/"' in m)
prova("Scorri: regioni usano baseP", 'url:baseP()+(A.t==="v"?"provincia/"' in m and '"regione/"+A.k' in m)
prova("Scorri: piè di pagina e Sostenitori passano da enInfo", "PIEDE=enInfo(PIEDE)" in m and m.count('class="sostP') == 1 and "(chi-siamo|privacy|sostenitori)" in m)
prova("Scorri: nessun collegamento fisso a /luogo/ o /comune/ italiani",
      not re.search(r'"https://achplaces\.com/(luogo|comune|regione)/"', m))

E = json.load(open(os.path.join(QUI, "scorri_en.json"), encoding="utf-8"))
def tr(t):
    if t in E.get("D", {}): return E["D"][t]
    for a, b in E.get("PAT", []):
        x = re.match(a, t)
        if x: return re.sub(r"\$(\d)", lambda k: x[int(k[1])], b)
    return t
for it, en in [("Provincia di Bergamo · Lombardia", "Province of Bergamo · Lombardia"),
               ("Città metropolitana di Roma Capitale · Lazio", "Metropolitan City of Roma Capitale · Lazio"),
               ("Circa 12 € (stima)", "About 12 € (estimate)"), ("Chiuso ora", "Closed now"),
               ("Probabilmente gratis", "Probably free")]:
    prova(f"scorri_en: «{it}»", tr(it).startswith(en.split(" · ")[0]))

sys.path.insert(0, os.path.join(SORG, "traduci"))
import importlib.util
spec = importlib.util.spec_from_file_location("eb", os.path.join(SORG, "traduci", "en_build.py"))
src = open(os.path.join(SORG, "traduci", "en_build.py"), encoding="utf-8").read()
ns = {"re": re}
exec(src[src.index("CORREZIONI"):src.index("return t", src.index("def pulisci")) + len("return t")], ns)
prova("pulisci: Emperor Tito → Titus", ns["pulisci"]("built by Emperor Tito in 80 AD") == "built by Emperor Titus in 80 AD")
prova("pulisci: Common on the hills → Town on", ns["pulisci"]("Common on the hills of Langhe").startswith("Town on"))
prova("pulisci: «paese» non diventa «Country»", ns["pulisci"]("Country of the valley of Pescara") == "Village of the valley of Pescara")
prova("pulisci: il Comune come ufficio è «Town Hall»", ns["pulisci"]("(tel. Common 0941 793010)") == "(tel. Town Hall 0941 793010)")
prova("pulisci: «common» dentro la frase resta", ns["pulisci"]("A common sight") == "A common sight")
pe = open(os.path.join(SORG, "traduci", "pagine_en.py"), encoding="utf-8").read()
prova("pagine_en usa le stesse correzioni", "en_build.pulisci(MEM[k])" in pe)
prova("pagine_en chiama info_en", "import info_en" in pe)

# info_en su una copia minima fatta con pagine italiane finte (stessa forma delle vere)
d = tempfile.mkdtemp()
try:
    base = ('<!doctype html><html lang="it"><head><title>{t}</title><link rel="canonical" href="https://achplaces.com/{p}/">'
            '<link rel="stylesheet" href="../pagine.css"></head><body><header class="top"><nav class="guide" aria-label="Le guide di Ach">'
            '<a href="https://achevents.com">Eventi</a><a href="https://achdinners.com">Osterie</a><a class="torna" href="/">‹ Torna alla guida</a>'
            '</nav></header><main class="w">{c}</main><footer><p>Aggiornato il 2026-11-14 · <a href="/chi-siamo/">Chi siamo e come lavoriamo</a> · '
            '<a href="/privacy/">Privacy</a> · <a href="/sostenitori/">Sostenitori</a></p></footer></body></html>')
    pag = {"chi-siamo": ("Chi siamo e come lavoriamo | Ach's Places Guide", "<h1>Chi siamo e come lavoriamo</h1><h2>Contatti</h2>"),
           "privacy": ("Privacy | Ach's Places Guide", "<h1>Informativa sulla privacy</h1><p>I dati non sono venduti né ceduti a nessuno.</p>"),
           "sostenitori": ("I nostri sostenitori | Ach's Places Guide", '<h1>I nostri sostenitori</h1><p class="som">3 sostenitori</p>'
                           '<li><a class="nome" href="https://achplaces.com/#verbania-vb">Comune di Verbania</a><a class="sito" href="https://x.it/">Sito ↗</a></li>'
                           '<li><a class="nome" href="/luogo/a-b--c/">Museo</a></li>')}
    for p, (t, c) in pag.items():
        os.makedirs(os.path.join(d, p)); open(os.path.join(d, p, "index.html"), "w").write(base.format(t=t, p=p, c=c))
    r = subprocess.run([sys.executable, os.path.join(SORG, "traduci", "info_en.py"), d], capture_output=True, text=True)
    prova("info_en: le tre pagine si fanno", r.returncode == 0 and all(os.path.exists(os.path.join(d, "en", p, "index.html")) for p in pag))
    s = open(os.path.join(d, "en", "sostenitori", "index.html")).read()
    prova("info_en: sostenitori in inglese", "Our supporters" in s and "3 supporters" in s and "Website ↗" in s and 'lang="en"' in s)
    prova("info_en: collegamenti dei sostenitori in inglese", 'href="/?lang=en#verbania-vb"' in s and 'href="/en/luogo/a-b--c/"' in s)
    prova("info_en: piè di pagina verso /en/", 'href="/en/chi-siamo/"' in s and 'href="/en/privacy/"' in s and "Supporters</a>" in s)
    prova("info_en: niente Eventi/Osterie/Torna", not re.search(r">(Eventi|Osterie)<|Torna alla guida|Aggiornato", s))
    # una frase italiana nuova senza traduzione: la pagina non si scrive
    open(os.path.join(d, "privacy", "index.html"), "a").write("")
    h = open(os.path.join(d, "chi-siamo", "index.html")).read().replace("<h2>Contatti</h2>", "<h2>Contatti</h2><p>Seguici anche qui</p>")
    open(os.path.join(d, "chi-siamo", "index.html"), "w").write(h); shutil.rmtree(os.path.join(d, "en"))
    r = subprocess.run([sys.executable, os.path.join(SORG, "traduci", "info_en.py"), d], capture_output=True, text=True)
    prova("info_en: frase italiana nuova → pagina non scritta e avviso", r.returncode == 1 and not os.path.exists(os.path.join(d, "en", "chi-siamo", "index.html")))
finally:
    shutil.rmtree(d)

print(f"prova inglese di Places: {ok} su {tot} riuscite")
sys.exit(0 if ok == tot else 1)
