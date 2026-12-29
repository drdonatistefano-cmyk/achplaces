#!/usr/bin/env python3
"""Prova di pagine_metodo.py (9/12/2026: Metodo e Archivio fonti escono dalla guida classica e diventano /metodo/ e /fonti/).
Rifà le due pagine in una cartella temporanea e controlla: testo di Metodo uguale a quello della guida, tabelle piene,
tutti gli enti dell'archivio (nazionali, regionali, da consultare), filtri, lingua inglese, link giusti.
Uso: python3 sorgenti/prova_pagine_metodo.py   (esce con 1 se qualcosa non va)
"""
import json, pathlib, re, shutil, sys, tempfile
QUI = pathlib.Path(__file__).resolve().parent
CASA = QUI.parent
sys.path.insert(0, str(QUI))
import pagine_metodo as PM
male = []
d = pathlib.Path(tempfile.mkdtemp(prefix="metodo-"))
try:
    for f in ("index.html", "manifest.json"):
        shutil.copyfile(CASA / f, d / f)
    man = json.loads((CASA / "manifest.json").read_text())
    for k in ("meta", "fonti", "foto"):
        shutil.copyfile(CASA / man[k], d / man[k])
    PM.RADICE = d
    PM.main()
    m = (d / "metodo" / "index.html").read_text(encoding="utf-8")
    f = (d / "fonti" / "index.html").read_text(encoding="utf-8")
    g = (CASA / "index.html").read_text(encoding="utf-8")
    a = g.find('id="view-metodo"'); corpo = g[g.index(">", a) + 1:g.find("</section>", a)]
    for frase in re.findall(r"<p>([^<]{60,200})", corpo)[:12]:
        if frase not in m: male.append(f"metodo: manca una frase della guida: {frase[:60]}…")
    if m.count("<tr>") < 30: male.append(f"metodo: tabelle quasi vuote ({m.count('<tr>')} righe)")
    if '<h1 id="m-title">Metodo e regole</h1>' not in m: male.append("metodo: titolo")
    F = json.loads((CASA / man["fonti"]).read_text(encoding="utf-8"))
    attesi = len(F["naz"]) + sum(len(L) for L in F["reg"].values()) + len(F["lav"])
    if len(re.findall(r'<p(?: data-t="[a-z]*")?><a href="http', f)) != attesi: male.append(f"fonti: {len(re.findall(r'<p(?: data-t="[a-z]*")?><a href="http', f))} enti invece di {attesi}")
    if f.count('<details class="fsec" data-r="') != len(F["reg"]) + (1 if F["lav"] else 0): male.append("fonti: regioni mancanti")
    for x in ('id="srcq"', 'id="srcr"', 'id="srct"', "q.oninput=r.onchange=t.onchange=va"):
        if x not in f: male.append(f"fonti: manca il filtro {x}")
    for nome, t in (("metodo", m), ("fonti", f)):
        if 'id="en-boot"' not in t or "ACH_EN_PIU" not in t: male.append(f"{nome}: manca la lingua inglese")
        if 's.src="../en.' not in t: male.append(f"{nome}: il motore inglese non è in «../»")
        if f'<link rel="canonical" href="https://achplaces.com/{nome}/">' not in t: male.append(f"{nome}: indirizzo canonico")
        if "goatcounter" not in t: male.append(f"{nome}: contatore delle visite")
        if 'href="chi-siamo/"' in t or "/classica/" in t or "#metodo" in t: male.append(f"{nome}: link vecchi (relativi o alla classica)")
    # 10/12/2026: pagina «Manda una foto» (mail già pronta con la frase della licenza, link nel piede di tutte le pagine)
    mf = (d / "manda-una-foto" / "index.html").read_text(encoding="utf-8")
    if "mailto:redazione@achplaces.com?subject=" not in mf or "CC%20BY-SA%204.0" not in mf:
        male.append("manda-una-foto: manca la mail già pronta con la licenza")
    if not re.search(r"<b>[\d.]+</b> non hanno ancora una foto propria", mf): male.append("manda-una-foto: manca il numero dei luoghi senza foto")
    for nome, t in (("metodo", m), ("fonti", f), ("manda-una-foto", mf)):
        if 'href="/manda-una-foto/"' not in t: male.append(f"{nome}: il piede non porta a Manda una foto")
    if '<link rel="canonical" href="https://achplaces.com/manda-una-foto/">' not in mf or 'id="en-boot"' not in mf:
        male.append("manda-una-foto: indirizzo canonico o lingua inglese")
    # 16/12/2026 (Cobra: pagina oltre 400 KB): righe senza data-q e senza rel ripetuti, ricerca dal testo della riga
    if "data-q=" in f or 'rel="noopener"' in f: male.append("fonti: tornati data-q o rel ripetuti su ogni riga (pagina pesante)")
    if len(f.encode()) > 650_000: male.append(f"fonti: pagina di {len(f.encode()) // 1000} KB (era 541 KB dopo l'alleggerimento)")
    if "a.hostname" not in f or "x.parentNode.dataset.t" not in f: male.append("fonti: la ricerca non legge nome, dominio e tipo dalla riga")
    # 26/12/2026: la ✕ per uscire aveva perso lo stile, scritto a mano in pagine.css e non nel programma
    for dove in ("pagine.css", "sorgenti/pagine.py"):
        if ".chiudi{position:fixed" not in (CASA / dove).read_text(encoding="utf-8"): male.append(f"{dove}: manca lo stile della ✕ per uscire")
finally:
    shutil.rmtree(d, ignore_errors=True)
print(f"prova pagine Metodo e Fonti: {len(male)} problemi")
for x in male: print("  -", x)
sys.exit(1 if male else 0)
