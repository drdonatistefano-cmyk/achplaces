#!/usr/bin/env python3
"""Punti dei luoghi che cadono fuori dal loro comune (10/12/2026, Stefano 15:34-15:46: «quei puntini» a Marzaglia e
Villanova «entro 3 km»; «correggi tutto quello che c'è da correggere in tutti i siti»).

Ogni punto di sorgenti/data/coord-luoghi.json si confronta col confine ISTAT del suo comune (openpolis/geojson-italy,
CC BY 4.0, gratis). Se sta fuori di oltre 1 km, il punto è sbagliato (di solito un luogo omonimo trovato altrove: il Parco
Reale di Caserta a Napoli, la spiaggia di Noli a Cogoleto): va in sorgenti/data/coord-fuori-comune.json e costruisci.py
non lo mette nella mappa. Il luogo torna sul centro del suo comune finché un giro di ricerca non trova il punto giusto.
Il file dei punti non si tocca: l'elenco degli scartati si rifà ogni volta che cambiano i punti (porta la firma del file dei
punti: sorgenti/prova_punti_fuori_comune.py avvisa se è vecchio).

uso: python3 sorgenti/punti_fuori_comune.py CARTELLA_geojson   (serve shapely; la cartella è geojson-italy/geojson)
"""
import hashlib, json, pathlib, re, sys, unicodedata
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

R = pathlib.Path(__file__).resolve().parents[1]
SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/confini/src/geojson")
SOGLIA_KM = 1.0
ALIAS = {"reggio-emilia": "reggionellemilia", "ch-tillon": "chatillon"}   # slug della guida -> nome ISTAT


def norm(s):
    s = s.split("/")[0]
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def main():
    F = json.loads((SRC / "limits_IT_municipalities.geojson").read_text())["features"]
    per_slug, tutti, nomi = {}, [], []
    for f in F:
        p = f["properties"]; g = shape(f["geometry"])
        per_slug.setdefault((norm(p["name"]), p["prov_acr"].lower()), []).append(g)
        per_slug.setdefault((norm(p["name"]), None), []).append(g)   # province cambiate (Sardegna): basta il nome
        tutti.append(g); nomi.append(f'{p["name"]} ({p["prov_acr"]})')
    albero = STRtree(tutti)
    punti = json.loads((R / "sorgenti" / "data" / "coord-luoghi.json").read_text())
    fuori, ignoti = {}, 0
    for k, v in punti.items():
        slug = k.split("--", 1)[0]; pv = slug[-2:]
        n = ALIAS.get(slug[:-3], norm(slug[:-3]))   # lo slug del comune è «nome-pv»: «sant-agata-bolognese-bo»
        gs = per_slug.get((n, pv)) or per_slug.get((n, None))
        if not gs:
            ignoti += 1; continue
        pt = Point(v[1], v[0])
        d = min(g.distance(pt) for g in gs) * 111
        if d <= SOGLIA_KM:
            continue
        dove = next((nomi[i] for i in albero.query(pt) if tutti[i].contains(pt)), "mare o fuori Italia")
        fuori[k] = [round(d, 1), dove]
    out = R / "sorgenti" / "data" / "coord-fuori-comune.json"
    firma = hashlib.sha1((R / "sorgenti" / "data" / "coord-luoghi.json").read_bytes()).hexdigest()[:12]
    out.write_text(json.dumps({"firma_coord_luoghi": firma, "soglia_km": SOGLIA_KM, "punti": dict(sorted(fuori.items()))},
                              ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"punti {len(punti)}: fuori dal comune di oltre {SOGLIA_KM:g} km {len(fuori)}; comune non riconosciuto {ignoti}")


if __name__ == "__main__":
    main()
