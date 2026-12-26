#!/usr/bin/env python3
"""Prova di inventario.py: riconoscere lo stesso luogo, non confondere luoghi diversi, le famiglie, il confronto."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from inventario import uguali, famiglia, confronta, leggi_guida, semplice, riconosci, griglia, accanto
male = 0
def p(n, ok):
    global male; male += not ok; print('ok  ' if ok else 'MALE', n)
p('nome identico', uguali('Rocca Meli Lupi', 'rocca Meli Lupi'))
p('nome più lungo', uguali('Chiesa di San Petronio', 'Basilica di San Petronio', 'Bologna'))
p('castello del comune', uguali('Castello di Soragna', 'Castello', 'Soragna', .1))
p('santi diversi', not uguali('Chiesa di San Pietro', 'Chiesa di San Paolo', 'X'))
p('generi diversi', not uguali('Museo Farnese', 'Villa Farnese', 'Caprarola'))
p('chiesa e palazzo vicini', not uguali('Chiesa di San Rocco', 'Palazzo Rocco', 'X', .05))
p('vicini con una parola', uguali('Chiesa di Santa Maria Assunta in Cielo', 'Pieve dell’Assunta', 'X', .1))
p('lontani senza nome', not uguali('Castello', 'Castello di Soragna', 'Soragna', 3))
p('fantasma', famiglia(['frazione', 'città fantasma']) == 'abbandonati')
p('stazione fuori', famiglia(['stazione ferroviaria']) == '')
p('chiesa', famiglia(['chiesa cattolica', 'edificio']) == 'sacro')
p('nuraghe', famiglia(['nuraghe']) == 'archeologia')
p('piazza', famiglia(['piazza']) == 'monumenti')
x = lambda n, **k: dict(dict(w='Q1', n=n, f='sacro', c='X', q=[44, 11], foto='a.jpg', mic='', s=1), **k)
g = [{'id': 'x--chiesa-di-san-rocco', 'n': 'Chiesa di San Rocco', 'n2': '', 'q': [44, 11.001], 'mic': []}]
a, b = confronta([x('chiesa di San Rocco'), x('Torre dei Lambardi', f='castelli')], g, {'x--chiesa-di-san-rocco'})
p('una nuova e una foto', [y['n'] for y in a] == ['Torre dei Lambardi'] and b[0]['p'] == 'x--chiesa-di-san-rocco')
p('frazione qualunque in fondo', semplice({'f': 'borghi', 't': ['frazione']}) and not semplice({'f': 'borghi', 't': ['frazione', 'borgo']}))
p('nome del comune dentro un nome più lungo', uguali('Pompei', 'Area archeologica di Pompei', 'Pompei', .3) and uguali('Paestum', 'Area archeologica e templi di Paestum', 'Capaccio Paestum', .2))
p('castello e chiesa di San Pietro restano due', not uguali('Castello di San Pietro', 'Chiesa di San Pietro', 'X', .1))
CG = {'118006': ('Cagliari', 'CA', 'cagliari-ca')}; GG = {'118006': [1], '092009': []}
p('codice cambiato in Sardegna', riconosci(GG, CG, {'092009': {'n': 'Cagliari', 'pv': 'CA', 'w': 'Q'}}) == [] and '092009' in CG and GG['092009'] == [1])
p('in guida sotto il comune accanto', bool(accanto({'n': 'Villa Emo', 'q': [45.7, 11.99]}, griglia({'z': [{'id': 'a', 'n': 'Villa Emo', 'n2': '', 'q': [45.701, 11.991], 'mic': []}]}))))
G, C = leggi_guida(); p('guida letta', len(C) > 2800 and sum(1 for l in G.values() for y in l if y['id']) > 17000)
sys.exit(male)
