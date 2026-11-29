#!/usr/bin/env python3
"""Prova di sorgenti/mic/mic_proposte.py (29/11/2026): con un piccolo file finto del Ministero (stessa forma dei dati veri)
controlla che un nome quasi uguale sia «sicuro», che una sola parola generica in comune («teatro», «santa») non abbini,
che un luogo assente risulti «non in Places» e che «chiuso tutti i giorni» (orario non indicato) non diventi una proposta.
Usa le schede vere della provincia di Bologna (Palazzo Tozzoni a Imola, Archiginnasio a Bologna)."""
import json, os, subprocess, sys, tempfile
QUI = os.path.dirname(os.path.abspath(__file__))
R = "http://dati.beniculturali.it/mibact/luoghi/resource/"
def voce(cod, nome, citta, chiuso="Lunedì", orari="Martedì (09:00,13:00)"):
    return {"http://www.w3.org/2000/01/rdf-schema#label": [nome], "http://dati.beniculturali.it/cis/institutionalCISName": [nome],
            "http://dati.beniculturali.it/cis/type": ["Museo, Galleria e/o raccolta"],
            "http://www.w3.org/2003/01/geo/wgs84_pos#lat": ["44.35"], "http://www.w3.org/2003/01/geo/wgs84_pos#long": ["11.71"],
            "http://dati.beniculturali.it/cis/hasSite": [{"x/siteAddress": [{"x/hasCity": [R + "City/" + citta], "x/fullAddress": ["Via Garibaldi 18"]}]}],
            "http://dati.beniculturali.it/cis/hasAccessCondition": [
                {"http://www.w3.org/2000/01/rdf-schema#label": ["Chiusura di: " + nome], "http://purl.org/dc/elements/1.1/description": [chiuso]},
                {"http://www.w3.org/2000/01/rdf-schema#label": ["Orari di apertura di: " + nome], "http://purl.org/dc/elements/1.1/description": [orari]},
                {"@": R + "Booking/None", "http://www.w3.org/2000/01/rdf-schema#label": ["Ingresso libero"]}],
            "http://dati.beniculturali.it/cis/hasOnlineContactPoint": [{"x/hasWebSite": [{"x/URL": ["https://www.museiimola.it/"]}]}]}
M = {"DBUnico.1": voce("DBUnico.1", "Palazzo Tozzoni", "Imola"),
     "DBUnico.2": voce("DBUnico.2", "Teatro Comunale Pinco Pallino", "Bologna", chiuso="Lunedì|Martedì|Mercoledì|Giovedì|Venerdì|Sabato|Domenica"),
     "DBUnico.3": voce("DBUnico.3", "Museo Inventato Zzyzx", "Imola")}
f = os.path.join(tempfile.mkdtemp(), "mic.json"); json.dump(M, open(f, "w"))
out = f + ".md"
r = subprocess.run([sys.executable, os.path.join(QUI, "mic", "mic_proposte.py"), f, "BO", out], capture_output=True, text=True)
male = []
if r.returncode: male.append("il programma si è fermato: " + r.stderr[-300:])
else:
    t = open(out, encoding="utf-8").read()
    righe = {c: next((l for l in t.splitlines() if f"`{c}`" in l or f"mic={c}`" in l), "") for c in M}
    if not righe["DBUnico.1"].startswith("| sicuro | Palazzo Tozzoni (Imola)"): male.append("Palazzo Tozzoni non abbinato come «sicuro»: " + righe["DBUnico.1"][:120])
    if "| sicuro |" in righe["DBUnico.2"] or "da verificare" in righe["DBUnico.2"]: male.append("abbinato per la sola parola «teatro»")
    if not righe["DBUnico.2"].startswith("| Bologna | Teatro Comunale Pinco Pallino"): male.append("teatro finto non fra i «non in Places»")
    if not righe["DBUnico.3"].startswith("| Imola | Museo Inventato Zzyzx"): male.append("museo finto non fra i «non in Places»")
    if "chiuso: Lunedì" not in righe["DBUnico.1"] or "orari: scheda «Sabato" not in righe["DBUnico.1"] or "Ministero «Martedì" not in righe["DBUnico.1"]: male.append("chiusura o confronto degli orari mancanti nella proposta")
    if "Solo proposte" not in t: male.append("manca l'avviso «solo proposte»")
print(f"prova mic proposte: {len(male)} problemi")
for m in male: print("  -", m)
sys.exit(1 if male else 0)
