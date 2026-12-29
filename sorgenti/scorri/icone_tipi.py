#!/usr/bin/env python3
"""Un'icona sua per ogni tipo di luogo (Stefano 29/12/2026 21:49: «voglio una cosa elegante con le icone, stilose»; 21:50: «fai l'analisi di tutte le schede»).

Prima molti tipi avevano la stessa icona (borghi, centri e fontane erano tutti una casetta). Qui ogni tipo ha il suo disegno, tutti a linee e dello stesso tratto:
«v:» viene dalle icone dei temi del viaggio (viaggio/imposta/icone.js, disegnate per le guide), «l:» da Lucide (licenza ISC), il resto è disegnato qui.
Scrive icone_tipi.json {tipo: contenuto dell'svg}; costruisci.py lo mette nella pagina al posto di /*@@ICOTIPI@@*/.
Uso: python3 sorgenti/scorri/icone_tipi.py --lucide CARTELLA/node_modules/lucide-static"""
import argparse, json, re
from pathlib import Path
QUI = Path(__file__).resolve().parent
P = lambda d: '<path d="%s"/>' % d
T = {
 # archeologia
 'Romani': 'v:romani', 'Preistoria': 'v:preistoria', 'Nuragici': 'v:nuraghi', 'Etruschi': 'v:etruschi', 'Tardoantichi': 'v:bizantini', 'Greci': 'v:greci', 'Medievali': 'v:medioevo', 'Fenici': 'l:ship', 'Altro': 'l:circle-ellipsis',
 'Italici': 'v:normanni',
 # monumenti
 'Castelli': 'v:castelli', 'Borghi': 'v:borghi', 'Palazzi': 'v:palazzi', 'Torri': 'v:torri', 'Teatri': 'v:teatri', 'Abbandonati': 'v:abbandonati', 'Fortezze': 'l:shield',
 'Piazze': P('M3 20.500h18M5.500 17.500h13M9 17.500V14h6v3.500M12 14V8M12 8a1.800 1.800 0 1 0 0-3.600A1.800 1.800 0 0 0 12 8zM12 10l3-2M12 10l-3 1.500'),
 'Mura': P('M3 20.500V8h3v2.500h3V8h6v2.500h3V8h3v12.500zM3 14.500h18M8 14.500v6M16 14.500v6M12 10.500v4'),
 'Centri': P('M3 20.500h18M4.500 20.500V11L8 8.500l3.500 2.500v9.500M11.500 20.500V6l3-2.500 3 2.500v14.500M17.500 12h2v8.500M7 14h2M7 17h2M14 9h1M14 13h1M14 17h1'),
 'Ville': P('M3 20.500h18M5 20.500V11.500M19 20.500V11.500M3.500 11.500 12 5l8.500 6.500zM9.500 20.500v-5a2.500 2.500 0 0 1 5 0v5M12 5V2.500'),
 'Monumenti': P('M8 21h8M9 21l.8-14L12 3l2.200 4 .8 14M9.600 10.500h4.800M9.300 16h5.400M5 21h14'),
 'Portici': P('M3 5.500h18M3 8.500h18M4 20.500v-8a4 4 0 0 1 8 0v8M12 20.500v-8a4 4 0 0 1 8 0v8M2.500 20.500h3M10.500 20.500h3M18.500 20.500h3'),
 'Ponti': 'v:mulini',
 'Memoriali': P('M6 20.500V10a6 6 0 0 1 12 0v10.500M3.500 20.500h17M9.500 10.500h5M9.500 14h5'),
 'Fontane': P('M12 20.500v-6M5 14.500h14c0 2.500-2.500 3.500-7 3.500s-7-1-7-3.500zM8 20.500h8M12 11.500V6M12 6c0-2-3.500-2-3.500 1M12 6c0-2 3.500-2 3.500 1M12 6c0-3.500-7-3-7 3M12 6c0-3.500 7-3 7 3'),
 # sacro
 'Santuari': 'v:santuari', 'Duomi': 'v:cattedrali', 'Abbazie': 'v:abbazie', 'Pievi': 'v:pievi', 'Oratori': 'v:cappelle', 'Monti sacri': 'v:eremi', 'Sinagoghe': 'v:ebrei', 'Chiese': P('M3 20.500h18M4.500 20.500V11.500L9.500 7l5 4.500v9M14.500 20.500V6.500L17 3.500l2.500 3v14M9.500 7V3.500M8.200 4.700h2.600M8 20.500V17a1.500 1.500 0 0 1 3 0v3.500M17 9v2.500M9.500 11.500v1'),
 'Basiliche': P('M3 20.500h18M5 20.500v-7h3.500M19 20.500v-7h-3.500M8.500 20.500V9L12 6l3.500 3v11.500M12 6V2.500M10.700 3.700h2.600M12 10.500a1.300 1.300 0 1 0 0 2.600 1.300 1.300 0 0 0 0-2.600zM10.800 20.500v-3a1.200 1.200 0 0 1 2.400 0v3'),
 'Conventi': P('M3 20.500h18M4.500 20.500V11h15v9.500M3.500 11 6 7.500h12l2.500 3.500M7 20.500v-4a1.500 1.500 0 0 1 3 0v4M10.500 20.500v-4a1.500 1.500 0 0 1 3 0v4M14 20.500v-4a1.500 1.500 0 0 1 3 0v4M12 7.500V3M10.500 4.500h3'),
 'Complessi': P('M3 20.500h18M4 20.500v-8l4-3 4 3v8M12 20.500V7l2.500-3L17 7v13.500M17 12.500h3v8M8 9.500V6.500M7 7.500h2M14.500 10v2M7 20.500v-3h2v3'),
 'Battisteri': P('M3 20.500h18M5 20.500V11.500h14v9M4 11.500 12 5l8 6.500M12 5V2.500M9.500 11.500v9M14.500 11.500v9M11 20.500v-3a1 1 0 0 1 2 0v3'),
 'Cimiteri': P('M7 20.500V9.500a5 5 0 0 1 10 0v11M4 20.500h16M12 8.500v7M9.800 10.800h4.400'),
 # musei
 'Pittura': 'l:palette', 'Moderna': 'v:moderna', 'Scienza': 'v:scienza', 'Dimore': 'v:case', 'Archeologici': 'l:amphora', 'Storia': 'l:scroll-text', 'Tecnica': 'l:cog', 'Militari': 'v:guerra', 'Tematici': 'l:puzzle',
 'Etnografici': P('M3.500 20.500 14 10M12.500 8.500l3 3M14 10c-1-3 .5-6 6.500-6.500C20 9.500 17 11 14 10zM5 4v5a2.500 2.500 0 0 0 5 0V4M7.500 4v7.500M7.500 11.500v3'),
 'Ceramica': P('M8.500 3.500h7M9.500 3.500c0 3-4.500 4.500-4.500 9.500 0 3.500 2 6 4 7.500h6c2-1.500 4-4 4-7.500 0-5-4.500-6.500-4.500-9.500M5.300 11h13.400M5.300 15h13.400M8 13h.01M12 13h.01M16 13h.01'),
 'Diocesani': P('M12 3C8.500 5.500 6.500 9 6.500 13v3h11v-3c0-4-2-7.500-5.500-10zM6.500 20h11v-4h-11zM12 6.500V16M9.500 11h5'),
 # natura
 'Spiagge': 'v:isole', 'Parchi': 'v:parchi', 'Laghi': 'v:laghi', 'Giardini': 'v:giardini', 'Panorami': 'v:panorami', 'Montagna': 'v:montagna', 'Cascate': 'v:cascate', 'Grotte': 'v:grotte', 'Riserve': 'l:bird', 'Sentieri': 'l:footprints', 'Orti': 'l:sprout', 'Geositi': 'l:gem',
 'Fiumi': P('M9 3c0 3 5 3.500 5 6.500S6.500 13.500 6.500 17c0 1.800 1 3 2 4M14 3c0 3 5 3.500 5 6.500s-7 4-7 7.500c0 1.800 1 3 2 4M4 6.500v3M3 8h2M20.500 15v3.500M19.500 16.500h2'),
 'Vulcani': P('M2.500 20.500 9 10h6l6.500 10.500zM9 10c1 1.500 2 1.500 3 .3 1 1.200 2 1.200 3-.3M12 7V3M8.500 7.500 7 5M15.500 7.500 17 5'),
 # tradizioni
 'Sapori': 'v:sapori', 'Terme': 'v:terme', 'Mercati': 'v:mercati', 'Botteghe': 'l:hammer', 'Motori': 'l:car', 'Curiosità': 'l:lightbulb',
}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--lucide', required=True); a = ap.parse_args()
    voci = json.loads(re.search(r'ICOVOCI=(\{.*?\});?\s*$', (QUI.parent.parent / 'viaggio/imposta/icone.js').read_text(), re.S | re.M).group(1)); out = {}
    for t, d in T.items():
        if d[:2] == 'v:': d = voci[d[2:]]
        elif d[:2] == 'l:': d = re.sub(r'\s*/>', '/>', re.sub(r'\s+', ' ', re.search(r'<svg[^>]*>(.*)</svg>', (Path(a.lucide) / 'icons' / (d[2:] + '.svg')).read_text(), re.S).group(1))).replace('> <', '><').strip()
        out[t] = d
    doppi = [t for t in out if list(out.values()).count(out[t]) > 1]; assert not doppi, doppi
    (QUI / 'icone_tipi.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); print(len(out), 'icone dei tipi')


if __name__ == '__main__': main()
