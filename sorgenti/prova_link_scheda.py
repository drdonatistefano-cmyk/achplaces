"""Prove di sorgenti/link_scheda.py (17/12/2026)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import link_scheda as L

ok = tot = 0
def prova(n, c):
    global ok, tot
    tot += 1; ok += bool(c); print(("ok   " if c else "FALLITA: ") + n)

COM = "https://www.sardegnaturismo.it/it/esplora/dorgali"
prova("la pagina del luogo vince su quella del comune",
      L.pagina_del_luogo([["ST, Nuraghe Mannu", "https://www.sardegnaturismo.it/it/esplora/nuraghe-mannu-dorgali", "uff"], ["ST, Dorgali", COM, "uff"]], COM, "Nuraghe Mannu")
      == "https://www.sardegnaturismo.it/it/esplora/nuraghe-mannu-dorgali")
prova("la pagina di un altro luogo no (Villa Silvia → Museo dell'ecologia)",
      L.pagina_del_luogo([["Comune di Cesena, Museo dell'ecologia", "https://www.comune.cesena.fc.it/luoghi/museo-dellecologia/", "uff"]],
                         COM, "Villa Silvia Carducci, Musicalia") == COM)
prova("nome fatto solo di parole generiche: pagina del comune",
      L.pagina_del_luogo([["X, Chiesa parrocchiale", "https://x.it/chiesa-parrocchiale", "uff"]], COM, "Chiesa parrocchiale") == COM)
prova("solo la pagina del comune: resta quella", L.pagina_del_luogo([["ST, Dorgali", COM + "/", "uff"]], COM, "Nuraghe Mannu") == COM)
prova("niente PDF, ricerche o fonti non ufficiali",
      L.pagina_del_luogo([["a", "https://x.it/a.pdf", "uff"], ["b", "https://x.it/ricerca?q=n", "uff"], ["c", "https://blog.it/n", "alt"]], COM, "Nuraghe Mannu") == COM)
prova("niente http", L.pagina_del_luogo([["a", "http://x.it/mannu", "uff"]], COM, "Nuraghe Mannu") == COM)
prova("data di verifica in italiano", L.data_verifica("2026-12-17", "6 novembre 2026") == "17 dicembre 2026")
prova("data mancante o sbagliata: quella generale", L.data_verifica("", "6 novembre 2026") == "6 novembre 2026" and L.data_verifica("17/12", "x") == "x")
print(f"prova link_scheda: {ok} su {tot} riuscite"); sys.exit(0 if ok == tot else 1)
