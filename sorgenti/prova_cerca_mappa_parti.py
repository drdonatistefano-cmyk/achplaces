"""Prova (10/12/2026): le parti in parallelo di Cerca mappa si uniscono bene: i risultati più recenti vincono, i punti trovati
entrano in coord-luoghi.json con la lettera «m», i luoghi scartati restano senza punto."""
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cerca_mappa as CM
D = []
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    CM.DATI, CM.OUT = t, t / "punti-cercati.json"
    (t / "coord-luoghi.json").write_text(json.dumps({"a": [44.0, 11.0, "c"], "b": [45.0, 12.0, "c"]}))
    CM.OUT.write_text(json.dumps({"a": {"quando": "2026-12-09", "visto": "x", "scartato": None}}))
    (t / "punti-cercati-p0.json").write_text(json.dumps({"a": {"lat": 44.1, "lon": 11.1, "nome": "A", "quando": "2026-12-10"}}))
    (t / "punti-cercati-p1.json").write_text(json.dumps({"b": {"quando": "2026-12-10", "visto": "altro", "scartato": [1, 2, "via"]}}))
    CM.unisci()
    co = json.loads((t / "coord-luoghi.json").read_text()); f = json.loads(CM.OUT.read_text())
    if co["a"] != [44.1, 11.1, "m"]: D.append(f"punto trovato non entrato: {co['a']}")
    if co["b"][2] != "c": D.append("un luogo scartato ha preso il punto")
    if set(f) != {"a", "b"} or not f["a"].get("lat"): D.append(f"punti-cercati non unito: {f}")
src = (pathlib.Path(__file__).resolve().parent / "cerca_mappa.py").read_text()
if "--parte" not in src: D.append("manca --parte")
_m = src[src.index("def main(argv):"):]
if _m.find('"--unisci" in argv') > _m.find("import sync_playwright"): D.append("--unisci deve girare senza Playwright")
if CM.accorciati("Chiesa e chiostro di San Francesco") != ["Chiesa di San Francesco", "Chiostro di San Francesco"]:
    D.append(f"nomi accorciati: {CM.accorciati('Chiesa e chiostro di San Francesco')}")
if CM.accorciati("Museo Elisabettiano (Castello)") != ["Museo Elisabettiano"]: D.append("parentesi non tolta")
if D:
    print("prova_cerca_mappa_parti: FALLITA"); [print("  -", x) for x in D]; sys.exit(1)
print("prova_cerca_mappa_parti: riuscita")
