# 25/12/2026: candidate per le 55 foto da rifare (foto-da-rifare.json). Solo su questo ramo.
import json,re,time,html,requests
UA={'User-Agent':"AchsPlacesGuide/0.5 (https://achplaces.com; redazione@achplaces.com) python-requests"}
S=requests.Session();S.headers.update(UA)
Q={"montorio-al-vomano-te":["Montorio al Vomano chiesa Sant'Antonio","Montorio al Vomano"],
"castel-guelfo-di-bologna-bo":["Castel Guelfo di Bologna","Castel Guelfo cassero porta"],
"grizzana-morandi-bo":["Grizzana casa Morandi","Campiaro Grizzana","Grizzana Morandi fienili"],
"castiglione-dei-pepoli-bo":["Castiglione dei Pepoli palazzo","Castiglione dei Pepoli torre orologio"],
"venezia-ve":["Torre dell'Orologio Venezia piazza San Marco","Venice clock tower St Mark"],
"gandino-bg":["Gandino palazzo vicario","Gandino centro storico"],
"montefusco-av":["Montefusco carcere","Montefusco castello"],
"zungoli-av":["Zungoli castello"],"bidoni-or":["Bidonì chiesa San Pietro","Bidonì"],
"introdacqua-aq":["Introdacqua chiesa","Introdacqua San Giovanni"],
"lavello-pz":["Lavello Casa del Diavolo","Lavello villa romana terme","Forentum Lavello"],
"muro-lucano-pz":["Muro Lucano Sant'Antonio convento","Muro Lucano chiesa"],
"aversa-ce":["Aversa chiesa Sant'Antonio","Aversa convento Sant'Antonio al Seggio"],
"riccia-cb":["Riccia castello De Capua","Riccia Molise torre"],
"alberona-fg":["Alberona antiquarium","Alberona"],"carassai-ap":["Carassai antiquarium","Carassai"],
"pino-d-asti-at":["Pino d'Asti"],"andreis-pn":["Andreis museo","Andreis Pordenone"],
"treia-mc":["Treia chiesa San Filippo","Treia San Filippo Neri"],
"sant-ambrogio-di-torino-to":["Sant'Ambrogio di Torino borgo","Sant'Ambrogio di Torino torre castello"],
"cetraro-cs":["Cetraro museo Brettii","Cetraro palazzo del Trono","Cetraro"],
"altomonte-cs":["Altomonte castello"],"castiglione-falletto-cn":["Castiglione Falletto"],
"capranica-prenestina-rm":["Capranica Prenestina palazzo Barberini","Capranica Prenestina"],
"castel-gandolfo-rm":["Castel Gandolfo Villa Torlonia"],
"nettuno-rm":["Nettuno palazzo Doria Pamphilj","Nettuno borgo medievale palazzo"],
"valmontone-rm":["Valmontone palazzo Doria Pamphilj"],
"gressoney-la-trinite-ao":["Gressoney-La-Trinité ecomuseo walser","Gressoney-La-Trinité walser casa"],
"alagna-valsesia-vc":["Alagna Walser museum Pedemonte","Alagna Valsesia museo walser"],
"h-ne-ao":["Hône église Saint-Georges","Hône chiesa San Giorgio"],
"pavullo-nel-frignano-mo":["Pavullo nel Frignano palazzo ducale","Pavullo parco ducale"],
"cervo-im":["Cervo castello Clavesana","Cervo Imperia castello"],
"locorotondo-ba":["Locorotondo Madonna della Greca","Locorotondo chiesa Santa Maria la Greca"],
"irsina-mt":["Irsina chiesa Purgatorio","Irsina chiesa"],
"tusa-me":["Tusa chiesa madre Assunta","Tusa Messina chiesa"],
"alcara-li-fusi-me":["Alcara li Fusi chiesa madre","Alcara li Fusi chiesa"],
"sedico-bl":["Sedico chiesa arcipretale","Sedico chiesa Annunziata"],
"picinisco-fr":["Picinisco chiesa","Picinisco"],
"gavoi-nu":["Gavoi Madonna d'Itria","Gavoi santuario Itria"],
"ceto-bs":["Nadro museo Ceto","Riserva incisioni rupestri Ceto Cimbergo Paspardo museo","Nadro di Ceto"],
"adro-bs":["Adro chiesa Santa Maria Assunta","Adro parrocchiale"],
"velo-veronese-vr":["Velo Veronese monte Purga chiesa","Velo Veronese chiesetta Purga"],
"vestenanova-vr":["Bolca monte Purga","Purga di Bolca"],
"lerici-sp":["Lerici castello San Giorgio","Lerici castle"],
"massazza-bi":["Massazza chiesa","Massazza Biella"],
"castel-del-piano-gr":["Montenero d'Orcia museo vite vino","Montenero d'Orcia"],
"canepina-vt":["Canepina palazzo Farnese","Canepina"],
"trani-bt":["Trani castello svevo"],"bisceglie-bt":["Bisceglie castello","Bisceglie castello svevo torre"],
"ruffano-le":["Ruffano cripta Crocefisso","Ruffano cripta"],
"carpignano-salentino-le":["Carpignano Salentino frantoio ipogeo","Carpignano Salentino frantoio"],
"simeri-crichi-cz":["Simeri castello","Simeri Crichi castello bizantino"],
"catanzaro-cz":["Catanzaro torre normanna","Catanzaro torre castello normanno"],
"romagnese-pv":["Romagnese castello"],
"pitigliano-gr":["Pitigliano via cava","Pitigliano museo archeologico all'aperto Manzi"]}
D=json.load(open('sorgenti/viaggio/foto-da-rifare.json'))['foto'];ids={k.split('--')[0]:k for k in D}
assert set(ids)==set(Q),(set(ids)^set(Q))
def get(p):
    for k in range(9):
        r=S.get('https://commons.wikimedia.org/w/api.php',params=dict(p,format='json'),timeout=40)
        if r.status_code==200 and 'error' not in r.json(): return r.json()
        time.sleep(int(r.headers.get('retry-after',0) or 0)+8*(k+1))
    print('NO',p['gsrsearch'],r.status_code,r.text[:90],flush=True);return {}
pul=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',s or ''))).strip()[:120]
import os
out=json.load(open('sorgenti/foto/r68/cand.json')) if os.path.exists('sorgenti/foto/r68/cand.json') else {}
for c,qq in Q.items():
    if out.get(ids[c]): continue
    v={}
    for q in qq:
        if len(v)>=8: break
        j=get({'action':'query','generator':'search','gsrsearch':q+' filetype:bitmap','gsrnamespace':6,'gsrlimit':12,'prop':'imageinfo','iiprop':'url|extmetadata|size','iiurlwidth':500})
        for p in sorted(j.get('query',{}).get('pages',{}).values(),key=lambda x:x['index']):
            i=p['imageinfo'][0];m=i.get('extmetadata',{});v.setdefault(p['title'],{'t':p['title'],'th':i.get('thumburl'),'w':i['width'],'h':i['height'],'lic':pul(m.get('LicenseShortName',{}).get('value')),'aut':pul(m.get('Artist',{}).get('value')),'d':pul(m.get('ImageDescription',{}).get('value')),'pag':i['descriptionurl'],'cat':pul(m.get('Categories',{}).get('value'))[:120]})
        time.sleep(1.5)
    out[ids[c]]=list(v.values())[:14];print(c,len(v),flush=True);json.dump(out,open('sorgenti/foto/r68/cand.json','w'),ensure_ascii=False,indent=1)
json.dump(out,open('sorgenti/foto/r68/cand.json','w'),ensure_ascii=False,indent=1)

import os
os.makedirs('sorgenti/foto/r68/cand',exist_ok=True)
n=0
for k,l in out.items():
    for i,x in enumerate(l):
        f=f'sorgenti/foto/r68/cand/{k}__{i}.jpg'
        if os.path.exists(f) or not x['th']: continue
        for a in range(5):
            r=S.get(x['th'],timeout=60)
            if r.status_code==200: open(f,'wb').write(r.content);n+=1;break
            time.sleep(5*(a+1))
        time.sleep(.4)
print('immagini',n)
