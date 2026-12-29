#!/usr/bin/env python3
"""Prova del prezzo stimato (Stefano «Sì» 29/12/2026): castelli, palazzi, ville e torri senza un biglietto nella fonte non hanno la stima.
Guarda la funzione di build.py e i dati pubblicati. uso: python3 sorgenti/prova_prezzo_stimato.py"""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = open(R + "/sorgenti/build.py", encoding="utf-8").read()
exec(re.search(r"def senza_stima\(.*?\n    return .*?\n", T, re.S)[0])
male = [c for c, v in ((("Castelli e fortezze", "Da verificare"), True), (("Torri", ""), True), (("Palazzi e ville", "Biglietto da verificare"), False), (("Castelli e fortezze", "Intero 8 €"), False), (("Tematici", "Da verificare"), False)) if bool(senza_stima(*c)) != v]
sys.argv = sys.argv[:1]; m = json.load(open(R + "/manifest.json")); D = json.load(open(R + "/" + m["dati"])); K = D["k"]; sub = D["dz"]["sub"]; n = st = 0
PR = {}
for f in m["det"].values():
    for ps in json.load(open(R + "/" + f)).values(): PR.update({k: x.get("price") for k, x in ps.items() if isinstance(x, dict)})
slug = [c for i, c in enumerate(K["ck"]["slug"]) for _ in range(K["n"][i])]
for g, j in enumerate(K["p"][3]):
    if sub[j] not in ("Castelli e fortezze", "Palazzi e ville", "Torri"): continue
    n += 1; x = K["x"].get(str(g)) or {}
    if x.get("ps") is not None: st += 1; k = K["p"][0][g] or re.sub(r"[^a-z0-9]+", "-", K["p"][1][g].lower())[:40].strip("-"); p = [PR[y] for y in (f"{slug[g]}--{k}", k) if y in PR]; (not p or senza_stima(sub[j], p[0])) and male.append(K["p"][1][g] + f" {p}")
if n < 1000: male.append(f"solo {n} castelli, palazzi e torri nei dati: la prova non guarda niente")
altri = sum((K["x"].get(str(g)) or {}).get("ps") is not None for g in range(len(K["p"][3])))
print(f"prova prezzo stimato: {len(male)} problemi, {n} castelli palazzi ville e torri guardati, {st} con la stima, {altri} stime in tutta la guida", male[:6]); sys.exit(bool(male))
