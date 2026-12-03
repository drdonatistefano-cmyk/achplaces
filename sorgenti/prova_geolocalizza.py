#!/usr/bin/env python3
"""Prova di sorgenti/geolocalizza.py con dati finti (niente rete): nomi, indirizzi, distanze, risposte di Overpass."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geolocalizza as G

ok = tot = 0


def prova(nome, cond, dett=''):
    global ok, tot
    tot += 1
    ok += bool(cond)
    if not cond:
        print('KO', nome, dett)


ROMA = [41.8933, 12.4829]
OGG = [
    [['Colosseo', 'Anfiteatro Flavio'], 41.8902, 12.4922, 'oggetto'],
    [['Basilica di San Clemente'], 41.8893, 12.4975, 'oggetto'],
    [['Chiesa di San Clemente'], 42.30, 12.90, 'oggetto'],                  # omonimo lontano
    [['Sala Estense'], 44.8380, 11.6200, 'oggetto'],
    [['Castello Estense'], 44.8378, 11.6198, 'oggetto'],
    [['Via dei Fori Imperiali'], 41.8925, 12.4880, 'via'],
    [['Piazza Navona'], 41.8992, 12.4731, 'oggetto'],
    [['Torre Argentina'], 41.8957, 12.4767, 'luogo'],
]
CIV = [['Via dei Fori Imperiali', '1', 41.8930, 12.4865]]

# nomi
p = {'nome': 'Colosseo (Anfiteatro Flavio)', 'c': ROMA, 'com': 'Roma'}
prova('nome con parentesi', G.per_nome(p, OGG, 18) == [41.8902, 12.4922], G.per_nome(p, OGG, 18))
p = {'nome': 'Basilica di San Clemente', 'c': ROMA, 'com': 'Roma'}
prova('nome esatto, omonimo lontano scartato', G.per_nome(p, OGG, 18) == [41.8893, 12.4975])
p = {'nome': 'Castello Estense', 'c': [44.8381, 11.6198], 'com': 'Ferrara'}
prova('«Castello Estense» non è «Sala Estense»', G.per_nome(p, OGG, 8) == [44.8378, 11.6198])
p = {'nome': 'Museo del Nulla', 'c': ROMA, 'com': 'Roma'}
prova('nessun abbinamento inventato', G.per_nome(p, OGG, 18) is None)
p = {'nome': 'Piazza Navona', 'c': [45.0, 9.0], 'com': 'Pavia'}
prova('troppo lontano dal comune: scartato', G.per_nome(p, OGG, 8) is None)
p = {'nome': 'Fori Imperiali', 'c': ROMA, 'com': 'Roma'}
prova('una via non vale come luogo per nome', G.per_nome(p, OGG, 18) is None)

# indirizzi
prova('via e civico', G.leggi_indirizzo('Via dei Fori Imperiali 1, 00186 Roma') == ('Via dei Fori Imperiali', '1', None),
      G.leggi_indirizzo('Via dei Fori Imperiali 1, 00186 Roma'))
prova('piazza senza civico', G.leggi_indirizzo('Piazza Carignano, Torino')[0] == 'Piazza Carignano')
prova('località', G.leggi_indirizzo('Località Pian del Lago, 53035 Monteriggioni')[2] == 'Pian del Lago')
prova('solo comune: niente', G.leggi_indirizzo('Agrigento') == (None, None, None))
p = {'nome': 'X', 'c': ROMA, 'com': 'Roma', 'ind': 'Via dei Fori Imperiali 1, 00186 Roma'}
prova('civico trovato', G.per_indirizzo(p, OGG, CIV, 18) == ([41.8930, 12.4865], 'n'))
p = {'nome': 'X', 'c': ROMA, 'com': 'Roma', 'ind': 'Via dei Fori Imperiali 7, 00186 Roma'}
prova('civico assente: centro della via', G.per_indirizzo(p, OGG, CIV, 18) == ([41.8925, 12.4880], 's'))
p = {'nome': 'X', 'c': ROMA, 'com': 'Roma', 'ind': 'Roma'}
prova('indirizzo vuoto: nessun punto', G.per_indirizzo(p, OGG, CIV, 18) == (None, None))

# risposta di Overpass
d = {'elements': [{'type': 'node', 'lat': 41.1, 'lon': 12.1, 'tags': {'name': 'Pieve', 'alt_name': 'Pieve vecchia'}},
                  {'type': 'way', 'center': {'lat': 41.2, 'lon': 12.2}, 'tags': {'name': 'Via Roma', 'highway': 'residential'}},
                  {'type': 'node', 'lat': 41.3, 'lon': 12.3, 'tags': {'addr:street': 'Via Roma', 'addr:housenumber': '3'}},
                  {'type': 'node', 'tags': {'name': 'senza punto'}}]}
o, c = G.compatta(d)
prova('compatta: oggetti', o == [[['Pieve', 'Pieve vecchia'], 41.1, 12.1, 'oggetto'], [['Via Roma'], 41.2, 12.2, 'via']], o)
prova('compatta: civici', c == [['Via Roma', '3', 41.3, 12.3]], c)
prova('raggio natura più largo', G.raggio({'cat': 'natura', 'com': 'X'}, 1) > G.raggio({'cat': 'sacro', 'com': 'X'}, 1))

# estratto: punti dalle geometrie e lettura dei file geojsonseq
prova('punto di una via', G._punto({'type': 'LineString', 'coordinates': [[12.0, 41.0], [12.1, 41.1], [12.2, 41.2]]}) == (41.1, 12.1))
prova('punto di un poligono', G._punto({'type': 'Polygon', 'coordinates': [[[12, 41], [12, 42], [13, 42], [13, 41]]]}) == (41.5, 12.5))
prova('geometria strana: nessun punto', G._punto({'type': 'Point'}) is None)
import tempfile, os
with tempfile.NamedTemporaryFile('w', delete=False, suffix='.geojsonseq') as fh:
    fh.write('\x1e{"type":"Feature","properties":{"name":"A"},"geometry":{"type":"Point","coordinates":[1,2]}}\n\x1erotto\n')
prova('geojsonseq: righe buone lette, rotte saltate', [x['properties']['name'] for x in G._leggi_seq(fh.name)] == ['A'])
os.unlink(fh.name)

print(f'prova geolocalizza: {ok} su {tot} riuscite')
sys.exit(0 if ok == tot else 1)
