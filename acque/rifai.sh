set -e
cd /home/claude/pub; git checkout -q .; git clean -fdq
python3 - <<'P'
import json
P={'Centro Valle Intelvi':(45.9706,9.0789,'13254'),'Castelgerundo':(45.2055,9.7290,'98062'),'Borgo Mantovano':(45.0570,11.1290,'20072'),'Cadrezzate con Osmate':(45.7933,8.6408,'12143'),"Santa Caterina d'Este":(45.1975,11.6230,'28108'),'Sassocorvaro Auditore':(43.7806,12.4961,'41071'),'Misiliscemi':(37.9649,12.5165,'81025'),'Alta Val Tidone':(44.9047,9.3280,'33049'),'Rio':(42.8125,10.4040,'49021'),'Borgocarbonara':(45.0350,11.2230,'20073'),'Valbrenta':(45.8460,11.6640,'24125'),'Barbarano Mossano':(45.4090,11.5410,'24124'),'Novella':(46.3920,11.0600,'22253'),"Borgo d'Anaunia":(46.4390,11.1380,'22252'),'Montagna sulla strada del vino':(46.3310,11.3020,'21053'),'Popoli Terme':(42.1710,13.8330,'68033'),'Valchiusa':(45.4920,7.7780,'1318'),'Val di Chy':(45.4600,7.7770,'1317'),"Sorbolo Mezzani":(44.846,10.449,'34051'),"Tripi - Abakainon":(38.047,15.097,'83100'),"Lusiana Conco":(45.785,11.577,'24127'),"Pieve del Grappa":(45.829,11.858,'26096'),"Valdilana":(45.659,8.145,'96088'),"Alto Sermenza":(45.856,8.05,'2170'),"Negrar di Valpolicella":(45.5036,10.9464,'23052'),"Roveré Veronese":(45.58432,11.07808,'23067'),"Gattico-Veruno":(45.70738,8.51843,'3166'),"Cirié":(45.23372,7.60454,'1086'),"Barberino Tavarnelle":(43.54004,11.18934,'48054'),"Murisengo Monferrato":(45.08565,8.14084,'6113'),"Montemagno Monferrato":(44.98418,8.32494,'5077'),"Borgo Veneto":(45.21731,11.5164,'28107'),"Puegnago del Garda":(45.56884,10.51096,'17158'),"Spino d’Adda":(45.40044,9.49152,'19102'),"Torre de’ Picenardi":(45.14329,10.30854,'19107'),"Borgo Valbelluna":(46.02976,12.01074,'25074'),"Valvarrone":(46.07628,9.36859,'97093'),"Corigliano-Rossano":(39.59662,16.51707,'78157'),"Reggio Emilia":(44.70206,10.63578,'35033'),"Montescudo-Monte Colombo":(43.93393,12.55632,'99029'),"Colceresa":(45.74497,11.61432,'24126')}
f='sorgenti/data/geo/italy_geo.json'; t=open(f,encoding='utf-8').read(); pre={x.get('comune') for x in json.loads(t)}
add=''.join(',\n\t{\n\t\t"istat": "%s",\n\t\t"comune": %s,\n\t\t"lng": "%s",\n\t\t"lat": "%s"\n\t}'%(i,json.dumps(n,ensure_ascii=False),b,a) for n,(a,b,i) in P.items() if n not in pre)
k=t.rstrip().rindex(']'); u=t[:k].rstrip()+add+'\n]'+t[k+1:]; json.loads(u); open(f,'w',encoding='utf-8').write(u)
P
cd /home/claude/lavoro/acque; python3 monta.py; python3 integra4.py
cd /home/claude/pub; bash /home/claude/lavoro/ricostruisci-pub.sh 2>&1 | tail -4; python3 /home/claude/lavoro/en.py | cut -c1-600
R=/home/claude/lavoro/acque/integra; python3 - <<'P'
import json; R='/home/claude/lavoro/acque/integra/'; B={s['pid'] for s in json.load(open('/home/claude/lavoro/acque/buone.json'))}; m=json.load(open(R+'meta-0.json')); json.dump({k:v for k,v in m.items() if k in B},open(R+'meta-0.json','w'),ensure_ascii=False)
P
INTEGRA_R=$R/ INTEGRA_CODA=$R/coda.json python3 sorgenti/foto/integra13.py 2>&1 | tail -3
[ -f /home/claude/lavoro/acque/aeree/info.json ] && python3 sorgenti/foto/integra_aeree.py /home/claude/lavoro/acque/aeree --scarta /home/claude/lavoro/acque/aeree/scarta.json
bash /home/claude/lavoro/ricostruisci-pub.sh 2>&1 | tail -12
