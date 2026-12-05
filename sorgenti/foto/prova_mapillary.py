#!/usr/bin/env python3
"""Prova della scelta della foto di Mapillary (actions_mapillary.scegli), senza rete.
Uso: python3 sorgenti/foto/prova_mapillary.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_mapillary as M  # noqa: E402

LA, LO = 45.0, 11.0                      # il luogo
sud = (LO, LA - 0.0003)                  # circa 33 m a sud del luogo
casi = []
ok = 0
def c(nome, foto, atteso):
    global ok
    e = M.scegli(LA, LO, foto)
    e = e['id'] if e else None
    if e == atteso: ok += 1
    else: print('SBAGLIATO:', nome, '→', e)
    casi.append(nome)

c('guarda a nord verso il luogo', [{'id': 'a', 'compass_angle': 2, 'computed_geometry': {'coordinates': list(sud)}}], 'a')
c('guarda a sud, dalla parte opposta', [{'id': 'b', 'compass_angle': 180, 'computed_geometry': {'coordinates': list(sud)}}], None)
c('panoramica scartata', [{'id': 'p', 'is_pano': True, 'compass_angle': 0, 'computed_geometry': {'coordinates': list(sud)}}], None)
c('troppo vicina (sopra il luogo)', [{'id': 'v', 'compass_angle': 0, 'computed_geometry': {'coordinates': [LO, LA - 0.00002]}}], None)
c('tra due, quella più dritta', [{'id': 'x', 'compass_angle': 30, 'computed_geometry': {'coordinates': list(sud)}},
                                  {'id': 'y', 'compass_angle': 5, 'computed_geometry': {'coordinates': list(sud)}}], 'y')
c('direzione calcolata', [round(M.direzione(LA - 0.0003, LO, LA, LO)) == 0] and [{'id': 'd', 'compass_angle': 359, 'computed_geometry': {'coordinates': list(sud)}}], 'd')
print(f'{ok} su {len(casi)} casi giusti')
sys.exit(0 if ok == len(casi) else 1)
