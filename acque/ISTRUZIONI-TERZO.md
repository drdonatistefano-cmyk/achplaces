# Terzo giro: scavi archeologici, borghi antichi, oasi naturali, parchi — Ach's Places

Valgono TUTTE le regole di `/home/claude/lavoro/acque/ISTRUZIONI-SCHEDE.md` (formato della riga, stile, fonti, inglese, controllo: leggilo per intero prima), con queste differenze.

## Che cosa cerchi (nella tua ZONA)
1. **Scavi archeologici**: parchi e aree archeologiche, necropoli, nuraghi, domus de janas, dolmen e menhir, ville, teatri, anfiteatri, terme e ponti romani, templi, castellieri, mura megalitiche, catacombe, insediamenti rupestri, antiche città. `cat` = `storia/Archeologia` (antiquari e musei archeologici: `musei/Archeologici`).
2. **Borghi antichi citati dagli enti del turismo**: borgo medievale, ricetto, frazione o centro storico descritto da una pagina ufficiale (Regione, Italia.it, Comune, Borghi più belli d'Italia, Bandiere arancioni, Borghi autentici). `cat` = `storia/Borghi`; paese lasciato o villaggio fantasma: `storia/Borghi abbandonati`. Nome della scheda: «Borgo di Nome» (o il nome ufficiale: «Ricetto di Candelo»). `flag` b solo se la fonte dice che è uno dei Borghi più belli d'Italia. In `desc`: che cosa si vede camminando (porta, torre, castello, piazza, chiesa), non le generalità del Comune.
3. **Oasi e riserve**: oasi WWF e LIPU, riserve naturali statali e regionali, biotopi visitabili, paludi, boschi e faggete, monumenti naturali. `natura/Parchi e riserve naturali`.
4. **Parchi**: parchi nazionali e regionali (se manca la loro scheda o un luogo preciso da visitare dentro), giardini botanici e storici aperti (`natura/Giardini botanici`), parchi di città solo se storici o davvero grandi (`natura/Parchi urbani`).
No: giardinetti, parchi gioco, aree cani, parchi divertimento e avventura, uffici e centri visita da soli, percorsi, eventi, visite guidate, location di film, consorzi, frazioni senza niente da vedere.

## Attenzione speciale
- **Visitabilità**: se la fonte dice che si entra solo su prenotazione, solo in certi giorni, o che il sito è chiuso, in restauro o su terreno privato, scrivilo in `note` con `flag` w. Se è chiuso senza data o non visitabile e non si vede da fuori: niente scheda. `prezzo`: quello scritto dalla fonte («€5», «€4, ridotto €2»), `free` se la fonte dice gratuito o se è uno spazio aperto senza cancelli; altrimenti `Da verificare`.
- **Date e secoli** solo se stanno nella fonte. Per l'archeologia di' che cosa si vede oggi sul posto, non solo la storia dello scavo.
- `dur`: scavo piccolo, borgo piccolo o tomba: short; parco archeologico o borgo grande: mid; riserva con sentieri: long.
- `q`: ingresso dello scavo, piazza o cuore del borgo, ingresso o centro della riserva. Le pagine dei Comuni portano spesso il punto del municipio: confronta sempre con i noti o con places_search.
- Stesso luogo già in guida con altro nome (es. il castello che è tutto il borgo, il museo dentro lo scavo): niente doppione. Se il controllo dice «già in guida» e sei certo che è un luogo diverso, scrivi la scheda in `ZONA-da-decidere.jsonl` nella stessa cartella, non rinominarla per aggirarlo.
- Quante: tutte quelle che meritano. Ci si aspetta da 30 a 90 schede per zona. Prima i candidati con testo pronto; poi, fino a circa 40 ricerche, i `noti` più importanti (peso alto) cercando la pagina ufficiale.
- Le pagine lette per intero stanno in `/home/claude/lavoro/acque/letture/`, `/home/claude/lavoro/terzo/letture/` e `/home/claude/ristoranti-archivio/contatti/letture/portali/{portali,comuni}/` (`<sito>.jsonl.gz`, chiavi u, t, q, x).
