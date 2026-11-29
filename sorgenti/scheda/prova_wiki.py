"""Prova di wiki.py senza rete: pulizia del testo, scarto di disambiguazioni e voci mancanti, rinvii, voce inglese."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wiki as W  # noqa: E402

assert W.pulisci("Viterbo (AFI: /viˈtɛrbo/) è un comune italiano.") == "Viterbo è un comune italiano."
assert W.pulisci("Viterbo (Italian: [viˈtɛrbo] ; Viterbese: Veterbe) is a city in Lazio.") == "Viterbo is a city in Lazio.", W.pulisci("Viterbo (Italian: [viˈtɛrbo] ; Viterbese: Veterbe) is a city in Lazio.")
assert W.pulisci("La Romagna (Rumãgna in romagnolo) è una regione storica.") == "La Romagna (Rumãgna in romagnolo) è una regione storica."
assert W.pulisci("Tuscia ( TUSS-ee-ə, TUSH-(ee-)ə, Italian: [ˈtuʃʃa]) is a historical region of central Italy.") == "Tuscia is a historical region of central Italy."
assert W.pulisci("Lazio or Latium ( LAY-shee-əm, US also -shəm; from the original Italian name) is a region.") == "Lazio or Latium is a region."
lungo = "Prima frase abbastanza lunga da contare davvero qualcosa nel testo della scheda. " * 12
t = W.pulisci(lungo)
assert len(t) <= W.MAX_TESTO and t.endswith("."), t

RISPOSTA = {"query": {
    "normalized": [{"from": "tuscia", "to": "Tuscia"}],
    "redirects": [{"from": "Città metropolitana di Prova", "to": "Città metropolitana di Prova (Italia)"}],
    "pages": [
        {"title": "Tuscia", "extract": "La Tuscia è una regione storica dell'Italia centrale, tra Lazio, Umbria e Toscana.",
         "langlinks": [{"lang": "en", "title": "Tuscia"}]},
        {"title": "Città metropolitana di Prova (Italia)", "extract": "La città metropolitana di Prova è un ente locale italiano.",
         "langlinks": []},
        {"title": "Bassa", "extract": "Bassa può riferirsi a varie cose.", "pageprops": {"disambiguation": ""}},
        {"title": "Inesistente", "missing": True}]}}
W.get = lambda url, dati=None, prove=5: RISPOSTA  # niente rete
W.time.sleep = lambda s: None
v = W.voci("it", ["tuscia", "Città metropolitana di Prova", "Bassa", "Inesistente"])
assert set(v) == {"tuscia", "Città metropolitana di Prova"}, v
assert v["tuscia"][0] == "Tuscia" and v["tuscia"][2] == "Tuscia"
assert v["Città metropolitana di Prova"][0] == "Città metropolitana di Prova (Italia)" and v["Città metropolitana di Prova"][2] == ""
c, p, z = W.elenchi(W.RAD)
assert len(c) > 2000 and all(len(x[2]) == 6 for x in c), "codici ISTAT dei comuni"
assert all(k in W.TIPO_PROV for _, k, _ in p.values()), "tipi di ente delle province"
print("prova_wiki: tutto bene")
