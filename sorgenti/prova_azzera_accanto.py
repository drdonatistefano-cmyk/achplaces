#!/usr/bin/env python3
"""Prova di sorgenti/grafica/azzera_accanto.py (Stefano 29/11/2026: «Azzera i filtri» accanto all'aggregatore, a sinistra,
in evidenza): il blocco c'è una volta sola in index.html e in template.html, è uguale a quello del programma, e mette
Azzera prima dell'aggregatore. Rilanciare il programma non cambia nulla."""
import os, sys, subprocess
QUI = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.dirname(QUI)
sys.path.insert(0, os.path.join(QUI, "grafica"))
import azzera_accanto as A
male = []
for p in A.PAGINE:
    t = open(p, encoding="utf-8").read()
    if t.count("<!--AZZERA-AGG-->") != 1: male.append(f"{os.path.relpath(p, CASA)}: blocco presente {t.count('<!--AZZERA-AGG-->')} volte")
    elif A.BLOCCO not in t: male.append(f"{os.path.relpath(p, CASA)}: blocco diverso da quello del programma (rilanciare azzera_accanto.py)")
c = A.CSS
if not (c.index(">#su{order:3}") < c.index(">#aggpm{order:4}")): male.append("Azzera non sta prima dell'aggregatore")
if "#2f7a5c" not in c: male.append("Azzera non è in evidenza (verde pieno)")
r = subprocess.run([sys.executable, os.path.join(QUI, "grafica", "azzera_accanto.py"), "--prova"], capture_output=True, text=True)
if "cambiato" in r.stdout: male.append("rilanciare il programma cambierebbe le pagine: " + r.stdout.strip())
print(f"prova azzera accanto: {len(male)} problemi")
for m in male: print("  -", m)
sys.exit(1 if male else 0)
