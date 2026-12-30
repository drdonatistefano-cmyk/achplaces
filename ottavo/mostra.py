import json,sys,re
G=json.load(open('/home/claude/lavoro/ottavo/cand1.json')); n=int(sys.argv[1])
for j in map(int,sys.argv[2].split(',')):
    y=G[j]; f=max(y['f'],key=lambda f:('sardegnacultura' in f[2] or 'sardegnaturismo' in f[2],len(f[1]))); x=re.sub(r'\s+',' ',f[1])
    m=x.find(re.sub(r'^\W+','',y['n'])[:18]); print(f"[{j}] {y['n']} | {(y['z'] or y.get('ci') or ['?'])[:3]} | {[round(a,5) for a in y['q']] if y['q'] else None} {y.get('wd','')}\n {f[0]}\n {x[max(0,m if m<900 else 0):][:n]}\n")
