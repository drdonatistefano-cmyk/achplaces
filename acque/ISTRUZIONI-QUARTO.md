# Quarto giro: castelli, palazzi, torri, chiese d'arte, musei, attrazioni — Ach's Places

Valgono TUTTE le regole di `ISTRUZIONI-SCHEDE.md` in questa cartella (formato della riga, stile, fonti, inglese, controllo: leggilo per intero prima), con queste differenze.

- **Niente web, niente ricerche, nessuno strumento che apre siti o mappe**: solo i testi del tuo pacchetto `pacchi/ZONA-candidati.json`. Ogni candidato ha già: nome, comune, istat, pv, punto esatto `q` (p = `o`), categoria proposta, `fonti` col testo ufficiale, una foto libera già trovata. Scrivi le schede su quei testi e basta.
- **Una scheda per candidato, se merita**: un luogo che si può vedere almeno da fuori e di cui la fonte racconta qualcosa di preciso (epoca, architettura, opere, storia). Scarta: chiese senza un fatto artistico o storico preciso, uffici, luoghi non più esistenti, pagine di eventi, percorsi, doppioni di ciò che è in `ZONA-guida.txt` (anche con altro nome o come parte dello stesso posto), testi che parlano di un altro luogo o di un altro comune. Chi scarti va in `schede-orig/ZONA-scartati.txt`, una riga: chiave `k`, motivo in tre parole.
- **`k`**: riporta nella scheda la chiave `k` del candidato, tale e quale: serve a ritrovare la foto.
- `cat`: `storia/Castelli e fortezze`, `storia/Torri`, `storia/Palazzi e ville`, `storia/Teatri storici`, `storia/Piazze e centro storico`, `storia/Monumenti e memoriali`, `storia/Archeologia`, `storia/Borghi`, `sacro/Chiese e pievi`, `sacro/Santuari`, `sacro/Abbazie e monasteri`, `sacro/Cattedrali e duomi`, `sacro/Basiliche`, `musei/Tematici`, `musei/Archeologici`, `musei/Arte antica`, `musei/Case museo`, `natura/Giardini botanici` e le altre delle istruzioni. Correggi quella proposta se è sbagliata.
- `nome`: con le maiuscole giuste, breve, senza «(sec. XVI)» né slogan. Se il nome è generico («Chiesa di San Rocco», «Castello») aggiungi il paese o la frazione: «Castello di Thiene», «Chiesa di San Rocco a Lenna».
- **Visitabilità, attenzione speciale**: castelli, palazzi e ville sono spesso privati. Se la fonte dice che è privato, che si visita solo su prenotazione o in certi giorni, che è chiuso, in restauro o si vede solo da fuori: `flag` w e `note` che lo dice. Se la fonte non dice niente, `prezzo` = `Da verificare` e in `desc` niente promesse sull'interno («si visita», «si può entrare» solo se è scritto).
- `prezzo`: `free` solo per piazze, porte, ponti, fontane, mura all'aperto, ruderi liberi, e per le chiese aperte al culto; il prezzo se è scritto e recente; altrimenti `Da verificare`.
- `dur`: chiesa, torre, porta, piazza, palazzo visto da fuori: short; castello o museo da visitare: mid; complessi grandi: long.
- `desc`: 200-460 caratteri. Prima che cosa si vede, poi il fatto che lo rende diverso dagli altri. Ogni secolo, data, nome d'artista deve stare nella fonte. Mai l'elenco completo dei proprietari.
- `perche`: il motivo vero, 25-90 caratteri, diverso per ogni scheda.
- Comune nuovo: serve `lede` in una delle sue schede (lo dice il controllo).
- `q` e `p`: ricopia quelli del candidato.
- Scrivi in `/home/claude/lavoro/acque/schede-orig/ZONA.jsonl` a blocchi di 15 (append), poi copia il file in `schede/ZONA.jsonl` e lancia `cd /home/claude/lavoro/acque && python3 controlla.py ZONA`; correggi tutti gli ERRORI in `schede-orig` (e ricopia). «già in guida»: se è lo stesso luogo togli la scheda, se sei certo che è un altro luogo spostala in `schede-orig/ZONA-da-decidere.txt`.
- Leggi il pacchetto a blocchi di 12-15 candidati per volta, scrivi le loro schede, passa al blocco dopo. Arriva fino in fondo al pacchetto.
Risposta finale: solo tre numeri (schede scritte, scartate, da decidere) e un'eventuale riga su problemi.
