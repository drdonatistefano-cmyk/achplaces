# Orchestra a indice intero: come si usa (31/12/2026)
Un archivio intero scaricato una volta vale più di mille domande: nessun blocco 429, niente perso oltre i primi risultati.
Cartella di lavoro L (10 GB). Ramo `claude/places-orchestra…`: le officine partono da sole quando cambia la loro coda. Tutto gratis.

**Foto** (circa 1 ora, più il controllo a vista)
1. `indice.py L scarica titoli geo` (25 minuti). Più in fretta: `geo.tsv.gz` dal ramo `orchestra-indice`, poi solo `titoli`.
2. `indice.py L foto`, copiare `L/coda-indice.json` in `sorgenti/orchestra/` e spedire: officina «orchestra-foto» → rami `-foto-0…3`.
3. Guardare a vista (due volte: fogli per luogo, poi le scelte col titolo intero). Si tiene solo il posto giusto e bello.
   I più pericolosi: stesso nome in un altro comune, la chiesa per la spiaggia con lo stesso nome, reperti e insetti per il luogo.
4. Scelte in `sorgenti/foto/rNN/` (meta, a_vista, guardate-scartate: non si riguardano), `foto/integra13.py`, `foto_split.py`,
   `scorri/costruisci.py`. I carboncini (`c/`) non servono più: non aggiungerli.

**Punti** (15 minuti)
1. `punti.py prepara` e spedire: officina «orchestra-punti» → ramo `-punti`, `candidati.json`. Con `indice.py L punti` si aggiunge Commons.
2. `scegli.py candidati.json L/punti-indice.json` elenca; rileggere tutto ciò che si sposta oltre 1 km; `--no ID,ID` toglie, `--scrivi` scrive.
3. `punti_fuori_comune.py` (vuole shapely), poi `indice.py L alto` e officina «orchestra-alto»: le viste dall'alto dei punti spostati
   mostrano il posto vecchio, vanno rifatte (`foto/integra_aeree.py CARTELLA --rifai L/rifai.json`).

Prove: `prova_indice.py`, `prova_punti.py`.
