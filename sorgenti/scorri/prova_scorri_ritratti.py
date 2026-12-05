#!/usr/bin/env python3
"""Prova dei ritratti disegnati a mano in Scorri (Stefano 5/12/2026 09:17 «vai con i ritratti disegnati»).

Controlla:
- sorgenti/scorri/ritratti.json è quello che scrive ritratti_fonte.py (niente modifiche a mano) e scorri/ritratti.json
  è la sua copia compatta (costruisci.py);
- ogni ritratto è di un luogo che c'è nella guida e che NON ha una foto propria (solo quella del comune);
- ogni ritratto contiene solo tratti (<path>, <g> con rotate/translate), niente immagini, link, script o url esterni;
- radice.py porta ritratti.json alla radice e la memoria locale (sw.js) lo conserva;
- nel browser (telefono 390): la scheda di un luogo col ritratto mostra il ritratto, non specchiato; un luogo senza
  ritratto ha ancora il disegno per tipo; nessun errore.
Uso: python3 sorgenti/scorri/prova_scorri_ritratti.py
"""
import asyncio
import json
import pathlib
import re
import subprocess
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


# 1. il file dei ritratti è quello del programma
sorg = QUI / "ritratti.json"
prima = sorg.read_text(encoding="utf-8")
subprocess.run([sys.executable, str(QUI / "ritratti_fonte.py")], check=True, capture_output=True)
prova("ritratti.json uguale a quello che scrive ritratti_fonte.py", sorg.read_text(encoding="utf-8") == prima)
R = json.loads(prima)
prova("almeno 12 ritratti", len(R) >= 12)
pub = RADICE / "scorri" / "ritratti.json"
prova("scorri/ritratti.json c'è ed è la copia di quello dei sorgenti", pub.exists() and json.loads(pub.read_text(encoding="utf-8")) == R)

# 2. luoghi veri, senza foto propria
man = json.loads((RADICE / "manifest.json").read_text())
F = json.loads((RADICE / (man.get("fotom") or man["foto"])).read_text())
for k, v in R.items():
    prova(f"{k}: il luogo è nella guida", k in F)
    prova(f"{k}: il luogo non ha foto propria (altrimenti il ritratto non serve)", k in F and len(F[k].split(" ")) > 1)
    prova(f"{k}: ha la descrizione di cosa ritrae", bool(v.get("cosa")))

# 3. solo tratti
PERMESSO = re.compile(r'^(<path d="[MmLlHhVvQqTtAaZzCcSs0-9 .,\-]+"( opacity="[0-9.]+")?/>|<g transform="(rotate|translate)\([0-9 .\-]+\)">|</g>)+$')
for k, v in R.items():
    d = v["d"]
    prova(f"{k}: solo tratti (path e g)", bool(PERMESSO.match(d)))
    prova(f"{k}: nessun url, link o script", not re.search(r"url\(|href|script|<image|http", d, re.I))
    prova(f"{k}: tratto abbastanza ricco (almeno 8 elementi)", d.count("<path") >= 8)

# 4. radice e memoria locale
prova("radice.py porta ritratti.json alla radice", '"ritratti.json"' in (QUI / "radice.py").read_text(encoding="utf-8"))
prova("sw.js conserva ritratti.json", "ritratti\\.json" in (QUI / "sw.js").read_text(encoding="utf-8"))
mod = (QUI / "modello.html").read_text(encoding="utf-8")
prova("Scorri carica ritratti.json", 'fetch("ritratti.json")' in mod)
prova("un ritratto non si specchia", "sp=!rt&&" in mod)


# 5. nel browser
async def nel_browser():
    from playwright.async_api import async_playwright
    from prova_scorri_giro import dal_disco
    BASE = "http://prova.locale/scorri/index.html"
    con = next(iter(R))
    pezzo = re.search(r'd="([^"]{12})', R[con]["d"]).group(1)
    errori = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 390, "height": 844})
        await pg.route("**/*", dal_disco)
        pg.on("pageerror", lambda e: errori.append(str(e)))
        await pg.goto(BASE + "#luogo-" + con)
        await pg.wait_for_function("window.SCORRI&&window.SCORRI.V0&&window.SCORRI.V0()", timeout=40000)
        await pg.wait_for_timeout(2500)
        html = await pg.evaluate("Array.from(document.querySelectorAll('svg.dis')).map(function(s){return s.outerHTML}).join('\\n')")
        prova("la scheda del luogo mostra il ritratto", pezzo in html)
        prova("il ritratto non è specchiato", not re.search(r'transform="scale\(-1 1\)[^"]*">(?:(?!</svg>).)*' + re.escape(pezzo), html, re.S))
        await pg.screenshot(path="/tmp/prova-ritratto.png")
        # un luogo senza ritratto: disegno per tipo
        senza = next(i for i, v in F.items() if len(v.split(" ")) > 1 and i not in R and i.startswith("roma-rm--"))
        await pg.goto(BASE + "#luogo-" + senza)
        await pg.wait_for_timeout(3500)
        html2 = await pg.evaluate("Array.from(document.querySelectorAll('svg.dis')).map(function(s){return s.outerHTML}).join('')")
        prova("un luogo senza ritratto ha ancora il disegno per tipo", "<svg" in html2 and pezzo not in html2)
        await b.close()
    prova("nessun errore nella pagina: " + "; ".join(errori[:2]), not errori)

asyncio.run(nel_browser())
print(f"prova ritratti Scorri: {fatte - fallite} su {fatte} riuscite")
sys.exit(1 if fallite else 0)
