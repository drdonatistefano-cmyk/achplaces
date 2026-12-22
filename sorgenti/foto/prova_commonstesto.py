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
    # 22/12/2026 MODO=didascalie: didascalie e gallerie della voce del comune
    (A.didascalie_wikitext("== Monumenti ==\n=== Architetture religiose ===\n[[File:SBP 01.jpg|thumb|upright=1.2|La [[chiesa]] di San Benedetto, ''facciata'']]\n"
                           "<gallery>\nFile:Rocca_x.JPG|La rocca {{sfn|a}}\nSenza prefisso.jpg\n</gallery>\n[[File:Stemma.svg|20px]]"),
     [('SBP 01.jpg', 'La chiesa di San Benedetto, facciata Architetture religiose'), ('Rocca x.JPG', 'La rocca Architetture religiose'),
      ('Senza prefisso.jpg', 'Architetture religiose')]),
    (A.corrisponde_didascalia('Chiesa di San Rocco', 'Bovino', 'La chiesa di San Rocco, facciata'), True),
    (A.corrisponde_didascalia('Chiesa di San Rocco', 'Bovino', 'Il municipio in piazza San Rocco'), False),   # altro tipo di luogo
    (A.corrisponde_didascalia('Palazzo Ducale e Museo diocesano', 'Bovino', 'Il palazzo ducale'), True),      # metà delle parole distintive
    (A.corrisponde_didascalia('Museo della Seta', 'Garlate', 'Panorama del lago'), False),
    (A.corrisponde_didascalia('Centro storico', 'Bovino', 'Il centro storico'), False),              # nome generico: non da qui
    # 22/12/2026 MODO=piste: l'attinenza scritta in meta per scegliere a vista
    (A.attinenza('Torre di San Francesco', 'Agropoli', 'File:Agropoli - Torre San Francesco.jpg Category:Towers in Agropoli'), '1/1c'),
    (A.attinenza('Museo della Seta', 'Garlate', 'File:IMG 2034.jpg'), '0/1'),
    (A.passa_piste('piste-file', '2/3c'), True), (A.passa_piste('piste-file', '3/3'), False),     # senza il comune: omonimi
    (A.passa_piste('piste-cat', '0/2c'), False), (A.passa_piste('piste-voce', '0/2'), True), (A.passa_piste('piste-wiki', ''), False),
]
ok = sum(1 for e, a in casi if e == a)
for i, (e, a) in enumerate(casi):
    if e != a: print('SBAGLIATO caso', i, e, a)
print(f'{ok} su {len(casi)} casi giusti'); sys.exit(0 if ok == len(casi) else 1)
