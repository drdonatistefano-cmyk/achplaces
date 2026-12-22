#!/usr/bin/env python3
"""Prova delle regole della ricerca «fonti-ufficiali» (actions_fonti.py), senza rete (22/12/2026)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import actions_fonti as F

NOTE = ('In applicazione del principio open by default ai sensi dell\'articolo 52 del decreto legislativo 7 marzo 2005, n. 82 (CAD) '
        'e salvo dove diversamente specificato (compresi i contenuti incorporati di terzi), i dati, i documenti e le informazioni '
        'pubblicati sul sito sono rilasciati con licenza CC-BY 4.0. Gli utenti sono quindi liberi di condividere per qualsiasi '
        'fine, anche commerciale con il solo onere di attribuzione.')
PAG = ('<html><head><meta property="og:image" content="/img/logo-comune.png"><meta content="https://x.it/foto/rocca-grande.jpg" name="twitter:image">'
       '<style>a{}</style></head><body><main><img src="/media/stemma.svg"><img data-src="/media/rocca.jpg" '
       'srcset="/media/rocca-400.jpg 400w, /media/rocca-1600.jpg 1600w"><p>La rocca</p></main><footer>'
       '<a href="/it/note-legali">Note legali</a> <a href="/privacy">Privacy</a> <a href="https://altro.it/legal">Legal</a> '
       '<a href="/crediti.pdf">Crediti</a><a href="mailto:a@b.it">Scrivi</a><a href="/it/copyright">©</a></footer><script>var cc="CC BY";</script></body></html>')
# integra13.py è un programma che scrive subito: della sua regola «stesso file» si prova la sola funzione
import re as _re, pathlib as _pl
_ns = {}
exec(_re.search(r'(?s)def stesso_file.*?\n\n', (_pl.Path(F.__file__).parent / 'integra13.py').read_text(encoding='utf-8')).group(0), _ns)
stesso = _ns['stesso_file']
CASA = ('<html><head><meta property="og:image" content="/upload/Seo2.jpg"><meta name="twitter:image" content="/upload/Seo2.jpg"></head>'
        '<body><img src="/media/rocca.jpg"></body></html>')
CASI = [
    (F.classifica([NOTE]), 'libera: CC BY 4.0'),
    (F.classifica(['I contenuti sono distribuiti con licenza Creative Commons Attribuzione - Non commerciale 4.0']), 'nc'),
    (F.classifica(['Licenza CC BY-NC-SA 3.0 IT']), 'nc'),
    (F.classifica(['Creative Commons Attribuzione - Non opere derivate 3.0']), 'nd'),
    (F.classifica(['Salvo diversa indicazione i contenuti sono rilasciati in CC BY-SA 4.0']), 'libera: CC BY-SA 4.0'),
    (F.classifica(['I dati sono pubblicati con licenza IODL 2.0']), 'libera: IODL 2.0'),
    (F.classifica(['© 2026 Pro Loco. Tutti i diritti riservati. Riproduzione vietata']), 'riservati'),
    (F.classifica(['Benvenuti nel sito']), 'non dichiarata'),
    # se un sito dichiara insieme una licenza libera per i dati e un divieto per le immagini, vince il divieto
    (F.classifica(['Dati in CC BY 4.0', 'Le immagini sono in CC BY-NC-ND']), 'nc'),
    (F.link_legali(PAG, 'https://www.comune.x.it/it/luoghi/rocca'), ['https://www.comune.x.it/it/note-legali', 'https://www.comune.x.it/it/copyright']),
    ('CC BY' in F.testo_di(PAG), False),                                  # gli script non contano
    (F.frasi_licenza('aaa ' * 80 + NOTE)[0].count('CC-BY 4.0'), 1),
    (F.immagini_pagina(PAG, 'https://www.comune.x.it/it/luoghi/rocca'),
     ['https://x.it/foto/rocca-grande.jpg', 'https://www.comune.x.it/media/rocca-1600.jpg', 'https://www.comune.x.it/media/rocca.jpg']),
    (F.unicodedata_slug('bovino-fg--castello-ducale').endswith('.webp'), True),
    # 22/12/2026 (prova r64): le immagini social della pagina di casa sono di tutto il sito (stemma, immagine di ripiego)
    (F.sociali_pagina(CASA, 'https://www.comune.x.it/'), ['https://www.comune.x.it/upload/Seo2.jpg', 'https://www.comune.x.it/upload/Seo2.jpg']),
    (F.senza_quelle_del_sito(['http://comune.x.it/upload/seo2.jpg?v=3', 'https://www.comune.x.it/media/rocca-1600.jpg'],
                             F.sociali_pagina(CASA, 'https://www.comune.x.it/')), ['https://www.comune.x.it/media/rocca-1600.jpg']),
    (F.senza_quelle_del_sito(['https://www.comune.x.it/media/rocca.jpg'], []), ['https://www.comune.x.it/media/rocca.jpg']),
    # distintivi dei servizi pubblici e dei canali: mai la foto del luogo
    (F.immagini_pagina('<img src="/img/okW2B2.png"><img src="/img/pollicaNoName.webp"><img src="/img/SPID-accesso.png">'
                       '<img src="/img/pagoPA.png"><img src="/foto/pieve.jpg">', 'https://www.comune.x.it/it/luoghi/pieve'),
     ['https://www.comune.x.it/foto/pieve.jpg']),
    # foto di altri riusate dal sito (giro r65: una chiesa fotografata da RaBoe per Wikimedia sul sito di un Comune)
    (F.immagini_pagina('<img src="/img/S_Benedetto_in_Perillis_20RaBoe.jpg"><img src="/img/shutterstock_123.jpg">'
                       '<img src="/img/pixabay-cervo.jpg"><img src="/foto/museo.jpg">', 'https://www.comune.x.it/it/luoghi/museo'),
     ['https://www.comune.x.it/foto/museo.jpg']),
    # MODO=comuni (22/12/2026): licenza solo con la nota nazionale e senza divieti; pagina proprio di quel luogo
    (F.licenza_stretta([NOTE]), True),
    (F.licenza_stretta([NOTE, 'Le immagini non possono essere riprodotte: tutti i diritti riservati']), False),
    (F.licenza_stretta(['Contenuti in Creative Commons']), False),
    (F.e_la_pagina('Chiesa di San Rocco', 'Chiari', 'Chiesa di San Rocco'), True),
    (F.e_la_pagina('Chiesa di San Rocco', 'Chiari', 'Chiesa di San Lorenzo'), False),
    (F.e_la_pagina('Chiesa di San Rocco', 'Chiari', 'Via San Rocco'), False),
    (F.collegamenti('<a href="/it/luoghi/1#x">Rocca</a><a href="/a.pdf">P</a><a href="https://altro.it/">A</a>', 'https://www.comune.x.it/'),
     [('https://www.comune.x.it/it/luoghi/1', 'Rocca')]),
    (F.scritta_da_indirizzo('https://www.comune.x.it/luogo/chiesa-di-san-rocco/'), 'chiesa di san rocco'),
    (stesso([0, 0, 0, 'https://www.comune.a.it/x', 0, 'museo.jpg', 0, 0, 'aaa']) == stesso([0, 0, 0, 'https://www.comune.b.it/x', 0, 'museo.jpg', 0, 0, 'bbb']), False),
    (stesso([0, 0, 0, 'https://commons.wikimedia.org/wiki/File:X.jpg', 0, 'X.jpg', 'piste']), 'X.jpg'),
]
ok = sum(1 for a, b in CASI if a == b)
for i, (a, b) in enumerate(CASI):
    if a != b: print('SBAGLIATO caso', i, repr(a)[:300], '≠', repr(b)[:300])
print(ok, 'su', len(CASI), 'casi giusti'); sys.exit(0 if ok == len(CASI) else 1)
