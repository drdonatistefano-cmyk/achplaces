#!/usr/bin/env python3
"""Prova di actions_foto12.py senza rete: codici MiC, abbinamento WLM per vicinanza e nome, scarto dei file doppi."""
import json, os, sys, tempfile
T = tempfile.mkdtemp()
os.environ.update(OUT_FOTO=T + '/', CODA=T + '/coda.json', NO_PUSH='1')
coda = [{'p': 'orte-vt--fontana-ipogea', 'n': 'Fontana ipogea', 'com': 'Orte', 'istat': '056042', 'reg': 'lazio', 'lat': 42.46, 'lng': 12.386, 'mic': ['DBUnico.111']},
        {'p': 'orte-vt--area-archeologica-di-seripola', 'n': 'Area archeologica di Seripola', 'com': 'Orte', 'istat': '056042', 'reg': 'lazio', 'lat': 42.47, 'lng': 12.40},
        {'p': 'orte-vt--orte-sotterranea', 'n': 'Orte sotterranea', 'com': 'Orte', 'istat': '056042', 'reg': 'lazio', 'clat': 42.46, 'clng': 12.38},
        {'p': 'x-vt--torre-a', 'n': 'Torre Alfa', 'com': 'X', 'istat': '1', 'reg': 'lazio', 'lat': 42.0, 'lng': 12.0},
        {'p': 'x-vt--torre-b', 'n': 'Torre Alfa vecchia', 'com': 'X', 'istat': '1', 'reg': 'lazio', 'lat': 42.0, 'lng': 12.0}]
json.dump(coda, open(T + '/coda.json', 'w'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_foto12 as A
A.prop_dbunico = lambda: 'P9999'
A.elementi_mic = lambda p: {'111': ('Orte fontana.jpg', 'Q1')}
A.elementi_wlm = lambda: [{'q': 'Q2', 'n': 'Porto di Seripola', 'lat': 42.4705, 'lng': 12.4003, 'file': 'Seripola porto.jpg'},
                          {'q': 'Q2', 'n': 'Porto di Seripola', 'lat': 42.4705, 'lng': 12.4003, 'file': 'Seripola porto.jpg'},
                          {'q': 'Q3', 'n': 'Duomo di Orte', 'lat': 42.4601, 'lng': 12.3801, 'file': 'Orte duomo.jpg'},
                          {'q': 'Q4', 'n': 'Torre Alfa', 'lat': 42.0001, 'lng': 12.0001, 'file': 'Torre Alfa.jpg'}]
presi = []
A.F.scarica = lambda lotto: presi.extend((x['p'], x['file'], x['via']) for x in lotto)
A.main()
esiti = [
    (('orte-vt--fontana-ipogea', 'Orte fontana.jpg', 'wikidata-codice-mic') in presi, 'codice MiC «DBUnico.111» → foto dell\'elemento con id 111'),
    (('orte-vt--area-archeologica-di-seripola', 'Seripola porto.jpg', 'wikidata-wlm') in presi, 'WLM vicino col nome giusto'),
    (not any(p == 'orte-vt--orte-sotterranea' for p, _, _ in presi), 'il duomo vicino non va a «Orte sotterranea» (nome diverso)'),
    (not any(p.startswith('x-vt') for p, _, _ in presi), 'stessa foto per due luoghi: scartata per entrambi'),
]
for ok, t in esiti:
    if not ok: print('NO ', t, presi)
n = sum(1 for e in esiti if e[0]); print(f'prova foto12: {n} su {len(esiti)} riuscite'); sys.exit(0 if n == len(esiti) else 1)
