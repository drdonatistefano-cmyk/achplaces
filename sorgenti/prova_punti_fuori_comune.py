"""Prova (10/12/2026, Stefano 15:46): i punti dei luoghi fuori dal loro comune non vanno sulla mappa.
- l'elenco degli scartati (sorgenti/data/coord-fuori-comune.json) è fatto sul file dei punti di adesso (firma uguale);
  se no: rifarlo con python3 sorgenti/punti_fuori_comune.py CARTELLA_geojson;
- nessun punto scartato finisce in scorri/coord.json;
- esempi noti: il Parco Reale di Caserta (trovato a Napoli) è scartato; la Collezione Maserati (Marzaglia, nel comune di
  Modena) resta."""
import hashlib, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[1]
D = []
fc = json.loads((R / "sorgenti/data/coord-fuori-comune.json").read_text())
firma = hashlib.sha1((R / "sorgenti/data/coord-luoghi.json").read_bytes()).hexdigest()[:12]
if fc.get("firma_coord_luoghi") != firma:
    D.append("coord-fuori-comune.json è vecchio rispetto a coord-luoghi.json: python3 sorgenti/punti_fuori_comune.py CARTELLA_geojson")
P = fc["punti"]
if "caserta-ce--parco-reale" not in P: D.append("il Parco Reale di Caserta (punto a Napoli) non è scartato")
if "modena-mo--collezione-maserati-umberto-panini-aps" in P: D.append("la Collezione Maserati (Marzaglia, Modena) è scartata per errore")
cj = R / "scorri/coord.json"
if cj.exists():
    c = json.loads(cj.read_text())
    dentro = [k for k in P if k.split("--", 1)[1] in c.get(k.split("--", 1)[0], {})]
    if dentro: D.append(f"{len(dentro)} punti scartati sono ancora nella mappa, per esempio {dentro[:3]}")
for x in D: print("FALLITA", x)
print("prova_punti_fuori_comune: " + ("riuscita" if not D else "FALLITA")); sys.exit(1 if D else 0)
