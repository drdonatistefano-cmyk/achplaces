#!/usr/bin/env python3
"""Prova del tondo EN di Scorri (9/12/2026, Stefano: «Non vedo il tasto traduci in inglese nel sito»). Senza rete:
  1. modello.html e scorri/index.html hanno il tondo EN una volta sola, dopo Dishes, con link relativo «../?lang=en»
     (sul sito Scorri è la pagina principale e radice.py manda chi chiede l'inglese alla guida tradotta in /classica/;
     nell'anteprima dei rami porta alla guida tradotta della stessa cartella);
  2. nella guida tradotta il pulsante IT da /classica/ torna alla pagina principale (en_build.py, index.html, filtri.html);
  3. radice.py smista ancora ?lang=en verso /classica/.
Uso: python3 sorgenti/scorri/prova_scorri_lingua.py   (esce con 1 se qualcosa non va)
"""
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__)); CASA = os.path.dirname(os.path.dirname(QUI))
male = []
TONDO = '<a class="tondo lingua" id="langbtn" href="../?lang=en"'
for p in ("sorgenti/scorri/modello.html", "scorri/index.html"):
    t = open(os.path.join(CASA, p), encoding="utf-8").read()
    if t.count(TONDO) != 1: male.append(f"{p}: tondo EN presente {t.count(TONDO)} volte")
    elif t.find("<span>Dishes</span></a>") > t.find(TONDO): male.append(f"{p}: il tondo EN non viene dopo Dishes")
    if t.count('id="langbtn"') != 1: male.append(f"{p}: id langbtn {t.count('id=\"langbtn\"')} volte")
RITORNO = 'if(n==="it"&&location.pathname.indexOf("/classica/")===0)u="/";'
for p in ("sorgenti/traduci/en_build.py", "index.html", "filtri.html"):
    if open(os.path.join(CASA, p), encoding="utf-8").read().count(RITORNO) != 1:
        male.append(f"{p}: il pulsante IT della guida tradotta non torna alla pagina principale")
r = open(os.path.join(QUI, "radice.py"), encoding="utf-8").read()
if 'if(L==="en"' not in r or 'location.replace("/classica/"' not in r:
    male.append("radice.py: chi chiede l'inglese non va più alla guida tradotta")
print(f"prova tondo EN di Scorri: {len(male)} problemi")
for m in male: print("  -", m)
sys.exit(1 if male else 0)
