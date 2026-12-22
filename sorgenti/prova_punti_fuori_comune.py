"""Prova (10/12/2026, Stefano 15:46): i punti dei luoghi fuori dal loro comune non vanno sulla mappa.
- l'elenco degli scartati (sorgenti/data/coord-fuori-comune.json) è fatto sul file dei punti di adesso (firma uguale);
  se no: rifarlo con python3 sorgenti/punti_fuori_comune.py CARTELLA_geojson;
- nessun punto scartato finisce in scorri/coord.json;
- esempi noti: il Parco Reale di Caserta (trovato a Napoli) è scartato; la Collezione Maserati (Marzaglia, nel comune di
  Modena) resta;
- 22/12/2026: costruisci.py non costruisce la mappa con un elenco vecchio (lo rifà, o si ferma col motivo).
--solo-elenco: salta il controllo sulla mappa già costruita (lo usa il flusso punti-fuori-comune.yml, che rifà l'elenco
  e non la mappa: il 21/12 con due scartati nuovi ancora nella mappa il flusso non riusciva più a salvare l'elenco)."""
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
if cj.exists() and "--solo-elenco" not in sys.argv:
    c = json.loads(cj.read_text())
    dentro = [k for k in P if k.split("--", 1)[1] in c.get(k.split("--", 1)[0], {})]
    if dentro: D.append(f"{len(dentro)} punti scartati sono ancora nella mappa, per esempio {dentro[:3]}")
# la guardia di costruisci.py, senza rete: elenco fresco -> via libera; vecchio e rifatto -> via libera; vecchio e non
# rifacibile (manca shapely) -> si ferma col motivo
sys.path.insert(0, str(R / "sorgenti" / "scorri"))
import costruisci


class Finto:
    def __init__(self, fresco, rifa): self.fresco, self.rifa, self.chiamato = fresco, rifa, 0
    def aggiornato(self): return self.fresco
    def main(self):
        self.chiamato += 1
        if self.rifa == "errore": raise ImportError("No module named 'shapely'")
        self.fresco = self.rifa


f1, f2, f3, f4 = Finto(True, True), Finto(False, True), Finto(False, "errore"), Finto(False, False)
if costruisci.elenco_scartati_pronto(f1) != "" or f1.chiamato: D.append("guardia: elenco fresco, non doveva rifarlo né fermarsi")
if costruisci.elenco_scartati_pronto(f2) != "" or f2.chiamato != 1: D.append("guardia: elenco vecchio, doveva rifarlo e proseguire")
if "shapely" not in costruisci.elenco_scartati_pronto(f3): D.append("guardia: senza shapely doveva fermarsi col motivo")
if not costruisci.elenco_scartati_pronto(f4): D.append("guardia: elenco ancora vecchio dopo il rifacimento, doveva fermarsi")
for x in D: print("FALLITA", x)
print("prova_punti_fuori_comune: " + ("riuscita" if not D else "FALLITA")); sys.exit(1 if D else 0)
