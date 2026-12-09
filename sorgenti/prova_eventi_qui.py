#!/usr/bin/env python3
"""Prova del pulsante «Eventi qui» (29/11/2026). Controlla, senza rete:
  1. eventi-qui.json c'è, è JSON e ogni voce è [cartella, luogo, mostre, spettacoli] con almeno un evento;
  2. ogni id del file è una scheda che esiste (data/spec-*.txt o data/places-bologna.js);
  3. data/eventi-luoghi.json punta solo a schede che esistono;
  4. la pagina (index.html e sorgenti/template.html) ha il pulsante, la riga e l'icona, una volta sola.
Uso: python3 sorgenti/prova_eventi_qui.py   (esce con 1 se qualcosa non va)
"""
import json, os, re, sys, importlib.util
QUI = os.path.dirname(os.path.abspath(__file__)); CASA = os.path.dirname(QUI)
spec = importlib.util.spec_from_file_location("eq", os.path.join(QUI, "eventi_qui.py")); eq = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]]; spec.loader.exec_module(eq)
male = []
for _nome, _l, _s in (("visite.js", "visite", "v"), ("incontri.js", "incontri", "i"), ("serate.js", "serate", "k")):
    if (_nome, _l, _s) not in eq.SEZIONI: male.append(f"eventi_qui.py non legge {_nome}")   # 9/12/2026: visite guidate comprese
ids = {pid for v in eq.schede().values() for pid, _ in v}
f = os.path.join(CASA, "eventi-qui.json")
try:
    E = json.load(open(f, encoding="utf-8"))
except Exception as e:
    E = {}; male.append(f"eventi-qui.json non leggibile: {e}")
for pid, L in E.items():
    if pid not in ids: male.append(f"eventi-qui.json: scheda inesistente {pid}")
    for x in L:
        # 9/12/2026: tutte le città accese di Events (dati/citta_pubbliche.json) e il quinto elemento, la sezione principale
        # degli appuntamenti che non sono mostre (s spettacoli, v visite guidate, i incontri, k serate)
        if not (isinstance(x, list) and len(x) in (4, 5) and isinstance(x[1], str) and re.fullmatch(r"[a-z-]*", x[0])
                and x[2] + x[3] > 0 and (len(x) == 4 or (x[3] > 0 and x[4] in ("s", "v", "i", "k")))):
            male.append(f"eventi-qui.json: voce strana per {pid}: {x}")
M = json.load(open(os.path.join(QUI, "data", "eventi-luoghi.json"), encoding="utf-8"))
for k, v in M.items():
    if not k.startswith("_"):
        for pid in v:
            if pid not in ids: male.append(f"eventi-luoghi.json: «{k}» → scheda inesistente {pid}")
for p in (os.path.join(CASA, "index.html"), os.path.join(QUI, "template.html")):
    t = open(p, encoding="utf-8").read()
    for pezzo in ("function evqBtn(", "${evqBtn(p)}", "${evqRow(p)}", "const IC={cal:"):
        if t.count(pezzo) != 1: male.append(f"{os.path.relpath(p, CASA)}: «{pezzo}» c'è {t.count(pezzo)} volte")
    # 29/11/2026: dopo la pubblicazione delle 12:05 index.html aveva perso gli stili del pulsante tondo
    if ".sgb.evq .evqlogo{" not in t: male.append(f"{os.path.relpath(p, CASA)}: mancano gli stili del pulsante tondo")
    # 29/11/2026: gli stili stanno nel loro blocco: dentro quello della lingua (en-boot-css) en_build.py li cancellava
    if t.count('<style id="evq-css">') != 1: male.append(f"{os.path.relpath(p, CASA)}: blocco evq-css {t.count('<style id=\"evq-css\">')} volte")
    import re as _re
    for b in _re.findall(r'<style id="en-boot-css">(.*?)</style>', t, _re.S):
        if "evq" in b: male.append(f"{os.path.relpath(p, CASA)}: stili di «Eventi qui» dentro il blocco della lingua (li cancella en_build.py)")
# 29/11/2026 (Stefano: Palazzo Reale di Milano senza eventi): il pulsante anche nella Mappa e nelle pagine dei luoghi
for p in (os.path.join(CASA, "filtri.html"), os.path.join(QUI, "mappa_tpl.html")):
    t = open(p, encoding="utf-8").read()
    for pezzo in ("function evqAct(", '<div class="acts">${evqAct(d)}', ".act.evq{"):
        if t.count(pezzo) != 1: male.append(f"{os.path.relpath(p, CASA)}: «{pezzo}» c'è {t.count(pezzo)} volte")
    if t.count('<style id="evq-css">') != 1: male.append(f"{os.path.relpath(p, CASA)}: blocco evq-css mancante o doppio")
# 29/11/2026: nell'anteprima dei rami il sito sta in una sottocartella: niente indirizzo assoluto per eventi-qui.json
# 9/12/2026: il pulsante porta alla sezione principale (visite guidate comprese), non sempre a «Spettacoli»
for p in ("index.html", "filtri.html", "sorgenti/template.html", "sorgenti/mappa_tpl.html", "sorgenti/pagine.py"):
    if '(x[4]||"s")' not in open(os.path.join(CASA, p), encoding="utf-8").read():
        male.append(f"{p}: il pulsante «Eventi qui» non usa la sezione principale (x[4])")
for p in ("index.html", "filtri.html", "sorgenti/template.html", "sorgenti/mappa_tpl.html", "sorgenti/pagine.py"):
    if 'fetch("/eventi-qui.json"' in open(os.path.join(CASA, p), encoding="utf-8").read():
        male.append(f"{p}: eventi-qui.json con indirizzo assoluto (nell'anteprima il pulsante non compare)")
if 'EVQ_PAGINA.replace("__ID__"' not in open(os.path.join(QUI, "pagine.py"), encoding="utf-8").read():
    male.append("pagine.py: le pagine dei luoghi non hanno il pulsante «Eventi qui»")
for d in ("luogo", os.path.join("en", "luogo")):
    for pid in ("milano-mi--palazzo-reale", "bologna-bo--mambo"):
        f = os.path.join(CASA, d, pid, "index.html")
        if os.path.exists(f) and f'id="evq" data-id="{pid}"' not in open(f, encoding="utf-8").read():
            male.append(f"{os.path.relpath(f, CASA)}: manca il pulsante «Eventi qui»")
# link-da-fare.json (29/11/2026): la voce resta con la sua data, i luoghi di soli spettacoli non entrano,
# le voci degli altri link incrociati non si toccano
prima = [{"link": "events-places", "chiave": "Milano|X", "dal": "2026-11-01"}, {"link": "altro", "chiave": "z"}]
v = eq.voci_da_fare([("milano", "Milano", "X", 1, 0), ("milano", "Milano", "Y", 2, 1), ("bologna", "Bologna", "Teatro T", 0, 3)],
                    prima, "2026-11-29")
if [(x["chiave"], x["dal"], x["chat"]) for x in v] != [("Milano|X", "2026-11-01", "places"), ("Milano|Y", "2026-11-29", "places")]:
    male.append(f"voci_da_fare sbagliate: {v}")
if not v[1]["vedi"].startswith("https://achevents.com/milano/?luogo=Y"):
    male.append(f"voci_da_fare: indirizzo sbagliato {v[1]['vedi']}")
fd = os.path.join(CASA, "link-da-fare.json")
if os.path.exists(fd):
    try:
        for x in json.load(open(fd, encoding="utf-8"))["voci"]:
            if not all(isinstance(x.get(k), str) and x[k] for k in ("link", "chat", "cosa", "chiave", "dal")):
                male.append(f"link-da-fare.json: voce incompleta {x}")
    except Exception as e:
        male.append(f"link-da-fare.json non leggibile: {e}")
# 9/12/2026: i comuni scritti in Events col nome ISTAT trovano le schede di Places (Reggio nell'Emilia → Reggio Emilia)
_idx = eq.schede()
if "reggio-emilia-re--chiostri-di-san-pietro" not in eq.auto("Chiostri di San Pietro", _idx.get(eq.com_places("Reggio nell'Emilia"), [])):
    male.append("eventi_qui.py: «Reggio nell'Emilia» di Events non trova le schede di Reggio Emilia")
for k in M:
    if not k.startswith("_") and "|" not in k: male.append(f"eventi-luoghi.json: chiave senza «Comune|Luogo»: {k}")
print(f"prova eventi qui: {len(E)} schede con il pulsante, {len(male)} problemi")
for m in male[:30]: print("  -", m)
sys.exit(1 if male else 0)
