import json,re,time,html,requests,os
exec(open('sorgenti/foto/r68/cat.py').read().split("SALTA=")[0])
L={
"castel-guelfo":["Castel Guelfo Corso centrale.jpg"],
"grizzana":["Grizzana Morandi - centro di documentazione Giorgio Morandi - 2026-09-11 16-12-18 001.jpg","Grizzana Morandi - centro di documentazione Giorgio Morandi - 2026-09-11 16-12-46 001.jpg","Grizzana Morandi - centro di documentazione Giorgio Morandi - 2026-09-11 16-13-51 001.jpg","Grizzana Morandi - centro di documentazione Giorgio Morandi - 2026-09-11 16-14-09 001.jpg"],
"castiglione-dei":["Torre dell'Orologio-Veduta globale.jpg","Palazzo comunale-veduta globale.jpg","Piazza Marconi-lato torre dell'orologio.jpg"],
"venezia":["Torre dell'Orologio, piazza San Marco. Venezia.jpg","Torre dell'orologio (Venezia).jpg","Venezia Piazza San Marco e Torre dell Orologio.jpg","Venezia - Torre dell'orologio.jpg"],
"gandino":["Gandino Palazzo del Salone 01.JPG","Gandino Porta di piazza.JPG","Gandino Via Dante.jpg","Gandino1.jpg","Gandino6.JPG"],
"montefusco":["Carcere borbonico Montefusco.jpg"],"zungoli":["Zungoli AV castello.jpg","Zungoli AV castello1.jpg"],
"introdacqua":["Psrestauro.jpg"],
"lavello":["Lavello - PZ.jpg"],
"riccia":["Castello di Riccia.jpg","Dettaglio torre.jpg"],
"andreis":["Andreis 01.jpg","Andreis 05.jpg"],
"sant-ambrogio":["SantAmbrogio TO mura medievali.JPG","Un passaggio nelle mura - panoramio.jpg","Sant'Ambrogio di Torino - Borgo Superiore e Sacra di San Michele.JPG"],
"altomonte":["Altomonte Torre.jpg","Castello - panoramio (1).jpg","Vista Castello.JPG"],
"castiglione-fall":["Castiglione Falletto - Comune di Castiglione Falletto - 2023-09-01 13-01-34 001.JPG","Castiglione Falletto - Comune di Castiglione Falletto - 2023-09-01 13-01-34 003.JPG","Castiglione Falletto 0552.jpg","Castiglione falletto castello.JPG","Castiglione Falletto.jpg"],
"capranica":["Capranica Prenestina - Museo naturalistico dei Monti Prenestini - 2024-10-13 23-34-20 001.jpg","Capranica Prenestina - Museo naturalistico dei Monti Prenestini - 2024-10-13 23-36-19 001.jpg","Capranica Prenestina - Museo naturalistico dei Monti Prenestini - 2024-10-13 23-38-21 001.jpg"],
"nettuno":["Palazzo Pamphilj-Aldobrandini Nettuno.jpg"],
"valmontone":["Palazzo Doria.JPG","Valmontone by night.JPG"],
"gressoney":["Ecomuseo Walser Gressoney La Trinité.jpg","Casa Walser.jpg","Walser Museum Gressoney-La-Trinité abc1.JPG"],
"alagna":["Casa walser.jpg","06-Walserhaus, Alagna Valsesia.jpg","Alagna Valsesia (VC) Pedemonte - Kantmud 1.jpg","Alagna Valsesia (VC) Pedemonte - Kantmud 2.jpg"],
"locorotondo":["Church of Madonna della Greca in Locorotondo.jpg","Locorotondo - Madonna della Greca - 1.jpg"],
"alcara":["Alcara li Fusi - Chiesa di Maria Santissima Assunta - 2023-09-27 18-00-08 001.jpg"],
"tusa":["Tusa - belvedere - panoramio.jpg"],
"velo":["Velo Veronese, chiesa della Trasfigurazione 01.jpg","Velo Veronese, chiesa della Trasfigurazione 03.jpg","Velo Veronese, chiesa della Trasfigurazione 05.jpg"],
"lerici":["Castello di Lerici Liguria.jpg","Lerici - Castello di Lerici - 2024-09-10 15-21-43 001.jpg","Castello di Lerici 10.jpg","Lerici, porto e castello.jpg"],
"massazza":["Chiesa Massazza SM Assunta.jpg"],
"bisceglie":["Facciata castello bisceglie.jpg","Castello Bisceglie 02.JPG","Bisceglie - Castello di Bisceglie - 2023-09-29 16-50-45 002.JPG","Torre maestra bisceglie.jpg"],
"catanzaro":["Catanzaro - Torre San Giovanni.jpg"],
"canepina":["Canepina - Palazzo comunale - 2025-09-01 14-01-12 001.JPG","Palazzo comunale di Canepina (VT).jpg"],
"pitigliano":["Pitigliano, via cava etrusca (il cavone) 01.jpg","Pitigliano, via cava etrusca (il cavone) 05.jpg","Pitigliano-Sorano Via cava di S.Giuseppe - panoramio.jpg","Una via cava.JPG"],
"cetraro":["Cetraro - Comune di Cetraro - 2023-09-22 20-44-16 001.jpg","Cetraro - Comune di Cetraro - 2023-09-23 09-46-41 001.jpg"],
"muro-lucano":["Muro Lucano 05.jpg"],"sedico":["Lastra ex-parrocchiale di Libàno.jpeg"],
"picinisco":["Collegiata di S.Lorenzo.jpg","Torre-Campanaria,-Picinisco.jpg"],
"trani":["Castello lato orientale.jpg"],
"vestenanova":["Monte Purga.jpg"],"alberona":["Antiquarium-comunale-(2).jpg"],"tusa2":["Chiesa Madre Santa Maria Assunta.jpg"],"lavello2":["Villa Romana. Interno.jpg"]}
T={}
for a,b in {"trani":"Castle of Trani|Castello Svevo di Trani|Castello svevo (Trani)|Trani Castle|Castle (Trani)|Trani","cervo":"Cervo (Imperia)|Cervo, Liguria|Cervo|Castello dei Clavesana|Castello dei Clavesana (Cervo)","treia":"Treia (MC)|Treia (Macerata)|Buildings in Treia|Churches in Treia|San Filippo (Treia)","ceto":"Ceto (BS)|Ceto, Lombardy|Nadro|Riserva naturale Incisioni rupestri di Ceto, Cimbergo e Paspardo|Ceto","vestenanova":"Bolca|Purga di Bolca|Monte Purga","venezia":"Torre dell'Orologio (Venezia)|Torre dell'orologio (Venezia)","montorio":"Montorio al Vomano|Churches in Montorio al Vomano|Religious buildings in Montorio al Vomano","treia2":"San Filippo Neri (Treia)|Chiesa di San Filippo (Treia)","irsina":"Churches in Irsina|Buildings in Irsina","gavoi":"Churches in Gavoi|Santuario di Nostra Signora d'Itria (Gavoi)","pavullo":"Palazzo Ducale (Pavullo nel Frignano)|Parco Ducale (Pavullo nel Frignano)|Buildings in Pavullo nel Frignano","aversa":"Churches in Aversa|Sant'Antonio al Seggio (Aversa)","picinisco":"Churches in Picinisco","castelgandolfo":"Villa Torlonia (Castel Gandolfo)","muro":"Churches in Muro Lucano|Buildings in Muro Lucano"}.items():
    for n in b.split('|'):
        f,s=membri('Category:'+n)
        if f or s: T[a+'|'+n]={'f':f[:250],'s':s[:80]};print(a,n,len(f),s[:30],flush=True)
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
for k,t in tt:
    if t not in I: continue
    I[t].setdefault('k',k);I[t]['f']=re.sub(r'[^A-Za-z0-9]+','_',t)[:80]+'.jpg'
    for a in range(6):
        r=S.get(I[t]['th'],timeout=60)
        if r.status_code==200: open('sorgenti/foto/r68/img/'+I[t]['f'],'wb').write(r.content);break
        time.sleep(6*(a+1))
    else: print('NO img',t,r.status_code)
    time.sleep(.5)
json.dump(I,open('sorgenti/foto/r68/info.json','w'),ensure_ascii=False,indent=1);print(len(I),len(tt))
