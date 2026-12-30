Ottavo giro di Places (Stefano 30/12/2026 09:42): siti etruschi (Tuscia, Emilia-Romagna, Lombardia, Veneto, Lazio, Toscana, Marche), nuraghi, domus de janas, tombe dei giganti, castelli, palazzi, affreschi, censimento di tutti i musei.
- schede/: schede scritte e controllate con acque/controlla.py (ramo claude/places-settimo-lavoro). sar1 = 47 Sardegna, etr1 = 10 etruschi e archeologia. NON ancora montate né pubblicate.
- ottavo/wd.py censimento da Wikidata; buchi.py confronto con la guida; scopri.py + filtra.py + pulisci.py = pagine ufficiali già lette il cui titolo è un sito o un museo che manca (cand1.json.gz); pernome.py = siti noti cercati per nome (etr.json.gz); mostra.py e m2.py stampano i testi.
- buchi-*.json.gz: ciò che manca in guida secondo Wikidata (da ripulire: contiene doppioni, chiusi, luoghi non visitabili).
- Risultati dell'officina: rami claude/places-ottavo-foto, -alto, -siti (siti ufficiali dei musei mancanti), -osm (musei e siti archeologici di OpenStreetMap).
- I nomi delle foto sono nome-istat (acque1.sl), non l'indirizzo della scheda.
- ottavo/musei-da-scrivere.json.gz: musei che la guida non ha, con punto, comune e testo ufficiale già letto: da scrivere (prima guardare chiusi, doppioni, privati). musei-senza-punto.json.gz: lo stesso senza punto (da cercare con la mappa della chat), da ripulire.
- Lasciati fuori: Necropoli di Barano a Bolsena e Tomba dei Leoni Ruggenti a Veio (fonte: non aperte al pubblico), Gonfienti (punto incerto fra due fonti, apertura da verificare).
