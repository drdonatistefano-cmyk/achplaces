"""Prove senza browser di sorgenti/controllo_schede.giudica (17/12/2026)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controllo_schede as C

ok = tot = 0
def prova(n, c):
    global ok, tot
    tot += 1; ok += bool(c); print(("ok   " if c else "FALLITA: ") + n)

COM = "https://x.it/comune"
buona = {"nome": "Necropoli di Montessu", "foto": "f/a.webp", "indirizzo": "SP 80, Montessu", "comune": "Villaperuccio", "data": "17 dicembre 2026",
         "fonti": ["https://x.it/montessu"], "tasti": {"Orari": "https://x.it/montessu"}, "errori": [], "pagina_comune": COM}
r = C.giudica(buona, [39.1, 8.6, "m"], False, {"https://x.it/montessu": True})
prova("scheda buona: tutto OK", all(e == "OK" for e, _ in r.values()))
r = C.giudica(dict(buona, foto=""), [39.1, 8.6, "c"], False, None)
prova("senza foto e punto non preciso: avvisi, non NO", r["foto"][0] == "AVVISO" and r["mappa"][0] == "AVVISO" and not any(e == "NO" for e, _ in r.values()))
prova("punto fuori comune: scartato dalla mappa, avviso", C.giudica(buona, [39.1, 8.6, "m"], True, None)["mappa"][0] == "AVVISO")
prova("fonte che non si apre: NO", C.giudica(buona, None, False, {"https://x.it/montessu": False})["fonti"][0] == "NO")
prova("fonte http: NO", C.giudica(dict(buona, fonti=["http://x.it/a"]), None, False, None)["fonti"][0] == "NO")
prova("tasti sul comune con fonte propria: AVVISO", C.giudica(dict(buona, tasti={"Orari": COM}), None, False, None)["link"][0] == "AVVISO")
prova("tasto «Portale turistico» sul comune: va bene", C.giudica(dict(buona, tasti={"Portale turistico": COM}), None, False, None)["link"][0] == "OK")
prova("senza pagina propria i tasti sul comune vanno bene", C.giudica(dict(buona, fonti=[COM], tasti={"Orari": COM}), None, False, None)["link"][0] == "OK")
prova("errore JavaScript: NO", C.giudica(dict(buona, errori=["x is undefined"]), None, False, None)["errori"][0] == "NO")
print(f"prova controllo_schede: {ok} su {tot} riuscite"); sys.exit(0 if ok == tot else 1)
