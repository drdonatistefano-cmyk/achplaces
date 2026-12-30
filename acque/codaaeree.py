import json,sys
sys.path.insert(0,'/home/claude/pub/sorgenti/foto'); import actions_aeree as X
sys.path.insert(0,'/home/claude/lavoro'); import acque1 as A
D='/home/claude/lavoro/acque/'; C=set(k.split('~')[0] for k in json.load(open(D+'foto/scelte.json')).values()); o=[]
for s in json.load(open(D+'buone.json')):
    k=A.sl(s['nome']).replace(' ','-')+'-'+s['istat']
    m=X.metri(s['nome']); m=420 if 'spiagge' in s['cat'] or 'nascosti' in s['cat'] else m
    if s['cat'].endswith('naturali') and m<420: m=1200
    if s['cat'].endswith('fiumi') and m<420: m=420
    if k not in C: o.append({'p':s['pid'],'n':s['nome'],'xy':s['q'],'m':m,**({'zona':1} if s['p']=='l' else {})})
json.dump(o,open(D+'coda-aeree.json','w'),ensure_ascii=False); print(len(o))
