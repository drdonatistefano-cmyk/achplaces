/* «La guida della tua vacanza» (Stefano 29/12/2026 9:58: «un bottone in cui costruisci la guida della vacanza con approfondimenti, storia, curiosità, dettagli…
   simile al libretto di Dishes, stessa logica, no appesantimento e creazione al momento»). Il PDF nasce QUI, nel telefono di chi legge, solo quando lo si
   tocca: sul sito non c'è nessun PDF salvato. Pagine da telefono 110 × 220 mm, indice e tasti da toccare.
   I testi: quelli della guida (già verificati) e, per la storia e le curiosità, un estratto di Wikipedia preso in quel momento, solo se la voce sta nello
   stesso punto della carta E ha lo stesso nome; sempre col nome della voce, il link e la licenza. Niente si inventa: se non c'è, la pagina resta corta.
   GUIDA_PDF.crea(D, avanza) → Promise del documento jsPDF. Prova: sorgenti/viaggio/prova_libretto.py */
var GUIDA_PDF=(function(){"use strict";
var W=110,H=220,M=8,L=W-2*M,GIU=204,VE=[31,107,79],SC=[22,66,49],IN=[22,33,27],CR=[253,251,246],CM=[246,239,228],LN=[221,214,200],MU=[84,98,90],TE=[176,72,26];
var IT={ind:"Indice",tocca:"Tocca per andare.",av:"Avanti",ie:"Indietro",cop:"Copertina",apri:"Apri l'indice",di:" di ",seg:"segue",giorno:"Giorno ",zona:"Prima di partire: ",perche:"Perché andarci",storia:"La storia",guarda:"Che cosa guardare",curio:"Curiosità",pratico:"In pratica",ore:"Quel giorno",ing:"Ingresso",dove:"Dove",tempo:"Tempo previsto",att:"Attenzione",sito:"Sito e fonte",mappa:"Il percorso su Google Maps",tav:"A tavola",tavs:"I piatti da cercare nei menu di questa zona. Tocca un piatto per la ricetta.",bere:"Da bere: ",ctrl:"Da controllare",ctrls:"Orari e prezzi cambiano. Prima di partire guarda queste cose, una per una.",ap:"aperto ",ch:"risulta chiuso",nn:"orario da verificare",gra:"gratuito",dv:"da verificare",ff:"Fonti e foto",wiki:"Storia e curiosità: estratti di Wikipedia, licenza CC BY-SA 4.0",voce:"Da Wikipedia, voce ",altro:"Leggi tutto",foto:"Foto",fin:"Itinerario e dati di base: Ach's Places, achplaces.com. I testi «La storia», «Che cosa guardare» e «Curiosità» sono estratti di Wikipedia, che chiunque può modificare: è una fonte secondaria.",luoghi:" luoghi",luogo:" luogo",giorni:" giorni",g1:" giorno",note:"Le tue note",viaggio:"Il viaggio nella guida",orachiuso:"Risulta chiuso quel giorno: controlla prima di andare.",oranota:"Orario non conosciuto: controlla.",prezzo:"Prezzo da verificare.",ebig:"Biglietti e posti: controlla sulla pagina dell'evento.",tavolo:"Prenota un tavolo.",paese:"Il paese"},
 EN={ind:"Contents",tocca:"Tap to go there.",av:"Next",ie:"Back",cop:"Cover",apri:"Open the contents",di:" of ",seg:"continued",giorno:"Day ",zona:"Before you go: ",perche:"Why go",storia:"The history",guarda:"What to look at",curio:"Did you know",pratico:"Practical details",ore:"That day",ing:"Admission",dove:"Where",tempo:"Time needed",att:"Please note",sito:"Source",mappa:"The route on Google Maps",tav:"At the table",tavs:"Dishes to look for on local menus. Tap a dish for the recipe (in Italian).",bere:"To drink: ",ctrl:"To check",ctrls:"Opening times and prices change. Before you leave, check these one by one.",ap:"open ",ch:"appears to be closed",nn:"opening times to be checked",gra:"free",dv:"to be checked",ff:"Sources and photos",wiki:"History and stories: extracts from Wikipedia, CC BY-SA 4.0 licence",voce:"From Wikipedia, article ",altro:"Read more",foto:"Photos",fin:"Itinerary and basic data: Ach's Places, achplaces.com. “The history”, “What to look at” and “Did you know” are extracts from Wikipedia, which anyone can edit: it is a secondary source.",luoghi:" places",luogo:" place",giorni:" days",g1:" day",note:"Your notes",viaggio:"The trip in the guide",orachiuso:"It appears to be closed that day: check before you go.",oranota:"Opening times not known: please check.",prezzo:"Price to be checked.",ebig:"Tickets and seats: check the event page.",tavolo:"Book a table.",paese:"The town"};
var QUI=(document.currentScript&&document.currentScript.src||"").replace(/[^\/]*$/,""),FNT={};
function q(x){return String(x==null?"":x).replace(/\s+/g," ").trim()}
/* i caratteri del PDF hanno le lettere dell'Europa occidentale: le altre perdono il segno (č → c), il resto si toglie */
function puro(s){return q(s).replace(/[\u2010-\u2012\u2212]/g,"-").replace(/[\u2032\u02BC\u02B9]/g,"'").replace(/\u2033/g,'"').replace(/[^\u0020-\u00FF\u0131\u0152\u0153\u2013\u2014\u2018\u2019\u201C\u201D\u2022\u2026\u2039\u203A\u20AC]/g,function(c){return c.normalize("NFD").replace(/[^\u0020-\u007E]/g,"")}).replace(/\(\s*[,;]?\s*\)/g,"").replace(/ +([,.;])/g,"$1").replace(/ {2,}/g," ").trim()}
function pia(s){return q(s).normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim()}
function carattere(n){return FNT[n]||(FNT[n]=fetch(QUI+n+".ttf").then(function(r){if(!r.ok)throw new Error("carattere "+n);return r.arrayBuffer()}).then(function(b){var u=new Uint8Array(b),s="";for(var i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)}).catch(function(e){delete FNT[n];throw e}))}
/* una foto tagliata alla misura della pagina; se la copia grande non si lascia leggere si usa la miniatura della guida */
function foto(f,w,h){function una(u){return new Promise(function(ok){if(!u)return ok(null);var i=new Image(),t=setTimeout(function(){ok(null)},9000);i.crossOrigin="anonymous";i.onload=function(){clearTimeout(t);try{var c=document.createElement("canvas"),k=Math.max(w/i.naturalWidth,h/i.naturalHeight),a=i.naturalWidth*k,b=i.naturalHeight*k;c.width=w;c.height=h;c.getContext("2d").drawImage(i,(w-a)/2,(h-b)*.4,a,b);ok({d:c.toDataURL("image/jpeg",.8),n:i.naturalWidth})}catch(e){ok(null)}};i.onerror=function(){clearTimeout(t);ok(null)};i.src=u})}
  return f?una(f.grande).then(function(x){return x||(f.mini&&f.mini!==f.grande?una(f.mini):null)}):Promise.resolve(null)}

/* ---- Wikipedia ---- */
var GEN=set("di del della dello dei degli delle da de in a al alla ai alle il lo la i gli le l un una e ed con per su sul sulla d san santa santo sant santi ss s antico antica nuovo nuova vecchio vecchia grande storico storica civico civica comunale centro parrocchiale monumentale complesso ex detto detta the of and"),
 TIPO=[set("castello rocca fortezza forte maniero ruderi castel"),set("chiesa pieve basilica cattedrale duomo santuario oratorio cappella concattedrale collegiata tempio abbazia monastero certosa convento eremo badia"),set("battistero"),set("campanile"),set("palazzo villa casa reggia palazzina"),set("museo musei galleria pinacoteca gallerie antiquarium"),set("teatro anfiteatro arena"),set("torre torri"),set("piazza piazzale largo"),set("ponte"),set("porta arco"),set("lago laghi laghetto"),set("parco giardino giardini riserva oasi orto"),set("spiaggia cala baia"),set("borgo centro"),set("grotta grotte"),set("fontana"),set("biblioteca"),set("cascata cascate")];
function set(s){var o={};s.split(" ").forEach(function(x){o[x]=1});return o}
function parole(s){return pia(s).split(" ").filter(function(w){return w})}
function tipi(w){var o=[];TIPO.forEach(function(t,i){if(w.some(function(x){return t[x]}))o.push(i)});return o}
/* stesso luogo? Le parole proprie devono coincidere (tutte quelle del nome più corto) e il tipo non deve contraddirsi: «Palazzo Spada» non è «Galleria Spada» vicina */
function uguale(nome,titolo,comune){var a=parole(nome),b=parole(titolo),k=set(parole(comune).join(" "));
  if(a.join(" ")===b.join(" "))return 3;
  var p=function(w){return w.filter(function(x){return !GEN[x]&&!k[x]&&!TIPO.some(function(t){return t[x]})})},x=p(a),y=p(b),ta=tipi(a),tb=tipi(b),t=!ta.length||!tb.length||ta.some(function(i){return tb.indexOf(i)>=0});
  if(!t)return 0;
  if(!x.length&&!y.length)return ta.length&&tb.length&&a.some(function(w){return b.indexOf(w)>=0&&TIPO.some(function(z){return z[w]})})?1:0;
  if(!x.length||!y.length)return 0;
  var c=x.filter(function(w){return y.indexOf(w)>=0}).length;if(c===x.length&&c===y.length)return 2.5;
  if(c===Math.min(x.length,y.length)&&ta.length&&tb.length&&c/Math.max(x.length,y.length)>=.5)return 2;return 0}
/* Wikipedia è di tutti: due domande insieme al massimo, e se dice «aspetta» si aspetta e si riprova */
var CODA=[],VIVE=0,PAUSA=0,GIA={};/* GIA: le risposte già avute, se la guida si rifà */
function avvia(){while(VIVE<2&&CODA.length){VIVE++;CODA.shift()()}}
function chiedi(lin,p){var u="https://"+lin+".wikipedia.org/w/api.php?origin=*&format=json&formatversion=2&action=query&"+Object.keys(p).map(function(k){return k+"="+encodeURIComponent(p[k])}).join("&");
  function una(n){var c=window.AbortController?new AbortController():null,t=setTimeout(function(){if(c)c.abort()},9000);
    return new Promise(function(ok){setTimeout(ok,Math.max(0,PAUSA-Date.now()))}).then(function(){return fetch(u,c?{signal:c.signal}:{})}).then(function(r){clearTimeout(t);if(r.ok)return r.json();var s=+r.headers.get("retry-after")||0;throw {s:r.status===429||r.status>=500?Math.min(s||2<<n,12):0}}).catch(function(e){clearTimeout(t);var s=e&&e.s!=null?e.s:n<1?1:0;if(!s||n>=4)return {};PAUSA=Date.now()+s*1000;return una(n+1)})}
  if(GIA[u])return Promise.resolve(GIA[u]);return new Promise(function(ok){CODA.push(function(){una(0).then(function(j){VIVE--;avvia();if(j&&j.query)GIA[u]=j.query;ok(j&&j.query||{})})});avvia()})}
var LARGO=/Parchi|Laghi|spiagge|Montagna|Mare|Oasi|Paesaggi|sentieri|riserve/i;
function cerca(nome,comune,punto,raggio){return chiedi("it",{list:"geosearch",gscoord:punto[0]+"|"+punto[1],gsradius:raggio,gslimit:raggio>1000?300:120}).then(function(r){
  var parti=[nome].concat(nome.split(/\s+[–—-]\s+|[:(),]|\s+(?:e|ed|and)\s+/)).map(q).filter(function(x,i,a){return x.length>3&&a.indexOf(x)===i}),m=null;
  (r.geosearch||[]).forEach(function(g){parti.forEach(function(n,i){var v=uguale(n,g.title,comune);if(!v)return;if(i&&v<2.5)return;v-=g.dist/raggio*.6+(i?.3:0);if(v<=.7)return;if(!m||v>m.v)m={v:v,t:g.title}})});return m&&m.t})}
/* taglia alla fine di una frase, saltando le abbreviazioni */
function frasi(s,mx){s=q(s);if(s.length<=mx)return s;var r=/[.!?»”"]\s+(?=[A-ZÀ-Ý«“"0-9])/g,m,f=0;while((m=r.exec(s))&&m.index<mx){if(/(?:^|[\s(])(?:[A-Za-z]|sec|secc|ca|cfr|arch|mons|pag|pp|fig|ss|St|Mr|Dr|Prof|ing|dott|vol|nr|art|a\.C|d\.C|c)\.$/.test(s.slice(0,m.index+1)))continue;f=m.index+1}
  return f>mx*.35?s.slice(0,f):""}
var SEZ={storia:/^(la )?(storia|cenni storici|origini|vicende|fondazione|history|origins|background|historical|foundation)/i,guarda:/^(descrizione|architettura|interno|interni|esterno|esterni|facciata|struttura|opere|collezion|percorso|la chiesa|il castello|il palazzo|description|architecture|interior|exterior|layout|art|collection|works|overview)/i,curio:/(curiosit|leggend|aneddot|miti|folclore|tradizion|legend|trivia|folklore|ghost)/i};
function sezioni(x){var o={intro:""},ora="intro",liv=2,salta=false;String(x||"").split("\n").forEach(function(r){var m=/^(=+)\s*(.*?)\s*=+$/.exec(r.trim());if(m){var n=m[1].length;if(ora&&ora!=="intro"&&n>liv){salta=/\b(nome|etimolog|toponim|etymolog|name|note|bibliograf)/i.test(m[2]);return}ora=null;salta=false;liv=n;for(var k in SEZ)if(!(k in o)&&SEZ[k].test(m[2])&&!/\b(nome|etimolog\w*|toponim\w*|etymology|name)\b/i.test(m[2])){ora=k;o[k]="";break}return}
    if(!ora||salta||!r.trim()||/displaystyle|^\W*$/.test(r)||ora!=="intro"&&r.trim().length<45)return;o[ora]+=(o[ora]?" ":"")+r.trim()});
  Object.keys(o).forEach(function(k){o[k]=puro(o[k].replace(/\[[^\]]{0,30}\]/g,"").replace(/\((?:IPA|AFI|pronuncia)[^)]*\)/gi,"").replace(/\s*\([^()]*\/[^()\/]+\/[^()]*\)/g,""))});return o}
function zona(nome,punto){var T=[nome,nome+" (Italia)"];return chiedi("it",{prop:"coordinates",titles:T.join("|"),redirects:1}).then(function(r){var p=(r.pages||[]).filter(function(x){var c=x.coordinates&&x.coordinates[0];return c&&Math.abs(c.lat-punto[0])<.15&&Math.abs(c.lon-punto[1])<.2})[0];return p?p.title:null})}
function voce(titolo,en){return (en?chiedi("it",{prop:"langlinks",lllang:"en",titles:titolo,redirects:1}).then(function(r){var l=((r.pages||[])[0]||{}).langlinks;return l&&l[0]?l[0].title:null}):Promise.resolve(titolo)).then(function(t){if(!t)return null;
  return chiedi(en?"en":"it",{prop:"extracts",explaintext:1,exsectionformat:"wiki",titles:t,redirects:1}).then(function(r){var p=(r.pages||[])[0];if(!p||!p.extract||/può riferirsi a:|may refer to:/.test(p.extract.slice(0,300)))return null;var s=sezioni(p.extract);s.t=p.title;s.u="https://"+(en?"en":"it")+".wikipedia.org/wiki/"+encodeURIComponent(p.title.replace(/ /g,"_"));return s})})}
/* al massimo quattro domande insieme, e si dice a che punto si è */
function fila(l,n,f){var i=0;function uno(){if(i>=l.length)return Promise.resolve();var k=i++;return f(l[k],k).then(uno,uno)}var o=[];for(var j=0;j<n;j++)o.push(uno());return Promise.all(o)}

function luoghiDi(X){var l=[];X.giorni.forEach(function(g){g.tappe.forEach(function(k){if(k.t==="luogo")l.push(k)})});return l}
/* le foto d'apertura: copertina e «Prima di partire» parlano del comune scelto, quindi mostrano solo un suo luogo (Stefano 31/12/2026 17:47: «Quello non è
   Baunei», c'era il Castello Estense). Senza una foto di lì la copertina prende la più bella del viaggio, «Prima di partire» resta senza */
function fotoZona(X){var F=luoghiDi(X).filter(function(k){return k.foto}).sort(function(a,b){return a.rk-b.rk}),Z=F.filter(function(k){return k.c===X.zona}),V=Z.filter(function(k){return !/^AGEA/.test(k.foto.cred||"")});if(V.length)Z=V;/* le viste dall'alto solo se di lì non c'è una foto vera */return {cop:Z[0]||F[0]||null,zona:Z[1]||Z[0]||null,fine:Z[2]||Z[0]||null}}
/* storia e curiosità di ogni tappa: {id: voce}. Arrivano una per volta, nell'ordine del viaggio: arriva(id, voce o null).
   Chi legge non aspetta (Stefano 29/12/2026 11:13: «quello di Dishes è molto più veloce e stabile»); prima(id) fa passare davanti il capitolo aperto */
var FILA=[];
function prima(id){for(var i=0;i<FILA.length;i++)if(FILA[i].id===id)return FILA.unshift(FILA.splice(i,1)[0])}
function raccogli(X,arriva){var en=!!X.en,WK={},usate={},tutti=luoghiDi(X),mia=FILA=[{id:"_zona",n:X.zona,c:X.zona,q:X.base,solo:1}].concat(tutti);
 function uno(){var k=mia.shift();if(!k)return Promise.resolve();var r=k.r||(LARGO.test(k.sub||"")?5000:450);
  return (k.solo?zona(k.n,k.q):k.q?cerca(k.n,k.c,k.q,r):Promise.resolve(null)).then(function(t){return t?voce(t,en):null}).catch(function(){return null}).then(function(v){
   /* la stessa voce una volta sola: due tappe nello stesso monumento non ripetono lo stesso testo */
   if(v&&usate[v.t])v=null;if(v){usate[v.t]=1;WK[k.id]=v}if(arriva)arriva(k.id,v)}).then(uno)}
 return Promise.all([uno(),uno(),uno()]).then(function(){return WK})}

/* ---- le pagine del PDF ---- */
function crea(X,WK){var en=!!X.en,D=en?EN:IT,FO={},tutti=luoghiDi(X);
 var figure=fila(tutti,4,function(k){return foto(k.foto,900,500).then(function(x){if(x)FO[k.id]=x})}),conFoto=fotoZona(X).cop;
 var cop=conFoto?foto(conFoto.foto,900,980):Promise.resolve(null);
 return Promise.all([carattere("g"),carattere("o"),carattere("b"),cop,figure]).then(function(F){
  var J=window.jspdf.jsPDF,d=new J({unit:"mm",format:[W,H],compress:true,putOnlyUsedFonts:true});
  ["g","o","b"].forEach(function(n,i){d.addFileToVFS(n+".ttf",F[i]);d.addFont(n+".ttf",n,"normal")});
  d.setProperties({title:puro(X.titolo)+" - Ach's Places",author:"Ach's Places",creator:"achplaces.com"});try{d.setLanguage(en?"en-GB":"it")}catch(e){/* muto: la lingua del PDF è un di più */}
  var y=0,VAI={},poi=[],capo="",fonti=[],cred=[];
  function col(c){d.setTextColor(c[0],c[1],c[2])}function pie(c){d.setFillColor(c[0],c[1],c[2])}function trat(c,w){d.setDrawColor(c[0],c[1],c[2]);d.setLineWidth(w||.25)}
  function car(f,s){d.setFont(f,"normal");d.setFontSize(s)}
  function righe(t,f,s,w){car(f,s);return d.splitTextToSize(puro(t),w)}
  function alt(s,k){return s*.3528*(k||1.42)}
  function nuova(){d.addPage([W,H]);pie(CR);d.rect(0,0,W,H,"F");y=18}
  /* testo che va a pagina nuova da solo; mai una riga sola in fondo */
  function scrivi(t,f,s,c,o){o=o||{};var x=M+(o.x||0),a=alt(s,o.k),l=righe(t,f,s,o.w||L-(o.x||0));l.forEach(function(z,i){if(y+a*(i===0&&l.length>1?2:1)>GIU-2){nuova();continua();car(f,s)}car(f,s);col(c);d.text(z,x,y+s*.3528*.95);if(o.u)d.link(x,y,d.getTextWidth(z),a,{url:o.u});y+=a});return l.length}
  function continua(){if(!capo)return;car("b",10.5);col(MU);var z=righe(capo+" · "+D.seg,"b",10.5,L)[0];d.text(z,M,y+3);y+=8}
  function titolo(t,s){var k=s||25;while(k>16&&righe(t,"g",k,L).length>3)k-=1;scrivi(t,"g",k,VE,{k:1.12});y+=2.5}
  function blocco(t,x,o){if(!x)return;if(y+26>GIU){nuova();continua()}scrivi(t,"b",13,VE);y+=.6;scrivi(x,"o",13,IN,o);y+=4}
  function filo(){trat(LN,.3);d.line(M,y,M+L,y)}
  function data(t,v,u,c){if(!v)return;var l=righe(v,"o",12,L-33).length;if(y+l*alt(12)+3>GIU-1){nuova();continua()}filo();y+=1.8;var y0=y;car("b",11);col(MU);d.text(t,M,y+4.2);scrivi(v,"o",12,c||(u?VE:IN),{x:33,u:u});y=Math.max(y,y0+5)+1.4}
  /* le righe pratiche di una tappa e quanto sono alte: stanno sempre tutte insieme */
  function pratiche(k){return [[D.ore,k.chiuso?D.ch:k.ore?D.ap+k.ore:D.nn,0,k.chiuso?TE:0],[D.ing,k.gratis?D.gra:k.prezzo||D.dv],[D.tempo,k.durata],[D.dove,k.dove],[D.att,k.nota,0,TE],[D.sito,k.fonte&&k.fonte[0],k.fonte&&k.fonte[1]]].filter(function(z){return z[1]})}
  function misura(t,f,s,w){return t?righe(t,f,s,w||L).length*alt(s):0}
  function altePrat(P){return P.reduce(function(a,z){return a+Math.max(5,misura(z[1],"o",12,L-33))+3.300},alt(13)+2)}
  function wiki(v){if(!v)return;scrivi(D.voce+(en?"“"+v.t+"”":"«"+v.t+"»")+". "+D.altro,"o",10,VE,{u:v.u});y+=3}
  /* copertina */
  pie(VE);d.rect(0,0,W,H,"F");if(F[3])d.addImage(F[3].d,"JPEG",0,0,W,W*980/900,"cop","FAST");var yc=W*980/900;pie(VE);d.rect(0,yc,W,H-yc,"F");
  pie(VE);d.roundedRect(M,M,38,10,5,5,"F");car("g",13);col([255,255,255]);d.text("Ach's Places",M+19,M+6.6,{align:"center"});
  var st=34;while(st>18&&(righe(X.titolo,"g",st,L).length*alt(st,1.08)>44))st--;y=yc+7;car("g",st);col([255,255,255]);righe(X.titolo,"g",st,L).forEach(function(z){d.text(z,M,y+st*.3528*.95);y+=alt(st,1.08)});y+=3;
  car("o",14);col([214,235,224]);righe(X.date.charAt(0).toUpperCase()+X.date.slice(1)+". "+tutti.length+(tutti.length===1?D.luogo:D.luoghi)+".","o",14,L).forEach(function(z){d.text(z,M,y+4.700);y+=alt(14)});
  pie(CR);d.roundedRect(M,H-24,L,14,4,4,"F");car("b",15);col(VE);d.text(D.apri,W/2,H-15.300,{align:"center"});poi.push([1,M,H-24,L,14,"ind"]);
  /* indice: si riempie alla fine */
  nuova();var pInd=2,voci=[];X.giorni.forEach(function(g,i){voci.push({g:i,t:D.giorno+(i+1)+", "+g.data,k:"g"+i});g.tappe.forEach(function(k){if(k.t==="luogo")voci.push({t:k.n,k:k.id,n:k.num,ora:k.ora})})});
  var z=WK._zona,conZona=!!(z||X.lede||X.temi);if(conZona)voci.unshift({t:D.zona+X.zona,k:"zona"});if(X.piatti.length)voci.push({t:D.tav,k:"tav"});voci.push({t:D.ctrl,k:"ctrl"});voci.push({t:D.ff,k:"ff"});
  var per=16,nInd=Math.ceil(voci.length/per);for(var z1=1;z1<nInd;z1++)nuova();
  /* la zona */
  if(conZona){nuova();VAI.zona=d.getNumberOfPages();capo="";titolo(X.zona);capo=X.zona;if(X.lede)scrivi(X.lede,"o",14.500,IN);y+=X.lede?4:0;
  if(z){if(z.intro&&!X.lede){scrivi(frasi(z.intro,650),"o",13,IN);y+=4}blocco(D.storia,frasi(z.storia||"",1300));blocco(D.curio,frasi(z.curio||"",700));wiki(z);fonti.push(z)}
  if(X.temi)blocco(en?"Your themes":"I tuoi temi",X.temi)}
  /* i giorni */
  X.giorni.forEach(function(g,i){nuova();VAI["g"+i]=d.getNumberOfPages();capo="";scrivi(D.giorno+(i+1),"b",13,MU);titolo(g.data.charAt(0).toUpperCase()+g.data.slice(1),24);capo=D.giorno+(i+1);if(g.tempi)scrivi(g.tempi,"o",12.500,MU);y+=3;/* il percorso sta in cima: mai un tasto da solo a pagina nuova */if(g.mappa){trat(VE,.4);pie([255,255,255]);d.roundedRect(M,y,L,11,3,3,"FD");car("b",12.500);col(VE);d.text(D.mappa,W/2,y+7,{align:"center"});d.link(M,y,L,11,{url:g.mappa});y+=15}
   g.tappe.forEach(function(k){var ln=righe(k.n,"b",13.500,L-31),so=[k.cibo||"",k.sotto||""].filter(Boolean).join(", "),ls=so?righe(so,"o",11,L-31):[],h=ln.length*alt(13.500,1.25)+ls.length*alt(11,1.3)+4.500;if(y+h>GIU-2){nuova();continua()}
     filo();car("b",13);col(VE);d.text(k.ora,M,y+6.300);if(k.num){pie(VE);d.circle(M+21.500,y+4.900,3.400,"F");col([255,255,255]);car("b",10.500);d.text(String(k.num),M+21.500,y+6.200,{align:"center"})}
     var yy=y+2;ln.forEach(function(s){car("b",13.500);col(IN);d.text(s,M+28,yy+4.300);yy+=alt(13.500,1.25)});ls.forEach(function(s){car("o",11);col(MU);d.text(s,M+28,yy+3.700);yy+=alt(11,1.3)});
     if(k.t==="luogo")poi.push([d.getNumberOfPages(),M,y,L,h,k.id]);else if(k.u)d.link(M,y,L,h,{url:k.u});y+=h});
   if(!g.tappe.length)scrivi(en?"A free day.":"Giornata libera.","o",13,IN);filo();y+=4;
   /* una tappa: foto, nome, perché, storia, che cosa guardare, curiosità, dati pratici */
   g.tappe.forEach(function(k){if(k.t!=="luogo")return;nuova();VAI[k.id]=d.getNumberOfPages();capo="";var f=FO[k.id],v=WK[k.id];
     /* se il testo è corto, la foto si abbassa quanto basta perché la tappa stia in una pagina sola */
     var PR=pratiche(k),hp=altePrat(PR),pq=k.perche&&k.perche!==k.desc?k.perche:"",ha=0;
     if(f){if(f.n>=320){ha=W*500/900;if(!v){var st2=23;while(st2>16&&righe(k.n,"g",st2,L).length>3)st2--;var hc=alt(11.500)+righe(k.n,"g",st2,L).length*alt(st2,1.12)+2.500+(k.desc?misura(k.desc,"o",14)+4:0)+(pq?alt(13)+.6+misura(pq,"o",13)+4:0)+hp+3;ha=Math.max(30,Math.min(ha,GIU-21-hc))}
        d.saveGraphicsState();d.rect(0,15,W,ha,null);d.clip();d.discardPath();d.addImage(f.d,"JPEG",0,15-(W*500/900-ha)/2,W,W*500/900,k.id,"FAST");d.restoreGraphicsState();y=15+ha+6}else{d.addImage(f.d,"JPEG",M,16,50,50*500/900,k.id,"FAST");y=16+50*500/900+6}if(k.foto.cred)cred.push([k.n,k.foto.cred,k.foto.pag])}
     scrivi(D.giorno+(i+1)+", "+(en?"at ":"ore ")+k.ora,"b",11.500,MU);titolo(k.n,23);capo=k.n;
     if(k.desc)scrivi(k.desc,"o",14,IN);y+=k.desc?4:0;if(k.desc||!v)blocco(D.perche,pq);
     if(v){var in2=k.desc&&v.storia?"":frasi(v.intro||"",420);if(in2){if(k.desc)blocco(D.storia,in2);else{scrivi(in2,"o",14,IN);y+=4}}if(!k.desc)blocco(D.perche,pq);blocco(D.storia,frasi(v.storia||"",900));blocco(D.guarda,frasi(v.guarda||"",700));blocco(D.curio,frasi(v.curio||"",500));if(v.storia||v.guarda||v.curio||in2){wiki(v);fonti.push(v)}}
     if(y+hp>GIU){nuova();continua()}scrivi(D.pratico,"b",13,VE);y+=1;PR.forEach(function(z){data(z[0],z[1],z[2],z[3])});filo()})});
  /* a tavola */
  if(X.piatti.length){nuova();VAI.tav=d.getNumberOfPages();capo="";titolo(D.tav);capo=D.tav;scrivi(D.tavs,"o",12.500,MU);y+=4;X.piatti.forEach(function(p){if(y+22>GIU){nuova();continua()}scrivi(p.n,"b",14,VE,{u:p.u});if(p.desc)scrivi(frasi(p.desc,260)||p.desc,"o",12.500,IN);if(p.vino)scrivi(D.bere+p.vino,"o",12,MU);y+=4})}
  /* da controllare: caselle da spuntare */
  nuova();VAI.ctrl=d.getNumberOfPages();capo="";titolo(D.ctrl);capo=D.ctrl;scrivi(D.ctrls,"o",12.500,MU);y+=4;
  X.giorni.forEach(function(g,i){g.tappe.forEach(function(k){var c=k.t==="luogo"?[k.chiuso?D.orachiuso:k.ore?"":D.oranota,!k.gratis&&!k.prezzo?D.prezzo:"",k.nota||""].filter(Boolean).join(" "):k.t==="evento"?D.ebig:D.tavolo;if(!c)return;
    var h=righe(k.n,"b",12.500,L-9).length*alt(12.500)+righe(c,"o",11.500,L-9).length*alt(11.500)+3;if(y+h>GIU-1){nuova();continua()}trat(VE,.45);pie([255,255,255]);d.roundedRect(M,y+.6,5,5,1,1,"FD");scrivi(k.n+" ("+D.giorno.toLowerCase()+(i+1)+")","b",12.500,IN,{x:9,u:k.t==="luogo"?k.fonte&&k.fonte[1]:k.u});scrivi(c,"o",11.500,MU,{x:9});y+=3})});
  if(y+50<GIU){y+=2;scrivi(D.note,"b",13,VE);trat(LN,.3);for(var r=y+9;r<GIU-3;r+=9)d.line(M,r,M+L,r)}
  /* fonti e foto */
  nuova();VAI.ff=d.getNumberOfPages();capo="";titolo(D.ff);capo=D.ff;scrivi(D.fin,"o",12,IN);y+=3;scrivi(D.viaggio+": achplaces.com","b",12,VE,{u:X.url});y+=4;
  if(fonti.length){scrivi(D.wiki,"b",11.500,VE,{u:"https://creativecommons.org/licenses/by-sa/4.0/deed."+(en?"en":"it")});fonti.forEach(function(v){scrivi(v.t,"o",11,MU,{u:v.u})});y+=4}
  if(cred.length){scrivi(D.foto,"b",11.500,VE);cred.forEach(function(c){scrivi(c[0]+": "+c[1],"o",10,MU,{u:/^https?:/.test(c[2])?c[2]:""})})}
  /* indice, tasti in fondo, segnalibri */
  var N=d.getNumberOfPages();for(var a=0;a<nInd;a++){d.setPage(pInd+a);y=18;if(!a){titolo(D.ind);scrivi(D.tocca,"o",12.500,MU);y+=2}var fe=voci.slice(a*per,(a+1)*per),ah=Math.min(11,(GIU-2-y)/fe.length);
   fe.forEach(function(v){var p=VAI[v.k];if(v.g!=null||!v.n){car("b",13.500);col(VE)}else{pie(VE);d.circle(M+4,y+ah/2,3.300,"F");col([255,255,255]);car("b",10);d.text(String(v.n),M+4,y+ah/2+1.250,{align:"center"});car("o",13);col(IN)}
    var x=v.n?M+10:M,l=righe(v.t,v.n?"o":"b",v.n?13:13.500,L-(v.n?21:11));d.text(l[0]+(l.length>1?"…":""),x,y+ah/2+1.600);car("o",11);col(MU);d.text(String(p),M+L,y+ah/2+1.500,{align:"right"});d.link(M,y,L,ah,{pageNumber:p,magFactor:"Fit"});y+=ah;filo()})}
  function tasto(x,t,p,pieno){var w=L/3-1.400;trat(pieno?VE:LN,.3);pie(pieno?VE:[255,255,255]);d.roundedRect(x,GIU+2,w,11,3,3,"FD");col(pieno?[255,255,255]:VE);car("b",12.500);d.text(t,x+w/2,GIU+9,{align:"center"});d.link(x,GIU+2,w,11,{pageNumber:p,magFactor:"Fit"})}
  for(var n=2;n<=N;n++){d.setPage(n);car("g",11.500);col(VE);d.text("Ach's Places",M,10.500);car("o",11);col(MU);d.text(n+D.di+N,M+L,10.500,{align:"right"});tasto(M,"‹ "+D.ie,n-1);if(n>pInd+nInd-1)tasto(M+L/3+.7,D.ind,pInd);tasto(M+2*L/3+1.400,n<N?D.av+" ›":D.cop,n<N?n+1:1,1)}
  poi.forEach(function(v){d.setPage(v[0]);d.link(v[1],v[2],v[3],v[4],{pageNumber:v[5]==="ind"?pInd:VAI[v[5]],magFactor:"Fit"})});
  voci.forEach(function(v){d.outline.add(null,puro(v.t),{pageNumber:VAI[v.k]})});d.conta={pagine:N,voci:fonti.length,luoghi:tutti.length,foto:Object.keys(FO).length};return d})}
return {raccogli:raccogli,prima:prima,crea:crea,fotoZona:fotoZona,luoghi:luoghiDi,parole:function(en){return en?EN:IT},uguale:uguale,frasi:frasi,sezioni:sezioni}})();
