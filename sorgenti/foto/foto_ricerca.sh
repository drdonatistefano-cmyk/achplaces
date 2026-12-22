#!/usr/bin/env bash
# 12/12/2026: il passo «Cerca» del flusso unico .github/workflows/foto-ricerca.yml (prima otto flussi quasi uguali).
# Legge: IN_FONTE, IN_GRUPPI, IN_CODA, IN_USCITA, IN_RAMO, IN_PARAMETRI, GRUPPO. Prova: sorgenti/foto/prova_foto_ricerca.sh
set -euo pipefail

# impostazioni in più: solo NOME=valore con nomi ammessi e valori semplici (niente comandi infilati nel campo)
AMMESSI=" MINUTI LARGO LARGO_M GRANDE PAUSA MODO "
for kv in ${IN_PARAMETRI:-}; do
  if [[ "$kv" =~ ^([A-Z_]+)=([A-Za-z0-9_./-]*)$ ]] && [[ "$AMMESSI" == *" ${BASH_REMATCH[1]} "* ]]; then
    export "${BASH_REMATCH[1]}=${BASH_REMATCH[2]}"
  else
    echo "impostazione non ammessa: $kv" >&2; exit 2
  fi
done
export MINUTI="${MINUTI:-100}" GRUPPI="${IN_GRUPPI:-1}" RAMO="${IN_RAMO:-}"
[ -n "${IN_USCITA:-}" ] && export OUT_FOTO="$IN_USCITA"
[ -n "${IN_CODA:-}" ] && export CODA="$IN_CODA" CODA_EU="$IN_CODA" CODA_CAT="$IN_CODA"
[ -n "${IN_RAMO:-}" ] && { git config user.name "achplaces-bot"; git config user.email "actions@users.noreply.github.com"; }

case "${IN_FONTE:-}" in
  vicine)      CMD=(python sorgenti/foto/actions_foto9.py "$GRUPPO") ;;
  vicine-osm)  export OSM_FILE="luoghi.geojsonseq"; CMD=(python sorgenti/foto/actions_foto9.py "$GRUPPO") ;;
  openverse)   CMD=(python sorgenti/foto/actions_openverse.py "$GRUPPO") ;;
  mapillary)   CMD=(python sorgenti/foto/actions_mapillary.py "$GRUPPO") ;;
  europeana)   CMD=(python sorgenti/foto/actions_europeana.py "$GRUPPO") ;;
  commons-cat) CMD=(python sorgenti/foto/actions_commonscat.py "$GRUPPO") ;;
  wikidata)    CMD=(python sorgenti/foto/actions_wikidata.py "$GRUPPO") ;;   # 13/12/2026: coda da gen_coda_wikidata.py, guardata a vista
  commons-testo) CMD=(python sorgenti/foto/actions_commonstesto.py "$GRUPPO") ;;   # 13/12/2026: coda da gen_coda_commonstesto.py
  fonti-ufficiali) CMD=(python sorgenti/foto/actions_fonti.py "$GRUPPO") ;;   # 22/12/2026: licenza dichiarata dai siti ufficiali (MODO=licenze) e loro foto (MODO=foto)
  *) echo "fonte sconosciuta: ${IN_FONTE:-}" >&2; exit 2 ;;
esac
if [ "${SECCO:-}" = "1" ]; then
  env | grep -E '^(MINUTI|GRUPPI|RAMO|OUT_FOTO|CODA|CODA_EU|CODA_CAT|OSM_FILE|LARGO|LARGO_M|GRANDE|PAUSA|MODO)=' | sort
  echo "COMANDO: ${CMD[*]}"; exit 0
fi
"${CMD[@]}"
