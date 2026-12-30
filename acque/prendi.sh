cd /home/claude/achplaces
for k in 0 1 2 3 4 5 6 7 8 9 eea; do git fetch -q --depth 1 origin claude/places-acque-l$k 2>/dev/null && git archive FETCH_HEAD | tar -x -C /home/claude/lavoro/acque/letture; done
ls -la /home/claude/lavoro/acque/letture | awk '{print $9,$5}' | tr '\n' ' '
