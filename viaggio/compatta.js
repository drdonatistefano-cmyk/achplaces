/* PROTOTIPO «viaggio compatto» (Stefano 26/12/2026 9:26: «tutta la raccolta di luoghi e quant'altro un po' più compatta», modalità elenco,
   filtri per eventi, luoghi eccetera, cartina «sicuramente più grande»). Dati, calcolo, mappa e schede sono quelli veri del viaggio:
   qui cambia solo l'elenco. Quattro modi: 1 Mappa alta, 2 Foglio, 3 Gruppi, 4 Fitto. Solo italiano, non collegato al sito. */
(function(){"use strict";
var $=V.$,e=V.esc,M=V.M,t=V.t,B=document.body,COL=["#1f6b4f","#b0481a","#3c56a8"];
var MODI=["Mappa alta","Foglio","Gruppi","Fitto"],CHE=["Cartina grande sopra, elenco con le foto sotto","La cartina riempie lo schermo, l'elenco sale col dito","Luoghi, ristoranti ed eventi in gruppi da aprire","Cartina ancora più grande e righe più basse"],m=+new URLSearchParams(location.search).get("p")||0,COPERTINA=!m;if(m<1||m>4)m=1;
var TIPO="giorno",SUB="",APERTA="",CERCA="",LENTE=false,QUANTI=15,ALT=1,NOTA="",GRUPPI={giorno:1,luoghi:1,locali:0,eventi:0},ACCESI={luoghi:1,locali:1,eventi:1};
function ic(d,c){return '<svg class="'+(c||"ic")+'" viewBox="0 0 24 24" aria-hidden="true"><path d="'+d+'"/></svg>'}
var PIU="M12 5v14M5 12h14",OK="m5 12.500 4.500 4.500L19 7.500",GIU="m6 9 6 6 6-6",LEN="M10.500 4a6.500 6.500 0 1 0 0 13 6.500 6.500 0 0 0 0-13M20 20l-4.700-4.700",FORK="M7 3v5.500a2.500 2.500 0 0 0 5 0V3M9.500 3v18M17 21V3c-2 1.700-3 4.500-3 8h3";
var G={luoghi:"places",locali:"dinners",eventi:"events"},NOMI={giorno:"Il giorno",tutto:"Tutto",luoghi:"Luoghi",locali:"Ristoranti",eventi:"Eventi"};
function categoria(n){return function(x){return x.cat===n}}function premio(k){return function(x){return M.piace(x,{tipi:[],guide:[k]})}}function tipo(k){return function(x){return M.piace(x,{tipi:[k],guide:[]})}}
var FIL={luoghi:[["mon","Monumenti",categoria(0)],["mus","Musei",categoria(1)],["chi","Chiese",categoria(2)],["nat","Natura",categoria(3)],["tra","Tradizioni",categoria(4)],["gra","Gratis",function(x){return x.gratis}]],
  locali:[["trattoria","Trattorie",tipo("trattoria")],["ristorante","Ristoranti",tipo("ristorante")],["pizzeria","Pizzerie",tipo("pizzeria")],["pesce","Pesce",tipo("pesce")],["alta","Alta cucina",tipo("alta")],["mondo","Dal mondo",tipo("mondo")],["michelin","Michelin",premio("michelin")],["slowfood","Slow Food",premio("slowfood")],["gambero","Gambero Rosso",premio("gambero")]],
  eventi:[["s","Spettacoli",function(x){return x.tipo==="s"}],["m","Mostre",function(x){return x.tipo==="m"}],["v","Visite guidate",function(x){return x.tipo==="v"}]],
  tutto:[["pie","A piedi",function(x,v){return v.piedi&&v.k!=null}],["gra","Gratis",function(x){return x.gratis}]]};
function pasto(id){var g=V.G[V.q];return g.pranzo&&g.pranzo.id===id?"Pranzo":g.cena&&g.cena.id===id?"Cena":""}
function gruppo(x){return x.t==="luogo"?"luoghi":x.t==="locale"?"locali":"eventi"}
/* le voci di un tipo: quelle dei dintorni già calcolate dal viaggio; con la ricerca, tutte quelle che hanno quel nome */
function voci(k,sub){var l;
  if(CERCA.length>1){var q=V.pia(CERCA),g=V.G[V.q];l=[].concat(k==="tutto"||k==="luoghi"||k==="giorno"?V.D.l:[],k==="tutto"||k==="locali"||k==="giorno"?V.D.r:[],k==="tutto"||k==="eventi"||k==="giorno"?V.D.e.filter(function(x){return M.giorniEvento(x,g.giorno)}):[]).filter(function(x){return V.pia(x.n).indexOf(q)>=0||V.pia(x.c)===q}).map(function(x){var y=x.q||x.qc,s=y?M.strada(V.O.base,y,"a"):{k:null,m:0,piedi:true};return {x:x,k:s.k,m:s.m,piedi:s.piedi}}).sort(vicini);return l}
  l=k==="tutto"?mescola():prima(V.din[k]);var f=(FIL[k]||[]).filter(function(z){return z[0]===sub})[0];return f?l.filter(function(v){return f[2](v.x,v)}):l}
function vicini(a,b){return (a.k==null?999:a.k)-(b.k==null?999:b.k)}
/* a piedi: prima quello che si raggiunge a piedi, sempre dai più consigliati; così la cartina resta stretta */
function prima(l){return V.O.modo==="a"?l.slice():l.filter(function(v){return v.piedi}).concat(l.filter(function(v){return !v.piedi}))}
/* «Tutto»: due luoghi, un ristorante, un evento, sempre dai più consigliati */
function mescola(){var a=prima(V.din.luoghi),b=prima(V.din.locali),c=prima(V.din.eventi),r=[],i=0,j=0,k=0;while(i<a.length||j<b.length||k<c.length){if(i<a.length)r.push(a[i++]);if(i<a.length)r.push(a[i++]);if(j<b.length)r.push(b[j++]);if(k<c.length)r.push(c[k++])}return r}
function figura(x){if(x.t==="luogo"){var f=V.foto(x);return f?'<img class="fg" src="'+e(f.mini)+'" alt="" loading="lazy">':'<span class="fg luogo">'+V.tg("places")+"</span>"}return '<span class="fg '+x.t+'">'+V.tg(V.guida(x))+"</span>"}
function premi(x){var d=document.createElement("div");d.innerHTML=V.premi(x);var l=[].map.call(d.children,function(y){return y.textContent});return l.length?l[0]+(l.length>1?" +"+(l.length-1):""):""}
function dove(v){return v.k==null?"":V.strada(v)}
var CAT=["Monumento","Museo","Chiesa","Natura","Tradizioni"];
function breve(v){var x=v.x;return x.t==="luogo"?[CAT[x.cat],v.s||dove(v)].filter(Boolean).join(", "):x.t==="locale"?[V.tipo(x).split(",")[0],dove(v)].filter(Boolean).join(", "):[V.genere(x),V.quando(x)].filter(Boolean).join(", ")}
function terza(x){return x.t==="locale"?'<small class="oro">'+e(premi(x))+"</small>":x.t==="evento"?"<small>"+e((x.luogo||x.c)+(x.luogo&&x.c!==V.O.nome&&x.luogo!==x.c?", "+x.c:""))+"</small>":"<small>"+e([x.c!==V.O.nome?x.c:"",V.minuti(x.min)+" di visita",x.gratis?"gratis":""].filter(Boolean).join(", "))+"</small>"}
function tasto(az,v,et,cl,p){return '<button data-az="'+az+'" data-v="'+e(v)+'"'+(cl?' class="'+cl+'"':"")+(p==null?"":' aria-pressed="'+!!p+'"')+">"+et+"</button>"}
/* la riga aperta: i comandi che oggi sono sempre in vista su ogni riquadro */
function comandi(x){var d=V.dove(x.id),h=tasto("scheda",x.id,"Scheda","forte");
  if(x.t==="locale")h+=tasto("tavola","p"+V.q+"|"+x.id,"A pranzo","",pasto(x.id)==="Pranzo")+tasto("tavola","c"+V.q+"|"+x.id,"A cena","",pasto(x.id)==="Cena");
  else h+=V.G.map(function(g,i){return x.t==="evento"&&!M.giorniEvento(x,g.giorno)?"":'<button data-az="nel" data-v="'+i+"|"+e(x.id)+'" class="gn" style="--c:'+COL[i]+'" aria-pressed="'+(d===i)+'">'+V.data(g.giorno,2)+"</button>"}).join("")+(d===V.q?(x.t==="luogo"?tasto("cambia",x.id,"Cambia"):"")+tasto("togli",x.id,"Togli"):"");
  return '<div class="cmd">'+h+"</div>"}
function riga(v){var x=v.x,ap=APERTA===x.id,d=V.dove(x.id),p=pasto(x.id),c;
  c=d>=0?'<span class="gia" style="--c:'+COL[d]+'">'+V.data(V.G[d].giorno,2)+"</span>":p?'<span class="gia" style="--c:#8a6d1f">'+p+"</span>":x.t==="locale"?'<button class="piu" data-az="apririga" data-v="'+e(x.id)+'" aria-label="Scegli pranzo o cena: '+e(x.n)+'"><i>'+ic(PIU)+"</i></button>":'<button class="piu" data-az="nel" data-v="'+V.q+"|"+e(x.id)+'" aria-label="Metti nel giorno: '+e(x.n)+'"><i>'+ic(PIU)+"</i></button>";
  return '<div class="r'+(ap?" ap":"")+'" data-su="'+e(x.id)+'"><div class="r1"><button class="rt" data-az="apririga" data-v="'+e(x.id)+'" aria-expanded="'+ap+'">'+figura(x)+'<span class="tx"><b>'+e(x.n)+"</b><small>"+e(breve(v))+"</small>"+(m===4?"":terza(x))+"</span></button>"+c+"</div>"+(ap?(m===4?'<div class="in4">'+terza(x)+"</div>":"")+comandi(x):"")+"</div>"}
/* il giorno: una riga per tappa, con ora e numero come sulla mappa */
function giorno(){var g=V.G[V.q],l=[],n=0;g.righe.forEach(function(r){var lo=r.x.t==="locale";l.push({x:r.x,a:r.a,s:r.s,n:r.x.t==="luogo"?++n:0,p:lo?"Pranzo":"",av:[].concat(r.chiuso||[],(r.avvisi||[]).map(function(a){return a===r.x.nota?V.nota(r.x):a}))})});
  g.sera.forEach(function(x){l.push({x:x,a:M.minutiOra(x.ora)||1260,p:"",av:[]})});if(g.cena)l.push({x:g.cena,a:g.cenaAlle,p:"Cena",av:[]});l.sort(function(a,b){return a.a-b.a});
  var h=g.avvisi.map(function(a){return '<div class="avv">'+e(a)+"</div>"}).join("")+l.map(function(k){var x=k.x,ap=APERTA===x.id,mt=k.p?k.p+", "+V.tipo(x).split(",")[0].toLowerCase():x.t==="evento"?V.genere(x)+", "+(x.luogo||x.c):V.minuti(x.min)+" di visita"+(x.gratis?", gratis":"");
    return '<div class="r g'+(ap?" ap":"")+'" data-su="'+e(x.id)+'" data-p="'+e(x.id)+'" style="--c:'+COL[V.q]+'"><div class="r1"><button class="rt" data-az="apririga" data-v="'+e(x.id)+'" aria-expanded="'+ap+'"><time>'+M.hhmm(k.a)+'</time><i class="n'+(k.n?"":" logo")+'">'+(k.n||V.tg(V.guida(x)))+'</i><span class="tx"><b>'+e(x.n)+"</b><small>"+e(mt)+(k.s&&k.s.m>0&&m!==4?", "+e(V.strada(k.s)):"")+"</small></span>"+(m!==4&&x.t==="luogo"&&V.foto(x)?figura(x):"")+"</button></div>"+k.av.map(function(a){return '<div class="avv">'+e(a)+"</div>"}).join("")+(ap?comandi(x):"")+"</div>"}).join("");
  if(!g.pranzo)h+=vuoto("il pranzo");if(!g.cena)h+=vuoto("la cena");
  return h||'<p class="nul">Questo giorno è vuoto: aggiungi i luoghi dai filtri qui sopra.</p>'}
function vuoto(p){return '<button class="agg" data-az="filtro" data-v="locali">'+ic(PIU)+"Scegli "+p+"</button>"}
function fine(){return '<div class="fine">'+(V.piatti().length?tasto("piatti","","Piatti tipici"):"")+(V.G.length>1?tasto("menogiorno","","Elimina questo giorno"):"")+"</div>"}
function filtri(){var k=TIPO,l=FIL[k]||[],cont=function(z){return z==="giorno"?V.tappeIds().length:V.din[z]?V.din[z].length:0},h;
  if(m===3)h=["luoghi","locali","eventi"].map(function(z){return '<button data-az="accendi" data-v="'+z+'" aria-pressed="'+!!ACCESI[z]+'">'+V.tg(G[z])+NOMI[z]+"</button>"}).join("");
  else h=["giorno","tutto","luoghi","locali","eventi"].map(function(z){return '<button data-az="filtro" data-v="'+z+'" aria-pressed="'+(k===z)+'">'+(G[z]?V.tg(G[z]):z==="giorno"?'<i class="n" style="--c:'+COL[V.q]+'">'+(V.q+1)+"</i>":ic("M4 7h16M4 12h16M4 17h16"))+NOMI[z]+"</button>"}).join("");
  var le='<button class="len" data-az="lente" aria-label="Cerca per nome" aria-pressed="'+LENTE+'">'+ic(LEN)+"</button>";return (m===3?'<div class="f1">'+le+'<div class="ff">'+h+"</div></div>":'<div class="cinque">'+h+"</div>")+(LENTE?'<input id="cercac" type="search" placeholder="Cerca un luogo, un ristorante, un evento" aria-label="Cerca per nome" value="'+e(CERCA)+'">':"")+(m!==3&&l.length?'<div class="f1 sec">'+le+'<div class="ff f2">'+sotto(k,SUB)+"</div></div>":"")}
function sotto(k,s){return FIL[k].map(function(z){var n=V.din[k]?V.din[k].filter(function(v){return z[2](v.x,v)}).length:1;return n?'<button data-az="sub" data-v="'+k+"|"+z[0]+'" aria-pressed="'+(s===z[0])+'">'+z[1]+"</button>":""}).join("")}
function elenco(){if(CERCA.length>1){var c=voci("tutto");return c.length?c.slice(0,QUANTI).map(riga).join("")+altri(c):'<p class="nul">Nessun risultato qui intorno.</p>'}
  if(m===3)return ["giorno","luoghi","locali","eventi"].filter(function(k){return k==="giorno"||ACCESI[k]}).map(function(k){var a=GRUPPI[k],s=typeof a==="string"?a:"",l=k==="giorno"?[]:voci(k,s),n=k==="giorno"?V.tappeIds().length:l.length,q=GRUPPI["n"+k]||4;
    return '<section class="gr"><button class="gt" data-az="gruppo" data-v="'+k+'" aria-expanded="'+!!a+'">'+(G[k]?V.tg(G[k]):'<i class="n" style="--c:'+COL[V.q]+'">'+(V.q+1)+"</i>")+"<b>"+(k==="giorno"?"Giorno "+(V.q+1):NOMI[k])+"</b><small>"+n+(k==="giorno"?" tappe":" da scegliere")+"</small>"+ic(GIU)+"</button>"+(a?(FIL[k]?'<div class="ff f2">'+sotto(k,s)+"</div>":"")+(k==="giorno"?giorno()+fine():l.slice(0,q).map(riga).join("")+(l.length?"":'<p class="nul">Niente con questo filtro.</p>')+(l.length>q?tasto("piugruppo",k,"Mostra altri "+Math.min(10,l.length-q),"alt"):"")):"")+"</section>"}).join("");
  if(TIPO==="giorno")return giorno()+fine();var l=voci(TIPO,SUB);return l.length?l.slice(0,QUANTI).map(riga).join("")+altri(l):'<p class="nul">Niente con questo filtro.</p>'}
function altri(l){return l.length>QUANTI?tasto("piu15","","Mostra altri","alt"):""}
/* ---- la pagina ---- */
var tel=function(){return innerWidth<960},foglio=function(){return m===2&&tel()};
function altezze(){var f=$(".fisso"),H=f?f.getBoundingClientRect().height-60:500;return [118,Math.round(H*.46),H-6]}
function misura(){if(!foglio()){V.sotto=0;B.style.removeProperty("--fh");return}var a=altezze(),h=a[ALT];B.style.setProperty("--fh",h+"px");V.sotto=Math.min(h,a[1])}
function disegna(cima){var el=$("#elenco");if(!el||!V.G)return;var li=el.querySelector(".lista"),y=foglio()&&li?li.scrollTop:0,xs=[].map.call(document.querySelectorAll(".ff"),function(f){return f.scrollLeft}),fi=$(".fisso"),nel=tel()&&!foglio(),vec=$("#filtri");
  if(vec)vec.remove();var fl=document.createElement("div");fl.id="filtri";fl.innerHTML=filtri();
  el.innerHTML='<div class="mani">'+(foglio()?'<button class="man" data-az="maniglia" aria-label="Alza o abbassa l\'elenco"><i></i></button>':"")+'</div><div class="lista nastro"><section class="blocco" id="b-'+(m===3?"gruppi":TIPO+SUB)+'">'+elenco()+'</section><div id="dint"></div>'+NOTA+"</div>";
  if(nel)fi.appendChild(fl);else el.querySelector(".mani").appendChild(fl);
  [].forEach.call(document.querySelectorAll(".ff"),function(f,i){if(xs[i]&&!cima)f.scrollLeft=xs[i];var a=f.querySelector('[aria-pressed="true"]');if(cima&&a)f.scrollLeft=Math.max(0,a.offsetLeft-f.clientWidth/2+a.offsetWidth/2)});misura();
  if(cima){if(foglio())el.querySelector(".lista").scrollTop=0;else{var p=$(".piano").offsetTop-(tel()?50:131);if(scrollY>p)scrollTo(0,p)}}else if(foglio())el.querySelector(".lista").scrollTop=y;
  dispatchEvent(new Event("scroll"))}
var vera=V.vista;V.vista=function(perche){if(perche==="dintorni"){TIPO=V.scheda;SUB="";return disegna(true)}var y=scrollY,el=$("#elenco .lista"),fy=el?el.scrollTop:0;vera(perche);var n=$("#elenco .nota");NOTA=n?n.outerHTML:"";
  if(perche==="giorno"||perche==="nuovo"){APERTA="";QUANTI=15}disegna(perche==="nuovo");if(foglio()){var l=$("#elenco .lista");if(l)l.scrollTop=fy}else if(perche!=="nuovo")scrollTo(0,y)};
/* i riquadri in vista: servono alla mappa per accendere i punti sfumati */
V.riquadri=function(){var li=$("#elenco .lista"),f=$(".fisso");if(!li||!f)return [];var z=foglio()?li.getBoundingClientRect():null,su=z?z.top:tel()?f.getBoundingClientRect().bottom:131,giu=z?z.bottom:innerHeight-(tel()?64:0);
  return [].filter.call(li.querySelectorAll("[data-su]"),function(b){var r=b.getBoundingClientRect();return r.height>0&&Math.min(r.bottom,giu)-Math.max(r.top,su)>Math.min(r.height*.6,34)})};
/* ---- i tasti ---- */
var A=V.az;
A.filtro=function(k){TIPO=k;if(CERCA&&k==="giorno"||!CERCA)LENTE=false;CERCA=LENTE?CERCA:"";SUB="";APERTA="";QUANTI=15;if(foglio()&&ALT===0){ALT=1}disegna(true)};
A.sub=function(v){var p=v.split("|");if(m===3){GRUPPI[p[0]]=GRUPPI[p[0]]===p[1]?1:p[1];return disegna()}SUB=SUB===p[1]?"":p[1];QUANTI=15;APERTA="";disegna(true)};
A.accendi=function(k){ACCESI[k]=!ACCESI[k];disegna()};A.gruppo=function(k){GRUPPI[k]=GRUPPI[k]?0:1;disegna()};A.piugruppo=function(k){GRUPPI["n"+k]=(GRUPPI["n"+k]||4)+10;disegna()};
A.piu15=function(){QUANTI+=15;disegna()};A.lente=function(){LENTE=!LENTE;CERCA="";disegna();if(LENTE)$("#cercac").focus()};
A.apririga=function(id){APERTA=APERTA===id?"":id;disegna();if(APERTA){A.luce(id);var b=[].filter.call(document.querySelectorAll("#elenco [data-su]"),function(x){return x.dataset.su===id})[0];if(b&&foglio()){var l=$("#elenco .lista"),d=b.getBoundingClientRect().bottom-l.getBoundingClientRect().bottom;if(d>0)l.scrollTop+=d+8}else if(b){var o=b.getBoundingClientRect().bottom-(innerHeight-(tel()?64:0));var su=b.getBoundingClientRect().top-(tel()?$(".fisso").getBoundingClientRect().bottom:131+$(".mani").offsetHeight);if(su<0)scrollBy(0,su);else if(o>0)scrollBy(0,o+8)}}};
A.dintorni=function(k){A.filtro(k)};A.vai=function(){if(B.classList.contains("grande"))A.grande();if(m===3){GRUPPI.giorno=0;GRUPPI.luoghi=GRUPPI.luoghi||1;return disegna(true)}A.filtro("tutto")};
A.maniglia=function(){if(TR&&TR.mosso){TR=null;return}ALT=ALT===2?0:ALT+1;sposta()};
function sposta(){misura();setTimeout(function(){dispatchEvent(new Event("resize"));A.ricornice()},230)}
A.ricornice=function(){var c=$("#carta");if(c)dispatchEvent(new Event("scroll"))};
var TR=null;document.addEventListener("pointerdown",function(x){var b=x.target.closest(".man");if(!b||!foglio())return;TR={y:x.clientY,h:altezze()[ALT],mosso:false};b.setPointerCapture(x.pointerId)});
document.addEventListener("pointermove",function(x){if(!TR||TR.y==null)return;var d=TR.y-x.clientY;if(Math.abs(d)>6)TR.mosso=true;if(TR.mosso){B.classList.add("tira");B.style.setProperty("--fh",Math.max(118,Math.min(altezze()[2],TR.h+d))+"px");TR.ora=TR.h+d}});
document.addEventListener("pointerup",function(){if(!TR)return;B.classList.remove("tira");if(TR.mosso){var a=altezze(),b=0;a.forEach(function(h,i){if(Math.abs(h-TR.ora)<Math.abs(a[b]-TR.ora))b=i});ALT=b;sposta();TR.y=null;setTimeout(function(){TR=null},50)}else TR=null});
document.addEventListener("input",function(x){if(x.target.id!=="cercac")return;CERCA=x.target.value;QUANTI=15;$("#elenco .blocco").innerHTML=elenco();dispatchEvent(new Event("scroll"))});
A.modo=function(v){if(B.classList.contains("grande"))A.grande();m=+v;history[COPERTINA?"pushState":"replaceState"](null,"",location.pathname+"?p="+m+location.hash);copri(false);APERTA="";ALT=1;veste();scrollTo(0,0);disegna(true);var c=$("#carta");if(c)setTimeout(function(){if(V.G)V.vista("giorno")},120)};
function veste(){B.dataset.m=m;$("#protos").innerHTML='<button class="casa" data-az="modelli" aria-label="Tutti i modelli">'+ic("M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z")+"</button>"+MODI.map(function(n,i){return '<button role="tab" data-az="modo" data-v="'+(i+1)+'" aria-selected="'+(m===i+1)+'">'+(i+1)+" "+n+"</button>"}).join("")}
/* la pagina iniziale: i quattro modelli con la loro fotografia; ognuno apre lo stesso viaggio */
function copri(si){COPERTINA=si;var c=$("#copertina");if(si&&!c){c=document.createElement("section");c.id="copertina";c.innerHTML='<div><h1>Il viaggio, più compatto</h1><p>Quattro modelli dello stesso viaggio, con dati veri. Aprine uno: dentro si cambia modello dalla barra in alto e il viaggio resta com\'è.</p><div class="mod">'+MODI.map(function(n,i){return '<button data-az="modo" data-v="'+(i+1)+'"><img src="compatta-'+(i+1)+'.webp?v=2" alt="" width="484" height="741"><b>'+(i+1)+" "+n+"</b><small>"+CHE[i]+"</small></button>"}).join("")+"</div></div>";B.appendChild(c)}if(c)c.hidden=!si;B.classList.toggle("coperto",si)}
A.modelli=function(){if(B.classList.contains("grande"))A.grande();history.pushState(null,"",location.pathname+location.hash);copri(true);$("#copertina").scrollTop=0};
addEventListener("popstate",function(){var p=+new URLSearchParams(location.search).get("p");copri(!p);if(p&&p!==m){m=p;veste();if(V.G)V.vista("giorno")}});
var lar=tel();addEventListener("resize",function(){if(!V.G)return;if(lar!==tel()){lar=tel();disegna()}else misura()});
veste();copri(COPERTINA);V.avviaVera(V.inizio)})();
