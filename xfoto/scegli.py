import json,glob,math,re,unicodedata
Q='/home/claude/lavoro/xfoto/';C=json.load(open(Q+'prime.json'));R={c[0]:i for i,c in enumerate(C)}
SC={6:1,24:1,32:1,45:1,49:1,57:2,77:1,86:2,122:1,130:2,139:1,169:1,182:1,185:2,186:2,191:1,207:2,218:1,239:1,254:2,265:2,270:1,272:2,290:2,293:1,304:1,330:2,342:1,345:1,349:2,365:1,375:1,421:2,441:2,452:1,457:1,470:2,472:1,474:2,482:1,486:1,496:1,504:2}
VIA=[28,34,38,43,55,72,80,88,118,137,142,143,152,155,166,170,171,195,199,203,248,261,266,275,286,287,288,289,295,316,323,336,372,373,387,399,402,422,427,442,454,477,502,512,523,524,528]
json.dump({C[n][0]:f'{C[n][0]}~{j}' for n,j in SC.items()},open(Q+'scelta.json','w'));json.dump([C[n][0] for n in VIA],open(Q+'via.json','w'))
S={}
for f in sorted(glob.glob('/home/claude/lavoro/acque/schede-orig/x*.jsonl')):
    for l in open(f):
        s=json.loads(l);S[s['k']]=(s,f[-9:-6])
print(json.dumps(next(iter(S.values()))[0],ensure_ascii=False)[:1500])
