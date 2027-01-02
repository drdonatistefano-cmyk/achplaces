# bash monta_foto.sh CARTELLA: dopo monta.py, ricostruisce, mette inglese, foto vere e viste dall'alto, ricostruisce
set -e
L=$1; cd /home/claude/pub; bash ../lavoro/ricostruisci-pub.sh 2>&1 | tail -8; python3 ../lavoro/en.py; python3 ../lavoro/nono/foto_lotto2.py $L
R=$L/integra/; INTEGRA_R=$R INTEGRA_CODA=${R}coda.json python3 sorgenti/foto/integra13.py | tail -3; python3 sorgenti/foto/integra_aeree.py ${R}a | tail -2; bash ../lavoro/ricostruisci-pub.sh 2>&1 | tail -8
