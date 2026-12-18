#!/usr/bin/env python3
"""Prova del giro degli indirizzi di Cerca mappa (18/12/2026): giusto_ind() tiene il punto solo dentro il comune e con la
via della scheda (o il comune) nell'indirizzo letto sulla mappa. Senza rete e senza browser."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cerca_mappa as C
p = {"pid": "x", "com": "Mordano", "c": [44.39772, 11.81053], "r": 8, "ind": "Via Sant'Eustachio 22, Mordano"}
casi = [
    (C.giusto_ind(p, {"lat": 44.398, "lon": 11.81, "nome": "Via Sant'Eustachio, 22", "indirizzo": "Via Sant'Eustachio, 22, 40027 Mordano BO"}), True),
    (C.giusto_ind(p, {"lat": 44.398, "lon": 11.81, "nome": "Teatro", "indirizzo": "Via Roma 1, 40027 Mordano BO"}), True),   # stesso comune
    (C.giusto_ind(p, {"lat": 44.398, "lon": 11.81, "nome": "Teatro", "indirizzo": "Via Roma 1, 40026 Imola BO"}), False),   # altro comune, altra via
    (C.giusto_ind(p, {"lat": 45.0, "lon": 11.81, "nome": "Via Sant'Eustachio", "indirizzo": "Via Sant'Eustachio, Mordano"}), False),   # fuori dal raggio
    (C.giusto_ind(p, None), False),
    (C.giusto_ind({**p, "ind": "Piazza Garibaldi 2, Bagnolo in Piano", "com": "Bagnolo in Piano"}, {"lat": 44.398, "lon": 11.81, "nome": "Piazza Garibaldi", "indirizzo": "Piazza Garibaldi, 2, 42011 Bagnolo In Piano RE"}), True),
]
ok = sum(1 for e, a in casi if e == a)
for i, (e, a) in enumerate(casi):
    if e != a: print("SBAGLIATO caso", i, e, a)
print(f"prova cerca mappa indirizzi: {ok} su {len(casi)} riuscite")
sys.exit(0 if ok == len(casi) else 1)
