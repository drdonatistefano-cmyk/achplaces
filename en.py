import json,glob
en=json.load(open('/home/claude/lavoro/testi/en.json')); K={}
for l in open('/home/claude/pub/sorgenti/traduci/testi_it.jsonl'): d=json.loads(l); K[d['k']]=d['t']
h=set()
for f in glob.glob('/home/claude/memoria/*.jsonl'):
    for l in open(f):
        try: h.add(json.loads(l)['k'])
        except Exception: pass
m=[k for k in K if k not in h]; r=[{"k":k,"en":en[K[k]]} for k in m if K[k] in en]
print(len(m),len(r),[K[k][:150] for k in m if K[k] not in en][:10])
s=''.join(json.dumps(z,ensure_ascii=False)+'\n' for z in r)
for p in('/home/claude/trad/memoria/claude.jsonl','/home/claude/memoria/claude.jsonl'): open(p,'a').write(s)
