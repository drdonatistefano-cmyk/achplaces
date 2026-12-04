#!/usr/bin/env python3
"""Prova di unisci_mic.py su un file spec finto: righe nuove, «gia», scarti, righe rifiutate, codici non sistemati."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unisci_mic as U  # noqa: E402

SPEC = """@ Paese | 000001 | XX | paese |
lede: Un paese.
- Rocca di Paese | storia/Castelli e fortezze | mid | i | free | Una rocca descritta dalla fonte con fatti veri e date. | Perché sì. | Piazza 1, Paese | src=Comune, Rocca^https://comune.paese.it/rocca^uff
copertura: completa

@ Altro | 000002 | XX | altro |
- Torre di Altro | storia/Torri | short | | free | Una torre descritta dalla fonte con fatti veri e date. | Perché sì. | Via 2, Altro | src=Comune, Torre^https://comune.altro.it/torre^uff
"""
BOZZA = """@ Paese | XX
- Museo civico di Paese | musei/Storia della città | mid | i | Da verificare | Il museo raccoglie reperti e documenti della storia del paese, dalla fonte. | Per la storia locale. | Via 3, Paese | src=Comune, Museo^https://comune.paese.it/museo^uff ; mic=DBUnico.1
- Museo sbagliato | musei/Inventata | mid | i | free | Una categoria che non esiste nella guida e deve essere rifiutata. | No. | Via 4 | src=X^https://x.it^uff ; mic=DBUnico.2
- Museo http | musei/Tematici | mid | i | free | Una fonte con un link non sicuro che deve essere rifiutata dal controllo. | No. | Via 5 | src=X^http://x.it^uff ; mic=DBUnico.2
gia: DBUnico.3 | Rocca di Paese
scarto: DBUnico.4 | archivio di sola consultazione
scarto: DBUnico.99 | codice di un altro comune
scarto: DBUnico.2 | da rivalutare: nessuna fonte ufficiale letta
"""
esiti = []


def prova(nome, cond, det=""):
    esiti.append(cond)
    if not cond:
        print("  NO ", nome, det)


d = tempfile.mkdtemp()
spec = os.path.join(d, "spec-xx.txt")
open(spec, "w").write(SPEC)
os.makedirs(os.path.join(d, "bozze", "g"))
open(os.path.join(d, "bozze", "g", "Paese (XX).txt"), "w").write(BOZZA)
mic = {("Paese", "XX"): {"DBUnico.1", "DBUnico.2", "DBUnico.3", "DBUnico.4"}}
r = U.unisci(os.path.join(d, "bozze"), mic, spec_glob=os.path.join(d, "spec-*.txt"))
t = open(spec).read()
blocco = t.split("@ Altro")[0]
prova("riga nuova nel blocco del suo comune", "- Museo civico di Paese" in blocco and r["nuovi"] == 1, str(r))
prova("categoria inventata rifiutata", "Museo sbagliato" not in t and any("categoria" in x for x in r["rifiutate"]))
prova("link http rifiutato", "Museo http" not in t and any("https" in x for x in r["rifiutate"]))
prova("«gia»: codice aggiunto al luogo esistente", "Rocca di Paese" in t and "mic=DBUnico.3" in t.split("- Rocca di Paese")[1].split("\n")[0])
prova("scarto con motivo nel blocco", "scarto: DBUnico.4 | archivio di sola consultazione" in blocco and r["scarti"] == 1)
prova("codice di un altro comune ignorato", "DBUnico.99" not in t)
prova("codice non sistemato segnalato", r["codici_scoperti"] == ["Paese: DBUnico.2"], str(r["codici_scoperti"]))
prova("«da rivalutare» non entra e resta aperto", "da rivalutare" not in t and r["da_rivalutare"] == 1, str(r))
prova("il codice entra nel campo mic= anche se dopo c'è off=", U.aggiungi_mic("- a | b | c | d | e | f | g | h | src=X^https://x^uff ; mic=DBUnico.1 ; off=https://y", "DBUnico.2").endswith("mic=DBUnico.1 DBUnico.2 ; off=https://y") and U.aggiungi_mic("- a | b | c | d | e | f | g | h | src=X", "DBUnico.3").endswith("src=X ; mic=DBUnico.3"))
prova("l'altro comune non cambia", t.split("@ Altro")[1] == SPEC.split("@ Altro")[1])
prova("nessuna riga tolta", all(x in t for x in SPEC.split("\n") if x.strip()))
open(os.path.join(d, "bozze", "g", "Nuovo (XX).txt"), "w").write("""@ Nuovo | 000003 | XX | https://www.comune.nuovo.it/ |
lede: Un comune nuovo descritto dalla fonte.
src: Comune di Nuovo^https://www.comune.nuovo.it/
- Museo di Nuovo | musei/Tematici | short | i | Da verificare | Il museo del paese nuovo descritto dalla fonte con fatti veri. | Per vederlo. | Via 1, Nuovo | src=Comune, Museo^https://www.comune.nuovo.it/museo^uff ; mic=DBUnico.7
""")
open(os.path.join(d, "bozze", "g", "Senzafonte (XX).txt"), "w").write("@ Senzafonte | XX\n- Museo | musei/Tematici | short | i | free | Una descrizione abbastanza lunga per passare il controllo. | X. | Via | src=X^https://x.it^uff ; mic=DBUnico.8\n")
mic.update({("Nuovo", "XX"): {"DBUnico.7"}, ("Senzafonte", "XX"): {"DBUnico.8"}})
r3 = U.unisci(os.path.join(d, "bozze"), mic, spec_glob=os.path.join(d, "spec-*.txt"))
t3 = open(spec).read()
prova("comune nuovo con testata, lede e fonte: blocco creato nel file della provincia", "@ Nuovo | 000003 | XX |" in t3 and "- Museo di Nuovo" in t3.split("@ Nuovo")[1] and r3["comuni_nuovi"] == ["Nuovo (XX)"], str(r3["comuni_nuovi"]))
prova("comune nuovo senza testata: non creato", "Senzafonte" not in t3 and "Senzafonte (XX)" in r3["senza_blocco"])
r2 = U.unisci(os.path.join(d, "bozze"), mic, spec_glob=os.path.join(d, "spec-*.txt"))
prova("lanciato due volte non duplica", open(spec).read().count("@ Nuovo |") == 1 and open(spec).read().count("- Museo civico di Paese") == 1 and open(spec).read().count("scarto: DBUnico.4") == 1, str(r2))
print(f"prova unisci_mic: {sum(esiti)} su {len(esiti)} riuscite")
sys.exit(0 if all(esiti) else 1)
