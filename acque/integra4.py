"""Dopo monta.py: le foto scelte dei luoghi messi, nella forma di integra13.py."""
import json,glob,shutil,os
Q='/home/claude/lavoro/quinto/'; M={}
for f in glob.glob(Q+'foto*/meta-*.json'): M.update(json.load(open(f)))
N=json.load(open(Q+'scelta.json')); B=json.load(open('buone.json')); out={}; no=[]
for s in B:
    k=N.get(s['k']) or next((f"{s['k']}~{i}" for i in range(4) if f"{s['k']}~{i}" in M),None)
    if not k or k not in M or 'pid' not in s: no.append(s['nome']); continue
    v=M[k]; out[s['pid']]=v
    for d in('img','grande'): shutil.copy(glob.glob(Q+f'foto*/{d}/'+v[0])[0],f'integra/{d}/')
json.dump(out,open('integra/meta-0.json','w'),ensure_ascii=False); json.dump({},open('integra/a_vista.json','w')); json.dump([{'p':s['pid'],'n':s['nome'],'com':s['com']} for s in B if 'pid' in s],open('integra/coda.json','w'),ensure_ascii=False); print('foto',len(out),'senza',no[:10])
