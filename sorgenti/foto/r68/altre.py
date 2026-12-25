import json,re,time,html,requests,os
exec(open('sorgenti/foto/r68/cat.py').read().split("SALTA=")[0])
L={}
T={}
for a,b in {"aversa": "Sant'Antonio al Seggio (Aversa)", "irsina": "Purgatorio (Irsina)", "alagna": "Walser Museum (Alagna Valsesia)|Walsermuseum (Alagna Valsesia)|Pedemonte (Alagna Valsesia)|Ecomuseo della Valsesia|Museo Walser (Alagna Valsesia)", "cervo": "Cervo (IM)|Cervo, Liguria, Italy|Cervo (Liguria)|Cervo, Italy|Castles in the province of Imperia|Castles in Province of Imperia|Buildings in Cervo (Italy)|Castello Clavesana (Cervo)", "romagnese": "Castles in the province of Pavia|Castles in Province of Pavia|Castello di Romagnese|Castello Dal Verme (Romagnese)", "simeri": "Castles in the province of Catanzaro|Castles in Province of Catanzaro|Simeri", "treia": "Treia (Italy)|Treia, Italy|Treia (Marche)|Churches in the province of Macerata|Churches in Treia (Italy)", "vestenanova": "Bolca (Vestenanova)|Bolca, Italy|Bolca (Italy)", "ceto": "Museums in the province of Brescia", "pavullo": "Churches in Pavullo nel Frignano|Museums in the province of Modena", "montorio": "Chiesa degli Zoccolanti|Architecture in Montorio al Vomano", "carpignano": "Buildings in Carpignano Salentino|Olive presses in Apulia|Frantoi ipogei", "ruffano": "Cripta del Crocefisso (Ruffano)|Crypts in the province of Lecce|Buildings in Ruffano", "gavoi": "Buildings in Gavoi", "introdacqua": "Churches in Introdacqua", "sedico": "Churches in Sedico", "adro": "Churches in Adro", "picinisco": "Castello di Picinisco", "torlonia": "Villa Torlonia (Castel Gandolfo)|Villas in Castel Gandolfo|Buildings in Castel Gandolfo", "hone": "Churches in H\u00f4ne|H\u00f4ne church|Saint-Georges (H\u00f4ne)", "montefusco": "Prisons in the province of Avellino|Castles in the province of Avellino", "canepina": "Museums in Canepina|Palazzo comunale (Canepina)"}.items():
    for n in b.split('|'):
        f,s=membri('Category:'+n)
        if f or s: T[a+'|'+n]={'f':f,'s':s[:80]};print('CAT',a,n,len(f),[x[5:] for x in f][:60] if len(f)<130 else '',s[:60],flush=True)
json.dump(T,open('sorgenti/foto/r68/altre.json','w'),ensure_ascii=False)
pul=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',s or ''))).strip()[:300]
os.makedirs('sorgenti/foto/r68/img',exist_ok=True);I={}
tt=[(k,t) for k,l in L.items() for t in l]
for a in range(0,len(tt),20):
    j=get({'action':'query','titles':'|'.join('File:'+t for k,t in tt[a:a+20]),'prop':'imageinfo|categories','cllimit':500,'iiprop':'url|extmetadata|size','iiurlwidth':960})
    for p in j.get('query',{}).get('pages',{}).values():
        if 'imageinfo' not in p: print('MANCA',p.get('title'));continue
        i=p['imageinfo'][0];m=i.get('extmetadata',{})
        x=I.setdefault(p['title'][5:],{});x.update(th=i.get('thumburl') or i['url'],w=i['width'],h=i['height'],lic=pul(m.get('LicenseShortName',{}).get('value')),aut=pul(m.get('Artist',{}).get('value')),d=pul(m.get('ImageDescription',{}).get('value')),pag=i['descriptionurl'],cat=[c['title'][9:] for c in p.get('categories',[]) if not re.search('CC-|Self|License|Upload|panoramio|Wiki Loves|Files|metadata|images? with|Media',c['title'])],gps=[pul(str(m.get(z,{}).get('value',''))) for z in('GPSLatitude','GPSLongitude')])

W={}
def wiki(p):
    for k in range(5):
        r=S.get('https://it.wikipedia.org/w/api.php',params=dict(p,format='json'),timeout=40)
        if r.status_code==200: return r.json()
        time.sleep(5*(k+1))
    return {}
for n in ["Montorio al Vomano","Bidonì","Introdacqua","Lavello (Italia)","Lavello","Muro Lucano","Alberona","Carassai","Pino d'Asti","Andreis (Italia)","Andreis","Treia","Cetraro","Capranica Prenestina","Castel Gandolfo","Alagna Valsesia","Hône","Pavullo nel Frignano","Cervo (Italia)","Tusa (Italia)","Tusa","Sedico","Picinisco","Gavoi","Ceto (Italia)","Adro","Vestenanova","Bolca","Castel del Piano (Italia)","Castel del Piano","Montenero d'Orcia","Canepina","Ruffano","Carpignano Salentino","Simeri Crichi","Romagnese","Montefusco","Palazzo Ducale (Pavullo nel Frignano)","Castello dei Clavesana","Castello di Simeri","Villa Torlonia (Castel Gandolfo)","Purga di Bolca","Castello Dal Verme (Romagnese)","Castello di Romagnese"]:
    j=wiki({'action':'query','titles':n,'prop':'images','imlimit':200,'redirects':1})
    for p in j.get('query',{}).get('pages',{}).values():
        W[n]=[x['title'].split(':',1)[1] for x in p.get('images',[]) if re.search('jpe?g|png',x['title'],re.I)]
        print('WIKI',n,W[n],flush=True)
R={}
for q in ["Montorio al Vomano Sant'Antonio","Bidonì San Pietro chiesa","Introdacqua San Giovanni Battista","Casa del Diavolo Lavello","Muro Lucano Sant'Antonio convento","Alberona antiquarium","Carassai antiquarium","Pino d'Asti museo","Andreis museo","Treia San Filippo","Cetraro museo","Alagna Walser museum","Hône chiesa San Giorgio","Pavullo palazzo ducale","Cervo castello Clavesana","Tusa chiesa madre","Sedico chiesa arcipretale","Picinisco Santa Maria","Gavoi Itria","Ceto museo riserva","Adro Santa Maria Assunta","Bolca Purga","Montenero d'Orcia museo vino","Ruffano cripta","Carpignano Salentino frantoio","Simeri castello","Romagnese castello","Castel Gandolfo Villa Torlonia"]:
    try: j=S.get('https://commons.wikimedia.org/w/api.php',params={'action':'query','list':'search','srsearch':q,'srnamespace':6,'srlimit':15,'format':'json'},timeout=40).json()
    except Exception as e: j={}
    R[q]=[x['title'][5:] for x in j.get('query',{}).get('search',[])];print('CERCA',q,R[q] or j.get('error',{}).get('code'),flush=True);time.sleep(3)
