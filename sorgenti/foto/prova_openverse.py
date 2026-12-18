#!/usr/bin/env python3
"""Prova delle regole di scelta della quindicesima ricerca (Openverse, actions_openverse.py), senza rete.
Uso: python3 sorgenti/foto/prova_openverse.py"""
import os, sys, tempfile
os.environ['CODA'] = os.path.join(tempfile.mkdtemp(), 'coda.json'); open(os.environ['CODA'], 'w').write('[]')
os.environ['OUT_FOTO'] = tempfile.mkdtemp() + '/'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_openverse as A  # noqa: E402
casi = [
    ({'n': 'Porta Portello', 'com': 'Padova'}, {'title': 'Porta Portello, Padova', 'tags': []}, True),
    ({'n': 'Porta Portello', 'com': 'Padova'}, {'title': 'Padova, Prato della Valle', 'tags': []}, False),   # manca «portello»
    ({'n': 'Porta Portello', 'com': 'Padova'}, {'title': 'Porta Portello', 'tags': [{'name': 'padua'}]}, False),  # manca il comune
    ({'n': 'Centro storico', 'com': 'Cossignano'}, {'title': 'Cossignano', 'tags': [{'name': 'italy'}]}, True),
    ({'n': 'Castello Ruspoli', 'com': 'Nemi'}, {'title': 'Nemi, Castello Ruspoli - mappa', 'tags': []}, False),  # mappa
    ({'n': "Chiesa di Sant'Antonio", 'com': 'Aversa'}, {'title': 'Aversa chiesa di Sant Antonio', 'tags': []}, True),
    ({'n': 'Museo del Duomo', 'com': 'Ravello'}, {'title': 'Duomo', 'tags': [{'name': 'ravello'}]}, True),
]
ok = 0
for x, r, atteso in casi:
    e = A.buono(x, r)
    if e == atteso: ok += 1
    else: print('SBAGLIATO:', x, r, '→', e)
# 18/12/2026 giro largo: basta il comune (la foto si guarda poi a vista)
largo = [
    ({'n': 'Lavatoio pubblico liberty', 'com': 'Villacidro'}, {'title': 'Villacidro, Sud Sardegna', 'tags': []}, True),
    ({'n': 'Lavatoio pubblico liberty', 'com': 'Villacidro'}, {'title': 'Sud Sardegna', 'tags': [{'name': 'sardinia'}]}, False),
    ({'n': 'Castello Ruspoli', 'com': 'Nemi'}, {'title': 'Nemi mappa', 'tags': []}, False),
]
for x, r, atteso in largo:
    e = A.buono_largo(x, r); casi.append(None)
    if e == atteso: ok += 1
    else: print('SBAGLIATO (largo):', x, r, '→', e)
print(f'{ok} su {len(casi)} casi giusti')
sys.exit(0 if ok == len(casi) else 1)
