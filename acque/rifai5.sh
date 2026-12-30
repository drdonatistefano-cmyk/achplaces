set -e
cd /home/claude/pub; git status --short | head -3
cd /home/claude/lavoro/acque; python3 monta.py; python3 punti7.py; python3 integra5.py
bash /home/claude/lavoro/ricostruisci-pub.sh 2>&1 | tail -4; cd /home/claude/pub; python3 /home/claude/lavoro/en.py | cut -c1-900
R=/home/claude/lavoro/acque/integra; INTEGRA_R=$R/ INTEGRA_CODA=$R/coda.json python3 sorgenti/foto/integra13.py 2>&1 | tail -3
bash /home/claude/lavoro/ricostruisci-pub.sh 2>&1 | tail -12
