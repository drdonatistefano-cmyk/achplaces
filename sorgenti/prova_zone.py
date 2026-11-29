#!/usr/bin/env python3
"""Prova delle zone di Places (29/11/2026, Stefano: «la Tuscia andrebbe messa come zona ma andrebbe fatto in tutti i siti»).
Controlla: la Tuscia c'è (provincia di Viterbo intera, 60 comuni nell'elenco), i dati delle zone sono uguali in
template.html e index.html, e rilanciare sorgenti/zone.py non cambia niente (il blocco resta al suo posto).
Uso: python3 sorgenti/prova_zone.py"""
import json, os, re, shutil, subprocess, sys, tempfile
RAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok, tot = 0, 0
def prova(nome, cond):
    global ok, tot
    tot += 1
    if cond: ok += 1
    else: print("FALLITA:", nome)

Z = json.load(open(os.path.join(RAD, "sorgenti", "zone", "zone-recipes.json"), encoding="utf-8"))
tus = [z for z in Z if z["id"] == "tuscia"]
prova("la Tuscia è nell'elenco delle zone", len(tus) == 1)
prova("la Tuscia ha i 60 comuni della provincia di Viterbo", tus and len(tus[0]["comuni"]) == 60 and all(p == "VT" for _, p in tus[0]["comuni"]))
prova("gli id delle zone sono unici", len({z["id"] for z in Z}) == len(Z))

def dati(f):
    t = open(os.path.join(RAD, f), encoding="utf-8").read()
    prova(f"{f}: un solo blocco delle zone", t.count("<!--ZONE-->") == 1 and t.count("<!--/ZONE-->") == 1)
    m = re.search(r"window\.ZONE_ACH=(\{.*?\});</script>", t)
    return json.loads(m.group(1)) if m else {}
dt, di = dati("sorgenti/template.html"), dati("index.html")
prova("template.html e index.html hanno gli stessi dati delle zone", dt and dt == di)
prova("nella pagina la Tuscia vale per tutta la provincia VT", di.get("n", {}).get("tuscia") == "Tuscia" and "tuscia" in di.get("p", {}).get("vt", []))
prova("le altre province intere restano (Romagna, Salento)", all("romagna" in di.get("p", {}).get(p, []) for p in ("fc", "ra", "rn")) and "salento" in di.get("p", {}).get("le", []))

# rilancio di zone.py: niente deve cambiare (copia di sicurezza e ripristino in ogni caso)
FILE = ["index.html", "sorgenti/template.html"]
tmp = tempfile.mkdtemp()
prima = {}
for f in FILE:
    shutil.copy(os.path.join(RAD, f), os.path.join(tmp, os.path.basename(f)))
    prima[f] = open(os.path.join(RAD, f), "rb").read()
try:
    r = subprocess.run([sys.executable, os.path.join(RAD, "sorgenti", "zone.py")], capture_output=True, text=True)
    prova("zone.py si rilancia senza errori", r.returncode == 0)
    for f in FILE:
        prova(f"rilanciare zone.py non cambia {f}", open(os.path.join(RAD, f), "rb").read() == prima[f])
finally:
    for f in FILE:
        shutil.copy(os.path.join(tmp, os.path.basename(f)), os.path.join(RAD, f))
    shutil.rmtree(tmp)

print(f"prova zone: {ok} su {tot} riuscite")
sys.exit(0 if ok == tot else 1)
