"""Mette le schede di acque/schede nei file spec di pub, coi punti e l'inglese (rilanciabile: salta le schede già dentro)."""
import json,glob,re,sys,os,collections
sys.path[:0]=['/home/claude/lavoro/acque','/home/claude/lavoro']
import controlla as K, acque1 as A
import unicodedata
B='/home/claude/pub/'; I=K.I; CG=K.CG; tutte=[]
for f in sorted(glob.glob('/home/claude/lavoro/acque/schede/*.jsonl')): 
    for l in open(f):
        if l.strip(): s=json.loads(l); s['z']=os.path.basename(f)[:-6]; tutte.append(s)
SL=lambda s:re.sub(r'[^a-z0-9]+','-',re.sub(r'[ùúû]','u',s.lower().replace("'",'-').replace('à','a').replace('è','e').replace('é','e').replace('ì','i').replace('ò','o'))).strip('-')
buone=[]
for s in tutte:
    p=A.par(s['nome']); d=next((o for o in buone if A.km(o['q'],s['q'])<(6 if A.sl(o['nome'])==A.sl(s['nome']) else 1.2) and (A.sl(o['nome'])==A.sl(s['nome']) or p and p==A.par(o['nome']) and s['cat']==o['cat'])),None)
    if d: print('doppione fra zone:',s['nome'],s['com'],'=',d['nome'],d['com']); continue
    buone.append(s)
P=json.load(open(B+'sorgenti/data/coord-luoghi.json')); en={}; coda=[]; per=collections.OrderedDict(); LET={'o':'o','w':'w','n':'n','m':'m','l':'l'}
for s in buone: per.setdefault(s['istat'],[]).append(s)
nuovi=[]
for i,L in per.items():
    a=K.IST[i]; nome=a['nome']; pv={'OT':'ss','OG':'nu','CI':'su','VS':'su'}.get(a['prov'],'su' if nome in('Muravera','Villaputzu','Castiadas') else a['prov'].lower())
    chi=i if i in CG else next((k for k in CG if I.slugify(CG[k][0])==I.slugify(nome) and CG[k][2].endswith('-'+pv)),None) or next((k for k in CG if I.slugify(CG[k][0])==I.slugify(nome) and sum(I.slugify(x[0])==I.slugify(nome) for x in CG.values())==1),None)
    if i=='037006':
        fb=B+'sorgenti/data/bologna-aggiunte.py'; t=open(fb,encoding='utf-8').read(); k=t.index('\n]\n',t.index('NUOVI = [')); add=''
        for s in L:
            pid=SL(s['nome'])[:40].strip('-'); s['pid']=pid; m,c=s['cat'].split('/')
            if f'L("{pid}"' in t: continue
            fr=s['prezzo']=='free'
            add+=f'    # 29/12/2026 (Stefano 28/12 18:21: castelli, palazzi, attrazioni)\n    L({json.dumps(pid)}, {json.dumps(s["nome"],ensure_ascii=False)}, {m!r}, {c!r}, {tuple(s["q"])!r},\n      {json.dumps(s["desc"],ensure_ascii=False)},\n      {json.dumps(s["perche"],ensure_ascii=False)}, {json.dumps(s["ind"],ensure_ascii=False)}, {("Gratuito" if fr else s["prezzo"])!r}, {fr}, {s["fonti"][0]["u"]!r},\n      {json.dumps([[y["t"],y["u"],"uff"] for y in s["fonti"]],ensure_ascii=False)}, indoor=False, view={"v" in (s.get("flag") or "")}, status={("warn" if s.get("note") else "ok")!r}, statusNote={json.dumps(s.get("note") or "",ensure_ascii=False)}, hours="Spazio aperto: verifica eventuali limitazioni"),\n'
            for c in('desc','perche','note'):
                if s.get(c): en[s[c]]=s['en'][c]
        t=t[:k].rstrip().rstrip(',')+',\n'+add.rstrip()+t[k:]; open(fb,'w',encoding='utf-8').write(t); import subprocess; print(subprocess.run([sys.executable,fb],capture_output=True,text=True)); continue
    base=CG[chi][2] if chi else I.slugify(nome)+'-'+pv; b2=SL(nome)+'-'+pv.lower(); base=b2 if b2!=base and any(k.startswith(b2+'--') for k in P) else base; righe=[]   # 1/1/2027: «Rhêmes» diventa «rh-mes», come in build.py
    for s in L:
        ex=' ; '.join(f"src={y['t']}^{y['u']}^uff" for y in s['fonti'])
        if s.get('note'): ex+=f" ; note={s['note']} ; rev=2027-05"
        pid=base+'--'+SL(s['nome'])[:40]
        if pid in P and '--rifai' not in sys.argv: print('già in guida',pid); buone=[b for b in buone if b is not s]; continue
        righe.append('- '+' | '.join([s['nome'],s['cat'],s['dur'],s.get('flag') or '',s['prezzo'],s['desc'],s['perche'],s['ind'],ex+' ; ver=2026-12-31'])+'\n')
        pid=base+'--'+SL(s['nome'])[:40]; P[pid]=[round(s['q'][0],5),round(s['q'][1],5),LET.get(s['p'],'o')]; s['pid']=pid
        for c in('desc','perche','note','lede'):
            if s.get(c): en[s[c]]=s['en'][c]
    if chi:
        for fn in glob.glob(B+'sorgenti/data/spec-*.txt'):
            t=open(fn,encoding='utf-8').read().splitlines(True); j=next((n for n,l in enumerate(t) if l.startswith('@ ') and I.slugify(l[2:].split('|')[0])==I.slugify(CG[chi][0]) and l.split('|')[2].strip().lower()==base[-2:]),None)
            if j is None: continue
            e=j+1; u=j
            while e<len(t) and not t[e].startswith('@ '):
                if t[e].startswith('- '): u=e
                e+=1
            assert u>j,base
            if not t[u].endswith('\n'): t[u]+='\n'
            t[u+1:u+1]=righe; open(fn,'w',encoding='utf-8').write(''.join(t)); break
        else: sys.exit('comune non trovato '+base)
    else:
        nuovi.append(nome); led=next((s['lede'] for s in L if s.get('lede')),None) or sys.exit('senza presentazione '+nome); y=next(s for s in L if s.get('lede'))['fonti'][0]
        pr=' '.join(x for x in('borghi','arancione','unesco') if x in(a.get('premi') or [])); fn=B+f'sorgenti/data/spec-{pv}.txt'; assert os.path.exists(fn),fn; t=open(fn,encoding='utf-8').read().rstrip('\n')
        open(fn,'w',encoding='utf-8').write(t+f"\n\n@ {nome} | {i} | {pv.upper()} | {y['u']} | {pr}\nlede: {led}\nsrc: {y['t']}^{y['u']}\n{''.join(righe)}copertura: parziale\n")
json.dump(P,open(B+'sorgenti/data/coord-luoghi.json','w'),ensure_ascii=False,separators=(',',':')); json.dump(en,open('/home/claude/lavoro/testi/en.json','w'),ensure_ascii=False); json.dump(buone,open('/home/claude/lavoro/acque/buone.json','w'),ensure_ascii=False)
print(len(tutte),'lette',len(buone),'messe, comuni nuovi',len(nuovi),collections.Counter(s['cat'] for s in buone))
