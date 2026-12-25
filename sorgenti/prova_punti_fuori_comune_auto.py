"""Prova (21/12/2026, Stefano «va risolto alla radice e fatto in modo che non accada più»): l'elenco dei punti fuori
comune non deve più restare vecchio quando cambia sorgenti/data/coord-luoghi.json (prova notturna caduta il 20/12).
- il flusso punti-fuori-comune.yml parte a ogni push che tocca coord-luoghi.json e rifà l'elenco;
- i due flussi che scrivono i punti (cerca-mappa, overture-luoghi) rifanno l'elenco e lo salvano insieme ai punti;
- `punti_fuori_comune.py --se-serve` riconosce l'elenco aggiornato senza shapely, e uno vecchio come da rifare."""
import importlib.util, json, pathlib, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[1]
W = R / ".github" / "workflows"
D = []

f = W / "punti-fuori-comune.yml"
if not f.exists():
    D.append("manca il flusso .github/workflows/punti-fuori-comune.yml")
else:
    t = f.read_text()
    if "sorgenti/data/coord-luoghi.json" not in t or "push:" not in t:
        D.append("punti-fuori-comune.yml non parte ai push che toccano coord-luoghi.json")
    if "punti_fuori_comune.py" not in t or "coord-fuori-comune.json" not in t:
        D.append("punti-fuori-comune.yml non rifà e non salva l'elenco")
for nome in ("cerca-mappa.yml", "overture-luoghi.yml"):
    t = (W / nome).read_text() if (W / nome).exists() else ""
    if t and ("punti_fuori_comune.py" not in t or "coord-fuori-comune.json" not in t.split("punti_fuori_comune.py", 1)[-1]):
        D.append(f"{nome} scrive i punti ma non rifà e non salva l'elenco dei punti fuori comune")

# 22/12/2026: chi costruisce la mappa rifà prima l'elenco (il 21/12 il lavoro delle foto aveva aggiunto punti e la mappa
# era stata costruita con l'elenco vecchio: 2 punti scartati in mappa)
c = (R / "sorgenti" / "scorri" / "costruisci.py").read_text(encoding="utf-8")
if "aggiorna_se_serve()" not in c or "scarta = set(" not in c or c.index("aggiorna_se_serve()") > c.index("scarta = set("):
    D.append("costruisci.py non rifà l'elenco dei punti fuori comune prima di costruire la mappa")
wf = (W / "punti-fuori-comune.yml").read_text(encoding="utf-8") if (W / "punti-fuori-comune.yml").exists() else ""
if "prova_punti_fuori_comune.py ||" not in wf:
    D.append("punti-fuori-comune.yml non salva l'elenco giusto quando la mappa va ancora ricostruita")

# 25/12/2026: le prove dei dati girano prima di pubblicare (pubblica.yml), non solo la notte dopo
pb = (W / "pubblica.yml").read_text(encoding="utf-8") if (W / "pubblica.yml").exists() else ""
if "sorgenti/prova_*.py" not in pb or pb.index("sorgenti/prova_*.py") > pb.index("costruisci.py"):
    D.append("pubblica.yml non fa girare le prove dei dati prima di costruire e pubblicare")

# --se-serve: elenco aggiornato riconosciuto senza shapely; elenco vecchio da rifare
spec = importlib.util.spec_from_file_location("pfc", R / "sorgenti" / "punti_fuori_comune.py")
m = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(m)
except ImportError as e:
    D.append(f"punti_fuori_comune.py chiede {e.name} anche solo per sapere se l'elenco è aggiornato")
    m = None
if m is not None:
    if not hasattr(m, "aggiornato"):
        D.append("punti_fuori_comune.py non sa dire se l'elenco è già aggiornato (--se-serve)")
    else:
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "punti.json"; o = pathlib.Path(d) / "fuori.json"
            p.write_text('{"a--b": [44.5, 11.3]}')
            m.PUNTI, m.OUT = p, o
            o.write_text(json.dumps({"firma_coord_luoghi": m.firma_punti(), "punti": {}}))
            if not m.aggiornato(): D.append("--se-serve non riconosce un elenco con la firma giusta")
            o.write_text(json.dumps({"firma_coord_luoghi": "vecchia", "punti": {}}))
            if m.aggiornato(): D.append("--se-serve prende per buono un elenco con la firma vecchia")
            o.write_text("non è json")
            if m.aggiornato(): D.append("--se-serve prende per buono un elenco rotto")
    r = subprocess.run([sys.executable, str(R / "sorgenti" / "punti_fuori_comune.py"), "--se-serve"],
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0 and "shapely" in (r.stderr or ""):
        D.append("--se-serve si ferma per shapely invece di controllare solo la firma")

for x in D: print("FALLITA", x)
print("prova_punti_fuori_comune_auto: " + ("riuscita" if not D else "FALLITA")); sys.exit(1 if D else 0)
