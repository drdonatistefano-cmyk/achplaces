#!/usr/bin/env python3
"""Prova delle regole della ricerca «wikidata» (actions_wikidata.py e gen_coda_wikidata.py), senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_wikidata as A  # noqa: E402
import gen_coda_wikidata as G  # noqa: E402
coda = [{'p': 'a', 'file': 'x.jpg'}, {'p': 'b', 'file': 'y.jpg'}, {'p': 'c'}, {'p': 'd', 'file': 'z.jpg'}]
casi = [
    (A.licenza_libera('CC BY-SA 4.0'), True),
    (A.licenza_libera('Public domain'), True),
    (A.licenza_libera('Non-free media'), False),
    (A.licenza_libera(''), False),
    (A.nome_img('roma-rm--arco-di-giano').endswith('.webp') and len(A.nome_img('roma-rm--arco-di-giano')) <= 52, True),
    ([x['p'] for x in A.mio_gruppo(coda, 0, 2)], ['a']),            # «c» senza file non si scarica
    ([x['p'] for x in A.mio_gruppo(coda, 1, 2)], ['b', 'd']),
    (G.somiglia('Arco di Giano', 'Arco di Giano', 'Roma'), 1.0),
    (G.somiglia('Villa Bighi, casa museo di Dante Bighi', 'Villa Bighi', 'Copparo') > 0, True),   # nome di Wikidata contenuto
    (G.somiglia('Terme di Castel San Pietro', 'Castel San Pietro Terme', 'Castel San Pietro Terme'), 0),   # è il comune
    (G.somiglia('Museo del teatro', 'Teatro Verdi', 'Cesena'), 0),
    (G.somiglia('Chiesa di San Rocco', 'Chiesa di San Michele', 'X'), 0),
]
ok = sum(1 for e, a in casi if e == a)
for i, (e, a) in enumerate(casi):
    if e != a: print('SBAGLIATO caso', i, e, a)
print(f'{ok} su {len(casi)} casi giusti'); sys.exit(0 if ok == len(casi) else 1)
