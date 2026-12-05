#!/usr/bin/env python3
"""Prova delle licenze accettate dalla ricerca Europeana (actions_europeana.licenza), senza rete."""
import os, sys, tempfile
os.environ['OUT_FOTO'] = tempfile.mkdtemp() + '/'
c = tempfile.mktemp(); open(c, 'w').write('[]'); os.environ['CODA'] = c; os.environ['CODA_EU'] = c
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_europeana as E  # noqa: E402
casi = [('http://creativecommons.org/licenses/by-sa/4.0/', 'CC BY-SA 4.0'), ('http://creativecommons.org/licenses/by/3.0/', 'CC BY 3.0'),
        ('http://creativecommons.org/publicdomain/mark/1.0/', 'Public domain'), ('http://creativecommons.org/publicdomain/zero/1.0/', 'CC0'),
        ('http://rightsstatements.org/vocab/InC/1.0/', None), ('http://creativecommons.org/licenses/by-nc/4.0/', None)]
ok = sum(1 for r, a in casi if E.licenza(r) == a)
for r, a in casi:
    if E.licenza(r) != a: print('SBAGLIATO', r, E.licenza(r))
print(f'{ok} su {len(casi)} casi giusti'); sys.exit(0 if ok == len(casi) else 1)
