import json,re,time,html,requests,os
UA={'User-Agent':"AchsPlacesGuide/0.5 (https://achplaces.com; redazione@achplaces.com) python-requests"}
S=requests.Session();S.headers.update(UA)
D=json.load(open('sorgenti/viaggio/foto-da-rifare.json'))['foto']
N={"montorio-al-vomano-te":"Montorio al Vomano","castel-guelfo-di-bologna-bo":"Castel Guelfo di Bologna","grizzana-morandi-bo":"Grizzana Morandi","castiglione-dei-pepoli-bo":"Castiglione dei Pepoli","venezia-ve":"Torre dell'Orologio (Venice)","gandino-bg":"Gandino","montefusco-av":"Montefusco","zungoli-av":"Zungoli","bidoni-or":"Bidonì","introdacqua-aq":"Introdacqua","lavello-pz":"Lavello","muro-lucano-pz":"Muro Lucano","aversa-ce":"Aversa","riccia-cb":"Riccia (Italy)","alberona-fg":"Alberona","carassai-ap":"Carassai","pino-d-asti-at":"Pino d'Asti","andreis-pn":"Andreis","treia-mc":"Treia","sant-ambrogio-di-torino-to":"Sant'Ambrogio di Torino","cetraro-cs":"Cetraro","altomonte-cs":"Altomonte","castiglione-falletto-cn":"Castiglione Falletto","capranica-prenestina-rm":"Capranica Prenestina","castel-gandolfo-rm":"Castel Gandolfo","nettuno-rm":"Nettuno","valmontone-rm":"Valmontone","gressoney-la-trinite-ao":"Gressoney-La-Trinité","alagna-valsesia-vc":"Alagna Valsesia","h-ne-ao":"Hône","pavullo-nel-frignano-mo":"Pavullo nel Frignano","cervo-im":"Cervo (Italy)","locorotondo-ba":"Locorotondo","irsina-mt":"Irsina","tusa-me":"Tusa","alcara-li-fusi-me":"Alcara Li Fusi","sedico-bl":"Sedico","picinisco-fr":"Picinisco","gavoi-nu":"Gavoi","ceto-bs":"Ceto (Italy)","adro-bs":"Adro","velo-veronese-vr":"Velo Veronese","vestenanova-vr":"Vestenanova","lerici-sp":"Lerici","massazza-bi":"Massazza","castel-del-piano-gr":"Castel del Piano","canepina-vt":"Canepina","trani-bt":"Castello Svevo (Trani)","bisceglie-bt":"Bisceglie","ruffano-le":"Ruffano","carpignano-salentino-le":"Carpignano Salentino","simeri-crichi-cz":"Simeri Crichi","catanzaro-cz":"Catanzaro","romagnese-pv":"Romagnese","pitigliano-gr":"Pitigliano"}
def get(p):
    for k in range(6):
        try:
            r=S.get('https://commons.wikimedia.org/w/api.php',params=dict(p,format='json'),timeout=40)
            if r.status_code==200 and 'error' not in r.json(): return r.json()
            m=r.status_code
        except Exception as e: m=e
        time.sleep(5*(k+1))
    print('NO',p,m,flush=True);return {}
def membri(c):
    f,s,co=[],[],{}
    for _ in range(4):
        j=get({'action':'query','list':'categorymembers','cmtitle':c,'cmlimit':500,'cmtype':'file|subcat',**co})
        for m in j.get('query',{}).get('categorymembers',[]): (s if m['ns']==14 else f).append(m['title'])
        co=j.get('continue') or {}
        time.sleep(.5)
        if not co: break
    return f,s
SALTA=re.compile(r'Maps|People|Coats|Flag|Aerial|Sport|Politic|Born|Death|Logo|History of|Events|Associazione|football|Alumni|Stemm|Transport|Railway|Mayor|Lakes|Fauna|Flora',re.I)
out=json.load(open('sorgenti/foto/r68/cat.json')) if os.path.exists('sorgenti/foto/r68/cat.json') else {}
for k in D:
    c=k.split('--')[0]
    if out.get(k): continue
    F={};coda=[('Category:'+N[c],0)];visti=set();n=0
    while coda and n<40:
        q,l=coda.pop(0)
        if q in visti: continue
        visti.add(q);n+=1;f,s=membri(q)
        for x in f: F.setdefault(x,q)
        if l<3: coda+=[(x,l+1) for x in s if not SALTA.search(x)]
    out[k]=F;json.dump(out,open('sorgenti/foto/r68/cat.json','w'),ensure_ascii=False);print(c,len(F),n,len(coda),flush=True)
