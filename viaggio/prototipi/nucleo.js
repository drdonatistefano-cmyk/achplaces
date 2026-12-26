/* Prototipi «imposta il viaggio» (Stefano 26/12/2026 11:27): dati, scelte, cartina e giro, uguali per i cinque aspetti. I dati li scrive sorgenti/viaggio/temi.py */
var N=(function(){
"use strict";
var $=function(s,r){return (r||document).querySelector(s)},T=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var esc=function(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
var LIV=[["comune","Comune","Un paese o una città, a piedi"],["citta","Dintorni","Una città e 20 km intorno, in auto"],["zona","Zona","Tuscia, Chianti, Salento…, in auto"],["regione","Regione","Una regione intera, in auto"]];
var COL={storia:"#a4462b",arte:"#7a4a86",sacro:"#4d5a9c",borghi:"#75603c",natura:"#2f7a5c",gusto:"#a07a12",eventi:"#2c6a96"};
var ICO={storia:"M4 20h16M6 20v-9M10 20v-9M14 20v-9M18 20v-9M3.500 11 12 4.500l8.500 6.500z",arte:"M4 5h16v14H4zM4 16l5-5 4 4 3-3 4 4M15.500 9h.01",sacro:"M12 2.500v6M9.500 5h5M12 8.500 6 13v7.500h12V13zM10 20.500V16a2 2 0 0 1 4 0v4.500",borghi:"M4 20.500V9h3V6.500h2.500V9h5V6.500H17V9h3v11.500zM10 20.500V16h4v4.500",natura:"M3 19.500 9 8l4 7 2.500-4 5.500 8.500zM17 6.500h.01",gusto:"M7 3.500v7M4.800 3.500V8a2.200 2.200 0 0 0 4.400 0V3.500M7 10.500v10M17 20.500v-17c-2.500 1.500-3.500 4.500-3.500 9H17",eventi:"M3.500 7h17v3.500a1.800 1.800 0 0 0 0 3.500v3.500h-17V14a1.800 1.800 0 0 0 0-3.500zM14 7.500v2M14 11.500v2M14 15v2",mappa:"M9 4 3.500 6v14L9 18l6 2 5.500-2V4L15 6zM9 4v14M15 6v14",piu:"M12 5v14M5 12h14",meno:"M5 12h14",via:"M6 6l12 12M18 6 6 18",cerca:"M10.500 4a6.500 6.500 0 1 0 0 13 6.500 6.500 0 0 0 0-13zM20 20l-4.700-4.700",auto:"M4 16.500v-4l2-5.500h12l2 5.500v4zM4 12.500h16M7 16.500v2M17 16.500v2",piedi:"M13 4.500h.01M10 21l2-6-2.500-2.500L11 8l3 2 2.500 1M12 15l3 6M9.500 9 7 11.500",freccia:"M9 5l7 7-7 7",indietro:"M15 5l-7 7 7 7",mix:"M4 7h10M18 7h2M4 17h2M10 17h10M16 5v4M8 15v4",giorni:"M4 6h16v14H4zM4 10h16M8 3.500v4M16 3.500v4"};
var ico=function(k,cl){return '<svg class="ic '+(cl||"")+'" viewBox="0 0 24 24" aria-hidden="true"><path d="'+ICO[k]+'"/></svg>'};
var d0=new Date();d0.setDate(d0.getDate()+1);var iso=function(d){return d.getFullYear()+"-"+("0"+(d.getMonth()+1)).slice(-2)+"-"+("0"+d.getDate()).slice(-2)};
var S={liv:"zona",area:null,voci:{},g:2,d:iso(d0)},I=null,TAV=[],EV=[],N={S:S,$:$,T:T,esc:esc,ico:ico,LIV:LIV,COL:COL,az:{}},OFF={},FATTI={};
var num=function(n){return String(n).replace(/\B(?=(\d{3})+$)/g,".")};N.num=num;
var pia=function(s){return s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase()};
function km(a,b,c,d){var r=Math.PI/180,x=(d-b)*r*Math.cos((a+c)/2*r),y=(c-a)*r;return Math.sqrt(x*x+y*y)*6371}
function strada(a,b){var d=km(a.la,a.lo,b.la,b.lo);if(d<1.1||(S.liv==="comune"&&d<3))return {m:Math.max(1,Math.round(d*1.3/4.5*60)),k:d*1.3,p:1};var s=d*1.35;return {m:Math.round(s/(s<5?25:s<30?45:65)*60)+5,k:s,p:0}}
var X=function(lo){return I.px[0][0]*lo+I.px[0][1]},Y=function(la){return I.px[1][0]*la+I.px[1][1]};
N.piu=function(d,n){var x=new Date(d+"T12:00:00");x.setDate(x.getDate()+n);return iso(x)};
N.data=function(d){var x=new Date(d+"T12:00:00");return ["dom","lun","mar","mer","gio","ven","sab"][x.getDay()]+" "+x.getDate()+" "+["gen","feb","mar","apr","mag","giu","lug","ago","set","ott","nov","dic"][x.getMonth()]};

/* ---- aree e temi ---- */
N.dentro=function(liv,area){var C=I.comuni;if(area==null)return function(){return true};if(liv==="comune")return function(c){return c===area};if(liv==="zona")return function(c){return C[c]&&C[c][5].indexOf(area)>=0};if(liv==="regione")return function(c){return C[c]&&C[c][4]===area};
  var b=C[area],m={};return function(c){if(m[c]==null)m[c]=!!C[c]&&km(b[2],b[3],C[c][2],C[c][3])<=20;return m[c]}};
N.nome=function(liv,area){liv=liv||S.liv;area=area===undefined?S.area:area;if(area==null)return "tutta Italia";return liv==="regione"?I.regioni[area][0]:liv==="zona"?I.zone[area]:I.comuni[area][0]+(liv==="citta"?" e dintorni":"")};
N.chiavi=function(){return Object.keys(S.voci).filter(function(k){return S.voci[k]>0}).map(Number)};
N.macro=function(i){return I.voci[i][0]};
N.titolo=function(){var k=N.chiavi();return (k.length?k.slice(0,3).map(function(i){return I.voci[i][2]}).join(" + ")+(k.length>3?" + altri "+(k.length-3):""):"Il meglio")+", "+N.nome()};
var MEMO={};
/* quanti posti ha ogni voce nell'area scelta (gli eventi solo nei giorni del viaggio) */
N.conta=function(){var ch=[S.liv,S.area,S.g,S.d,TAV.length,EV.length].join("|");if(MEMO.ch===ch)return MEMO.v;var f=N.dentro(S.liv,S.area),v=I.voci.map(function(){return 0});I.luoghi.forEach(function(l){if(f(l[1]))l[6].forEach(function(x){v[x<0?-x-1:x]++})});TAV.forEach(function(l){if(f(l[1]))v[l[5]]++});var fi=N.piu(S.d,S.g-1);EV.forEach(function(e){if(f(e.c)&&vivo(e,S.d,fi))v[e.v]++});MEMO={ch:ch,v:v};return v};
function vivo(e,da,a){if(e.al<da||e.dal>a)return false;if(!e.date)return true;return e.date.some(function(x){return x>=da&&x<=a})}
N.punti=function(liv,area,voci){liv=liv||S.liv;area=area===undefined?S.area:area;voci=voci||N.chiavi();var f=N.dentro(liv,area),s={},r={},n=0;voci.forEach(function(i){s[i]=1});var fi=N.piu(S.d,S.g-1);function su(v,la,lo){var m=I.voci[v][0];(r[m]=r[m]||[]).push(X(lo).toFixed(1)+" "+Y(la).toFixed(1));n++}
  if(voci.length){I.luoghi.forEach(function(l){if(!f(l[1]))return;for(var j=0;j<l[6].length;j++){var v=l[6][j];v=v<0?-v-1:v;if(s[v]){su(v,l[2],l[3]);return}}});TAV.forEach(function(l){if(s[l[5]]&&f(l[1]))su(l[5],l[2],l[3])});EV.forEach(function(e){if(s[e.v]&&f(e.c)&&vivo(e,S.d,fi))su(e.v,e.la,e.lo)})}
  return {m:r,n:n}};
N.quanti=function(){return N.chiavi().length?N.punti().n:I.luoghi.filter(function(f){return function(l){return f(l[1])}}(N.dentro(S.liv,S.area))).length};
/* le aree con più posti per i temi scelti: servono alla cartina e ai consigli */
N.aree=function(liv){var ch=[liv,N.chiavi().join(),S.d,S.g,TAV.length,EV.length].join("|");if(N.aree[liv]&&N.aree[liv].ch===ch)return N.aree[liv].l;var r={},s={},k=N.chiavi(),fi=N.piu(S.d,S.g-1);k.forEach(function(i){s[i]=S.voci[i]});function su(c,p){var C=I.comuni[c];if(!C)return;(liv==="regione"?[C[4]]:liv==="zona"?C[5]:[c]).forEach(function(a){r[a]=(r[a]||0)+p})}
  I.luoghi.forEach(function(l){if(!k.length)return su(l[1],1);if(l[6].some(function(v){return s[v<0?-v-1:v]}))su(l[1],1)});if(k.length){TAV.forEach(function(l){if(s[l[5]])su(l[1],1)});EV.forEach(function(e){if(s[e.v]&&vivo(e,S.d,fi))su(e.c,1)})}
  var l=Object.keys(r).map(function(a){return [+a,r[a]]}).sort(function(a,b){return b[1]-a[1]});N.aree[liv]={ch:ch,l:l};return l};
N.centro=function(liv,area){var f=N.dentro(liv,area),a=[1e9,1e9,-1e9,-1e9];if(area==null)return [0,0,903,1066];I.comuni.forEach(function(c,i){if(c[6]&&f(i)){var x=X(c[3]),y=Y(c[2]);a=[Math.min(a[0],x),Math.min(a[1],y),Math.max(a[2],x),Math.max(a[3],y)]}});var w=Math.max(a[2]-a[0],liv==="comune"?26:14),h=Math.max(a[3]-a[1],liv==="comune"?26:14),p=Math.max(w,h)*.22+3;return [(a[0]+a[2]-w)/2-p,(a[1]+a[3]-h)/2-p,w+2*p,h+2*p]};
var strade=function(m){return Object.keys(m).map(function(k){return '<path class="pt" style="stroke:'+COL[k]+'" d="'+m[k].map(function(p){return "M"+p+"h0"}).join("")+'"/>'}).join("")};
N.mini=function(liv,area,voci){var v=N.centro(liv,area).map(function(x){return x.toFixed(1)}).join(" ");return '<svg class="mini" viewBox="'+v+'" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><use href="#italia"/>'+strade(N.punti(liv,area,voci).m)+"</svg>"};

/* ---- la cartina: si toccano regioni, zone o comuni; i puntini sono i posti dei temi scelti ---- */
N.cartina=function(el){el.innerHTML='<svg class="cart" preserveAspectRatio="xMidYMid meet" role="group" aria-label="Cartina d\'Italia"><g class="rg">'+I.regioni.map(function(r,i){return '<path data-r="'+i+'" d="'+r[1]+'"/>'}).join("")+'</g><g class="ptt"></g><g class="et"></g></svg><button class="tutta" data-f="italia" hidden>Tutta Italia</button>';
  var sv=$("svg",el),v=null,an=0,K="";
  function etichette(){var l=S.liv==="citta"?"comune":S.liv,w=el.clientWidth||360,h=el.clientHeight||300,k=Math.max(v[2]/w,v[3]/h),fs=12.500*k,ox=v[0]+v[2]/2-w*k/2,oy=v[1]+v[3]/2-h*k/2,occ=[],o="",a=N.aree(l).slice(0,l==="comune"?90:60);
    if(S.area!=null&&(S.liv==="comune"||S.liv==="citta"))a=a.filter(function(x){return x[0]===S.area}).concat(a.filter(function(x){return x[0]!==S.area}));
    a.forEach(function(x){var c=N.cen[l]&&N.cen[l][x[0]];if(!c){var b=N.centro(l,x[0]);c=[b[0]+b[2]/2,b[1]+b[3]/2];(N.cen[l]=N.cen[l]||{})[x[0]]=c}
      var t=N.nome(l,x[0]).replace(/-.*|, .*/,"")+" "+num(x[1]),tw=t.length*6.700*k+16*k,th=24*k,bx=[c[0]-tw/2,c[1]-th/2,c[0]+tw/2,c[1]+th/2];if(bx[0]<ox+4*k||bx[1]<oy+4*k||bx[2]>ox+w*k-4*k||bx[3]>oy+h*k-4*k)return;
      if(occ.some(function(q){return bx[0]<q[2]&&bx[2]>q[0]&&bx[1]<q[3]&&bx[3]>q[1]}))return;occ.push([bx[0]-3*k,bx[1]-5*k,bx[2]+3*k,bx[3]+5*k]);var on=S.area===x[0]&&l===(S.liv==="citta"?"comune":S.liv);
      o+='<g class="eti'+(on?" on":"")+'" data-f="area" data-v="'+x[0]+'" role="button" tabindex="0" aria-label="'+esc(t)+' posti"><rect x="'+bx[0]+'" y="'+bx[1]+'" width="'+tw+'" height="'+th+'" rx="'+th/2+'"/><text x="'+c[0]+'" y="'+(c[1]+fs*.350)+'" font-size="'+fs+'" text-anchor="middle">'+esc(N.nome(l,x[0]).replace(/-.*|, .*/,""))+' <tspan>'+num(x[1])+"</tspan></text></g>"});$(".et",sv).innerHTML=o}
  function va(b){cancelAnimationFrame(an);var da=v||b,t0=performance.now(),d=v&&!matchMedia("(prefers-reduced-motion:reduce)").matches?320:0;$(".et",sv).innerHTML="";(function f(t){var p=d?Math.min(1,(t-t0)/d):1;p=1-Math.pow(1-p,3);v=b.map(function(x,i){return da[i]+(x-da[i])*p});sv.setAttribute("viewBox",v.join(" "));if(p<1)an=requestAnimationFrame(f);else etichette()})(t0)}
  function agg(){var b=S.area!=null?N.centro(S.liv,S.area):[0,0,903,1066],k=b.join();$(".ptt",sv).innerHTML=strade(N.punti().m);var ar=N.aree("regione"),mx=ar.length?ar[0][1]:1,q={};ar.forEach(function(x){q[x[0]]=x[1]});T(".rg path",sv).forEach(function(p,i){p.style.fillOpacity=N.chiavi().length?.15+.85*Math.sqrt((q[i]||0)/mx):.5;p.classList.toggle("on",S.liv==="regione"&&S.area===i)});$(".tutta",el).hidden=S.area==null;if(k!==K){K=k;va(b)}else etichette()}
  new ResizeObserver(function(){if(v)etichette()}).observe(el);
  sv.addEventListener("click",function(e){var p=e.target.closest("path[data-r]");if(p&&!e.target.closest("[data-f]")){if(S.liv==="regione")fai("area",p.dataset.r);else{/* si avvicina alla regione toccata */va(N.centro("regione",+p.dataset.r));K="";$(".tutta",el).hidden=false}}});
  return agg};
N.cen={};

/* ---- scelte ---- */
var az=N.az;
az.liv=function(v){if(S.liv===v)return;var da=S.liv,a=S.area;S.liv=v;if(a==null&&S.base!=null&&(da==="zona"||da==="regione")){a=S.base;da="comune"}if(a!=null){/* si allarga o si stringe restando lì; un comune senza zona si ricorda per il passo dopo */var c=da==="comune"||da==="citta"?a:N.aree("comune").map(function(x){return x[0]}).filter(N.dentro(da,a))[0];S.base=c;S.area=c==null?null:v==="regione"?I.comuni[c][4]:v==="zona"?(I.comuni[c][5].length?I.comuni[c][5][0]:null):c}};
az.area=function(v){v=+v;S.base=null;S.area=S.area===v?null:v};az.italia=function(){S.area=S.base=null};
az.voce=function(v){if(S.voci[v])delete S.voci[v];else S.voci[v]=2};
az.piu=function(v){S.voci[v]=Math.min(3,(S.voci[v]||0)+1)};az.meno=function(v){S.voci[v]=(S.voci[v]||0)-1;if(S.voci[v]<1)delete S.voci[v]};
az.g=function(v){S.g=+v};az.azzera=function(){S.voci={}};
az.giro=function(v){var g=I.giri[v];S.liv=g[1];S.area=g[2];S.voci={};S.voci[g[0]]=3;if(/stelle|trattorie|pizzerie/.test(I.voci[g[0]][1]))S.voci[vk.sapori]=2};
az.crea=function(){if(S.area==null){var l=N.aree(S.liv==="citta"?"comune":S.liv)[0];if(!l)return;S.area=l[0]}apriGiro()};
function fai(f,v,b){if(!az[f])return;var r=az[f](v,b);if(r!==false)N.agg()}N.fai=fai;
document.addEventListener("click",function(e){var b=e.target.closest("[data-f]");if(b){e.preventDefault();fai(b.dataset.f,b.dataset.v,b)}});
document.addEventListener("keydown",function(e){if((e.key==="Enter"||e.key===" ")&&e.target.matches&&e.target.matches("g[data-f]")){e.preventDefault();fai(e.target.dataset.f,e.target.dataset.v)}});
document.addEventListener("change",function(e){if(e.target.matches("[data-data]")&&e.target.value){S.d=e.target.value;N.agg()}if(e.target.matches("[data-peso]")){var v=+e.target.value;if(v)S.voci[e.target.dataset.peso]=v;else delete S.voci[e.target.dataset.peso];N.agg()}});
/* cerca un comune, una zona o una regione */
document.addEventListener("input",function(e){if(!e.target.matches("[data-cerca]"))return;var q=pia(e.target.value.trim()),box=e.target.parentNode.querySelector(".sugg"),l=[];if(q.length<2){box.hidden=true;return}
  I.regioni.forEach(function(r,i){if(pia(r[0]).indexOf(q)===0)l.push(["regione",i,r[0],"regione",9e3])});I.zone.forEach(function(z,i){if(pia(z).indexOf(q)>=0)l.push(["zona",i,z,"zona",8e3])});I.comuni.forEach(function(c,i){var p=pia(c[0]).indexOf(q);if(p===0||p>0&&pia(c[0])[p-1]===" ")l.push(["comune",i,c[0]+" ("+c[1]+")",c[6]+(c[6]===1?" luogo":" luoghi"),c[6]+(p?0:50)+(pia(c[0])===q?9500:0)])});
  l.sort(function(a,b){return b[4]-a[4]});box.innerHTML=l.slice(0,6).map(function(x){return '<button data-f="trovato" data-v="'+x[0]+"|"+x[1]+'"><b>'+esc(x[2])+"</b><small>"+x[3]+"</small></button>"}).join("")||"<p>Nessun posto con questo nome</p>";box.hidden=false});
az.trovato=function(v){v=v.split("|");S.liv=v[0]==="comune"&&S.liv==="citta"?"citta":v[0];S.area=+v[1];T("[data-cerca]").forEach(function(i){i.value="";i.parentNode.querySelector(".sugg").hidden=true})};
N.cerca=function(ph){return '<div class="cerca">'+ico("cerca")+'<input data-cerca type="search" autocomplete="off" aria-label="Cerca un posto" placeholder="'+(ph||"Comune, zona o regione")+'"><div class="sugg" hidden></div></div>'};
N.livelli=function(){return '<div class="livelli" role="group" aria-label="Quanto è grande il viaggio">'+LIV.map(function(l){return '<button data-f="liv" data-v="'+l[0]+'" aria-pressed="'+(S.liv===l[0])+'">'+l[1]+"</button>"}).join("")+"</div>"};
N.giorni=function(){return '<div class="giorni" role="group" aria-label="Quanti giorni">'+[1,2,3,4,5].map(function(n){return '<button data-f="g" data-v="'+n+'" aria-pressed="'+(S.g===n)+'">'+n+"</button>"}).join("")+"</div>"};
N.quando=function(){return '<label class="quando"><span>Dal</span><input type="date" data-data value="'+S.d+'" min="'+iso(new Date())+'"></label>'};
N.modo=function(){return S.liv==="comune"?ico("piedi")+"A piedi":ico("auto")+"In auto"};
N.passo=function(i,n){var p=S.voci[i]||0;return '<span class="passo">'+(p?'<button data-f="meno" data-v="'+i+'" aria-label="Meno '+esc(I.voci[i][2])+'">'+ico("meno")+'</button><b>'+["","un po'","tanto","di più"][p]+"</b>":"")+'<button data-f="piu" data-v="'+i+'" aria-label="Più '+esc(I.voci[i][2])+'"'+(p>2||!n?" disabled":"")+">"+ico("piu")+"</button></span>"};
/* scrive solo se è cambiato, così l'elenco non salta */
N.metti=function(s,h,r){var e=typeof s==="string"?$(s,r):s;if(e&&e._h!==h){e._h=h;var y=T("[data-sc]",e).map(function(x){return [x.dataset.sc,x.scrollLeft]});e.innerHTML=h;y.forEach(function(k){var x=$('[data-sc="'+k[0]+'"]',e);if(x)x.scrollLeft=k[1]})}};

/* ---- il giro: gruppi di posti vicini, equilibrati fra i temi ---- */
function componi(){var C=I.comuni,f=N.dentro(S.liv,S.area),k=N.chiavi(),lu=k.filter(function(i){return !/gusto|eventi/.test(N.macro(i))||I.voci[i][1]==="sapori"||I.voci[i][1]==="mercati"}),tav=k.filter(function(i){return /stelle|trattorie|pizzerie/.test(I.voci[i][1])}),eve=k.filter(function(i){return N.macro(i)==="eventi"}),pi=S.liv==="comune",R=pi?3:S.liv==="regione"?30:22;
  var soloGusto=lu.length&&lu.every(function(i){return N.macro(i)==="gusto"}),per=lu.length?(pi?5:4):(tav.length||eve.length?(pi?3:2):(pi?5:4)),cand=[];
  I.luoghi.forEach(function(l,i){if(!f(l[1]))return;var m=0,q=-1,b=0;l[6].forEach(function(v){var fo=v>=0;v=fo?v:-v-1;var p=(S.voci[v]||0)*(fo?1:.45);if(lu.indexOf(v)>=0&&p>0){m+=p;if(p>b){b=p;q=v}}});/* chi non ha il tema serve solo a riempire la giornata quando i posti a tema finiscono */var rip=lu.length&&!m?(soloGusto?20:130):0;cand.push({t:"l",i:i,n:l[0],c:l[1],la:l[2],lo:l[3],m:l[4],s:l[5]-rip+18*Math.min(m,4),q:q})});
  cand.sort(function(a,b){return b.s-a.s});var usati={},G=[],pr=null;
  for(var g=0;g<S.g;g++){var gi=N.piu(S.d,g),lib=cand.filter(function(x){return !usati[x.i]&&!usati["n"+x.n]}).slice(0,1500),best=null,ev=EV.filter(function(e){return eve.indexOf(e.v)>=0&&f(e.c)&&vivo(e,gi,gi)});
    lib.slice(0,70).forEach(function(s){var v=[],p=pr?km(pr.la,pr.lo,s.la,s.lo)*(S.liv==="regione"?.5:.3):0;for(var j=0;j<lib.length;j++){var d=km(s.la,s.lo,lib[j].la,lib[j].lo);if(d<=R)v.push([lib[j].s-d*(pi?12:1.1),lib[j]])}v.sort(function(a,b){return b[0]-a[0]});var t=0;v.slice(0,per).forEach(function(x){t+=x[0]+40});
      if(eve.length)t+=30*Math.min(3,ev.filter(function(e){return km(s.la,s.lo,e.la,e.lo)<=R}).length);if(!best||t-p*2>best.t)best={t:t-p*2,v:v,s:s}});
    if(!best)break;var tp=[],nq={};while(tp.length<per){var m=null,mv=-1e9;best.v.slice(0,80).forEach(function(x){if(tp.indexOf(x[1])>=0)return;var y=x[0]-26*(nq[x[1].q]||0)/(S.voci[x[1].q]||1);if(tp.some(function(z){return z.n===x[1].n||km(z.la,z.lo,x[1].la,x[1].lo)<.03}))y-=60;if(y>mv){mv=y;m=x[1]}});if(!m)break;tp.push(m);nq[m.q]=(nq[m.q]||0)+1;usati[m.i]=usati["n"+m.n]=1}
    var cx={la:0,lo:0};tp.forEach(function(x){cx.la+=x.la/tp.length;cx.lo+=x.lo/tp.length});pr=cx;
    var sera=null;eve.forEach(function(v){var l=ev.filter(function(e){return e.v===v&&!usati["e"+e.n]&&km(cx.la,cx.lo,e.la,e.lo)<=R}).sort(function(a,b){return (b.certo-a.certo)*50+km(cx.la,cx.lo,a.la,a.lo)-km(cx.la,cx.lo,b.la,b.lo)}),n=v===vk.spettacoli?1:Math.min(2,S.voci[v]);l.slice(0,n).forEach(function(e){usati["e"+e.n]=1;var o={t:"e",n:e.n,c:e.c,la:e.la,lo:e.lo,m:v===vk.spettacoli?120:75,q:v,luogo:e.luogo,link:e.link};if(v===vk.spettacoli)sera=o;else tp.push(o)})});
    /* ordine più corto: tutte le prove, sono poche tappe */
    var ord=null,om=1e9;(function pe(a,r,t){if(t>=om)return;if(!r.length){om=t;ord=a;return}r.forEach(function(x,j){pe(a.concat(x),r.slice(0,j).concat(r.slice(j+1)),t+(a.length?km(a[a.length-1].la,a[a.length-1].lo,x.la,x.lo):0))})})([],tp.slice(0,7),0);
    var ok=tav.length?tav:[vk.trattorie],loc=function(x){var b=null,bv=-1e9;TAV.forEach(function(r,j){if(usati["r"+j]||ok.indexOf(r[5])<0)return;var d=km(x.la,x.lo,r[2],r[3]);if(d>(pi?3:tav.length?25:15))return;var v=r[4]*.35-d*(pi?12:2.2)+10*(S.voci[r[5]]||0);if(v>bv){bv=v;b=j}});if(b==null)return null;usati["r"+b]=1;var r=TAV[b];return {t:"r",n:r[0],c:r[1],la:r[2],lo:r[3],m:80,q:r[5],pag:r[6],pv:r[7]}};
    var ora=570,righe=[],pranzo=false,ult=null;function su(x){if(ult){x.st=strada(ult,x);ora+=x.st.m}ora=Math.ceil(ora/5)*5;x.ora=ora;ora+=x.m||60;righe.push(x);ult=x}
    ord.forEach(function(x,j){if(!pranzo&&(ora>=735||j>=Math.ceil(ord.length/2))){pranzo=true;var p=loc(ult||x);if(p){ora=Math.max(ora,735);su(p)}}su(x)});ora=Math.max(ora+15,1170);if(sera){sera.sera=1;var c=loc(sera);if(c){ora=1140;su(c)}ora=Math.max(ora,1245);su(sera)}else{var c2=loc(ult||cx);if(c2)su(c2)}
    G.push({d:gi,r:righe})}
  return G}
N.componi=componi;var vk={},GIRO=null,gq=0,carta=null,strato=null;
function fatti(pv){return FATTI[pv]||(FATTI[pv]=fetch("fatti/"+pv+".json").then(function(r){return r.json()}))}
function apriGiro(){GIRO=componi();gq=0;var d=$("#giro");if(!d.open)d.showModal();giro()}
var hh=function(m){return ("0"+Math.floor(m/60)%24).slice(-2)+":"+("0"+m%60).slice(-2)};
az.chiudi=function(){$("#giro").close();return false};az.gg=function(v){gq=+v;giro();return false};
function giro(){var g=GIRO[gq],C=I.comuni,d=$("#giro");if(!g){d.firstChild.innerHTML='<div class="gt"><button data-f="chiudi" aria-label="Torna alle scelte">'+ico("indietro")+'</button><div><h2>'+esc(N.titolo())+'</h2></div></div><p class="vuoto">Qui non ci sono abbastanza posti per questi temi. Allarga il viaggio o aggiungi un tema.</p>';return}
  var kmt=g.r.reduce(function(a,x){return a+(x.st?x.st.k:0)},0),mi=g.r.reduce(function(a,x){return a+(x.st?x.st.m:0)},0);
  var pvs={};g.r.forEach(function(x){if(x.t==="l")pvs[C[x.c][1]]=1});
  Promise.all(Object.keys(pvs).map(fatti)).then(function(a){var F={};Object.keys(pvs).forEach(function(p,i){F[p]=a[i]});if(GIRO[gq]!==g)return;
    if(!$("#gcarta"))d.firstChild.innerHTML='<div class="gt"><button data-f="chiudi" aria-label="Torna alle scelte">'+ico("indietro")+'</button><div><h2></h2><p></p></div></div><div id="gcarta"></div><div class="gl"></div>';
    $(".gt h2",d).textContent=N.titolo();$(".gt p",d).textContent=S.g+(S.g===1?" giorno, ":" giorni, ")+(S.liv==="comune"?"a piedi":"in auto");
    N.metti($(".gl",d),'<div class="gd">'+GIRO.map(function(x,i){return '<button data-f="gg" data-v="'+i+'" aria-pressed="'+(i===gq)+'"><b>Giorno '+(i+1)+"</b>"+N.data(x.d)+"</button>"}).join("")+'</div><p class="kt">'+(kmt<1?"Tutto vicino":"Circa "+Math.round(kmt)+" km e "+(mi<60?mi+" minuti":Math.floor(mi/60)+" h "+(mi%60||""))+" di strada (stima)")+"</p><ol>"+g.r.map(function(x){var m=x.t==="r"?"gusto":x.t==="e"?"eventi":x.q>=0?N.macro(x.q):"borghi",f=x.t==="l"?F[C[x.c][1]][x.i-OFF[C[x.c][1]]]:null,img=f&&f[1]?'<img alt="" loading="lazy" src="../../f/'+encodeURIComponent(f[1]===3?f[0].split("--")[1]:f[0])+'.webp">':'<i style="background:'+COL[m]+'">'+ico(m)+"</i>",te=x.t==="r"?(x.ora<1000?"Pranzo":"Cena")+": "+I.voci[x.q][2].toLowerCase():x.t==="e"?I.voci[x.q][2]+(x.luogo?", "+x.luogo:""):f?f[3][x.q]||f[2]:"";
      var li=x.t==="l"?"../../scorri/#luogo-"+encodeURIComponent(f[0]):x.t==="r"?"https://achdinners.com/"+(x.pag?"locale/"+x.pag+"/":"provincia/"+x.pv.toLowerCase()+"/"):/^https?:/.test(x.link||"")?x.link:"";
      return "<li>"+(x.st?'<p class="str">'+ico(x.st.p?"piedi":"auto")+x.st.m+" min</p>":"")+'<a href="'+esc(li)+'" target="_blank" rel="noopener">'+img+'<div><p class="o"><b>'+hh(x.ora)+"</b> "+esc(typeof x.c==="number"?C[x.c][0]:x.c)+(x.t==="l"&&x.q>=0?' <em style="color:'+COL[m]+'">'+esc(I.voci[x.q][2])+"</em>":x.t==="l"&&N.chiavi().length?" <em>Lì vicino</em>":"")+"</p><h3>"+esc(x.n)+"</h3><p>"+esc(te)+"</p></div></a></li>"}).join("")+"</ol>");
    if(carta&&!document.body.contains(carta.getContainer())){carta.remove();carta=null}
    if(!carta){carta=L.map("gcarta",{zoomControl:false,scrollWheelZoom:false});L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'}).addTo(carta);strato=L.layerGroup().addTo(carta)}
    strato.clearLayers();var pp=g.r.map(function(x){return [x.la,x.lo]});L.polyline(pp,{color:"#16211b",weight:3,opacity:.55,dashArray:"1 7",lineCap:"round"}).addTo(strato);g.r.forEach(function(x,i){var m=x.t==="r"?"gusto":x.t==="e"?"eventi":x.q>=0?N.macro(x.q):"borghi";L.marker([x.la,x.lo],{title:x.n,icon:L.divIcon({className:"sp",iconSize:[28,28],html:'<b style="background:'+COL[m]+'">'+(i+1)+"</b>"})}).addTo(strato)});carta.invalidateSize();carta.fitBounds(pp,{padding:[34,34],maxZoom:15,animate:false});$(".gl",d).scrollTop=0})}

/* i giri pronti di tavola ed eventi si contano sul momento, con i giorni scelti */
function vivi(){var s=S.voci,fi=N.piu(S.d,S.g-1);["trattorie","stelle","pizzerie","mostre","spettacoli","visite"].forEach(function(k){var i=vk[k];S.voci={};S.voci[i]=2;[["zona",2],["regione",1],["comune",1]].forEach(function(l){N.aree(l[0]).slice(0,l[1]).forEach(function(a){var f=N.dentro(l[0],a[0]),x=I.voci[i][0]==="gusto"?TAV.filter(function(r){return r[5]===i&&f(r[1])}).sort(function(p,q){return q[4]-p[4]}).slice(0,2).map(function(r){return [r[0],"a "+(I.comuni[r[1]]||[r[1]])[0]+"."]}):EV.filter(function(e){return e.v===i&&f(e.c)&&vivo(e,S.d,fi)}).sort(function(p,q){return q.certo-p.certo}).slice(0,2).map(function(e){return [e.n,(e.luogo?e.luogo+", ":"")+(I.comuni[e.c]||[e.c])[0]+"."]});I.giri.push([i,l[0],a[0],a[1],0,x])})})});S.voci=s}
/* ---- avvio ---- */
N.avvia=function(ok){var J=function(f){return fetch(f).then(function(r){if(!r.ok)throw f;return r.json()})};
  J("indice.json").then(function(i){I=N.I=i;var n=0;i.luoghi.forEach(function(l,k){var p=i.comuni[l[1]][1];if(OFF[p]==null)OFF[p]=k});i.voci.forEach(function(v,k){vk[v[1]]=k});N.vk=vk;
    var s=document.createElementNS("http://www.w3.org/2000/svg","svg");s.setAttribute("width",0);s.setAttribute("height",0);s.style.position="absolute";s.innerHTML='<g id="italia">'+i.regioni.map(function(r){return '<path d="'+r[1]+'"/>'}).join("")+"</g>";document.body.appendChild(s);ok();
    J("tavola.json").then(function(t){TAV=t;N.agg();return J("eventi.json")}).then(function(l){var m={};i.comuni.forEach(function(c,k){m[c[0]+c[1]]=k});EV=l.map(function(e){return {n:e[0],c:m[e[1]+e[10]]==null?e[1]:m[e[1]+e[10]],la:e[2],lo:e[3],dal:e[4],al:e[5],v:e[6],luogo:e[7],link:e[8],certo:e[9],date:Array.isArray(e[11])?e[11]:null}});N.pronto=true;vivi();N.agg()})})
  .catch(function(e){console.error(e);$("#main").innerHTML='<p class="vuoto">Non riesco a scaricare i dati: controlla la rete e ricarica la pagina.</p>'})};
return N})();
