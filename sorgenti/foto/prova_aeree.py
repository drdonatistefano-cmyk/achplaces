#!/usr/bin/env python3
"""Prova delle foto dall'alto (27/12/2026): quanto terreno si vede, dove cade il centro, niente posto a una foto vera, rilancio senza
doppioni, sigillo solo col punto preciso. Senza rete. uso: python3 sorgenti/foto/prova_aeree.py"""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_aeree as A, integra_aeree as I
from PIL import Image
KO = []
def prova(t, ok): print(("ok " if ok else "NO ") + t); KO.extend([] if ok else [t])
for n, m in (("Chiesa di Santa Maria sopra Monte Mirteto", 230), ("Museo del parco", 230), ("Lago di Barrea", 1200), ("Sentiero degli gnomi", 1200), ("Castello di Camino", 420), ("Borgo di Arcera", 420), ("Terrazza", 230)): prova(f"{n}: {m} m", A.metri(n) == m)
x, y = A.pixel(41.89, 12.49, 18); prova("tessera di Roma giusta (livello 18)", (int(x // 256), int(y // 256)) == (140166, 97439) or abs(x / 256 - (12.49 + 180) / 360 * 2 ** 18) < 1e-6)
prova("livello mai oltre 18", all(A.zoom(la, m) <= 18 for la in (36, 46) for m in (100, 230, 1200)))
A.tessera = lambda a, z, i, j: None if a == 2024 else Image.new("RGBA", (256, 256), (10, 120, 30, 255))
im, anno, z = A.ritaglio(43.0, 12.0, 230); prova("volo mancante: si passa al precedente", anno == 2023 and im.size == (A.L, A.A))
A.tessera = lambda a, z, i, j: Image.new("RGBA", (256, 256), (0, 0, 0, 0)); prova("tessere vuote: nessuna foto", A.ritaglio(43.0, 12.0, 230)[0] is None)
d = tempfile.mkdtemp(); os.chdir(d); os.makedirs("f"); os.makedirs("r/f"); Q = ["a-bo--x", "a-bo--y", "a-bo--z", "a-bo--k"]
for q in Q: Image.new("RGB", (500, 334), (30, 90, 40)).save(f"r/f/{q}.webp")
json.dump({q: dict(anno=2023, m=230, z=18, **({"zona": 1} if q == Q[3] else {})) for q in Q}, open("r/info.json", "w"))
json.dump({Q[0]: ["bo", "Tizio", "CC0", "https://commons.wikimedia.org/wiki/File:A.jpg", "#112233"], Q[1]: ["bo", "Caio", "CC0", "u", "#112233", "@037001", "A"]}, open("foto.0.json", "w")); json.dump({"foto": "foto.0.json"}, open("manifest.json", "w")); json.dump([Q[2]], open("via.json", "w"))
I.main(["r", "--scarta", "via.json"]); F = json.load(open(json.load(open("manifest.json"))["foto"]))
prova("la foto vera resta", F[Q[0]][1] == "Tizio"); prova("al posto di quella del comune", I.aerea(F[Q[1]]) and "AGEA" in F[Q[1]][1] and F[Q[1]][2] == "CC BY 4.0"); prova("le scartate non entrano", Q[2] not in F)
c = lambda q: Image.open(f"g/{q}.webp").convert("RGB").getpixel((235, 167)); prova("sigillo verde solo col punto preciso", 35 < c(Q[1])[0] < 75 and 105 < c(Q[1])[1] < 140 and 75 < c(Q[1])[2] < 110 and max(c(Q[3])) < 100 and "la zona" in F[Q[3]][1])
n = json.load(open("manifest.json"))["foto"]; I.main(["r", "--scarta", "via.json"]); prova("rilancio: niente cambia", json.load(open("manifest.json"))["foto"] == n)
print("prova_aeree:", "FALLITA" if KO else "tutto a posto"); sys.exit(bool(KO))
