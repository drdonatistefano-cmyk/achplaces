/* L'elenco del viaggio e il foglio che sale sopra la cartina (Stefano 26/12/2026: modello «Foglio», «che non vada a scatti»).
   Sul telefono la cartina riempie lo schermo e l'elenco sale e scende col dito in tre altezze; sul computer sta a sinistra.
   Regole di velocità: il foglio si muove solo con transform (nessun ricalcolo della pagina), un tocco ridisegna solo le righe toccate,
   scorrendo l'elenco la cartina non si riquadra. Si carica prima di vista.js, che chiama V.elenco. */
(function(){"use strict";
var $=V.$,e=V.esc,M=V.M,t=V.t,A=V.az,COL=V.COL=["#1f6b4f","#b0481a","#3c56a8","#a3305f","#6f5500","#5b3f96","#14707f"];
var TIPO="giorno",SUB="",APERTA="",CERCA="",LENTE=false,PASSO=15,QUANTI=PASSO,VOCI={},ULTIMO="",NOTA="",VF="",AGG=false;
function ic(d){return '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="'+d+'"/></svg>'}
var PIU="M12 5v14M5 12h14",LEN="M10.500 4a6.500 6.500 0 1 0 0 13 6.500 6.500 0 0 0 0-13M20 20l-4.700-4.700",RIGHE="M4 7h16M4 12h16M4 17h16";
var GU={luoghi:"places",locali:"dinners",eventi:"events"},NOMI={giorno:"Il giorno",tutto:"Tutto",luoghi:"Luoghi",locali:"Ristoranti",eventi:"Eventi"};
function cat(n){return function(x){return x.cat===n}}function guida(k){return function(x){return M.piace(x,{tipi:[],guide:[k]})}}function tipo(k){return function(x){return M.piace(x,{tipi:[k],guide:[]})}}function ev(k){return function(x){return x.tipo===k}}
var gratis=["gra","Gratis",function(x){return x.gratis}],FIL={tutto:[["pie","A piedi",function(x,v){return v.piedi&&v.k!=null}],gratis],
  luoghi:[["mon","Monumenti",cat(0)],["mus","Musei",cat(1)],["chi","Chiese",cat(2)],["nat","Natura",cat(3)],["tra","Tradizioni",cat(4)],gratis],
  locali:V.TIPI.map(function(z){return [z[0],z[1],tipo(z[0])]}).concat(V.GUIDE.slice(0,3).map(function(z){return [z[0],z[1],guida(z[0])]})),
  eventi:[["s","Spettacoli",ev("s")],["m","Mostre",ev("m")],["v","Visite guidate",ev("v")]]};
var TEMI=["tem","I tuoi temi",function(x){return !!V.tema(x)}];function fil(){var l=FIL[TIPO]||[];return V.TM&&(TIPO==="tutto"||TIPO==="luoghi")?[TEMI].concat(l):l}
function tema(x){var y=x.t==="luogo"&&V.tema(x);return y?'<small class="tema"><b>'+e(y.n)+"</b> "+e(y.f)+"</small>":""}
/* ---- le voci ---- */
function vicini(a,b){return (a.k==null?999:a.k)-(b.k==null?999:b.k)}
/* a piedi: prima quello che si raggiunge a piedi, sempre dai più consigliati; così la cartina resta stretta */
function prima(l){return V.O.modo==="a"?l.slice():l.filter(function(v){return v.piedi}).concat(l.filter(function(v){return !v.piedi}))}
/* «Tutto»: due luoghi, un ristorante, un evento */
function mescola(){var a=prima(V.din.luoghi),b=prima(V.din.locali),c=prima(V.din.eventi),r=[],i=0,j=0,k=0;while(i<a.length||j<b.length||k<c.length){if(i<a.length)r.push(a[i++]);if(i<a.length)r.push(a[i++]);if(j<b.length)r.push(b[j++]);if(k<c.length)r.push(c[k++])}return r}
function cerca(){var q=V.pia(CERCA),g=V.G[V.q];return V.D.l.concat(V.D.r,V.D.e.filter(function(x){return M.giorniEvento(x,g.giorno)})).filter(function(x){return V.pia(x.n).indexOf(q)>=0||V.pia(x.c)===q}).map(function(x){var y=x.q||x.qc,s=y?M.strada(V.O.base,y,"a"):{k:null,m:0,piedi:true};return {x:x,k:s.k,m:s.m,piedi:s.piedi}}).sort(vicini)}
function voci(){if(CERCA.length>1)return cerca();var l=TIPO==="tutto"?mescola():prima(V.din[TIPO]),f=fil().filter(function(z){return z[0]===SUB})[0];return f?l.filter(function(v){return f[2](v.x,v)}):l}
/* ---- le righe ---- */
function figura(x){var f=x.t==="luogo"&&V.foto(x);return f?'<img class="fg" src="'+e(f.mini)+'" alt="" loading="lazy" decoding="async" width="54" height="54">':'<span class="fg '+x.t+'">'+V.tg(V.guida(x))+"</span>"}
function premi(x){var n=0,l=V.PREMI.filter(function(p){return x.gu.indexOf(p[0])>=0&&++n});if(!n)return x.art?t("Citato dalla stampa"):"";var p=l[0];return t(p[1]+(p[2]==="gr"&&!/Gambero Rosso/.test(p[1])?" Gambero Rosso":""))+(n>1?" +"+(n-1):"")}
var CAT=["Monumento","Museo","Chiesa","Natura","Tradizioni"];
function unisci(l){return l.filter(Boolean).join(", ")}
function breve(v){var x=v.x,d=v.k==null?"":V.strada(v);return x.t==="luogo"?unisci([t(CAT[x.cat]),d]):x.t==="locale"?unisci([V.tipo(x).split(",")[0],d]):unisci([V.genere(x),V.quando(x)])}
function terza(x){return x.t==="locale"?'<small class="oro">'+e(premi(x))+"</small>":"<small>"+e(x.t==="evento"?unisci([x.luogo||x.c,x.luogo&&x.c!==V.O.nome&&x.luogo!==x.c?x.c:""]):unisci([x.c!==V.O.nome?x.c:"",t("{m} di visita",{m:V.minuti(x.min)}),x.gratis?t("gratis"):""]))+"</small>"}
function tasto(az,v,et,cl,p,st){return '<button data-az="'+az+'" data-v="'+e(v)+'"'+(cl?' class="'+cl+'"':"")+(st?' style="'+st+'"':"")+(p==null?"":' aria-pressed="'+!!p+'"')+">"+et+"</button>"}
function pasto(id){var g=V.G[V.q];return g.pranzo&&g.pranzo.id===id?"Pranzo":g.cena&&g.cena.id===id?"Cena":""}
/* la riga aperta: i comandi compaiono solo quando servono */
function comandi(x){var d=V.dove(x.id),p=pasto(x.id),h=tasto("scheda",x.id,t("Scheda"),"forte");
  if(x.t==="locale")h+=tasto("tavola","p"+V.q+"|"+x.id,t("A pranzo"),"",p==="Pranzo")+tasto("tavola","c"+V.q+"|"+x.id,t("A cena"),"",p==="Cena")+(p?tasto("filtro","locali",t("Cambia")):"");
  else h+=V.G.map(function(g,i){return x.t==="evento"&&!M.giorniEvento(x,g.giorno)?"":tasto("nel",i+"|"+x.id,V.data(g.giorno,2),"gn",d===i,"--c:"+COL[i])}).join("")+(d===V.q?(x.t==="luogo"?tasto("cambia",x.id,t("Cambia")):"")+tasto("togli",x.id,t("Togli")):"")+(x.t==="luogo"&&V.fotoTasto?V.fotoTasto(x):"");
  return '<div class="cmd c'+h.split("<button").slice(1).length+'">'+h+"</div>"+(x.t==="luogo"&&V.fotoRiga?V.fotoRiga(x):"")}
/* ridisegna la riga aperta e la porta tutta in vista (tasto «Foto») */
V.rigaRifatta=function(id){rifai(id);var b=trova(id);if(!b)return;if(tel()&&POS===1&&b.querySelector(".cmd+*")&&H[1]-man.offsetHeight<190)posa(2);var vista=tel()?H[POS]-man.offsetHeight:li.clientHeight,c=b.querySelector(".cmd"),su=b.offsetTop,k=c&&c.nextElementSibling&&c.lastElementChild,f=c&&c.nextElementSibling;
  /* il pannello delle foto prende lo spazio che resta sotto l'ultima fila di tasti: nessun tasto tagliato a metà */
  if(k){var fila=su+k.offsetTop-7;b.style.setProperty("--fph",Math.max(96,Math.min(tel()?230:280,vista-(k.offsetHeight+7+10+12)))+"px");if(su+b.offsetHeight-li.scrollTop>vista||li.scrollTop>su)su=b.offsetHeight>vista?fila:su;else return}
  var giu=b.offsetTop+b.offsetHeight-vista;li.scrollTop=k?Math.max(0,b.offsetHeight>vista?su:giu):Math.max(giu,Math.min(li.scrollTop,b.offsetTop))}
function piu(az,v,et,x){return '<button class="piu" data-az="'+az+'" data-v="'+e(v)+'" aria-label="'+e(t(et)+": "+x.n)+'"><i>'+ic(PIU)+"</i></button>"}
function riga(v){var x=v.x,ap=APERTA===x.id,d=V.dove(x.id),p=pasto(x.id);VOCI[x.id]=v;
  return '<div class="r'+(ap?" ap":"")+'" data-su="'+e(x.id)+'"><div class="r1"><button class="rt" data-az="riga" data-v="'+e(x.id)+'" aria-expanded="'+ap+'">'+figura(x)+'<span class="tx"><b>'+e(x.n)+"</b><small>"+e(breve(v))+"</small>"+terza(x)+tema(x)+"</span></button>"+(d>=0?'<span class="gia" style="--c:'+COL[d]+'">'+V.data(V.G[d].giorno,2)+"</span>":p?'<span class="gia" style="--c:#8a6d1f">'+t(p)+"</span>":x.t==="locale"?piu("riga",x.id,"Scegli pranzo o cena",x):piu("nel",V.q+"|"+x.id,"Metti nel giorno",x))+"</div>"+(ap?comandi(x):"")+"</div>"}
/* il giorno: una riga per tappa, con l'ora e il numero della cartina */
function rigaGiorno(k){var x=k.x,ap=APERTA===x.id,mt=k.p?unisci([t(k.p),V.tipo(x).split(",")[0].toLowerCase()]):x.t==="evento"?unisci([V.genere(x),x.luogo||x.c]):unisci([t("{m} di visita",{m:V.minuti(x.min)}),x.gratis?t("gratis"):""]);VOCI[x.id]=k;
  return '<div class="r g'+(ap?" ap":"")+'" data-su="'+e(x.id)+'" style="--c:'+COL[V.q]+'"><div class="r1"><button class="rt" data-az="riga" data-v="'+e(x.id)+'" aria-expanded="'+ap+'"><time>'+M.hhmm(k.a)+'</time><i class="n'+(k.n?"":" logo")+'">'+(k.n||V.tg(V.guida(x)))+'</i><span class="tx"><b>'+e(x.n)+"</b><small>"+e(mt)+(k.s&&k.s.m>0?", "+e(V.strada(k.s)):"")+"</small>"+(k.ap&&k.ap.length?"<small>"+t("Aperto")+" "+V.ore(k.ap)+"</small>":"")+tema(x)+"</span>"+(x.t==="luogo"&&V.foto(x)?figura(x):"")+"</button></div>"+k.av.map(function(a){return '<div class="avv">'+e(a)+"</div>"}).join("")+(ap?comandi(x):"")+"</div>"}
function tappe(){var g=V.G[V.q],l=[],n=0,lontano=function(r,alt){var y=(alt||[]).filter(function(a){return a.r.id===r.id})[0];return y&&y.oltre?[t("Entro {d} non ci sono altri locali segnalati aperti: questo è tra i più vicini.",{d:V.dist(V.O.mangia)})]:[]};
  g.righe.forEach(function(r){var lo=r.x.t==="locale";l.push({x:r.x,a:r.a,s:r.s,ap:r.ap,n:r.x.t==="luogo"?++n:0,p:lo?"Pranzo":"",av:lo?lontano(r.x,g.altPranzo):(r.avvisi||[]).map(function(a){return a===r.x.nota?V.nota(r.x):a})})});
  g.sera.forEach(function(x){l.push({x:x,a:M.minutiOra(x.ora)||1260,p:"",av:[]})});if(g.cena)l.push({x:g.cena,a:g.cenaAlle,p:"Cena",ap:M.aperto(g.cena,g.giorno),av:lontano(g.cena,g.altCena)});return l.sort(function(a,b){return a.a-b.a})}
function vuoto(et){return '<button class="agg" data-az="allarga">'+ic(PIU)+t(et)+"</button>"}
function giorno(){var g=V.G[V.q],l=tappe();return g.avvisi.map(function(a){return '<div class="avv">'+e(a)+"</div>"}).join("")+(g.righe.length+g.sera.length?"":'<p class="nul">'+t("Questo giorno è vuoto: aggiungi i luoghi dai filtri qui sopra.")+"</p>")+l.map(rigaGiorno).join("")+(g.pranzo?"":vuoto("Scegli il pranzo"))+(g.cena?"":vuoto("Scegli la cena"))+'<div class="fine">'+tasto("riepilogo","",t("Riepilogo viaggio"))+(V.piatti().length?tasto("piatti","",t("Piatti tipici")):"")+(V.G.length>1?tasto("menogiorno","",t("Elimina questo giorno")):"")+"</div>"}
function corpo(){VOCI={};if(TIPO==="giorno"&&CERCA.length<2)return giorno()+NOTA;var l=voci();return (AGG?'<p class="guida">'+t("Tocca + per mettere un luogo o un evento nel giorno {n}; per un ristorante scegli pranzo o cena.",{n:V.q+1})+"</p>":"")+(l.length?l.slice(0,QUANTI).map(riga).join("")+(l.length>QUANTI?tasto("altri","",t("Mostra altri"),"alt"):""):'<p class="nul">'+t(CERCA.length>1?"Nessun risultato qui intorno: prova un altro nome.":"Niente con questo filtro.")+"</p>")+NOTA}
/* ---- i filtri ---- */
function filtri(){var l=fil();return '<div class="cinque" role="group" aria-label="'+t("Che cosa vedi nell'elenco")+'">'+["giorno","tutto","luoghi","locali","eventi"].map(function(z){return '<button data-az="filtro" data-v="'+z+'" aria-pressed="'+(TIPO===z)+'">'+(GU[z]?V.tg(GU[z]):z==="giorno"?'<i class="n" style="--c:'+COL[V.q]+'">'+(V.q+1)+"</i>":ic(RIGHE))+"<span>"+t(NOMI[z])+"</span></button>"}).join("")+"</div>"+
  (l.length?'<div class="sec"><button class="len" data-az="lente" aria-label="'+t("Cerca per nome")+'" aria-pressed="'+LENTE+'">'+ic(LEN)+'</button><div class="ff">'+l.map(function(z){return TIPO==="tutto"||V.din[TIPO].some(function(v){return z[2](v.x,v)})?tasto("sub",z[0],t(z[1]),"",SUB===z[0]):""}).join("")+"</div></div>":"")+(LENTE?'<input id="cercaqui" type="search" enterkeyhint="search" aria-label="'+t("Cerca per nome")+'" placeholder="'+t("Cerca per nome")+'" value="'+e(CERCA)+'">':"")}
/* ---- il disegno: si tocca solo quello che cambia ---- */
var li=null,man=null;
function scrivi(cima){if(!li)return;var h=corpo();if(h!==ULTIMO){ULTIMO=h;li.innerHTML=h}if(cima)li.scrollTop=0;
  var f=filtri();if(f!==VF){var o=$("#filtri"),x=o.querySelector(".ff"),sx=x&&!cima?x.scrollLeft:0;VF=f;o.innerHTML=f;x=o.querySelector(".ff");if(x)x.scrollLeft=sx}}
/* una riga sola, al suo posto */
function rifai(id){var b=trova(id),v=VOCI[id];if(!b||!v)return;b.outerHTML=v.a!=null&&TIPO==="giorno"&&CERCA.length<2?rigaGiorno(v):riga(v);ULTIMO=""}
function trova(id){return [].filter.call(li.children,function(x){return x.dataset.su===id})[0]}
V.elenco=function(perche,nota){NOTA=nota;var el=$("#elenco"),nuovo=!li||!el.contains(li);
  if(nuovo){el.innerHTML='<div class="mani"><button class="man" data-az="maniglia" aria-label="'+t("Alza o abbassa l'elenco")+'"><i></i></button><div id="filtri"></div></div><div class="lista nastro"></div>';li=el.querySelector(".lista");man=el.querySelector(".mani");ULTIMO=VF="";if(perche==="nuovo"){TIPO="giorno";SUB=CERCA="";LENTE=false}posa(1,true)}
  if(perche==="nuovo"||perche==="giorno"){APERTA="";QUANTI=PASSO}scrivi(perche==="nuovo"||perche==="giorno")};
V.filtra=function(k){A.filtro(k)};
V.zona=function(){return TIPO+SUB+(CERCA?"?":"")};
/* le righe in vista: la cartina ne accende i punti, sfumati */
V.riquadri=function(){if(!li||tel()&&POS===2)return [];var z=li.getBoundingClientRect(),su=z.top,giu=Math.min(z.bottom,innerHeight-(tel()?NAV:0)),r=[];for(var i=0;i<li.children.length;i++){var b=li.children[i];if(!b.dataset.su)continue;var q=b.getBoundingClientRect();if(q.top>giu)break;if(Math.min(q.bottom,giu)-Math.max(q.top,su)>30)r.push(b)}return r};
/* ---- il foglio: tre altezze (0 basso, 1 metà, 2 alto), mosso solo con transform ---- */
var POS=1,NAV=64,TOT=0,ORA=0,rq=0,H=[0,0,0];
function tel(){return innerWidth<960}
function misure(){var f=$(".tela");TOT=f?Math.max(200,f.clientHeight-8):500;var b=man.offsetHeight;H=[Math.min(b,TOT),Math.min(TOT,Math.max(b+120,Math.round(TOT*.47))),TOT]}
function porta(h){ORA=h;$("#elenco").style.transform="translate3d(0,"+(TOT-h)+"px,0)"}
function posa(p,secco){var el=$("#elenco"),era=POS;if(!man)return;if(!tel()){el.style.cssText="";li.style.paddingBottom="";V.sotto=0;document.body.style.removeProperty("--fh");return}
  misure();POS=p;el.style.height=TOT+"px";el.classList.toggle("fermo",!!secco);porta(H[p]);V.sotto=Math.min(H[p],H[1]);
  clearTimeout(posa.t);posa.t=setTimeout(function(){li.style.paddingBottom=TOT-H[POS]+16+"px";document.body.style.setProperty("--fh",Math.min(H[POS],H[1])+"px");var k=$("#ingr");if(k){k.lastChild.textContent=t(POS?"Ingrandisci":"Mostra l'elenco");k.setAttribute("aria-pressed",!POS)}if(!secco&&era!==POS&&POS<2&&V.riquadra)V.riquadra()},secco?0:300)}
V.foglio={si:tel,alza:function(){if(POS===0)posa(1)},grande:function(si){posa(si===true||POS>0?0:1)}};
A.maniglia=function(){if(!MOSSO)posa(POS===0?1:POS===1?2:1)};
/* il dito: tutta la fascia in alto (maniglia e filtri) alza e abbassa; la spinta decide dove si ferma */
var T=null,MOSSO=false;
document.addEventListener("pointerdown",function(x){if(!tel()||!x.isPrimary||!x.target.closest||!x.target.closest(".mani")||x.target.closest("input"))return;MOSSO=false;T={y:x.clientY,x:x.clientX,h:ORA,u:x.clientY,q:x.timeStamp,v:0,id:x.pointerId}});
document.addEventListener("pointermove",function(x){if(!T||x.pointerId!==T.id)return;var d=T.y-x.clientY;if(!MOSSO){if(Math.abs(d)<7||Math.abs(d)<Math.abs(x.clientX-T.x))return;MOSSO=true;$("#elenco").classList.add("fermo");try{man.setPointerCapture(T.id)}catch(y){}}
  var dt=x.timeStamp-T.q;if(dt>0){T.v=.6*(T.u-x.clientY)/dt+.4*T.v;T.u=x.clientY;T.q=x.timeStamp}T.d=Math.max(H[0],Math.min(H[2],T.h+d));if(!rq)rq=requestAnimationFrame(function(){rq=0;if(T)porta(T.d)})},{passive:true});
function lascia(x){if(!T||x.pointerId!==T.id)return;var k=T;T=null;if(!MOSSO)return;var p=0,v=x.timeStamp-k.q>90?0:k.v;if(Math.abs(v)>.45)p=v>0?(k.d>H[1]?2:1):(k.d<H[1]?0:1);else H.forEach(function(h,i){if(Math.abs(h-k.d)<Math.abs(H[p]-k.d))p=i});posa(p);setTimeout(function(){MOSSO=false},60)}
document.addEventListener("pointerup",lascia);document.addEventListener("pointercancel",lascia);
/* dopo un trascinamento il dito che si alza non preme il filtro che ha sotto */
document.addEventListener("click",function(x){if(MOSSO&&x.target.closest(".mani")){x.stopPropagation();x.preventDefault()}},true);
var gira=0;addEventListener("resize",function(){if(!li)return;clearTimeout(gira);gira=setTimeout(function(){if(document.activeElement&&document.activeElement.id==="cercaqui")return;posa(POS,true)},120)});
/* iPhone: chiusa la tastiera la pagina può restare spostata in su, con la testata («Dove andiamo?») sbiadita sotto la barra dell'orario:
   si rimette al suo posto (Stefano 26/12/2026 23:43) */
function rimetti0(){if(!document.body.classList.contains("inviaggio")||!tel())return;setTimeout(function(){var a=document.activeElement;if(a&&/^(INPUT|SELECT|TEXTAREA)$/.test(a.tagName))return;if(scrollY||window.visualViewport&&visualViewport.offsetTop>0)scrollTo(0,0)},120)}
document.addEventListener("focusout",rimetti0);addEventListener("pageshow",rimetti0);if(window.visualViewport)visualViewport.addEventListener("resize",rimetti0);
/* ---- i tasti ---- */
A.filtro=function(k){if(k==="giorno")AGG=false;TIPO=k;SUB="";APERTA="";if(k==="giorno"||!CERCA&&!AGG){LENTE=false;CERCA=""}QUANTI=PASSO;scrivi(true);if(tel()&&POS===0)posa(1);V.guarda()};
/* «Aggiungi» (Stefano 26/12 10:49: «non funziona»: accendeva solo un filtro, e da «Tutto» non faceva niente): l'elenco sale tutto, con la
   ricerca pronta e la riga che dice che cosa toccare; toccato di nuovo, porta a scrivere nella ricerca */
V.aggiungi=function(){if(!li)return;if(AGG&&LENTE&&(!tel()||POS===2)){$("#cercaqui").focus();return}if(TIPO==="giorno")TIPO="tutto";SUB="";APERTA="";QUANTI=PASSO;AGG=LENTE=true;scrivi(true);if(tel())posa(2);V.guarda()};
A.sub=function(k){SUB=SUB===k?"":k;APERTA="";QUANTI=PASSO;scrivi(true);V.guarda()};
A.altri=function(){QUANTI+=PASSO;scrivi();V.guarda()};
A.lente=function(){LENTE=!LENTE;if(!LENTE)AGG=false;CERCA="";scrivi(true);if(LENTE){if(tel())posa(2);$("#cercaqui").focus({preventScroll:true})}else if(tel())posa(1);V.guarda()};
A.riga=function(id){var era=APERTA;APERTA=era===id?"":id;if(era&&era!==id)rifai(era);rifai(id);if(!APERTA)return;var b=trova(id);if(tel()&&POS===2&&!AGG)posa(1);if(tel()&&POS===0)posa(1);
  var alto=b.offsetTop,vista=tel()?H[POS]-man.offsetHeight:li.clientHeight;if(alto<li.scrollTop)li.scrollTop=alto;else if(alto+b.offsetHeight>li.scrollTop+vista)li.scrollTop=alto+b.offsetHeight-vista;
  A.luce(id)};
document.addEventListener("input",function(x){if(x.target.id!=="cercaqui")return;CERCA=x.target.value;QUANTI=PASSO;clearTimeout(cerca.t);cerca.t=setTimeout(function(){var h=corpo();ULTIMO=h;li.innerHTML=h;li.scrollTop=0;VF=filtri();V.guarda()},120)});
})();
