Proposte di correzione dei link di Places, controllo della settimana del 2026-11-30.
Spunta i gruppi da applicare: le correzioni vanno in `sorgenti/data/link_correzioni.json` e si vedono sul sito alla prossima costruzione di Places, dopo il «pubblica». Non spuntare = non cambia nulla.

- [ ] **Pagine spostate nello stesso sito**: 7 <!-- gruppo:spostate -->
  - https://museodisalo.it/orari → https://museodisalo.it/orari-e-prezzi/
  - https://www.bolognawelcome.com/it/area-stampa/porticoes-of-bologna-in-the-unesco-world-heritage-list → https://www.bolognawelcome.com/it/area-stampa/i-portici-di-bologna-patrimonio-dellumanita-unesco--
  - https://www.bolognawelcome.com/it/luoghi/casa-museo/casa-morandi → https://www.bolognawelcome.com/it/luoghi/musei-e-collezioni-private/casa-morandi
  - https://www.bolognawelcome.com/it/luoghi/musei-e-gallerie-darte/mambo---museo-darte-moderna-di-bologna → https://www.bolognawelcome.com/it/luoghi/musei-e-collezioni-private/mambo---museo-darte-moderna-di-bologna
  - https://www.bolognawelcome.com/it/luoghi/musei-e-gallerie-darte/musei-di-palazzo-poggi → https://www.bolognawelcome.com/it/luoghi/musei-e-collezioni-private/musei-di-palazzo-poggi
  - https://www.bolognawelcome.com/it/luoghi/musei-e-gallerie-darte/museo-internazionale-e-biblioteca-della-musica → https://www.bolognawelcome.com/it/luoghi/musei-e-collezioni-private/museo-internazionale-e-biblioteca-della-musica
  - https://www.bolognawelcome.com/it/luoghi/piazze-vie-monumenti/rocchetta-mattei → https://www.bolognawelcome.com/it/luoghi/torri-edifici-storici/rocchetta-mattei
- [ ] **Pagine sparite (si tolgono; copia d'archivio se c'è)**: 26, 23 con copia d'archivio <!-- gruppo:sparite -->
  - https://atlantearchitetturacontemporanea.cultura.gov.it/terme-regina-isabella/ → https://web.archive.org/web/20260309083242/https://atlantearchitetturacontemporanea.cultura.gov.it/terme-regina-isabella/
  - https://sabapascoli.cultura.gov.it/villa-buonaccorsi-potenza-picena-nuove-aperture-per-lestate-2025/ → https://web.archive.org/web/20250627174113/https://sabapascoli.cultura.gov.it/villa-buonaccorsi-potenza-picena-nuove-aperture-per-lestate-2025/
  - https://sabapmetropolitanana.cultura.gov.it/ischia-na-santa-restituta-un-progetto-di-riqualificazione-per-restituire-nuova-vita-a-un-patrimonio-storico-simbolo-dellidentita-culturale-dellisola/ → https://web.archive.org/web/20260513103201/https://sabapmetropolitanana.cultura.gov.it/ischia-na-santa-restituta-un-progetto-di-riqualificazione-per-restituire-nuova-vita-a-un-patrimonio-storico-simbolo-dellidentita-culturale-dellisola/
  - https://sabapmetropolitanana.cultura.gov.it/la-soprintendenza-per-larea-metropolitana-di-napoli-inaugura-il-museo-di-storia-e-archeologia-del-territorio-di-acerra-e-suessula/ → https://web.archive.org/web/20261028163229/https://sabapmetropolitanana.cultura.gov.it/la-soprintendenza-per-larea-metropolitana-di-napoli-inaugura-il-museo-di-storia-e-archeologia-del-territorio-di-acerra-e-suessula/
  - https://sabapmetropolitanana.cultura.gov.it/luoghi_della_cultura/museo-e-castello-di-acerra/ → https://web.archive.org/web/20260414161116/https://sabapmetropolitanana.cultura.gov.it/luoghi_della_cultura/museo-e-castello-di-acerra/
  - https://sabapmetropolitanana.cultura.gov.it/luoghi_della_cultura/parco-urbano-di-liternum/ → https://web.archive.org/web/20260316110832/https://sabapmetropolitanana.cultura.gov.it/luoghi_della_cultura/parco-urbano-di-liternum/
  - https://sabapmetropolitanana.cultura.gov.it/luoghi_della_cultura/villa-augustea-somma-vesuviana/ → https://web.archive.org/web/20260414154730/https://sabapmetropolitanana.cultura.gov.it/luoghi_della_cultura/villa-augustea-somma-vesuviana/
  - https://sabapmetropolitanana.cultura.gov.it/museo-archeologico-di-pithecusae/ → https://web.archive.org/web/20250811135356/https://sabapmetropolitanana.cultura.gov.it/museo-archeologico-di-pithecusae/
  - https://turismotorino.org/en/visit/territory/the-hills-of-the-river-po/chieri → https://web.archive.org/web/20260517001321/https://turismotorino.org/en/visit/territory/the-hills-of-the-river-po/chieri
  - https://turismotorino.org/visit/territory/the-hills-of-the-river-po/carmagnola → si toglie
  - https://www.comune.cesena.fc.it/cesenaturismo/itinerari-cesena-in-mezza-giornata → https://web.archive.org/web/20211016003135/https://www.comune.cesena.fc.it/cesenaturismo/itinerari-cesena-in-mezza-giornata
  - https://www.comune.cesena.fc.it/flex/cm/pages/ServeBLOB.php/L/IT/IDPagina/48825 → si toglie
  - … e altre 14 (elenco completo in `proposte-link.json` sul ramo «foto»)

Da guardare (non rispondono, nessuna proposta prima della seconda settimana): 269.

_Scritto da `sorgenti/link/proposte.py`. Lo applica `sorgenti/link/applica.py` quando una casella è spuntata._
