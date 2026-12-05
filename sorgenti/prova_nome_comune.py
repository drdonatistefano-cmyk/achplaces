#!/usr/bin/env python3
"""Prova della riga «nome:» nelle schede dei comuni (5/12/2026, Vallecrosia -> Vallecrosia al mare).

La riga «nome:» cambia solo il nome mostrato; lo slug resta quello dell'intestazione «@», così
link, punteggi, foto e pagine per Google non cambiano. Uso: python3 sorgenti/prova_nome_comune.py
"""
import os, re, sys

QUI = os.path.dirname(os.path.abspath(__file__))
fatte = fallite = 0


def prova(nome, cond):
    global fatte, fallite
    fatte += 1
    if not cond:
        fallite += 1
        print("FALLITA:", nome)


# 1. build.py legge «nome:» e non ricalcola lo slug
src = open(os.path.join(QUI, "build.py"), encoding="utf-8").read()
prova("build.py legge la riga nome:", 'line.startswith("nome:")' in src)
m = re.search(r'if line\.startswith\("nome:"\):([^\n]*)', src)
prova("la riga nome: cambia solo c['name']", bool(m) and 'c["name"]' in m.group(1) and "slug" not in m.group(1))

prova("ALIAS: coordinate e ISTAT di Vallecrosia al mare col nome vecchio", '"vallecrosiaalmare":"vallecrosia"' in src)

chk = open(os.path.join(QUI, "check.py"), encoding="utf-8").read()
prova("check.py: Vallecrosia al mare conta come Vallecrosia (niente comune «mancante»)", '"vallecrosiaalmare": "vallecrosia"' in chk)

# 2. Simulazione dello stesso schema di build.py su un pezzo di scheda
def slugify(s):
    s = s.lower().replace("'", "-").replace("à", "a").replace("è", "e").replace("é", "e").replace("ì", "i").replace("ò", "o").replace("ù", "u")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

righe = ["@ Vallecrosia | 008063 | IM | https://x.it/ |", "nome: Vallecrosia al mare", "lede: prova"]
c = None
for line in righe:
    if line.startswith("@ "):
        f = [x.strip() for x in line[2:].split("|")]
        c = dict(slug=slugify(f[0]) + "-" + f[2].lower(), name=f[0])
        continue
    if line.startswith("nome:"):
        c["name"] = line[5:].strip()
prova("slug invariato", c["slug"] == "vallecrosia-im")
prova("nome nuovo", c["name"] == "Vallecrosia al mare")

# 3. La scheda di Imperia ha il nome nuovo subito sotto l'intestazione
spec = open(os.path.join(QUI, "data", "spec-IM.txt"), encoding="utf-8").read().splitlines()
i = next((k for k, r in enumerate(spec) if r.startswith("@ Vallecrosia |")), None)
prova("intestazione @ Vallecrosia presente (slug vallecrosia-im)", i is not None)
prova("riga nome: Vallecrosia al mare sotto l'intestazione", i is not None and spec[i + 1] == "nome: Vallecrosia al mare")

# 4. Ogni riga nome: sta subito sotto un'intestazione @ e non è vuota
for sp in sorted(os.listdir(os.path.join(QUI, "data"))):
    if sp.startswith("spec-") and sp.endswith(".txt"):
        rr = open(os.path.join(QUI, "data", sp), encoding="utf-8").read().splitlines()
        for k, r in enumerate(rr):
            if r.startswith("nome:"):
                prova(f"{sp}:{k+1} nome: dopo @", k > 0 and rr[k - 1].startswith("@ "))
                prova(f"{sp}:{k+1} nome: non vuoto", bool(r[5:].strip()))

# 5. Nei dati costruiti (se presenti) Vallecrosia ha il nome nuovo e lo slug vecchio
radice = os.path.dirname(QUI)
dati = [f for f in os.listdir(radice) if re.fullmatch(r"dati\.[0-9a-f]{10}\.json", f)]
det = [f for f in os.listdir(radice) if re.fullmatch(r"det\.im\.[0-9a-f]{10}\.json", f)]
if dati:
    t = open(os.path.join(radice, dati[0]), encoding="utf-8").read()
    prova("dati costruiti: nome nuovo", '"Vallecrosia al mare"' in t)
    prova("dati costruiti: nessun comune col nome vecchio da solo", '"Vallecrosia"' not in t)
if det:
    t = open(os.path.join(radice, det[0]), encoding="utf-8").read()
    prova("dati di Imperia: slug vallecrosia-im invariato", "vallecrosia-im" in t)

print(f"prova nome comune: {fatte - fallite} su {fatte} riuscite")
sys.exit(1 if fallite else 0)
