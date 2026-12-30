# foto, viste dall'alto e link per le schede montate: lancia.sh NOME PARTI_FOTO PARTI_ALTO
set -e
cd /home/claude/lavoro/acque; python3 - <<'P'
import json
u=sorted({y['u'] for s in json.load(open('/home/claude/lavoro/acque/buone.json')) for y in s['fonti']}); json.dump(u,open('/home/claude/acqwt/acque/link.json','w')); print('link',len(u))
P
cp coda-aeree.json /home/claude/acqwt/acque/; cd /home/claude/acqwt; git ls-files .github/workflows | xargs -r git rm -q --cached; git ls-files -o .github/workflows | while read f; do mv "$f" /tmp/; done; mkdir -p .github/workflows
python3 - "$1" "$2" "$3" <<'P'
import sys
n,f,a=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
c=[f'          - {{ n: foto{i}, r: "python acque/foto.py {i}/{f}" }}' for i in range(f)]+[f'          - {{ n: alto{i}, r: "python acque/actions_aeree.py acque/coda-aeree.json out --parte {i}/{a}" }}' for i in range(a)]+['          - { n: link, r: "python acque/link.py" }']
open('.github/workflows/giro.yml','w').write(f'''name: Foto, viste dall'alto e fonti ({n})
on: {{ push: {{ branches: [claude/places-{n}] }} }}
permissions: {{ contents: write }}
jobs:
  g:
    runs-on: ubuntu-latest
    timeout-minutes: 120
    strategy:
      fail-fast: false
      matrix:
        c:
'''+'\n'.join(c)+f'''
    steps:
      - uses: actions/checkout@v4
      - run: mkdir -p out; pip -q install requests pillow; ${{{{ matrix.c.r }}}}
      - if: always()
        run: |
          cd out; git init -q; git config user.name achplaces-bot; git config user.email actions@users.noreply.github.com; git add -A; git commit -qm "{n} ${{{{ matrix.c.n }}}}"
          git push -qf "https://x-access-token:${{{{ github.token }}}}@github.com/${{{{ github.repository }}}}.git" HEAD:refs/heads/claude/places-{n}-${{{{ matrix.c.n }}}}
''')
P
git add -A; git -c user.name=achplaces-bot -c user.email=actions@users.noreply.github.com commit -qm "Foto, viste e fonti: $1"; git push -qf origin HEAD:refs/heads/claude/places-$1; echo lanciato
