#!/usr/bin/env python3
"""Prova del sottofondo della Mappa nella Guida (29/11/2026, Stefano «velocizza il sito»): in index.html e template.html
il blocco premappa c'è una volta sola e parte solo dopo i colori delle foto (dopoFoto), non più a tempo fisso."""
import os, sys
CASA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
male = []
for p in ("index.html", "sorgenti/template.html"):
    t = open(os.path.join(CASA, p), encoding="utf-8").read()
    if t.count('<script id="premappa">') != 1: male.append(f"{p}: blocco premappa {t.count('<script id=\"premappa\">')} volte")
    if t.count("function dopoFoto(") != 1 or "setTimeout(function(){dopoFoto(0)},3000)" not in t:
        male.append(f"{p}: il sottofondo della Mappa non aspetta le foto")
    if "(window.requestIdleCallback||function(f){setTimeout(f,0)})(va)},3000)" in t:
        male.append(f"{p}: è tornato il sottofondo a tempo fisso (si divide la rete con le foto)")
print(f"prova premappa: {len(male)} problemi")
for m in male: print("  -", m)
sys.exit(1 if male else 0)
