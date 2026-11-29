#!/usr/bin/env python3
"""Banca dati dei luoghi della cultura del Ministero (dati.beniculturali.it, open data gratuito) per completare le
schede di Places: orari, biglietti, sito, contatti (29/11/2026, Stefano: «trova fonti che completino la scheda», «Ok»).
Gira nel flusso «Dati del Ministero» (mic.yml): da qui il sito non si raggiunge. Legge e salva soltanto, in out/
(ramo «foto»); NON cambia la guida: le proposte si guardano prima con Stefano.

  python3 sorgenti/mic/mic_leggi.py struttura DBUnico.100000 [altri]   tutte le proprietà di quelle schede (2 livelli)
  python3 sorgenti/mic/mic_leggi.py provincia "Bologna"                  per ogni luogo della provincia, tutte le
                                                                          proprietà utili, in out/mic-<provincia>.json
"""
import json, os, sys, time, urllib.parse, urllib.request

EP = "https://dati.beniculturali.it/sparql"
UA = "AchsPlacesGuide/1.0 (https://achplaces.com; guida turistica non commerciale)"


def q(sparql):
    for prova in range(4):
        try:
            r = urllib.request.Request(EP + "?" + urllib.parse.urlencode({"query": sparql, "format": "application/sparql-results+json"}),
                                       headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
            return json.load(urllib.request.urlopen(r, timeout=90))["results"]["bindings"]
        except Exception as e:
            print("riprovo:", str(e)[:120], flush=True); time.sleep(5 * (prova + 1))
    return []


def soggetto(idf):
    return f"<http://dati.beniculturali.it/mibact/luoghi/resource/CulturalInstituteOrSite/{idf.split('.')[-1]}>"


def descrivi(s, livelli=2):
    """Tutte le coppie proprietà-valore di s; i valori che sono altre risorse si aprono fino a «livelli»."""
    out = {}
    for b in q(f"SELECT ?p ?o WHERE {{ {s} ?p ?o }} LIMIT 400"):
        p, o = b["p"]["value"], b["o"]
        v = o["value"]
        if p.endswith(("#type", "/type", "subClassOf", "sameAs", "hasCity", "hasProvince", "hasRegion", "hasCountry",
                       "hasStreetToponym", "hasNumber", "hasGeometryType", "hasTelephoneType", "hasEmailType", "depiction")):
            pass                                        # definizioni dello schema e rimandi: basta l'indirizzo
        elif o["type"] == "uri" and livelli > 1 and "beniculturali.it" in v:
            v = {"@": v, **descrivi("<" + v + ">", livelli - 1)}
        out.setdefault(p, []).append(v)
    return out


def main():
    os.makedirs("out", exist_ok=True)
    if sys.argv[1] == "struttura":
        ris = {i: descrivi(soggetto(i), 4) for i in sys.argv[2:]}
        json.dump(ris, open("out/mic-struttura.json", "w"), ensure_ascii=False, indent=1)
        print("struttura:", {k: len(v) for k, v in ris.items()})
    elif sys.argv[1] == "provincia":
        import csv
        prov = sys.argv[2]
        ids = [r["Identifier"] for r in csv.DictReader(open("sorgenti/data/archivio/raw-mic-luoghi.csv", encoding="utf-8"))
               if r["Provincia"].strip().lower() == prov.lower()]
        ris = {}
        for n, i in enumerate(ids):
            ris[i] = descrivi(soggetto(i), 4)
            time.sleep(0.3)
            if n % 20 == 0: print(n, "di", len(ids), flush=True)
        nome = "".join(c for c in prov.lower() if c.isalnum())
        json.dump(ris, open(f"out/mic-{nome}.json", "w"), ensure_ascii=False, indent=1)
        print("provincia", prov, "luoghi letti:", len(ris), "con dati:", sum(1 for v in ris.values() if v))


if __name__ == "__main__":
    main()
