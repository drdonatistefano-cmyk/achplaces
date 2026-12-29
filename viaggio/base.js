/* Organizza il viaggio: dati, modulo, tasti, strade (25/12/2026; aspetto «Casa» scelto da Stefano: «ok 1 e completa bene»).
   Il calcolo è in motore.js, il disegno in vista.js, le frasi inglesi in inglese.js. I tasti hanno data-az="nome" data-v="valore".
   Gli altri prototipi (tavola, sfoglia) sono nel ramo claude/places-viaggio-prototipi. */
var V=(function(){
"use strict";
/* lingua: la stessa scelta della guida (?lang=, scelta salvata, lingua del telefono) */
var EN=(function(){var q=/[?&]lang=(it|en)\b/.exec(location.search),l=q&&q[1];try{if(l)localStorage.setItem("lang",l);else l=localStorage.getItem("lang")}catch(e){}
  if(l!=="it"&&l!=="en"){if(navigator.webdriver||/bot|crawl|spider|lighthouse/i.test(navigator.userAgent))return false;return !(navigator.languages||[navigator.language||"it"]).some(function(x){return /^it\b/i.test(x)})}return l==="en"})();
function t(x,p){return VIAGGIO.frase(EN&&INGLESE[x]||x,p||{})}
VIAGGIO.t=t;if(EN)document.documentElement.lang="en";
var M=VIAGGIO,$=function(s,r){return (r||document).querySelector(s)},T=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var GG=EN?["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]:["domenica","lunedì","martedì","mercoledì","giovedì","venerdì","sabato"],MM=EN?["January","February","March","April","May","June","July","August","September","October","November","December"]:["gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"];
var d0=new Date(),oggi=d0.getFullYear()+"-"+("0"+(d0.getMonth()+1)).slice(-2)+"-"+("0"+d0.getDate()).slice(-2);
var V={EN:EN,pia:function(x){return pia(x)},t:t,M:M,$:$,T:T,S:{c:"",d:M.piu(oggi,1),g:"2",m:"",r:"giusto",i:[],k:"",tp:[],gd:[]},G:null,D:null,O:null,q:0,din:null,scheda:"luoghi",IDX:null,vista:null,az:{}};
var S=V.S,LISTE={i:1,tp:1,gd:1},FILE={},FOTO={},TESTI={},VERE={},CHIESTI={},ultima=0,memoria={},E={via:{},tavole:{}},MEZZO=false;
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function pia(s){return s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim()}
V.esc=esc;
/* i tondini delle guide, gli stessi dei siti (Stefano 25/12: eventi, ristoranti e ricette con la connotazione dei siti), senza anello perché qui sono piccoli */
var TG={places:["#2f7a5c","20 17","M50 86C50 86 24 58 24 40a26 26 0 0 1 52 0C76 58 50 86 50 86ZM50 36v8"],events:["#3d5f7d","20 20","M18 30h64v12a8 8 0 0 0 0 16v12H18V58a8 8 0 0 0 0-16ZM60 32v6M60 47v6M60 62v6"],dinners:["#8a6d1f","20 20","M34 22v18c0 6 4 9 9 9s9-3 9-9V22M43 22v56M66 78V22c-7 6-10 16-10 28h10"],dishes:["#a4462b","20 22","M30 62C14 60 10 40 24 34 24 20 40 14 50 22 60 14 76 20 76 34 90 40 86 60 70 62M30 62V80H70V62M30 71H70"]};
V.tg=function(g){var x=TG[g];return '<svg class="tg" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="49" fill="'+x[0]+'"/><path transform="translate('+x[1]+') scale(.6)" d="'+x[2]+'" fill="none" stroke="#f6efe4" stroke-width="8.500" stroke-linecap="round" stroke-linejoin="round"/></svg>'};
/* il sigillo intero (anello e centro chiaro, come nelle testate dei siti) e la firma: sigillo, nome della guida e che cosa porta qui */
V.sig=function(g){var x=TG[g];return '<svg class="sig" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="48" fill="'+x[0]+'"/><circle cx="50" cy="50" r="42.500" fill="none" stroke="#f6efe4" stroke-width="1.800"/><circle cx="50" cy="50" r="34" fill="#f6efe4"/><path transform="translate('+(g==="places"?"27.500 25":"28 "+(g==="dishes"?"29":"28"))+') scale(.44)" d="'+x[2]+'" fill="none" stroke="'+x[0]+'" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg>'};
V.NOMI={places:["Ach's Places","I luoghi da vedere","https://achplaces.com/"],dinners:["Ach's Dinners","I ristoranti delle guide","https://achdinners.com/"],dishes:["Ach's Dishes","Le ricette del posto","https://achdishes.com/"],events:["Ach's Events","Gli eventi, giorno per giorno","https://achevents.com/"]};
V.firma=function(g,link,sotto){var n=V.NOMI[g];return '<a class="firma" style="--g:'+TG[g][0]+'" href="'+esc(link||n[2])+'" target="_blank" rel="noopener">'+V.sig(g)+"<span><b>"+n[0]+"</b><small>"+(sotto||t(n[1]))+"</small></span></a>"};
V.guide=function(cl){return '<div class="guide '+(cl||"")+'">'+["places","dinners","dishes","events"].map(function(g){return V.firma(g)}).join("")+"</div>"};
V.guida=function(x){return x.t==="evento"?"events":x.t==="locale"?"dinners":"places"};V.web=function(u){return /^https?:\/\//.test(u||"")?esc(u):""};
V.data=function(g,breve){var s=GG[M.settimana(g)],m=MM[+g.slice(5,7)-1];return (breve?s.slice(0,3):s)+" "+(+g.slice(8))+(breve===2?"":" "+(breve?m.slice(0,3):m))};
V.minuti=function(m){return m<60?m+" min":(m/60|0)+" h"+(m%60?" "+m%60:"")};
V.dist=function(k){return k<.95?Math.max(50,Math.round(k*20)*50)+" m":(k<10&&k%1?V.num(k):Math.round(k))+" km"};
V.num=function(k){return EN?k.toFixed(1):k.toFixed(1).replace(".",",")};
V.strada=function(s){return s.m<1?t("lì accanto"):t(s.piedi?"{m} a piedi":"{m} in auto",{m:V.minuti(s.m)})+", "+V.dist(s.k)};
V.testo=function(p){return EN&&TESTI[p.id]&&TESTI[p.id][0]||p.perche};V.nota=function(p){return EN&&TESTI[p.id]&&TESTI[p.id][1]||p.nota};
V.comune=function(s){return V.IDX&&V.IDX.comuni.find(function(c){return c[2]===s})};
V.detto=function(x,annulla){var e=$("#detto")||document.body.appendChild(Object.assign(document.createElement("div"),{id:"detto"}));e.setAttribute("role","status");e.textContent=x;if(annulla&&PRIMA){var k=document.createElement("button");k.type="button";k.dataset.az="annulla";k.textContent=t("Annulla");e.appendChild(k)}
  var su=[].slice.call(document.querySelectorAll("dialog[open]")).pop()||document.body;if(e.parentNode!==su)su.appendChild(e);e.hidden=false;clearTimeout(V.detto.t);V.detto.t=setTimeout(function(){e.hidden=true},annulla?7000:3000)};

/* ---- foto: la copia da 500 px di Commons (come Scorri), se non arriva la miniatura della guida ---- */
V.foto=function(p){var f=FOTO[p.id],mini=p.foto?"../f/"+encodeURIComponent(p.foto===3?p.id.split("--")[1]:p.id)+".webp":"";
  if(!p.foto)return null;return {mini:mini,grande:f?(f[0]?"https://upload.wikimedia.org/wikipedia/commons/thumb/"+f[0]:"../g/"+encodeURIComponent(p.id)+".webp"):mini,credito:f?f[1]:"",pagina:f?f[2]:""}};
V.img=function(p,cl,pigra){var f=V.foto(p);return f?'<img class="'+(cl||"")+'" src="'+esc(f.grande)+'" data-mini="'+esc(f.mini)+'" alt=""'+(pigra===false?"":' loading="lazy"')+' referrerpolicy="no-referrer-when-downgrade">':""};
V.credito=function(p){var f=V.foto(p);return f&&f.credito?'<a class="cred" href="'+V.web(f.pagina)+'" target="_blank" rel="noopener">'+t("Foto")+": "+esc(f.credito)+"</a>":""};
document.addEventListener("error",function(e){var i=e.target;if(i.tagName==="IMG"&&i.dataset.mini&&i.src.indexOf(i.dataset.mini.slice(6))<0){i.src=i.dataset.mini}},true);

/* ---- premi delle guide ---- */
V.PREMI=[["MICH_3","★★★ Michelin","mi"],["MICH_2","★★ Michelin","mi"],["MICH_1","★ Michelin","mi"],["MICH_BIB","Bib Gourmand","mi"],["SF_CH","Chiocciola Slow Food","sf"],["GR_3F","Tre Forchette","gr"],["GR_3G","Tre Gamberi","gr"],["GR_3S","Tre Spicchi","gr"],["GR_3B","Tre Bottiglie","gr"],["ESP_5","5 cappelli L'Espresso","es"],["ESP_4","4 cappelli L'Espresso","es"],["ESP_3","3 cappelli L'Espresso","es"],["W50","World's 50 Best","al"],["TOP50PIZZA","50 Top Pizza","al"],["TOP50TR","50 Top Trattorie","al"],["TOP50GR","50 Top Italy","al"],["TCI_3","Tre Medaglie Touring","al"],["FAL","Falstaff","al"],["GOL_CR","Corona del Golosario","al"],["GR_2F","Due Forchette","gr"],["GR_2G","Due Gamberi","gr"],["GR_2S","Due Spicchi","gr"],["GR_1F","Una Forchetta","gr"],["GR_1G","Un Gambero","gr"],["GR_1S","Uno Spicchio","gr"],["GR_1B","Una Bottiglia","gr"],["GR_PIZZA_ANNO","Pizza dell'anno","gr"],["SF_SEG","Osterie d'Italia","sf"],["IDG","Identità Golose","al"],["ERT","Emilia-Romagna a Tavola","al"],["ESP","L'Espresso","es"],["GOL_R","Il Golosario","al"],["MICH_SEL","Guida Michelin","mi"],["GR_PREMIO","Premio Gambero Rosso","gr"],["GR_GUIDA","Guida Gambero Rosso","gr"]];
V.premi=function(r,n){var l=V.PREMI.filter(function(p){return r.gu.indexOf(p[0])>=0});if(!l.length)return r.art?'<span class="pr al">'+t("Citato dalla stampa")+"</span>":"";return l.slice(0,n||9).map(function(p){return '<span class="pr '+p[2]+'">'+esc(t(p[1]+(p[2]==="gr"&&!/Gambero Rosso/.test(p[1])?" Gambero Rosso":"")))+"</span>"}).join("")};
V.tipo=function(r){return [r.st&&r.st!=="Sul mare"?t(r.st):"",r.cu&&!(r.cu==="Pizzeria"&&r.st)?(EN?t(r.cu):r.cu.toLowerCase()):""].filter(Boolean).join(", ").replace(/^./,function(c){return c.toUpperCase()})||t("Ristorante")};
V.pagDin=function(r){return "https://achdinners.com/"+(r.pag?"locale/"+r.pag+"/":"provincia/"+r.pv.toLowerCase()+"/")};
V.pagDis=function(p){return "https://achdishes.com/r/"+encodeURIComponent(p.pag)+".html"};
V.pagLuogo=function(p){return "../scorri/#luogo-"+encodeURIComponent(p.id)};
V.ore=function(o){return o&&o.length?o.map(function(f){return M.hhmm(f[0])+"-"+M.hhmm(f[1])}).join(" "+t("e")+" "):""};
/* 27/12/2026: chi vende biglietti e visite in collaborazione con la guida (GetYourGuide, Tiqets, TicketOne): il link porta il nostro codice, come nella
   guida, e si vede che è un partner. Gli stessi numeri di sorgenti/build.py (AFF) */
V.partner=function(u){var h=(/^https:\/\/(?:www\.)?([^\/?#]+)/.exec(u||"")||[])[1]||"",m={"tiqets.com":[12427,"Tiqets"],"ticketone.it":[9567,"TicketOne"]}[h];
  if(/^getyourguide\./.test(h))return {u:/[?&]partner_id=/.test(u)?u:u+(u.indexOf("?")<0?"?":"&")+"partner_id=Y9VWGXI&utm_medium=online_publisher",n:"GetYourGuide",h:h};
  if(m)return {u:"https://www.awin1.com/cread.php?awinmid="+m[0]+"&awinaffid=3146807&ued="+encodeURIComponent(u),n:m[1],h:h};
  if(h==="awin1.com"){var d=/[?&]ued=([^&]+)/.exec(u),x=d&&V.partner(decodeURIComponent(d[1]));return x?{u:u,n:x.n,h:x.h}:null}return null};
V.genere=function(e){return t({s:"Spettacolo",m:"Mostra",v:"Visita guidata"}[e.tipo])};
V.quando=function(e){return (/\d/.test(e.ora)&&e.tipo!=="m"?t("ore {o}",{o:e.ora}):"")+(e.dal!==e.al?(/\d/.test(e.ora)&&e.tipo!=="m"?", ":"")+t("fino al {d}",{d:(+e.al.slice(8))+" "+MM[+e.al.slice(5,7)-1]}):"")||t("quel giorno")};
/* gli eventi del giorno, in città e certi per primi, spettacoli e mostre alternati */
V.eventi=function(g,n){var inc=0,l=g.eventi.filter(function(x){return x.certo||++inc<3}),s=l.filter(function(x){return x.e.tipo==="s"}),m=l.filter(function(x){return x.e.tipo!=="s"}),r=[];while(r.length<n&&(s.length||m.length)){if(s.length)r.push(s.shift());if(m.length)r.push(m.shift())}return r.slice(0,n).sort(function(a,b){return b.certo-a.certo})};

/* ---- il modulo: lo stesso per tutti, ogni vista lo veste ---- */
function scelta(k,l,et){return '<fieldset><legend>'+t(et)+'</legend><div class="scelte">'+l.map(function(x){return '<button type="button" data-k="'+k+'" data-v="'+x[0]+'" aria-pressed="'+(LISTE[k]?S[k].indexOf(k==="i"?+x[0]:x[0])>=0:S[k]===x[0])+'">'+t(x[1])+"</button>"}).join("")+"</div></fieldset>"}
V.TIPI=[["trattoria","Trattorie"],["ristorante","Ristoranti"],["alta","Alta cucina"],["pizzeria","Pizzerie"],["pesce","Pesce"],["mondo","Dal mondo"]];
V.GUIDE=[["michelin","Michelin"],["slowfood","Slow Food"],["gambero","Gambero Rosso"],["espresso","L'Espresso"],["top50","50 Top"],["golosario","Golosario"],["altre","Altre"]];
V.raggi=function(){var l=M.DOVE[S.m||"p"].map(String);if(l.indexOf(S.k)<0)S.k=l[1];return l.map(function(v){return [v,V.dist(+v)]})};
V.modulo=function(){var c=V.comune(S.c);return '<form id="modulo" autocomplete="off"><div class="dove"><label for="citta">'+t("Dove")+'</label><input id="citta" type="text" role="combobox" aria-expanded="false" aria-controls="sugg" placeholder="'+t("Una città o un paese")+'" value="'+(c?esc(c[0]+" ("+c[1]+")"):"")+'"><div id="sugg" role="listbox" hidden></div><button type="button" class="vicino" data-az="vicino">'+t("Parti da vicino a me")+'</button></div>'+
  '<div class="giorno"><label for="data">'+t("Da che giorno")+'</label><input id="data" type="date" min="'+oggi+'" value="'+S.d+'"></div>'+scelta("g",[["1","1 giorno"],["2","2 giorni"],["3","3 giorni"],["4","4 giorni"],["5","5 giorni"],["6","6 giorni"],["7","7 giorni"]],"Quanto")+scelta("m",[["p","A piedi"],["a","In auto"]],"Come ti muovi")+scelta("r",[["calmo","Calmo"],["giusto","Giusto"],["pieno","Pieno"]],"Ritmo")+scelta("i",[["0","Monumenti"],["1","Musei"],["2","Chiese"],["3","Natura"],["4","Tradizioni"]],"Che cosa ti piace")+scelta("k",V.raggi(),"Quanto lontano per mangiare")+scelta("tp",V.TIPI,"Che locale")+scelta("gd",V.GUIDE,"Segnalato da")+'<button class="vai" type="submit"'+(S.c?"":" disabled")+">"+t("Crea il viaggio")+"</button></form>"};
V.MAXG=7;/* giorni al massimo: uguale in imposta/cuore.js */
V.titolo=function(c){return S.n||t(["Un giorno a {c}","Due giorni a {c}","Tre giorni a {c}","Quattro giorni a {c}","Cinque giorni a {c}","Sei giorni a {c}","Sette giorni a {c}"][V.O.giorni-1],{c:c})};
V.riassunto=function(){var c=V.comune(S.c);return c?[S.n||c[0],V.data(S.d,1)+(S.g==="1"?"":", "+t("{n} giorni",{n:S.g})),t(S.m==="a"?"in auto":"a piedi")]:[t("Dove andiamo?"),t("Quando"),t("Come")]};
function prendi(slug){var c=V.comune(slug);if(!c)return false;S.c=slug;if(!MEZZO)S.m=c[5]>=8?"p":"a";return true}
document.addEventListener("input",function(ev){if(ev.target.id!=="citta")return;S.c="";var q=pia(ev.target.value),e=$("#sugg");$("#modulo .vai").disabled=true;if(q.length<2||!V.IDX){e.hidden=true;return}
  var l=V.IDX.comuni.map(function(c){var n=pia(c[0]),p=n.indexOf(q);return p<0||(p>0&&n[p-1]!==" ")?null:[(p?1e4:0)+(n===q?-1e4:0)-c[5],c]}).filter(Boolean).sort(function(a,b){return a[0]-b[0]}).slice(0,5);
  e.innerHTML=l.length?l.map(function(x){return '<button type="button" role="option" data-az="comune" data-v="'+x[1][2]+'"><span>'+esc(x[1][0])+" ("+x[1][1]+")</span><small>"+x[1][5]+" "+t(x[1][5]===1?"luogo":"luoghi")+"</small></button>"}).join(""):'<button type="button" disabled>'+t("Nessun comune con questo nome")+"</button>";e.hidden=false;ev.target.setAttribute("aria-expanded","true")});
document.addEventListener("keydown",function(e){if(e.target.id==="citta"&&e.key==="Enter"){var b=$("#sugg [data-v]");if(b&&!$("#sugg").hidden){e.preventDefault();b.click()}}});
document.addEventListener("change",function(e){if(e.target.id==="data"&&e.target.value)S.d=e.target.value});
document.addEventListener("submit",function(e){if(e.target.id!=="modulo")return;e.preventDefault();if(!S.c)return;E={via:{},tavole:{}};libero();V.q=0;V.crea(true)});
/* un viaggio arrivato dalla pagina «imposta»: n titolo, b un paese base per giorno, s riserve per i luoghi chiusi quel giorno, z le scelte per tornarci */
function libero(){S.tm=null;V.TM=null;S.n="";S.b=null;S.s=null;S.z=""}libero();
function basi(){return S.b&&S.b.map(function(x){var c=V.comune(x);return c?{base:[c[3],c[4]],nome:c[0],pv:c[1]}:null})}
function chiusi(){if(!S.s)return;var messi={},quante=E.fissi.map(function(l){return l.length});/* una riserva entra una volta sola in tutto il viaggio */E.fissi.forEach(function(l){l.forEach(function(id){messi[id]=1})});function prossima(r){while(r.length){var c=r.shift();if(!messi[c]){messi[c]=1;return c}}return null}E.fissi.forEach(function(l,i){var g=M.piu(S.d,i),r=(S.s[i]||[]).filter(function(id){var p=V.D.id[id];return p&&!M.chiuso(p,g)});E.fissi[i]=l.map(function(id){var p=V.D.id[id];if(p&&p.t==="luogo"&&M.chiuso(p,g))return prossima(r);return p?id:null}).filter(Boolean)});E.fissi=M.allaLuce(V.D,V.O,E.fissi,S.s,quante);S.s=null;E.prop=E.fissi.map(function(l){return l.slice()})}
function rifaiModulo(){var f=$("#modulo");if(f){var y=f.parentNode.scrollTop;f.outerHTML=V.modulo();$("#modulo").parentNode.scrollTop=y}}
document.addEventListener("click",function(ev){var b=ev.target.closest("[data-k]");
  if(b){var k=b.dataset.k,v=b.dataset.v;if(LISTE[k]){v=k==="i"?+v:v;var p=S[k].indexOf(v);if(p<0)S[k].push(v);else S[k].splice(p,1)}else{S[k]=v;if(k==="m")MEZZO=true}
    if(b.closest("#modulo"))return rifaiModulo();O.aggiorna();return}
  b=ev.target.closest("[data-az]");if(b&&V.az[b.dataset.az]){ev.preventDefault();V.az[b.dataset.az](b.dataset.v,b)}});
var O={aggiorna:function(){if(!V.O)return;V.O.mangia=+S.k;V.O.tipi=S.tp;V.O.guide=S.gd;ridisegna()}};

/* ---- i tasti comuni ---- */
/* ogni modifica si può annullare: prima di toccare si mette da parte com'era */
var PRIMA=null;
function serba(){PRIMA=JSON.stringify({E:E,q:V.q,g:S.g,b:S.b})}
V.az.annulla=function(){if(!PRIMA)return;var p=JSON.parse(PRIMA);PRIMA=null;E=p.E;S.g=p.g;S.b=p.b;V.O.basi=basi();V.O.giorni=+S.g;V.q=p.q;V.din=null;ridisegna(true);V.detto(t("Rimesso com'era"))};
function tocca(f){serba();f();E.toccato=true;ridisegna()}
/* ---- l'ordine a mano (Stefano 27/12/2026: «per trascinamento possa cambiare l'ordine … che la cartina cambi in automatico e cerca sempre di dare
   un'impostazione circolare»): E.man[g] = dopo quante tappe si pranza, se il giorno g è stato ordinato a mano; altrimenti l'ordine lo sceglie il motore,
   ad anello. Nei giorni a mano una tappa nuova entra dove allunga meno l'anello */
function di(l){return l.filter(function(id){var x=V.D.id[id];return x&&M.diGiorno(x)})}
V.amano=function(i){return !!E.man&&E.man[i]!=null};
/* le ore scelte da chi legge (Stefano 27/12/2026 19:44): E.ore[g] = {id: minuti, p: pranzo, c: cena}. Gli eventi hanno la loro ora e non si toccano */
function slega(d,k){if(E.ore&&E.ore[d])delete E.ore[d][k]}
V.fissata=function(d,k){return E.ore&&E.ore[d]&&E.ore[d][k]!=null?E.ore[d][k]:null};
function via_(d,id){slega(d,id);var k=di(E.fissi[d]).indexOf(id);if(V.amano(d)&&k>=0&&k<E.man[d])E.man[d]--;E.fissi[d]=E.fissi[d].filter(function(y){return y!==id})}
function metti(d,id){var x=V.D.id[id];slega(d,id);if(!V.amano(d)||!M.diGiorno(x))return E.fissi[d].push(id);var l=di(E.fissi[d]),k=M.posto(l.map(function(y){return V.D.id[y]}),x),resto=E.fissi[d].filter(function(y){return l.indexOf(y)<0});if(k<E.man[d])E.man[d]++;l.splice(k,0,id);E.fissi[d]=l.concat(resto)}
/* ids: tutte le righe del giorno come sono state lasciate, ristoranti compresi. Il primo ristorante è il pranzo, il secondo la cena */
V.az.ordina=function(ids,mosso){var g=V.G[V.q],q=V.q,st=[],lo=[],pos=0,P=g.pranzo&&g.pranzo.id,C=g.cena&&g.cena.id,prima=g.righe.filter(function(r){return r.x.t!=="locale"}).length,pausa=P?null:g.pausa==null?prima:g.pausa+1;
  ids.forEach(function(id){var x=V.D.id[id];if(x.t==="locale"){if(!lo.length)pos=st.length;lo.push(id)}else if(M.diGiorno(x))st.push(id)});
  var solo=!P&&lo.length===1&&pos===st.length;/* c'è solo la cena, e resta in fondo */
  tocca(function(){slega(q,mosso===P?"p":mosso===C?"c":mosso);if(P&&lo[0]!==P&&lo.length){slega(q,"p");slega(q,"c")}var resto=E.fissi[q].filter(function(y){return st.indexOf(y)<0});E.fissi[q]=st.concat(resto);if(!E.man)E.man=[];E.man[q]=lo.length&&!solo?pos:Math.min(pausa==null?st.length:pausa,st.length);
    if(lo.length&&!solo)E.tavole["p"+q]=lo[0];if(lo[1]||solo)E.tavole["c"+q]=lo[1]||lo[0];else if(!P)delete E.tavole["c"+q]});
  var sc=lo[0]&&!solo&&lo[0]!==P?V.D.id[lo[0]]:null;V.detto(sc?t("{n}: a pranzo nel giorno {g}",{n:sc.n,g:q+1}):t("Ordine cambiato: orari e percorso aggiornati"),1)};
/* «Torna alla proposta» (Stefano 27/12/2026 18:43): le tappe, l'ordine ad anello e i ristoranti che il giorno aveva all'inizio. Per un viaggio nato da
   «Imposta» la proposta sono le tappe arrivate da lì (E.prop, nel link «p»); per gli altri la rifà il motore, sempre uguale con le stesse scelte */
var PROP={};
function proposta(i){if(E.prop)return E.prop[i]||null;if(S.n)return null;var k=[S.c,S.d,S.g,S.m,S.r,S.i,S.k,S.tp,S.gd].join("/");if(PROP.k!==k)PROP={k:k,l:M.componi(V.D,Object.assign({},V.O,{fissi:null,man:null,orari:null,via:{},tavole:{},giorni:+S.g})).map(function(g){return g.righe.filter(function(r){return r.x.t!=="locale"}).map(function(r){return r.x.id})})};return PROP.l[i]||null}
V.cambiato=function(i){if(!E.toccato)return false;var p=proposta(i);if(!p)return false;return V.amano(i)||!!(E.ore&&E.ore[i]&&Object.keys(E.ore[i]).length)||!!E.tavole["p"+i]||!!E.tavole["c"+i]||p.slice().sort().join()!==E.fissi[i].slice().sort().join()};
V.az.proposta=function(){var q=V.q,p=proposta(q);if(!p)return;tocca(function(){E.fissi.forEach(function(l,i){if(i!==q)p.forEach(function(id){if(l.indexOf(id)>=0)via_(i,id)})});p.forEach(function(id){delete E.via[id]});E.fissi[q]=p.slice();if(E.man)E.man[q]=null;if(E.ore)E.ore[q]=null;delete E.tavole["p"+q];delete E.tavole["c"+q]});V.detto(t("Rimessa la proposta del giorno {g}",{g:q+1}),1)};
/* cambiare l'ora di una tappa, del pranzo o della cena: v = "giorno|chiave|minuti" (minuti vuoti = la decide il viaggio). Il giro si rifà intorno all'ora
   scelta; dopo si dice subito se qualcosa, a quell'ora, è chiuso o non ci sta */
function guai(g){var l=[];g.righe.concat(g.rigaCena?[g.rigaCena]:[]).forEach(function(r){if(r.chiuso||r.poco||r.tardi>0||r.buio)l.push(r)});return l}
V.az.orario=function(v){var z=v.split("|"),q=+z[0],k=z[1],m=z[2]===""?null:+z[2],g=V.G[q],x=k==="p"?g.pranzo:k==="c"?g.cena:V.D.id[k],prima={};if(!x||x.t==="evento")return;guai(g).forEach(function(r){prima[r.x.id]=1});
  tocca(function(){if(!E.ore)E.ore=[];if(!E.ore[q])E.ore[q]={};if(k!==x.id)E.tavole[k+q]=x.id;/* il ristorante resta quello: cambia solo l'ora */if(m===null)delete E.ore[q][k];else E.ore[q][k]=m;
    if(V.amano(q)&&m!==null&&k!=="c"){var l=di(E.fissi[q]).map(function(y){return V.D.id[y]});if(g.pranzo)l.splice(Math.min(E.man[q],l.length),0,g.pranzo);l=M.colloca(l,x,V.O,g,E.ore[q]);var i=g.pranzo?l.indexOf(g.pranzo):-1,s=l.filter(function(y){return y.t!=="locale"}).map(function(y){return y.id});if(i>=0)E.man[q]=i;E.fissi[q]=s.concat(E.fissi[q].filter(function(y){return s.indexOf(y)<0}))}});
  var n=guai(V.G[q]).filter(function(r){return r.x.id===x.id||!prima[r.x.id]})[0];V.detto((m===null?t("{n}: ora decisa dal viaggio",{n:x.n}):t("{n}: alle {o}",{n:x.n,o:M.hhmm(m)}))+(n?". "+t("Attenzione, {n}: {a}",{n:n.x.n,a:n.chiuso||n.avvisi[0]||""}):""),1)};
document.addEventListener("change",function(e){if(e.target.classList.contains("ora-s"))V.az.orario(e.target.dataset.v+"|"+e.target.value)});
/* i comandi dell'ora, uguali nella riga aperta e nella scheda */
V.ora=function(x,q){var g=V.G[q],k=g.pranzo&&g.pranzo.id===x.id?"p":g.cena&&g.cena.id===x.id?"c":x.id,r=k==="c"?g.rigaCena:g.righe.filter(function(y){return y.x.id===x.id})[0];
  if(x.t==="evento")return (r?r.fissa:/\d/.test(x.ora)&&x.tipo!=="m")?'<div class="orar"><p>'+t("L'evento ha la sua ora: resta ferma e il giorno le gira intorno.")+"</p></div>":"";if(!r)return "";
  var b=M.oreBuone(x,g.giorno,k===x.id?"":k,V.O.base),l=b.l.slice(),s=V.fissata(q,k),d=q+"|"+k,a=r.a;if(l.indexOf(a)<0)l.push(a);l.sort(function(y,z){return y-z});var i=l.indexOf(a),et=t(k==="p"?"Pranzo alle":k==="c"?"Cena alle":"Visita alle");
  function passo(j,segno,et2){var ok=l[j]!=null;return '<button data-az="orario" data-v="'+esc(d+"|"+(ok?l[j]:a))+'"'+(ok?"":" disabled")+' aria-label="'+esc(t(et2)+": "+x.n)+'">'+segno+"</button>"}
  return '<div class="orar"><div class="ofila"><label><span>'+et+'</span><select class="ora-s" data-v="'+esc(d)+'" aria-label="'+esc(et+": "+x.n)+'">'+l.map(function(m){return '<option value="'+m+'"'+(m===a?" selected":"")+">"+M.hhmm(m)+(b.noto&&b.l.indexOf(m)<0&&r.chiuso?" "+t("(chiuso)"):"")+"</option>"}).join("")+"</select></label>"+passo(i-1,"−","Più presto")+passo(i+1,"+","Più tardi")+(s!=null?'<button class="auto" data-az="orario" data-v="'+esc(d+"|")+'">'+t("Automatica")+"</button>":"")+"</div><p>"+
    (b.noto?b.ap.length?t("Aperto")+" "+V.ore(b.ap)+". "+t(b.l.length?"Trovi solo le ore in cui è aperto.":k==="p"?"A pranzo è chiuso: scegli un altro locale.":k==="c"?"A cena è chiuso: scegli un altro locale.":"Quel giorno non ci sta una visita."):t("Quel giorno è chiuso."):t(k===x.id?"Orario non noto: controlla prima di andare":"Orario del locale non noto: chiama prima di andare."))+"</p></div>"};
V.az.anello=function(){tocca(function(){E.man[V.q]=null});V.detto(t("Tappe rimesse nel giro più comodo, ad anello"),1)};
V.az.comune=function(v){prendi(v);rifaiModulo()};
V.az.vicino=function(){if(!navigator.geolocation)return V.detto(t("Il telefono non dà la posizione"));navigator.geolocation.getCurrentPosition(function(p){var q=[p.coords.latitude,p.coords.longitude],m=null,b=1e9;V.IDX.comuni.forEach(function(c){var d=M.km(q,[c[3],c[4]])-Math.min(c[5],20)*.15;if(d<b){b=d;m=c}});if(m){prendi(m[2]);rifaiModulo()}},function(){V.detto(t("Non riesco a leggere la posizione: scrivi il nome del posto"))})};
V.az.parti=function(v){libero();E={via:{},tavole:{}};V.q=0;if(prendi(v))V.crea(true)};
V.az.giorno=function(v){V.q=+v;V.din=null;ridisegna(true)};
V.az.togli=function(id){tocca(function(){via_(V.q,id);E.via[id]=1});V.detto(t("Tolto dal giorno"),1)};
/* in che giorno è (0, 1, 2; -1 = in nessuno) e lo spostamento: ogni luogo o evento sta in un giorno solo */
V.dove=function(id){for(var i=0;i<V.G.length;i++)if(E.fissi[i]&&E.fissi[i].indexOf(id)>=0)return i;return -1};
V.az.nel=function(v){var p=v.indexOf("|"),d=+v.slice(0,p),id=v.slice(p+1),x=V.D.id[id],era=V.dove(id);if(era===d)return V.detto(t("È già nel giorno {g}",{g:d+1}));
  tocca(function(){E.fissi.forEach(function(l,i){if(l.indexOf(id)>=0)via_(i,id)});metti(d,id);delete E.via[id]});V.detto(t(era<0?"{n}: messo nel giorno {g}":"{n}: spostato nel giorno {g}",{n:x.n,g:d+1}),1)};
V.az.leva=function(id){V.q=Math.max(0,V.dove(id)<0?V.q:V.dove(id));V.az.togli(id)};
/* un locale a pranzo o a cena di un giorno: v = "p0|id" */
V.az.tavola=function(v){var k=v.slice(0,2),id=v.slice(3);tocca(function(){for(var x in E.tavole)if(E.tavole[x]===id)delete E.tavole[x];E.tavole[k]=id});V.detto(t(k[0]==="p"?"{n}: a pranzo nel giorno {g}":"{n}: a cena nel giorno {g}",{n:V.D.id[id].n,g:+k[1]+1}),1)};
V.az.piugiorno=function(){if(+S.g>=V.MAXG)return;serba();S.g=String(+S.g+1);V.O.giorni=+S.g;E.fissi.push(null);V.q=+S.g-1;V.din=null;E.toccato=true;ridisegna(true);V.az.giorno(V.q);V.detto(t("Aggiunto il giorno {g}: cambialo come vuoi",{g:S.g}),1)};
V.az.menogiorno=function(){if(+S.g<2)return;serba();var q=V.q;S.g=String(+S.g-1);V.O.giorni=+S.g;E.fissi.splice(q,1);if(E.prop)E.prop.splice(q,1);if(E.man)E.man.splice(q,1);if(E.ore)E.ore.splice(q,1);if(S.b){S.b.splice(q,1);V.O.basi=basi()}var tv={};for(var k in E.tavole){var n=+k[1];if(n!==q)tv[k[0]+(n>q?n-1:n)]=E.tavole[k]}E.tavole=tv;V.q=Math.min(q,+S.g-1);V.din=null;E.toccato=true;ridisegna(true);V.detto(t("Giorno {g} eliminato",{g:q+1}),1)};
V.az.cambia=function(id){var p=M.cambia(V.D,V.O,V.G,V.q,id);if(!p)return V.detto(t("Non ci sono altri luoghi adatti qui vicino"));tocca(function(){E.via[id]=1;slega(V.q,id);E.fissi[V.q]=E.fissi[V.q].map(function(x){return x===id?p.id:x})});V.detto(t("Al suo posto: {n}",{n:p.n}),1)};
V.az.allarga=function(){if(S.tp.length+S.gd.length){S.tp=[];S.gd=[];O.aggiorna()}else{V.az.dintorni("locali")}};
V.az.dintorni=function(v){V.scheda=v;V.vista("dintorni")};
/* ---- «Condividi» (Stefano 29/12/2026 15:01): sul telefono la condivisione del telefono, sul computer un piccolo menu. Il link porta sempre le tappe e i
   ristoranti di ogni giorno, anche quando il viaggio non è stato toccato: chi lo apre fra un mese vede lo stesso viaggio, non uno rifatto coi dati nuovi ---- */
V.linkViaggio=function(){var h=new URLSearchParams(location.hash.slice(1)),v=[];h.set("d",V.G[0].giorno);h.set("g",V.G.length);h.delete("s");
  h.set("t",V.G.map(function(g,i){var l=g.righe.filter(function(r){return r.x.t!=="locale"}).map(function(r){return r.x.id});((E.fissi||[])[i]||[]).forEach(function(id){if(l.indexOf(id)<0)l.push(id)});if(g.pranzo)v.push("p"+i+g.pranzo.id);if(g.cena)v.push("c"+i+g.cena.id);return l.join("~")}).join("|"));
  if(v.length)h.set("v",v.join("|"));return location.origin+location.pathname+"?lang="+(EN?"en":"it")+"#"+h};
var IC_COND='<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3.500M7.500 7.500 12 3.500l4.500 4M8 11H5.500v9.500h13V11H16"/></svg>',CM=null;
V.tastoCondividi=function(){return '<button type="button" class="cnd" data-az="condividi" aria-haspopup="menu">'+IC_COND+"<span>"+t("Condividi")+"</span></button>"};
function viaMenu(){if(!CM)return;var b=CM.da;CM.remove();CM=null;b.setAttribute("aria-expanded","false");return b}
V.az.condividi=function(v,b){if(viaMenu())return;var u=V.linkViaggio(),ti=V.titolo(V.O.nome),tx=ti+", "+t("dal {d}",{d:V.data(V.G[0].giorno,1)});
  if(navigator.share&&matchMedia("(pointer:coarse)").matches)return navigator.share({title:ti,text:tx,url:u}).catch(function(){});
  CM=document.createElement("div");CM.id="cmenu";CM.setAttribute("role","menu");CM.setAttribute("aria-label",t("Condividi il viaggio"));CM.da=b;b.setAttribute("aria-expanded","true");
  CM.innerHTML='<button role="menuitem" data-az="copialink"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.700 0l3-3A4 4 0 0 0 13 5.300l-1 1M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1-1"/></svg><span>'+t("Copia il link")+'</span></button><a role="menuitem" target="_blank" rel="noopener" href="https://wa.me/?text='+encodeURIComponent(tx+"\n"+u)+'"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20l1.300-4.200A8.300 8.300 0 1 1 8.500 19zM9 8.500c0 3.500 3 6.500 6.500 6.500l.8-1.700-2-1-1 .9c-1-.4-2-1.400-2.500-2.500l.9-1-1-2z"/></svg><span>WhatsApp</span></a><a role="menuitem" href="mailto:?subject='+encodeURIComponent(ti)+"&amp;body="+encodeURIComponent(tx+"\n"+u)+'"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.500 5.500h17v13h-17zM4 6.500l8 6.500 8-6.500"/></svg><span>Email</span></a>';
  CM.u=u;(b.closest("dialog")||document.body).appendChild(CM);var r=b.getBoundingClientRect(),m=CM.getBoundingClientRect();CM.style.left=Math.max(10,Math.min(r.right-m.width,innerWidth-m.width-10))+"px";CM.style.top=(r.bottom+8+m.height<innerHeight?r.bottom+8:r.top-m.height-8)+"px";CM.firstChild.focus({preventScroll:true})};
V.az.copialink=function(v,b){var u=CM.u,s=b.querySelector("span"),ok=function(){s.textContent=t("Link copiato");b.classList.add("fatto");setTimeout(viaMenu,1400)},a=function(){var x=document.createElement("textarea");x.value=u;CM.appendChild(x);x.select();var y=document.execCommand("copy");x.remove();if(y)ok();else s.textContent=t("Copia il link dalla barra in alto")};
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(u).then(ok,a);else a()};
document.addEventListener("click",function(x){if(CM&&!x.target.closest("#cmenu,[data-az=condividi]"))viaMenu();else if(CM&&x.target.closest("#cmenu a"))setTimeout(viaMenu,50)},true);
document.addEventListener("keydown",function(x){if(!CM)return;if(x.key==="Escape"){x.preventDefault();x.stopPropagation();viaMenu().focus()}else if(/^Arrow(Down|Up)$/.test(x.key)){x.preventDefault();x.stopPropagation();var l=[].slice.call(CM.children),i=l.indexOf(document.activeElement);l[(i+(x.key==="ArrowDown"?1:l.length-1))%l.length].focus()}},true);
addEventListener("resize",viaMenu);

/* i temi scelti nella pagina «imposta»: quale tema porta qui un luogo, e la frase della sua scheda che lo racconta */
function temi(k){return Promise.all([fetch("imposta/voci.json").then(function(r){return r.json()})].concat(k.map(function(p){return fetch("imposta/fatti/"+p+".json").then(function(r){return r.json()}).then(function(x){return x.l}).catch(function(){return []})}))).then(function(a){V.TM={n:a[0],l:{}};S.vi=S.tm.map(function(v){return a[0].map(function(x){return x[0]}).indexOf(v)}).filter(function(v){return v>=0});a.slice(1).forEach(function(l){l.forEach(function(x){V.TM.l[x[0]]=x})})}).catch(function(){V.TM=null})}
V.tema=function(x){var y=V.TM&&V.TM.l[x.id];if(!y||!S.tm)return null;for(var i=0;i<S.vi.length;i++){var v=S.vi[i];if(y[4].indexOf(v)>=0||y[4].indexOf(-v-1)>=0)return {n:V.TM.n[v][EN?2:1],f:EN?(/^.{40,}?\.(?= |$)/.exec(V.testo(x)||"")||[V.testo(x)||""])[0]:y[3][v]||y[2]||""}}return null};
/* ---- calcolo ---- */
function scarica(cart,pv,dove){var k=cart+pv;return dove[k]||(dove[k]=fetch(cart+"/"+pv+".json").then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(e){delete dove[k];if(cart!=="d")return {};throw e}))}
var SC={};
V.crea=function(nuovo){var c=V.comune(S.c);if(!c)return;V.raggi();var base=[c[3],c[4]],pv={};pv[c[1]]=1;document.body.classList.add("aspetta");
  /* anche a piedi servono le province vicine: la scheda dei dintorni guarda a 15 km e oltre */
  var centri=[base].concat((basi()||[]).filter(Boolean).map(function(b){return b.base}));V.IDX.comuni.forEach(function(x){if(centri.some(function(b){return M.km(b,[x[3],x[4]])<(S.m==="a"?M.RAGGIO.a+5:25)}))pv[x[1]]=1});var k=Object.keys(pv);
  return Promise.all([Promise.all(k.map(function(p){return scarica("d",p,SC)})),Promise.all(k.map(function(p){return scarica("foto",p,SC)})),EN?Promise.all(k.map(function(p){return scarica("en",p,SC)})):[],S.tm?temi(k):0]).then(function(a){var f={};a[2].forEach(function(x){Object.assign(TESTI,x)});k.forEach(function(p,i){f[p]=a[0][i];Object.assign(FOTO,a[1][i])});
    V.D=M.leggi(f);V.O={base:base,nome:c[0],pv:c[1],giorno:S.d,giorni:+S.g,modo:S.m||"p",ritmo:S.r,cat:S.i,mangia:+S.k,tipi:S.tp,guide:S.gd,vere:VERE,basi:basi(),bonus:V.TM?function(p){return V.tema(p)?45:0}:null};chiusi();document.body.classList.remove("aspetta");V.din=null;ridisegna(true,nuovo)})
  .catch(function(e){console.error(e);document.body.classList.remove("aspetta");V.detto(t("Non riesco a scaricare i dati: controlla la rete e riprova"))})};
function ridisegna(daCapo,nuovo){if(V.O.basi&&V.O.basi[V.q])Object.assign(V.O,V.O.basi[V.q]);V.O.via=E.via;V.O.tavole=E.tavole;V.O.fissi=E.fissi;V.O.man=E.man;V.O.orari=E.ore;V.G=M.componi(V.D,V.O);if(!E.fissi)E.fissi=[];V.G.forEach(function(g,i){if(!E.fissi[i])E.fissi[i]=g.righe.filter(function(r){return r.x.t!=="locale"}).map(function(r){return r.x.id}).concat(g.sera.map(function(e){return e.id}))});
  V.din=M.dintorni(V.D,V.O,V.G,V.q,48);numera();link();V.vista(nuovo?"nuovo":daCapo?"giorno":"ritocco");var g=V.G[V.q];tavoleVere(g).then(function(ok){if(ok&&V.G[V.q]===g)percorso(g)})}
function numera(){V.G.forEach(function(g){var n=0;g.righe.forEach(function(r){r.num=++n})})}
function link(){var h=new URLSearchParams();["c","d","g","m","r","k"].forEach(function(k){h.set(k,S[k])});if(S.n){h.set("n",S.n);if(S.b)h.set("b",S.b.join("."));if(S.z)h.set("z",S.z);if(S.tm)h.set("tm",S.tm.join("."))}if(S.i.length)h.set("i",S.i.join(""));if(S.tp.length)h.set("tp",S.tp.join("."));if(S.gd.length)h.set("gd",S.gd.join("."));
  if(E.toccato){h.set("t",E.fissi.map(function(l){return l.join("~")}).join("|"));var tv=Object.keys(E.tavole);if(tv.length)h.set("v",tv.map(function(k){return k+E.tavole[k]}).join("|"));if(E.prop&&E.prop.some(function(l,i){return V.cambiato(i)}))h.set("p",E.prop.map(function(l){return l.join("~")}).join("|"));if(E.fissi.some(function(l,i){return V.amano(i)}))h.set("o",E.fissi.map(function(l,i){return V.amano(i)?E.man[i]:""}).join("."));var oo=E.fissi.map(function(l,i){var y=E.ore&&E.ore[i]||{};return Object.keys(y).map(function(k){return k+"@"+y[k]}).join("~")});if(oo.some(Boolean))h.set("h",oo.join("|"))}history.replaceState(null,"","#"+h);try{localStorage.setItem("viaggio-ultimo",JSON.stringify([V.titolo(V.comune(S.c)[0]),M.piu(S.d,+S.g-1),String(h)]))}catch(e){}}
function leggiLink(){var h=new URLSearchParams(location.hash.slice(1));if(!V.comune(h.get("c")))return false;if(/^[pa]$/.test(h.get("m"))){S.m=h.get("m");MEZZO=true}prendi(h.get("c"));libero();S.n=(h.get("n")||"").slice(0,90);S.b=S.n&&h.get("b")?h.get("b").split("."):null;S.z=S.n&&h.get("z")||"";S.tm=S.n&&/^[a-z]+(\.[a-z]+)*$/.test(h.get("tm")||"")?h.get("tm").split("."):null;S.s=h.get("s")?h.get("s").split("|").map(function(x){return x.split("~")}):null;
  if(/^[1-7]$/.test(h.get("g")))S.g=h.get("g");if(M.RITMO[h.get("r")])S.r=h.get("r");if(/^\d{4}-\d\d-\d\d$/.test(h.get("d")))S.d=h.get("d");S.k=h.get("k")||"";S.i=h.get("i")?h.get("i").split("").map(Number).filter(function(n){return n<=4}):[];
  S.tp=(h.get("tp")||"").split(".").filter(function(x){return M.TIPI[x]});S.gd=(h.get("gd")||"").split(".").filter(function(x){return M.GUIDE[x]});
  if(h.get("t")){E={via:{},tavole:{},toccato:true,fissi:h.get("t").split("|").map(function(x){return x?x.split("~"):[]})};while(E.fissi.length<+S.g)E.fissi.push([]);(h.get("v")||"").split("|").forEach(function(x){if(x)E.tavole[x.slice(0,2)]=x.slice(2)});E.prop=h.get("p")?h.get("p").split("|").map(function(x){return x?x.split("~"):[]}):h.get("s")||!S.n?null:E.fissi.map(function(l){return l.slice()});if(h.get("h"))E.ore=h.get("h").split("|").map(function(x){var y={};x.split("~").forEach(function(z){var w=/^(.+)@(\d{1,4})$/.exec(z);if(w&&+w[2]<1440)y[w[1]]=+w[2]});return y});if(/^[\d.]+$/.test(h.get("o")||""))E.man=h.get("o").split(".").map(function(x){return x===""?null:Math.min(+x,12)})}return true}

/* ---- strade vere (FOSSGIS, una richiesta al secondo; se non risponde restano le stime) ---- */
function osrm(k){var a=Math.max(0,ultima+1100-Date.now());ultima=Date.now()+a;return new Promise(function(ok){setTimeout(ok,a)}).then(function(){var c=new AbortController(),z=setTimeout(function(){c.abort()},7000);return fetch("https://routing.openstreetmap.de/routed-"+k,{signal:c.signal}).then(function(r){return r.json()}).then(function(j){clearTimeout(z);if(j.code!=="Ok")throw 0;return j.routes[0]})})}
function co(l){return l.map(function(x){return x[1]+","+x[0]}).join(";")}
function tavoleVere(g){var da=[g.qPranzo,g.qCena].filter(Boolean).filter(function(q){return !CHIESTI[q+g.modo]});if(!da.length)return Promise.resolve(true);
  return Promise.all(da.map(function(q){CHIESTI[q+g.modo]=1;var max=Math.max(V.O.mangia,g.modo==="a"?2:1);if((q===g.qPranzo&&g.altPranzo||g.altCena).some(function(x){return x.oltre}))max=g.modo==="a"?40:20;var l=V.D.r.filter(function(r){return !VERE[q+">"+r.id]&&M.km(q,r.q)<=max}).sort(function(a,b){return M.km(q,a.q)-M.km(q,b.q)}).slice(0,50).sort(function(a,b){return b.s-a.s}).slice(0,16);
    return Promise.all([true,false].map(function(pie){var L=l.filter(function(r){return M.strada(q,r.q,g.modo).piedi===pie});if(!L.length)return 0;var giro=[];L.forEach(function(r){giro.push(q,r.q)});
      return osrm((pie?"foot":"car")+"/route/v1/driving/"+co(giro)+"?overview=false").then(function(j){L.forEach(function(r,i){var x=j.legs[i*2];VERE[q+">"+r.id]={k:x.distance/1000,m:Math.max(1,Math.round(x.duration/60))+(pie?0:5),piedi:pie,vero:1}});return 1}).catch(function(){return 0})}))}))
  .then(function(x){if(V.G[V.q]===g&&JSON.stringify(x).indexOf("1")>=0){ridisegna();return false}return true})}
V.punti=function(g){var l=g.righe.map(function(r){return r.x.q});if(g.modo==="a"&&l.length)l=[V.O.base].concat(l);return l};
/* il giro si chiude: dall'ultima tappa si torna alla prima (in auto, da dove si è partiti) */
function chiusa(g){var q=V.punti(g);return q.length>2?q.concat([q[0]]):q}
V.torna=function(g){var q=V.punti(g);return q.length>2?g.torna||M.strada(q[q.length-1],q[0],g.modo):null};
/* la linea del ritorno: la parte finale, lunga k chilometri */
function dividi(l,k){var i=l.length-1,s=0;while(i>0&&s<k){s+=M.km(l[i],l[i-1]);i--}return i}
function percorso(g){var q=chiusa(g),P=[],anello=V.punti(g).length>2;for(var i=0;i+1<q.length;i++){var pie=M.strada(q[i],q[i+1],g.modo).piedi,u=P[P.length-1];if(u&&u.pie===pie)u.q.push(q[i+1]);else P.push({pie:pie,q:[q[i],q[i+1]]})}
  g.auto=P.some(function(p){return !p.pie});if(!P.length||g.linea)return;
  Promise.all(P.map(function(p){var k=(p.pie?"foot":"car")+"/route/v1/driving/"+co(p.q)+"?overview=full&geometries=geojson";return memoria[k]||(memoria[k]=osrm(k).catch(function(e){delete memoria[k];throw e}))})).then(function(R){if(V.G[V.q]!==g)return;var tr=[],l=[];
    R.forEach(function(r,i){r.legs.forEach(function(x){tr.push({m:Math.round(x.duration/60)+(P[i].pie?0:5),k:x.distance/1000,piedi:P[i].pie,vero:1})});l=l.concat(r.geometry.coordinates.map(function(c){return [c[1],c[0]]}))});if(anello){g.torna=tr.pop();var kk=dividi(l,g.torna.k);g.rit=l.slice(kk);l=l.slice(0,kk+1)}g.linea=l;M.rifai(g,V.O,tr);numera();V.vista("strade")}).catch(function(){})}
V.gmaps=function(g){var q=chiusa(g),a=false;for(var i=0;i+1<q.length;i++)if(!M.strada(q[i],q[i+1],g.modo).piedi)a=true;return M.mappe(q,a?"a":"p")};
V.tempi=function(g){var m=0,k=0,v=true;g.righe.forEach(function(r){if(r.s){m+=r.s.m;k+=r.s.k;if(!r.s.vero)v=false}});return t("{m} di strada, {k}",{m:V.minuti(m),k:V.dist(k)})+(V.torna(g)?", "+t("{m} per tornare",{m:V.minuti(V.torna(g).m)}):"")+(v?"":" ("+t("stima")+")")};
V.avvia=function(vuota){fetch("comuni.json").then(function(r){return r.json()}).then(function(j){V.IDX=j;var dv=new URLSearchParams(location.hash.slice(1)).get("dove");if(leggiLink())V.crea(true);else if(dv&&prendi(dv))V.crea(true);else vuota()}).catch(function(e){console.error(e);V.detto(t("Non riesco a scaricare l'elenco dei comuni"))})};
window.addEventListener("hashchange",function(){if(leggiLink()){V.q=0;V.crea(true)}});
return V})();
