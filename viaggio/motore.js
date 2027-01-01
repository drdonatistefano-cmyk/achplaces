/* Organizza il viaggio: il calcolo (25/12/2026). Tutto sul telefono di chi legge, nessun dato mandato fuori.
   La pagina sta in viaggio/index.html, i dati in viaggio/d/<PV>.json (sorgenti/viaggio/dati.py), la prova in sorgenti/viaggio/prova_viaggio.js */
(function(fuori){
"use strict";
var RITMO={calmo:{n:4,fine:1050,avvio:600,sosta:20},giusto:{n:5,fine:1110,avvio:570,sosta:10},pieno:{n:7,fine:1170,avvio:540,sosta:0}};
var RAGGIO={p:2.5,a:35};          // km dal comune scelto: a piedi, in auto
var PRANZO=75,CENA=90;
/* fin dove si cammina anche avendo l'auto: 1,1 km nel viaggio in auto e a piedi, mezzo chilometro scarso in quello tutto in auto (Stefano 1/1/2027 18:02) */
var PASSO=1.1;function passo(v){PASSO=v==="a"?.45:1.1}

function km(a,b){var r=Math.PI/180,x=(b[1]-a[1])*r*Math.cos((a[0]+b[0])/2*r),y=(b[0]-a[0])*r;return Math.sqrt(x*x+y*y)*6371}
/* minuti di strada: stima dalla linea d'aria (a piedi +30%, in auto +35%), finché non arriva il percorso vero */
/* dove le auto non arrivano (Stefano 30/12/2026 13:35: «con la riga retta in pieno centro Venezia … poco credibili»): nella laguna si va a piedi, fra le isole
   in vaporetto, e chi arriva da fuori lascia l'auto a Piazzale Roma. Per gli altri posti senza auto se ne accorge il calcolo delle strade (percorso, base.js) */
var LAGUNA=[[45.4265,12.3205,45.4475,12.3680],[45.4215,12.3050,45.4290,12.3470],[45.4500,12.3420,45.4640,12.3620],[45.4800,12.4080,45.5020,12.4240],[45.3400,12.3050,45.4240,12.4000]],PIAZZALE=[45.4381,12.3190];
function isola(q){for(var i=0;i<LAGUNA.length;i++){var r=LAGUNA[i];if(q[0]>=r[0]&&q[0]<=r[2]&&q[1]>=r[1]&&q[1]<=r[3])return i+1}return 0}
function strada(a,b,modo){var d=km(a,b),x=isola(a),y=isola(b);
  if(x&&y&&x===y&&(x!==5||d<1.1)&&d<6)return {m:Math.max(1,Math.round(d*1.35/4.5*60)),k:d*1.35,piedi:true};
  if(x&&y&&x!==y)return {m:Math.round(d*1.3/11*60)+15,k:d*1.3,piedi:true,barca:true};
  if(!x!==!y&&(modo!=="p"||d>=4)){var u=strada(x?a:b,[45.4382,12.3207],"p"),z=strada(PIAZZALE,x?b:a,modo);return {m:u.m+z.m,k:u.k+z.k,piedi:z.piedi,nodo:PIAZZALE}}
  if((modo==="p"&&d<4)||d<PASSO)return {m:Math.round(d*1.3/4.5*60),k:d*1.3,piedi:true};
  var s=d*1.35;return {m:Math.round(s/(s<5?25:s<30?45:65)*60)+5,k:s,piedi:false}}

/* tramonto in minuti dalla mezzanotte, ora italiana (errore di pochi minuti) */
function legale(d){var y=d.getUTCFullYear();function ult(m){var x=new Date(Date.UTC(y,m+1,0));x.setUTCDate(x.getUTCDate()-x.getUTCDay());return x}return d>=ult(2)&&d<ult(9)}
function tramonto(giorno,p){var d=new Date(giorno+"T00:00:00Z"),n=Math.round((d-Date.UTC(d.getUTCFullYear(),0,0))/864e5),r=Math.PI/180;
  var decl=-23.44*Math.cos(r*360/365*(n+10)),B=r*360/365*(n-81),eq=9.87*Math.sin(2*B)-7.53*Math.cos(B)-1.5*Math.sin(B);
  var h=Math.acos((Math.sin(-.833*r)-Math.sin(p[0]*r)*Math.sin(decl*r))/(Math.cos(p[0]*r)*Math.cos(decl*r)))/r;
  return Math.round(720-eq+(15-p[1])*4+h*4+(legale(d)?60:0))}
function cinque(m){return Math.ceil(m/5)*5}
function piu(giorno,n){var d=new Date(giorno+"T00:00:00Z");d.setUTCDate(d.getUTCDate()+n);return d.toISOString().slice(0,10)}
function settimana(giorno){return new Date(giorno+"T00:00:00Z").getUTCDay()}
function pasqua(y){var a=y%19,b=y/100|0,c=y%100,d=b/4|0,e=b%4,g=((8*b+13)/25)|0,h=(19*a+b-d-g+15)%30,i=c/4|0,k=c%4,l=(32+2*e+2*i-h-k)%7,m=((a+11*h+19*l)/433)|0,mo=((h+l-7*m+90)/25)|0,gg=(h+l-7*m+33*mo+19)%32;
  return y+"-"+("0"+mo).slice(-2)+"-"+("0"+gg).slice(-2)}
function festa(g){var s=g.slice(5),F={"01-01":"Capodanno","01-06":"Epifania","04-25":"25 aprile","05-01":"1° maggio","06-02":"2 giugno","08-15":"Ferragosto","11-01":"Ognissanti","12-08":"8 dicembre","12-25":"Natale","12-26":"Santo Stefano"};
  if(F[s])return F[s];var p=pasqua(+g.slice(0,4));return g===p?"Pasqua":g===piu(p,1)?"Pasquetta":""}

/* ---- lettura dei file: righe compatte in oggetti ---- */
function leggi(file){var D={l:[],r:[],p:[],e:[],ev:{}};
  Object.keys(file).forEach(function(pv){var f=file[pv];D.ev[pv]=f.ev||"";
    f.l.forEach(function(x){D.l.push({t:"luogo",id:x[0],n:x[1],c:x[2],pv:pv,q:[x[3],x[4]],vero:x[5],cat:x[6],sub:x[7],min:x[8],rk:x[9],unesco:!!(x[10]&1),gratis:!!(x[10]&2),avviso:!!(x[10]&4),coperto:!!(x[10]&8),top:x[10]>>4&3,foto:x[11],perche:x[12],nota:x[13],orari:x[14],prezzo:x[15]})});
    f.r.forEach(function(x){D.r.push({t:"locale",id:"r:"+x[0]+"@"+x[1],n:x[0],c:x[1],pv:pv,q:[x[2],x[3]],s:x[4],cu:x[5],pz:x[6],gu:x[7],pag:x[8],st:x[9]||"",art:x[10]||0})});
    f.p.forEach(function(x){D.p.push({n:x[0],c:x[1],pv:pv,pag:x[2],portata:x[3],ric:x[4],curato:x[5],desc:x[6]||"",vino:x[7]||""})});
    f.e.forEach(function(x,i){D.e.push({t:"evento",id:"e:"+pv+":"+x[4]+":"+x[1],tipo:x[0],n:x[1],luogo:x[2],c:x[3],pv:pv,dal:x[4],al:x[5],ora:x[6],link:x[7],q:x[8]?[x[8],x[9]]:null,date:x[10]||null,qc:x[8]?null:x[11]?[x[11],x[12]]:null})})});
  D.id={};D.l.concat(D.r,D.e).forEach(function(x){D.id[x.id]=x});
  Object.keys(file).forEach(function(pv){var o=file[pv].o||{};for(var k in o)if(D.id[k])D.id[k].ore=o[k]});return D}

/* gli orari ufficiali, dove ci sono: null = non li sappiamo, [] = chiuso quel giorno, altrimenti le ore di apertura */
/* periodi di chiusura (lavori, inverno): date intere, o [MMGG, MMGG] ogni anno */
function inPausa(x,g){var d=+g.slice(5,7)*100+ +g.slice(8);return (x||[]).some(function(c){return typeof c[0]==="string"?g>=c[0]&&g<=c[1]:c[0]<=c[1]?d>=c[0]&&d<=c[1]:d>=c[0]||d<=c[1]})}
function aperto(p,g){if(!p.ore)return null;if(p.ore.no&&p.ore.no.indexOf(g)>=0||inPausa(p.ore.x,g))return [];var w=p.ore.w;if(!w){var d=+g.slice(5,7)*100+ +g.slice(8);p.ore.s.some(function(s){if(s[0]<=s[1]?d>=s[0]&&d<=s[1]:d>=s[0]||d<=s[1]){w=s[2];return true}});if(!w)return p.ore.s.length?[]:null}return w[settimana(g)]}
function diurno(p,g){var o=aperto(p,g);return !o||o.some(function(f){return f[0]<1020})}/* aperto almeno prima delle 17 */
function chiuso(p,g){var o=aperto(p,g);return !!o&&!o.length}
/* i luoghi all'aperto che col buio non si vedono: natura, scavi, ruderi, castelli all'aperto (27/12/2026: Castel d'Asso finiva alle 18:05 di dicembre).
   Comanda il sole anche dove abbiamo gli orari: spesso sono quelli estivi, scritti senza stagione (Ferento «fino alle 19» a dicembre).
   Nelle grotte invece comandano gli orari. Vie, piazze e borghi abitati la sera vanno bene. */
function aperta(p){return p.t==="luogo"&&!p.coperto&&(p.cat===3||/^(Archeologia|Borghi abbandonati|Castelli e fortezze|Cimiteri monumentali)$/.test(p.sub))}
function scuro(p,g){return aperta(p)&&!(p.sub==="Grotte e geositi"&&aperto(p,g))}
var LUCE=30;          // minuti di luce che servono almeno, all'arrivo
/* la prima ora utile per una visita che comincia da a e dura d (null se quel giorno non ci sta più) */
function entra(p,g,a,d){var o=aperto(p,g);if(!o)return a;for(var i=0;i<o.length;i++){var s=Math.max(a,o[i][0]);if(s+Math.min(d,45)<=o[i][1])return s}return null}

/* ---- quanto vale una tappa: notorietà nella guida, UNESCO, vicinanza; di lunedì i musei scendono ---- */
function valore(p,o,giorno){var v=100-13*Math.log(1+(p.rk||18000)/150)/Math.LN2;
  if(p.unesco)v+=10;if(p.top)v+=[0,16,8,3][p.top];/* da non perdere */if(p.foto)v+=3;if(p.avviso)v-=8;if(!p.vero)v-=12;
  v-=km(o.base,p.q)*(o.modo==="p"?5:2.4)/* prima ciò che è vicino (30/12/2026: da Torriglia si andava tutto a Genova) */;if(ROCCA(p))v+=8;
  if(settimana(giorno)===1&&p.cat===1&&!p.ore)v-=22;if(o.bonus)v+=o.bonus(p);
  return v}
/* rocche, castelli, torri e palazzi storici: quello che si cerca in un borgo (Stefano 29/12/2026: «la rocca di Lugo come fai a non averla?») */
function ROCCA(p){return p.t==="luogo"&&(p.sub==="Castelli e fortezze"||/^(rocca|castel|castello|fortezza|forte|torre|palazzo)\b/i.test(p.n))}
/* il luogo da cui comincia il viaggio: il migliore del comune scelto. Due giorni a Lugo in auto finivano tutti a Ravenna */
function diCasa(D,o,giorno,usati){var b=null,bv=-1e9;D.l.forEach(function(p){if(p.c!==o.nome||p.pv!==o.pv||!p.vero||!p.foto||usati[p.id]||o.via&&o.via[p.id]||o.cat&&o.cat.length&&o.cat.indexOf(p.cat)<0||km(o.base,p.q)>6||!diurno(p,giorno))return;var v=valore(p,o,giorno)+(ROCCA(p)?25:0);if(v>bv){bv=v;b=p}});return b}
function adatti(D,o){return D.l.filter(function(p){
  if(o.cat&&o.cat.length&&o.cat.indexOf(p.cat)<0)return false;
  if(o.modo==="p"&&!p.vero)return false;
  if(o.via&&o.via[p.id])return false;
  return km(o.base,p.q)<=(o.raggio||RAGGIO[o.modo])})}

/* ---- le ore fisse (Stefano 27/12/2026 19:44: «consenti di cambiare gli orari dentro alle schede … tieni fermi gli eventi»): pin = {id: minuti, p: pranzo,
   c: cena} scelte da chi legge; un evento con la sua ora (alle) non si sposta mai ---- */
function ferma(p,pin){if(p.t==="evento")return p.alle||null;var v=pin&&(p.t==="locale"?pin.p:pin[p.id]);return v==null?null:v}
function minimo(p){return Math.max(20,cinque((p.min||60)/2))}
/* ---- l'orologio di una giornata, nell'ordine dato: arrivi, pranzo, strada. Prima di un'ora fissa le visite si accorciano, fino a metà, se così
   si arriva in tempo. pausa = dopo quale riga si pranza quando non c'è un locale ---- */
function orologio(tappe,o,giorno,tratti,pin,pausa){var corte=[],persi={};
  for(var giro=0;giro<30;giro++){var T=conta(tappe,o,giorno,tratti,pin,pausa,corte),j=-1;T.righe.some(function(r,k){if(r.tardi>0&&!persi[k]){j=k;return true}});if(j<0)return T;
    var c=corte.slice(),manca=T.righe[j].tardi;for(var k=j-1;k>=0&&manca>0;k--){var p=tappe[k];if(p.t==="evento")break;var sp=(p.t==="locale"?15:(p.min||60)-minimo(p))-(c[k]||0),x=Math.min(manca,Math.max(0,sp));c[k]=(c[k]||0)+x;manca-=x;if(ferma(p,pin)!=null)break}
    if(manca>0||conta(tappe,o,giorno,tratti,pin,pausa,c).righe[j].tardi>=T.righe[j].tardi)persi[j]=1;else corte=c}
  return conta(tappe,o,giorno,tratti,pin,pausa,corte)}
function conta(tappe,o,giorno,tratti,pin,pausa,corte){var R=RITMO[o.ritmo]||RITMO.giusto,ora=R.avvio+(o.tardi||0),presto=ora,qui=o.modo==="a"?o.base:null,fuori=[],viaggio=0,n=0;
  function tratto(a,b,i){var t=tratti&&tratti[i];return t||strada(a,b,o.modo)}
  tappe.forEach(function(p,i){var s=qui?tratto(qui,p.q,n):null,f=ferma(p,pin),tardi=0;if(qui)n++;
    if(pausa!=null&&i===pausa+1){ora+=PRANZO;presto+=PRANZO}
    if(s){ora=cinque(ora+s.m);presto=cinque(presto+s.m);viaggio+=s.m}
    if(f!=null){if(!i)presto=Math.min(presto,f);ora=Math.max(f,presto);tardi=ora-f}
    var r={x:p,a:ora,s:s,fissa:f,tardi:tardi,corta:0};qui=p.q;fuori.push(r);
    if(p.t==="locale"){if(f==null){if(ora<(corte&&corte[i]?720:735))ora=corte&&corte[i]?720:735;(aperto(p,giorno)||[]).some(function(q){if(q[1]-ora<45)return false;if(q[0]>ora&&q[0]-ora<=75)ora=q[0];return true})}
      r.a=ora;r.b=ora=presto=ora+PRANZO-(corte&&corte[i]||0);return}
    var c=corte&&corte[i]||0,d=(p.min||60)-c;if(f==null&&p.t==="luogo"){var e=entra(p,giorno,ora,d);if(e!==null&&e>ora)ora=e}      // si aspetta l'apertura
    r.a=ora;r.b=ora+d;r.corta=c;presto=r.b;ora=cinque(r.b+R.sosta)});
  return {righe:fuori,fine:ora,viaggio:viaggio}}
/* in un giorno ordinato a mano, la tappa che ha cambiato ora va dove il giro la fa arrivare in tempo con meno strada, attese e porte chiuse; le altre
   restano nel loro ordine. seq = le tappe col locale del pranzo */
function colloca(seq,x,o,g,pin,sera){var resto=seq.filter(function(y){return y!==x}),sole=tramonto(g,o.base),best=seq,bv=1e9;
  for(var k=0;k<=resto.length;k++){var l=resto.slice();l.splice(k,0,x);var T=orologio(l,o,g,null,pin),c=T.viaggio+(l.length>2?strada(l[l.length-1].q,l[0].q,o.modo).m:0);avvisa(T.righe,g,sole,sera);
    T.righe.forEach(function(r,i){c+=r.tardi*6+r.corta*1.5+(r.chiuso?300:0)+(r.poco?150:0)+(r.buio?150:0);if(i)c+=Math.max(0,r.a-T.righe[i-1].b-(r.s?r.s.m:0)-10)*.6});
    if(c<bv-1e-9){bv=c;best=l}}
  return best}
/* le ore che si possono scegliere per una tappa in quel giorno, ogni quarto d'ora: solo quelle compatibili con aperture, chiusure e luce.
   che = "p" pranzo, "c" cena, altrimenti una visita. {noto: sappiamo gli orari, l: [minuti]} */
function oreBuone(x,g,che,base){var ap=aperto(x,g),da=che==="p"?690:che==="c"?1080:480,a=che==="p"?930:che==="c"?1380:1260,l=[],d=che==="p"||che==="c"?30:Math.max(15,Math.min(x.min||60,45)-5);
  if(!ap&&x.t==="luogo"&&(x.coperto||x.cat===1))a=1140;if(ap&&x.t==="luogo"){da=0;a=1425}if(scuro(x,g))a=Math.min(a,tramonto(g,base)-LUCE);
  for(var m=da;m<=a;m+=15)if(!ap||ap.some(function(f){return m>=f[0]&&m+d<=f[1]}))l.push(m);
  return {noto:!!ap,ap:ap,l:l}}

/* ---- l'ordine migliore: tutte le combinazioni fino a 8 tappe, pranzo escluso; oltre (chi viaggia può metterne dodici in un giorno, 1/1/2027) sarebbero
   milioni e la pagina si pianterebbe: si prova prima la tappa più vicina e ci si ferma dopo 40.000 prove ---- */
function ordina(l,o,giorno,pin){if(l.length<2)return l.slice();var best=null,bv=1e9,sole=tramonto(giorno,o.base),N=l.length,D={};
  l.forEach(function(a,i){D["b"+i]=o.modo==="a"?strada(o.base,a.q,o.modo).m:0;l.forEach(function(b,j){D[i+"_"+j]=strada(a.q,b.q,o.modo).m})});
  var avvio=(RITMO[o.ritmo]||RITMO.giusto).avvio+(o.tardi||0)/* al mattino c'è uno spostamento lungo */,pz=pin&&pin.p!=null?pin.p-25:750;
  var capo=0;l.forEach(function(p,i){if((p.rk||1e9)<(l[capo].rk||1e9))capo=i});      // il luogo più noto non si lascia per ultimo
  var fisse=l.some(function(p){return ferma(p,pin)!=null});      // con ore fisse si tiene conto se si è già pranzato
  var prove=0,tante=N>8;(function vai(fatti,usati,costo,ora,sazio){if(costo>=bv||tante&&best&&++prove>40000)return;
    if(fatti.length===N){var c=costo+(o.modo==="a"?D["b"+fatti[N-1]]:N>2?D[fatti[N-1]+"_"+fatti[0]]:0);/* giro ad anello: conta anche la strada per tornare all'inizio (Stefano 27/12/2026) */if(c<bv){bv=c;best=fatti.slice()}return}
    var giri=l.map(function(_,i){return i});if(tante){var da=fatti.length?fatti[fatti.length-1]+"_":"b";giri.sort(function(a,b){return (D[da+a]||0)-(D[da+b]||0)})}
    for(var gi=0;gi<N;gi++){var i=giri[gi];if(usati>>i&1)continue;var s=fatti.length?D[fatti[fatti.length-1]+"_"+i]:D["b"+i],a=ora+s;
      var fi=ferma(l[i],pin),sz=sazio;if(fisse){if(!sz&&(fi!=null?fi>=pz&&a+PRANZO<=fi+10:a>=pz||a+l[i].min>pz+70)){a+=PRANZO;sz=true}}else if(ora<pz&&(a>=pz||a+l[i].min>pz+70))a+=PRANZO;
      var pena=i===capo?fatti.length*7:0;if(scuro(l[i],giorno)){var tardi=a+l[i].min-sole;if(a+LUCE>sole)pena+=90+Math.min(150,Math.max(0,tardi));else if(tardi>0)pena+=tardi*.5}      // col buio non si vede
      if(fi!=null){if(!fatti.length&&a>fi)a=fi;pena+=a>fi?(a-fi>30?(a-fi)*8-180:(a-fi)*2):fi-a;a=Math.max(a,fi);vai(fatti.concat(i),usati|1<<i,costo+s+pena,a+l[i].min+(RITMO[o.ritmo]||RITMO.giusto).sosta,sz);continue}      // ora fissa: scelta da chi legge, o di un evento
      if(l[i].coperto&&!l[i].ore&&a>975)pena+=25;if(!l[i].ore&&l[i].cat===2&&a>735&&a<915)pena+=12;                                          // chiese chiuse a metà giornata
      var e=l[i].t==="luogo"?entra(l[i],giorno,a,l[i].min):a;if(e===null)pena+=400;else{var o_=aperto(l[i],giorno),att=e-a;pena+=att;a=e;if(o_)o_.forEach(function(f){if(a>=f[0]&&a<f[1]&&a+l[i].min>f[1])pena+=(a+l[i].min-f[1])*2})}
      vai(fatti.concat(i),usati|1<<i,costo+s+pena,a+l[i].min+(RITMO[o.ritmo]||RITMO.giusto).sosta,sz)}})([],0,0,avvio);
  return best.map(function(i){return l[i]})}

/* ---- le tappe di un giorno: la più importante, poi quelle che valgono di più per la strada che costano ---- */
function scegli(cand,o,giorno,gia,solo){var R=RITMO[o.ritmo]||RITMO.giusto,l=(gia||[]).slice(),P=(R.fine-R.avvio)-PRANZO;
  var voti=cand.map(function(p){return [valore(p,o,giorno),p]}).sort(function(a,b){return b[0]-a[0]});
  function durata(x){var t=0,q=ordinaVeloce(x,o),prec=o.modo==="a"?o.base:null;q.forEach(function(p){if(prec)t+=strada(prec,p.q,o.modo).m;t+=(p.min||60)+R.sosta;prec=p.q});if(o.modo==="a"&&prec)t+=strada(prec,o.base,o.modo).m;return t}
  /* si prova a partire da ognuno dei primi dieci luoghi e si tiene la giornata più ricca: partire sempre dal più noto lasciava giorni quasi
     vuoti quando il più noto rimasto era lontano dagli altri (Bologna, secondo giorno: 2 tappe) */
  if(!l.length&&!solo){var mg=null,ms=-1e9;voti.filter(function(v){return !chiuso(v[1],giorno)&&(v[1].min||60)<=P}).slice(0,10).forEach(function(v){var x=scegli(cand,o,giorno,[v[1]],1),c=x.reduce(function(a,p){return a+Math.max(5,valore(p,o,giorno)+45)},0),v0=durata(x)-x.reduce(function(a,p){return a+(p.min||60)+R.sosta},0),pt=c-v0*1.2;if(pt>ms){ms=pt;mg=x}});if(mg)return mg}
  /* i luoghi all'aperto devono stare tutti nelle ore di luce */
  var luce=tramonto(giorno,o.base)-LUCE-R.avvio;function ciSta(x){var a=x.filter(function(q){return scuro(q,giorno)});if(!a.length)return true;var u=a[a.length-1],d=durata(a)-(u.min||60)-(o.modo==="a"?strada(ordinaVeloce(a,o)[a.length-1].q,o.base,o.modo).m:0);return d+(d>200?PRANZO:0)<=luce}
  while(l.length<R.n){var meglio=null,mv=-1e9,ora=durata(l);
    for(var i=0;i<voti.length&&i<160;i++){var p=voti[i][1];if(l.indexOf(p)>=0||chiuso(p,giorno))continue;var t=durata(l.concat(p));if(t>P||scuro(p,giorno)&&!ciSta(l.concat(p)))continue;
      var costo=t-ora-(p.min||60)-R.sosta,simili=l.filter(function(q){return q.sub===p.sub}).length;
      var v=voti[i][0]-costo*(o.modo==="p"?1.1:.9)-simili*7;if(v>mv){mv=v;meglio=p}}
    if(!meglio||(l.length>=2&&mv<-25))break;l.push(meglio)}
  return l}
function ordinaVeloce(l,o){var r=[],resta=l.slice(),q=o.modo==="a"?o.base:(l[0]||{}).q;while(resta.length){var k=0,m=1e9;resta.forEach(function(p,i){var d=km(q,p.q);if(d<m){m=d;k=i}});r.push(resta[k]);q=resta[k].q;resta.splice(k,1)}return r}

/* ---- dove mangiare: i locali segnalati dalle guide entro la distanza scelta, misurata sulla strada (qui la stima, la pagina la
   corregge con le strade vere), del tipo e delle guide che chi legge ha scelto. Ogni voce: {r locale, k km, m minuti, piedi} ---- */
var GUIDE={michelin:/^MICH_/,slowfood:/^SF_/,gambero:/^GR_/,espresso:/^ESP/,top50:/^(TOP50|W50)/,golosario:/^GOL_/,altre:/^(IDG|FAL|ERT|TCI)/};
var TIPI={trattoria:function(r){return !r.pz&&/trattoria|Locanda|Rifugio/.test(r.st)},ristorante:function(r){return !r.pz&&(r.st==="Ristorante"||r.st==="Sul mare"||(!r.st&&!/Giapp|Cin|Etn/.test(r.cu)))},alta:function(r){return r.st==="Alta cucina"||r.gu.some(function(g){return /^MICH_[123]$/.test(g)})},pizzeria:function(r){return !!r.pz},pesce:function(r){return r.cu==="Pesce"||r.st==="Sul mare"},mondo:function(r){return /Giapp|Cin|Etn/.test(r.cu)}};
var DOVE={p:[.5,1,2],a:[2,10,25]};
function piace(r,o){var T=o.tipi||[],U=o.guide||[];
  return (!T.length||T.some(function(k){return TIPI[k](r)}))&&(!U.length||U.some(function(k){return r.gu.some(function(g){return GUIDE[k].test(g)})}))}
function voto(x,o,sera){var r=x.r;return r.s-(x.piedi?x.m*1.6:12+x.m*.9)-(x.giro||0)*(o.modo==="p"?6:1)-(r.pz&&(o.tipi||[]).indexOf("pizzeria")<0?6:0)+(/territorio|Pesce/.test(r.cu)?6:0)}
/* se entro la distanza scelta non c'è nessuno si propongono i più vicini oltre, segnati «oltre» (Stefano 25/12: «in assenza dei più vicini»):
   a piedi il pranzo resta entro 4 km e la cena entro 20, in auto entro 40 */
function tavole(D,q,o,usati,sera,poi,giorno){var max=o.mangia||DOVE[o.modo][1],l=tavoleEntro(D,q,o,usati,sera,poi,giorno,max);if(l.length)return l;
  var lim=o.modo==="a"?40:sera?20:4;if(lim<=max)return l;
  l=tavoleEntro(D,q,o,usati,sera,poi,giorno,lim).sort(function(a,b){return a.k-b.k});if(l.length)l=l.filter(function(x){return x.k<=Math.max(l[0].k*2,l[0].k+2)}).slice(0,6);
  l.forEach(function(x){x.oltre=true});return l}
function tavoleEntro(D,q,o,usati,sera,poi,giorno,max){
  /* mai una pizzeria proposta a pranzo (Stefano 27/12/2026 18:32); chi la vuole la sceglie */
  return D.r.filter(function(r){return (sera||!r.pz)&&!(usati&&usati[r.id])&&!(o.via&&o.via[r.id])&&piace(r,o)&&km(q,r.q)<=max}).map(function(r){var s=o.vere&&o.vere[q+">"+r.id]||strada(q,r.q,o.modo);
      return {r:r,k:s.k,m:s.m,piedi:s.piedi,vero:s.vero,giro:poi?Math.max(0,km(r.q,poi)-km(q,poi)):0}}).filter(function(x){if(x.k>max)return false;
      var ap=aperto(x.r,giorno);return !ap||ap.some(function(f){return sera?f[1]>1200:f[0]<840&&f[1]>750})}).sort(function(a,b){return voto(b,o,sera)-voto(a,o,sera)})}
function piatto(D,com,pv,o,usati,sera){var l=D.p.filter(function(p){return p.pv===pv&&/Primo|Secondo|Piatto unico/.test(p.portata)&&!usati[p.pag]}).map(function(p){return [(p.c===com?6:p.c===o.nome?4:0)+(p.curato?3:0)+(p.ric.length?2:0)+(p.desc?2:0)+(/Secondo/.test(p.portata)===!!sera?1.5:0),p]}).sort(function(a,b){return b[0]-a[0]});
  return l.length?l[0][1]:null}

/* ---- gli eventi di quel giorno ---- */
function minutiOra(s){var m=/(\d{1,2})[:.](\d{2})/.exec(s||"");return m?+m[1]*60+ +m[2]:null}
function giorniEvento(e,g){if(g<e.dal||g>e.al)return 0;if(e.date&&e.date.length)return e.date.indexOf(g)>=0?2:0;
  if(e.tipo==="m")return 2;var n=(new Date(e.al)-new Date(e.dal))/864e5;return n<=2?2:1}      // 1 = in cartellone in quei giorni, data da controllare
function eventiDi(D,o,g){var max=o.modo==="p"?3:20;return D.e.map(function(e){var s=giorniEvento(e,g);if(!s)return null;
    var d=e.q?km(o.base,e.q):(e.c===o.nome?1:99);if(d>max)return null;
    return [s*10+(e.tipo==="s"&&s===2?4:0)-d*(o.modo==="p"?1:.4)-(e.c===o.nome?0:3),e,s]}).filter(Boolean).sort(function(a,b){return b[0]-a[0]}).map(function(x){return {e:x[1],certo:x[2]===2}})}

/* ---- il viaggio intero. o={base,nome,pv,giorno,giorni,modo,ritmo,cat,via,fissi} ; fissi = tappe già scelte per ogni giorno (ids) ---- */
/* chi va a piedi e ha finito i luoghi vicini: quel giorno si fa in auto nei dintorni, invece di una pagina vuota */
function inAuto(o){return Object.assign({},o,{modo:"a",raggio:Math.min(RAGGIO.a,20),mangia:Math.max(o.mangia||0,DOVE.a[1])})}
/* a piedi solo se si cammina davvero: oltre 4 km in linea d'aria fra le tappe (più di un'ora di strada) quel giorno si va in auto (30/12/2026, Zola Predosa) */
function modoGiorno(o,l){if(o.modo!=="p")return o;var s=0,q=l.filter(function(p){return p.q});ordinaVeloce(q,o).forEach(function(p,i,a){if(i)s+=km(a[i-1].q,p.q)});return s>4||q.some(function(p){return km(o.base,p.q)>RAGGIO.p})?inAuto(o):o}
function componi(D,o){return componiDa(D,o)}
function componiDa(D,o0){var o=o0,usati={},scarti={},G=[],piatti={},cene={};var cand=adatti(D,o);for(var kt in (o.tavole||{}))cene[o.tavole[kt]]=1;      // scelti a mano: non si ripropongono altrove
  var candP=cand;for(var i=0;i<o0.giorni;i++){o=o0.basi&&o0.basi[i]?Object.assign({},o0,o0.basi[i]):o0;cand=candP;var casa=null,g=piu(o.giorno,i),gia=((o.fissi||[])[i]||[]).map(function(id){return D.id[id]}).filter(Boolean),l;
    if(o.fissi&&o.fissi[i])l=gia.filter(function(p){return p.t==="luogo"});
    else{var lib=cand.filter(function(p){return !usati[p.id]&&!((o.fissi||[]).some(function(f){return f&&f.indexOf(p.id)>=0}))});l=scegli(lib,o,g,[]);
      /* in auto, se il comune scelto non è entrato nel primo giorno, il giorno si rifà partendo da lì */
      if(!i&&o.modo==="a"&&!o.bonus)casa=l.filter(function(p){return p.c===o.nome&&p.pv===o.pv&&!scuro(p,g)&&diurno(p,g)})[0]||null;
      if(!i&&o.modo==="a"&&!o.bonus&&!casa){casa=diCasa(D,o,g,usati);if(casa)l=scegli(lib,o,g,[casa])}}
    if(o0.modo==="p"){if(o0.fissi&&o0.fissi[i])o=modoGiorno(o0,l);
      else if(l.length<2){var ca=adatti(D,inAuto(o0)).filter(function(p){return !usati[p.id]}),la=scegli(ca,inAuto(o0),g,[]);if(la.length>l.length){l=la;o=inAuto(o0);cand=ca}}}
    var ev=gia.filter(function(p){return p.t==="evento"});
    l.forEach(function(p){usati[p.id]=1});
    ev.forEach(function(e){if(diGiorno(e)){e.min=e.tipo==="m"?60:75;e.cat=1;e.coperto=true;e.alle=e.tipo!=="m"&&(e.ora||"").match(/\d{1,2}[:.]\d{2}/g)&&e.ora.match(/\d{1,2}[:.]\d{2}/g).length===1?minutiOra(e.ora):null}});
    /* giorno ordinato a mano: le tappe restano nell'ordine dato, il pranzo dopo le prime «mano» */
    var pin=o.fissi&&o.fissi[i]&&o.orari&&o.orari[i]||{},mano=o.fissi&&o.fissi[i]&&o.man&&o.man[i]!=null?o.man[i]:null;
    l=mano!==null?gia.filter(diGiorno):ordina(l.concat(ev.filter(diGiorno)),o,g,pin);
    var sera=ev.filter(function(e){return e.tipo==="s"||!e.q});
    var fatta,c2,p2,prova=0;
    for(;;){c2=Object.assign({},cene);p2=Object.assign({},piatti);fatta=giornata(D,l,o,g,c2,p2,sera,i,mano,pin);
      /* scelte nostre: una tappa che si troverebbe chiusa, o che fa sforare la giornata, lascia il posto a un'altra */
      var R=RITMO[o.ritmo]||RITMO.giusto,via=fatta.righe.filter(function(r){return (r.chiuso||r.poco||r.buio)&&r.x.t==="luogo"}).pop()||(fatta.fine>R.fine+60&&l.length>1?fatta.righe.filter(function(r){return r.x.t==="luogo"}).pop():null);
      if(via&&casa&&via.x===casa&&l.length>1)via=fatta.righe.filter(function(r){return r.x.t==="luogo"&&r.x!==casa}).pop()||via;      // il luogo del comune scelto non si toglie: cede il posto un altro
      if((o.fissi&&o.fissi[i])||!via||++prova>8&&(l.length<3||prova>14))break;var ko=via.x;scarti[g+ko.id]=1;var chiusa=via.chiuso||via.poco||via.buio;delete usati[ko.id];l=l.filter(function(p){return p!==ko});
      /* dopo otto sostituzioni si toglie soltanto: la giornata si accorcia invece di sforare (30/12/2026, Arzachena) */
      if(chiusa&&prova<=8)l=scegli(cand.filter(function(p){return (!usati[p.id]||l.indexOf(p)>=0)&&!scarti[g+p.id]}),o,g,l);l.forEach(function(p){usati[p.id]=1});l=ordina(l,o,g)}
    cene=c2;piatti=p2;G.push(fatta)}
  return G}
/* un viaggio appena arrivato da «Imposta»: una tappa all'aperto che cadrebbe col buio lascia il posto a una riserva che ci sta, o esce dal giorno */
function allaLuce(D,o,fissi,riserve,quante){var presi={};return fissi.map(function(l,i){var vuole=Math.max(l.length,quante&&quante[i]||0);/* quante tappe aveva il giorno prima di togliere i luoghi chiusi */var o1=Object.assign({},o,{giorno:piu(o.giorno,i),giorni:1,tavole:{},basi:o.basi&&[o.basi[i]]}),r=((riserve||[])[i]||[]).slice(),x=l.slice();
    function buie(y){return componi(D,Object.assign({},o1,{fissi:[y]}))[0].righe.filter(function(k){return k.buio}).map(function(k){return k.x.id})}
    for(var n=0;n<8&&x.length>1;n++){var b=buie(x);if(!b.length)break;var id=b[b.length-1],senza=x.filter(function(y){return y!==id}),nuovo=null;
      while(r.length&&!nuovo){var c=r.shift(),p=D.id[c];if(p&&x.indexOf(c)<0&&!presi[c]&&!fissi.some(function(f){return f.indexOf(c)>=0})&&!chiuso(p,o1.giorno)&&!scuro(p,o1.giorno))nuovo=c}
      x=nuovo?senza.concat(nuovo):senza}
    /* finite le riserve: altri luoghi dei temi scelti, finché la giornata torna lunga com'era */
    if(x.length<vuole){var o2=o1.basi&&o1.basi[0]?Object.assign({},o1,o1.basi[0]):o1,gia=x.map(function(y){return D.id[y]}).filter(function(p){return p&&p.t==="luogo"}),
        cand=adatti(D,o2).filter(function(p){return (!o.bonus||o.bonus(p)>0)&&(!o.entro||o.entro[p.id.split("--")[0]])&&!fissi.some(function(f){return f.indexOf(p.id)>=0})&&x.indexOf(p.id)<0&&!presi[p.id]});
      scegli(cand,o2,o1.giorno,gia,1).slice(gia.length).forEach(function(p){if(x.length<vuole&&!buie(x.concat(p.id)).length)x.push(p.id)})}
    x.forEach(function(y){presi[y]=1});return x})}
/* le frasi per chi legge: la pagina inglese cambia M.t */
function frase(s,p){return s.replace(/\{(\w+)\}/g,function(_,k){return p[k]})}
function dici(s,p){return M.t(s,p||{})}
/* ore fisse e spettacoli: chi arriva tardi, chi è stato accorciato, chi si sovrappone */
function scontri(r,sera){var A=r.avvisi,p=r.x;if(r.tardi>0)A.push(p.t==="evento"?dici("Comincia alle {o}: con quest'ordine arrivi alle {a}.",{o:hhmm(r.fissa),a:hhmm(r.a)}):dici("Avevi scelto le {o}: con le tappe di prima arrivi alle {a}.",{o:hhmm(r.fissa),a:hhmm(r.a)}));
  if(r.corta&&p.t==="luogo")A.push(dici("Visita accorciata a {m} minuti, per arrivare in tempo alla tappa dopo.",{m:r.b-r.a}));
  (sera||[]).forEach(function(e){var s=minutiOra(e.ora);if(s!==null&&s<r.b&&s>r.a-60)A.push(dici("Alle {o} comincia «{n}»: a quest'ora si sovrappone.",{o:hhmm(s),n:e.n}))})}
/* un locale aperto o chiuso a quell'ora, dove abbiamo i suoi orari */
function apertoLi(r,g){var ap=aperto(r.x,g);if(!ap)return;r.ap=ap;var f=ap.filter(function(f){return r.a>=f[0]&&r.a<f[1]})[0];if(!ap.length)r.chiuso=dici("Quel giorno è chiuso: scegli un altro locale.");else if(!f)r.chiuso=dici("A quest'ora è chiuso.");else if(f[1]-r.a<45)r.avvisi.push(dici("Chiude alle {o}: hai {m} minuti.",{o:hhmm(f[1]),m:f[1]-r.a}));if(r.chiuso)r.avvisi.push(r.chiuso)}
function avvisaCena(G){if(!G.cena)return;var r={x:G.cena,a:G.cenaAlle,b:G.cenaAlle+CENA-15,avvisi:[]},u=G.righe[G.righe.length-1];if(u&&u.b>r.a)r.avvisi.push(dici("A quell'ora sei ancora in giro: l'ultima tappa finisce alle {o}.",{o:hhmm(u.b)}));scontri(r,G.sera);apertoLi(r,G.giorno);G.rigaCena=r}
function avvisa(righe,g,sole,sera){righe.forEach(function(r){var p=r.x;r.avvisi=[];r.chiuso=r.poco=null;scontri(r,sera);if(p.t==="locale"){if(r.a>=900)r.avvisi.push(dici("Pranzo alle {o}: molti ristoranti a quell'ora hanno già chiuso la cucina.",{o:hhmm(r.a)}));apertoLi(r,g)}if(p.t!=="luogo")return;var A=r.avvisi;
    if(p.nota)A.push(p.nota);else if(p.avviso)A.push(dici("Visita con limiti: guarda la scheda."));
    r.buio=scuro(p,g)&&r.a>sole-LUCE;if(scuro(p,g)&&r.b>sole)A.push(dici("A quest'ora fa buio: il sole tramonta alle {o}.",{o:hhmm(sole)}));
    if(!p.ore&&p.cat===2&&r.a>=720&&r.a<915)A.push(dici("Molte chiese chiudono tra le 12 e le 15:30."));
    var ap=aperto(p,g);
    if(ap){r.ap=ap;var f=ap.filter(function(f){return r.a>=f[0]&&r.a<f[1]})[0];
      if(!ap.length)r.chiuso=dici("Quel giorno è chiuso: cambia tappa o giorno.");else if(!f)r.chiuso=dici("A quest'ora è chiuso.");else if(r.b>f[1]+10){r.poco=f[1]-r.a<Math.min(p.min,45)-5;A.push(dici("Chiude alle {o}: hai {m} minuti.",{o:hhmm(f[1]),m:f[1]-r.a}))}
      if(r.chiuso)A.push(r.chiuso)}
    else if(p.coperto&&r.a>=985&&!A.length)A.push(dici("Spesso l'ultimo ingresso è un'ora prima della chiusura: controlla l'orario."));
    if(!p.vero)A.push(dici("Il punto preciso manca: sulla carta è il centro di {c}.",{c:p.c}))})}
function diGiorno(x){return x.t==="luogo"||x.t==="evento"&&!!x.q&&x.tipo!=="s"}
/* in un giorno ordinato a mano una tappa nuova entra dove allunga meno l'anello: il posto, da 0 a l.length */
function posto(l,x){var n=l.length,m=n,b=1e9;if(!x.q)return n;for(var k=1;k<=n;k++){var p=l[k-1].q,q=(l[k]||l[0]).q,d=km(p,x.q)+km(x.q,q)-km(p,q);if(d<b-1e-9){b=d;m=k}}return m}
function giornata(D,l,o,g,cene,piatti,sera,i,mano,pin){pin=pin||{};var alle=pin.p,senza=Object.assign({},o.senza);["p","c"].forEach(function(k){if((o.tavole||{})[k+i]==="-")senza[k]=true});/* «-»: pranzo o cena tolti con la ✕ *//* chi non ha chiesto pranzo o cena non se li trova nel giorno (Stefano 30/12/2026 18:27) */
  /* il pranzo entra dopo la tappa che finisce più vicino alle 13 */
  var prova=orologio(l,o,g,null,pin),dove=-1,scarto=alle!=null&&prova.righe[0]?Math.max(0,prova.righe[0].a-alle)*2+Math.max(0,alle-prova.righe[0].a):1e9;prova.righe.forEach(function(r,k){var d=alle!=null?Math.max(0,r.b+10-alle)*1.3+Math.max(0,alle-r.b-10):Math.abs(r.b-775)+(k===l.length-1&&l.length>2?35:0);if(d<scarto){scarto=d;dove=k}});/* con visite o eventi a ora fissa il pranzo va dove non fa arrivare tardi, vicino alle 13 o all'ora scelta */
  if(mano==null&&l.some(function(p){return ferma(p,pin)!=null})){scarto=1e9;var sP=D.id[(o.tavole||{})["p"+i]],cen=Object.assign({},cene);if(sP)delete cen[sP.id];for(var w=-1;w<l.length;w++){var lo=sP||(tavole(D,l[Math.max(w,0)].q,o,cen,false,l[w+1]&&l[w+1].q,g)[0]||{}).r,sq=l.slice();if(lo)sq.splice(w+1,0,lo);
    var Z=orologio(sq,o,g,null,pin,lo?null:w),pa=lo?Z.righe[w+1].a:w<0?785:Z.righe[w].b+10,c=Math.abs(pa-(alle!=null?alle:785))+Z.viaggio;avvisa(Z.righe,g,tramonto(g,o.base));Z.righe.forEach(function(r){c+=r.tardi*6+r.corta*1.5+(r.chiuso?300:0)+(r.poco||r.buio?100:0)});if(c<scarto){scarto=c;dove=w}}}
  if(mano!=null)dove=Math.max(-1,Math.min(mano-1,l.length-1));var qui=l[Math.max(dove,0)];
  var seq=l.slice(),alt=[],pr=null,TV=o.tavole||{};delete cene[TV["p"+i]];
  if(l.length){if(mano==null&&alle==null&&!l.some(function(p){return ferma(p,pin)!=null})&&prova.righe[0]&&prova.righe[0].b>870&&l.length>1){dove=0;qui=l[0]}var q=qui.q;alt=tavole(D,q,o,cene,false,l[dove+1]&&l[dove+1].q,g);
    var scelta=(o.tavole||{})["p"+i];pr=(scelta&&D.id[scelta])||(!senza.p&&alt[0]&&alt[0].r)||null;if(pr){cene[pr.id]=1;seq.splice(dove+1,0,pr)}}
  var T=orologio(seq,o,g,null,pin),fineQ=l.length?l[l.length-1].q:o.base;
  if(!pr&&l.length&&!senza.p)T=orologio(seq,o,g,null,pin,dove);      // nessun locale segnalato: la pausa resta
  var qc=o.modo==="a"?o.base:fineQ,mai=delete cene[TV["c"+i]],altC=tavole(D,qc,o,cene,true,null,g),sc=(o.tavole||{})["c"+i],ce=(sc&&D.id[sc])||(!senza.c&&altC[0]&&altC[0].r)||null;if(ce)cene[ce.id]=1;
  var pc=pr?pr.c:(qui||{}).c||o.nome,ppv=pr?pr.pv:(qui||{}).pv||o.pv,pi=piatto(D,pc,ppv,o,piatti)||null;if(pi)piatti[pi.pag]=1;var pi2=piatto(D,ce?ce.c:o.nome,ce?ce.pv:o.pv,o,piatti,true);if(pi2)piatti[pi2.pag]=1;
  var sole=tramonto(g,o.base),av=[],f=festa(g);
  if(f)av.push(dici("{f}: molti luoghi e ristoranti hanno orari diversi o sono chiusi. Controlla prima di partire.",{f:dici(f)}));
  if(settimana(g)===1&&l.some(function(p){return p.cat===1&&p.t==="luogo"&&!p.ore}))av.push(dici("È lunedì: tanti musei sono chiusi. Controlla gli orari delle tappe senza «Aperto»."));
  if(o.modo==="a"&&o.raggio&&l.length)av.push(dici(l.every(function(p){return p.c===o.nome})?"I luoghi di questo giorno sono lontani fra loro: serve l'auto.":"Questo giorno tocca luoghi dei dintorni: serve l'auto."));
  avvisa(T.righe,g,sole,sera);
  var oraCena=pin.c!=null?pin.c:Math.max(1170,Math.min(mano==null?1200:1410,Math.ceil((T.fine+(mano==null?30:0))/15)*15));/* con una serata scelta si cena prima, in tempo per andarci */if(pin.c==null&&o.senza)(sera||[]).forEach(function(e){var h=minutiOra(e.ora);if(h!==null&&h>=1215)oraCena=Math.max(1140,Math.min(oraCena,h-90))});if(pin.c==null&&ce)(aperto(ce,g)||[]).some(function(f){if(f[1]-oraCena<45)return false;if(f[0]>oraCena&&f[0]-oraCena<=90)oraCena=f[0];return true});
  var esce={giorno:g,base:o.base,modo:o.modo,righe:T.righe,fine:T.fine,viaggio:T.viaggio,pausa:pr||senza.p?null:(l.length?dove:null),pranzo:pr,altPranzo:alt,cena:ce,altCena:altC,cenaAlle:oraCena,pin:pin,piatto:pi,piattoCena:pi2,daPranzo:qui||null,daCena:o.modo==="a"||!l.length?null:l[l.length-1],qPranzo:qui?qui.q:null,qCena:qc,sera:sera||[],avvisi:av,eventi:eventiDi(D,o,g),sole:sole};avvisaCena(esce);return esce}
function hhmm(m){m=Math.round(m);return ("0"+(m/60|0)%24).slice(-2)+":"+("0"+m%60).slice(-2)}

/* ---- la tappa che prende il posto di un'altra ---- */
function cambia(D,o,G,i,id){if(G[i].modo==="a"&&o.modo==="p")o=inAuto(o);var via={};G.forEach(function(g){g.righe.forEach(function(r){via[r.x.id]=1})});for(var k in (o.via||{}))via[k]=1;via[id]=1;
  var resta=G[i].righe.map(function(r){return r.x}).filter(function(p){return p.t==="luogo"&&p.id!==id}),vecchia=D.id[id];
  var c=adatti(D,o).filter(function(p){return !via[p.id]&&!chiuso(p,G[i].giorno)}).map(function(p){var m=resta.length?Math.min.apply(null,resta.map(function(q){return strada(q.q,p.q,o.modo).m})):0;return [valore(p,o,G[i].giorno)-m*.9-(p.min>vecchia.min+45?20:0),p]}).sort(function(a,b){return b[0]-a[0]});
  return c.length?c[0][1]:null}

/* ---- la scheda di riserva: luoghi, locali ed eventi entro 15 km dal comune; se sono pochi si va ai più vicini oltre, fino a 40 ----
   ogni voce: {x, k km sulla strada, m minuti, piedi, oltre: più lontano di 15 km} */
function dintorni(D,o,G,i,quanti){quanti=quanti||12;var nel={},g=G[i],R=15;
  G.forEach(function(h){h.righe.forEach(function(r){nel[r.x.id]=1});if(h.cena)nel[h.cena.id]=1;h.sera.forEach(function(e){nel[e.id]=1})});
  function giro(l,voto){var a=[],b=[];l.forEach(function(x){if(nel[x.id]||(o.via&&o.via[x.id]))return;var q=x.q||x.qc,d=q?km(o.base,q):x.c===o.nome?.5:null;if(d===null||d>40)return;var s=q?strada(o.base,q,"a"):{k:d,m:5,piedi:true};
      var v={x:x,k:s.k,m:s.m,piedi:s.piedi,oltre:d>R};(d>R?b:a).push([d>R?-d:voto(x,d),v])});
    function f(l){return l.sort(function(p,q){return q[0]-p[0]}).map(function(p){return p[1]})}
    a=f(a);return a.slice(0,quanti).concat(a.length<quanti?f(b).slice(0,quanti-a.length):[])}
  return {luoghi:giro(D.l.filter(function(p){return p.foto&&!chiuso(p,g.giorno)&&(!o.cat||!o.cat.length||o.cat.indexOf(p.cat)>=0)}),function(p,d){return valore(p,o,g.giorno)-(o.modo==="p"?d*7:0)}),
    locali:giro(D.r.filter(function(r){return piace(r,o)&&!chiuso(r,g.giorno)}),function(r,d){return r.s-d}),
    eventi:giro(D.e.filter(function(e){return giorniEvento(e,g.giorno)}),function(e,d){return (giorniEvento(e,g.giorno)===2?20:0)+(e.tipo==="s"?6:e.tipo==="m"?4:0)-d*.6})}}

/* ---- «Rimasti fuori» (Stefano 29/12/2026 19:16: «se non è inclusa sia almeno proposta»): che cosa vale la pena e non è entrato nel viaggio.
   casa: i luoghi del comune scelto e quelli accanto alle tappe del giorno; rocche: rocche, castelli e palazzi nei dintorni, dai più vicini al giro.
   Un giorno che tocca posti distanti ha un gruppo per posto, col suo nome (Stefano 30/12/2026 21:56: Firenze e Bagnoregio erano mescolate) ---- */
function restano(D,o,G,i,n){n=n||4;var nel={},g=G[i],L=g.righe.filter(function(r){return r.x.t==="luogo"&&r.x.q}),T=L.map(function(r){return r.x.q}),C=[];if(!T.length)T=[o.base];L.forEach(function(r){var c=C.filter(function(c){return km(c.q,r.x.q)<12})[0];if(c)c.p.push(r.x.q);else C.push({nome:r.x.c,q:r.x.q,p:[r.x.q]})});if(C.length<2)C=[{nome:C.length?C[0].nome:o.nome,p:T}];if(C.length>1)n=Math.min(n,C.length>2?2:3);G.forEach(function(h){h.righe.forEach(function(r){nel[r.x.id]=1})});
  /* i più famosi lì intorno che nel viaggio non ci sono ancora (Stefano 1/1/2027 15:52) */
  var imp=D.l.filter(function(p){return p.top&&p.vero&&!nel[p.id]&&!(o.via&&o.via[p.id])}).map(function(p){var d=Math.min.apply(null,T.map(function(q){return km(q,p.q)})),s=strada(T.reduce(function(a,q){return km(q,p.q)<km(a,p.q)?q:a},T[0]),p.q,d<1.5?"p":"a");return {x:p,d:d,k:s.k,m:s.m,piedi:s.piedi,w:[0,300,100,0][p.top]-Math.log(1+p.rk)*12-d*(o.modo==="p"?14:5)}}).filter(function(z){return z.d<=(o.modo==="p"?4:25)&&(z.x.top<3||z.d<3)}).sort(ord).slice(0,4),gia={};imp.forEach(function(z){gia[z.x.id]=1});
  var l=D.l.filter(function(p){return p.foto&&p.vero&&!gia[p.id]&&!nel[p.id]&&!(o.via&&o.via[p.id])&&!chiuso(p,g.giorno)}).map(function(p){var d=Math.min.apply(null,T.map(function(q){return km(q,p.q)})),s=strada(T.reduce(function(a,q){return km(q,p.q)<km(a,p.q)?q:a},T[0]),p.q,d<1.5?"p":"a");return {x:p,d:d,k:s.k,m:s.m,piedi:s.piedi,qui:p.c===o.nome&&p.pv===o.pv,v:valore(p,Object.assign({},o,{modo:"a",base:p.q}),g.giorno)}});
  function ord(a,b){return b.w-a.w}
  function suo(z){return C.reduce(function(a,c){var d=Math.min.apply(null,c.p.map(function(q){return km(q,z.x.q)}));return !a||d<a.d?{c:c,d:d}:a},null).c}
  var gr=C.map(function(c){var m=C.length>1?l.filter(function(z){return suo(z)===c}):l;
  var casa=m.filter(function(z){z.w=z.v+(z.qui?30:0)+(ROCCA(z.x)&&z.qui?25:0)-z.d*4;return z.qui&&z.d<15||z.d<(o.modo==="p"?2.5:6)}).sort(ord).slice(0,n);
  var rocche=m.filter(function(z){z.w=z.v+(z.x.sub==="Castelli e fortezze"?15:0)-z.d*1.6;return ROCCA(z.x)&&casa.indexOf(z)<0&&z.d<=25}).sort(ord).slice(0,n);
  return {nome:c.nome,casa:casa,rocche:rocche}});
  function insieme(k){return gr.reduce(function(a,x){return a.concat(x[k])},[])}
  return {famosi:imp,gruppi:gr,casa:insieme("casa"),rocche:insieme("rocche")}}

/* ---- Google Maps con tutte le tappe (collegamento libero, senza chiave: nessun dato di Google entra nella guida) ---- */
function mappe(punti,modo){if(!punti.length)return "";var f=function(q){return q[0]+","+q[1]};var a=punti.length>1?punti[0]:null,b=punti[punti.length-1],m=punti.slice(1,-1).slice(0,9);
  return "https://www.google.com/maps/dir/?api=1"+(a?"&origin="+f(a):"")+"&destination="+f(b)+(m.length?"&waypoints="+encodeURIComponent(m.map(f).join("|")):"")+"&travelmode="+(modo==="p"?"walking":"driving")}

/* gli orari rifatti con la strada vera (tratti), stesse tappe nello stesso ordine */
function rifai(G,o,tratti){if(G.modo==="a"&&o.modo==="p")o=inAuto(o);var T=orologio(G.righe.map(function(r){return r.x}),o,G.giorno,tratti,G.pin,G.pausa);avvisa(T.righe,G.giorno,G.sole,G.sera);G.righe=T.righe;G.fine=T.fine;avvisaCena(G)}

var M={passo:passo,restano:restano,isola:isola,colloca:function(seq,x,o,G,pin){return colloca(seq,x,G.modo==="a"&&o.modo==="p"?inAuto(o):o,G.giorno,pin,G.sera)},oreBuone:oreBuone,ferma:ferma,diGiorno:diGiorno,posto:posto,allaLuce:allaLuce,scuro:scuro,LUCE:LUCE,dintorni:dintorni,GUIDE:GUIDE,TIPI:TIPI,DOVE:DOVE,piace:piace,t:frase,frase:frase,rifai:rifai,aperto:aperto,chiuso:chiuso,km:km,cinque:cinque,strada:strada,tramonto:tramonto,piu:piu,settimana:settimana,festa:festa,pasqua:pasqua,leggi:leggi,componi:componi,orologio:orologio,ordina:ordina,cambia:cambia,mappe:mappe,hhmm:hhmm,RAGGIO:RAGGIO,RITMO:RITMO,PRANZO:PRANZO,giorniEvento:giorniEvento,minutiOra:minutiOra};
if(typeof module!=="undefined")module.exports=M;else fuori.VIAGGIO=M;
})(typeof window!=="undefined"?window:this);
