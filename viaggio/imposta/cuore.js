/* «Imposta il viaggio» (Stefano 26/12/2026: base Carrello, variante Elenco, con le revisioni): i dati, le scelte, la cartina e il calcolo del giro.
   imposta.js disegna la pagina, frasi.js ha l'inglese; i dati li scrive sorgenti/viaggio/temi.py. Il viaggio pronto si apre in ../index.html, che resta
   la schermata di sempre: qui si sceglie, lì si rielabora */
var N=(function(){
"use strict";
var $=function(s,r){return (r||document).querySelector(s)},T=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var esc=function(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
/* inglese: ?lang=en, poi la scelta fatta nel resto della guida */
var EN=(function(){var q=/[?&]lang=(it|en)\b/.exec(location.search),l=q&&q[1];try{if(l)localStorage.setItem("lang",l);else l=localStorage.getItem("lang")}catch(e){}
  if(l!=="it"&&l!=="en"){if(navigator.webdriver||/bot|crawl|spider|lighthouse/i.test(navigator.userAgent))return false;return !(navigator.languages||[navigator.language||"it"]).some(function(x){return /^it\b/i.test(x)})}return l==="en"})();
function t(x,p){return (EN&&FRASI[x]||x).replace(/\{(\w)\}/g,function(m,k){return p&&p[k]!=null?p[k]:m})}if(EN)document.documentElement.lang="en";
var LIV=[["comune","Comune","Un paese o una città, a piedi"],["citta","Dintorni","Una città e 20 km intorno, in auto"],["zona","Zona","Tuscia, Chianti, Salento…, in auto"],["regione","Regione","Una regione intera, in auto"]];
var COL={storia:"#a4462b",arte:"#7a4a86",sacro:"#4d5a9c",borghi:"#75603c",natura:"#2f7a5c",gusto:"#a07a12",eventi:"#2c6a96"};
var ICO={storia:"M4 20h16M6 20v-9M10 20v-9M14 20v-9M18 20v-9M3.500 11 12 4.500l8.500 6.500z",arte:"M4 5h16v14H4zM4 16l5-5 4 4 3-3 4 4M15.500 9h.01",sacro:"M12 2.500v6M9.500 5h5M12 8.500 6 13v7.500h12V13zM10 20.500V16a2 2 0 0 1 4 0v4.500",borghi:"M4 20.500V9h3V6.500h2.500V9h5V6.500H17V9h3v11.500zM10 20.500V16h4v4.500",natura:"M3 19.500 9 8l4 7 2.500-4 5.500 8.500zM17 6.500h.01",gusto:"M7 3.500v7M4.800 3.500V8a2.200 2.200 0 0 0 4.400 0V3.500M7 10.500v10M17 20.500v-17c-2.500 1.500-3.500 4.500-3.500 9H17",eventi:"M3.500 7h17v3.500a1.800 1.800 0 0 0 0 3.500v3.500h-17V14a1.800 1.800 0 0 0 0-3.500zM14 7.500v2M14 11.500v2M14 15v2",mappa:"M9 4 3.500 6v14L9 18l6 2 5.500-2V4L15 6zM9 4v14M15 6v14",piu:"M12 5v14M5 12h14",meno:"M5 12h14",via:"M6 6l12 12M18 6 6 18",cerca:"M10.500 4a6.500 6.500 0 1 0 0 13 6.500 6.500 0 0 0 0-13zM20 20l-4.700-4.700",auto:"M4 16.500v-4l2-5.500h12l2 5.500v4zM4 12.500h16M7 16.500v2M17 16.500v2",piedi:"M13 4.500h.01M10 21l2-6-2.500-2.500L11 8l3 2 2.500 1M12 15l3 6M9.500 9 7 11.500",freccia:"M9 5l7 7-7 7",indietro:"M15 5l-7 7 7 7",giu:"M5 9l7 7 7-7",qui:"M12 3v3M12 18v3M3 12h3M18 12h3M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10z",mix:"M4 7h10M18 7h2M4 17h2M10 17h10M16 5v4M8 15v4",giorni:"M4 6h16v14H4zM4 10h16M8 3.500v4M16 3.500v4"};
var ico=function(k,cl){return '<svg class="ic '+(cl||"")+'" viewBox="0 0 24 24" aria-hidden="true"><path d="'+ICO[k]+'"/></svg>'};
var d0=new Date();d0.setDate(d0.getDate()+1);var iso=function(d){return d.getFullYear()+"-"+("0"+(d.getMonth()+1)).slice(-2)+"-"+("0"+d.getDate()).slice(-2)};
var S={liv:"zona",area:null,voci:{},g:2,d:iso(d0),ri:"giusto",gd:[],base:null,pl:[],solo:false,vu:"pc"},I=null,TAV=[],EV=[],N={EN:EN,t:t,S:S,$:$,T:T,esc:esc,ico:ico,LIV:LIV,COL:COL,az:{}},OFF={},FATTI={};
N.oggi=iso(new Date());var num=function(n){return String(n).replace(/\B(?=(\d{3})+$)/g,EN?",":".")};N.num=num;
var pia=N.pia=function(s){return s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase()};
function km(a,b,c,d){var r=Math.PI/180,x=(d-b)*r*Math.cos((a+c)/2*r),y=(c-a)*r;return Math.sqrt(x*x+y*y)*6371}
function strada(a,b){var d=km(a.la,a.lo,b.la,b.lo);if(d<1.1||(S.liv==="comune"&&d<3))return {m:Math.max(1,Math.round(d*1.3/4.5*60)),k:d*1.3,p:1};var s=d*1.35;return {m:Math.round(s/(s<5?25:s<30?45:65)*60)+5,k:s,p:0}}
var X=function(lo){return I.px[0][0]*lo+I.px[0][1]},Y=function(la){return I.px[1][0]*la+I.px[1][1]};
N.piu=function(d,n){var x=new Date(d+"T12:00:00");x.setDate(x.getDate()+n);return iso(x)};
N.data=function(d){var x=new Date(d+"T12:00:00");return EN?["Sun","Mon","Tue","Wed","Thu","Fri","Sat"][x.getDay()]+" "+x.getDate()+" "+["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][x.getMonth()]:["dom","lun","mar","mer","gio","ven","sab"][x.getDay()]+" "+x.getDate()+" "+["gen","feb","mar","apr","mag","giu","lug","ago","set","ott","nov","dic"][x.getMonth()]};

/* ---- aree e temi ---- */
N.dentro=function(liv,area){var C=I.comuni;if(area==null)return function(){return true};if(liv==="comune")return function(c){return c===area};if(liv==="zona")return function(c){return C[c]&&C[c][5].indexOf(area)>=0};if(liv==="regione")return function(c){return C[c]&&C[c][4]===area};
  var b=C[area],m={};return function(c){if(m[c]==null)m[c]=!!C[c]&&km(b[2],b[3],C[c][2],C[c][3])<=20;return m[c]}};
N.nome=function(liv,area){liv=liv||S.liv;area=area===undefined?S.area:area;if(area==null)return t("tutta Italia");return liv==="regione"?t(I.regioni[area][0]):liv==="zona"?I.zone[area]:liv==="citta"?t("{c} e dintorni",{c:I.comuni[area][0]}):I.comuni[area][0]};
N.voce=function(i){return I.voci[i][EN?4:2]};
N.chiavi=function(){return Object.keys(S.voci).filter(function(k){return S.voci[k]>0}).map(Number)};
N.macro=function(i){return I.voci[i][0]};
N.titolo=function(){var k=N.chiavi();return k.length?k.slice(0,3).map(N.voce).join(" + ")+(k.length>3?" + "+(k.length-3):"")+", "+N.meta():N.meta()};
/* la meta: il posto scelto, o i comuni dei luoghi scelti */
N.meta=function(){if(S.area!=null||!S.pl.length)return N.nome();var c=[];N.scelti_().forEach(function(i){var n=I.comuni[I.luoghi[i][1]][0];if(c.indexOf(n)<0)c.push(n)});return !c.length?t("i tuoi luoghi"):c.length<4?c.slice(0,-1).join(", ")+(c.length>1?t(" e "):"")+c[c.length-1]:c[0]+", "+c[1]+t(" e altri {n}",{n:c.length-2})};
var MEMO={};
/* quanti posti ha ogni voce nell'area scelta (gli eventi solo nei giorni del viaggio) */
N.conta=function(){var ch=[S.liv,S.area,S.g,S.d,TAV.length,EV.length].join("|");if(MEMO.ch===ch)return MEMO.v;if(!N.ci)return I.conta0;var f=N.dentro(S.liv,S.area),v=I.voci.map(function(){return 0});I.luoghi.forEach(function(l){if(f(l[1]))l[6].forEach(function(x){v[x<0?-x-1:x]++})});TAV.forEach(function(l){if(f(l[1]))v[l[5]]++});var fi=N.piu(S.d,S.g-1);EV.forEach(function(e){if(f(e.c)&&vivo(e,S.d,fi))v[e.v]++});MEMO={ch:ch,v:v};return v};
function vivo(e,da,a){if(e.al<da||e.dal>a)return false;if(!e.date)return true;return e.date.some(function(x){return x>=da&&x<=a})}
N.punti=function(liv,area,voci){liv=liv||S.liv;area=area===undefined?S.area:area;voci=voci||N.chiavi();var f=N.dentro(liv,area),s={},r={},n=0;voci.forEach(function(i){s[i]=1});var fi=N.piu(S.d,S.g-1);function su(v,la,lo){var m=I.voci[v][0];(r[m]=r[m]||[]).push(X(lo).toFixed(1)+" "+Y(la).toFixed(1));n++}
  if(voci.length){I.luoghi.forEach(function(l){if(!f(l[1]))return;for(var j=0;j<l[6].length;j++){var v=l[6][j];v=v<0?-v-1:v;if(s[v]){su(v,l[2],l[3]);return}}});TAV.forEach(function(l){if(s[l[5]]&&f(l[1]))su(l[5],l[2],l[3])});EV.forEach(function(e){if(s[e.v]&&f(e.c)&&vivo(e,S.d,fi))su(e.v,e.la,e.lo)})}
  return {m:r,n:n}};
N.quanti=function(){if(!N.ci)return I.nl;return N.chiavi().length?N.punti().n:I.luoghi.filter(function(f){return function(l){return f(l[1])}}(N.dentro(S.liv,S.area))).length};
/* le aree con più posti per i temi scelti: servono alla cartina e ai consigli */
N.aree=function(liv){var ch=[liv,N.chiavi().join(),S.d,S.g,TAV.length,EV.length].join("|");if(N.aree[liv]&&N.aree[liv].ch===ch)return N.aree[liv].l;if(!N.ci)return I.aree0(liv);var r={},s={},k=N.chiavi(),fi=N.piu(S.d,S.g-1);k.forEach(function(i){s[i]=S.voci[i]});function su(c,p){var C=I.comuni[c];if(!C)return;(liv==="regione"?[C[4]]:liv==="zona"?C[5]:[c]).forEach(function(a){r[a]=(r[a]||0)+p})}
  I.luoghi.forEach(function(l){if(!k.length)return su(l[1],1);if(l[6].some(function(v){return s[v<0?-v-1:v]}))su(l[1],1)});if(k.length){TAV.forEach(function(l){if(s[l[5]])su(l[1],1)});EV.forEach(function(e){if(s[e.v]&&vivo(e,S.d,fi))su(e.c,1)})}
  var l=Object.keys(r).map(function(a){return [+a,r[a]]}).sort(function(a,b){return b[1]-a[1]});N.aree[liv]={ch:ch,l:l};return l};
N.centro=function(liv,area){var f=N.dentro(liv,area),a=[1e9,1e9,-1e9,-1e9];if(area==null)return [0,0,903,1066];I.comuni.forEach(function(c,i){if(c[6]&&f(i)){var x=X(c[3]),y=Y(c[2]);a=[Math.min(a[0],x),Math.min(a[1],y),Math.max(a[2],x),Math.max(a[3],y)]}});var w=Math.max(a[2]-a[0],liv==="comune"?26:14),h=Math.max(a[3]-a[1],liv==="comune"?26:14),p=Math.max(w,h)*.22+3;return [(a[0]+a[2]-w)/2-p,(a[1]+a[3]-h)/2-p,w+2*p,h+2*p]};
/* un puntino per casella: la forma si legge e il disegno resta leggero */
/* i colori chiari dei puntini sulla cartina scura di Scorri: scritti qui perché Safari non applica «filter» dentro un disegno */
var CHIARI={storia:"#ff7f4d",arte:"#dd90f2",sacro:"#9dabff",borghi:"#e6bb6e",natura:"#74e6b4",gusto:"#ffd23a",eventi:"#63bcff"};
var strade=function(m,passo,col){return Object.keys(m).map(function(k){var v={};m[k]=passo?m[k].filter(function(p){var q=p.split(" "),c=Math.round(q[0]/passo)+"|"+Math.round(q[1]/passo);return v[c]?0:(v[c]=1)}):m[k];return '<path class="pt" style="stroke:'+(col||COL)[k]+'" d="'+m[k].map(function(p){return "M"+p+"h0"}).join("")+'"/>'}).join("")};
/* l'iconcina di una scelta e di una voce (icone.js) */
N.icoScelta=function(k){return '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">'+ICOSCELTE[k]+"</svg>"};
N.icoVoce=function(i){return '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">'+ICOVOCI[I.voci[i][1]]+"</svg>"};
N.mini=function(liv,area,voci,intera){var b=N.centro(liv,area),v=b.map(function(x){return x.toFixed(1)}).join(" ");return '<svg class="mini'+(area==null?" ita":"")+'" viewBox="'+v+'" preserveAspectRatio="xMidYMid '+(intera?"meet":"slice")+'" aria-hidden="true">'+(intera?'<use class="int" href="intorno.svg?v=1#intorno"/><use class="alone" href="#italia"/><use class="alone al2" href="#italia"/><use class="costa" href="#italia"/>':"")+'<use href="#italia"/>'+strade(N.punti(liv,area,voci).m,Math.max(b[2],b[3])/(intera?90:30),intera&&CHIARI).replace(/^.*$/,function(p){return (intera?p.replace(/class="pt"/g,'class="pt om"'):"")+p})+"</svg>"};

/* ---- la cartina: si toccano regioni, zone o comuni; i puntini sono i posti dei temi scelti ---- */
var corto=function(s){return /^Emilia/.test(s)?s:s.replace(/-.*|, .*/,"")};
/* 30/12/2026 (Stefano 11:11: «dovrebbe essere possibile zoomarla e ci dovrebbero essere un po' più di comuni, pur mantenendo estremamente elegante il tutto»):
   si ingrandisce con la rotella, con due dita e coi tasti, si sposta trascinando. I nomi si diradano da soli: prima i posti più ricchi, avvicinandosi tutti gli altri;
   chi non ha spazio per il nome resta un puntino da toccare. Da vicino arrivano i confini precisi (contorni.json) */
N.cartina=function(el){var IT=[0,0,903,1066],MIN=22;
  el.innerHTML='<svg class="cart" preserveAspectRatio="xMidYMid meet" role="group" aria-label="'+t("Cartina d'Italia")+'"><use class="int" href="intorno.svg?v=1#intorno"/><path class="riva" d="'+I.regioni.map(function(r){return r[1]}).join("")+'"/><g class="rg">'+I.regioni.map(function(r,i){return '<path data-r="'+i+'" d="'+r[1]+'"/>'}).join("")+'</g><path class="pv" d=""/><g class="ptt"></g><g class="et"></g></svg><small class="cred" hidden>'+t("Confini ISTAT")+'</small><div class="zoom" role="group" aria-label="'+t("Cartina d'Italia")+'"><button data-z="1" aria-label="'+t("Avvicina")+'">'+ico("piu")+'</button><button data-z="-1" aria-label="'+t("Allontana")+'">'+ico("meno")+'</button><button class="tutta" data-f="italia" aria-label="'+t("Tutta Italia")+'" title="'+t("Tutta Italia")+'" hidden>'+N.icoScelta("italia")+"</button></div>";
  var sv=$("svg",el),host=el.parentNode,v=null,an=0,K="",mano=0,fine=0,passo=-1,PT=null;
  /* quanto vale un punto dello schermo sulla cartina, e dove comincia il disegno */
  function mis(){var w=el.clientWidth||360,h=el.clientHeight||300,k=Math.max(v[2]/w,v[3]/h);return {w:w,h:h,k:k,x:v[0]+v[2]/2-w*k/2,y:v[1]+v[3]/2-h*k/2}}
  function centro(l,i){var m=N.cen[l]||(N.cen[l]={}),c=m[i];if(!c){if(l==="comune"){var q=I.comuni[i];c=[X(q[3]),Y(q[2])]}else{var b=N.centro(l,i);c=[b[0]+b[2]/2,b[1]+b[3]/2]}m[i]=c}return c}
  /* i nomi non finiscono sotto la barra di ricerca, «Vicino a me» e i tasti */
  function coperti(m){var a=el.getBoundingClientRect();return T(".ds>*,.ch,.zoom,.cred",host).map(function(x){return x.getBoundingClientRect()}).filter(function(r){return r.width}).map(function(r){return [m.x+(r.left-a.left-6)*m.k,m.y+(r.top-a.top-6)*m.k,m.x+(r.right-a.left+6)*m.k,m.y+(r.bottom-a.top+6)*m.k]})}
  function etichette(){var l=S.liv==="citta"?"comune":S.liv,com=l==="comune",m=mis(),k=m.k,ox=m.x,oy=m.y,w=m.w*k,h=m.h*k,occ=coperti(m),o="",p="",soli=[],n=0,tetto=Math.max(14,Math.min(64,m.w*m.h/9500));
    var a=N.aree(l).filter(function(x){var c=centro(l,x[0]);return c[0]>ox&&c[0]<ox+w&&c[1]>oy&&c[1]<oy+h});if(S.area!=null)a=a.filter(function(x){return x[0]===S.area}).concat(a.filter(function(x){return x[0]!==S.area}));
    a.forEach(function(x,j){var c=centro(l,x[0]),on=S.area===x[0],nome=corto(N.nome(l,x[0])),g=on||!com||n<tetto*.36,fs=(l==="regione"?14.500:g?13.500:12)*k,q=num(x[1]),tw=((nome.length+q.length+1)*(g?7:6.100)+(on?14:6))*k,th=(on?26:20)*k,bx=[c[0]-tw/2,c[1]-th/2,c[0]+tw/2,c[1]+th/2];
      /* al bordo il nome scelto rientra, gli altri si tolgono */
      if(n>=tetto||bx[0]<ox+4*k||bx[1]<oy+4*k||bx[2]>ox+w-4*k||bx[3]>oy+h-4*k||occ.some(function(z){return bx[0]<z[2]&&bx[2]>z[0]&&bx[1]<z[3]&&bx[3]>z[1]})){if(com)soli.push([x,c]);return}
      n++;occ.push([bx[0]-(g?9:6)*k,bx[1]-(g?7:5)*k,bx[2]+(g?9:6)*k,bx[3]+(g?7:5)*k]);
      /* l'area da toccare è più alta del nome */
      o+='<g class="eti'+(on?" on":g?"":" min")+'" data-f="area" data-v="'+x[0]+'" role="button" tabindex="0" aria-label="'+esc(nome+" "+q)+'"><rect x="'+bx[0]+'" y="'+bx[1]+'" width="'+tw+'" height="'+th+'" rx="'+th/2+'"/><text x="'+c[0]+'" y="'+(c[1]+fs*.350)+'" font-size="'+fs+'" stroke-width="'+3.200*k+'" text-anchor="middle">'+esc(nome)+' <tspan font-size="'+fs*.86+'">'+q+"</tspan></text></g>"});
    if(com&&soli.length<240)soli.forEach(function(s){var c=s[1];if(occ.some(function(z){return c[0]>z[0]&&c[0]<z[2]&&c[1]>z[1]&&c[1]<z[3]}))return;p+='<g class="solo" data-f="area" data-v="'+s[0][0]+'"><title>'+esc(N.nome(l,s[0][0]))+" "+num(s[0][1])+'</title><circle class="tocca" cx="'+c[0]+'" cy="'+c[1]+'" r="'+9*k+'"/><circle cx="'+c[0]+'" cy="'+c[1]+'" r="'+2.200*k+'"/></g>'});
    $(".et",sv).innerHTML=p+o}
  function mostra(){sv.setAttribute("viewBox",v.join(" "));var k=mis().k;sv.classList.toggle("vicina",k<.8);$(".cred",el).hidden=k>=.8;if(k<.8)precisi();$(".tutta",el).hidden=S.area==null&&!mano;$('[data-z="1"]',el).disabled=Math.min(v[2],v[3])<=MIN*1.02;$('[data-z="-1"]',el).disabled=v[2]>=IT[2]*1.15||v[3]>=IT[3]*1.15;etichette()}
  /* i confini precisi si scaricano una volta sola, la prima volta che ci si avvicina */
  function precisi(){if(fine)return;fine=1;fetch("contorni.json?v=1").then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){T(".rg path",sv).forEach(function(p,i){p.setAttribute("d",d.r[i])});$(".riva",sv).setAttribute("d",d.r.join(""));$(".pv",sv).setAttribute("d",d.p);var q=document.createElementNS("http://www.w3.org/2000/svg","path");q.setAttribute("class","int");q.setAttribute("fill-rule","evenodd");q.setAttribute("d",d.n);sv.replaceChild(q,$(".int",sv))}).catch(function(){setTimeout(function(){fine=0},8000)})}
  /* i puntini dei temi: più ci si avvicina, più sono fitti */
  function puntini(nuovi){var p=v&&mis().k<.8?0:S.area==null?5:0;if(!nuovi&&p===passo)return;passo=p;if(nuovi||!PT)PT=N.punti().m;var m={};Object.keys(PT).forEach(function(x){m[x]=PT[x]});$(".ptt",sv).innerHTML=strade(m,p)+(S.pl.length?'<path class="pt psb" d="'+N.scelti_().map(function(i){var l=I.luoghi[i];return "M"+X(l[3]).toFixed(1)+" "+Y(l[2]).toFixed(1)+"h0"}).join("")+'"/>'+'<path class="pt psc" d="'+N.scelti_().map(function(i){var l=I.luoghi[i];return "M"+X(l[3]).toFixed(1)+" "+Y(l[2]).toFixed(1)+"h0"}).join("")+'"/>':"")}
  function va(b){cancelAnimationFrame(an);var da=v||b,t0=performance.now(),d=v&&!matchMedia("(prefers-reduced-motion:reduce)").matches?320:0;(function f(ora){var p=d?Math.max(0,Math.min(1,(ora-t0)/d)):1;p=1-Math.pow(1-p,3);v=b.map(function(x,i){return da[i]+(x-da[i])*p});mostra();if(p<1)an=requestAnimationFrame(f);else puntini()})(t0)}
  /* la vista ferma nei limiti: mai più larga dell'Italia, mai lontana da lei */
  function limiti(b){var m=mis(),w=m.w*b.k,h=m.h*b.k,k=b.k,cx=Math.max(0,Math.min(IT[2],b.x+w/2)),cy=Math.max(0,Math.min(IT[3],b.y+h/2));return [cx-w/2,cy-h/2,w,h]}
  function stretta(k){var m=mis(),hi=Math.max(IT[2]/m.w,IT[3]/m.h)*1.150;return Math.max(MIN/Math.min(m.w,m.h),Math.min(hi,k))}
  /* ingrandisce tenendo fermo il punto sotto le dita o il cursore */
  function zoom(f,px,py,dolce){var m=mis(),k=stretta(m.k*f),b;if(px==null){px=m.w/2;py=m.h/2}b=limiti({k:k,x:m.x+px*(m.k-k),y:m.y+py*(m.k-k)});mano=1;if(dolce)va(b);else{cancelAnimationFrame(an);v=b;fermo()}}
  var at=0,qz=0;function fermo(){if(!at)at=requestAnimationFrame(function(){at=0;mostra()});clearTimeout(qz);qz=setTimeout(puntini,160)}
  function agg(){var b=S.area!=null?N.centro(S.liv,S.area):IT,k=b.join();PT=null;var ar=N.aree("regione"),mx=ar.length?ar[0][1]:1,q={};ar.forEach(function(x){q[x[0]]=x[1]});T(".rg path",sv).forEach(function(p,i){p.style.fillOpacity=N.chiavi().length?.15+.85*Math.sqrt((q[i]||0)/mx):.5;p.classList.toggle("on",S.liv==="regione"&&S.area===i)});sv.classList.toggle("ita",S.area==null);
    /* chi si è già avvicinato e tocca un posto che vede resta dov'è */
    if(!v||N.intera||k!==K&&!(mano&&resta())){mano=0;va(b)}else mostra();N.intera=0;K=k;puntini(1)}
  function resta(){if(S.area==null)return true;if(S.liv!=="comune"&&S.liv!=="citta")return false;var m=mis(),c=centro("comune",S.area);return m.k<.45*Math.max(IT[2]/m.w,IT[3]/m.h)&&c[0]>m.x&&c[0]<m.x+m.w*m.k&&c[1]>m.y&&c[1]<m.y+m.h*m.k}
  new ResizeObserver(function(){if(v)mostra()}).observe(el);
  /* dita, mouse e rotella valgono su tutta la parte della cartina, anche sul mare e dietro la barra di ricerca */
  var D={},nd=0,mosso=0,U=null,fuori=function(x){return x.closest&&x.closest(".ds,.ch,.fatto,.zoom")};
  function dita(){var l=Object.keys(D).map(function(i){return D[i]}),r=el.getBoundingClientRect(),x=0,y=0;l.forEach(function(q){x+=q[0]/l.length;y+=q[1]/l.length});return {x:x-r.left,y:y-r.top,d:l.length>1?Math.hypot(l[0][0]-l[1][0],l[0][1]-l[1][1]):0}}
  host.addEventListener("pointerdown",function(e){if(!v||fuori(e.target)||e.button)return;if(!nd)mosso=0;if(!D[e.pointerId])nd++;D[e.pointerId]=[e.clientX,e.clientY];U=dita();U.x0=U.x;U.y0=U.y});
  window.addEventListener("pointermove",function(e){if(!D[e.pointerId])return;if(e.pointerType==="mouse"&&!e.buttons)return via(e);D[e.pointerId]=[e.clientX,e.clientY];var q=dita();if(!mosso&&nd<2&&Math.hypot(q.x-U.x0,q.y-U.y0)<6)return;if(!mosso){mosso=1;host.classList.add("trascina");cancelAnimationFrame(an)}
    var m=mis(),k=U.d&&q.d?stretta(m.k*U.d/q.d):m.k;mano=1;v=limiti({k:k,x:m.x+U.x*m.k-q.x*k,y:m.y+U.y*m.k-q.y*k});q.x0=U.x0;q.y0=U.y0;U=q;fermo()});
  function via(e){if(!D[e.pointerId])return;delete D[e.pointerId];nd--;if(nd){U=dita();U.x0=U.x;U.y0=U.y}else{host.classList.remove("trascina");if(mosso)setTimeout(function(){mosso=0},60)}}
  window.addEventListener("pointerup",via);window.addEventListener("pointercancel",via);
  host.addEventListener("click",function(e){if(mosso&&!fuori(e.target)){e.stopPropagation();e.preventDefault()}},true);
  host.addEventListener("wheel",function(e){if(!v||fuori(e.target))return;e.preventDefault();var r=el.getBoundingClientRect(),d=e.deltaY*(e.deltaMode===1?18:1);zoom(Math.exp(Math.max(-90,Math.min(90,d))*(e.ctrlKey?.011:.0022)),e.clientX-r.left,e.clientY-r.top)},{passive:false});
  el.addEventListener("click",function(e){var z=e.target.closest("[data-z]");if(z)zoom(z.dataset.z>0?.5:2,null,null,1)});
  sv.addEventListener("click",function(e){var p=e.target.closest("path[data-r]");if(p&&!e.target.closest("[data-f]")){if(S.liv==="regione")fai("area",p.dataset.r);else if(mis().k>.8){/* si avvicina alla regione toccata */mano=1;va(N.centro("regione",+p.dataset.r))}}});
  return agg};
N.cen={};

/* ---- scelte ---- */
var az=N.az;
az.luogo=function(id){var i=S.pl.indexOf(id);if(i>=0){S.pl.splice(i,1);if(!S.pl.length)S.solo=false;else if(N.dritto&&!N.gm)S.g=N.servono();return}if(S.pl.length>=MAXPL){N.detto(t("Per un viaggio solo bastano {n} luoghi",{n:MAXPL}));return}S.pl.push(id);giusti()};
/* aggiungendo luoghi i giorni crescono da soli, quando servono */
function giusti(){var g=N.servono();if(g>S.g){S.g=g;N.detto(t("Per i luoghi scelti servono {n} giorni",{n:g}))}}
az.solo=function(){S.solo=!S.solo;if(!S.solo&&N.resto)N.resto()};az.vu=function(v){S.vu="pcvs".split("").filter(function(k){return k===v?S.vu.indexOf(k)<0:S.vu.indexOf(k)>=0}).join("")};
N.salvati=function(){try{return JSON.parse(localStorage.getItem("fav")||"[]").map(function(x){return x.indexOf("--")>0?x:"bologna-bo--"+x}).filter(function(x){return /^[a-z0-9-]+--[a-z0-9-]+$/.test(x)})}catch(e){return []}};
az.liv=function(v){if(S.liv===v)return;var da=S.liv,a=S.area;S.liv=v;if(a==null&&S.base!=null&&(da==="zona"||da==="regione")){a=S.base;da="comune"}if(a!=null){/* si allarga o si stringe restando lì; un comune senza zona si ricorda per il passo dopo */var c=da==="comune"||da==="citta"?a:N.aree("comune").map(function(x){return x[0]}).filter(N.dentro(da,a))[0];S.base=c;S.area=c==null?null:v==="regione"?I.comuni[c][4]:v==="zona"?(I.comuni[c][5].length?I.comuni[c][5][0]:null):c;if(c!=null&&S.area==null)N.detto(t("{p} non sta in una delle zone della guida: scegline una",{p:I.comuni[c][0]}))}};
az.area=function(v){v=+v;S.base=null;S.area=S.area===v?null:v};az.italia=function(){S.area=S.base=null;N.intera=1};
az.vicino=function(){if(!navigator.geolocation)return N.detto(t("Il telefono non dà la posizione"));navigator.geolocation.getCurrentPosition(function(p){var m=null,b=1e9;I.comuni.forEach(function(c,i){if(!c[6])return;var d=km(p.coords.latitude,p.coords.longitude,c[2],c[3])-Math.min(c[6],20)*.15;if(d<b){b=d;m=i}});if(m!=null){S.liv="citta";S.area=m;S.base=null;N.agg()}},function(){N.detto(t("Non riesco a leggere la posizione: scrivi il nome del posto"))},{timeout:9000});return false};
az.voce=function(v){if(S.voci[v])delete S.voci[v];else S.voci[v]=2};
az.piu=function(v){S.voci[v]=S.voci[v]?Math.min(3,S.voci[v]+1):2};az.meno=function(v){S.voci[v]=(S.voci[v]||0)-1;if(S.voci[v]<1)delete S.voci[v]};
/* 1/1/2027 (Stefano 14:44: «volevo ridurre a un giorno, non me lo fa fare»): i giorni li decide chi viaggia; fino a dodici luoghi in un giorno, con l'avviso che è una corsa */
var PIENO=12;az.g=function(v){var mi=Math.ceil(S.pl.length/PIENO);if(+v<mi){N.detto(t("Per i luoghi scelti servono {n} giorni",{n:mi}));return false}S.g=+v;N.gm=1;N.scelti=1};az.azzera=function(){S.voci={}};
N.vivi=function(){vivi()};
/* un giro porta con sé i suoi temi (uno o due) e i suoi giorni; se chi legge ha chiesto una durata, vale quella */
N.temi=function(g){return g[7]>=0?[g[0],g[7]]:[g[0]]};
N.durata=function(g){return N.vuole||(g[6]||S.g)};
az.giro=function(v){var g=String(v).charAt(0)==="q"?N.GQ[+v.slice(1)]:I.giri[v];S.liv=g[1];S.area=g[2];S.pl=[];S.solo=false;S.g=N.durata(g);S.voci={};N.temi(g).forEach(function(i){S.voci[i]=2});if(/stelle|trattorie|pizzerie/.test(I.voci[g[0]][1]))S.voci[vk.sapori]=2};
N.attesi=[];/* un tocco fatto prima che arrivino i luoghi si esegue appena ci sono */
function fai(f,v,b){if(!az[f])return;if(!N.ci&&/^(area|vicino|voce|piu|meno|giro|trovato|vaia|liv|luogo)$/.test(f)){N.attesi.push([f,v,b]);N.detto(t("Un momento, arrivano i luoghi…"));return}var r=az[f](v,b);if(r!==false)N.agg()}N.fai=fai;
document.addEventListener("click",function(e){var b=e.target.closest("[data-f]");if(b){e.preventDefault();fai(b.dataset.f,b.dataset.v,b)}});
document.addEventListener("keydown",function(e){if((e.key==="Enter"||e.key===" ")&&e.target.matches&&e.target.matches("g[data-f]")){e.preventDefault();fai(e.target.dataset.f,e.target.dataset.v)}});
document.addEventListener("change",function(e){if(e.target.matches("[data-data]")&&e.target.value){S.d=e.target.value;N.agg()}});
/* cerca un comune, una zona o una regione */
document.addEventListener("input",function(e){if(!e.target.matches("[data-cerca]"))return;var q=pia(e.target.value.trim()),box=e.target.parentNode.querySelector(".sugg"),l=[];if(q.length<2){box.hidden=true;return}
  I.regioni.forEach(function(r,i){if(pia(r[0]).indexOf(q)===0||pia(t(r[0])).indexOf(q)===0)l.push(["regione",i,t(r[0]),t("regione"),9e3])});I.zone.forEach(function(z,i){if(pia(z).indexOf(q)>=0)l.push(["zona",i,z,t("zona"),8e3])});I.comuni.forEach(function(c,i){var p=pia(c[0]).indexOf(q);if(p===0||p>0&&pia(c[0])[p-1]===" ")l.push(["comune",i,c[0]+" ("+c[1]+")",t(c[6]===1?"1 luogo":"{n} luoghi",{n:c[6]}),c[6]+(p?0:50)+(pia(c[0])===q?9500:0)])});
  l.sort(function(a,b){return b[4]-a[4]});box.innerHTML=l.slice(0,6).map(function(x){return '<button data-f="trovato" data-v="'+x[0]+"|"+x[1]+'"><b>'+esc(x[2])+"</b><small>"+x[3]+"</small></button>"}).join("")||"<p>"+t("Nessun posto con questo nome")+"</p>";box.hidden=false});
az.vaia=function(v){v=v.split("|");S.base=null;S.liv=v[0];S.area=+v[1]};az.trovato=function(v){v=v.split("|");S.liv=v[0]==="comune"&&S.liv==="citta"?"citta":v[0];S.area=+v[1];T("[data-cerca]").forEach(function(i){i.value="";i.parentNode.querySelector(".sugg").hidden=true})};
N.cerca=function(){return '<div class="cerca">'+ico("cerca")+'<input data-cerca type="search" autocomplete="off" enterkeyhint="search" aria-label="'+t("Cerca un posto")+'" placeholder="'+t("Comune, zona o regione")+'"><div class="sugg" hidden></div></div>'};
/* Invio prende il primo suggerimento */
document.addEventListener("keydown",function(e){if(e.key==="Enter"&&e.target.matches&&e.target.matches("[data-cerca]")){var b=e.target.parentNode.querySelector(".sugg button");if(b){e.preventDefault();e.target.blur();b.click()}}});
N.livelli=function(){return '<div class="livelli" role="group" aria-label="'+t("Quanto è grande il viaggio")+'">'+LIV.map(function(l){return '<button data-f="liv" data-v="'+l[0]+'" aria-pressed="'+(S.liv===l[0])+'">'+N.icoScelta("l"+l[0])+t(l[1])+"</button>"}).join("")+"</div>"};
/* 29/12/2026 (Stefano 18:04 «quei giorni tondi non sono molto eleganti»): meno, quanti, più */
N.giorni=function(){var b=function(n,k,l){return '<button data-f="g" data-v="'+n+'" aria-label="'+t(l)+'"'+(n<1||n>7||n<Math.ceil(S.pl.length/PIENO)?" disabled":"")+">"+ico(k)+"</button>"};return '<div class="giorni" role="group" aria-label="'+t("Quanti giorni")+'">'+b(S.g-1,"meno","Un giorno in meno")+'<b aria-live="polite">'+t(S.g===1?"1 giorno":"{n} giorni",{n:S.g})+"</b>"+b(S.g+1,"piu","Un giorno in più")+"</div>"};
N.quando=function(){return '<label class="quando"><span>'+t("Dal")+'</span><input type="date" data-data value="'+S.d+'" min="'+N.oggi+'"></label>'};
N.passo=function(i,n){var p=S.voci[i]||0,v=esc(N.voce(i));return '<span class="passo">'+(p?'<button data-f="meno" data-v="'+i+'" aria-label="'+t("Meno")+" "+v+'">'+ico("meno")+"</button><b>"+t(["","poco","medio","molto"][p])+"</b>":"")+'<button data-f="piu" data-v="'+i+'" aria-label="'+t(p?"Più":"Aggiungi")+" "+v+'"'+(p>2||!n?" disabled":"")+">"+ico("piu")+"</button></span>"};
/* scrive solo se è cambiato, così l'elenco non salta */
N.metti=function(s,h,r){var e=typeof s==="string"?$(s,r):s;if(e&&e._h!==h){e._h=h;var y=T("[data-sc]",e).map(function(x){return [x.dataset.sc,x.scrollLeft]});e.innerHTML=h;y.forEach(function(k){var x=$('[data-sc="'+k[0]+'"]',e);if(x)x.scrollLeft=k[1]})}};

/* ---- i luoghi scelti uno per uno (Stefano 30/12/2026 14:26: «poter scegliere anche i luoghi dopo aver fatto una selezione o anche prima, affinché poi sia
   costruito il viaggio e la guida direttamente»): S.pl = i loro id, NP[id] = il posto nell'elenco. Entrano sempre nel viaggio; S.solo = nient'altro oltre a loro ---- */
var NP={},MAXPL=40,pvDi=function(id){return id.split("--")[0].split("-").pop().toUpperCase()};
N.entra=function(pv){return fatti(pv).then(function(l){if(OFF[pv]!=null)l.forEach(function(x,k){NP[x[0]]=OFF[pv]+k});N.FL[pv]=l;return l})};N.FL={};
/* gli id dei link e dei salvati si riconoscono solo coi fatti della loro provincia; un luogo che non c'è più si lascia */
N.trovali=function(l){var p={};l.forEach(function(id){if(NP[id]==null)p[pvDi(id)]=1});p=Object.keys(p).filter(function(k){return OFF[k]!=null});return Promise.all(p.map(N.entra)).then(function(){return l.filter(function(id){return NP[id]!=null}).map(function(id){return NP[id]})})};
N.risolvi=function(){return N.trovali(S.pl.slice()).then(function(){S.pl=S.pl.filter(function(id){return NP[id]!=null})})};
N.idDi=function(i){var l=I.luoghi[i],pv=I.comuni[l[1]][1],f=N.FL[pv];return f?f[i-OFF[pv]][0]:null};N.fatto=function(i){var pv=I.comuni[I.luoghi[i][1]][1],f=N.FL[pv];return f?f[i-OFF[pv]]:null};
N.posto=function(id){return NP[id]};
N.scelti_=function(){return S.pl.filter(function(id){return NP[id]!=null}).map(function(id){return NP[id]})};
N.apiedi=function(){if(S.area!=null||!S.pl.length)return S.liv==="comune";var c=S.pl[0].split("--")[0];return S.pl.every(function(id){return id.split("--")[0]===c})};
function tappa(i){var l=I.luoghi[i];return {t:"l",i:i,n:l[0],c:l[1],la:l[2],lo:l[3],m:l[4],s:l[5],m_:0,q:-1,fermo:1}}
/* i luoghi scelti in giornate: un giro solo che li tocca tutti, tagliato dove conviene; mai più di sette al giorno, mai più ore di quelle che ha,
   e mai due luoghi lontani nello stesso giorno se i giorni bastano (30/12/2026: Colosseo e Pompei insieme erano nove ore di auto col rientro) */
var VICINI=90;
function spartisci(L,max,oreg){var n=L.length;if(!n)return [];/* sette al giorno; di più solo se chi viaggia ha voluto meno giorni */var tetto=n<=max*7?7:Math.min(PIENO,Math.ceil(n/max)+2);var D=L.map(function(a){return L.map(function(b){return a===b?0:strada(a,b).m})}),o=[0],r=L.map(function(_,i){return i}).slice(1);
  while(r.length){var u=o[o.length-1],k=0;r.forEach(function(x,j){if(D[u][x]<D[u][r[k]])k=j});o.push(r.splice(k,1)[0])}
  for(var gi=0,mig=true;mig&&gi<30;gi++){mig=false;for(var a=0;a<n-1;a++)for(var b=a+1;b<n;b++){var p=o[a],q=o[b],pr=a?o[a-1]:o[n-1],su=b<n-1?o[b+1]:o[0];if(pr===q||su===p)continue;if(D[pr][q]+D[p][su]<D[pr][p]+D[q][su]-.5){o=o.slice(0,a).concat(o.slice(a,b+1).reverse(),o.slice(b+1));mig=true}}}
  var best=null;for(var st=0;st<n;st++){var w=o.slice(st).concat(o.slice(0,st)),F=[[0]],B=[[]];
    for(var g=1;g<=max;g++){F[g]=[];B[g]=[];for(var j=1;j<=n;j++){var t=0,f=1e12,bi=0;for(var i=j-1;i>=0&&j-i<=tetto;i--){t+=(L[w[i]].m||60)+(i<j-1?D[w[i]][w[i+1]]+Math.max(0,D[w[i]][w[i+1]]-VICINI)*20:0);var pre=F[g-1][i];if(pre==null)continue;var c=pre+t+Math.max(0,t-oreg)*20+Math.max(0,j-i-5)*60+15*(j-i-n/max)*(j-i-n/max);if(c<f){f=c;bi=i}}if(f<1e12){F[g][j]=f;B[g][j]=bi}}}
    for(g=1;g<=max;g++)if(F[g][n]!=null&&(!best||F[g][n]<best.f)){var x=[],e=n;for(var h=g;h>0;h--){x.unshift(w.slice(B[h][e],e).map(function(y){return L[y]}));e=B[h][e]}best={f:F[g][n],x:x}}}
  return best?best.x:[]}
var OREG=function(){return {calmo:400,giusto:480,pieno:560}[S.ri]||480};
/* ---- un viaggio solo, anche lontano (Stefano 30/12/2026 20:09: «perché parti dal presupposto che uno debba fare 5 viaggi diversi. Chiedi se i luoghi sono distanti o se ci sono traghetti»):
   fra un gruppo di tappe e il successivo si conta lo spostamento (stima: strada e ore), col traghetto dove si cambia isola ---- */
var ISOLE={"Capri":"Capri Anacapri","Ischia":"Ischia Barano_d'Ischia Casamicciola_Terme Forio Lacco_Ameno Serrara_Fontana","Procida":"Procida","Ponza":"Ponza","Ventotene":"Ventotene","Lipari":"Lipari","Salina":"Malfa Leni Santa_Marina_Salina","Ustica":"Ustica","Egadi":"Favignana","Pantelleria":"Pantelleria","Pelagie":"Lampedusa_e_Linosa","Tremiti":"Isole_Tremiti","Giglio":"Isola_del_Giglio","Capraia":"Capraia_Isola","Elba":"Portoferraio Campo_nell'Elba Capoliveri Marciana Marciana_Marina Porto_Azzurro Rio","Carloforte":"Carloforte","La Maddalena":"La_Maddalena","Monte Isola":"Monte_Isola"},IS={};
Object.keys(ISOLE).forEach(function(k){ISOLE[k].split(" ").forEach(function(c){IS[c.replace(/_/g," ")]=k})});
N.isola=function(c){var x=I.comuni[c];return IS[x[0]]||(/^(Sicilia|Sardegna)$/.test(I.regioni[x[4]][0])?I.regioni[x[4]][0]:"")};
var grande=function(c){var r=I.regioni[I.comuni[c][4]][0];return r==="Sicilia"||r==="Sardegna"?r:""};
/* le rotte per la Sardegna: Olbia da Genova, Livorno e Civitavecchia, Cagliari da Civitavecchia, Napoli e Palermo (le stesse in viaggio/intero.js) */
var PT=function(la,lo){return {la:la,lo:lo}},ROTTE=[[PT(40.92,9.51),PT(44.41,8.91),0],[PT(40.92,9.51),PT(43.55,10.30),0],[PT(40.92,9.51),PT(42.09,11.79),0],[PT(39.21,9.11),PT(42.09,11.79),0],[PT(39.21,9.11),PT(40.84,14.27),0],[PT(39.21,9.11),PT(38.13,13.37),1]];
/* {m minuti in tutto, k km di strada, a minuti di auto, nave} */
function trasf(a,b){var lun=function(p,q){var k=km(p.la,p.lo,q.la,q.lo)*1.32;return [k,k/(k<30?42:k<120?65:88)*60]},A=N.isola(a.c),Z=N.isola(b.c),ga=grande(a.c),gb=grande(b.c),r,x;
  if(A===Z){r=lun(a,b);return {m:r[1],k:r[0],a:r[1],nave:0}}
  if(ga!==gb&&(ga==="Sardegna"||gb==="Sardegna")){/* per la Sardegna la nave prende una notte o quasi una giornata; la strada è quella fino ai porti */var sa=ga==="Sardegna"?a:b,co=ga==="Sardegna"?b:a,mig=null;ROTTE.forEach(function(z){if(z[2]!==((ga==="Sicilia"||gb==="Sicilia")?1:0))return;var u=lun(sa,z[0]),v=lun(z[1],co);if(!mig||u[1]+v[1]<mig[0])mig=[u[1]+v[1],u,v]});r=mig[1];x=mig[2];return {m:r[1]+x[1]+600,k:r[0]+x[0],a:r[1]+x[1],nave:1}}
  if(ga!==gb){/* lo Stretto */var V1={la:38.22,lo:15.64},M1={la:38.19,lo:15.56};r=lun(a,ga?M1:V1);x=lun(ga?V1:M1,b);return {m:r[1]+x[1]+60+(IS[I.comuni[a.c][0]]||IS[I.comuni[b.c][0]]?120:0),k:r[0]+x[0],a:r[1]+x[1],nave:1}}
  r=lun(a,b);return {m:r[1]+120,k:r[0],a:r[1],nave:1}}
/* le giornate coi loro spostamenti: [{l:[tappe], tr}] e, dove il viaggio non lascia il tempo di visitare, un giorno solo per spostarsi {v:1, tr} */
function piano(L,g){var D=spartisci(L,g,OREG()),n=D.length;if(n<2)return D.map(function(l){return {l:l,tr:null}});var fra=function(x,y){var b=null;x.forEach(function(p){y.forEach(function(q){var t=trasf(p,q);if(!b||t.m<b.m)b=t})});return b},T=D.map(function(x){return D.map(function(y){return x===y?null:fra(x,y)})}),ord=null,om=1e12;
  /* le giornate nell'ordine che fa viaggiare meno, da un capo all'altro: non si torna al punto di partenza */
  (function pe(a,r,m){if(m>=om)return;if(!r.length){om=m;ord=a;return}r.forEach(function(x,k){pe(a.concat(x),r.slice(0,k).concat(r.slice(k+1)),m+(a.length?T[a[a.length-1]][x].m:0))})})([],D.map(function(_,i){return i}),0);
  var o=[];ord.forEach(function(j,i){var tr=i?T[ord[i-1]][j]:null;if(tr&&tr.m<75&&!tr.nave)tr=null;
    if(tr&&(tr.m>330||tr.m+D[j].reduce(function(s,y,k){return s+(y.m||60)+(k?strada(D[j][k-1],y).m:0)},0)>600)){/* oltre cinque ore e mezza si arriverebbe tardi, d'inverno col buio: quel giorno ci si sposta e basta */for(var z=Math.max(1,Math.round(tr.a/540));z>0;z--)o.push({v:1,tr:tr});tr=null}o.push({l:D[j],tr:tr})});
  return o}
/* quanti giorni servono perché ogni luogo scelto ci stia, spostamenti compresi */
var minimo=function(L){for(var g=1;g<7;g++){var x=spartisci(L,g,OREG());if(x.length&&x.every(function(l){return l.length<7&&l.every(function(y,i){return !i||strada(l[i-1],y).m<=VICINI})&&l.reduce(function(s,y,i){return s+(y.m||60)+(i?strada(l[i-1],y).m:0)},0)<=OREG()+30}))return g}return 7};
N.conto=function(){var L=N.scelti_().map(tappa);if(!L.length)return {giorni:1,visite:1,via:0,k:0,a:0,nave:[],lungo:false};var ch=S.pl.join()+S.ri+N.ci;if(N.conto.k===ch)return N.conto.v;var p=N.apiedi()?[{l:L}]:piano(L,minimo(L)),quanti=N.apiedi()?minimo(L):p.length,c={giorni:quanti,via:0,k:0,a:0,nave:[],lungo:false},u=null;
  if(!N.apiedi())p=giornate(L,Math.min(7,quanti));p.forEach(function(x){if(x.v)c.via++;if(x.tr&&x.tr!==u){u=x.tr;c.k+=x.tr.k;c.a+=x.tr.a}});c.visite=c.giorni-c.via;c.lungo=c.a>=180;
  /* le isole da raggiungere: tutte tranne quella (o la terraferma) dove stanno più luoghi */var g={};L.forEach(function(x,i){var z=N.isola(x.c);(g[z]=g[z]||[]).push(S.pl[i])});var k=Object.keys(g).sort(function(p,q){return g[q].length-g[p].length||(p===""?-1:q===""?1:0)});k.slice(1).forEach(function(z){if(z!=="")c.nave=c.nave.concat(g[z])});if(k.length>1&&!c.nave.length)c.nave=g[k[0]];
  N.conto.k=ch;return N.conto.v=c};
N.servono=function(){return Math.min(7,N.conto().giorni)};
/* il piano per i giorni che ci sono: se sono meno di quelli che servono, prima cadono i giorni di solo spostamento */
function giornate(L,G){G=G||S.g;var m=Math.min(G,L.length);if(N.apiedi())return spartisci(L,m,OREG()).map(function(l){return {l:l}});for(var g=Math.min(m,Math.max(minimo(L),1));g>0;g--){var p=piano(L,g);if(p.length&&p.length<=G){/* giorni in più: le visite si allargano */for(var q=g+1;q<=m;q++){var r=piano(L,q);if(r.length&&r.length<=G)p=r;else break}return p}}
  return piano(L,m).filter(function(x){return !x.v})}
/* ---- il giro: gruppi di posti vicini, equilibrati fra i temi ----
   30/12/2026 (Stefano 11:50: «accertati che i viaggi automatici siano adeguati alla effettiva selezione di ogni singolo comune, regione, zona»):
   regione e zona cambiano paese ogni giorno e cominciano dai più ricchi (la Lombardia in due giorni era tutta Sabbioneta); i dintorni partono dal comune scelto
   (Torriglia non c'era); un comune con pochi luoghi li divide fra i giorni e, se sono sparsi, li prende tutti lo stesso. Prova: prova_aree.py */
/* la strada dell'ordine più corto, approssimato: sempre la tappa più vicina */
function ord0(l){var r=[],q=l.slice();while(q.length){var u=r[r.length-1],k=0,m=1e9;if(u)q.forEach(function(x,i){var d=km(u.la,u.lo,x.la,x.lo);if(d<m){m=d;k=i}});r.push(q.splice(k,1)[0])}return strade1(r)}
/* con più di sette tappe le prove sarebbero troppe: da ogni partenza la più vicina, poi si sciolgono gli incroci */
function giro1(l){var K=function(r){var m=0;for(var i=1;i<r.length;i++)m+=km(r[i-1].la,r[i-1].lo,r[i].la,r[i].lo);return m},best=null,bm=1e9;l.forEach(function(x){var r=[x],q=l.filter(function(y){return y!==x});while(q.length){var u=r[r.length-1],k=0,m=1e9;q.forEach(function(y,i){var d=km(u.la,u.lo,y.la,y.lo);if(d<m){m=d;k=i}});r.push(q.splice(k,1)[0])}
  var t=K(r);for(var giro=0,su=true;su&&giro<20;giro++){su=false;for(var a=0;a<r.length-1;a++)for(var b=a+1;b<r.length;b++){var p=r.slice(0,a).concat(r.slice(a,b+1).reverse(),r.slice(b+1)),m2=K(p);if(m2<t-1e-9){r=p;t=m2;su=true}}}if(t<bm){bm=t;best=r}});return best}
function strade1(l){var m=0;l.forEach(function(x,i){if(l.length>1)m+=strada(x,l[(i+1)%l.length]).m});return m}/* minuti di strada di un giro ad anello */
function componi(){var C=I.comuni,FE=N.scelti_().map(tappa);/* oltre dodici al giorno qualcuno sparirebbe */S.g=Math.max(S.g,Math.ceil(FE.length/PIENO));var f=(function(){var d=N.dentro(S.liv,S.area);if(!FE.length)return d;var mio={};FE.forEach(function(x){mio[x.c]=1});if(S.area!=null)return function(c){return d(c)||!!mio[c]};
    /* senza una zona scelta il viaggio sta attorno ai luoghi scelti */if(N.apiedi())return function(c){return !!mio[c]};var m={};return function(c){if(m[c]==null)m[c]=!!C[c]&&FE.some(function(x){return km(x.la,x.lo,C[c][2],C[c][3])<=20});return m[c]}})(),k=N.chiavi(),lu=k.filter(function(i){return !/gusto|eventi/.test(N.macro(i))||I.voci[i][1]==="sapori"||I.voci[i][1]==="mercati"}),tav=k.filter(function(i){return /stelle|trattorie|pizzerie/.test(I.voci[i][1])}),eve=k.filter(function(i){return N.macro(i)==="eventi"}),pi=N.apiedi(),R=pi?3:S.liv==="regione"?30:22;
  var soloGusto=lu.length&&lu.every(function(i){return N.macro(i)==="gusto"}),ri={calmo:-1,giusto:0,pieno:1}[S.ri]||0,largo=S.area!=null&&(S.liv==="regione"||S.liv==="zona"),uso={},ce=S.liv==="citta"&&S.area!=null?C[S.area]:null,per=ri+(lu.length?(pi?5:4):(tav.length||eve.length?(pi?3:2):(pi?5:4))),cand=[],PI=FE.length?giornate(FE):[],dF=PI.map(function(x){return x.l||[]}),eF={};FE.forEach(function(x){eF[x.i]=1});
  if(!(S.solo&&FE.length))I.luoghi.forEach(function(l,i){if(!f(l[1])||eF[i])return;var m=0,q=-1,b=0;l[6].forEach(function(v){var fo=v>=0;v=fo?v:-v-1;var p=(S.voci[v]||0)*(fo?1:.45);if(lu.indexOf(v)>=0&&p>0){m+=p;if(p>b){b=p;q=v}}});/* chi non ha il tema serve solo a riempire la giornata quando i posti a tema finiscono */var rip=lu.length&&!m?(soloGusto?20:130):0;cand.push({t:"l",i:i,n:l[0],c:l[1],la:l[2],lo:l[3],m:l[4],s:l[5]-rip+18*Math.min(m,4)+(largo?(lu.length?5:12)*Math.log(1+C[l[1]][6]):0)+(ce?(l[1]===S.area?45:0)-km(ce[2],ce[3],l[2],l[3])*1.2:0),m:m,q:q})});
  cand.sort(function(a,b){return b.s-a.s});var usati={},G=[],pr=null,per0=per,R0=R,QT={};
  for(var g=0;g<S.g;g++){var gi=N.piu(S.d,g),lib=cand.filter(function(x){return !usati[x.i]&&!usati["n"+x.n]}).slice(0,1500),fi0=dF[g],best=null,sparso=false,n=lib.length,k2=S.g-g,seme;
    if(PI[g]&&PI[g].v){G.push({d:gi,scelti:[],r:[],ris:[],v:1,tr:PI[g].tr});continue}if(!fi0&&S.solo&&FE.length)break;if(pi&&!eve.length&&!fi0){/* pochi luoghi: si dividono fra i giorni, mai un giorno con uno solo se si può evitare */if(!k.length){if(g&&n<2)break;if(n<2*k2)k2=Math.max(1,Math.floor(n/2));per=Math.min(per0,Math.max(2,Math.ceil(n/k2)))}sparso=n<=per0*k2;R=sparso?20:R0}
    /* da un comune già visto si passa a un altro, se ce n'è di altrettanto belli */
    if(largo&&g)lib.forEach(function(x){x.v=x.s-(uso[x.c]||0)*(S.liv==="regione"?45:30)});else lib.forEach(function(x){x.v=x.s});
    /* più temi: chi finora ha avuto meno tappe del suo peso passa avanti */if(g&&lu.length>1){var qm=Math.min.apply(0,lu.map(function(q){return (QT[q]||0)/S.voci[q]}));lib.forEach(function(x){if(x.q>=0)x.v-=((QT[x.q]||0)/S.voci[x.q]-qm)*30});if(!largo)lib.sort(function(a,b){return b.v-a.v})}
    if(largo&&g)lib.sort(function(a,b){return b.v-a.v});
    seme=ce&&!g?lib.filter(function(x){return x.c===S.area&&(!lu.length||x.m>0)}):[];if(!seme.length)seme=lib;var ev=EV.filter(function(e){return eve.indexOf(e.v)>=0&&f(e.c)&&vivo(e,gi,gi)});
    if(fi0){/* il giorno nasce dai luoghi scelti; gli altri si aggiungono solo se sono lì accanto e c'è posto */per=Math.min(per0,7);var v0=[];lib.forEach(function(x){var d=1e9;fi0.forEach(function(y){d=Math.min(d,km(x.la,x.lo,y.la,y.lo))});if(d<=(pi?1.5:12))v0.push([x.v-d*(pi?14:4),x])});v0.sort(function(a,b){return b[0]-a[0]});best={t:0,v:v0,s:fi0[0]}}
    else seme.slice(0,70).forEach(function(s){var v=[],p=pr?km(pr.la,pr.lo,s.la,s.lo)*(S.liv==="regione"?.5:.3):0;for(var j=0;j<lib.length;j++){var d=km(s.la,s.lo,lib[j].la,lib[j].lo);if(d<=R)v.push([lib[j].v-d*(sparso?3:pi?12:1.6),lib[j]])}v.sort(function(a,b){return b[0]-a[0]});var t=0;v.slice(0,per).forEach(function(x){t+=x[0]+40});
      if(eve.length)t+=30*Math.min(3,ev.filter(function(e){return km(s.la,s.lo,e.la,e.lo)<=R}).length);if(!best||t-p*2>best.t)best={t:t-p*2,v:v,s:s}});
    if(!best)break;var tp=(fi0||[]).slice(),nq={},peso=function(l){return l.reduce(function(s,y){return s+(y.m||60)},0)+(l.length>1?ord0(l):0)};tp.forEach(function(x){usati[x.i]=usati["n"+x.n]=1});while(tp.length<per){var m=null,mv=-1e9;best.v.slice(0,80).forEach(function(x){if(tp.some(function(z){return z===x[1]||z.n===x[1].n}))return;var y=x[0]-26*(nq[x[1].q]||0)/(S.voci[x[1].q]||1);if(tp.some(function(z){return z.n===x[1].n||km(z.la,z.lo,x[1].la,x[1].lo)<.03}))y-=60;if(y>mv){mv=y;m=x[1]}});if(!m)break;if(fi0&&peso(tp.concat(m))>OREG()){best.v=best.v.filter(function(x){return x[1]!==m});continue}tp.push(m);nq[m.q]=(nq[m.q]||0)+1;QT[m.q]=(QT[m.q]||0)+1;usati[m.i]=usati["n"+m.n]=1}
    var qc={};tp.forEach(function(x){qc[x.c]=1});Object.keys(qc).forEach(function(x){uso[x]=(uso[x]||0)+1});var cx={la:0,lo:0};tp.forEach(function(x){cx.la+=x.la/tp.length;cx.lo+=x.lo/tp.length});pr=cx;
    var sera=null;eve.forEach(function(v){var l=ev.filter(function(e){return e.v===v&&!usati["e"+e.n]&&km(cx.la,cx.lo,e.la,e.lo)<=R}).sort(function(a,b){return (b.certo-a.certo)*50+km(cx.la,cx.lo,a.la,a.lo)-km(cx.la,cx.lo,b.la,b.lo)}),n=v===vk.spettacoli?1:Math.min(2,S.voci[v]);l.slice(0,n).forEach(function(e){usati["e"+e.n]=1;var o={t:"e",n:e.n,c:e.c,la:e.la,lo:e.lo,m:v===vk.spettacoli?120:75,q:v,luogo:e.luogo,dal:e.dal,pv:e.pv};if(v===vk.spettacoli)sera=o;else tp.push(o)})});
    /* in auto mai più di due ore e mezza di strada al giorno: si lascia la tappa che costa di più */
    while(!pi&&ord0(tp)>150&&tp.length>3){var gu=null,gm=1e9;tp.forEach(function(x){if(x.t==="e"||x.fermo||ce&&!g&&x.c===S.area)return;var m=ord0(tp.filter(function(y){return y!==x}));if(m<gm){gm=m;gu=x}});if(!gu)break;tp=tp.filter(function(y){return y!==gu});delete usati[gu.i];delete usati["n"+gu.n]}
    /* ordine più corto: tutte le prove, sono poche tappe */
    var ord=null,om=1e9;if(tp.length>7)ord=giro1(tp);else (function pe(a,r,t){if(t>=om)return;if(!r.length){om=t;ord=a;return}r.forEach(function(x,j){pe(a.concat(x),r.slice(0,j).concat(r.slice(j+1)),t+(a.length?km(a[a.length-1].la,a[a.length-1].lo,x.la,x.lo):0))})})([],tp.slice(0,7),0);
    var ok=tav.length?tav:[vk.trattorie],loc=function(x){var b=null,bv=-1e9;TAV.forEach(function(r,j){if(usati["r"+j]||ok.indexOf(r[5])<0)return;var d=km(x.la,x.lo,r[2],r[3]);if(d>(pi?3:tav.length?25:15))return;var v=r[4]*.35-d*(pi?12:2.2)+10*(S.voci[r[5]]||0);if(v>bv){bv=v;b=j}});if(b==null)return null;usati["r"+b]=1;var r=TAV[b];return {t:"r",n:r[0],c:r[1],la:r[2],lo:r[3],m:80,q:r[5]}};
    var ora=570,righe=[],pranzo=false,ult=null;function su(x){if(ult){x.st=strada(ult,x);ora+=x.st.m}ora=Math.ceil(ora/5)*5;x.ora=ora;ora+=x.m||60;righe.push(x);ult=x}
    ord.forEach(function(x,j){if(!pranzo&&(ora>=735||j>=Math.ceil(ord.length/2))){pranzo=true;var p=loc(ult||x);if(p){ora=Math.max(ora,735);su(p)}}su(x)});ora=Math.max(ora+15,1170);if(sera){sera.sera=1;var c=loc(sera);if(c){ora=1140;su(c)}ora=Math.max(ora,1245);su(sera)}else{var c2=loc(ult||cx);if(c2)su(c2)}
    G.push({d:gi,scelti:fi0||[],tr:PI[g]&&PI[g].tr||null,r:righe,ris:best.v.filter(function(x){return !usati[x[1].i]}).slice(0,8).map(function(x){return x[1]})})}
  return G}
N.componi=componi;var vk=Object.create(null);
/* i fatti di una provincia: se l'impronta non è quella dell'indice, uno dei due file è vecchio e si ricarica tutto dalla rete */
function fatti(pv){return FATTI[pv]||(FATTI[pv]=fetch("fatti/"+pv+".json").then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(x){if(x.v===I.v)return x.l;return Promise.all([fetch("fatti/"+pv+".json",{cache:"reload"}).then(function(r){return r.json()}),fetch("indice.json",{cache:"reload"}).then(function(r){return r.json()})]).then(function(a){if(a[0].v===I.v)return a[0].l;throw "vecchio"})}).catch(function(e){delete FATTI[pv];throw e}))}
/* i giri pronti di tavola ed eventi si contano sul momento, con i giorni scelti */
function vivi(){var ch=S.d+S.g;if(!N.pronto||vivi.ch===ch)return;vivi.ch=ch;I.giri=I.giri.filter(function(g){return g[4]>0});var s=S.voci,fi=N.piu(S.d,S.g-1);["trattorie","stelle","pizzerie","mostre","spettacoli","visite"].forEach(function(k){var i=vk[k];S.voci={};S.voci[i]=2;[["zona",2],["regione",1],["comune",1]].forEach(function(l){N.aree(l[0]).slice(0,l[1]).forEach(function(a){var f=N.dentro(l[0],a[0]),x=I.voci[i][0]==="gusto"?TAV.filter(function(r){return r[5]===i&&f(r[1])}).sort(function(p,q){return q[4]-p[4]}).slice(0,2).map(function(r){return [r[0],t("a {c}.",{c:(I.comuni[r[1]]||[r[1]])[0]})]}):EV.filter(function(e){return e.v===i&&f(e.c)&&vivo(e,S.d,fi)}).sort(function(p,q){return q.certo-p.certo}).slice(0,2).map(function(e){return [e.n,(e.luogo?e.luogo+", ":"")+(I.comuni[e.c]||[e.c])[0]+"."]});I.giri.push([i,l[0],a[0],a[1],0,x,0,-1])})})});S.voci=s}
/* apre la schermata del viaggio di sempre, con le tappe già scelte: lì si rielabora */
N.collega=function(z){return N.risolvi().then(function(){return collega(z)})};
function collega(z){var G=componi(),C=I.comuni,p={};if(!G.length||!G[0].r.length)return Promise.resolve("");G.forEach(function(g){g.r.concat(g.ris).forEach(function(x){if(x.t==="l")p[C[x.c][1]]=1})});p=Object.keys(p);
  return Promise.all(p.map(fatti)).then(function(a){var F={};p.forEach(function(k,i){F[k]=a[i]});var id=function(x){return x.t==="l"?F[C[x.c][1]][x.i-OFF[C[x.c][1]]][0]:x.t==="e"?"e:"+x.pv+":"+x.dal+":"+x.n:"r:"+x.n+"@"+(C[x.c]?C[x.c][0]:x.c)},gusto=N.chiavi().some(function(i){return /stelle|trattorie|pizzerie/.test(I.voci[i][1])}),tv=[],b=[];
    G.forEach(function(g,i){var l=g.r.filter(function(x){return x.t==="l"}),m=null,mv=1e9;l.forEach(function(x){var s=0;l.forEach(function(y){s+=km(x.la,x.lo,y.la,y.lo)});s-=Math.min(C[x.c][6],30)*.4;if(s<mv){mv=s;m=x}});b.push(m?id(m).split("--")[0]:b[b.length-1]);if(gusto)g.r.forEach(function(x){if(x.t==="r")tv.push((x.ora<1000?"p":"c")+i+id(x))})});
    /* nel giorno di spostamento si dorme già all'arrivo */for(var q=G.length-2;q>=0;q--)if(G[q].v)b[q]=b[q+1];
    var h=new URLSearchParams({c:b[0],d:S.d,g:G.length,m:N.apiedi()?"p":"a",r:S.ri||"giusto",k:"",n:N.titolo(),z:z||""});if(G.length<S.g)h.set("rg",S.g);if(S.gd&&S.gd.length)h.set("gd",S.gd.join("."));if(N.chiavi().length)h.set("tm",N.chiavi().map(function(i){return I.voci[i][1]}).join("."));if(!N.apiedi())h.set("b",b.join("."));h.set("t",G.map(function(g){return g.r.filter(function(x){return x.t!=="r"}).map(id).join("~")}).join("|"));h.set("s",G.map(function(g){return g.ris.map(id).join("~")}).join("|"));if(tv.length)h.set("v",tv.join("|"));if(S.pl.length){h.set("x",S.pl.join("~"));if(S.solo)h.set("so",1);/* le quattro scelte (Stefano 30/12/2026 18:27): p pranzo, c cena, v visite guidate, s la sera; ar = si arriva sul riepilogo */h.set("vu",S.vu||"-");h.set("ar",1)}/* gli spostamenti, giorno per giorno: minuti, km, n = traghetto, v = giorno di solo spostamento */if(G.some(function(g){return g.tr}))h.set("tr",G.map(function(g){return g.tr?(g.v?"v":"")+(g.tr.nave?"n":"")+Math.round(g.tr.m/5)*5+"-"+Math.round(g.tr.k)+"-"+Math.round(g.tr.a):""}).join("."));return "../#"+h})};
/* i giri possibili proprio nel posto scelto: un tema entra se lì ha abbastanza posti; prima i temi che lo distinguono dal resto d'Italia */
N.primi=function(liv,area,i){var f=N.dentro(liv,area),m=I.voci[i],fi=N.piu(S.d,S.g-1);if(/stelle|trattorie|pizzerie/.test(m[1]))return TAV.filter(function(r){return r[5]===i&&f(r[1])}).sort(function(p,q){return q[4]-p[4]}).slice(0,2).map(function(r){return [r[0],t("a {c}.",{c:(I.comuni[r[1]]||[r[1]])[0]})]});
  if(m[0]==="eventi")return EV.filter(function(e){return e.v===i&&f(e.c)&&vivo(e,S.d,fi)}).sort(function(p,q){return q.certo-p.certo}).slice(0,2).map(function(e){return [e.n,(e.luogo?e.luogo+", ":"")+(I.comuni[e.c]||[e.c])[0]+"."]});
  return I.luoghi.filter(function(l){return f(l[1])&&(l[6].indexOf(i)>=0||l[6].indexOf(-i-1)>=0)}).sort(function(p,q){return q[5]+(q[6].indexOf(i)>=0?15:0)-p[5]-(p[6].indexOf(i)>=0?15:0)}).slice(0,2).map(function(l){return [l[0],t("a {c}.",{c:I.comuni[l[1]][0]})]})};
N.GQ=[];N.giriQui=function(liv,area){var ch=[liv,area,S.d,S.g,EV.length].join("|");if(N.giriQui[ch])return N.giriQui[ch];var l=S.liv,a=S.area;S.liv=liv;S.area=area;var q=N.conta();S.area=null;var tot=N.conta();S.liv=l;S.area=a;
  var r=I.voci.map(function(v,i){return [i,q[i],q[i]/Math.max(tot[i],20)*Math.sqrt(q[i])]}).filter(function(x){return x[1]>=(liv==="comune"?5:6)}).sort(function(x,y){return y[2]-x[2]}).slice(0,16).map(function(x){var ce=/gusto|eventi/.test(I.voci[x[0]][0])&&I.voci[x[0]][1]!=="sapori";N.GQ.push([x[0],liv,area,x[1],0,N.primi(liv,area,x[0]),ce?0:Math.max(1,Math.min({comune:3,citta:4,zona:5,regione:7}[liv],Math.round(x[1]/4))),-1]);return [N.GQ[N.GQ.length-1],"q"+(N.GQ.length-1)]});return N.giriQui[ch]=r};
/* dal posto scelto in su: dintorni, zona, regione */
N.sopra=function(liv,area){var c=liv==="comune"||liv==="citta"?area:null,r=[];if(area==null)return r;if(liv==="comune")r.push(["citta",c]);if(c!=null){I.comuni[c][5].slice(0,1).forEach(function(z){r.push(["zona",z])});r.push(["regione",I.comuni[c][4]])}if(liv==="zona"){var m={};I.comuni.forEach(function(x){if(x[5].indexOf(area)>=0)m[x[4]]=(m[x[4]]||0)+x[6]});r.push(["regione",+Object.keys(m).sort(function(a,b){return m[b]-m[a]})[0]])}return r};
/* le scelte nell'indirizzo, coi nomi e non coi numeri d'ordine: un link salvato resta giusto anche quando i dati cambiano */
var sl=function(s){return pia(s).replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"")};
N.slug=function(liv,a){return a==null?"":liv==="regione"?sl(I.regioni[a][0]):liv==="zona"?sl(I.zone[a]):I.comuni[a][7]||sl(I.comuni[a][0])+"-"+I.comuni[a][1].toLowerCase()};
N.trova=function(liv,s){if(!s)return null;var l=liv==="regione"?I.regioni:liv==="zona"?I.zone:I.comuni;for(var i=0;i<l.length;i++)if(N.slug(liv,i)===s)return i;return null};
N.stato=function(){return [S.liv,N.slug(S.liv,S.area),S.g,S.d,N.chiavi().map(function(i){return I.voci[i][1]+"-"+S.voci[i]}).join("_"),S.ri,S.gd.join("_")].join(".")+(S.pl.length?"."+S.pl.join("_")+"."+(S.solo?"solo":"")+"."+S.vu:"")};
N.leggi=function(h){var x=decodeURIComponent(h||"").split(".");if(!LIV.some(function(l){return l[0]===x[0]}))return;S.liv=x[0];S.area=N.trova(x[0],x[1]);if(/^[1-7]$/.test(x[2]))S.g=+x[2];if(/^\d{4}-\d\d-\d\d$/.test(x[3])&&x[3]>=N.oggi)S.d=x[3];
  S.voci={};(x[4]||"").split("_").forEach(function(q){q=q.split("-");if(vk[q[0]]!=null&&/^[1-3]$/.test(q[1]))S.voci[vk[q[0]]]=+q[1]});if(/^(calmo|giusto|pieno)$/.test(x[5]))S.ri=x[5];S.gd=(x[6]||"").split("_").filter(function(g){return /^[a-z0-9]+$/.test(g)});S.pl=(x[7]||"").split("_").filter(function(g,i,l){return /^[a-z0-9-]+--[a-z0-9-]+$/.test(g)&&l.indexOf(g)===i}).slice(0,MAXPL);S.solo=x[8]==="solo"&&S.pl.length>0;S.vu=/^[pcvs]*$/.test(x[9]==null?"-":x[9])?x[9]:"pc";N.nuovi=S.pl.length>0&&!x[3];if(S.pl.length&&N.ci)N.arrivo()};
/* i salvati possono stare in mezza Italia: un viaggio tiene insieme i luoghi che si toccano a passi di 90 km (gli Etruschi da Cerveteri a Volterra sono uno solo); se i gruppi sono troppo lontani si parte dal più numeroso */
function raggruppa(){var L=N.scelti_().map(function(i,k){var l=I.luoghi[i];return {id:S.pl[k],la:l[2],lo:l[3],c:l[1],g:k}}),lon=0;L.forEach(function(a){L.forEach(function(b){var d=km(a.la,a.lo,b.la,b.lo);lon=Math.max(lon,d);if(d<=90&&a.g!==b.g){var v=b.g,n=a.g;L.forEach(function(x){if(x.g===v)x.g=n})}})});
  var g={},nomi={};L.forEach(function(x){(g[x.g]=g[x.g]||[]).push(x)});N.gruppi=Object.keys(g).map(function(k){var n={},m;g[k].forEach(function(x){var r=I.comuni[x.c][4];n[r]=(n[r]||0)+1});m=Object.keys(n).sort(function(p,q){return n[q]-n[p]})[0];var et=t(I.regioni[m][0]);if(nomi[et])et=I.comuni[g[k][0].c][0];nomi[et]=1;return [k,g[k].map(function(x){return x.id}),et]}).sort(function(p,q){return q[1].length-p[1].length});
  return N.gruppi}
/* le due domande: restano visibili anche dopo la risposta, così si può cambiare idea. N.fuori = i luoghi messi da parte rispondendo no */
N.fuori={zona:[],nave:[]};var riconta=function(){S.g=N.servono()};
az.zona=function(v){S.pl=S.pl.concat(N.fuori.zona);N.fuori.zona=[];if(v==="una"){raggruppa();az.reg(N.gruppi[0][0])}riconta()};
az.reg=function(k){var tutti=S.pl.concat(N.fuori.zona);N.gruppi.forEach(function(x){if(x[0]===k){S.pl=x[1].slice();N.fuori.zona=tutti.filter(function(id){return S.pl.indexOf(id)<0})}});riconta()};
az.nave=function(v){S.pl=S.pl.concat(N.fuori.nave);N.fuori.nave=[];if(v==="no"){var n=N.conto().nave;N.fuori.nave=n;S.pl=S.pl.filter(function(id){return n.indexOf(id)<0})}riconta()};
/* chi arriva dai Salvati della guida non ha ancora una data: i giorni si contano sui luoghi e si apre subito «Il tuo viaggio» */
N.arrivo=function(){N.risolvi().then(function(){var n=N.nuovi&&S.pl.length;N.nuovi=false;if(!n&&!N.dritto&&!S.pl.length){document.documentElement.classList.remove("dritto");if(N.resto)N.resto()}if(n){N.dritto=1;document.documentElement.classList.add("dritto");S.solo=true;S.vu="";S.g=N.servono()}N.agg();if(n&&az.apri){az.apri("carr");N.agg()}})/* senza i fatti di una provincia non c'è foglio: ci pensa il custode, con «Riprova» */};
/* il viaggio rifatto con altri luoghi, chiesto dalla schermata del viaggio (Stefano 30/12/2026 21:29: «togliere dei luoghi … e conseguentemente ridurre e rimodulare velocemente il viaggio») */
function metti(o){S.liv="zona";S.area=null;S.base=null;S.voci={};S.pl=o.pl.slice();S.solo=true;S.d=o.d||S.d;S.ri=o.r||"giusto";S.gd=o.gd||[];S.vu=o.vu||"";N.gm=0}
N.senza=function(o,l){return N.trovali(o.pl).then(function(){metti(o);var c=function(pl){S.pl=pl;var x=N.conto();return {g:x.giorni,a:x.a,nave:x.nave.length>0}},r={tutti:c(o.pl)};l.forEach(function(id){r[id]=c(o.pl.filter(function(y){return y!==id}))});return r})};
N.rifai=function(o){metti(o);return N.risolvi().then(function(){S.g=N.servono();return N.collega(N.stato())})};
/* ---- avvio ---- */
N.avvia=function(ok){var J=function(f){return fetch(f).then(function(r){if(!r.ok)throw f;return r.json()})};
  /* 29/12/2026 (Stefano: «il caricamento mi sembra lento»): la schermata si apre con l'indice (110 KB); i luoghi (470 KB) arrivano subito dopo.
     Con un posto o dei temi già scelti (da un link) si aspettano, perché i conti dipendono da loro */
  var LU=J("luoghi.json"),due=function(){return Promise.all([J("indice.json"),LU]).then(function(a){return a[0].v===a[1].v?a:Promise.all(["indice.json","luoghi.json"].map(function(f){return fetch(f,{cache:"reload"}).then(function(r){return r.json()})})).then(function(b){if(b[0].v!==b[1].v)throw "dati di due pubblicazioni";return b})})};LU.catch(function(){});
  var arrivano=function(l){I.luoghi=l;l.forEach(function(x,k){var p=I.comuni[x[1]][1];if(OFF[p]==null)OFF[p]=k});MEMO={};N.aree.comune=N.aree.zona=N.aree.regione=null;N.ci=true};
  J("indice.json").then(function(i){I=N.I=i;I.luoghi=[];/* i conti di tutta Italia, senza i luoghi: ogni comune sa quanti ne ha */I.aree0=function(liv){var r={};I.comuni.forEach(function(C,c){if(C[6])(liv==="regione"?[C[4]]:liv==="zona"?C[5]:[c]).forEach(function(a){r[a]=(r[a]||0)+C[6]})});return Object.keys(r).map(function(a){return [+a,r[a]]}).sort(function(a,b){return b[1]-a[1]})};i.voci.forEach(function(v,k){vk[v[1]]=k});N.vk=vk;
    var s=document.createElementNS("http://www.w3.org/2000/svg","svg");s.setAttribute("width",0);s.setAttribute("height",0);s.style.position="absolute";s.innerHTML='<g id="italia">'+i.regioni.map(function(r){return '<path d="'+r[1]+'"/>'}).join("")+"</g>";document.body.appendChild(s);
    var h=decodeURIComponent(location.hash.slice(1)).split("."),scelto=h.length>1&&(h[1]||h[4]||h[7]);if(!scelto)ok();
    return due().then(function(a){if(a[0].v!==I.v){I=N.I=a[0]}arrivano(a[1].l);if(S.pl.length||/--/.test(location.hash))setTimeout(N.arrivo,0);if(scelto)ok();else N.agg();N.attesi.splice(0).forEach(function(x){fai(x[0],x[1],x[2])})}).then(function(){
    /* 1/1/2027 (Stefano 14:44 «è lentissimo, si è bloccato»): chi arriva dai cuori non aspetta giri, ristoranti ed eventi (650 KB) che non usa:
       arrivano solo se accende «Altri luoghi vicini» */
    /* gli altri giri pronti (28/12/2026): se il file è di un'altra pubblicazione o non arriva restano i primi, senza errori */
    var resto=function(){N.resto=null;
    J("giri.json").catch(function(){return {}}).then(function(x){if(x.v===I.v)x.g.forEach(function(g){g[5]=g[5].map(function(li){var l=I.luoghi[li];return [l[0],t("a {c}.",{c:I.comuni[l[1]][0]})]});I.giri.push(g)});return J("tavola.json")}).then(function(l){TAV=l;N.agg();return J("eventi.json")}).then(function(l){EV=l.map(function(e){return {n:e[0],c:e[1],la:e[2],lo:e[3],dal:e[4],al:e[5],v:e[6],luogo:e[7],certo:e[8],pv:e[9],date:Array.isArray(e[10])?e[10]:null}});N.pronto=true;N.agg()}).catch(function(e){console.error(e);N.detto(t("Ristoranti ed eventi non si caricano: controlla la rete"))})};N.resto=resto;if(!/\bdritto\b/.test(document.documentElement.className))resto()})})
  .catch(function(e){console.error(e);if(window.guasto)guasto();$("#main").innerHTML='<p class="vuoto">'+t("Non riesco a scaricare i dati: controlla la rete e ricarica la pagina.")+"</p>"})};
return N})();
