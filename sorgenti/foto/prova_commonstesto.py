#!/usr/bin/env python3
"""Prova delle regole della ricerca «commons-testo» (actions_commonstesto.py), senza rete."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_commonstesto as A  # noqa: E402
casi = [
    (A.distintive('Chiesa di San Rocco', 'Pavia'), ['rocco']),
    (A.distintive('Centro storico', 'Pavia'), []),                                  # niente di distintivo: non si cerca
    (A.corrisponde('Chiesa di San Rocco', 'Pavia', 'File:Pavia, chiesa di San Rocco 01.jpg'), True),
    (A.corrisponde('Chiesa di San Rocco', 'Pavia', 'File:Chiesa di San Rocco (Lodi).jpg'), False),   # altro comune
    (A.corrisponde('Palazzo Pigorini', 'Parma', 'File:PalazzoPigorini.jpg Category:Palazzo Pigorini (Parma)'), True),
    (A.corrisponde('Villa Spineda Gasparini Loredan', 'Volpago del Montello', 'File:Villa Spineda Loredan.jpg'), True),   # 2 parole su 3, senza comune
    (A.corrisponde('Museo della cartolina Salvatore Nesi', 'Isera', 'File:Museo Isera.jpg'), False),
    (A.buona('File:Rocca.jpg', 1600, 'CC BY-SA 4.0'), True),
    (A.buona('File:Stemma di Pavia.jpg', 1600, 'CC BY-SA 4.0'), False),
    (A.buona('File:Rocca 1905 cartolina.jpg', 1600, 'Public domain'), False),
    (A.buona('File:Rocca.jpg', 600, 'CC BY-SA 4.0'), False),
    (A.buona('File:Rocca.jpg', 1600, 'All rights reserved'), False),
    (A.buona('File:Rocca.tif', 1600, 'CC0'), False),
    (A.corrisponde_generico('Centro storico', 'Magliano Sabina', 'File:Magliano Sabina panorama.jpg'), True),
    (A.corrisponde_generico('Borgo di Calcata', 'Calcata', 'File:Calcata vecchia 03.jpg'), True),
    (A.corrisponde_generico('Centro storico', 'Magliano Sabina', 'File:Magliano Romano.jpg'), False),
    (A.corrisponde_generico('Museo civico', 'Castel Bolognese', 'File:Castel Bolognese municipio.jpg'), False),
    (A.corrisponde_generico('Museo civico', 'Castel Bolognese', 'File:Castel Bolognese, museo civico.jpg'), True),
    (A.corrisponde_wiki('Palazzo Pigorini', 'Parma', 'Palazzo Pigorini', 0.2), True),          # vicino: basta il titolo
    (A.corrisponde_wiki('Palazzo Pigorini', 'Parma', 'Palazzo Pigorini', 30), False),          # omonimo lontano
    (A.corrisponde_wiki('Chiesa di San Rocco', 'Lodi', 'Chiesa di San Rocco (Lodi)', None), True),
    (A.corrisponde_wiki('Chiesa di San Rocco', 'Lodi', 'Chiesa di San Rocco (Pavia)', None), False),
    (A.corrisponde_vicine('Torre del Fiscale', 'Roma', 'File:Torre del Fiscale 2.jpg'), True),
    (A.corrisponde_vicine('Torre del Fiscale', 'Roma', 'File:Parco degli acquedotti.jpg'), False),
    (round(A.km(44.49, 11.34, 44.50, 11.34), 1), 1.1),
    (A.domanda_file({'file': 'Mores - Dolmen di Sa Coveccada (01).JPG'}, {'a': 1}), {'a': 1, 'titles': 'File:Mores - Dolmen di Sa Coveccada (01).JPG'}),
    (A.domanda_file({'file': 'File:X.jpg'}, {})['titles'], 'File:X.jpg'),
    (A.domanda_file({}, {}), None),
    (A.ricerche_tutte({'n': 'Necropoli di Brodu', 'com': 'Oniferi'})[0], '"Necropoli di Brodu" Oniferi'),
    (A.ricerche_tutte({'n': 'Necropoli di Brodu', 'com': 'Oniferi'})[-1], 'Necropoli di Brodu'),
    (A.voci_wiki({'com': 'Oniferi', 'wiki': ['it:Necropoli di Brodu', 'it:Oniferi', 'it:Necropoli di Brodu']}), [('it', 'Necropoli di Brodu')]),
    (A.voci_wiki({'com': 'Pandino', 'wiki': ['it:Parco del Tormo', 'en:Tormo', 'senza']}), [('it', 'Parco del Tormo'), ('en', 'Tormo')]),
    (A.tiene_voce('Chiesa di San Giovanni', 'Gais', 'Pfarrkirche St. Johannes (Gais)', 0.3), True),     # vicina: va bene in tedesco
    (A.tiene_voce('Chiesa di San Giovanni', 'Gais', 'Pfarrkirche St. Johannes', 5), False),             # lontana e parole diverse
    (A.tiene_voce('Palazzo Pigorini', 'Parma', 'Palazzo Pigorini (Parma)', None), True),
]
ok = sum(1 for e, a in casi if e == a)
for i, (e, a) in enumerate(casi):
    if e != a: print('SBAGLIATO caso', i, e, a)
print(f'{ok} su {len(casi)} casi giusti'); sys.exit(0 if ok == len(casi) else 1)
