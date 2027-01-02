Proposte di correzione dei link di Places, controllo della settimana del 2027-01-02.
Spunta i gruppi da applicare: le correzioni vanno in `sorgenti/data/link_correzioni.json` e si vedono sul sito alla prossima costruzione di Places, dopo il «pubblica». Non spuntare = non cambia nulla.

- [ ] **Pagine spostate nello stesso sito**: 137 <!-- gruppo:spostate -->
  - https://bolognawelcome.com/home/scopri/percorsi/cultura/i-portici-di-bologna → https://www.bolognawelcome.com/it/blog/i-portici-di-bologna
  - https://borghipiubelliditalia.it/borgo/castellarquato/ → https://borghipiubelliditalia.it/en/borgo/castellarquato/
  - https://borghipiubelliditalia.it/en/?p=10224 → https://borghipiubelliditalia.it/en/borgo/fiumefreddo-bruzio/
  - https://borghipiubelliditalia.it/en/?p=103582 → https://borghipiubelliditalia.it/en/borgo/badolato/
  - https://borghipiubelliditalia.it/en/?p=10481 → https://borghipiubelliditalia.it/en/borgo/guardia-perticara/
  - https://borghipiubelliditalia.it/en/?p=10551 → https://borghipiubelliditalia.it/en/borgo/oratino/
  - https://borghipiubelliditalia.it/en/?p=11053 → https://borghipiubelliditalia.it/en/borgo/buonvicino/
  - https://borghipiubelliditalia.it/en/?p=11348 → https://borghipiubelliditalia.it/en/borgo/rocca-imperiale/
  - https://borghipiubelliditalia.it/en/?p=11425 → https://borghipiubelliditalia.it/en/borgo/esanatoglia/
  - https://borghipiubelliditalia.it/en/?p=37874 → https://borghipiubelliditalia.it/en/borgo/caccuri/
  - https://borghipiubelliditalia.it/en/?p=39790 → https://borghipiubelliditalia.it/en/borgo/casoli/
  - https://borghipiubelliditalia.it/en/?p=9562 → https://borghipiubelliditalia.it/en/borgo/viggianello/
  - … e altre 125 (elenco completo in `proposte-link.json` sul ramo «foto»)
- [ ] **Pagine passate a un altro sito**: 25 <!-- gruppo:altro_sito -->
  - https://casanatale.donizetti.org/ → https://www.teatrodonizetti.it/fondazione/luoghi/casa-natale-donizetti/
  - https://emiliaromagnaturismo.it/en/art-culture/art-cities/farnese-piacenza → https://www.visitemiliaromagna.com/en/blog/farnese-piacenza
  - https://emiliaromagnaturismo.it/en/events/bologna-italbasket-oltre-100-anni-di-infinito-azzurro-mubit → https://www.visitemiliaromagna.com/en/events/bologna-italbasket-oltre-100-anni
  - https://emiliaromagnaturismo.it/en/itineraries/culture-and-nature-in-santa-sofia → https://www.visitemiliaromagna.com/en/itineraries/culture-and-nature-in-santa-sofia
  - https://emiliaromagnaturismo.it/en/itineraries/romagna-and-its-authors → https://www.visitemiliaromagna.com/en/itineraries/romagna-and-its-authors
  - https://emiliaromagnaturismo.it/en/towns/castrocaro-terme → https://www.visitemiliaromagna.com/en/destinations/castrocaro-terme
  - https://emiliaromagnaturismo.it/en/towns/terra-del-sole → https://www.visitemiliaromagna.com/en/destinations/terra-del-sole
  - https://feelflorence.it/en/node/12413 → https://www.destinationflorence.com/en/points-interest/galleria-poggiali
  - https://feelflorence.it/en/node/38661 → https://www.destinationflorence.com/en/points-interest/il-ponte
  - https://polomusealepiemonte.beniculturali.it/index.php/musei-e-luoghi-della-cultura/villa-della-regina/ → https://museipiemonte.cultura.gov.it/index.php/musei-e-luoghi-della-cultura/villa-della-regina/
  - https://www.feelflorence.it/en/node/10970 → https://www.destinationflorence.com/en/points-interest/cattedrale-dellimmagine-former-santo-stefano-al-ponte-museum
  - https://www.feelflorence.it/en/points-interest/teatro-della-pergola → https://www.destinationflorence.com/en/points-interest/teatro-della-pergola
  - … e altre 13 (elenco completo in `proposte-link.json` sul ramo «foto»)

Da guardare (non rispondono, nessuna proposta prima della seconda settimana): 1206.

_Scritto da `sorgenti/link/proposte.py`. Lo applica `sorgenti/link/applica.py` quando una casella è spuntata._
