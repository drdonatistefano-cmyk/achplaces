"""Prova (9/12/2026) di sorgenti/overture_luoghi.py: abbina su una copia, con un elenco Overture finto. Nome giusto vicino →
punto «v»; nome di un bar, posto lontano, due posti diversi con lo stesso nome → nessun punto; i punti «o»/«w» non si toccano."""
import json, os, shutil, sys, tempfile
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import duckdb
import overture_luoghi as O

D = []
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    (t / "sorgenti" / "data").mkdir(parents=True)
    O.RADICE, O.DATI = t, t / "sorgenti" / "data"
    O.da_fare = lambda: [
        {"pid": "imola-bo--rocca-sforzesca", "nome": "Rocca sforzesca", "com": "Imola", "prov": "BO", "c": [44.353, 11.714], "r": 8},
        {"pid": "imola-bo--chiesa-di-san-rocco", "nome": "Chiesa di San Rocco", "com": "Imola", "prov": "BO", "c": [44.353, 11.714], "r": 8},
        {"pid": "imola-bo--villa-lontana", "nome": "Villa Lontana", "com": "Imola", "prov": "BO", "c": [44.353, 11.714], "r": 8},
        {"pid": "carpi-mo--teatro-comunale-di-carpi", "nome": "Teatro comunale di Carpi", "com": "Carpi", "prov": "MO", "c": [44.78, 10.88], "r": 8},
        {"pid": "imola-bo--torre-doppia", "nome": "Torre Doppia", "com": "Imola", "prov": "BO", "c": [44.353, 11.714], "r": 8},
    ]
    (O.DATI / "coord-luoghi.json").write_text(json.dumps({"imola-bo--duomo": [44.35, 11.71, "o"]}))
    righe = [("Rocca Sforzesca di Imola", 44.354, 11.7071, "Imola"), ("Bar San Rocco", 44.352, 11.713, "Imola"),
             ("Villa Lontana", 45.5, 12.5, "Venezia"), ("Caffè Teatro Carpi", 44.781, 10.881, "Carpi"), ("Torre Doppia", 44.36, 11.70, "Imola"), ("Torre Doppia", 44.30, 11.75, "Imola")]
    con = duckdb.connect()
    con.execute("CREATE TABLE x (nome VARCHAR, lat DOUBLE, lon DOUBLE, comune VARCHAR)")
    con.executemany("INSERT INTO x VALUES (?, ?, ?, ?)", righe)
    con.execute(f"COPY x TO '{t / 'it.parquet'}' (FORMAT PARQUET)")
    O.abbina(str(t / "it.parquet"))
    co = json.loads((O.DATI / "coord-luoghi.json").read_text())
    if co.get("imola-bo--rocca-sforzesca") != [44.354, 11.7071, "v"]: D.append("Rocca Sforzesca non abbinata")
    if "imola-bo--chiesa-di-san-rocco" in co: D.append("una chiesa abbinata a un bar")
    if "carpi-mo--teatro-comunale-di-carpi" in co: D.append("un teatro abbinato a un caffè")
    if "imola-bo--villa-lontana" in co: D.append("posto fuori raggio accettato")
    if "imola-bo--torre-doppia" in co: D.append("due posti con lo stesso nome: ne ha scelto uno")
    if co.get("imola-bo--duomo") != [44.35, 11.71, "o"]: D.append("punto OpenStreetMap toccato")
print("prova_overture_luoghi: " + ("riuscita" if not D else "FALLITA: " + "; ".join(D)))
sys.exit(1 if D else 0)
