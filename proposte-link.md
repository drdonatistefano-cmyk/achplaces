Proposte di correzione dei link di Places, controllo della settimana del 2026-11-29.
Spunta i gruppi da applicare: le correzioni vanno in `sorgenti/data/link_correzioni.json` e si vedono sul sito alla prossima costruzione di Places, dopo il «pubblica». Non spuntare = non cambia nulla.

- [ ] **Pagine sparite (si tolgono; copia d'archivio se c'è)**: 365, 272 con copia d'archivio <!-- gruppo:sparite -->
  - https://aqp.it/sites/default/files/2021-09/com%20AQP_riapertura%20Palazzo%2014%2009.pdf → https://web.archive.org/web/20260710082357/https://aqp.it/sites/default/files/2021-09/com%20AQP_riapertura%20Palazzo%2014%2009.pdf
  - https://bm.bncrm.beniculturali.it/en/the-11-national-library-monuments/abbey-of-farfa/ → https://web.archive.org/web/20210511185659/http://bm.bncrm.beniculturali.it/en/the-11-national-library-monuments/abbey-of-farfa/
  - https://bur.regione.veneto.it/BurvServices/pubblica/burvGalleryDettaglio.aspx?id=276 → si toglie
  - https://complessopilotta.it/ → https://web.archive.org/web/20261104085323/https://complessopilotta.it/
  - https://complessopilotta.it/en/opening-times/ → https://web.archive.org/web/20260124194634/https://complessopilotta.it/en/opening-times/
  - https://complessopilotta.it/en/tickets-fares/ → https://web.archive.org/web/20250930012146/https://complessopilotta.it/en/tickets-fares/
  - https://comune.amantea.cs.it/i-monumenti/ → https://web.archive.org/web/20250428115700/https://comune.amantea.cs.it/i-monumenti/
  - https://comune.corleone.pa.it/canyon-e-cascata-delle-due-rocche/ → si toglie
  - https://comune.corleone.pa.it/directory/le-rocche-di-corleone/ → https://web.archive.org/web/20250522123452/https://comune.corleone.pa.it/directory/le-rocche-di-corleone/
  - https://comune.corleone.pa.it/la-storia/ → https://web.archive.org/web/20250522123131/https://comune.corleone.pa.it/la-storia/
  - https://comune.filattiera.ms.it/vivere-il-comune/luoghi/comune-di-filattiera/ → https://web.archive.org/web/20251028201844/https://comune.filattiera.ms.it/vivere-il-comune/luoghi/comune-di-filattiera/
  - https://comune.linguaglossa.ct.it/ente/la-chiesa-madre/ → https://web.archive.org/web/20231210093631/https://comune.linguaglossa.ct.it/ente/la-chiesa-madre/
  - … e altre 353 (elenco completo in `proposte-link.json` sul ramo «foto»)

Da guardare (non rispondono, nessuna proposta prima della seconda settimana): 0.

_Scritto da `sorgenti/link/proposte.py`. Lo applica `sorgenti/link/applica.py` quando una casella è spuntata._
