#!/bin/bash
# I dati di «Organizza il viaggio» rifatti con le quattro guide di oggi (25/12/2026). Lo chiama pubblica.yml a ogni
# pubblicazione: niente commit, così il repository non cresce. Se qualcosa non va restano i dati già nella cartella.
# uso: bash sorgenti/viaggio/rifai.sh [cartella con le tre guide già scaricate]
set -euo pipefail
cd "$(dirname "$0")/../.."; T=$(mktemp -d); G=${1:-$T/guide}; P=https://github.com/drdonatistefano-cmyk
if [ ! -d "$G" ]; then
  mkdir -p "$G"
  for r in achdinners.com achdishes eventi-bologna; do git clone -q --depth 1 --filter=blob:none --no-checkout $P/$r "$G/$r"; done
  git -C "$G/achdinners.com" sparse-checkout set scorri d lib; git -C "$G/achdishes" sparse-checkout set d
  git -C "$G/eventi-bologna" sparse-checkout set --no-cone '*/eventi.js' '*/mostre.js' '*/visite.js' '*/mappa.js' '/eventi.js' '/mostre.js' '/visite.js' '/mappa.js'
  for r in achdinners.com achdishes eventi-bologna; do git -C "$G/$r" checkout -q; done
fi
python3 sorgenti/viaggio/leggi_dinners.py "$G/achdinners.com" "$T/dinners.json"
node sorgenti/viaggio/leggi_dishes.js "$G/achdishes" "$T/dishes.json"
cp -r viaggio "$T/prima"
# orari (27/12/2026): Ministero e OpenStreetMap dell'ultima settimana (viaggio-orari.yml) e impronte della Sentinella, che dice
# quali pagine sono cambiate. Se non arrivano, o se gli orari sono molti meno di prima, restano quelli nel repository.
OA=sorgenti/viaggio/orari-aperti.json; cp $OA "$T/oa.json"; export IMPRONTE="$T/fonti"
git clone -q --depth 1 -b fonti $P/achplaces "$T/fonti" || echo "::warning::impronte delle fonti non lette"
if git clone -q --depth 1 -b claude/viaggio-orari-dati $P/achplaces "$T/orari" && python3 sorgenti/viaggio/orari_abbina.py "$T/orari" >"$T/abbina.txt" && python3 - "$T/oa.json" $OA <<'P'
import json, sys
a, b = [len(json.load(open(f))["orari"]) for f in sys.argv[1:]]; print("orari aperti: prima", a, "adesso", b); sys.exit(b < a * .85)
P
then :; else echo "::warning::orari aperti nuovi non buoni, restano quelli di prima"; cp "$T/oa.json" $OA; fi
torna() { echo "::warning::Viaggio: dati nuovi non buoni, restano quelli di prima"; rm -rf viaggio; cp -r "$T/prima" viaggio; exit 0; }
python3 sorgenti/viaggio/dati.py --dinners "$T/dinners.json" --cartella-dinners "$G/achdinners.com" --events "$G/eventi-bologna" --dishes "$T/dishes.json" --cartella-dishes "$G/achdishes" || torna
# «Imposta il viaggio» (26/12/2026) si rifà sugli stessi luoghi: se i suoi dati non tornano, restano indietro tutti e due
python3 sorgenti/viaggio/temi.py || torna
node sorgenti/viaggio/prova_viaggio.js || torna
# mai molto meno di prima: una guida letta a metà non deve svuotare la sezione
python3 - "$T/prima" <<'P' || torna
import json, glob, os, sys
n = lambda c: {k: sum(len(json.load(open(f))[k]) for f in glob.glob(os.path.join(c, "d", "*.json"))) for k in "lrpe"}
a, b = n(sys.argv[1]), n("viaggio"); print("prima", a, "adesso", b)
sys.exit(any(b[k] < a[k] * (.5 if k == "e" else .9) for k in "lrpe"))
P
rm -rf "$T"
