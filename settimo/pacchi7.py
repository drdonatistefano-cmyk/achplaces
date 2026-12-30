"""Candidati severi e pacchetti: pacchi7.py BLOCCO(a|b) PREFISSO QUANTI"""
import json,collections,re,sys,math,os
from urllib.parse import urlparse,unquote
sys.path[:0]=['/home/claude/lavoro'];os.chdir('/home/claude/lavoro');import acque1 as A
Q='settimo/';bl,pre,per=sys.argv[1],sys.argv[2],int(sys.argv[3]);N=json.load(open(Q+'noti.json'));T=json.load(open(Q+'trovati.json'));fatti=set(json.load(open(Q+'fatti.json'))) if os.path.exists(Q+'fatti.json') else set()
NOH=re.compile(r'giornale|suedtirol-it|castellitoscani|(^|\.)turismo\.it$|icastelli\.net|wordpress|blogspot|hotel|b-?and-?b|booking|quotidiano|gazzetta',re.I)
CH={'santuario','monastero','abbazia','basilica','cattedrale','eremo','sacro monte'}
VIA={'monumento','cimitero monumentale','sacrario','ghiacciaia','piazza','fontana','vulcano','teatro','archeologia industriale','area protetta'}
CAT={'castello':'storia/Castelli e fortezze','rocca':'storia/Castelli e fortezze','fortezza':'storia/Castelli e fortezze','palazzo':'storia/Palazzi e ville','villa':'storia/Palazzi e ville','torre':'storia/Torri','mura':'storia/Castelli e fortezze','porta di citta':'storia/Castelli e fortezze','museo':'musei/Tematici','sito archeologico':'storia/Archeologia','necropoli':'storia/Archeologia','nuraghe':'storia/Archeologia','rovine':'storia/Archeologia','acquedotto':'storia/Archeologia','ponte in pietra':'storia/Monumenti e memoriali','teatro':'storia/Teatri storici','lago':'natura/Laghi e fiumi','cascata':'natura/Laghi e fiumi','sorgente':'natura/Laghi e fiumi','forra':"natura/Paesaggi e zone d'interesse",'gola':"natura/Paesaggi e zone d'interesse",'grotta':'natura/Grotte e geositi','spiaggia':'natura/Mare e spiagge','baia':'natura/Mare e spiagge','riserva':'natura/Parchi e riserve naturali','area protetta':'natura/Parchi e riserve naturali','parco':'natura/Parchi e riserve naturali','giardino':'natura/Giardini botanici'}
P={f['properties']['com_istat_code']:f['properties'] for f in json.load(open('comuni.geojson'))['features']};O=[];C=collections.Counter()
GQ=collections.defaultdict(list)
for q in json.load(open('/home/claude/pub/sorgenti/data/coord-luoghi.json')).values():
    for i in(-1,0,1):
        for j in(-1,0,1): GQ[(round(q[0]+i*.01,2),round(q[1]+j*.01,2))].append(q)
for k,v in T.items():
    if k in fatti: continue
    x=N[k];ch=x['t'][0] in CH and not x['vil'];cn=A.sl(x['com'].split('/')[0]);cj=cn.replace(' ','');fr=A.sl(re.sub(r'\(.*?\)','',x['n']))
    if not x['vil'] and any(abs(q[0]-x['q'][0])<.0003 and abs(q[1]-x['q'][1])<.0004 for q in GQ.get((round(x['q'][0],2),round(x['q'][1],2)),[])): C['stesso punto di un luogo della guida']+=1;continue
    if x['t'][0] in VIA and not x['vil'] and x['sl']<4: C['tipo minore']+=1;continue
    if fr==cn or fr in('chiesa','castello','torre','palazzo','museo','villa'): C['nome generico']+=1;continue
    if (bl=='a')==ch: continue
    f=[]
    for u,(s,t,b) in v.items():
        h=urlparse(u).netloc.lower();ti=A.sl(re.split(r'\s[|–—-]\s',t)[0]);tt=' '+ti+' ';bb=' '+A.sl(b[:900])+' '
        if NOH.search(h): continue
        if re.search(r'(^|\.)(comune|comuni)\.',h) and cj not in re.sub(r'[^a-z]','',h): continue
        nt=' '+fr+' ' in tt or fr in ti
        qui=' '+cn+' ' in tt+bb+' '+A.sl(unquote(urlparse(u).path))+' ' or cj in re.sub(r'[^a-z]','',h)
        if x['vil'] or ch:
            if not nt or not qui: continue
        elif not qui and not nt: continue
        f.append((s+(3 if nt else 0),u,t,b))
    if not f: C['nessuna pagina sicura']+=1;continue
    f.sort(reverse=True)
    if f[0][0]<(18 if ch else 14): C['testo povero']+=1;continue
    p=P.get(x['istat'],{});O.append((f[0][0]+min(x['sl'],6)+(2 if x['wp'] else 0),{'k':k,'n':x['n'],'ent':x['n'],'com':x['com'],'istat':x['istat'],'pv':x['pv'],'cat':'storia/Borghi' if x['vil'] else 'sacro/Chiese e pievi' if ch else CAT.get(x['t'][0],'locale/Angoli nascosti'),'q':[round(x['q'][0],5),round(x['q'][1],5)],'p':'o','fonti':[{'u':a[1],'titolo':a[2],'x':a[3][:2600 if i==0 else 1100]} for i,a in enumerate(f[:3])]}))
print(C,len(O),collections.Counter(o[1]['cat'] for o in O).most_common())
O.sort(key=lambda o:-o[0]);mx=int(sys.argv[4]) if len(sys.argv)>4 else 9999;O=[o[1] for o in O[:mx]]
REG='TO AO BI VC NO VB CN AT AL|IM SV GE SP|MI MB VA CO LC SO|BG BS CR MN PV LO|TN BZ BL VI VR|TV PD VE RO UD PN GO TS|PC PR RE MO BO FE RA FC RN|PU AN MC FM AP TR PG|FI PO PT LU MS PI LI AR SI GR|VT RI RM LT FR|AQ TE PE CH IS CB|CE BN NA AV SA|FG BT BA BR TA LE PZ MT|CS CZ KR VV RC|ME CT SR RG EN CL AG PA TP|SS OT NU OR CI MD CA SU OG VS';R={p:i for i,r in enumerate(REG.split('|')) for p in r.split()}
O.sort(key=lambda o:(R.get(o['pv'],99),o['pv'],o['com'],o['n']));n=math.ceil(len(O)/per);D='acque/pacchi/'
for z in range(n):
    p=O[z*per:(z+1)*per];m=f'{pre}{z:02d}';json.dump(p,open(D+m+'-candidati.json','w'),ensure_ascii=False,indent=0);G=set()
    for u in p:
        for d,g in A.vicini(u['q'],4):
            if d<.8 or A.par(g[1])&A.par(u['n']): G.add(f"{g[1]} ({d:.1f} km da {u['n']})")
    open(D+m+'-guida.txt','w').write('\n'.join(sorted(G)));json.dump([],open(D+m+'-noti.json','w'));print(m,len(p),p[0]['pv'],p[-1]['pv'])
from urllib.parse import unquote as uq
json.dump([{'p':o['k'],'n':N[o['k']]['n'],'com':o['com'],'xy':o['q'],'r':600 if N[o['k']]['vil'] else 250,'file':uq(N[o['k']]['img'].rsplit('/',1)[-1]) if N[o['k']]['img'] else '','cat':N[o['k']]['cat']} for o in O],open(Q+f'coda-{pre}.json','w'),ensure_ascii=False);json.dump(sorted(fatti|{o['k'] for o in O}),open(Q+f'fatti-{pre}.json','w'))
