set -e
cd /home/claude/pub; rm -rf /tmp/costr; cp -r sorgenti /tmp/costr; cd /tmp/costr; export ACHPLACES=/tmp/sito
python3 build.py | grep -i "errori\|ERRORE\|index"; python3 mappa_build.py | tail -1; python3 traduci/estrai.py | tail -1
cd /home/claude/pub; cp /tmp/costr/traduci/testi_it.jsonl sorgenti/traduci/; python3 sorgenti/porta.py /tmp/costr
python3 sorgenti/foto_split.py | tail -1; ln -s sorgenti/data data; PYTHONPATH=sorgenti python3 sorgenti/traduci/en_build.py /home/claude/pub /home/claude/memoria | tail -1; rm data
python3 sorgenti/zone.py | tail -1; python3 sorgenti/scorri/costruisci.py | tail -1; git status --short | awk '{print $1}' | sort | uniq -c
