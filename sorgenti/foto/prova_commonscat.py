#!/usr/bin/env python3
"""Prova delle regole della ricerca per categorie di Commons (actions_commonscat), senza rete."""
import os, sys, tempfile
os.environ['OUT_FOTO'] = tempfile.mkdtemp() + '/'
c = tempfile.mktemp(); open(c, 'w').write('[{"com": "X", "istat": "000001", "luoghi": []}]'); os.environ['CODA'] = c   # coda per comune, come nel flusso
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_commonscat as A  # noqa: E402
casi = [
    (A.corrisponde('Category:Porta Portello (Padua)', A.distinte('Porta Portello')), True),
    (A.corrisponde('Category:Churches in Padua', A.distinte('Porta Portello')), False),
    (A.corrisponde("Category:Chiesa di Sant'Antonio Abate (Aversa)", A.distinte("Chiesa di Sant'Antonio")), True),
    (A.corrisponde('Category:Centro storico (Aversa)', A.distinte('Centro storico')), False),   # nessuna parola distintiva
    (bool(A.BRUTTI.search('File:Stemma di Aversa.svg')), True),
    (bool(A.BRUTTI.search('File:Aversa - Chiesa di Sant Antonio 01.jpg')), False),
]
ok = sum(1 for e, a in casi if e == a)
for i, (e, a) in enumerate(casi):
    if e != a: print('SBAGLIATO caso', i)
print(f'{ok} su {len(casi)} casi giusti'); sys.exit(0 if ok == len(casi) else 1)
