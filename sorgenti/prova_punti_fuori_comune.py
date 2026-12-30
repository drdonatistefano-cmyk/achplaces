"""Prova (10/12/2026, Stefano 15:46): i punti dei luoghi fuori dal loro comune non vanno sulla mappa.
- l'elenco degli scartati (sorgenti/data/coord-fuori-comune.json) è fatto sul file dei punti di adesso (firma uguale);
  se no: rifarlo con python3 sorgenti/punti_fuori_comune.py CARTELLA_geojson;
- nessun punto scartato finisce in scorri/coord.json;
- esempi noti: il Parco Reale di Caserta (una volta trovato a Napoli) è a Caserta o scartato; la Collezione Maserati (Marzaglia, nel comune di
  Modena) resta."""
import hashlib, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[1]
D = []
fc = json.loads((R / "sorgenti/data/coord-fuori-comune.json").read_text())
ver = R / "sorgenti/data/coord-fuori-verificati.json"   # 27/12/2026: punti giusti oltre il confine, controllati per nome
firma = hashlib.sha1((R / "sorgenti/data/coord-luoghi.json").read_bytes() + (ver.read_bytes() if ver.exists() else b"")).hexdigest()[:12]
coord = json.loads((R / "sorgenti/data/coord-luoghi.json").read_text())
for k, v in (json.loads(ver.read_text()) if ver.exists() else {}).items():
    if coord.get(k, [])[:2] == v[:2] and k in fc["punti"]:
        raise SystemExit(f"FALLITA {k}: punto verificato ma ancora nascosto")
if fc.get("firma_coord_luoghi") != firma:
    D.append("coord-fuori-comune.json è vecchio rispetto a coord-luoghi.json: python3 sorgenti/punti_fuori_comune.py CARTELLA_geojson")
P = fc["punti"]
cl = json.loads((R / "sorgenti/data/coord-luoghi.json").read_text())   # 27/12/2026: il punto giusto è stato trovato; se torna a Napoli deve essere scartato
q = cl.get("caserta-ce--parco-reale", [0, 0])
if "caserta-ce--parco-reale" not in P and not (41.05 < q[0] < 41.13 and 14.28 < q[1] < 14.38): D.append("il Parco Reale di Caserta è fuori posto e non è scartato")
if "modena-mo--collezione-maserati-umberto-panini-aps" in P: D.append("la Collezione Maserati (Marzaglia, Modena) è scartata per errore")
cj = R / "scorri/coord.json"
if cj.exists():
    c = json.loads(cj.read_text())
    dentro = [k for k in P if k.split("--", 1)[1] in c.get(k.split("--", 1)[0], {})]
    if dentro: D.append(f"{len(dentro)} punti scartati sono ancora nella mappa, per esempio {dentro[:3]}")
# 27/12/2026: San Teodoro (SS) stava in Sicilia (comune omonimo) e San Pietro in Vaticano su San Pietro in Vincoli
import math
C = json.loads((R / "sorgenti/data/coord-luoghi.json").read_text())
km = lambda a, b: math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(math.radians(a[0])))
for k, q in {"roma-rm--basilica-di-san-pietro": (41.9022, 12.4539), "san-teodoro-ss--centro-storico-e-chiesa-di-san-teodoro": (40.7715, 9.6707)}.items():
    if k not in C or km(C[k], q) > .5: D.append(f"{k} fuori posto: {C.get(k)}")
man = json.loads((R / "viaggio/comuni.json").read_text()); man = man if isinstance(man, list) else man.get("comuni", [])
CEN = {x[2]: (x[3], x[4]) for x in man}
lon = [(round(km(C[k], CEN[k.split("--")[0]])), k) for k in C if k not in P and k.split("--")[0] in CEN and km(C[k], CEN[k.split("--")[0]]) > 60]
if len(CEN) < 2900: D.append(f"centri dei comuni letti: solo {len(CEN)}")
if lon: D.append(f"punti a più di 60 km dal centro del comune: {lon[:5]}")
for x in D: print("FALLITA", x)
print("prova_punti_fuori_comune: " + ("riuscita" if not D else "FALLITA")); sys.exit(1 if D else 0)
