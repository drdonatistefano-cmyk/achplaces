/* Organizza il viaggio: la pagina (25/12/2026, prototipo). Il calcolo è in motore.js. */
(function(){
"use strict";
var M=VIAGGIO,$=function(s,r){return (r||document).querySelector(s)},T=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var oggi=(function(){var d=new Date();return d.getFullYear()+"-"+("0"+(d.getMonth()+1)).slice(-2)+"-"+("0"+d.getDate()).slice(-2)})();
var S={c:"",d:M.piu(oggi,1),g:"1",m:"",r:"giusto",i:[]},IDX=null,D=null,G=null,O=null,QUALE=0,carta=null,strato=null,FILE={},MEZZO=false;
var GG=["domenica","lunedì","martedì","mercoledì","giovedì","venerdì","sabato"],MM=["gennaio","febbraio","marzo","aprile","maggio","giugno","luglio","agosto","settembre","ottobre","novembre","dicembre"];
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function web(u){return /^https?:\/\//.test(u||"")?esc(u):""}
function data(g){return GG[M.settimana(g)]+" "+(+g.slice(8))+" "+MM[+g.slice(5,7)-1]}
function pia(s){return s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z0-9]+/g," ").trim()}
function dici(t){var e=$("#detto");e.textContent=t;e.hidden=false;clearTimeout(dici.t);dici.t=setTimeout(function(){e.hidden=true},3200)}
function minuti(m){return m<60?m+" min":(m/60|0)+" h"+(m%60?" "+m%60:"")}

/* ---- il modulo ---- */
function comune(slug){return IDX&&IDX.comuni.find(function(c){return c[2]===slug})}
function segna(){T(".scelte").forEach(function(b){var k=b.dataset.k;T("button",b).forEach(function(x){x.setAttribute("aria-pressed",k==="i"?S.i.indexOf(+x.dataset.v)>=0:S[k]===x.dataset.v)})});$("#data").value=S.d;$("#crea").disabled=!S.c}
function prendi(slug){var c=comune(slug);if(!c)return;S.c=slug;$("#citta").value=c[0]+" ("+c[1]+")";$("#sugg").hidden=true;$("#citta").setAttribute("aria-expanded","false");if(!MEZZO)S.m=c[5]>=8?"p":"a";segna()}
T(".scelte button").forEach(function(b){b.onclick=function(){var k=b.parentNode.dataset.k,v=b.dataset.v;if(k==="i"){v=+v;var p=S.i.indexOf(v);if(p<0)S.i.push(v);else S.i.splice(p,1)}else{S[k]=v;if(k==="m")MEZZO=true}segna()}});
T("[data-c]").forEach(function(b){b.onclick=function(){prendi(b.dataset.c)}});
$("#data").min=oggi;$("#data").onchange=function(){if(this.value)S.d=this.value};
var su=-1;
$("#citta").oninput=function(){S.c="";segna();su=-1;var q=pia(this.value),e=$("#sugg");if(q.length<2||!IDX){e.hidden=true;return}
  var l=IDX.comuni.map(function(c){var n=pia(c[0]),p=n.indexOf(q);return p<0||(p>0&&n[p-1]!==" ")?null:[(p?1e4:0)+(n===q?-1e4:0)-c[5],c]}).filter(Boolean).sort(function(a,b){return a[0]-b[0]}).slice(0,6);
  e.innerHTML=l.length?l.map(function(x){var c=x[1];return '<button type="button" role="option" data-s="'+c[2]+'"><span>'+esc(c[0])+" ("+c[1]+')</span><small>'+c[5]+(c[5]===1?" luogo":" luoghi")+"</small></button>"}).join(""):'<button type="button" disabled>Nessun comune con questo nome</button>';
  e.hidden=false;this.setAttribute("aria-expanded","true");T("[data-s]",e).forEach(function(b){b.onclick=function(){prendi(b.dataset.s)}})};
$("#citta").onkeydown=function(ev){var l=T("#sugg [data-s]");if($("#sugg").hidden||!l.length)return;if(ev.key==="ArrowDown"||ev.key==="ArrowUp"){ev.preventDefault();su=(su+(ev.key==="ArrowDown"?1:-1)+l.length)%l.length;l.forEach(function(b,i){b.classList.toggle("su",i===su)})}else if(ev.key==="Enter"){ev.preventDefault();prendi(l[Math.max(0,su)].dataset.s)}else if(ev.key==="Escape")$("#sugg").hidden=true};
document.addEventListener("click",function(e){if(!e.target.closest(".dove"))$("#sugg").hidden=true});
$("#vicino").onclick=function(){if(!navigator.geolocation)return dici("Il telefono non dà la posizione");navigator.geolocation.getCurrentPosition(function(p){var q=[p.coords.latitude,p.coords.longitude],m=null,b=1e9;IDX.comuni.forEach(function(c){var d=M.km(q,[c[3],c[4]])-Math.min(c[5],20)*.15;if(d<b){b=d;m=c}});if(m)prendi(m[2])},function(){dici("Non riesco a leggere la posizione: scrivi il nome del posto")})};
$("#modulo").onsubmit=function(e){e.preventDefault();if(!S.c)return;delete O_.fissi;O_={via:{},tavole:{},tolti:0};QUALE=0;crea(true)};

/* ---- il viaggio ---- */
var O_={via:{},tavole:{}};
function scarica(pv){return FILE[pv]||(FILE[pv]=fetch("d/"+pv+".json").then(function(r){if(!r.ok)throw 0;return r.json()}).catch(function(e){delete FILE[pv];throw e}))}
function crea(vai){var c=comune(S.c);if(!c)return;var base=[c[3],c[4]],pv={};pv[c[1]]=1;
  if(S.m==="a")IDX.comuni.forEach(function(x){if(M.km(base,[x[3],x[4]])<M.RAGGIO.a+5)pv[x[1]]=1});
  var k=Object.keys(pv);$("#crea").textContent="Preparo il viaggio…";
  Promise.all(k.map(scarica)).then(function(f){var file={};k.forEach(function(p,i){file[p]=f[i]});D=M.leggi(file);
    O={base:base,nome:c[0],pv:c[1],giorno:S.d,giorni:+S.g,modo:S.m||"p",ritmo:S.r,cat:S.i,via:O_.via,tavole:O_.tavole,fissi:O_.fissi};calcola();disegna();
    if(vai){$("#viaggio").scrollIntoView();$("#viaggio h1").focus({preventScroll:true})}
  }).catch(function(e){if(e)console.error(e);dici("Non riesco a scaricare i dati: controlla la rete e riprova")}).then(function(){$("#crea").textContent="Crea il viaggio"})}
function calcola(){O.via=O_.via;O.tavole=O_.tavole;O.fissi=O_.fissi;G=M.componi(D,O);if(!O_.fissi)O_.fissi=G.map(function(g){return ids(g)});scriviLink()}
function ids(g){return g.righe.filter(function(r){return r.x.t!=="locale"}).map(function(r){return r.x.id}).concat(g.sera.map(function(e){return e.id}))}

/* il link porta tutto il viaggio: chi lo apre vede le stesse tappe */
function scriviLink(){var h=new URLSearchParams();["c","d","g","m","r"].forEach(function(k){h.set(k,S[k])});if(S.i.length)h.set("i",S.i.join(""));
  if(O_.toccato){h.set("t",O_.fissi.map(function(l){return l.join("~")}).join("|"));var tv=Object.keys(O_.tavole);if(tv.length)h.set("v",tv.map(function(k){return k+O_.tavole[k]}).join("|"))}
  history.replaceState(null,"","#"+h)}
function leggiLink(){var h=new URLSearchParams(location.hash.slice(1));if(!h.get("c")||!comune(h.get("c")))return false;
  if(/^[1-3]$/.test(h.get("g")))S.g=h.get("g");if(M.RITMO[h.get("r")])S.r=h.get("r");if(/^\d{4}-\d\d-\d\d$/.test(h.get("d"))&&!isNaN(new Date(h.get("d"))))S.d=h.get("d");
  S.i=(h.get("i")||"").split("").map(Number).filter(function(n,p,a){return n<=4&&a.indexOf(n)===p&&h.get("i")});if(/^[pa]$/.test(h.get("m"))){S.m=h.get("m");MEZZO=true}
  O_={via:{},tavole:{}};if(h.get("t")){O_.toccato=true;O_.fissi=h.get("t").split("|").map(function(x){return x?x.split("~"):[]});(h.get("v")||"").split("|").forEach(function(x){if(x)O_.tavole[x.slice(0,2)]=x.slice(2)})}
  prendi(h.get("c"));return true}

function dormi(g){return g.righe.filter(function(r){return r.x.t==="luogo"}).length}
function disegna(){var v=$("#viaggio"),n=G.reduce(function(a,g){return a+dormi(g)},0);v.hidden=false;
  if(!n){v.innerHTML='<div class="testa" style="margin-top:28px"><div><h1 tabindex="-1">Qui non ho abbastanza luoghi</h1><p>'+(S.m==="p"?"A piedi, intorno a "+esc(O.nome)+", la guida non ha luoghi adatti a queste scelte. In auto si arriva a quelli dei paesi vicini.":"Prova a togliere qualche preferenza.")+'</p></div>'+(S.m==="p"?'<button class="btn pieno" id="auto">Prova in auto</button>':"")+"</div>";if($("#auto"))$("#auto").onclick=function(){S.m="a";MEZZO=true;segna();O_={via:{},tavole:{}};crea()};return}
  v.innerHTML='<div class="testa" style="margin-top:30px"><div><h1 tabindex="-1" style="outline:0">'+(O.giorni===1?"Un giorno":O.giorni===2?"Due giorni":"Tre giorni")+" a "+esc(O.nome)+"</h1><p>"+n+(n===1?" luogo":" luoghi")+", "+(O.modo==="p"?"a piedi":"in auto")+", da "+data(O.giorno)+'</p></div><button class="btn" id="manda">Condividi</button><button class="btn" id="stampa">Stampa</button></div>'+
   (O.giorni>1?'<div class="giorni" role="tablist" aria-label="Giorni">'+G.map(function(g,i){return '<button role="tab" aria-selected="'+(i===QUALE)+'" data-g="'+i+'">Giorno '+(i+1)+"<small>"+data(g.giorno)+"</small></button>"}).join("")+"</div>":"")+
   '<div class="due"><div class="destra"><div class="carta" id="carta" role="img" aria-label="Mappa con le tappe numerate"></div><div class="sottocarta"><p id="tempi"></p><a class="btn pieno" id="gmaps" target="_blank" rel="noopener">Apri in Google Maps</a></div></div><div id="giornata"></div></div>'+
   '<p class="piede">Le tappe vengono da Places, i locali da Dinners, i piatti da Dishes, gli eventi da Events (dati del '+esc(IDX.agg.split("-").reverse().join("/"))+'). I tempi di visita sono stime. Gli orari di apertura sono calcolati solo dove vedi «Aperto»: per gli altri luoghi e per i ristoranti controlla prima di partire. <a href="https://www.openstreetmap.org/fixthemap" target="_blank" rel="noopener">Segnala un errore della mappa</a></p>';
  T("[data-g]",v).forEach(function(b){b.onclick=function(){QUALE=+b.dataset.g;disegna()}});
  $("#manda").onclick=function(){var u=location.href;if(navigator.share)navigator.share({title:document.title,url:u}).catch(function(){});else if(navigator.clipboard)navigator.clipboard.writeText(u).then(function(){dici("Link copiato: chi lo apre vede questo viaggio")},function(){dici("Copia il link dalla barra in alto")});else dici("Copia il link dalla barra in alto")};
  $("#stampa").onclick=function(){print()};
  giorno()}

function strada(s){return s.m<1?"Lì accanto":(s.piedi?"A piedi ":"In auto ")+minuti(s.m)+", "+(s.k<1?Math.max(50,Math.round(s.k*20)*50)+" m":s.k.toFixed(1).replace(".",",")+" km")+(s.vero?"":" (stima)")}
function fascia(e){return e.dal===e.al?"":(e.al.slice(8)|0)+" "+MM[+e.al.slice(5,7)-1]}
function skLuogo(r){var p=r.x,im=p.foto?'<img src="../'+(p.foto===2?"g/":"f/")+encodeURIComponent(p.id)+'.webp" alt="" loading="lazy">':"",u=web(p.orari);
  return '<div class="sk'+(im?"":" senza")+'">'+im+'<div class="dentro"><h3>'+r.num+". "+esc(p.n)+'</h3><div class="riga">'+[p.c!==O.nome?esc(p.c):"",minuti(p.min),p.gratis?"Gratis":"",p.unesco?"UNESCO":"",r.ap&&r.ap.length?"Aperto "+r.ap.map(function(f){return M.hhmm(f[0])+"-"+M.hhmm(f[1])}).join(" e "):""].filter(Boolean).join(" · ")+"</div>"+(p.perche?"<p>"+esc(p.perche)+"</p>":"")+
   (r.avvisi||[]).map(function(a){return '<div class="att">'+esc(a)+"</div>"}).join("")+
   '</div><div class="fila"><a href="../scorri/#luogo-'+encodeURIComponent(p.id)+'">Scheda</a>'+(u?'<a href="'+u+'" target="_blank" rel="noopener">Orari</a>':"")+'<button data-cambia="'+esc(p.id)+'">Cambia</button><button class="via" data-togli="'+esc(p.id)+'">Togli</button></div></div>'}
function pagDin(r){return "https://achdinners.com/"+(r.pag?"locale/"+r.pag+"/":"provincia/"+r.pv.toLowerCase()+"/")}
function skLocale(r,che,k,g){var alt=k==="p"?g.altPranzo:g.altCena,p=k==="p"?g.piatto:null;
  return '<div class="sk senza cibo"><div class="dentro"><div class="che">'+che+"</div>"+(r?'<h3>'+(k==="p"&&r.num?r.num+". ":"")+esc(r.n)+'</h3><div class="riga">'+[r.c!==O.nome?esc(r.c):"",esc(r.cu),r.fam.length?"Segnalato da "+esc(r.fam.join(", ")):""].filter(Boolean).join(" · ")+'</div><div class="fila"><a href="'+pagDin(r)+'" target="_blank" rel="noopener">Scheda su Dinners</a>'+(alt.length>1?'<button data-tavola="'+k+'">Un altro locale</button>':"")+"</div>":'<p>Qui vicino Dinners non ha locali segnalati dalle guide. <a href="https://achdinners.com/provincia/'+O.pv.toLowerCase()+'/" target="_blank" rel="noopener">Guarda quelli della provincia</a></p>')+
   (p?'<div class="piatto">Il piatto da cercare: <a href="https://achdishes.com/r/'+encodeURIComponent(p.pag)+'.html" target="_blank" rel="noopener">'+esc(p.n)+"</a>"+(p.ric.length?" ("+esc(p.ric.join(", "))+")":"")+". Non sappiamo se è nel menu di questo locale.</div>":"")+"</div></div>"}
function skEvento(e,dentro,certo){var nm={s:"Spettacolo",m:"Mostra",v:"Visita guidata"}[e.tipo],u=web(e.link);
  return '<div class="sk senza ev"><div class="dentro"><div class="che">'+nm+(/\d/.test(e.ora)&&e.tipo!=="m"?", ore "+esc(e.ora):"")+"</div><h3>"+(e.num?e.num+". ":"")+esc(e.n)+'</h3><div class="riga">'+esc([e.luogo!==e.c?e.luogo:"",e.c].filter(Boolean).join(", "))+(fascia(e)?" · fino al "+fascia(e):"")+"</div>"+(certo===false?'<div class="att">In cartellone in questo periodo: controlla che ci sia proprio quel giorno.</div>':"")+
   '<div class="fila">'+(u?'<a href="'+u+'" target="_blank" rel="noopener">Dettagli</a>':"")+(dentro?'<button class="via" data-togli="'+esc(e.id)+'">Togli</button>':'<button data-metti="'+esc(e.id)+'">Aggiungi al giorno</button>')+"</div></div></div>"}

function giorno(){var g=G[QUALE],n=0,h=g.avvisi.map(function(a){return '<div class="avviso">'+esc(a)+"</div>"}).join("")+'<ol class="tappe">',ev={};g.eventi.forEach(function(x){ev[x.e.id]=x.certo});
  function riga(ora,fine,s,dentro){return '<li class="tappa">'+(s?'<div class="strada">'+strada(s)+"</div>":"")+'<div class="ora">'+M.hhmm(ora)+(fine?"<small>"+M.hhmm(fine)+"</small>":"")+"</div>"+dentro+"</li>"}
  g.righe.forEach(function(r,i){r.num=r.x.num=++n;h+=riga(r.a,r.b,r.s,r.x.t==="luogo"?skLuogo(r):r.x.t==="evento"?skEvento(r.x,true,ev[r.x.id]):skLocale(r.x,"Pranzo","p",g));
    if(g.pausa===i)h+=riga(r.b,r.b+M.PRANZO,null,skLocale(null,"Pranzo","p",g))});
  g.sera.forEach(function(e){delete e.num});
  var ora=g.cenaAlle,prima=g.sera.map(function(e){return M.minutiOra(e.ora)}).filter(function(m){return m&&m>=1200})[0];if(prima&&prima<ora+95)ora=Math.max(1110,prima-100);
  var sera=g.sera.map(function(e){return [M.minutiOra(e.ora)||1260,riga(M.minutiOra(e.ora)||1260,0,null,skEvento(e,true,ev[e.id]))]});sera.push([ora,riga(ora,0,null,skLocale(g.cena,"Cena","c",g))]);
  h+=sera.sort(function(a,b){return a[0]-b[0]}).map(function(x){return x[1]}).join("")+"</ol>";
  var messi=O_.fissi[QUALE],l=g.eventi.filter(function(x){return messi.indexOf(x.e.id)<0}),inc=0,sp=l.filter(function(x){return x.e.tipo==="s"&&(x.certo||++inc<3)}).slice(0,4),mo=l.filter(function(x){return x.e.tipo!=="s"}).slice(0,4),cit=D.ev[O.pv];
  h+='<section class="zona"><h2>Quel giorno in zona</h2>'+(sp.length+mo.length?"<p>Mostre, visite e spettacoli di "+data(g.giorno)+', presi da Events.</p><div class="lista">'+mo.concat(sp).map(function(x){return skEvento(x.e,false,x.certo)}).join("")+"</div>":"<p>Per "+data(g.giorno)+" Events non ha ancora appuntamenti qui vicino.</p>")+(cit?'<p style="margin-top:12px"><a href="https://achevents.com/'+cit+'/" target="_blank" rel="noopener">Tutti gli eventi della provincia</a></p>':"")+"</section>";
  $("#giornata").innerHTML=h;
  T("[data-togli]").forEach(function(b){b.onclick=function(){tocca(function(){var id=b.dataset.togli;O_.fissi[QUALE]=O_.fissi[QUALE].filter(function(x){return x!==id});O_.via[id]=1})}});
  T("[data-metti]").forEach(function(b){b.onclick=function(){tocca(function(){O_.fissi[QUALE].push(b.dataset.metti)});dici("Aggiunto al giorno")}});
  T("[data-cambia]").forEach(function(b){b.onclick=function(){var id=b.dataset.cambia,p=M.cambia(D,O,G,QUALE,id);if(!p)return dici("Non ci sono altri luoghi adatti qui vicino");tocca(function(){O_.via[id]=1;O_.fissi[QUALE]=O_.fissi[QUALE].map(function(x){return x===id?p.id:x})});dici("Al suo posto: "+p.n)}});
  T("[data-tavola]").forEach(function(b){b.onclick=function(){var k=b.dataset.tavola,l=k==="p"?g.altPranzo:g.altCena,ora=(k==="p"?g.pranzo:g.cena).id,altra=k==="p"?g.cena:g.pranzo,i=0;l=l.filter(function(r){return !altra||r.id!==altra.id}).slice(0,8);l.forEach(function(r,j){if(r.id===ora)i=j});var r=l[(i+1)%l.length];tocca(function(){O_.tavole[k+QUALE]=r.id})}});
  mappa(g);percorso(g)}
function tocca(f){f();O_.toccato=true;var y=scrollY;calcola();disegna();scrollTo(0,y)}

/* ---- la mappa ---- */
function punti(g){var l=g.righe.map(function(r){return r.x.q});if(O.modo==="a"&&l.length)l=[O.base].concat(l);return l}
function mappa(g,linea){if(carta){carta.remove();carta=null}
  carta=L.map("carta",{scrollWheelZoom:false});L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>'}).addTo(carta);
  var q=punti(g);strato=L.polyline(q,{color:"#2e5a3b",weight:4,opacity:.75,dashArray:"4 8"}).addTo(carta);
  g.righe.forEach(function(r){L.marker(r.x.q,{title:r.x.n,icon:L.divIcon({className:"",iconSize:[28,28],html:'<div class="num'+(r.x.t==="locale"?" oro":r.x.t==="evento"?" blu":"")+'">'+r.num+"</div>"})}).addTo(carta).bindPopup("<b>"+esc(r.x.n)+"</b><br>"+M.hhmm(r.a))});
  if(q.length>1)carta.fitBounds(q,{padding:[32,32],maxZoom:16});else carta.setView(q[0]||O.base,15);
  $("#gmaps").href=M.mappe(q,pezzi(g).some(function(p){return !p.pie})?"a":"p");$("#gmaps").hidden=!q.length;tempi(g)}
function tempi(g){var m=0,k=0,vero=true,n=0;g.righe.forEach(function(r){if(r.s){n++;m+=r.s.m;k+=r.s.k;if(!r.s.vero)vero=false}});
  $("#tempi").textContent=n?minuti(m)+" di strada in tutto, "+k.toFixed(1).replace(".",",")+" km."+(vero?" Percorso sulle strade di OpenStreetMap.":" Stima: su Google Maps vedi i tempi veri."):""}
/* i tempi veri: le strade di OpenStreetMap (servizio FOSSGIS, al massimo una richiesta al secondo). Se non risponde resta la stima */
var memoria={},ultima=0;
/* in auto i tratti brevi si fanno a piedi (nei centri storici l'auto gira intorno alle mura): ogni pezzo chiede la strada giusta */
function pezzi(g){var q=punti(g),P=[];for(var i=0;i+1<q.length;i++){var pie=O.modo==="p"||M.strada(q[i],q[i+1],"a").piedi,u=P[P.length-1];if(u&&u.pie===pie)u.q.push(q[i+1]);else P.push({pie:pie,q:[q[i],q[i+1]]})}return P}
function chiedi(p){var k=(p.pie?"foot":"car")+"/route/v1/driving/"+p.q.map(function(x){return x[1]+","+x[0]}).join(";");
  if(memoria[k])return Promise.resolve(memoria[k]);var att=Math.max(0,ultima+1100-Date.now());ultima=Date.now()+att;
  return new Promise(function(ok){setTimeout(ok,att)}).then(function(){var c=new AbortController(),t=setTimeout(function(){c.abort()},7000);
    return fetch("https://routing.openstreetmap.de/routed-"+k+"?overview=full&geometries=geojson",{signal:c.signal}).then(function(r){return r.json()}).then(function(j){clearTimeout(t);if(j.code!=="Ok")throw 0;return memoria[k]=j.routes[0]})})}
function percorso(g){var P=pezzi(g);if(!P.length)return;if(g.linea)return traccia(g);
  Promise.all(P.map(chiedi)).then(function(R){if(G[QUALE]!==g)return;var tr=[],linea=[];
    R.forEach(function(r,i){r.legs.forEach(function(l){tr.push({m:Math.round(l.duration/60)+(P[i].pie?0:5),k:l.distance/1000,piedi:P[i].pie,vero:1})});linea=linea.concat(r.geometry.coordinates.map(function(c){return [c[1],c[0]]}))});
    g.linea=linea;var y=scrollY;M.rifai(g,O,tr);giorno();scrollTo(0,y)}).catch(function(){})}
function traccia(g){strato.setLatLngs(g.linea);strato.setStyle({dashArray:null})}

fetch("comuni.json").then(function(r){return r.json()}).then(function(j){IDX=j;segna();var dv=new URLSearchParams(location.hash.slice(1)).get("dove");if(leggiLink())crea();else if(dv)prendi(dv)}).catch(function(){dici("Non riesco a scaricare l'elenco dei comuni")});
addEventListener("hashchange",function(){if(leggiLink())crea()});
segna();
})();
