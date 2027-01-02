"""Applica le proposte di correzione dei link che Stefano ha spuntato (18/11/2026).

Uso: python3 sorgenti/link/applica.py PROPOSTE.json gruppo [gruppo ...]
Gruppi: sicure, spostate, altro_sito, sparite. Aggiunge a sorgenti/data/link_correzioni.json:
  rid[vecchio] = nuovo         per sicure, spostate, altro_sito
  rotti[vecchio] = 404         per sparite, e archivio[vecchio] = copia dell'Internet Archive quando c'è
Non toglie e non cambia nessuna correzione già presente. Le pagine cambiano alla prossima costruzione di Places.
"""
import json
import os
import re
import sys

CORR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "link_correzioni.json")

BOLOGNA = os.path.join(os.path.dirname(CORR), "places-bologna.js")


def bologna(corr):
    """2/1/2027: i luoghi di Bologna stanno in places-bologna.js e non passavano dalle correzioni (build.py corregge solo gli altri comuni): qui si
    correggono nel file. Una fonte sparita prende la copia d'archivio; sito, orari e biglietti spariti restano da guardare a mano. Si può rilanciare."""
    t = open(BOLOGNA, encoding="utf-8").read(); n = 0; restano = []
    for u in sorted(set(re.findall(r'"(https?://[^"]+)"', t))):
        v, giri = u, 0
        while v in corr["rid"] and corr["rid"][v] != v and giri < 20: v = corr["rid"][v]; giri += 1
        if v != u: t = t.replace(f'"{u}"', f'"{v}"'); n += 1
        if v in corr["rotti"]:
            if v in corr["archivio"]:
                t, k = re.subn(r'\["([^"]*)","' + re.escape(v) + '"', lambda m: f'["{m[1]} (copia d\'archivio)","{corr["archivio"][v]}"', t); n += k
            if f'"{v}"' in t: restano.append(v)
    open(BOLOGNA, "w", encoding="utf-8").write(t)
    print("luoghi di Bologna:", n, "link corretti" + (f"; da guardare a mano: {restano}" if restano else ""))


def main():
    prop = json.load(open(sys.argv[1], encoding="utf-8")) if len(sys.argv) > 1 else {}
    gruppi = [g for g in sys.argv[2:] if g in ("sicure", "spostate", "altro_sito", "sparite")]
    corr = json.load(open(CORR, encoding="utf-8"))
    for k in ("rid", "rotti", "archivio"):
        corr.setdefault(k, {})
    n = {"rid": 0, "rotti": 0, "archivio": 0}
    for g in gruppi:
        for vecchio, nuovo in (prop.get(g) or {}).items():
            if vecchio in corr["rid"] or vecchio in corr["rotti"]:
                continue
            if g == "sparite":
                corr["rotti"][vecchio] = 404
                n["rotti"] += 1
                if nuovo:
                    corr["archivio"][vecchio] = nuovo
                    n["archivio"] += 1
            elif nuovo:
                corr["rid"][vecchio] = nuovo
                n["rid"] += 1
    # stesso formato del file (indent 0), le voci nuove in fondo: il confronto delle versioni mostra solo le aggiunte
    json.dump(corr, open(CORR, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"applicate: {n['rid']} sostituzioni, {n['rotti']} link tolti ({n['archivio']} con copia d'archivio); gruppi {gruppi}")
    bologna(corr)


if __name__ == "__main__":
    main()
