/* Organizza il viaggio: la pagina (25/12/2026, prototipo). Il calcolo è in motore.js. */
(function(){
"use strict";
/* lingua: la stessa scelta della guida (?lang=, scelta salvata, lingua del telefono) */
var EN=(function(){var q=/[?&]lang=(it|en)\b/.exec(location.search),l=q&&q[1];try{if(l)localStorage.setItem("lang",l);else l=localStorage.getItem("lang")}catch(e){}
  if(l!=="it"&&l!=="en"){if(navigator.webdriver||/bot|crawl|spider|lighthouse/i.test(navigator.userAgent))return false;return !(navigator.languages||[navigator.language||"it"]).some(function(x){return /^it\b/i.test(x)})}return l==="en"})();
function t(x,p){return VIAGGIO.frase(EN&&INGLESE[x]||x,p||{})}
VIAGGIO.t=t;
var M=VIAGGIO,$=function(s,r){return (r||document).querySelector(s)},T=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var oggi=(function(){var d=new Date();return d.getFullYear()+"-"+("0"+(d.getMonth()+1)).slice(-2)+"-"+("0"+d.getDate()).slice(-2)})();
var S={c:"",d:M.piu(oggi,1),g:"1",m:"",r:"giusto",i:[],k:"",tp:[],gd:[]},IDX=null,D=null,G=null,O=null,QUALE=0,carta=null,strato=null,FILE={},MEZZO=false;
if(EN)document.documentElement.lang="en";
var GG=EN?["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]:["domenica","lunedì","martedì","mercoledì","giovedì","venerdì","sabato"],MM=EN?["January","February","March","April","May","June","July","August","September","October","November","December"]:["gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"];
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function web(u){return /^https?:\/\//.test(u||"")?esc(u):""}
function data(g){return GG[M.settimana(g)]+" "+(+g.slice(8))+" "+MM[+g.slice(5,7)-1]}
function pia(s){return s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim()}
function dici(t){var e=$("#detto");e.textContent=t;e.hidden=false;clearTimeout(dici.t);dici.t=setTimeout(function(){e.hidden=true},3200)}
function minuti(m){return m<60?m+" min":(m/60|0)+" h"+(m%60?" "+m%60:"")}

/* ---- il modulo ---- */
function comune(slug){return IDX&&IDX.comuni.find(function(c){return c[2]===slug})}
var LISTE={i:1,tp:1,gd:1};
function segna(){distanze();T(".scelte").forEach(function(b){var k=b.dataset.k;T("button",b).forEach(function(x){x.setAttribute("aria-pressed",LISTE[k]?S[k].indexOf(k==="i"?+x.dataset.v:x.dataset.v)>=0:S[k]===x.dataset.v)})});$("#data").value=S.d;$("#crea").disabled=!S.c}
function dist(k){return k<1?Math.round(k*1000/50)*50+" m":(k%1?num(k):k)+" km"}
/* le distanze per mangiare cambiano con il mezzo: a piedi 500 m, 1 e 2 km; in auto 2, 10 e 25 km */
function distanze(){var l=M.DOVE[S.m||"p"].map(String);if(l.indexOf(S.k)<0)S.k=l[1];var b=$("#raggio"),h=l.join();if(b.dataset.h===h)return;b.dataset.h=h;
  b.innerHTML=l.map(function(v){return '<button type="button" data-v="'+v+'">'+dist(+v)+"</button>"}).join("");tasti(b)}
function tasti(b){T("button",b).forEach(function(x){x.onclick=function(){var k=b.dataset.k,v=x.dataset.v;if(LISTE[k]){v=k==="i"?+v:v;var p=S[k].indexOf(v);if(p<0)S[k].push(v);else S[k].splice(p,1)}else{S[k]=v;if(k==="m")MEZZO=true}segna()}})}
function prendi(slug){var c=comune(slug);if(!c)return;S.c=slug;$("#citta").value=c[0]+" ("+c[1]+")";$("#sugg").hidden=true;$("#citta").setAttribute("aria-expanded","false");if(!MEZZO)S.m=c[5]>=8?"p":"a";segna()}
T(".scelte").forEach(tasti);
T("[data-c]").forEach(function(b){b.onclick=function(){prendi(b.dataset.c)}});
$("#data").min=oggi;$("#data").onchange=function(){if(this.value)S.d=this.value};
var su=-1;
$("#citta").oninput=function(){S.c="";segna();su=-1;var q=pia(this.value),e=$("#sugg");if(q.length<2||!IDX){e.hidden=true;return}
  var l=IDX.comuni.map(function(c){var n=pia(c[0]),p=n.indexOf(q);return p<0||(p>0&&n[p-1]!==" ")?null:[(p?1e4:0)+(n===q?-1e4:0)-c[5],c]}).filter(Boolean).sort(function(a,b){return a[0]-b[0]}).slice(0,6);
  e.innerHTML=l.length?l.map(function(x){var c=x[1];return '<button type="button" role="option" data-s="'+c[2]+'"><span>'+esc(c[0])+" ("+c[1]+')</span><small>'+c[5]+" "+t(c[5]===1?"luogo":"luoghi")+"</small></button>"}).join(""):'<button type="button" disabled>'+t("Nessun comune con questo nome")+'</button>';
  e.hidden=false;this.setAttribute("aria-expanded","true");T("[data-s]",e).forEach(function(b){b.onclick=function(){prendi(b.dataset.s)}})};
$("#citta").onkeydown=function(ev){var l=T("#sugg [data-s]");if($("#sugg").hidden||!l.length)return;if(ev.key==="ArrowDown"||ev.key==="ArrowUp"){ev.preventDefault();su=(su+(ev.key==="ArrowDown"?1:-1)+l.length)%l.length;l.forEach(function(b,i){b.classList.toggle("su",i===su)})}else if(ev.key==="Enter"){ev.preventDefault();prendi(l[Math.max(0,su)].dataset.s)}else if(ev.key==="Escape")$("#sugg").hidden=true};
document.addEventListener("click",function(e){if(!e.target.closest(".dove"))$("#sugg").hidden=true});
$("#vicino").onclick=function(){if(!navigator.geolocation)return dici(t("Il telefono non dà la posizione"));navigator.geolocation.getCurrentPosition(function(p){var q=[p.coords.latitude,p.coords.longitude],m=null,b=1e9;IDX.comuni.forEach(function(c){var d=M.km(q,[c[3],c[4]])-Math.min(c[5],20)*.15;if(d<b){b=d;m=c}});if(m)prendi(m[2])},function(){dici(t("Non riesco a leggere la posizione: scrivi il nome del posto"))})};
$("#modulo").onsubmit=function(e){e.preventDefault();if(!S.c)return;delete O_.fissi;O_={via:{},tavole:{},tolti:0};QUALE=0;crea(true)};

/* ---- il viaggio ---- */
var O_={via:{},tavole:{}};
function scarica(pv){return FILE[pv]||(FILE[pv]=fetch("d/"+pv+".json").then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(e){delete FILE[pv];throw e}))}
var TESTI={};function testi(pv){return testi[pv]||(testi[pv]=fetch("en/"+pv+".json").then(function(r){return r.json()}).then(function(j){Object.assign(TESTI,j)}).catch(function(){delete testi[pv]}))}
function crea(vai){var c=comune(S.c);if(!c)return;var base=[c[3],c[4]],pv={};pv[c[1]]=1;
  if(S.m==="a")IDX.comuni.forEach(function(x){if(M.km(base,[x[3],x[4]])<M.RAGGIO.a+5)pv[x[1]]=1});
  var k=Object.keys(pv);$("#crea").textContent=t("Preparo il viaggio…");
  Promise.all([Promise.all(k.map(scarica)),EN?Promise.all(k.map(testi)):0]).then(function(due){var f=due[0];var file={};k.forEach(function(p,i){file[p]=f[i]});D=M.leggi(file);
    O={base:base,nome:c[0],pv:c[1],giorno:S.d,giorni:+S.g,modo:S.m||"p",ritmo:S.r,cat:S.i,mangia:+S.k,tipi:S.tp,guide:S.gd,vere:VERE,via:O_.via,tavole:O_.tavole,fissi:O_.fissi};calcola();disegna();
    if(vai){$("#viaggio").scrollIntoView();$("#viaggio h1").focus({preventScroll:true})}
  }).catch(function(e){if(e)console.error(e);dici(t("Non riesco a scaricare i dati: controlla la rete e riprova"))}).then(function(){$("#crea").textContent=t("Crea il viaggio")})}
function calcola(){O.via=O_.via;O.tavole=O_.tavole;O.fissi=O_.fissi;G=M.componi(D,O);if(!O_.fissi)O_.fissi=G.map(function(g){return ids(g)});scriviLink()}
function ids(g){return g.righe.filter(function(r){return r.x.t!=="locale"}).map(function(r){return r.x.id}).concat(g.sera.map(function(e){return e.id}))}

/* il link porta tutto il viaggio: chi lo apre vede le stesse tappe */
function scriviLink(){var h=new URLSearchParams();["c","d","g","m","r"].forEach(function(k){h.set(k,S[k])});if(S.i.length)h.set("i",S.i.join(""));if(S.k!==String(M.DOVE[S.m||"p"][1]))h.set("k",S.k);if(S.tp.length)h.set("tp",S.tp.join("."));if(S.gd.length)h.set("gd",S.gd.join("."));
  if(O_.toccato){h.set("t",O_.fissi.map(function(l){return l.join("~")}).join("|"));var tv=Object.keys(O_.tavole);if(tv.length)h.set("v",tv.map(function(k){return k+O_.tavole[k]}).join("|"))}
  history.replaceState(null,"","#"+h)}
function leggiLink(){var h=new URLSearchParams(location.hash.slice(1));if(!h.get("c")||!comune(h.get("c")))return false;
  if(/^[1-3]$/.test(h.get("g")))S.g=h.get("g");if(M.RITMO[h.get("r")])S.r=h.get("r");if(/^\d{4}-\d\d-\d\d$/.test(h.get("d"))&&!isNaN(new Date(h.get("d"))))S.d=h.get("d");
  S.i=(h.get("i")||"").split("").map(Number).filter(function(n,p,a){return n<=4&&a.indexOf(n)===p&&h.get("i")});if(/^[pa]$/.test(h.get("m"))){S.m=h.get("m");MEZZO=true}
  S.k=h.get("k")||"";S.tp=(h.get("tp")||"").split(".").filter(function(x){return M.TIPI[x]});S.gd=(h.get("gd")||"").split(".").filter(function(x){return M.GUIDE[x]});
  O_={via:{},tavole:{}};if(h.get("t")){O_.toccato=true;O_.fissi=h.get("t").split("|").map(function(x){return x?x.split("~"):[]});(h.get("v")||"").split("|").forEach(function(x){if(x)O_.tavole[x.slice(0,2)]=x.slice(2)})}
  prendi(h.get("c"));return true}

function dormi(g){return g.righe.filter(function(r){return r.x.t==="luogo"}).length}
function disegna(){var v=$("#viaggio"),n=G.reduce(function(a,g){return a+dormi(g)},0);v.hidden=false;
  if(!n){v.innerHTML='<div class="testa" style="margin-top:28px"><div><h1 tabindex="-1">'+t("Qui non ho abbastanza luoghi")+"</h1><p>"+(S.m==="p"?t("A piedi, intorno a {c}, la guida non ha luoghi adatti a queste scelte. In auto si arriva a quelli dei paesi vicini.",{c:esc(O.nome)}):t("Prova a togliere qualche preferenza."))+'</p></div>'+(S.m==="p"?'<button class="btn pieno" id="auto">'+t("Prova in auto")+"</button>":"")+"</div>";if($("#auto"))$("#auto").onclick=function(){S.m="a";MEZZO=true;segna();O_={via:{},tavole:{}};crea()};return}
  v.innerHTML='<div class="testa" style="margin-top:30px"><div><h1 tabindex="-1" style="outline:0">'+t(O.giorni===1?"Un giorno a {c}":O.giorni===2?"Due giorni a {c}":"Tre giorni a {c}",{c:esc(O.nome)})+"</h1><p>"+n+" "+t(n===1?"luogo":"luoghi")+", "+t(O.modo==="p"?"a piedi":"in auto")+", "+t("da {d}",{d:data(O.giorno)})+'</p></div><button class="btn" id="manda">'+t("Condividi")+'</button><button class="btn" id="stampa">'+t("Stampa")+'</button></div>'+
   (O.giorni>1?'<div class="giorni" role="tablist" aria-label="'+t("Giorni")+'">'+G.map(function(g,i){return '<button role="tab" aria-selected="'+(i===QUALE)+'" data-g="'+i+'">'+t("Giorno {n}",{n:i+1})+"<small>"+data(g.giorno)+"</small></button>"}).join("")+"</div>":"")+
   '<div class="due"><div class="destra"><div class="carta" id="carta" role="img" aria-label="'+t("Mappa con le tappe numerate")+'"></div><div class="sottocarta"><p id="tempi"></p><a class="btn pieno" id="gmaps" target="_blank" rel="noopener">'+t("Apri in Google Maps")+'</a></div></div><div id="giornata"></div></div>'+
   '<p class="piede">'+t("Le tappe vengono da Places, i locali da Dinners, i piatti da Dishes, gli eventi da Events (dati del {d}). I tempi di visita sono stime. Gli orari vengono dai gestori, dal Ministero della Cultura e da OpenStreetMap e possono cambiare: dove non vedi «Aperto» non li conosciamo. Controlla sempre prima di partire. Autori e licenze delle foto sono nella scheda di ogni luogo.",{d:esc(EN?IDX.agg:IDX.agg.split("-").reverse().join("/"))})+' <a href="https://www.openstreetmap.org/fixthemap" target="_blank" rel="noopener">'+t("Segnala un errore della mappa")+"</a></p>";
  T("[data-g]",v).forEach(function(b){b.onclick=function(){QUALE=+b.dataset.g;disegna()}});
  $("#manda").onclick=function(){var u=location.href;if(navigator.share)navigator.share({title:document.title,url:u}).catch(function(){});else if(navigator.clipboard)navigator.clipboard.writeText(u).then(function(){dici(t("Link copiato: chi lo apre vede questo viaggio"))},function(){dici(t("Copia il link dalla barra in alto"))});else dici(t("Copia il link dalla barra in alto"))};
  $("#stampa").onclick=function(){print()};
  giorno()}

function num(k){return EN?k.toFixed(1):k.toFixed(1).replace(".",",")}
function inglese(p){return EN&&TESTI[p.id]||["",""]}
function strada(s){return s.m<1?t("Lì accanto"):t(s.piedi?"A piedi {m}":"In auto {m}",{m:minuti(s.m)})+", "+(s.k<1?Math.max(50,Math.round(s.k*20)*50)+" m":num(s.k)+" km")+(s.vero?"":" ("+t("stima")+")")}
function fascia(e){return e.dal===e.al?"":(e.al.slice(8)|0)+" "+MM[+e.al.slice(5,7)-1]}
function skLuogo(r){var p=r.x,im=p.foto?'<img src="../'+(p.foto===2?"g/":"f/")+encodeURIComponent(p.foto===3?p.id.split("--")[1]:p.id)+'.webp" alt="" loading="lazy">':"",u=web(p.orari);
  return '<div class="sk'+(im?"":" senza")+'">'+im+'<div class="dentro"><h3>'+r.num+". "+esc(p.n)+'</h3><div class="riga">'+[p.c!==O.nome?esc(p.c):"",minuti(p.min),p.gratis?t("Gratis"):"",p.unesco?"UNESCO":"",r.ap&&r.ap.length?t("Aperto")+" "+r.ap.map(function(f){return M.hhmm(f[0])+"-"+M.hhmm(f[1])}).join(" "+t("e")+" "):""].filter(Boolean).join(" · ")+"</div>"+(p.perche?"<p>"+esc(inglese(p)[0]||p.perche)+"</p>":"")+
   (r.avvisi||[]).map(function(a){if(a===p.nota)a=inglese(p)[1]||a;return '<div class="att">'+esc(a)+"</div>"}).join("")+
   '</div><div class="fila"><a href="../scorri/#luogo-'+encodeURIComponent(p.id)+'">'+t("Scheda")+'</a>'+(u?'<a href="'+u+'" target="_blank" rel="noopener">'+t("Orari")+"</a>":"")+'<button data-cambia="'+esc(p.id)+'">'+t("Cambia")+'</button><button class="via" data-togli="'+esc(p.id)+'">'+t("Togli")+'</button></div></div>'}
function pagDin(r){return "https://achdinners.com/"+(r.pag?"locale/"+r.pag+"/":"provincia/"+r.pv.toLowerCase()+"/")}
/* i riconoscimenti, dal più importante: [codice, nome, colore del gruppo] */
var PREMI=[["MICH_3","★★★ Michelin","mi"],["MICH_2","★★ Michelin","mi"],["MICH_1","★ Michelin","mi"],["MICH_BIB","Bib Gourmand Michelin","mi"],["SF_CH","Chiocciola Slow Food","sf"],["GR_3F","Tre Forchette Gambero Rosso","gr"],["GR_3G","Tre Gamberi Gambero Rosso","gr"],["GR_3S","Tre Spicchi Gambero Rosso","gr"],["GR_3B","Tre Bottiglie Gambero Rosso","gr"],["ESP_5","5 cappelli L'Espresso","es"],["ESP_4","4 cappelli L'Espresso","es"],["ESP_3","3 cappelli L'Espresso","es"],["W50","World's 50 Best","al"],["TOP50PIZZA","50 Top Pizza","al"],["TOP50TR","50 Top Trattorie","al"],["TOP50GR","50 Top Italy","al"],["TCI_3","Tre Medaglie Touring Club","al"],["FAL","Falstaff","al"],["GOL_CR","Corona del Golosario","al"],["GR_2F","Due Forchette Gambero Rosso","gr"],["GR_2G","Due Gamberi Gambero Rosso","gr"],["GR_2S","Due Spicchi Gambero Rosso","gr"],["GR_1F","Una Forchetta Gambero Rosso","gr"],["GR_1G","Un Gambero Gambero Rosso","gr"],["GR_1S","Uno Spicchio Gambero Rosso","gr"],["GR_1B","Una Bottiglia Gambero Rosso","gr"],["GR_PIZZA_ANNO","Pizza dell'anno Gambero Rosso","gr"],["SF_SEG","Osterie d'Italia Slow Food","sf"],["IDG","Identità Golose","al"],["ERT","Emilia-Romagna a Tavola","al"],["ESP","Guide de L'Espresso","es"],["GOL_R","Il Golosario","al"],["MICH_SEL","Guida Michelin","mi"],["GR_PREMIO","Premio speciale Gambero Rosso","gr"],["GR_GUIDA","Guida Gambero Rosso","gr"]];
function premi(r,n){var l=PREMI.filter(function(p){return r.gu.indexOf(p[0])>=0});
  return l.slice(0,n||9).map(function(p){return '<span class="pr '+p[2]+'">'+esc(t(p[1]))+"</span>"}).join("")+(n&&l.length>n?'<span class="pr al">+'+(l.length-n)+"</span>":"")}
function quanto(x){return dist(x.k)+", "+t(x.piedi?"{m} a piedi":"{m} in auto",{m:minuti(Math.max(1,x.m))})+(x.vero?"":" ("+t("stima")+")")}
function tipo(r){return [r.st&&r.st!=="Sul mare"?t(r.st):"",r.cu?t(r.cu):"",r.c!==O.nome?esc(r.c):""].filter(Boolean).join(" · ")}
function skLocale(r,che,k,g){var alt=k==="p"?g.altPranzo:g.altCena,da=k==="p"?g.daPranzo:g.daCena,x=r&&alt.filter(function(a){return a.r.id===r.id})[0],altri=alt.filter(function(a){return !r||a.r.id!==r.id&&a.r.id!==((k==="p"?g.cena:g.pranzo)||{}).id}),R=M.DOVE[O.modo],piuR=R.filter(function(v){return v>O.mangia})[0],o=r&&M.aperto(r,g.giorno);
  var h='<div class="pasto"><div class="tavola"><div class="fascia"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3v7a2.5 2.5 0 0 1-5 0V3M4.5 3v18M19 14V3c-3 1-4.5 4-4.5 8v3zM19 14v7"/></svg><b>'+che+"</b>"+(r?"<span>"+t("scelto tra {n} entro {d}",{n:alt.length||1,d:dist(O.mangia)})+"</span>":"")+"</div>";
  if(!r)h+='<div class="corpo"><h3>'+t("Nessun locale segnalato entro {d}",{d:dist(O.mangia)})+"</h3><p>"+t(O.tipi.length||O.guide.length?"Con le scelte di tipo e di guida che hai fatto.":"Le guide gastronomiche non segnalano nessuno così vicino.")+'</p><div class="fila">'+(piuR?'<button data-raggio="'+piuR+'">'+t("Cerca entro {d}",{d:dist(piuR)})+"</button>":"")+(O.tipi.length||O.guide.length?'<button data-libera="1">'+t("Togli tipo e guida")+"</button>":"")+'<a href="https://achdinners.com/provincia/'+O.pv.toLowerCase()+'/" target="_blank" rel="noopener">'+t("Guarda quelli della provincia")+"</a></div></div>";
  else h+='<div class="corpo"><h3>'+(k==="p"&&r.num?r.num+". ":"")+esc(r.n)+'</h3><div class="riga">'+tipo(r)+'</div><div class="premi">'+premi(r)+"</div>"+
    '<div class="riga">'+(x?(da?t("{q} da {n}",{q:quanto(x),n:esc(da.n)}):t("{q} dal centro",{q:quanto(x)})):"")+(r.art?" · "+t(r.art===1?"citato in 1 articolo":"citato in {n} articoli",{n:r.art}):"")+(o&&o.length?" · "+t("Aperto")+" "+o.map(function(f){return M.hhmm(f[0])+"-"+M.hhmm(f[1])}).join(" "+t("e")+" "):"")+"</div>"+
    '<div class="fila"><a href="'+pagDin(r)+'" target="_blank" rel="noopener">'+t("Scheda su Dinners")+"</a></div></div>";
  if(r&&altri.length)h+='<details class="altri"'+(APERTI[k+QUALE]?" open":"")+' data-k="'+k+'"><summary>'+t(altri.length===1?"Un altro locale qui vicino":"Altri {n} locali qui vicino",{n:Math.min(altri.length,12)})+"</summary>"+altri.slice(0,12).map(function(a){return '<button data-siede="'+k+'" data-id="'+esc(a.r.id)+'"><span><b>'+esc(a.r.n)+"</b><small>"+[tipo(a.r),quanto(a)].filter(Boolean).join(" · ")+'</small><span class="premi">'+premi(a.r,2)+"</span></span><em>"+t("Scegli")+"</em></button>"}).join("")+"</details>";
  return h+"</div>"+skPiatto(k==="p"?g.piatto:g.piattoCena)+"</div>"}
var APERTI={};
function skPiatto(p){if(!p)return "";var desc=EN?"":p.desc;
  return '<div class="piatto"><div class="fascia"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11h18a9 9 0 0 1-6 8.5V21H9v-1.5A9 9 0 0 1 3 11zM8 7c0-1.5 1.5-1.5 1.5-3M13 7c0-1.5 1.5-1.5 1.5-3"/></svg><b>'+t("Il piatto da cercare")+"</b><span>"+t(p.portata)+'</span></div><div class="corpo"><h3>'+esc(p.n)+"</h3>"+(p.ric.length?'<div class="premi">'+p.ric.map(function(x){return '<span class="pr ro">'+esc(x)+"</span>"}).join("")+"</div>":"")+(desc?"<p>"+esc(desc)+"</p>":"")+(p.vino?'<div class="riga">'+t("Da bere: {v}",{v:esc(p.vino)})+"</div>":"")+
   '<div class="fila"><a href="https://achdishes.com/r/'+encodeURIComponent(p.pag)+'.html" target="_blank" rel="noopener">'+t("La ricetta su Dishes")+'</a></div><div class="nota">'+t("È un piatto tipico della zona: non sappiamo se è nel menu di questo locale.")+"</div></div></div>"}
function skEvento(e,dentro,certo){var nm=t({s:"Spettacolo",m:"Mostra",v:"Visita guidata"}[e.tipo]),u=web(e.link);
  return '<div class="sk senza ev"><div class="dentro"><div class="che">'+nm+(/\d/.test(e.ora)&&e.tipo!=="m"?", "+t("ore {o}",{o:esc(e.ora)}):"")+"</div><h3>"+(e.num?e.num+". ":"")+esc(e.n)+'</h3><div class="riga">'+esc([e.luogo!==e.c?e.luogo:"",e.c].filter(Boolean).join(", "))+(fascia(e)?" · "+t("fino al {d}",{d:fascia(e)}):"")+"</div>"+(certo===false?'<div class="att">'+t("In cartellone in questo periodo: controlla che ci sia proprio quel giorno.")+'</div>':"")+
   '<div class="fila">'+(u?'<a href="'+u+'" target="_blank" rel="noopener">'+t("Dettagli")+"</a>":"")+(dentro?'<button class="via" data-togli="'+esc(e.id)+'">'+t("Togli")+'</button>':'<button data-metti="'+esc(e.id)+'">'+t("Aggiungi al giorno")+"</button>")+"</div></div></div>"}

/* prima gli appuntamenti sicuri di quel giorno, spettacoli e mostre alternati; al massimo due con la data da controllare */
function scelti(l,n){var inc=0,a=l.filter(function(x){return x.certo||++inc<3}),s=a.filter(function(x){return x.e.tipo==="s"}),m=a.filter(function(x){return x.e.tipo!=="s"}),r=[];while(r.length<n&&(s.length||m.length)){if(s.length)r.push(s.shift());if(m.length)r.push(m.shift())}return r.slice(0,n).sort(function(a,b){return b.certo-a.certo})}
function inCitta(l,g){var c=scelti(l,10);if(!l.length)return '<section class="citta vuota"><h2>'+t("Eventi a {c}",{c:esc(O.nome)})+"</h2><p>"+t("Per {d} Events non ha ancora appuntamenti in città.",{d:data(g.giorno)})+"</p></section>";
  return '<section class="citta"><h2>'+t("Eventi a {c}",{c:esc(O.nome)})+"</h2><p>"+t(l.length===1?"{d}: 1 appuntamento in città":"{d}: {n} appuntamenti in città",{d:data(g.giorno),n:l.length})+'</p><div class="nastro">'+c.map(function(x){return skEvento(x.e,false,x.certo)}).join("")+"</div></section>"}
function giorno(){var g=G[QUALE],n=0,messi=O_.fissi[QUALE],liberi=g.eventi.filter(function(x){return messi.indexOf(x.e.id)<0}),qua=liberi.filter(function(x){return x.e.c===O.nome}),h=g.avvisi.map(function(a){return '<div class="avviso">'+esc(a)+"</div>"}).join("")+inCitta(qua,g)+'<ol class="tappe">',ev={};g.eventi.forEach(function(x){ev[x.e.id]=x.certo});
  function riga(ora,fine,s,dentro){return '<li class="tappa">'+(s?'<div class="strada">'+strada(s)+"</div>":"")+'<div class="ora">'+M.hhmm(ora)+(fine?"<small>"+M.hhmm(fine)+"</small>":"")+"</div>"+dentro+"</li>"}
  g.righe.forEach(function(r,i){r.num=r.x.num=++n;h+=riga(r.a,r.b,r.s,r.x.t==="luogo"?skLuogo(r):r.x.t==="evento"?skEvento(r.x,true,ev[r.x.id]):skLocale(r.x,t("Pranzo"),"p",g));
    if(g.pausa===i)h+=riga(r.b,r.b+M.PRANZO,null,skLocale(null,t("Pranzo"),"p",g))});
  g.sera.forEach(function(e){delete e.num});
  var ora=g.cenaAlle,prima=g.sera.map(function(e){return M.minutiOra(e.ora)}).filter(function(m){return m&&m>=1200})[0];if(prima&&prima<ora+95)ora=Math.max(1110,prima-100);
  var sera=g.sera.map(function(e){return [M.minutiOra(e.ora)||1260,riga(M.minutiOra(e.ora)||1260,0,null,skEvento(e,true,ev[e.id]))]});sera.push([ora,riga(ora,0,null,skLocale(g.cena,t("Cena"),"c",g))]);
  h+=sera.sort(function(a,b){return a[0]-b[0]}).map(function(x){return x[1]}).join("")+"</ol>";
  var l=scelti(liberi.filter(function(x){return x.e.c!==O.nome}),6),cit=D.ev[O.pv];
  h+='<section class="zona"><h2>'+t("Nei dintorni")+"</h2>"+(l.length?"<p>"+t("Mostre, visite e spettacoli di {d}, presi da Events.",{d:data(g.giorno)})+'</p><div class="lista">'+l.map(function(x){return skEvento(x.e,false,x.certo)}).join("")+"</div>":"<p>"+t("Per {d} Events non ha appuntamenti nei paesi vicini.",{d:data(g.giorno)})+"</p>")+(cit?'<p style="margin-top:12px"><a href="https://achevents.com/'+cit+'/" target="_blank" rel="noopener">'+t("Tutti gli eventi della provincia")+"</a></p>":"")+"</section>";
  $("#giornata").innerHTML=h;
  T("[data-togli]").forEach(function(b){b.onclick=function(){tocca(function(){var id=b.dataset.togli;O_.fissi[QUALE]=O_.fissi[QUALE].filter(function(x){return x!==id});O_.via[id]=1})}});
  T("[data-metti]").forEach(function(b){b.onclick=function(){tocca(function(){O_.fissi[QUALE].push(b.dataset.metti)});dici(t("Aggiunto al giorno"))}});
  T("[data-cambia]").forEach(function(b){b.onclick=function(){var id=b.dataset.cambia,p=M.cambia(D,O,G,QUALE,id);if(!p)return dici(t("Non ci sono altri luoghi adatti qui vicino"));tocca(function(){O_.via[id]=1;O_.fissi[QUALE]=O_.fissi[QUALE].map(function(x){return x===id?p.id:x})});dici(t("Al suo posto: {n}",{n:p.n}))}});
  T("[data-siede]").forEach(function(b){b.onclick=function(){APERTI={};tocca(function(){O_.tavole[b.dataset.siede+QUALE]=b.dataset.id})}});
  T("details.altri").forEach(function(d){d.ontoggle=function(){APERTI[d.dataset.k+QUALE]=d.open}});
  T("[data-raggio]").forEach(function(b){b.onclick=function(){S.k=b.dataset.raggio;segna();O.mangia=+S.k;ridisegna()}});
  T("[data-libera]").forEach(function(b){b.onclick=function(){S.tp=[];S.gd=[];segna();O.tipi=S.tp;O.guide=S.gd;ridisegna()}});
  mappa(g);tavoleVere(g).then(function(ok){if(ok&&G[QUALE]===g)percorso(g)})}
function tocca(f){f();O_.toccato=true;ridisegna()}
function ridisegna(){var y=scrollY;calcola();disegna();scrollTo(0,y)}

/* ---- la mappa ---- */
function punti(g){var l=g.righe.map(function(r){return r.x.q});if(O.modo==="a"&&l.length)l=[O.base].concat(l);return l}
function mappa(g,linea){if(carta){carta.remove();carta=null}
  carta=L.map("carta",{scrollWheelZoom:false});L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>'}).addTo(carta);
  var q=punti(g);strato=L.polyline(q,{color:"#2e5a3b",weight:4,opacity:.75,dashArray:"4 8"}).addTo(carta);
  g.righe.forEach(function(r){L.marker(r.x.q,{title:r.x.n,icon:L.divIcon({className:"",iconSize:[28,28],html:'<div class="num'+(r.x.t==="locale"?" oro":r.x.t==="evento"?" blu":"")+'">'+r.num+"</div>"})}).addTo(carta).bindPopup("<b>"+esc(r.x.n)+"</b><br>"+M.hhmm(r.a))});
  if(q.length>1)carta.fitBounds(q,{padding:[32,32],maxZoom:16});else carta.setView(q[0]||O.base,15);
  $("#gmaps").href=M.mappe(q,pezzi(g).some(function(p){return !p.pie})?"a":"p");$("#gmaps").hidden=!q.length;tempi(g)}
function tempi(g){var m=0,k=0,vero=true,n=0;g.righe.forEach(function(r){if(r.s){n++;m+=r.s.m;k+=r.s.k;if(!r.s.vero)vero=false}});
  $("#tempi").textContent=n?t("{m} di strada in tutto, {k} km.",{m:minuti(m),k:num(k)})+" "+t(vero?"Percorso sulle strade di OpenStreetMap.":"Stima: su Google Maps vedi i tempi veri."):""}
/* i tempi veri: le strade di OpenStreetMap (servizio FOSSGIS, al massimo una richiesta al secondo). Se non risponde resta la stima */
var memoria={},ultima=0;
/* in auto i tratti brevi si fanno a piedi (nei centri storici l'auto gira intorno alle mura): ogni pezzo chiede la strada giusta */
function pezzi(g){var q=punti(g),P=[];for(var i=0;i+1<q.length;i++){var pie=O.modo==="p"||M.strada(q[i],q[i+1],"a").piedi,u=P[P.length-1];if(u&&u.pie===pie)u.q.push(q[i+1]);else P.push({pie:pie,q:[q[i],q[i+1]]})}return P}
function chiedi(p){var k=(p.pie?"foot":"car")+"/route/v1/driving/"+p.q.map(function(x){return x[1]+","+x[0]}).join(";");
  if(memoria[k])return Promise.resolve(memoria[k]);return osrm(k+"?overview=full&geometries=geojson").then(function(j){return memoria[k]=j.routes[0]})}
/* le distanze vere dei locali: una sola domanda per pasto (dalla tappa ai 16 locali migliori lì intorno, andata e ritorno in un percorso solo: la tabella delle distanze del servizio non risponde alle pagine). Chi sta oltre la distanza scelta esce */
var VERE={},CHIESTI={};
function tavoleVere(g){var da=[g.qPranzo,g.qCena].filter(Boolean).filter(function(q){return !CHIESTI[q+O.modo]});if(!da.length)return Promise.resolve(true);
  return Promise.all(da.map(function(q){var l=D.r.filter(function(r){return !VERE[q+">"+r.id]&&M.km(q,r.q)<=Math.max(O.mangia,1)&&M.piace(r,O)}).sort(function(a,b){return M.km(q,a.q)-M.km(q,b.q)}).slice(0,60).sort(function(a,b){return b.s-a.s}).slice(0,16);CHIESTI[q+O.modo]=1;if(!l.length)return 0;
    return Promise.all([true,false].map(function(pie){var L=l.filter(function(r){return (O.modo==="p"||M.strada(q,r.q,O.modo).piedi)===pie});if(!L.length)return 0;
      var giro=[];L.forEach(function(r){giro.push(q,r.q)});function via(){return osrm((pie?"foot":"car")+"/route/v1/driving/"+giro.map(function(x){return x[1]+","+x[0]}).join(";")+"?overview=false")}
      return via().catch(via).then(function(j){L.forEach(function(r,i){var l=j.routes[0].legs[i*2];VERE[q+">"+r.id]={k:l.distance/1000,m:Math.round(l.duration/60)+(pie?0:5),piedi:pie,vero:1}});return 1}).catch(function(){return 0})}))}))
  .then(function(x){if(G[QUALE]===g&&JSON.stringify(x).indexOf("1")>=0){var q=QUALE;ridisegna();return false}return true}).catch(function(){return true})}
function osrm(k){var att=Math.max(0,ultima+1100-Date.now());ultima=Date.now()+att;return new Promise(function(ok){setTimeout(ok,att)}).then(function(){var c=new AbortController(),z=setTimeout(function(){c.abort()},7000);
  return fetch("https://routing.openstreetmap.de/routed-"+k,{signal:c.signal}).then(function(r){return r.json()}).then(function(j){clearTimeout(z);if(j.code!=="Ok")throw 0;return j})})}
function percorso(g){var P=pezzi(g);if(!P.length)return;if(g.linea)return traccia(g);
  Promise.all(P.map(chiedi)).then(function(R){if(G[QUALE]!==g)return;var tr=[],linea=[];
    R.forEach(function(r,i){r.legs.forEach(function(l){tr.push({m:Math.round(l.duration/60)+(P[i].pie?0:5),k:l.distance/1000,piedi:P[i].pie,vero:1})});linea=linea.concat(r.geometry.coordinates.map(function(c){return [c[1],c[0]]}))});
    g.linea=linea;var y=scrollY;M.rifai(g,O,tr);giorno();scrollTo(0,y)}).catch(function(){})}
function traccia(g){strato.setLatLngs(g.linea);strato.setStyle({dashArray:null})}

fetch("comuni.json").then(function(r){return r.json()}).then(function(j){IDX=j;segna();var dv=new URLSearchParams(location.hash.slice(1)).get("dove");if(leggiLink())crea();else if(dv)prendi(dv)}).catch(function(){dici(t("Non riesco a scaricare l'elenco dei comuni"))});
addEventListener("hashchange",function(){if(leggiLink())crea()});
/* i testi scritti nella pagina */
if(EN){T("[data-t]").forEach(function(e){e.textContent=t(e.textContent)});$("#citta").placeholder=t($("#citta").placeholder);document.title=t("Organizza il viaggio")+" · Ach's Places"}
(function(){var b=$("#lingua"),n=EN?"it":"en";b.textContent=n.toUpperCase();b.lang=n;b.title=EN?"Versione italiana":"English version";b.href="?lang="+n;b.onclick=function(e){e.preventDefault();try{localStorage.setItem("lang",n)}catch(x){}location.href=location.pathname+"?lang="+n+location.hash}})();
segna();
})();
