#!/usr/bin/env python3
"""Prova dei carboncini artistici in Scorri (Stefano 5/12/2026 10:00 «esteticamente gradevole… affini al luogo», 10:54 «procedi»).

Controlla:
- sorgenti/scorri/carboncini.json e la copia scorri/carboncini.json sono uguali; ogni luogo dell'elenco ha c/<luogo>.webp e
  una foto propria (non quella del comune), e ogni c/*.webp è nell'elenco;
- radice.py porta carboncini.json alla radice, la memoria locale lo aggiorna e conserva c/*.webp;
- nel browser (telefono 390): la scheda di scorrimento di un luogo col carboncino usa <img class="schizzo carb"> con
  ../c/<luogo>.webp; un luogo con foto propria ma senza carboncino ha ancora lo schizzo fatto nel telefono; nessun errore.
Uso: python3 sorgenti/scorri/prova_scorri_carboncini.py
"""
import asyncio
import json
import pathlib
import sys

QUI = pathlib.Path(__file__).resolve().parent
RADICE = QUI.parent.parent
sys.path.insert(0, str(QUI))
fatte = fallite = 0


def prova(nome, cond):
    global fatte, fallite
    fatte += 1
    if not cond:
        fallite += 1
        print("FALLITA:", nome)


E = json.loads((QUI / "carboncini.json").read_text())
pub = RADICE / "scorri" / "carboncini.json"
prova("scorri/carboncini.json è la copia di quello dei sorgenti", pub.exists() and json.loads(pub.read_text()) == E)
prova("almeno 100 carboncini", len(E) >= 100)
man = json.loads((RADICE / "manifest.json").read_text())
F = json.loads((RADICE / man["fotom"]).read_text())
for k in E:
    prova(f"{k}: c/{k}.webp c'è", (RADICE / "c" / (k + ".webp")).exists())
    prova(f"{k}: ha una foto propria", k in F and len(F[k].split(" ")) == 1)
fuori = [f.stem for f in (RADICE / "c").glob("*.webp") if f.stem not in set(E)]
prova("ogni c/*.webp è nell'elenco: " + ", ".join(fuori[:3]), not fuori)
prova("radice.py porta carboncini.json", '"carboncini.json"' in (QUI / "radice.py").read_text())
sw = (QUI / "sw.js").read_text()
prova("sw.js aggiorna carboncini.json e conserva c/*.webp", "carboncini\\.json" in sw and "\\/c\\/" in sw)


async def nel_browser():
    from playwright.async_api import async_playwright
    from prova_scorri_giro import dal_disco
    BASE = "http://prova.locale/scorri/index.html"
    errori = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 390, "height": 844})
        await pg.route("**/*", dal_disco)
        pg.on("pageerror", lambda e: errori.append(str(e)))
        await pg.goto(BASE)
        await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
        await pg.wait_for_timeout(1500)
        n = await pg.evaluate("Object.keys(SCORRI.CARB()).length")
        prova(f"Scorri ha caricato l'elenco dei carboncini ({n})", n == len(E))
        h = await pg.evaluate(f"SCORRI.cartaDi({E[0]!r})")
        prova("la scheda di scorrimento usa il carboncino", f'class="schizzo carb"' in h and f"../c/{E[0]}.webp" in h)
        prova("niente schizzo nel telefono dove c'è il carboncino", "canvas" not in h.split('class="testo"')[0])
        altro = next((k for k, v in F.items() if len(v.split(" ")) == 1 and k not in set(E) and "--chiesa" in k), None)
        h2 = await pg.evaluate(f"SCORRI.cartaDi({altro!r})")
        prova("un luogo senza carboncino ha ancora lo schizzo dal telefono", "canvas" in h2 or "svg" in h2)
        await b.close()
    prova("nessun errore nella pagina: " + "; ".join(errori[:2]), not errori)

asyncio.run(nel_browser())
print(f"prova carboncini Scorri: {fatte - fallite} su {fatte} riuscite")
sys.exit(1 if fallite else 0)
