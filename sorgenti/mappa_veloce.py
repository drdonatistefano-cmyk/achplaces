#!/usr/bin/env python3
"""Mappa di Places: il nuovo aspetto dal primo istante (Stefano 30/11/2026 19:26: «quando metto su mappa si vede la
precedente per un momento inoltre il sito è un po' lento, va a scatti soprattutto nella mappa»).

mappa_carta.py (copia gemella con Dinners, non si tocca da qui) mette lo stile e i programmi della carta in fondo alla
pagina: finché il telefono non arriva in fondo e non scarica Leaflet (180 KB) si vede la vecchia videata (Stai
guardando, Nascondi luoghi, elenco). Questo programma, solo per Places, dopo mappa_carta.py:
  1. sposta in testa alla pagina lo stile della carta e i fogli di Leaflet, e chiede subito i tre programmi (preload);
  2. in testa accende window.CARTA_VERA (la vecchia mappa non si ridisegna più di nascosto: mappa_tpl.html) e la classe
     «sopra-attesa»: sul telefono i comandi della vecchia videata restano nascosti finché la carta non è pronta
     (sopra.js toglie la classe; dopo 8 secondi si toglie comunque, così la pagina non resta mai vuota).
Si può rilanciare: una pagina già fatta resta uguale. Se manca un punto d'aggancio non tocca niente e lo scrive.
Uso: python3 mappa_veloce.py filtri.html      Prova: prova_mappa_veloce.py
"""
import re
import sys

SEGNO = '<script id="carta-vera">'
TESTA = (SEGNO + "window.CARTA_VERA=1;document.documentElement.classList.add('sopra-attesa');"
         "setTimeout(function(){document.documentElement.classList.remove('sopra-attesa')},8000)</script>\n"
         '<link rel="preload" as="script" href="lib/mappa/leaflet.js">'
         '<link rel="preload" as="script" href="lib/mappa/leaflet.markercluster.js">'
         '<link rel="preload" as="script" href="lib/mappa/sopra.js">\n'
         '<style id="sopra-attesa">#lmap{position:absolute;inset:0;z-index:0;background:#e8e2d6}'
         '@media (max-width:759px){html.sopra-attesa #top,html.sopra-attesa #zoom,html.sopra-attesa #list,'
         'html.sopra-attesa #lbtn,html.sopra-attesa #hint,html.sopra-attesa #filt,html.sopra-attesa #veil'
         '{visibility:hidden!important}html.sopra-attesa body,html.sopra-attesa #app{background:#e8e2d6!important}}</style>\n')
FOGLI = '<link rel="stylesheet" href="lib/mappa/leaflet.css"><link rel="stylesheet" href="lib/mappa/MarkerCluster.css">\n'


def trasforma(t):
    """(pagina nuova, esito) oppure (None, motivo)"""
    if SEGNO in t:
        return t, 'già fatta'
    if t.count('</head>') != 1:
        return None, 'manca </head> (o ce n\'è più di uno)'
    m = re.search(r'<style id="sopra-css">.*?</style>\n?', t, flags=re.S)
    if not m or t.count(FOGLI) != 1:
        return None, 'manca lo stile della carta (mappa_carta.py non ha girato?)'
    stile = m.group(0)
    t = t.replace(stile, '', 1).replace(FOGLI, '', 1)
    i = t.index('</head>')
    return t[:i] + TESTA + FOGLI + stile + t[i:], 'fatta'


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    t = open(argv[0], encoding='utf-8').read()
    nuova, esito = trasforma(t)
    if nuova is None:
        print(f'mappa_veloce: ATTENZIONE, {argv[0]} lasciata com\'era ({esito})')
        return 0
    if nuova != t:
        open(argv[0], 'w', encoding='utf-8').write(nuova)
    print(f'mappa_veloce: {argv[0]} {esito}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
