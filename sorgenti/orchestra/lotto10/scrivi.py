"""scrivi.py TESTO PACCO ZONA: dalle righe «i|nome|cat|dur|flag|prezzo|desc|perche|ind|en desc|en perche[|note|en note]» alle schede jsonl."""
import json,sys,re
T,P,Z=sys.argv[1:4];L=json.load(open(f'/home/claude/lavoro/acque/pacchi/{P}-candidati.json'))
S={'venetoaroundme.regione.veneto.it':'Regione Veneto, Veneto Around Me','www.sardegnacultura.it':'Regione Sardegna, SardegnaCultura','www.bruneck.com':'Turismo Brunico Plan de Corones','www.visitrovereto.it':'Visit Rovereto','www.distrettolaghi.it':'Distretto Turistico dei Laghi','www.visittuscany.com':'Visit Tuscany','www.visitlodi.it':'Visit Lodi','www.discover-trieste.it':'Discover Trieste','www.visitmodena.it':'Visit Modena','www.bolognawelcome.com':'Bologna Welcome','www.destinationflorence.com':'Destination Florence','visitpiacenza.it':'Visit Piacenza','appenninobolognese.cittametropolitana.bo.it':'Appennino Bolognese','www.visitpiemonte.com':'Visit Piemonte','www.visitpavia.com':'Visit Pavia','www.ferraraterraeacqua.it':'Ferrara Terra e Acqua','www.campigliodolomiti.it':'Madonna di Campiglio Dolomiti','www.italia.it':'Italia.it','cagliariturismo.comune.cagliari.it':'Cagliari Turismo','turismotorino.org':'Turismo Torino','sistemairpinia.provincia.avellino.it':'Sistema Irpinia'}
A=dict(json.load(open('siti.json'))) if __import__('os').path.exists('siti.json') else {}; S.update(A)
O=open(f'/home/claude/lavoro/acque/schede/{Z}.jsonl','w');LE=json.load(open('lede.json')) if __import__('os').path.exists('lede.json') else {};n=0
for l in open(T):
    v=l.rstrip('\n').split('|')
    if len(v)<11: print('RIGA CORTA',l[:60]);continue
    x=L[int(v[0])];u=x['fonti'][0]['u'];h=u.split('/')[2];t=S.get(h) or f"Comune di {x['com'].split('/')[0]}"
    s={'k':f'{P}-{v[0]}','nome':v[1],'com':x['com'].split('/')[0],'istat':x['istat'],'pv':x['pv'],'cat':v[2],'dur':v[3],'flag':v[4],'prezzo':v[5],'desc':v[6],'perche':v[7],'ind':v[8],'q':x['q'],'p':x['p'],'fonti':[{'t':f"{t}, {v[1].replace(',','')}",'u':u}],'wd':'','note':v[11] if len(v)>12 else '','lede':'','en':{'desc':v[9],'perche':v[10],'note':v[12] if len(v)>12 else '','lede':''}}
    if x['com'] in LE: s['lede'],s['en']['lede']=LE.pop(x['com'])
    O.write(json.dumps(s,ensure_ascii=False)+'\n');n+=1
print(n)
