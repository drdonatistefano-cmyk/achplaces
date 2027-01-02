#!/usr/bin/env python3
"""Bologna: luoghi mancanti (Stefano 3/12/2026 21:27: «perché non c'è il museo di San Colombano a Bologna? hai guardato
bene tutti i musei, tutti i luoghi di interesse?»; 21:31: «fai un controllo in tutte le città italiane, dobbiamo avere tutto»).

Bologna aveva 45 luoghi scritti a mano all'inizio (places-bologna.js), prima della regola «tutti i luoghi del MiC inseriti
o scartati con motivo». Qui i luoghi aggiunti, ognuno dalla pagina ufficiale letta il 3/12/2026 (Bologna Welcome, Sistema
Museale di Ateneo, Genus Bononiae, Musei Civici, Biblioteca Universitaria); nessun fatto è preso da altrove. Le coordinate
vengono dalle pagine dell'Università quando le danno, le altre da OpenStreetMap (Xweb «indirizzo», 3/12/2026).
Questo programma aggiunge i luoghi in fondo a places-bologna.js (una volta sola: se l'id c'è già, non lo riscrive) e scrive
gli scarti con il motivo in bologna-scarti.txt. Uso: python3 sorgenti/data/bologna-aggiunte.py
"""
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
BW = "https://www.bolognawelcome.com/it/luoghi/"
SMA = "https://sma.unibo.it/it/il-sistema-museale/"


def L(id, name, cat, sub, ll, desc, why, address, price, free, official, sources, mic="", card=False, unesco=False,
      view=False, indoor=True, status="ok", statusNote="", hours="Orari sul sito ufficiale", booking="No",
      duration="1 h", access="Da verificare"):
    return dict(id=id, name=name, mic=mic, cat=cat, sub=sub, lat=ll[0] if ll else None, lng=ll[1] if ll else None, desc=desc,
                why=why, address=address, price=price, free=free, card=card, unesco=unesco, view=view, indoor=indoor,
                status=status, statusNote=statusNote, hours=hours, booking=booking, duration=duration, access=access,
                official=official, sources=sources)


COORD = json.load(open(os.path.join(QUI, "bologna-coord.json"), encoding="utf-8")) if os.path.exists(os.path.join(QUI, "bologna-coord.json")) else {}

NUOVI = [
    L("san-colombano", "San Colombano – Collezione Tagliavini", "musei", "Tematici", COORD.get("san-colombano"),
      "Complesso nato dal VII secolo attorno alla chiesa voluta dal vescovo Pietro I; ospita la Collezione Tagliavini: oltre novanta strumenti musicali antichi, quasi tutti funzionanti, dai clavicembali ai pianoforti. Nell'Oratorio la «Gloriosa gara» degli allievi dei Carracci.",
      "Strumenti antichi che suonano ancora, in un complesso riaperto nel 2010 dopo il restauro.",
      "Via Parigi 5, 40121 Bologna", "€7 intero · €5 ridotto · €4 ragazzi 6-18 anni · gratis con Bologna Welcome Card e Card Cultura", False,
      "https://genusbononiae.it/palazzi/san-colombano/",
      [["Genus Bononiae, San Colombano", "https://genusbononiae.it/palazzi/san-colombano/", "uff"]],
      mic="DBUnico.111091", card=True, hours="Mercoledì-domenica 11-18", duration="1 h"),
    L("davia-bargellini", "Museo Davia Bargellini", "musei", "Arte antica", COORD.get("davia-bargellini"),
      "Al pian terreno del seicentesco Palazzo Davia Bargellini, aperto nel 1924: quadreria e raccolte d'arte applicata pensate come un appartamento del Settecento bolognese, con opere di Vitale da Bologna, Lavinia Fontana e dei Crespi e statuette da presepio.",
      "Un appartamento nobiliare del Settecento, gratis, a due passi dalle Due Torri.",
      "Strada Maggiore 44, 40125 Bologna", "Gratuito", True, "https://www.museibologna.it/daviabargellini/",
      [["Bologna Welcome, Museo Civico d'Arte Industriale e Galleria Davia Bargellini", BW + "musei-e-collezioni-private/museo-civico-darte-industriale-e-quadreria-davia-bargellini", "uff"]] ,
      mic="DBUnico.101956", hours="Lunedì chiuso; orari sul sito dei Musei Civici", access="Accessibile", duration="45 min"),
    L("patrimonio-industriale", "Museo del Patrimonio Industriale", "musei", "Storia della città", COORD.get("patrimonio-industriale"),
      "Nell'ex Fornace Galotti (1887) lungo il canale Navile: cinque secoli di produzione bolognese, dalla seta mossa dall'acqua alla meccanica del Novecento, con le macchine e i modelli dell'Istituto Aldini-Valeriani nel forno Hoffmann.",
      "Per capire come Bologna è diventata la città delle macchine e del packaging.",
      "Via della Beverara 123, 40131 Bologna", "Da verificare", None, "https://www.museibologna.it/patrimonioindustriale/",
      [["Bologna Welcome, Museo del Patrimonio Industriale", BW + "musei-e-collezioni-private/museo-del-patrimonio-industriale-fornace-galotti", "uff"],
       ["Comune di Bologna, Museo del Patrimonio Industriale: spazi espositivi", "https://www.museibologna.it/patrimonioindustriale/documenti/52506", "uff"]],
      mic="DBUnico.101965", hours="Giovedì e venerdì 9-13 · sabato e domenica 10-18.30 (dal 15 settembre al 15 luglio)", access="Accessibile", duration="1,5 h"),
    L("ustica", "Museo per la Memoria di Ustica", "musei", "Storia della città", COORD.get("ustica"),
      "Nei capannoni dell'ex deposito ATC di via Saliceto, inaugurato il 27 giugno 2007: i resti del DC9 Itavia abbattuto nel 1980 sul volo Bologna-Palermo, dentro l'installazione di Christian Boltanski con 81 luci, specchi e voci per le 81 vittime.",
      "Uno dei luoghi della memoria più intensi d'Italia.",
      "Via di Saliceto 3/22, 40128 Bologna", "Gratuito", True, "https://www.museibologna.it/ustica/",
      [["Bologna Welcome, Museo per la memoria di Ustica", BW + "musei-e-gallerie-darte/museo-per-la-memoria-di-ustica", "uff"]] ,
      mic="MiBAC.7117", access="Accessibile", duration="45 min"),
    L("specola", "Museo della Specola", "musei", "Scienza e università", (44.49680, 11.35237),
      "La torre astronomica costruita nel 1727 sopra Palazzo Poggi: quattro piani di strumenti nelle sale dove li usavano gli astronomi bolognesi, fino alla terrazza con il panorama a 360 gradi. Riallestita e riaperta nel 2026.",
      "Si sale fino in cima alla torre: vista su tutta Bologna.",
      "Via Zamboni 33, 40126 Bologna", "€8 intero · €4 ridotto (anche con il biglietto di Palazzo Poggi)", False, SMA + "museo-della-specola",
      [["Sistema Museale di Ateneo, Museo della Specola", SMA + "museo-della-specola", "uff"],
       ["Sistema Museale di Ateneo, visite guidate (torre del 1727)", "https://sma.unibo.it/it/agenda/visite-guidate-per-adulti-e-famiglie-ottobre-dicembre-2026", "uff"]],
      view=True, hours="Martedì-venerdì 10-16 · sabato, domenica e festivi 10-18; ingresso all'inizio di ogni ora, al massimo 15 persone",
      booking="Consigliata", duration="1 h", access="Scale fino alla terrazza"),
    L("cere-anatomiche", "Collezione delle Cere Anatomiche «Luigi Cattaneo»", "musei", "Scienza e università", COORD.get("cere-anatomiche"),
      "Modelli anatomici in cera dell'Ottocento, di Clemente Susini e dei ceroplasti bolognesi Giuseppe Astorri e Cesare Bettini, con preparati a secco e disegni: la scuola anatomica bolognese che studiava malformazioni e malattie.",
      "Il seguito ottocentesco delle cere di Palazzo Poggi.",
      "Via Irnerio 48, 40126 Bologna", "Da verificare", None, SMA + "collezione-delle-cere-anatomiche-l-cattaneo",
      [["Sistema Museale di Ateneo, Collezione delle Cere Anatomiche", SMA + "collezione-delle-cere-anatomiche-l-cattaneo", "uff"],
       ["Bologna Welcome, Collezione delle Cere Anatomiche «Luigi Cattaneo»", BW + "musei-e-gallerie-darte/collezione-delle-cere-anatomiche-luigi-cattaneo", "uff"]],
      mic="DBUnico.101944", hours="Martedì-venerdì 9-13 (1 settembre-31 maggio)", duration="45 min",
      access="Difficoltà per disabilità motoria; ascensore solo nei feriali"),
    L("musei-via-selmi", "Collezioni di Zoologia, Anatomia comparata e Antropologia", "musei", "Scienza e università", (44.49611, 11.35429),
      "Nel palazzo universitario di via Selmi 3, dagli anni Trenta: una delle collezioni zoologiche più grandi d'Italia, con due diorami dei parchi d'Abruzzo e del Gran Paradiso; lo scheletro di un capodoglio di 16 metri; la raccolta di antropologia nata nel 1908.",
      "Tre musei dell'evoluzione in un solo edificio.",
      "Via Francesco Selmi 3, 40126 Bologna", "Da verificare", None, SMA + "collezione-di-zoologia",
      [["Sistema Museale di Ateneo, Collezione di Zoologia", SMA + "collezione-di-zoologia", "uff"],
       ["Sistema Museale di Ateneo, Comparative Anatomy Collection", "https://sma.unibo.it/en/the-university-museum-network/comparative-anatomy-collection", "uff"],
       ["Sistema Museale di Ateneo, Collezione di Antropologia", SMA + "collezione-di-antropologia", "uff"]],
      mic="DBUnico.101952 DBUnico.101972 DBUnico.101979", hours="Anatomia comparata: martedì-venerdì 9-13, chiusa ad agosto; le altre sul sito", duration="1,5 h"),
    L("museo-capellini", "Collezione di Geologia «Museo Giovanni Capellini»", "musei", "Scienza e università", (44.49780, 11.35526),
      "Aperto ufficialmente nel 1881 per il II Congresso Geologico Internazionale, conserva oltre centomila pezzi negli arredi di fine Ottocento: rocce, piante e animali fossili, dal nucleo di Ulisse Aldrovandi al Diplodoco di 26 metri.",
      "Il Diplodoco e i dinosauri nelle vetrine dell'Ottocento.",
      "Via Zamboni 63, 40126 Bologna", "A pagamento (prezzi sul sito)", False, SMA + "collezione-di-geologia-giovanni-capellini",
      [["Sistema Museale di Ateneo, Collezione di Geologia", SMA + "collezione-di-geologia-giovanni-capellini", "uff"],
       ["Sistema Museale di Ateneo, Geological Collection «Giovanni Capellini Museum»", "https://sma.unibo.it/en/the-university-museum-network/geological-collection-giovanni-capellini-museum", "uff"]],
      mic="DBUnico.101945", duration="1 h"),
    L("museo-bombicci", "Collezione di Mineralogia «Museo Luigi Bombicci»", "musei", "Scienza e università", COORD.get("museo-bombicci"),
      "Oltre diecimila esemplari tra minerali e rocce, nati dalle antiche collezioni di Marsili: 142 meteoriti, più di mille pietre ornamentali, una delle raccolte di ambra più ricche d'Italia e la «pietra fosforica di Bologna».",
      "Meteoriti e gemme in vetrine d'inizio Novecento.",
      "Piazza di Porta San Donato 1, 40126 Bologna", "Da verificare", None, "https://sma.unibo.it/en/the-university-museum-network/mineralogical-collection-luigi-bombicci-museum",
      [["Sistema Museale di Ateneo, Mineralogical Collection «Luigi Bombicci Museum»", "https://sma.unibo.it/en/the-university-museum-network/mineralogical-collection-luigi-bombicci-museum", "uff"],
       ["Sistema Museale di Ateneo, Dall'Istituto delle Scienze ai Musei dell'Università", "https://sma.unibo.it/it/visita/percorsi-sma-per-tutti/dallistituto-delle-scienze-ai-musei-delluniversita", "uff"]],
      mic="DBUnico.101973", hours="Martedì-venerdì 9-13 (1 settembre-31 maggio); chiuso ad agosto", duration="45 min"),
    L("museo-tessuto", "Villa Spada e Museo del Tessuto e della Tappezzeria", "musei", "Tematici", COORD.get("museo-tessuto"),
      "Villa di fine Settecento, degli Spada dal 1820, con un parco affacciato sulla città; dal 1990 ospita il museo fondato dal maestro tappezziere Vittorio Zironi: tessuti dal IV al XII secolo copti, stoffe orientali e una biblioteca specializzata.",
      "Il parco con la vista su Bologna, sulla strada per San Luca.",
      "Via di Casaglia 3, 40135 Bologna", "€5 intero · €3 ridotto · gratis Card Cultura e prima domenica del mese", False, BW + "torri-edifici-storici/villa-spada",
      [["Bologna Welcome, Villa Spada", BW + "torri-edifici-storici/villa-spada", "uff"],
       ["Bologna Welcome, Museo del Tessuto e della Tappezzeria «Vittorio Zironi»", BW + "musei-e-collezioni-private/museo-del-tessuto-e-della-tappezzeria-vittorio-zironi", "uff"]],
      mic="DBUnico.101950", view=True, indoor=False, status="warn", statusNote="Il museo è temporaneamente chiuso (Bologna Welcome, dicembre 2026); villa e parco restano da vedere", duration="45 min", access="Accessibile"),
    L("museo-resistenza", "Museo della Resistenza", "musei", "Storia della città", COORD.get("museo-resistenza"),
      "Nell'ex convento di San Mattia: documenti, fotografie, manifesti e filmati sull'antifascismo, la Resistenza bolognese e l'Italia repubblicana, con archivio e biblioteca dell'Istituto Parri.",
      "La storia della Resistenza a Bologna raccontata dai documenti.",
      "Via Sant'Isaia 20, 40123 Bologna", "Gratuito", True, BW + "musei-e-collezioni-private/museo-della-resistenza",
      [["Bologna Welcome, Museo della Resistenza", BW + "musei-e-collezioni-private/museo-della-resistenza", "uff"]] ,
      mic="DBUnico.101971", status="closed", statusNote="Chiuso fino a data da definirsi (Bologna Welcome, dicembre 2026)", duration="45 min"),
    L("san-giacomo-maggiore", "Basilica di San Giacomo Maggiore e Oratorio di Santa Cecilia", "sacro", "Basiliche", COORD.get("san-giacomo-maggiore"),
      "Nella basilica la Cappella Bentivoglio, voluta da Annibale nel 1445 e finita da Giovanni II nel 1486, con Lorenzo Costa e Francesco Francia. Sotto il portico rinascimentale, l'Oratorio di Santa Cecilia: il più importante ciclo di affreschi del Rinascimento bolognese, iniziato nel 1506 da Costa, Francia e Aspertini.",
      "Il Rinascimento dei Bentivoglio in due passi, in piazza Rossini.",
      "Piazza Gioacchino Rossini 2 / Via Zamboni 15, 40126 Bologna", "Da verificare", None, BW.replace("luoghi/", "blog/") + "bologna-e-il-rinascimento",
      [["Bologna Welcome, Bologna e il Rinascimento", "https://www.bolognawelcome.com/it/blog/bologna-e-il-rinascimento", "uff"]],
      duration="45 min"),
    L("san-francesco", "Basilica di San Francesco", "sacro", "Basiliche", COORD.get("san-francesco"),
      "Basilica con la monumentale Tomba di Papa Alessandro V, completata da Sperandio da Mantova al tempo di Giovanni II Bentivoglio, e la cappella di San Bernardino, unica rimasta delle cappelle rinascimentali.",
      "La tomba di papa Alessandro V e l'ultima cappella rinascimentale rimasta.",
      "Piazza Malpighi 9, 40123 Bologna", "Da verificare", None, "https://www.bolognawelcome.com/it/blog/bologna-e-il-rinascimento",
      [["Bologna Welcome, Bologna e il Rinascimento", "https://www.bolognawelcome.com/it/blog/bologna-e-il-rinascimento", "uff"]],
      duration="30 min"),
    L("cattedrale-san-pietro", "Cattedrale di San Pietro", "sacro", "Cattedrali e duomi", COORD.get("cattedrale-san-pietro"),
      "La cattedrale di Bologna, quasi interamente ricostruita, conserva il grandioso Compianto sul Cristo morto in terracotta di Alfonso Lombardi.",
      "Il duomo della città, lungo via dell'Indipendenza.",
      "Via dell'Indipendenza 7, 40121 Bologna", "Da verificare", None, "https://www.bolognawelcome.com/it/blog/bologna-e-il-rinascimento",
      [["Bologna Welcome, Bologna e il Rinascimento", "https://www.bolognawelcome.com/it/blog/bologna-e-il-rinascimento", "uff"]],
      mic="DBUnico.101954", duration="30 min"),
    L("san-martino", "Basilica di San Martino", "sacro", "Basiliche", COORD.get("san-martino"),
      "Dietro la facciata ottocentesca: l'Assunta di Lorenzo Costa, la Madonna e santi di Amico Aspertini, il busto di Beroaldo attribuito a Vincenzo Onofri e, nelle cappelle Marescotti e Boncompagni, le pale di Francesco Francia e Girolamo da Carpi.",
      "Una galleria del Rinascimento bolognese in una chiesa di quartiere.",
      "Via Guglielmo Oberdan 25, 40126 Bologna", "Da verificare", None, "https://www.bolognawelcome.com/it/blog/bologna-e-il-rinascimento",
      [["Bologna Welcome, Bologna e il Rinascimento", "https://www.bolognawelcome.com/it/blog/bologna-e-il-rinascimento", "uff"]],
      duration="30 min"),
    L("santa-maria-dei-servi", "Basilica di Santa Maria dei Servi", "sacro", "Basiliche", COORD.get("santa-maria-dei-servi"),
      "Capolavoro gotico del 1345 su Strada Maggiore, dei costruttori di San Petronio, preceduto dal quadriportico iniziato nel 1393, il portico più largo della città. Dentro la Madonna in trono di Cimabue e opere di Crespi, Albani e Calvaert; campanile di circa 52 metri.",
      "La Madonna di Cimabue e il portico che si vede in «Edipo Re» di Pasolini.",
      "Strada Maggiore 43, 40125 Bologna", "Da verificare", None, BW + "edifici-religiosi/chiesa-di-santa-maria-dei-servi",
      [["Bologna Welcome, Chiesa di Santa Maria dei Servi", BW + "edifici-religiosi/chiesa-di-santa-maria-dei-servi", "uff"],
       ["Bologna Welcome, Le curiosità sui portici di Bologna", "https://bolognawelcome.com/home/scopri/percorsi/cultura/i-portici-di-bologna", "uff"],
       ["Bologna Welcome, Strada Maggiore", BW + "piazze-vie-monumenti/strada-maggiore", "uff"]],
      duration="30 min"),
    L("corpus-domini", "Santuario del Corpus Domini (Chiesa della Santa)", "sacro", "Santuari", COORD.get("corpus-domini"),
      "Costruita fra il 1477 e il 1480, custodisce il corpo incorrotto di Santa Caterina de' Vigri, fondatrice del primo convento di Clarisse a Bologna e compatrona della città; facciata rinascimentale in terracotta, dipinti di Franceschini e Ludovico Carracci, le tombe di Luigi Galvani e Laura Bassi.",
      "Uno dei luoghi più cari ai bolognesi, con il museo della Santa.",
      "Via Tagliapietre 19, 40123 Bologna", "Gratuito", True, "https://www.santuariocorpusdomini.it/",
      [["Bologna Welcome, Corpus Domini o Chiesa della Santa", BW + "edifici-religiosi/corpus-domini-o-chiesa-della-santa", "uff"],
       ["Bologna Welcome, La Chiesa della Santa di Bologna: storia e curiosità", "https://www.bolognawelcome.com/it/blog/corpus-domini-bologna-storia-curiosita", "uff"],
       ["Bologna Welcome, Churches of Bologna (PDF)", "https://static.bolognawelcome.com/immagini/2c/a0/46/7f/20240730123039.pdf", "uff"],
       ["Bologna Welcome, Riscoprire Bologna in gennaio: il Corpus Domini", "https://www.bolognawelcome.com/it/eventi/varie/riscoprire-bologna-in-gennaio", "uff"]],
      mic="DBUnico.101959", hours="Lunedì-sabato 9-12.30 e 15-18", duration="30 min"),
    L("san-bartolomeo", "Chiesa di San Bartolomeo e Gaetano", "sacro", "Chiese e pievi", COORD.get("san-bartolomeo"),
      "All'inizio di Strada Maggiore, sotto le Due Torri: chiesa del Seicento che custodisce dipinti di Francesco Albani e di Guido Reni.",
      "Albani e Guido Reni a cinquanta metri dalle Due Torri.",
      "Strada Maggiore, angolo Piazza di Porta Ravegnana, 40125 Bologna", "Da verificare", None, BW + "piazze-vie-monumenti/strada-maggiore",
      [["Bologna Welcome, Strada Maggiore", BW + "piazze-vie-monumenti/strada-maggiore", "uff"]],
      duration="20 min"),
    L("palazzo-podesta", "Palazzo del Podestà e Palazzo Re Enzo", "storia", "Palazzi e ville", COORD.get("palazzo-podesta"),
      "Il Podestà fu la prima sede del governo cittadino, con la Torre dell'Arengo; sotto il Voltone un effetto acustico fa parlare chi sta agli angoli opposti. Accanto Palazzo Re Enzo (1244-46), «prigione» di re Enzo di Sardegna, restaurato in stile gotico da Rubbiani nel 1905.",
      "Il «telefono senza fili» del Voltone: si prova in un minuto.",
      "Piazza Maggiore 1 / Piazza del Nettuno 1, 40124 Bologna", "Passaggio pubblico (il Voltone)", True, BW + "torri-edifici-storici/palazzo-del-podesta",
      [["Bologna Welcome, Palazzo del Podestà", BW + "torri-edifici-storici/palazzo-del-podesta", "uff"],
       ["Bologna Welcome, Palazzo Re Enzo", BW + "torri-edifici-storici/palazzo-re-enzo", "uff"]],
      indoor=False, unesco=False, hours="Sempre visibile il Voltone", duration="15 min", access="Voltone accessibile; ascensore per il palazzo"),
    L("teatro-comunale", "Teatro Comunale di Bologna", "storia", "Teatri storici", COORD.get("teatro-comunale"),
      "Su progetto di Antonio Galli Bibiena, inaugurato nel 1763: uno dei teatri più antichi d'Italia, con la Sala Bibiena famosa per l'acustica. Visite guidate di un'ora al foyer Rossini, sotto la platea e sul palco.",
      "Dentro il teatro d'opera della «Città creativa della musica» UNESCO.",
      "Largo Respighi 1, 40126 Bologna", "Visite guidate a pagamento (prezzi su Bologna Welcome)", False, "https://www.bolognawelcome.com/en/experiences/233649/Tour-of-Teatro-Comunale-di-Bologna",
      [["Bologna Welcome, Tour of Teatro Comunale di Bologna", "https://www.bolognawelcome.com/en/experiences/233649/Tour-of-Teatro-Comunale-di-Bologna", "uff"],
       ["Bologna Welcome, La zona U tra storia e arte", "https://www.bolognawelcome.com/it/blog/la-zona-u-tra-storia-e-arte", "uff"]],
      mic="DBUnico.107941", hours="Visite guidate giovedì-sabato al mattino", booking="Sì", duration="1 h"),
    L("san-michele-in-bosco", "Complesso di San Michele in Bosco", "sacro", "Complessi monumentali", COORD.get("san-michele-in-bosco"),
      "Chiesa ed ex convento degli Olivetani sul colle, oggi in parte Istituto Ortopedico Rizzoli: dal sagrato una terrazza su Bologna e la pianura fino alle Alpi, il corridoio del «Cannocchiale» che sembra toccare l'Asinelli, il chiostro dei Carracci e il refettorio di Giorgio Vasari.",
      "Il belvedere più bello sulla città, a piedi dal centro.",
      "Piazzale San Michele in Bosco / Via Pupilli 1, 40136 Bologna", "Gratuito", True, "https://www.bolognawelcome.com/en/places/religious-buildings/san-michele-in-bosco-complex",
      [["Bologna Welcome, San Michele in Bosco complex", "https://www.bolognawelcome.com/en/places/religious-buildings/san-michele-in-bosco-complex", "uff"],
       ["Bologna Welcome, Cosa fare e vedere gratis a Bologna", "https://www.bolognawelcome.com/it/blog/5-cose-da-fare-gratis-a-bologna", "uff"],
       ["Bologna Welcome, 10 luoghi dei Carracci a Bologna", "https://www.bolognawelcome.com/it/blog/10-luoghi-dei-carracci-a-bologna", "uff"]],
      mic="DBUnico.111092", view=True, indoor=False, duration="1 h"),
    L("santa-cristina", "Chiesa di Santa Cristina della Fondazza", "sacro", "Chiese e pievi", COORD.get("santa-cristina"),
      "Del complesso fondato a metà Duecento dalle monache camaldolesi e ricostruito a fine Quattrocento; la chiesa del 1606 ha l'Ascensione di Ludovico Carracci (1597) e le uniche sculture di Guido Reni. Oggi sede di concerti.",
      "Una delle chiese più belle della città, in piazzetta Morandi.",
      "Piazzetta Giorgio Morandi 2, 40125 Bologna", "Da verificare", None, BW + "edifici-religiosi/chiesa-di-santa-cristina",
      [["Bologna Welcome, Chiesa di Santa Cristina", BW + "edifici-religiosi/chiesa-di-santa-cristina", "uff"],
       ["Bologna Welcome, 10 luoghi dei Carracci a Bologna", "https://www.bolognawelcome.com/it/blog/10-luoghi-dei-carracci-a-bologna", "uff"]],
      mic="DBUnico.111102", duration="30 min"),
    L("san-giorgio-in-poggiale", "San Giorgio in Poggiale – Biblioteca d'Arte e di Storia", "musei", "Arte moderna", COORD.get("san-giorgio-in-poggiale"),
      "Chiesa del Cinquecento diventata nel 2009 la biblioteca di Genus Bononiae (oltre 100.000 volumi), allestita da Michele De Lucchi, con le opere di Claudio Parmiggiani («Campo dei Fiori» e la monumentale «Delocazione») e il ciclo «Cattedrale» di Piero Pizzi Cannella.",
      "Arte contemporanea dentro una chiesa del Cinquecento.",
      "Via Nazario Sauro 20/2, 40121 Bologna", "Da verificare", None, "https://genusbononiae.it/en/palazzi/san-giorgio-in-poggiale/",
      [["Bologna Welcome, Biblioteca d'Arte e di Storia di San Giorgio in Poggiale", BW + "torri-edifici-storici/biblioteca-darte-e-di-storia-di-san-giorgio-in-poggiale", "uff"],
       ["Genus Bononiae, San Giorgio in Poggiale", "https://genusbononiae.it/en/palazzi/san-giorgio-in-poggiale/", "uff"]],
      mic="DBUnico.107876", hours="Su appuntamento", booking="Sì (biblioteca@genusbononiae.it)", duration="30 min"),
    L("biblioteca-universitaria", "Biblioteca Universitaria e Aula Magna", "storia", "Palazzi e ville", (44.49704, 11.35289),
      "Dentro Palazzo Poggi: l'Aula Magna, la sala di lettura monumentale voluta da papa Benedetto XIV e progettata da Carlo Francesco Dotti, oltre 1.250.000 volumi, una quadreria di 400 ritratti e affreschi del Cinquecento. Visite guidate gratuite su prenotazione.",
      "Una delle sale di lettura più belle d'Italia, gratis con la guida.",
      "Via Zamboni 33-35, 40126 Bologna", "Visite guidate gratuite", True, "https://bub.unibo.it/it/visita-il-palazzo",
      [["Bologna Welcome, Biblioteca Universitaria", BW + "torri-edifici-storici/biblioteca-universitaria", "uff"],
       ["Biblioteca Universitaria di Bologna, Visita il Palazzo", "https://bub.unibo.it/it/visita-il-palazzo", "uff"]],
      mic="DBUnico.126373", booking="Sì", duration="1 h"),
    L("accademia-filarmonica", "Accademia Filarmonica – Sala Mozart", "storia", "Teatri storici", COORD.get("accademia-filarmonica"),
      "In Palazzo Carrati, sede dell'Accademia dal 1666: la Sala Mozart porta il nome del giovane Wolfgang Amadeus che qui nel 1770 superò l'esame per diventare Accademico Filarmonico. Oggi è una sala da concerto dall'acustica perfetta.",
      "Dove Mozart quattordicenne superò il suo esame: si entra con i concerti.",
      "Via Guerrazzi 13, 40125 Bologna", "Da verificare", None, "https://accademiafilarmonica.it/",
      [["Bologna Welcome, Caravaggio Piano Quartet · Accademia Filarmonica", "https://www.bolognawelcome.com/it/eventi/musica-e-danza/caravaggio-piano-quartet-", "uff"],
       ["Bologna Welcome, Nikola Meeuwsen · Accademia Filarmonica", "https://www.bolognawelcome.com/it/eventi/musica-e-danza/nikola-meeuwsen-5", "uff"]],
      mic="DBUnico.106190", hours="Aperta per i concerti", duration="1 h"),
    L("museo-san-luca", "Porta Saragozza e Museo della Beata Vergine di San Luca", "musei", "Tematici", COORD.get("museo-san-luca"),
      "Nel cassero della porta duecentesca, ricostruita in stile neomedievale nel 1858 per l'ingresso della processione della Madonna: cinque livelli dedicati alla storia e alla devozione per la Madonna di San Luca, e una terrazza panoramica. Da qui parte il portico verso il santuario.",
      "Il punto di partenza giusto per salire a San Luca.",
      "Piazza di Porta Saragozza 2/a, 40123 Bologna", "Da verificare", None, BW + "musei-e-gallerie-darte/museo-della-beata-vergine-di-san-luca",
      [["Bologna Welcome, Museo della Beata Vergine di San Luca", BW + "musei-e-gallerie-darte/museo-della-beata-vergine-di-san-luca", "uff"],
       ["Bologna Welcome, Porta Saragozza", BW + "torri-edifici-storici/porta-saragozza-mura", "uff"],
       ["Comune di Bologna, Porta Saragozza e l'ultima cerchia muraria (terrazzo del museo)", "https://www.comune.bologna.it/novita/comunicati-stampa/porta-saragozza-e-lultima-cerchia-muraria-conferenza-sul-terrazzo-al-museo-della-bv-di-san-luca", "uff"]],
      mic="DBUnico.101960", view=True, unesco=False, duration="45 min", access="Accessibile"),
    L("memoriale-liberta", "Museo Memoriale della Libertà", "musei", "Storia della città", COORD.get("memoriale-liberta"),
      "Fondato nel 2000 da Edo Ansaloni, che da ragazzo fotografò la guerra e la Liberazione di Bologna: oltre cinquanta mezzi militari e cinque diorami a grandezza naturale sulla Linea Gotica attorno a Bologna.",
      "La Liberazione di Bologna raccontata con i mezzi e le scene dell'epoca.",
      "Via Giuseppe Dozza 24, 40139 Bologna", "Da verificare", None, "https://museomemoriale.com/",
      [["Bologna Welcome, Museo Memoriale della Libertà", BW + "musei-e-collezioni-private/museo-memoriale-della-liberta", "uff"],
       ["Comune di Bologna, Quartiere Savena: Museo Memoriale della Libertà", "https://quartieri.comune.bologna.it/quartieri/savena/memoria-quartiere/monumenti-savena/museo-memoriale-liberta", "uff"]],
      mic="DBUnico.101942", hours="Su appuntamento", booking="Sì (051 461100)", duration="1,5 h"),
    # 10/12/2026 (chat Places, voce MiC rimasta aperta dal 4/12): pagina della Pinacoteca riletta oggi, ancora chiuso per lavori;
    # punto da Wikidata Q27989760 (Wiki Loves Monuments)
    L("pepoli-campogrande", "Palazzo Pepoli Campogrande", "storia", "Palazzi e ville", COORD.get("pepoli-campogrande"),
      "Detto anche Palazzo Pepoli «Nuovo», fu avviato nel 1653 da Odoardo Pepoli di fronte al trecentesco Palazzo Pepoli Vecchio ed è una sede della Pinacoteca Nazionale: lo scalone ha due ovali di Domenico Maria Canuti (1665) e il Salone d'onore la sua Apoteosi di Ercole (1669-1671); le sale del piano nobile sono affrescate dai maggiori decoratori bolognesi tra Seicento e primo Settecento.",
      "Uno dei cicli di affreschi barocchi più ricchi di Bologna.",
      "Via Castiglione 7, 40124 Bologna", "Da verificare", None,
      "https://pinacotecabologna.cultura.gov.it/en/le-sedi/palazzo-pepoli-campogrande",
      [["Pinacoteca Nazionale di Bologna, Palazzo Pepoli Campogrande", "https://pinacotecabologna.cultura.gov.it/en/le-sedi/palazzo-pepoli-campogrande", "uff"]],
      mic="DBUnico.107793", status="closed",
      statusNote="Chiuso per lavori di restauro: la Pinacoteca ne prevede la riapertura (pagina ufficiale riletta il 10/12/2026)",
      hours="Chiuso per restauro", duration="1 h"),
    # 16/12/2026 (chat Places, luoghi di Events senza scheda): Palazzo Boncompagni, punto dal catalogo del patrimonio
    # della Regione Emilia-Romagna (scheda 273288).
    L("palazzo-boncompagni", "Palazzo Boncompagni", "storia", "Palazzi e ville", (44.49627, 11.34400),
      "Uno dei più begli esempi del Rinascimento bolognese, voluto da Cristoforo Boncompagni: è la casa natale di papa Gregorio XIII, il papa della riforma del calendario, che vi abitò fino all'elezione nel 1572. Si visitano la Sala del Papa con gli affreschi, la loggia con il colonnato intarsiato, la corte con la magnolia e la scala elicoidale del Vignola; sul portale di via del Monte, datato 1545, il drago alato dello stemma papale.",
      "La casa del papa che cambiò il calendario, con la scala del Vignola.",
      "Via del Monte 8, 40126 Bologna", "€12 · €9 con Card Cultura Bologna", False,
      "https://palazzoboncompagni.it/",
      [["Bologna Welcome, Palazzo Boncompagni", BW + "torri-edifici-storici/palazzo-boncompagni", "uff"],
       ["Ministero della Cultura, visite guidate a Palazzo Boncompagni", "https://cultura.gov.it/evento/gep-2024-visite-guidate-e-spettacoli-nella-casa-di-papa-gregorio-xiii", "uff"],
       ["Regione Emilia-Romagna, catalogo del patrimonio: Palazzo Boncompagni", "https://bbcc.regione.emilia-romagna.it/samira/api/print/card/273288", "uff"]],
      booking="Solo per le visite guidate", duration="45 min"),
    # 28/12/2026 (Stefano: oasi, parchi, borghi, scavi)
    L("parco-dei-calanchi-di-sabbiuno", "Parco dei Calanchi di Sabbiuno", 'natura', 'Parchi e riserve naturali', (44.43016, 11.31697),
      "Sul crinale tra Reno e Savena, il lato verso il Reno è un grande anfiteatro di calanchi orlati di ginestre, da guardare dal ciglio. L'altro ha prati, rose selvatiche e aceri. Sul margine sta il monumento ai 100 partigiani assassinati qui dai nazifascisti nel dicembre 1944, con una piccola mostra a Ca' Croce.",
      "Un anfiteatro di calanchi e il memoriale dei partigiani uccisi nel 1944", "Via di Sabbiuno, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/parchi-e-giardini/parco-dei-calanchi-di-sabbiuno',
      [["Bologna Welcome, Parco dei Calanchi di Sabbiuno", "https://www.bolognawelcome.com/it/luoghi/parchi-e-giardini/parco-dei-calanchi-di-sabbiuno", "uff"]], indoor=False, view=True, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano: oasi, parchi, borghi, scavi)
    L("parco-di-monte-paderno", "Parco di Monte Paderno", 'natura', 'Parchi urbani', (44.47321, 11.33809),
      "Sulla sommità di un rilievo di 359 metri, 27 ettari di boschi, arbusteti e grandi prati con vecchi filari di alberi da frutto. Via del Forte ricorda una fortificazione a difesa della città. Dall'alto si guardano i calanchi ai piedi del monte, dove nel 1786 Goethe andò a raccogliere un minerale luminescente.",
      "In cima alla collina bolognese, con affaccio sui calanchi di Paderno", "Via del Forte, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/parchi-e-giardini/parco-di-monte-paderno',
      [["Bologna Welcome, Parco di Monte Paderno", "https://www.bolognawelcome.com/it/luoghi/parchi-e-giardini/parco-di-monte-paderno", "uff"]], indoor=False, view=True, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano: oasi, parchi, borghi, scavi)
    L("parco-cavaioni", "Parco Cavaioni", 'natura', 'Parchi urbani', (44.44278, 11.30468),
      "Il parco abbraccia il primo tratto della valle del Ravone, piccolo affluente del Reno. Vasti prati, alternati a campi coltivati e boschi di cerro, frassino e carpino, invitano a sostare sull'erba o a camminare senza fretta sui sentieri. Il nome viene dal dialetto e ricorda i covoni di quando qui si seminava.",
      "Grandi prati da sdraiarsi al sole in testa alla valle del Ravone", "Parco Cavaioni, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/parchi-e-giardini/parco-cavaioni',
      [["Bologna Welcome, Parco Cavaioni", "https://www.bolognawelcome.com/it/luoghi/parchi-e-giardini/parco-cavaioni", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano: oasi, parchi, borghi, scavi)
    L("parco-della-montagnola", "Parco della Montagnola", 'natura', 'Parchi urbani', (44.50115, 11.34471),
      "Nata su un rialzo dove nel Medioevo si scaricavano detriti, fu aperta al pubblico nel Seicento e ridisegnata ai primi dell'Ottocento alla francese, per volere di Napoleone. Tra i suoi 6 ettari si trovano platani monumentali, la vasca con sculture di Diego Sarti e la grande scalinata del 1896.",
      "Il giardino pubblico più antico della città, sopra un colle di macerie", "Piazza VIII Agosto, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/parchi-e-giardini/parco-della-montagnola',
      [["Bologna Welcome, Parco della Montagnola", "https://www.bolognawelcome.com/it/luoghi/parchi-e-giardini/parco-della-montagnola", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("chiesa-di-san-procolo-a-bologna", "Chiesa di San Procolo a Bologna", 'sacro', 'Chiese e pievi', (44.48942, 11.34126),
      "Chiesa antica a tre navate, più volte rifatta, con interventi cinquecenteschi del Terribilia e di Domenico Tibaldi. Dietro l'altare, oltre al coro, c'è l'arca con il corpo di San Procolo, fra i primi martiri cristiani di Bologna. Vi sono opere di Lippo di Dalmasio e Bartolomeo Cesi, e l'altare maggiore di Alfonso Torreggiani.",
      "L'arca di uno dei primi martiri bolognesi, nella chiesa che accolse gli studenti di diritto", "Chiesa di San Procolo, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/edifici-religiosi/chiesa-di-san-procolo',
      [["bolognawelcome.com, Chiesa di San Procolo", "https://www.bolognawelcome.com/it/luoghi/edifici-religiosi/chiesa-di-san-procolo", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("palazzo-grassi-a-bologna", "Palazzo Grassi a Bologna", 'storia', 'Palazzi e ville', (44.49741, 11.34535),
      "Una delle poche case rimaste della Bologna medievale: il portico poggia su travi di legno a stampella, il portale ha un arco acuto e le monofore sono ornate di cotto. Nel cortile del Quattrocento si vedono una Madonna in terracotta e intagli che si ritengono opera di Properzia de' Rossi, scultrice.",
      "Un portico di legno sopravvissuto dalla città del Medioevo", "Via Marsala 12, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-grassi',
      [["bolognawelcome.com, Palazzo Grassi", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-grassi", "uff"]], indoor=False, view=False, status='warn', statusNote="Oggi è sede del Circolo Ufficiali: l'interno si visita solo in occasione di eventi speciali.", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("palazzo-hercolani", "Palazzo Hercolani", 'storia', 'Palazzi e ville', (44.49128, 11.35396),
      "In Strada Maggiore, il palazzo costruito verso la fine del Settecento da Angelo Venturoli per la famiglia Hercolani: fuori un classicismo che guarda al Cinquecento, dentro lo scalone d'onore di gusto barocco, l'ultimo monumentale realizzato a Bologna, e sale riccamente decorate come la Boschereccia.",
      "L'ultimo grande scalone monumentale costruito a Bologna", "Strada Maggiore, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-hercolani',
      [["bolognawelcome.com, Palazzo Hercolani", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-hercolani", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("palazzo-isolani-e-corte-isolani", "Palazzo Isolani e Corte Isolani", 'storia', 'Palazzi e ville', (44.49248, 11.34821),
      "Il palazzo dà i suoi portici a piazza Santo Stefano, e la galleria di Corte Isolani lo collega attraverso cortili interni a Casa Isolani, in Strada Maggiore: una rara casa del Duecento con il portico su travi di quercia alte 9 metri. Le sale settecentesche del palazzo sono affrescate e arredate.",
      "Si passa per i cortili fino al portico di travi alte 9 metri", "Piazza Santo Stefano, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-isolani',
      [["bolognawelcome.com, Palazzo Isolani", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-isolani", "uff"], ["bolognawelcome.com, Palazzo Isolani", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/casa-isolani", "uff"]], indoor=False, view=False, status='warn', statusNote="La galleria Corte Isolani si percorre di giorno, e le sale del palazzo si visitano in gruppo su prenotazione.", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("palazzo-magnani-salem", "Palazzo Magnani Salem", 'storia', 'Palazzi e ville', (44.4956, 11.34867),
      "Palazzo di fine Cinquecento su progetto di Domenico Tibaldi, in via Zamboni, con gli affreschi dei Carracci sulle Storie della fondazione di Roma. Al pian terreno c'è la raccolta d'arte di UniCredit, con opere di Dosso Dossi, Guercino, Giuseppe Maria Crespi, Morandi e De Pisis.",
      "La fondazione di Roma raccontata in affresco dai Carracci", "Via Zamboni 20, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-magnani-salem',
      [["bolognawelcome.com, Palazzo Magnani Salem", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-magnani-salem", "uff"]], indoor=False, view=False, status='warn', statusNote="La quadreria è gratuita nei giorni feriali dal lunedì al venerdì, chiusa nei festivi: si può prenotare per posta elettronica.", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("palazzo-malvezzi-de-medici", "Palazzo Malvezzi De' Medici", 'storia', 'Palazzi e ville', (44.49533, 11.34844),
      "In via Zamboni lo chiamano il palazzo dal portico buio, per la penombra del suo porticato. Iniziato nel 1560 su disegno di Bartolomeo Triachini, ha un imponente scalone del Settecento e decorazioni dell'Ottocento al piano nobile. Oggi è la sede della Città Metropolitana di Bologna.",
      "Il portico buio di via Zamboni e il suo grande scalone", "Via Zamboni 13, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-malvezzi-de-medici',
      [["bolognawelcome.com, Palazzo Malvezzi De' Medici", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-malvezzi-de-medici", "uff"]], indoor=False, view=False, status='warn', statusNote="L'interno si visita solo in occasioni speciali di apertura, con visita guidata.", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("palazzo-orsi", "Palazzo Orsi", 'storia', 'Palazzi e ville', (44.49455, 11.34859),
      "In via San Vitale, palazzo ridisegnato dal Terribilia a metà Cinquecento, che nella facciata porticata conserva una loggia di fine Quattrocento. Dentro ci sono una scala settecentesca di gusto bibienesco e sale affrescate con stucchi, e in fondo al cortile, l'Ercole di Domenico Piò. Fu poi della famiglia Marconi.",
      "Il palazzo dei Marconi, con l'Ercole in fondo al cortile", "Via San Vitale 28, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-orsi',
      [["bolognawelcome.com, Palazzo Orsi", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-orsi", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("porta-galliera", "Porta Galliera", 'storia', 'Monumenti e memoriali', (44.50407, 11.3448),
      "La porta che guardava verso Ferrara e raccordava le vie di terra con quelle d'acqua: nata nel Duecento con un cassero, ebbe la forma attuale tra il 1660 e il 1663. Nel 1494 di qui passò il bucintoro di Giovanni II Bentivoglio per inaugurare il canale e il nuovo porto.",
      "Qui Bologna aveva il suo porto, inaugurato dal bucintoro dei Bentivoglio", "Piazza XX Settembre, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-galliera',
      [["bolognawelcome.com, Porta Galliera", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-galliera", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("porta-maggiore-a-bologna", "Porta Maggiore a Bologna", 'storia', 'Monumenti e memoriali', (44.49007, 11.3573),
      "La porta della via Emilia verso la Romagna, sotto cui passarono sovrani, papi e condottieri. Nata nella seconda metà del Duecento, fu inglobata in una rocchetta da Giulio II e rifatta nel 1770 da Gian Giacomo Dotti. Nel 1903 si cominciò a demolirla: nel 1909 si decise di salvare e restaurare i resti più antichi.",
      "La porta d'onore di Bologna, salvata quando la demolizione era già iniziata", "Piazza di Porta Maggiore, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-maggiore',
      [["Bologna Welcome, Porta Maggiore", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-maggiore", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("porta-santo-stefano", "Porta Santo Stefano", 'storia', 'Monumenti e memoriali', (44.48469, 11.35629),
      "Era la porta per la Toscana, da cui passava gran parte dei traffici con Firenze. Nata nel Duecento, perse la torre sotto le artiglierie durante l'assedio del 1512. Oggi si vedono i due edifici della barriera gregoriana, il nuovo passaggio monumentale realizzato nel 1843 al posto delle costruzioni precedenti.",
      "La porta per Firenze, con la sua barriera gregoriana dell'Ottocento", "Piazza di Porta Santo Stefano, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-santo-stefano',
      [["Bologna Welcome, Porta Santo Stefano", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-santo-stefano", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("porta-delle-lame", "Porta delle Lame", 'storia', 'Monumenti e memoriali', (44.50237, 11.33327),
      "Edificio barocco alzato tra il 1674 e il 1677 al posto del cassero medievale, sulla strada che portava agli stagni della pianura, le lame da cui prende il nome. Nel Trecento fu dotata di due ponti levatoi, distinti per carri e pedoni. Nel novembre 1944 qui i partigiani prevalsero sulle truppe nazifasciste.",
      "Il luogo della battaglia partigiana del novembre 1944", "Piazza VII Novembre 1944, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-lame',
      [["Bologna Welcome, Porta delle Lame", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-lame", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("auditorium-teatro-manzoni", "Auditorium Teatro Manzoni", 'storia', 'Teatri storici', (44.49719, 11.34252),
      "A due passi da piazza Maggiore, in un palazzo Liberty nato nel 1933 come cinema e teatro. Lo stile art nouveau, nelle facciate esterne e nei decori e affreschi interni, è stato rispettato dal restauro radicale del 2003. Oggi ospita soprattutto musica classica, etnica, jazz e moderna, ed è accessibile in carrozzina.",
      "Ascoltare un concerto fra decori e affreschi Liberty", "Via de' Monari 1/2, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/cinema-e-teatri/auditorium-teatro-manzoni',
      [["Bologna Welcome, Teatro Auditorium Manzoni", "https://www.bolognawelcome.com/it/luoghi/cinema-e-teatri/auditorium-teatro-manzoni", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("torre-azzoguidi-altabella", "Torre Azzoguidi (Altabella)", 'storia', 'Torri', (44.49522, 11.34435),
      "Alta 61 metri su pianta perfettamente quadrata, dà il nome a via Altabella: è il modello della torre medievale bolognese. Alla base ci sono dieci file di blocchi di gesso e una porta ad arco acuto. Una risega a circa 28 metri fa pensare che fosse ancora più alta. Con la Prendiparte vegliava sulla cattedrale.",
      "La torre Altabella, il modello perfetto della torre bolognese", "Via Altabella, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/torre-azzoguidi',
      [["Bologna Welcome, Torre Azzoguidi", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/torre-azzoguidi", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("torre-galluzzi", "Torre Galluzzi", 'storia', 'Torri', (44.4919, 11.34218),
      "Domina l'omonima corte, tra via D'Azeglio e piazza Galvani: alta 30 metri, ha muri così spessi da aver scoraggiato attacchi e incendi. Da fuori si vede la porta originaria ad arco acuto, a oltre sei metri da terra. Al piano terra una libreria lascia osservare le murature messe in luce dal restauro.",
      "Una porta sospesa a sei metri e una libreria dentro la torre", "Corte de' Galluzzi, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/torre-galluzzi',
      [["Bologna Welcome, Torre Galluzzi", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/torre-galluzzi", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 28/12/2026 (Stefano 18:21: castelli, palazzi, attrazioni)
    L("chiesa-di-san-giovanni-in-monte", "Chiesa di San Giovanni in Monte", 'sacro', 'Chiese e pievi', (44.49069, 11.34812),
      "Una delle chiese più antiche di Bologna, affacciata sulla piazza omonima, con la forma data in gran parte nel Quattrocento. Custodisce il San Francesco che contempla il crocifisso, dipinto dal Guercino nel 1645. In sacrestia il museo parrocchiale raccoglie reliquiari, avori e una coppa bizantina.",
      "Il primo quadro del Guercino per una chiesa bolognese dopo il trasloco", "Piazza San Giovanni in Monte, Bologna", 'Gratuito', True, 'https://www.visitemiliaromagna.com/it/cosa-fare/luoghi-guercino/chiesa-san-giovanni-in-monte',
      [["visitemiliaromagna.com, chiesa di San Giovanni in Monte", "https://www.visitemiliaromagna.com/it/cosa-fare/luoghi-guercino/chiesa-san-giovanni-in-monte", "uff"], ["Bologna Welcome, Museo di San Giovanni in Monte", "https://www.bolognawelcome.com/it/luoghi/musei-e-collezioni-private/museo-di-san-giovanni-in-monte", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("opificio-delle-acque-alla-grada", "Opificio delle Acque alla Grada", 'musei', 'Tematici', (44.49721, 11.32845),
      "Centro didattico sul rapporto fra Bologna e l'acqua, in un antico edificio idraulico a cavallo del Canale di Reno, vicino al punto in cui il canale entrava in città. La prima concessione per costruirlo risale al 1580. La grata in ferro da cui viene il nome Grada, fuori dalle mura, si vede ancora su viale Vicini.",
      "Per capire i canali nascosti di Bologna là dove entravano", "La Grada, Bologna", 'Da verificare', False, 'https://www.opificiodelleacque.it/',
      [["Opificio delle Acque, Centro didattico documentale", "https://www.opificiodelleacque.it/", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("cimitero-ebraico-di-bologna", "Cimitero ebraico di Bologna", 'storia', 'Monumenti e memoriali', (44.49806, 11.30733),
      "Il campo ebraico ottocentesco fa parte del cimitero comunale, con un ingresso dalla Certosa e uno da via della Certosa. Già in uso nel 1869 e ampliato fino al 1956, conserva nella sezione più antica un aspetto monumentale: le lapidi raccontano la comunità ebraica bolognese dalla sua ricostituzione ai primi decenni del Novecento.",
      "Le lapidi che raccontano la rinascita della comunità ebraica", "Via della Certosa 18, Bologna", 'Da verificare', False, 'https://www.museoebraicobo.it/museo/percorso-ebraico-a-Bologna/cimitero-ebraico',
      [["Museo Ebraico di Bologna, Cimitero ebraico", "https://www.museoebraicobo.it/museo/percorso-ebraico-a-Bologna/cimitero-ebraico", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("porta-san-felice", "Porta San Felice", 'storia', 'Castelli e fortezze', (44.49923, 11.3272),
      "Porta del Duecento sulla via Emilia, verso Modena: di qui passavano gli eserciti, ed entrò prigioniero re Enzo, figlio di Federico II. Nel 1325 i modenesi vittoriosi a Zappolino si fermarono qui davanti e rubarono per scherno il secchio di un pozzo, la famosa «secchia rapita». Fu rifatta nel 1506-1508 e restaurata nel 1805 per una visita di Napoleone. I merli a coda di rondine sono del 1840.",
      "Qui davanti, nel 1325, i modenesi rubarono la «secchia rapita».", "Piazza di Porta San Felice, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-san-felice',
      [["Bologna Welcome, Porta San Felice", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-san-felice", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("palazzo-belloni", "Palazzo Belloni", 'storia', 'Palazzi e ville', (44.4929, 11.33667),
      "Da fuori sembra un palazzo semplice, all'angolo fra via de' Gombruti e via Barberia, ma dentro nasconde sale ricche e uno scalone grandioso. Lo fece costruire la famiglia Belloni alla fine del Seicento. Fra il 1717 e il 1726 vi soggiornò molte volte Giacomo III Stuart, e Giacomo Angelo Belloni volle una lapide di marmo per ricordare le visite.",
      "Una lapide ricorda i lunghi soggiorni bolognesi di Giacomo III Stuart.", "Via de' Gombruti 13, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-belloni',
      [["Bologna Welcome, Palazzo Belloni", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/palazzo-belloni", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("villa-guastavillani", "Villa Guastavillani", 'storia', 'Palazzi e ville', (44.46682, 11.34656),
      "Villa del 1575 sul Monte di Barbiano, nella collina di Bologna, voluta dal cardinale Filippo Guastavillani. Nel Novecento cambiò vita più volte: dal 1927 accolse bambini poveri e gracili, fu colpita dalle bombe nel 1944 e divenne poi un sanatorio. Passata all'università nel 1996, oggi ospita le aule e gli uffici della Bologna Business School.",
      "Una villa di cardinale che è stata colonia per bambini, sanatorio e scuola.", "Via degli Scalini 18, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/villa-guastavillani',
      [["Bologna Welcome, Villa Guastavillani", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/villa-guastavillani", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("arena-del-sole", "Arena del Sole", 'storia', 'Teatri storici', (44.49964, 11.34357),
      "Il nome è un ricordo di come nacque, nel 1810: un'arena all'aperto dove d'estate si recitava dal pomeriggio al tramonto. Sulla facciata del 1888, con tre arcate e colonne in coppia, si legge ancora che il luogo era dato agli spettacoli diurni. In alto ci sono Apollo, la Poesia e la Tragedia. Coperta nel 1916 e trasformata in cinema nel 1949, è tornata teatro nel 1995, dopo il restauro voluto dal Comune.",
      "Un teatro nato per recitare alla luce del sole", "Arena del Sole, zona Indipendenza, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/cinema-e-teatri/arena-del-sole',
      [["Bologna Welcome, Arena del Sole", "https://www.bolognawelcome.com/it/luoghi/cinema-e-teatri/arena-del-sole", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("porta-castiglione", "Porta Castiglione", 'storia', 'Castelli e fortezze', (44.48548, 11.34818),
      "Accanto a questa porta del Duecento entrava in città il canale di Savena, che muoveva decine di opifici della lana e della seta: per questo la si potrebbe chiamare la porta dei canali. Fu rifatta più volte fra il 1378 e il 1403, e l'aspetto di oggi si deve anche a un restauro del 1850. Nella descrizione della città del 1371 non compare, forse perché in quel momento non era in uso.",
      "Da qui entrava l'acqua che muoveva i mulini della seta", "Piazza di Porta Castiglione, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-castiglione',
      [["Bologna Welcome, Porta Castiglione", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-castiglione", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("porta-mascarella", "Porta Mascarella", 'storia', 'Castelli e fortezze', (44.50212, 11.3527),
      "È fra le porte di Bologna che hanno conservato di più la forma originaria, del Duecento. Era un punto debole delle mura e la chiusero molte volte. Nel 1381 la riaprirono gli abitanti della contrada, pagando di tasca loro le fortificazioni. La torre che la sormontava fu abbattuta nel 1511, perché troppo esposta ai cannoni. La casetta dei gabellieri, appoggiata sul fianco, sparì all'inizio del Novecento.",
      "La porta che il quartiere fortificò a sue spese", "Porta Mascarella, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-mascarella',
      [["Bologna Welcome, Porta Mascarella", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-mascarella", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("porta-san-vitale", "Porta San Vitale", 'storia', 'Castelli e fortezze', (44.49399, 11.35681),
      "Oggi è piccola e dimessa, ma era la porta per Ravenna, su una delle strade più antiche che escono da Bologna verso est. Fu alzata nel 1286 con un grande torrione e gli alloggi per il capitano e le guardie. Il torrione cadde all'inizio del Cinquecento, il ponte levatoio alla fine del Settecento, l'avancorpo fra il 1950 e il 1952. Per due volte, nel 1447 e nel 1512, la chiusero per sicurezza.",
      "La porta della strada per Ravenna, accorciata nei secoli", "Piazza di Porta San Vitale, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-san-vitale',
      [["Bologna Welcome, Porta San Vitale", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/porta-san-vitale", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("teatro-duse", "Teatro Duse", 'storia', 'Teatri storici', (44.4888, 11.34834),
      "Già a metà del Seicento qui recitavano gli allievi del Collegio dei Nobili, retto dai gesuiti. Nell'Ottocento la sala portava il nome dell'ingegner Brunetti, che l'aveva comprata nel 1822 e la affittava per le marionette. Più tardi ci recitò Sarah Bernhardt, e nel 1898 fu dedicata a Eleonora Duse. L'aspetto attuale è del 1940-42: 999 posti, due gallerie, un fregio sopra il palco e un grande lampadario.",
      "Dalle marionette a Sarah Bernhardt, nella stessa sala", "Via Cartoleria, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/cinema-e-teatri/teatro-duse',
      [["Bologna Welcome, Teatro Duse", "https://www.bolognawelcome.com/it/luoghi/cinema-e-teatri/teatro-duse", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("villa-aldini", "Villa Aldini", 'storia', 'Palazzi e ville', (44.48145, 11.33007),
      "Una villa neoclassica sul colle dell'Osservanza, affacciata su Bologna. La volle Antonio Aldini dal 1811, su progetto di Giuseppe Nadi, che inglobò nell'edificio l'antica Rotonda della Madonna del Monte. Pier Paolo Pasolini la scelse come set per una parte del film Salò. Il Comune ha in corso un progetto per recuperarla e destinarla ad attività culturali.",
      "La rotonda antica chiusa dentro una villa neoclassica", "Via dell'Osservanza 35/a, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/villa-aldini',
      [["Bologna Welcome, Villa Aldini", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/villa-aldini", "uff"]], indoor=False, view=True, status='warn', statusNote="L'interno non è visitabile: è in corso un progetto di riqualificazione (fonte: Bologna Welcome).", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("collegio-di-spagna", "Collegio di Spagna", 'storia', 'Palazzi e ville', (44.49059, 11.33815),
      "Il cardinale Egidio Albornoz lo fondò nel 1364 per gli studenti spagnoli dell'Università. Dietro le alte mura c'è un cortile trecentesco in mattoni, raggiunto da un portale in arenaria del 1525 e da un loggiato. Su un lato sta la chiesa di San Clemente, con il campanile a vela e un polittico di Marco Zoppo. All'angolo della strada, sulla casa detta del Cervantes, si vedono gli stemmi di Spagna e del fondatore.",
      "Dal 1364 la casa degli studenti spagnoli a Bologna", "Via Collegio di Spagna 4, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/collegio-di-spagna',
      [["Bologna Welcome, Collegio di Spagna", "https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/collegio-di-spagna", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("villa-aldrovandi-mazzacorati", "Villa Aldrovandi Mazzacorati", 'storia', 'Palazzi e ville', (44.46965, 11.36998),
      "Nell'ala sinistra della villa si nasconde un teatrino privato da 80 posti, inaugurato il 24 settembre 1763 con una tragedia di Voltaire. Lo volle Giovan Francesco Aldrovandi, attore dilettante e autore di commedie. Due balconate a U sono rette da venti fra tritoni e cariatidi, fra affreschi in colori pastello, e l'acustica è famosa. Un'associazione vi organizza concerti, opere e conferenze.",
      "Un teatro in villa del 1763, con venti tritoni e cariatidi", "Via Toscana 17-19, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/cinema-e-teatri/teatro-di-villa-aldrovandi-mazzacorati',
      [["Bologna Welcome, Teatro di Villa Aldrovandi Mazzacorati", "https://www.bolognawelcome.com/it/luoghi/cinema-e-teatri/teatro-di-villa-aldrovandi-mazzacorati", "uff"]], indoor=False, view=False, status='warn', statusNote="Il teatro si visita su prenotazione: prenotazioni@succedesoloabologna.it (fonte: Bologna Welcome).", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("parco-del-paleotto", "Parco del Paleotto", 'natura', 'Parchi e riserve naturali', (44.44386, 11.35491),
      "Ventuno ettari di campagna rimasta com'era, sul fianco sinistro della valle del Savena. I sentieri seguono le vecchie cavedagne fra prati e campi, lungo filari di alberi da frutto e di aceri campestri che un tempo reggevano le viti. Il bosco spontaneo cresce solo vicino al torrente e sui pendii più ripidi. Prende il nome dai Paleotti, casata bolognese padrona di queste terre fino alla chiesa di Jola.",
      "Campagna bolognese di una volta, con gli aceri che reggevano le viti", "Via del Paleotto, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/parchi-e-giardini/parco-del-paleotto',
      [["Bologna Welcome, Parco del Paleotto", "https://www.bolognawelcome.com/it/luoghi/parchi-e-giardini/parco-del-paleotto", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("sostegno-del-torreggiani", "Sostegno del Torreggiani", 'locale', 'Angoli nascosti', (44.52789, 11.33901),
      "Un ascensore per barche del 1560 circa: la conca in muratura permetteva di superare il dislivello lungo il corso d'acqua. Attorno restano la casa di manovra, ancora nella forma originale, e alcune abitazioni. Sulla casa c'era un rilievo in cotto con la Madonna e il Bambino, visibile fino a pochi anni fa. Oggi si vede solo la cornice vuota.",
      "La chiusa del Cinquecento che faceva salire le barche di livello", "Via del Sostegno 5, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/archeologia-industriale/sostegno-del-torreggiani',
      [["Bologna Welcome, Sostegno del Torreggiani", "https://www.bolognawelcome.com/it/luoghi/archeologia-industriale/sostegno-del-torreggiani", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("torre-di-maratona", "Torre di Maratona", 'storia', 'Torri', (44.49237, 11.31093),
      "La torre in laterizio che spunta dallo stadio Dall'Ara, ai piedi del colle di San Luca. La disegnò l'architetto Giulio Ulisse Arata e fu finita nel 1929, tre anni dopo l'inaugurazione dell'impianto, allora chiamato Littoriale. Lo stadio, dell'ingegnere Umberto Costanzini, conserva anche gli archi originari in mattoni e fu il primo in Italia costruito per iniziativa pubblica. Accanto passa il portico della Certosa.",
      "Lo stadio degli anni Venti con una torre di mattoni come insegna", "Via Andrea Costa, Bologna", 'Da verificare', False, 'https://www.visitemiliaromagna.com/it/cosa-fare/luoghi-dello-sport/stadio-renato-dall-ara',
      [["Emilia-Romagna Turismo, Stadio Renato Dall'Ara", "https://www.visitemiliaromagna.com/it/cosa-fare/luoghi-dello-sport/stadio-renato-dall-ara", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("museo-tolomeo", "Museo Tolomeo", 'musei', 'Tematici', (44.48634, 11.34821),
      "Una sala dell'Istituto dei Ciechi Francesco Cavazza dove gli oggetti della sua storia, tecnologici e non, si toccano e si ascoltano. Il commento sonoro non solo li descrive: li mette in scena, e lega le vicende dell'istituto a quelle di Bologna. Accanto a ritratti e opere d'arte si raccolgono storie ed esperienze. Ingresso gratuito.",
      "Un museo da ascoltare e da toccare", "Via Castiglione 71, Bologna", 'Gratuito', True, 'https://www.bolognawelcome.com/it/luoghi/musei-e-collezioni-private/museo-tolomeo',
      [["Bologna Welcome, Museo Tolomeo", "https://www.bolognawelcome.com/it/luoghi/musei-e-collezioni-private/museo-tolomeo", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("museo-europeo-degli-studenti", "Museo Europeo degli Studenti", 'musei', 'Storia della città', (44.49694, 11.35238),
      "A Bologna, più di otto secoli fa, furono gli studenti a darsi regole e riti tutti loro. Questo museo parla di loro: come sono cambiate nel tempo la vita e l'identità di chi studia, a Bologna e in tutta Europa.",
      "Otto secoli di studenti, non di professori", "Via Zamboni 33, Bologna", 'Da verificare', False, 'https://cultura.gov.it/luogo/museo-europeo-degli-studenti',
      [["Ministero della Cultura, Museo Europeo degli Studenti", "https://cultura.gov.it/luogo/museo-europeo-degli-studenti", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("museo-della-sanita-e-dell-assistenza", "Museo della Sanità e dell'Assistenza", 'musei', 'Storia della città', (44.4933, 11.34436),
      "Accanto a Santa Maria della Vita, nelle stanze del vecchio ospedale di Bologna, aperto dal 1260 al 1798. Lo fondarono i Battuti, una confraternita di laici che creò la prima casa di cura della città. I loro oggetti di devozione raccontano la storia della salute e della carità.",
      "L'ospedale di Bologna che aprì nel 1260", "Via Clavature 8, Bologna", 'Da verificare', False, 'https://cultura.gov.it/luogo/museo-della-sanita-e-dell-assistenza',
      [["Ministero della Cultura, Museo della Sanità e dell'Assistenza", "https://cultura.gov.it/luogo/museo-della-sanita-e-dell-assistenza", "uff"]], indoor=False, view=False, status='ok', statusNote="", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("collezione-di-anatomia-comparata", "Collezione di Anatomia Comparata", 'musei', 'Scienza e università', (44.4961, 11.35437),
      "Scheletri e organi di animali messi in fila per capire come siamo fatti noi. È una delle raccolte più note al mondo nel suo genere: ne sono esposti circa millecinquecento pezzi. Il primo percorso si può toccare con le mani, e ha le scritte in braille: fu il primo in Italia, nel 1988. Si impara molto anche solo dai denti.",
      "Gli scheletri che si possono toccare", "Via Francesco Selmi 3, Bologna", 'Da verificare', False, 'https://sma.unibo.it/it/il-sistema-museale/collezione-di-anatomia-comparata/collezione-di-anatomia-comparata',
      [["Sistema Museale di Ateneo di Bologna, Collezione di Anatomia Comparata", "https://sma.unibo.it/it/il-sistema-museale/collezione-di-anatomia-comparata/collezione-di-anatomia-comparata", "uff"]], indoor=False, view=False, status='warn', statusNote="Chiusa in agosto, il lunedì e nei fine settimana.", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("ex-chiesa-di-san-mattia", "Ex chiesa di San Mattia", 'sacro', 'Chiese e pievi', (44.49361, 11.33383),
      "Una chiesa del Cinquecento che ha perso gli altari e tenuto il teatro. Le monache domenicane ci avevano tele di Tintoretto e Guido Reni, i pittori del Settecento coprirono i muri di finte colonne e finte prospettive, alla maniera dei Bibiena. Napoleone la ridusse a magazzino. Restaurata, oggi ospita arte, danza e musica.",
      "Le finte architetture dipinte sui muri", "Via Sant'Isaia, Bologna", 'Da verificare', False, 'https://cultura.gov.it/luogo/ex-chiesa-di-san-mattia',
      [["Ministero della Cultura, Ex chiesa di San Mattia", "https://cultura.gov.it/luogo/ex-chiesa-di-san-mattia", "uff"]], indoor=False, view=False, status='warn', statusNote="Apre solo in occasione di eventi.", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("museo-anteros", "Museo Anteros", 'musei', 'Arte antica', (44.48617, 11.3483),
      "Qui i quadri si toccano. All'Istituto dei ciechi Cavazza hanno rifatto in rilievo una quarantina di opere famose: Giotto, Botticelli, Leonardo, Caravaggio, Hokusai. Si passano le dita sul mantello, sul viso, sulla profondità della stanza. Nacque per chi non vede, ma chi vede chiude gli occhi e scopre che certi quadri non li aveva mai guardati.",
      "I quadri famosi da guardare con le dita", "Via Castiglione 71, Bologna", 'Da verificare', False, 'https://cultura.gov.it/luogo/museo-tattile-di-pittura-antica-e-moderna-anteros',
      [["Ministero della Cultura, Museo Anteros", "https://cultura.gov.it/luogo/museo-tattile-di-pittura-antica-e-moderna-anteros", "uff"]], indoor=False, view=False, status='warn', statusNote="Si visita su prenotazione.", hours="Spazio aperto: verifica eventuali limitazioni"),
    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)
    L("museo-della-comunicazione-mille-voci-mil", "Museo della Comunicazione Mille voci mille suoni", 'musei', 'Tematici', (44.5008, 11.31989),
      "Duecento anni di voci e di suoni in ottocento oggetti, in una via tranquilla di Bologna. Le prime radio, i grammofoni, gli strumenti che suonano da soli, le televisioni, il cinema, la canzone italiana. Ci sono anche una biblioteca e una cineteca.",
      "Le radio, i grammofoni e gli strumenti che suonano da soli", "Via Col di Lana 7, Bologna", 'Da verificare', False, 'https://www.bolognawelcome.com/it/luoghi/musei-e-collezioni-private/museo-della-comunicazione-mille-voci-mille-suoni-',
      [["Bologna Welcome, Museo della Comunicazione Mille voci mille suoni", "https://www.bolognawelcome.com/it/luoghi/musei-e-collezioni-private/museo-della-comunicazione-mille-voci-mille-suoni-", "uff"]], indoor=False, view=False, status='warn', statusNote="Solo su appuntamento, per gruppi di almeno 15 persone (fonte: Bologna Welcome).", hours="Spazio aperto: verifica eventuali limitazioni"),
]

# MiC di Bologna non inseriti, con il motivo (ISTRUZIONI: «inseriti o scartati con motivo»)
SCARTI = {
    "DBUnico.101932": "da rivalutare: collezione aziendale, nessuna pagina ufficiale di visita letta",
    "DBUnico.101933": "da rivalutare: dentro l'Istituto Rizzoli, nessuna pagina ufficiale di visita letta",
    "DBUnico.101939": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.101943": "raccolta di una scuola (Liceo Galvani), nessuna apertura al pubblico trovata",
    "DBUnico.101946": "dentro la Basilica di San Domenico, già nella guida",
    "DBUnico.101947": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.101949": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.101951": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.101955": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.101958": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.101961": "da rivalutare: Collezione di Fisica, nessuna pagina letta",
    "DBUnico.101962": "dentro il Complesso di Santo Stefano, già nella guida",
    "DBUnico.101966": "dentro la Basilica di San Petronio, già nella guida",
    "DBUnico.101967": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.101970": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.101974": "da rivalutare: solo una riga in Bologna Welcome, senza indirizzo",
    "DBUnico.101975": "raccolta di dipartimento universitario, nessuna apertura al pubblico trovata",
    "DBUnico.104948": "dentro Palazzo Poggi, già nella guida",
    "DBUnico.105208": "raccolta dell'Accademia di Belle Arti, nessuna apertura al pubblico trovata",
    "DBUnico.105544": "raccolta di dipartimento universitario, nessuna apertura al pubblico trovata",
    "DBUnico.107814": "teatrino in villa, nessuna apertura al pubblico trovata",
    "DBUnico.107817": "teatro di spettacoli, nessuna visita trovata",
    "DBUnico.107826": "teatrino in villa, nessuna apertura al pubblico trovata",
    "DBUnico.107864": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.107927": "dentro Palazzo Re Enzo (aggiunto), nessuna descrizione propria letta",
    "DBUnico.107943": "raccolta di dipartimento universitario, nessuna apertura al pubblico trovata",
    "DBUnico.107959": "teatrino, nessuna apertura al pubblico trovata",
    "DBUnico.107997": "teatro di spettacoli (Arena del Sole), nessuna visita trovata",
    "DBUnico.108018": "teatro di spettacoli (Teatro Duse), nessuna visita trovata",
    "DBUnico.111075": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.111089": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.111125": "da rivalutare: nessuna descrizione nelle fonti ufficiali lette",
    "DBUnico.117531": "ex chiesa, nessuna apertura al pubblico trovata",
    "DBUnico.158253": "archivio (consultazione), non è un luogo di visita",
    "DBUnico.20427": "ex chiesa, nessuna apertura al pubblico trovata",
}


def js(v):
    return json.dumps(v, ensure_ascii=False)


def riga(p):
    campi = ["id", "name"] + (["mic"] if p["mic"] else []) + ["cat", "sub", "lat", "lng"]
    t = "{" + ",".join(f"{k}:{js(p[k])}" for k in campi) + ",\n"
    t += f" desc:{js(p['desc'])},\n why:{js(p['why'])},\n"
    t += " " + ",".join(f"{k}:{js(p[k])}" for k in ("address", "price", "free", "card", "unesco", "view", "indoor", "status")) + ","
    if p["statusNote"]:
        t += f"statusNote:{js(p['statusNote'])},"
    t += "\n " + ",".join(f"{k}:{js(p[k])}" for k in ("hours", "booking", "duration", "access")) + ",\n"
    t += f" official:{js(p['official'])},\n sources:[" + ",\n          ".join(js(s) for s in p["sources"]) + "]}"
    return t


def main():
    f = os.path.join(QUI, "places-bologna.js")
    s = open(f, encoding="utf-8").read()
    senza = [p["id"] for p in NUOVI if p["lat"] is None]
    if senza:
        raise SystemExit(f"bologna-aggiunte: mancano le coordinate di {senza} (bologna-coord.json)")
    nuovi = [p for p in NUOVI if f'id:"{p["id"]}"' not in s]
    if nuovi:
        fine = s.rstrip().rfind("];")
        s = s[:fine].rstrip().rstrip(",") + ",\n\n" + ",\n\n".join(riga(p) for p in nuovi) + "\n];\n" + s[fine + 2:].lstrip("\n")
        open(f, "w", encoding="utf-8").write(s)
    open(os.path.join(QUI, "bologna-scarti.txt"), "w", encoding="utf-8").write(
        "# MiC di Bologna non inseriti nella guida, con il motivo (bologna-aggiunte.py, 3/12/2026)\n"
        + "".join(f"scarto: {k} | {v}\n" for k, v in SCARTI.items()))
    print(f"bologna-aggiunte: {len(nuovi)} luoghi aggiunti ({len(NUOVI)} in elenco), {len(SCARTI)} scarti con motivo")


if __name__ == "__main__":
    main()
