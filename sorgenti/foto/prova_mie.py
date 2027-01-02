#!/usr/bin/env python3
"""Prova di mie.py: la foto di Stefano prende il posto di quella di prima, le altre restano, una seconda passata non cambia niente; e nella guida vera ogni foto di mie/ è quella mostrata."""
import json, os, subprocess, sys, tempfile
from PIL import Image
QUI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(QUI)); male = 0


def prova(n, ok):
    global male; male += not ok; print("OK  " if ok else "MALE", n)


with tempfile.TemporaryDirectory() as t:
    os.makedirs(t + "/sorgenti/foto/mie"); os.makedirs(t + "/f"); Image.new("RGB", (900, 600), (10, 120, 200)).save(t + "/sorgenti/foto/mie/aa-bo--uno.webp")
    json.dump({"aa-bo--uno": ["bo", "Tizio", "CC0", "u", "#112233"], "aa-bo--due": ["bo", "Caio", "CC0", "u", "#112233"]}, open(t + "/foto.0.json", "w")); json.dump({"foto": "foto.0.json"}, open(t + "/manifest.json", "w"))
    fa = lambda: subprocess.run([sys.executable, QUI + "/mie.py"], cwd=t, capture_output=True, text=True).stdout
    fa(); m = json.load(open(t + "/manifest.json"))["foto"]; F = json.load(open(t + "/" + m))
    prova("la foto è la sua, le altre restano", F["aa-bo--uno"][1] == "Ach's Places" and F["aa-bo--due"][1] == "Caio")
    prova("misure giuste", Image.open(t + "/f/aa-bo--uno.webp").size == (168, 168) and Image.open(t + "/g/aa-bo--uno.webp").size == (500, 333))
    prova("rilanciato non cambia niente", "messe: 0" in fa() and json.load(open(t + "/manifest.json"))["foto"] == m)
F = json.load(open(os.path.join(R, json.load(open(R + "/manifest.json"))["foto"]))); M = [f[:-5] for f in os.listdir(QUI + "/mie") if f.endswith(".webp")]; C = json.load(open(R + "/sorgenti/data/coord-luoghi.json"))
prova("nella guida si vedono le foto di Stefano", all(F.get(p, [0, 0])[1] == "Ach's Places" and os.path.exists(f"{R}/g/{p}.webp") for p in M)); prova("ogni foto è di un luogo della guida", all(p in C for p in M))
sys.exit(1 if male else 0)
