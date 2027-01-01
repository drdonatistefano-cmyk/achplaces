import json,re,glob,shutil,os,sys
sys.path[:0]=['/tmp/lotto/sorgenti/orchestra','/tmp/lotto/sorgenti/foto','/tmp/lotto/sorgenti','/tmp/lotto/sorgenti/scorri'];import indice as I
L='/home/claude/lf/';D=L+'integra/';shutil.rmtree(D,ignore_errors=True)
for d in('img','grande','a/f'): os.makedirs(D+d)
sl=lambda s:re.sub(r'[^a-z0-9]+','-',I.norm(s)).strip('-')
M={}
for f in glob.glob(L+'meta-indice*.json'): M.update(json.load(open(f)))
O=json.load(open(L+'o8/meta-0.json'));OF={v[0]:v for v in O.values()};SC=json.load(open('/home/claude/nono/src/ottavo/foto-scelte.json'))
SI={'Messner Mountain Museum Corones':1,'Museo Ettore Archinti':2,"Villa Asquer, musei dell'olio e della musica":1,'Museo degli Alberghieri':1,'Museo Etnografico di San Vito di Cadore':1,'Museo Tolomeo':4,"Museo Delta Antico, sezione all'aperto":1,'Museo dei Cuchi':1,'Casa Rurale di Carcente':1,'Domus di Pescialzu':2,'Museo degli Alpini di Conegliano':1,'Museo dello Strumento Musicale a Fiato':1,"Museo dell'Uomo della Val Rosna":1}
B=[s for s in json.load(open('/home/claude/lavoro/acque/buone.json')) if 'pid' in s];meta={};info={};no=[];IA=json.load(open(L+'alto/info-0.json'));I3=json.load(open(L+'alto3/info-0.json'))
for s in B:
    k=sl(s['nome'])[:50]+'-'+s['istat'];v=None;dove=L
    if s['nome'] in SI:
        c=[v for kk,v in M.items() if kk.startswith(k+'~')];v=c[SI[s['nome']]-1] if c else None
    elif k in SC: v=OF.get(SC[k]['file']);dove=L+'o8/'
    if v:
        v=list(v);v[6]='scelta';meta[s['pid']]=v
        for d in('img','grande'): shutil.copy(dove+d+'/'+v[0],D+d)
        continue
    n3=re.sub(r'\W+','-',s['nome'].lower()).strip('-')
    if n3 in I3: shutil.copy(L+f'alto3/{n3}.webp',D+f"a/f/{s['pid']}.webp");info[s['pid']]=I3[n3]
    elif k in IA and os.path.exists(L+f'alto/{k}.webp'): shutil.copy(L+f'alto/{k}.webp',D+f"a/f/{s['pid']}.webp");info[s['pid']]=IA[k]
    else: no.append((s['nome'],k))
json.dump(meta,open(D+'meta-0.json','w'),ensure_ascii=False);json.dump({},open(D+'a_vista.json','w'));json.dump([{'p':s['pid'],'n':s['nome'],'com':s['com']} for s in B],open(D+'coda.json','w'),ensure_ascii=False);json.dump(info,open(D+'a/info.json','w'))
print(len(B),'foto vere',len(meta),'dall alto',len(info),'senza',no)
