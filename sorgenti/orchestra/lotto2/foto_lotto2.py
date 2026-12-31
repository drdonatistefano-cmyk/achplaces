"""Foto del lotto: prende scelte.json (chiave -> file scelto a vista) e, dove manca, la vista dall'alto. Scrive la cartella integra/."""
import json,re,shutil,os,sys
sys.path[:0]=['/tmp/lotto/sorgenti/orchestra','/tmp/lotto/sorgenti'];import indice as I
L=sys.argv[1].rstrip('/')+'/';D=L+'integra/';shutil.rmtree(D,ignore_errors=True)
for d in('img','grande','a/f'): os.makedirs(D+d)
sl=lambda s:re.sub(r'[^a-z0-9]+','-',I.norm(s)).strip('-')
M=json.load(open(L+'M.json'));S=json.load(open(L+'scelte.json'));meta={};info={};no=[]
AL=[(L+a,json.load(open(L+a+'/info-0.json'))) for a in('alto2','alto') if os.path.exists(L+a+'/info-0.json')]
B=[s for s in json.load(open('/home/claude/lavoro/acque/buone.json')) if 'pid' in s]
for s in B:
    k=sl(s['nome'])[:50]+'-'+s['istat']
    if k in S:
        v=list(M[S[k]]);v[6]='scelta';meta[s['pid']]=v
        for d in('img','grande'): shutil.copy(L+d+'/'+v[0],D+d)
        continue
    for a,i in AL:
        if k in i and os.path.exists(f'{a}/{k}.webp'): shutil.copy(f'{a}/{k}.webp',D+f"a/f/{s['pid']}.webp");info[s['pid']]=i[k];break
    else: no.append((s['nome'],k))
json.dump(meta,open(D+'meta-0.json','w'),ensure_ascii=False);json.dump({},open(D+'a_vista.json','w'));json.dump([{'p':s['pid'],'n':s['nome'],'com':s['com']} for s in B],open(D+'coda.json','w'),ensure_ascii=False);json.dump(info,open(D+'a/info.json','w'))
print(len(B),'foto vere',len(meta),"dall'alto",len(info),'senza',no,'scelte non usate',[k for k in S if k not in {sl(s['nome'])[:50]+'-'+s['istat'] for s in B}])
