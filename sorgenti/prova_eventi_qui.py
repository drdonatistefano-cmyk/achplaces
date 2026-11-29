#!/usr/bin/env python3
"""Prova del pulsante «Eventi qui» (29/11/2026). Controlla, senza rete:
  1. eventi-qui.json c'è, è JSON e ogni voce è [cartella, luogo, mostre, spettacoli] con almeno un evento;
  2. ogni id del file è una scheda che esiste (data/spec-*.txt o data/places-bologna.js);
  3. data/eventi-luoghi.json punta solo a schede che esistono;
  4. la pagina (index.html e sorgenti/template.html) ha il pulsante, la riga e l'icona, una volta sola.
Uso: python3 sorgenti/prova_eventi_qui.py   (esce con 1 se qualcosa non va)
"""
import json, os, sys, importlib.util
QUI = os.path.dirname(os.path.abspath(__file__)); CASA = os.path.dirname(QUI)
spec = importlib.util.spec_from_file_location("eq", os.path.join(QUI, "eventi_qui.py")); eq = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]]; spec.loader.exec_module(eq)
male = []
ids = {pid for v in eq.schede().values() for pid, _ in v}
f = os.path.join(CASA, "eventi-qui.json")
try:
    E = json.load(open(f, encoding="utf-8"))
except Exception as e:
    E = {}; male.append(f"eventi-qui.json non leggibile: {e}")
for pid, L in E.items():
    if pid not in ids: male.append(f"eventi-qui.json: scheda inesistente {pid}")
    for x in L:
        if not (isinstance(x, list) and len(x) == 4 and isinstance(x[1], str) and x[0] in eq.CITTA and x[2] + x[3] > 0):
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
print(f"prova eventi qui: {len(E)} schede con il pulsante, {len(male)} problemi")
for m in male[:30]: print("  -", m)
sys.exit(1 if male else 0)
