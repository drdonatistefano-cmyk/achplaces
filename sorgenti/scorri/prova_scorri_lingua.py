#!/usr/bin/env python3
"""Prova della lingua di Scorri. Senza rete.
9/12/2026 14:48 (Stefano: «Non vedo il tasto traduci in inglese nel sito») e 16:43 («La guida classica la devi cancellare
definitivamente … Scorri diventa la guida classica»): l'inglese sta in Scorri stessa, non più nella guida classica.
  1. modello.html e scorri/index.html: il tondo EN una volta sola, dopo Dishes, che cambia lingua sulla stessa pagina
     (?lang=en / ?lang=it), senza lo stile del pulsante della guida;
  2. scorri/index.html: lo script della lingua della guida (en-boot, con i file inglesi in «../», tutti esistenti) e le
     frasi di Scorri (ACH_EN_PIU da scorri_en.json, con le espressioni valide);
  3. il motore (en_motore.js) legge ACH_EN_PIU; nessun pezzo della lingua manda più alla /classica/.
Uso: python3 sorgenti/scorri/prova_scorri_lingua.py   (esce con 1 se qualcosa non va)
"""
import json, os, re, sys
QUI = os.path.dirname(os.path.abspath(__file__)); CASA = os.path.dirname(os.path.dirname(QUI))
male = []
TONDO = '<a class="tondo lingua" id="langbtn" data-noen href="?lang=en"'
for p in ("sorgenti/scorri/modello.html", "scorri/index.html"):
    t = open(os.path.join(CASA, p), encoding="utf-8").read()
    if t.count(TONDO) != 1: male.append(f"{p}: tondo EN presente {t.count(TONDO)} volte")
    elif t.find("<span>Dishes</span></a>") > t.find(TONDO): male.append(f"{p}: il tondo EN non viene dopo Dishes")
    if 'location.pathname+"?lang="+n+location.hash' not in t: male.append(f"{p}: il tondo non cambia lingua sulla stessa pagina")
    if "a.tondo#langbtn{" not in t: male.append(f"{p}: manca lo stile che protegge il tondo da quello del pulsante della guida")
s = open(os.path.join(CASA, "scorri/index.html"), encoding="utf-8").read()
# 15/12/2026: fra ACH_EN_MAN e il nome del motore c'è la funzione che riprova il download se cade (en_build.py, BOOT)
m = re.search(r'window\.ACH_EN_MAN=(\{.*?\});[^<]*?s\.src="\.\./(en\.[0-9a-f]{10}\.js)"', s)
if m and "s.onerror" not in s[m.end():m.end() + 300]: male.append("scorri/index.html: il motore inglese non riprova se il download cade")
if not m: male.append("scorri/index.html: manca lo script della lingua della guida con i file in «../»")
else:
    d = json.loads(m.group(1)); nomi = [m.group(2), d["ui"]] + list(d["det"].values())
    manca = [n for n in nomi if not os.path.exists(os.path.join(CASA, n.replace("../", "")))]
    if manca: male.append(f"scorri/index.html: file inglesi che non esistono: {manca[:3]}")
    if len(d["det"]) < 100: male.append(f"scorri/index.html: traduzioni di solo {len(d['det'])} province")
enp = re.findall(r'"(enp\.[0-9a-f]{10}\.js)"', s)   # 29/12/2026: le frasi inglesi stanno in un file a parte, chiesto solo in inglese
enpf = os.path.join(CASA, "scorri", enp[0]) if len(enp) == 1 else ""
p = re.search(r"window\.ACH_EN_PIU=(\{.*\});$", open(enpf, encoding="utf-8").read()) if os.path.exists(enpf) else None
if not p: male.append("scorri/index.html: mancano le frasi di Scorri (ACH_EN_PIU)")
else:
    piu = json.loads(p.group(1))
    if len(piu.get("D", {})) < 50: male.append("ACH_EN_PIU: meno di 50 frasi")
    for e, _ in piu.get("PAT", []):
        try: re.compile(e)
        except re.error: male.append(f"ACH_EN_PIU: espressione sbagliata {e}")
if "W.ACH_EN_PIU" not in open(os.path.join(CASA, "sorgenti/traduci/en_motore.js"), encoding="utf-8").read():
    male.append("en_motore.js non legge ACH_EN_PIU")
for f in ("sorgenti/traduci/en_build.py", "index.html", "filtri.html", "scorri/index.html"):
    b = re.search(r'<script id="en-boot">.*?</script>', open(os.path.join(CASA, f), encoding="utf-8").read(), re.S)
    if b and "/classica/" in b.group(0): male.append(f"{f}: lo script della lingua parla ancora della /classica/")
print(f"prova lingua di Scorri: {len(male)} problemi")
for x in male: print("  -", x)
sys.exit(1 if male else 0)
