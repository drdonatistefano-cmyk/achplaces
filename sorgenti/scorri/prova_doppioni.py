#!/usr/bin/env python3
"""Prova di sorgenti/doppioni.py: riconosce un doppione finto, lascia stare due luoghi diversi, e la guida vera non ne ha."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import doppioni as D

T = """@ Alfa | 1 | BO | x |
- Lago Azzurro | natura/Laghi e fiumi | mid | v | free | Un lago vulcanico tra i boschi di faggio, con canoe e aironi. | In barca. | Alfa | src=a^b
- Museo della Seta | musei/Tematici | mid | i | free | Telai e bachi da seta in un vecchio opificio. | I telai. | Alfa | src=a^b
@ Beta | 2 | BO | x |
- Lago Azzurro | natura/Laghi e fiumi | mid | v | free | Specchio di acqua dolce. | Una gita. | Beta | src=a^b
- Torre dei Corvi | storia/Torri | mid | v | free | Torre quadrata del Trecento sopra il paese. | La vista. | Beta | src=a^b
"""
P = {"alfa-bo--lago-azzurro": [44.5, 11.3, "o"], "beta-bo--lago-azzurro": [44.55, 11.35, "o"],
     "alfa-bo--museo-della-seta": [44.5, 11.3, "o"], "beta-bo--torre-dei-corvi": [44.55, 11.35, "o"]}
c = [x[1:] for x in D.coppie(D.leggi([T], P))]
ok = True
for nome, v in (("lo stesso lago in due comuni è un doppione", ("alfa-bo--lago-azzurro", "beta-bo--lago-azzurro") in c),
                ("luoghi diversi non sono segnalati", len(c) == 1),
                ("nessun doppione nella guida", D.main() == 0)):
    print("OK  " if v else "MALE", nome)
    ok &= v
sys.exit(0 if ok else 1)
