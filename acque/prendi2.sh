cd /home/claude/achplaces; mkdir -p /home/claude/lavoro/acque/vive
for r in $(git ls-remote origin 'refs/heads/claude/places-acque-v-*' | cut -f2); do git fetch -q --depth 1 origin $r && git archive FETCH_HEAD | tar -x -C /home/claude/lavoro/acque/vive; done
cd /home/claude/lavoro/acque/vive; python3 - <<'P'
import gzip,json,glob
for f in sorted(glob.glob('*.gz')):
    s=[json.loads(l) for l in gzip.open(f,'rt')]; print(f[:-9],len(s),'punti',sum(bool(x['q']) for x in s),[(x['t'] or x['tt'])[:26] for x in s[5:80:12]])
P
