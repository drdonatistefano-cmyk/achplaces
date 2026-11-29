# Mappa delle fonti di Places

Scritta da `python3 sorgenti/fonti/fonti.py --md` il 29/11/2026: non si corregge a mano. Le famiglie e i flussi stanno in `sorgenti/fonti/famiglie.json`; le pagine nelle schede (`sorgenti/data/spec-*.txt`, `places-bologna.js`).

## Come si aggiorna, senza spendere

1. **Mercoledì notte** il flusso «Sentinella delle fonti» (GitHub, gratis: il repository è pubblico) legge ogni pagina delle famiglie «sentinella» e ne salva l'impronta nel ramo `fonti`.
2. `python3 sorgenti/fonti/fonti.py --novita` dice quali pagine sono cambiate **su orari, prezzi o chiusure** e quali schede le usano (`--tutte` anche gli altri cambiamenti di testo).
3. Si rileggono **solo quelle pagine** (WebFetch, o `strumenti/leggi_online.py` dell'officina con `--url`) e si corregge la riga della scheda in `spec-*.txt`, su un ramo `claude/…` con anteprima.
4. Le pagine che GitHub non raggiunge (famiglie «officina», siti che bloccano i server) si rileggono solo quando una scheda lo chiede: avviso in scadenza (`--scadenze`), segnalazione, giro mirato su una regione (`--regione`).
5. I dati in blocco si confrontano per differenza con i loro flussi (tabella «Flussi» qui sotto).

## Famiglie

| Famiglia | Pagine | Siti | Schede | Lettura | Note |
|---|---:|---:|---:|---|---|
| Italia.it (portale nazionale del turismo) (`italia-it`) | 1959 | 2 | 5380 | sentinella | Fonte principale delle schede dei comuni e dei luoghi della cultura. |
| Ministero della Cultura (luoghi della cultura e musei statali) (`mic`) | 1521 | 83 | 2356 | officina | cultura.gov.it chiude la porta ai server di GitHub (11/11/2026): la sentinella prova, ma le pagine non raggiunte si rileggono dall'officina. Per i luoghi nuovi o chiusi c'è il flusso «Dati del Ministero» (mic.yml, banca dati DBUnico), che si confronta per differenza con i codici mic= delle schede. |
| Touring Club Italiano e Bandiere arancioni (`touring`) | 330 | 6 | 1085 | sentinella |  |
| I Borghi più belli d'Italia (`borghi`) | 254 | 2 | 1330 | sentinella | L'elenco dei borghi certificati ha il suo flusso mensile «Link Borghi e UNESCO» (borghi-unesco.yml). |
| UNESCO, Patrimonio mondiale (`unesco`) | 23 | 2 | 76 | sentinella |  |
| FAI, Fondo per l'Ambiente Italiano (`fai`) | 361 | 4 | 443 | sentinella | Beni FAI: sorgenti/fai.py; giornate FAI non sono luoghi. |
| Portali turistici delle Regioni (`portali-regionali`) | 3144 | 47 | 7709 | sentinella | letsmarche.it e turismofvg.it bloccano spesso la lettura automatica: le pagine non raggiunte vanno all'officina. |
| Cataloghi regionali dei beni culturali (`cataloghi-regionali`) | 384 | 40 | 658 | sentinella |  |
| Parchi e aree protette (`parchi`) | 292 | 58 | 628 | sentinella |  |
| Portali turistici locali (province, ATL, APT, consorzi) (`portali-locali`) | 1861 | 194 | 3491 | sentinella |  |
| Siti dei Comuni (`comuni`) | 2201 | 1029 | 3556 | sentinella | Molti siti dei Comuni stanno sulla piattaforma comune.<nome>.<sigla>.it; quelli non raggiungibili da GitHub vanno all'officina. |
| Siti ufficiali dei luoghi (musei, fondazioni, diocesi, gestori) (`siti-ufficiali`) | 1473 | 906 | 2097 | sentinella | Tutto ciò che non sta in un'altra famiglia. |

## Flussi che aggiornano per differenza

| Flusso | File | Quando | Che cosa | Differenza |
|---|---|---|---|---|
| Sentinella delle fonti | `.github/workflows/sentinella-fonti.yml` | mercoledì notte, gratis su GitHub | impronta di ogni pagina fonte delle famiglie «sentinella»: dice quali pagine sono cambiate e se il cambiamento tocca orari, prezzi o chiusure | python3 sorgenti/fonti/fonti.py --novita |
| Controllo di tutti i link | `.github/workflows/link.yml` | lunedì, gratis su GitHub | pagine rotte (404) o spostate | link-proposte.yml e link-applica.yml |
| Dati del Ministero (DBUnico) | `.github/workflows/mic.yml` | a mano, per provincia | luoghi della cultura del Ministero con sito, orari, chiusura | confronto dei codici mic= delle schede con mic-<provincia>.json del ramo foto |
| Biglietti e ingressi gratuiti dalle pagine ufficiali | `.github/workflows/biglietti.yml` | lunedì | link ai biglietti e ingressi gratuiti | risultato nel ramo foto |
| Link Borghi e UNESCO | `.github/workflows/borghi-unesco.yml` | il 3 di ogni mese | borghi certificati e siti UNESCO | sorgenti/link/borghi_unesco.py |
| Voci di Wikipedia e foto | `.github/workflows/wiki.yml, foto.yml, foto6.yml` | lunedì | link a Wikipedia, foto e coordinate | solo i luoghi nuovi o cambiati |
| Cataloghi partner | `.github/workflows/tiqets.yml, gyg.yml, ticketone.yml` | il primo del mese | prodotti nuovi dei partner | solo i prodotti nuovi |
| Eventi qui (Ach's Events) | `.github/workflows/eventi-qui.yml` | ogni notte | luoghi con eventi e sedi nuove di Events senza scheda | link-da-fare.json, visto da strumenti/avvio.py places |

## Siti più usati per famiglia

- **Italia.it (portale nazionale del turismo)**: www.italia.it (1939), italia.it (20)
- **Ministero della Cultura (luoghi della cultura e musei statali)**: cultura.gov.it (1250), sigecweb.beniculturali.it (35), idese.cultura.gov.it (24), luoghidelcontemporaneo.cultura.gov.it (12), pompeiisites.org (11), museilombardia.cultura.gov.it (10), direzioneregionalemuseilazio.cultura.gov.it (10), beniabbandonati.cultura.gov.it (9), museiabruzzo.cultura.gov.it (7), reggiadicaserta.cultura.gov.it (6), sabapchpe.cultura.gov.it (6), sabapmetropolitanana.cultura.gov.it (6), e altri 71 siti
- **Touring Club Italiano e Bandiere arancioni**: www.touringclub.it (272), www.bandierearancioni.it (31), admin-istituzionale.touringclub.it (11), touringclub.it (9), inviaggio.touringclub.it (6), admin-turistico.touringclub.it (1)
- **I Borghi più belli d'Italia**: borghipiubelliditalia.it (249), museovirtuale.borghipiubelliditalia.it (5)
- **UNESCO, Patrimonio mondiale**: whc.unesco.org (21), www.unesco.it (2)
- **FAI, Fondo per l'Ambiente Italiano**: fondoambiente.it (320), ticket.fondoambiente.it (34), www.fondoambiente.it (5), faiprenotazioni.fondoambiente.it (2)
- **Portali turistici delle Regioni**: www.visittuscany.com (499), www.sardegnaturismo.it (392), www.in-lombardia.it (379), www.visitlazio.com (268), emiliaromagnaturismo.it (185), www.umbriatourism.it (167), letsmarche.it (151), www.visittrentino.info (138), www.suedtirol.info (130), www.visitsicily.info (120), interregaismart.regione.puglia.it (100), www.turismofvg.it (90), e altri 35 siti
- **Cataloghi regionali dei beni culturali**: www.sardegnacultura.it (82), patrimonioculturale.regione.fvg.it (58), parchiarcheologici.regione.sicilia.it (56), www.lombardiabeniculturali.it (34), www.cultura.trentino.it (20), www.regione.marche.it (14), orbs.regione.sicilia.it (13), lombardiabeniculturali.it (11), venetoaroundme.regione.veneto.it (11), retemusei.regione.lazio.it (10), www.regione.sicilia.it (9), www.regione.fvg.it (8), e altri 28 siti
- **Parchi e aree protette**: www.parchilazio.it (71), www.parcomajella.it (36), www.parcogargano.it (25), www.sibillini.net (18), www.gransassolagapark.it (12), www.parcodolomitifriulane.it (11), www.parks.it (10), www.parcoabruzzo.it (7), www.parconazionaledelvesuvio.it (7), parconaturalealpiliguri.it (6), www.parcoprealpigiulie.it (6), parcosila.it (5), e altri 46 siti
- **Portali turistici locali (province, ATL, APT, consorzi)**: turismotorino.org (134), www.visitcuneese.it (120), sistemairpinia.provincia.avellino.it (78), www.visitmodena.it (64), www.visitverona.it (57), parmawelcome.it (56), www.feelflorence.it (56), www.visitbrescia.it (46), fuorigenova.cittametropolitana.genova.it (46), www.visitbergamo.net (45), www.merano-suedtirol.it (34), www.turismoroma.it (34), e altri 182 siti
- **Siti dei Comuni**: www.comune.villadossola.vb.it (10), www.comune.muroleccese.le.it (9), comune.vado-ligure.sv.it (9), www.comune.gallipoli.le.it (9), comune.tovo-san-giacomo.sv.it (8), www.comune.sesto-calende.va.it (8), www.comune.jesi.an.it (8), comune.teggiano.sa.it (8), www.comune.portogruaro.ve.it (8), www.comune.grottaminarda.av.it (7), www.comune.agrateconturbia.no.it (7), www.comune.sanmauriziodopaglio.no.it (7), e altri 1017 siti
- **Siti ufficiali dei luoghi (musei, fondazioni, diocesi, gestori)**: www.isprambiente.gov.it (23), abbonamentomusei.it (13), www.alpecimbra.it (10), www.pngp.it (10), www.vicenzae.org (10), www.atl.biella.it (9), rivieradeifiori.travel (9), www.fassa.com (9), riviera.rimini.it (9), www.eppan.com (8), www.museodiocesanoandria.it (8), www.ferrarainfo.com (8), e altri 894 siti

## Avvisi con data di revisione

1034 schede hanno un avviso con `rev=AAAA-MM`; 0 sono già da ricontrollare. Elenco: `--scadenze`.
