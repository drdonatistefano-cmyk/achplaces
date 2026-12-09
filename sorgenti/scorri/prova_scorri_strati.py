#!/usr/bin/env python3
"""Prova della leggerezza grafica di Scorri (9/12/2026 21:18, Stefano: «è molto lento. Fa scatti, controscatti, non si apre»).
Misurato su un telefono simulato: con le carte aperte il browser teneva 42 strati grafici per 125 milioni di pixel.
Controlla che restino le tre correzioni: l'elenco dietro le carte non si disegna (body.inscorri, tolto in chiudiScorri),
solo la carta visibile ha lo sfondo pronto per muoversi, l'alone sfocato si sfoca piccolo e si ingrandisce.
Uso: python3 sorgenti/scorri/prova_scorri_strati.py   (esce con 1 se qualcosa non va)"""
import os, re, sys
CASA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
male = []
for p in ("sorgenti/scorri/modello.html", "scorri/index.html"):
    t = open(os.path.join(CASA, p), encoding="utf-8").read()
    if "body.inscorri #vista" not in t: male.append(f"{p}: l'elenco dietro le carte si disegna ancora")
    if not re.search(r'V\.hidden=false;document\.body\.classList\.add\("inscorri"\)', t): male.append(f"{p}: vistaScorri non segna body.inscorri")
    if 'function chiudiScorri(){var V=document.getElementById("schermo");document.body.classList.remove("inscorri")' not in t:
        male.append(f"{p}: chiudiScorri non toglie body.inscorri (l'elenco resterebbe invisibile)")
    if ".sfondo{will-change:auto}.carta.viva .sfondo{will-change:transform}" not in t: male.append(f"{p}: tutte le carte tengono lo sfondo pronto")
    if "transform:scale(8);transform-origin:0 0;filter:blur(3.75px)" not in t: male.append(f"{p}: alone sfocato a grandezza piena")
print(f"prova strati grafici di Scorri: {len(male)} problemi")
for x in male: print("  -", x)
sys.exit(1 if male else 0)
