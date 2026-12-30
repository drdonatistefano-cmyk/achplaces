/* «Imposta il viaggio»: il disegno della pagina. In alto dove e quando (la stessa testata del viaggio), i giri già pronti dietro un pulsante, i temi
   con + e −, in basso il carrello. «Crea il viaggio» apre la schermata del viaggio già riempita; da lì, toccando la testata, si torna qui */
(function(){
"use strict";
var $=N.$,T=N.T,S=N.S,e=N.esc,ico=N.ico,t=N.t,az=N.az,V={fam:"storia",vista:"elenco",tab:"",scelta:"",pg:0},carta=null;
var MODO=function(){return N.apiedi()},posti=function(n){return t(n===1?"1 posto":"{n} posti",{n:N.num(n)})},giorni=function(){return t(S.g===1?"1 giorno":"{n} giorni",{n:S.g})};
var ics=N.icoScelta;
var maiu=function(s){return s.charAt(0).toUpperCase()+s.slice(1)},nomeFam=function(m){return t(N.I.macro.filter(function(x){return x[0]===m})[0][1])};
var alComune=function(){return S.liv==="citta"?"comune":S.liv};
N.detto=function(x){var d=$("#detto");d.textContent=x;d.hidden=false;clearTimeout(N.detto.z);N.detto.z=setTimeout(function(){d.hidden=true},4200)};

/* ---- pezzi ---- */
function famiglie(){return '<div class="fam" data-sc="f" role="group" aria-label="'+t("Famiglie di temi")+'">'+N.I.macro.map(function(m){var n=N.chiavi().filter(function(i){return N.macro(i)===m[0]}).length;return '<button data-f="fam" data-v="'+m[0]+'" aria-pressed="'+(V.fam===m[0])+'" style="--c:'+N.COL[m[0]]+'"><i>'+ico(m[0])+(n?"<b>"+n+"</b>":"")+"</i>"+t(m[1])+"</button>"}).join("")+"</div>"}
function voci(m){var q=N.conta();return N.I.voci.map(function(v,i){return [i,q[i]]}).filter(function(x){return N.macro(x[0])===m}).sort(function(a,b){return b[1]-a[1]})}
function elenco(){var m=V.fam,l=voci(m),si=l.filter(function(x){return x[1]||S.voci[x[0]]}),no=l.filter(function(x){return !x[1]&&!S.voci[x[0]]}),att=!N.pronto&&/gusto|eventi/.test(m);
  return "<h2>"+nomeFam(m)+(m==="eventi"?" <small>"+t(S.g===1?"il {d}":"dal {d}",{d:N.data(S.d)})+"</small>":"")+"</h2>"+(si.length?"<ul>"+si.map(function(x){var i=x[0],on=!!S.voci[i];return '<li style="--c:'+N.COL[m]+'"'+(on?' class="on"':"")+'><button class="riga" data-f="voce" data-v="'+i+'" aria-pressed="'+on+'"'+(x[1]||on?"":" disabled")+">"+'<i class="tile">'+N.icoVoce(i)+"</i><span><b>"+e(N.voce(i))+"</b><small>"+posti(x[1])+"</small></span></button>"+N.passo(i,x[1])+"</li>"}).join("")+"</ul>":"")+
  (att?'<p class="no">'+t("Sto contando ristoranti ed eventi…")+"</p>":no.length?'<p class="no">'+t(si.length?"Qui non ci sono: {l}.":"In questo posto non ci sono: {l}.",{l:e(no.map(function(x){return N.voce(x[0])}).join(", "))})+"</p>":"")}
/* i temi scelti e quanto pesa ciascuno: qui nasce il viaggio misto */
function misto(mie){var k=N.chiavi();return k.length?'<ul class="misto">'+k.map(function(i){return '<li class="on" style="--c:'+N.COL[N.macro(i)]+'"><span>'+(mie?N.icoVoce(i):ico(N.macro(i)))+e(N.voce(i))+"</span>"+N.passo(i,1)+"</li>"}).join("")+"</ul>":'<p class="no con">'+ics("meglio")+"<span>"+t("Senza temi il viaggio prende il meglio del posto che scegli.")+"</span></p>"}
function altre(){var b=function(k,v,n,on){return '<button data-f="'+k+'" data-v="'+v+'" aria-pressed="'+on+'"><i>'+ics((k==="ri"?"r":"gd")+v)+"</i><b>"+n+"</b></button>"};
  return '<details class="alt"'+(V.alt?" open":"")+'><summary data-f="alt">'+ics("pref")+t("Altre preferenze")+(S.gd.length||S.ri!=="giusto"?" <b>"+(S.gd.length+(S.ri!=="giusto"?1:0))+"</b>":"")+"</summary><p>"+t("Ritmo")+'</p><div class="barra" role="group" aria-label="'+t("Ritmo")+'">'+[["calmo","Calmo"],["giusto","Giusto"],["pieno","Pieno"]].map(function(x){return b("ri",x[0],t(x[1]),S.ri===x[0])}).join("")+"</div><p>"+t("Ristoranti segnalati da")+'</p><div class="tondi" role="group" aria-label="'+t("Ristoranti segnalati da")+'">'+[["michelin","Michelin"],["slowfood","Slow Food"],["gambero","Gambero Rosso"],["espresso","L'Espresso"],["top50","50 Top"],["golosario","Golosario"]].map(function(x){return b("gd",x[0],x[1],S.gd.indexOf(x[0])>=0)}).join("")+"</div></details>"}
function tempo(){return '<div class="tempo"><span>'+t("Giorni")+"</span>"+N.giorni()+N.quando()+"</div>"}
function ultimo(){var u=null;try{u=JSON.parse(localStorage.getItem("viaggio-ultimo"))}catch(x){}return u&&u[1]>=N.oggi&&u[0]&&u[2]?'<div class="ultimo"><a href="../#'+e(u[2])+'">'+ico("mappa")+"<span><small>"+t("Il viaggio che stavi facendo")+"</small><b>"+e(u[0])+"</b></span></a><button data-f=\"scorda\" aria-label=\""+t("Non mostrarlo più")+'">'+ico("via")+"</button></div>":""}
/* la striscia sopra il carrello: dove ce n'è di più, oppure che cosa fare se lì c'è poco. Sta fuori dall'elenco, che così non salta */
function consigli(){var k=N.chiavi(),n=N.quanti(),l,tit;if(!N.pronto&&k.some(function(i){return /gusto|eventi/.test(N.macro(i))}))return "";
  var luo=function(x){var f=N.dentro(x[0],x[1]);return N.I.luoghi.filter(function(y){return f(y[1])}).length},da=function(liv,min){return N.aree(liv).filter(function(x){return x[1]>=min}).map(function(x){return [[liv,x[0]],x[1]]})};
  if(S.area==null){if(!k.length)return "";l=da(alComune(),1).slice(0,8);tit=t("Dove ce n'è di più")}
  else{if(n>=(k.length?S.g*4:12))return "";l=N.sopra(S.liv,S.area).map(function(x){return [x,k.length?N.punti(x[0],x[1]).n:luo(x)]}).filter(function(x){return x[1]>n});tit=(n?t(n===1?"Qui c'è un posto solo":"Qui ci sono solo {n} posti",{n:n}):t("Qui non c'è niente"))+(k.length?t(" per i tuoi temi"):"")+". "+t(l.length?"Allarga:":"Il posto giusto è un altro:");
    if(!l.length&&k.length){l=da("zona",3).slice(0,5);if(l.length<2)l=da("regione",1).slice(0,4)}}
  return l.length?'<div class="cons'+(S.area==null?"":" poco")+'"><p>'+tit+'</p><div data-sc="c">'+l.map(function(x){return '<button data-f="vaia" data-v="'+x[0].join("|")+'">'+N.mini(x[0][0],x[0][1],k)+"<span><b>"+e(N.nome(x[0][0],x[0][1]))+"</b><small>"+posti(x[1])+"</small></span></button>"}).join("")+"</div></div>":""}

/* ---- la pagina ---- */
function monta(){$("#main").innerHTML='<div class="imposta"><div class="sx" id="sx"><div class="testa"></div><div class="bot"></div><div class="mm"></div><div class="el"></div></div><div class="dx"><button class="ch" data-f="indietro" aria-label="'+t("Chiudi")+'">'+ico("via")+'</button><div class="ds">'+N.cerca()+'<button class="vic" data-f="vicino">'+ico("qui")+t("Vicino a me")+'</button><div class="dl"></div></div><div class="ca"></div><button class="fatto crea" data-f="indietro"></button></div><div class="giu"><div class="co"></div><div class="cr"></div></div></div>';carta=N.cartina($(".ca"))}
N.agg=function(){if(!carta)return;var k=N.chiavi(),tot=k.reduce(function(s,i){return s+S.voci[i]},0),n=N.quanti();N.vivi();
  N.metti("#pill","<b>"+(S.area==null&&!S.pl.length?t("Dove andiamo?"):e(N.meta()))+"</b>"+N.data(S.d)+", "+giorni()+", "+t(MODO()?"a piedi":"in auto"));
  N.metti(".testa",(S.area==null?"<h1>"+t("Che viaggio ti va?")+"</h1>":"")+N.livelli()+'<p class="aiuto">'+(S.area==null?t(N.LIV.filter(function(l){return l[0]===S.liv})[0][2])+'<button data-f="apri" data-v="dove">'+ico("qui")+t("Scegli dove")+"</button>":ico(MODO()?"piedi":"auto")+"<span>"+t("{n} luoghi in guida",{n:N.num(quantiTutti())})+'</span><button data-f="italia">'+ics("italia")+t("Tutta Italia")+"</button>")+"</p>");
  N.metti(".bot",ultimo()+'<button class="bg" data-f="apri" data-v="pronti"><span class="tre">'+giri("",12,[S.liv,S.area]).slice(0,3).map(function(x){return N.mini(x[0][1],x[0][2],[x[0][0]])}).join("")+"</span><span><b>"+t("Giri già pronti")+"</b><small>"+(S.area==null?t("Scegline uno e parti"):e(t("{p} e vicino",{p:N.nome()})))+"</small></span>"+ico("freccia")+"</button>"+bottoneLuoghi());
  N.metti(".mm",famiglie());N.metti(".el",elenco());N.metti(".co",consigli());
  N.metti(".cr",(tot?'<div class="prop" aria-hidden="true">'+k.map(function(i){return '<i style="flex:'+S.voci[i]+";background:"+N.COL[N.macro(i)]+'"></i>'}).join("")+"</div>":"")+'<div><button class="vc" data-f="apri" data-v="carr" aria-haspopup="dialog"><b>'+(S.pl.length?t(S.pl.length===1?"1 luogo scelto":"{n} luoghi scelti",{n:S.pl.length})+(k.length?", "+t(k.length===1?"1 tema":"{n} temi",{n:k.length}):""):k.length?t(k.length===1?"1 tema":"{n} temi",{n:k.length})+", "+posti(n):S.area==null?t("Aggiungi un tema con +"):t("Il meglio, senza temi"))+"</b><small>"+(S.pl.length?e(nomiScelti(2)):k.length?(S.area==null&&N.aree(alComune()).length?e(t("Meta: {p}, la più ricca",{p:N.nome(S.liv,N.aree(alComune())[0][0])})):e(k.map(N.voce).join(", "))):S.area==null?t("oppure prendi un giro già pronto"):t("oppure aggiungi un tema con +"))+"</small></button>"+tasto(n,k)+"</div>");
  N.metti(".dl",N.livelli()+tempo());N.metti(".fatto",S.area==null?t("Tocca la cartina o cerca un posto"):t("Fatto: {p}",{p:e(N.nome())}));
  carta();carrello();pronti();luoghi();if(!V.mio)history.replaceState(history.state,"","#"+N.stato())};
/* ---- i luoghi uno per uno (Stefano 30/12/2026 14:26; 15:06 «dovresti semplificare»): un elenco solo, coi salvati in testa, e un tasto alla fine ---- */
function bottoneLuoghi(){var n=S.pl.length;return '<button class="bl'+(n?" on":"")+'" data-f="apri" data-v="luo" aria-haspopup="dialog"><i class="tile">'+ics("luoghi")+(n?"<b>"+n+"</b>":"")+"</i><span><b>"+t(n?"I luoghi che hai scelto":"Scegli tu i luoghi")+"</b><small>"+(n?e(nomiScelti(3)):t("Il viaggio nasce da quelli"))+"</small></span>"+ico("freccia")+"</button>"}
function nomiScelti(m){var l=N.scelti_().map(function(i){return N.I.luoghi[i][0]});return l.slice(0,m).join(", ")+(l.length>m+1?t(" e altri {n}",{n:l.length-m}):l.length>m?", "+l[m]:"")}
function mini(y){return y&&y[1]?' style="background-image:url(../../f/'+(y[1]===3?y[0].split("--")[1]:y[0])+'.webp)"':""}
/* la fila dei luoghi scelti: si tocca la foto per toglierne uno */
function fila(){return N.scelti_().map(function(i){var y=N.fatto(i),n=e(N.I.luoghi[i][0]);return '<button data-f="luogo" data-v="'+N.idDi(i)+'" aria-label="'+t("Togli")+" "+n+'"><i class="lf"'+mini(y)+">"+(y&&y[1]?"":ics("luoghi"))+"</i><em>"+ico("via")+"</em><span>"+n+"</span></button>"}).join("")}
var NOMI=[];
/* quali luoghi mostrare: quelli del posto e dei temi scelti, prima i salvati, poi dal più bello; scrivendo un nome si cerca in tutta la guida, prima qui */
function lista(){var q=N.pia((V.cerca||"").trim()),k=N.chiavi(),f=N.dentro(S.liv,S.area),C=N.I.comuni,L=N.I.luoghi,key=[q,k.join(),S.liv,S.area,(V.sal||[]).length,N.ci].join("|");if(lista.k===key)return lista.l;lista.k=key;V.lq=24;
  var sal=q?[]:(V.sal||[]).filter(function(i){return S.area==null||f(L[i][1])}),gia={};sal.forEach(function(i){gia[i]=1});
  /* parola per parola, nel nome e nel comune: «torre di Pisa» trova la Torre Pendente */var o=[],pa=q.split(/[^a-z0-9]+/).filter(function(w){return w.length>1&&!/^(di|da|del|dei|della|delle|dello|degli|al|ad|in|la|il|lo|le|gli|the|of|and)$/.test(w)});if(!pa.length)pa=[q];L.forEach(function(l,i){var d=f(l[1]),v=l[5];if(q.length>1){var no=NOMI[i]||(NOMI[i]=[N.pia(l[0]),N.pia(C[l[1]][0])]),a=no[0].indexOf(q),b=no[1].indexOf(q);if(a<0&&b<0&&!pa.every(function(w){return no[0].indexOf(w)>=0||no[1].indexOf(w)>=0}))return;v+=(d&&S.area!=null?400:0)+(a===0?200:a>0?120:b===0?60:0)}else{if(!d||k.length&&!l[6].some(function(x){return k.indexOf(x<0?-x-1:x)>=0}))return}o.push([v,i])});
  return lista.l=sal.concat(o.sort(function(a,b){return b[0]-a[0]}).map(function(x){return x[1]}).filter(function(i){return !gia[i]}))}
function luoghi(){if(aperto!=="luo")return;if(!N.ci){N.metti(".ll",'<li class="no">'+t("Un momento, arrivano i luoghi…")+"</li>");return}var tot=lista(),l=tot.slice(0,V.lq),p={},cuo={};(V.sal||[]).forEach(function(i){cuo[i]=1});l.forEach(function(i){var pv=N.I.comuni[N.I.luoghi[i][1]][1];if(!N.FL[pv])p[pv]=1});p=Object.keys(p);
  if(p.length&&!V.la){V.la=1;Promise.all(p.map(N.entra)).then(function(){V.la=0;luoghi()}).catch(function(x){V.la=0;console.error(x);N.detto(t("Non riesco a scaricare i dati: controlla la rete e riprova"))})}
  var h=l.map(function(i){var x=N.I.luoghi[i],y=N.fatto(i);if(!y)return '<li class="vu"></li>';var on=S.pl.indexOf(y[0])>=0;return '<li><button class="lr" data-f="luogo" data-v="'+y[0]+'" aria-pressed="'+on+'"><i class="lf"'+mini(y)+">"+(y[1]?"":ics("luoghi"))+"</i><span><b>"+e(x[0])+"</b><small>"+(cuo[i]?ics("cuore"):"")+e(N.I.comuni[x[1]][0]+" ("+N.I.comuni[x[1]][1]+")")+(N.EN||!y[2]?"":", "+e(y[2]))+'</small></span><i class="ls">'+(on?ics("fatto"):ico("piu"))+"</i></button></li>"}).join("");
  N.metti(".ll",(h||'<li class="no">'+(V.cerca?t("Nessun luogo con questo nome"):t("Qui non ci sono luoghi con questi temi: cercali per nome"))+"</li>")+(tot.length>l.length?'<li><button class="altri" data-f="piul">'+t("Mostra altri")+"</button></li>":""));
  var n=S.pl.length;N.metti(".lp",n?'<div class="fila stretta">'+fila()+'</div><button class="crea" data-f="apri" data-v="carr">'+t("Avanti")+"</button>":"<p>"+t("Tocca + sui luoghi che non vuoi perdere")+"</p>");var fl=$(".lp .fila");if(fl)fl.scrollLeft=1e5}
az.piul=function(){V.lq+=36};
document.addEventListener("input",function(x){if(x.target.id!=="luo-q")return;V.cerca=x.target.value;clearTimeout(V.lz);V.lz=setTimeout(function(){$(".lc").scrollTop=0;luoghi()},140)});
/* salvati in più regioni: si sceglie quale viaggio fare, senza toglierli a uno a uno */
function regioni(){var g=N.gruppi||[];if(g.length<2)return "";var b=function(k,n,on){return '<button data-f="reg" data-v="'+k+'" aria-pressed="'+on+'"><b>'+n+"</b></button>"};return '<div class="barra regi" role="group" aria-label="'+t("Regione")+'">'+g.slice(0,3).map(function(x){return b(x[0],e(x[2])+" "+x[1].length,S.pl.join()===x[1].join())}).join("")+b("tutti",t("Tutti"),S.pl.length===g.reduce(function(s,x){return s+x[1].length},0))+"</div>"}
/* il viaggio coi luoghi scelti: le foto, i giorni, che cosa aggiungere e un tasto (Stefano 30/12/2026 18:27: «mi deve chiedere se voglio pranzare, cenare, visite guidate, qualcosa la sera») */
function sceltiCarrello(){return '<p class="dv">'+e(maiu(N.meta()))+", "+t(MODO()?"a piedi":"in auto")+"</p>"+regioni()+'<div class="fila">'+fila()+'<button class="agg" data-f="apri" data-v="luo"><i class="lf">'+ico("piu")+"</i><span>"+t("Aggiungi")+"</span></button></div>"}
function vuoi(){var b=function(f,v,ic,n,on){return '<button data-f="'+f+'" data-v="'+v+'" aria-pressed="'+on+'"><i>'+ics(ic)+"</i><b>"+t(n)+"</b></button>"},h=function(k){return S.vu.indexOf(k)>=0};
  return '<h4 class="vq" id="vq">'+t("Vuoi anche…")+'</h4><div class="vuoi" role="group" aria-labelledby="vq">'+b("vu","p","vupranzo","Pranzo",h("p"))+b("vu","c","vucena","Cena",h("c"))+b("vu","v","vuvisite","Visite guidate",h("v"))+b("vu","s","vusera","Eventi la sera",h("s"))+b("solo","","meglio","Altri luoghi vicini",!S.solo)+"</div>"}
function tasto(n,k,g){return '<button class="crea" data-f="crea"'+((k.length||S.area!=null)&&n||S.pl.length?"":" disabled")+">"+(g?ics("strada"):"")+t("Crea il viaggio")+"</button>"}
function quantiTutti(){var f=N.dentro(S.liv,S.area);return N.ci?N.I.luoghi.filter(function(l){return f(l[1])}).length:N.I.nl}

/* ---- i fogli: dove e quando, carrello, giri pronti. Il tasto Indietro del telefono li chiude ---- */
var FOGLI={carr:"#carr",pronti:"#pronti",luo:"#luo"},aperto="";
/* a tutto schermo la cartina copre la pagina: quello che sta sotto non si deve poter toccare né leggere */
function sotto(x){["#sx",".giu","nav.basso","header"].forEach(function(q){var y=$(q);if(y)y.inert=x})}
function mostra(n){aperto=n;if(n==="dove"){document.body.classList.add("concarta");var largo=innerWidth>=960;sotto(!largo);if(largo)$(".ds input").focus()}else $(FOGLI[n]).showModal()}
function nascondi(){var n=aperto;aperto="";document.body.classList.remove("concarta");sotto(false);if(FOGLI[n]&&$(FOGLI[n]).open)$(FOGLI[n]).close();if(n==="pronti"){rimetti();V.mio="";N.vuole=0}}
function chiudi(){if(!aperto)return;if(history.state&&history.state.foglio)history.back();else{nascondi();N.agg()}}
window.addEventListener("popstate",function(){if(N.dritto){torna(-1);return}if(aperto){nascondi();N.agg()}});
az.apri=function(n){if(aperto)nascondi();if(n==="luo"){V.lq=24;V.cerca="";lista.k="";$("#luo-q").value="";V.la=0;if(N.ci)N.trovali(N.salvati()).then(function(l){V.sal=l;luoghi()})}if(n==="pronti"){V.base=[S.liv,S.area];V.mio=JSON.stringify([S.liv,S.area,S.voci,S.g,S.base,S.pl,S.solo]);V.tab="";V.mix="";V.ch="";V.pg=0;V.mostra=18;V.gg=N.vuole=N.scelti?S.g:0;$(".pc").dataset.v=""}if(!(history.state&&history.state.foglio))history.pushState({foglio:1},"");mostra(n)};
function torna(n){if(/\/scorri\//.test(document.referrer)&&history.length>-n)history.go(n);else location.href="../../scorri/"}
/* chi è partito dai cuori non è mai passato da qui: chiudendo torna alla guida com'era, coi suoi filtri */
az.indietro=function(){if(N.dritto&&aperto==="carr"){torna(-2);return false}if(N.dritto&&aperto==="luo"){az.apri("carr");N.agg();return false}chiudi();return false};az.fam=function(v){V.fam=v;var s=$("#sx"),m=$(".mm");if(!aperto&&s.scrollTop>m.offsetTop)s.scrollTop=m.offsetTop};
az.alt=function(){V.alt=!V.alt};az.ri=function(v){S.ri=v};az.gd=function(v){var i=S.gd.indexOf(v);if(i<0)S.gd.push(v);else S.gd.splice(i,1)};az.scorda=function(){try{localStorage.removeItem("viaggio-ultimo")}catch(x){}};
function rimetti(){if(!V.mio)return;var x=JSON.parse(V.mio);S.liv=x[0];S.area=x[1];S.voci=x[2];S.g=x[3];S.base=x[4];S.pl=x[5]||[];S.solo=!!x[6]}
function carrello(){if(aperto!=="carr")return;N.metti("#carr>div",'<div class="ft"><h3 id="carr-t">'+t("Il tuo viaggio")+'</h3><button data-f="indietro" aria-label="'+t("Chiudi")+'">'+ico("via")+"</button></div>"+(S.pl.length?sceltiCarrello()+(S.solo||!N.chiavi().length?"":misto())+tempo()+vuoi():'<button class="dove" data-f="apri" data-v="dove">'+ico("mappa")+"<span>"+e(maiu(N.nome()))+", "+t(MODO()?"a piedi":"in auto")+"</span><small>"+t("Cambia")+"</small></button>"+misto()+tempo()+altre())+'<div class="due2">'+tasto(N.quanti(),N.chiavi(),1)+"</div>")}

/* ---- crea: se non c'è un posto si va dove i temi scelti sono più ricchi ---- */
az.crea=function(){if(document.body.classList.contains("va"))return false;if(S.area==null&&!S.pl.length){var l=N.aree(alComune())[0];if(!l)return false;S.area=l[0]}
  V.mio="";nascondi();var z=N.stato();history.replaceState(null,"","#"+z);document.body.classList.add("va");
  N.collega(z).then(function(u){document.body.classList.remove("va");if(u)location.href=u;else N.detto(t("Qui non ci sono abbastanza posti: allarga il viaggio o cambia tema"))}).catch(function(x){document.body.classList.remove("va");if(x==="vecchio"){location.reload();return}console.error(x);N.detto(t("Non riesco a scaricare i dati: controlla la rete e riprova"))});N.agg();return false};
/* iPhone: chiusa la tastiera la pagina può restare spostata in su, con la testata («Dove andiamo?») sbiadita sotto la barra dell'orario:
   si rimette al suo posto (Stefano 26/12/2026 23:43) */
function rimetti0(){setTimeout(function(){var a=document.activeElement;if(a&&/^(INPUT|SELECT|TEXTAREA)$/.test(a.tagName))return;if(scrollY||window.visualViewport&&visualViewport.offsetTop>0)scrollTo(0,0)},120)}
document.addEventListener("focusout",rimetti0);addEventListener("pageshow",rimetti0);if(window.visualViewport)visualViewport.addEventListener("resize",rimetti0);
window.addEventListener("pageshow",function(x){if(x.persisted){document.body.classList.remove("va");N.agg()}});

/* ---- giri già pronti: in elenco, o uno per schermo da scorrere ---- */
/* 28/12/2026 (Stefano: «molti più viaggi, in molte più zone, per molti più argomenti»): i giri sono migliaia, quindi l'ordine alterna temi e regioni e cambia ogni
   giorno; m = famiglia di temi, V.gg = quanti giorni (0 = tutti), n = quanti mostrarne */
function adatto(g){return !V.gg||!g[6]||g[6]>=V.gg}
function caso(i){var x=Math.sin((i+1)*12.9898+(+N.oggi.replace(/-/g,""))%9973)*43758.5453;return x-Math.floor(x)}
var ORD={};
function mischia(m){var k=[m,V.gg,N.I.giri.length,N.oggi].join("|");if(ORD[k])return ORD[k];var P={},pi=function(k){return P[k]||0},su=function(k){P[k]=pi(k)+1},out=[];
  var l=N.I.giri.map(function(g,i){return [g,i]}).filter(function(x){return (!m||N.macro(x[0][0])===m)&&adatto(x[0])});
  l.forEach(function(x,r){var g=x[0];x[2]=["t"+g[0],"a"+(g[1]==="regione"?g[2]:g[1]==="zona"?"z"+g[2]:N.I.comuni[g[2]][4]),"l"+g[1],"d"+g[6],"f"+N.macro(g[0]),"m"+(g[7]>=0)];x[3]=Math.min(3,r*.0025)+caso(x[1])*3+(V.gg&&g[6]?Math.min(3,g[6]-V.gg):0)});
  /* i primi 72 si scelgono uno per volta: ognuno diverso da quelli già presi per tema, posto, ampiezza e giorni; gli altri per ricchezza e sorte */
  for(var n=0;n<72&&l.length;n++){var b=0,bv=1e9;l.forEach(function(x,i){var c=x[2],v=x[3]+pi(c[0])*5+pi(c[1])*3+pi(c[2])*.8+(V.gg?0:pi(c[3])*.9)+(m?0:pi(c[4])*.9)+pi(c[5])*.4;if(v<bv){bv=v;b=i}});var y=l.splice(b,1)[0];y[2].forEach(su);out.push(y)}
  return ORD[k]=out.concat(l.sort(function(a,b){return a[3]-b[3]}))}
function dist(g,c){if(g[8]==null)return 1e9;var a=(g[8]-c[0])*111,b=(g[9]-c[1])*111*Math.cos(c[0]*Math.PI/180);return Math.sqrt(a*a+b*b)}
function centroide(b){var f=N.dentro(b[0],b[1]),x=0,y=0,n=0;N.I.comuni.forEach(function(c,i){if(c[6]&&f(i)){x+=c[2]*c[6];y+=c[3]*c[6];n+=c[6]}});return n?[x/n,y/n]:null}
var VIC={};
/* i giri nel posto scelto, poi quelli lì vicino o dentro la regione, dal più ricco e più vicino */
function giri(m,n,base){
  if(!base||base[1]==null)return mischia(m).slice(0,n);
  var f=function(l){return l.filter(function(x){return (!m||N.macro(x[0][0])===m)&&adatto(x[0])})},r=f(N.giriQui(base[0],base[1])),c=centroide(base),k=base.join()+N.I.giri.length;
  if(!VIC[k])VIC[k]=c?N.I.giri.map(function(g,i){return [g,i,g[1]===base[0]&&g[2]===base[1]?-1:base[0]==="regione"?(g[1]==="zona"||g[1]==="regione"?0:N.I.comuni[g[2]][4]===base[1])?dist(g,c):1e9:dist(g,c)]}).filter(function(x){return x[2]<(base[0]==="regione"?400:70)&&!(x[2]<0&&x[0][7]<0)}):[];
  var cs={},ca={},v=f(VIC[k]).map(function(x){return [x[0],x[1],x[2]<0?-1e3:x[2]-x[0][4]/60+caso(x[1])*8]}).sort(function(a,b){return a[2]-b[2]});
  v.forEach(function(x){var t0=x[0][0],z=x[0][1]+x[0][2];cs[t0]=(cs[t0]||0)+1;ca[z]=(ca[z]||0)+1;x[2]+=x[2]<=-1e3?0:cs[t0]*9+ca[z]*7});v.sort(function(a,b){return a[2]-b[2]});
  var q=v.filter(function(x){return x[2]<=-900}),o=v.filter(function(x){return x[2]>-900});
  return r.slice(0,6).concat(q.slice(0,3),o.slice(0,9),r.slice(6),q.slice(3),o.slice(9)).slice(0,n)}
var quanti=function(g){var m=N.macro(g[0]);return t(m==="eventi"?"{n} appuntamenti":m==="gusto"&&!/sapori|mercati/.test(N.I.voci[g[0]][1])?"{n} locali":"{n} luoghi",{n:N.num(g[3])})};
var durata=function(n){return t(n===1?"1 giorno":"{n} giorni",{n:n})};
function carta1(x){var g=x[0];return '<button data-f="parti" data-v="'+x[1]+'">'+N.mini(g[1],g[2],N.temi(g))+"<span><b>"+e(N.temi(g).map(N.voce).join(" + "))+"</b><em>"+e(N.nome(g[1],g[2]))+", "+quanti(g)+(g[6]?", "+durata(N.durata(g)):"")+"</em><small>"+e(g[5].slice(0,2).map(function(y){return y[0]}).join(", "))+"</small></span></button>"}
az.parti=function(v){az.giro(v);V.mio="";N.agg();return az.crea()};
az.vista=function(v){V.vista=v;if(v==="elenco")rimetti()};az.tab=function(v){V.tab=v;V.mostra=18;$(".pc").scrollTop=0};
az.gg=function(v){V.gg=N.vuole=+v;V.mostra=18;V.ch="";$(".pc").scrollTop=0};az.altri=function(){V.mostra+=18};
function pronti(){if(aperto!=="pronti")return;var p=$("#pronti"),c=$(".pc"),b=V.base,sc=V.vista==="scorri";
  N.metti(".pth",'<button data-f="indietro" aria-label="'+t("Chiudi")+'">'+ico("indietro")+'</button><h3 id="pronti-t">'+t("Giri già pronti")+(b[1]==null?"":"<small>"+e(N.nome(b[0],b[1]))+"</small>")+'</h3><div class="livelli" role="group" aria-label="'+t("Come vederli")+'"><button data-f="vista" data-v="elenco" aria-pressed="'+!sc+'">'+ics("elenco")+t("Elenco")+'</button><button data-f="vista" data-v="scorri" aria-pressed="'+sc+'">'+ics("scorri")+t("Scorri")+"</button></div>");
  p.classList.toggle("scuro",sc);if(c.dataset.v!==V.vista){c.dataset.v=V.vista;c._h=null;c.innerHTML="";if(sc)montaScorri(c)}
  var ms=N.I.macro.filter(function(x){return giri(x[0],1,b).length});if(V.tab&&!ms.some(function(x){return x[0]===V.tab}))V.tab="";
  var tab='<div class="tb tbi" data-sc="g"><button data-f="tab" data-v="" aria-pressed="'+!V.tab+'"><i><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h6.500v6.500H4zM13.500 4H20v6.500h-6.500zM4 13.500h6.500V20H4zM13.500 13.500H20V20h-6.500z"/></svg></i>'+t("Tutti")+"</button>"+ms.map(function(x){return '<button data-f="tab" data-v="'+x[0]+'" style="--c:'+N.COL[x[0]]+'" aria-pressed="'+(V.tab===x[0])+'"><i>'+ico(x[0])+"</i>"+t(x[1])+"</button>"}).join("")+"</div>"+'<p class="gl">'+t("Quanti giorni")+'</p><div class="tb gio" data-sc="d" role="group" aria-label="'+t("Quanti giorni")+'">'+[0,1,2,3,4,5,6,7].map(function(n){return '<button data-f="gg" data-v="'+n+'" aria-label="'+(n?durata(n):t("Ogni durata"))+'" aria-pressed="'+(V.gg===n)+'">'+(n||t("Tutti"))+"</button>"}).join("")+"</div>";
  if(sc)return scorri(c,tab);
  var tutti=giri(V.tab,1e4,b),l=tutti.slice(0,V.mostra),qui=l.filter(function(x){return b[1]==null||x[0][1]===b[0]&&x[0][2]===b[1]}),oltre=l.filter(function(x){return qui.indexOf(x)<0});
  N.metti(c,tab+(qui.length?'<div class="gg">'+qui.map(carta1).join("")+"</div>":'<p class="no">'+t("{p} ha pochi posti per un giro a tema tutto suo.",{p:e(N.nome(b[0],b[1]))})+"</p>")+(oltre.length?"<h4>"+(b[0]==="regione"?t("Dentro {p}",{p:e(N.nome(b[0],b[1]))}):t("Allargando un po'"))+'</h4><div class="gg">'+oltre.map(carta1).join("")+"</div>":"")+(tutti.length>l.length?'<button class="altri" data-f="altri">'+t("Altri giri")+" <small>"+N.num(tutti.length-l.length)+"</small></button>":""))}
/* scorri: il giro sullo schermo si può allargare, mescolare con altri temi, allungare; il carrello di prima torna se non se ne prende uno */
function montaScorri(c){c.innerHTML='<div class="sco"><div class="tbs"></div><div class="sc" tabindex="0"></div><div class="mix" hidden></div></div>';V.ch="";$(".sc",c).addEventListener("scroll",function(){var x=this;clearTimeout(x.z);x.z=setTimeout(function(){var p=Math.round(x.scrollTop/x.clientHeight);if(p!==V.pg&&V.L&&V.L[p]){V.pg=p;prendi()}},90)},{passive:true})}
function prendi(){var x=V.L[V.pg];if(!x)return;S.base=null;az.giro(x[1]);V.fam=N.macro(x[0][0]);N.agg()}
function scorri(c,tab){N.metti(".tbs",tab,c);var ch="t"+V.tab+V.gg+!!N.pronto,sc=$(".sc",c);
  if(V.ch!==ch){V.ch=ch;V.L=giri(V.tab,60,V.base);sc.innerHTML=V.L.map(function(x,i){return '<section data-i="'+i+'"></section>'}).join("");sc.scrollTop=0;V.pg=0;return prendi()}
  T("section",sc).forEach(function(s,i){if(Math.abs(i-V.pg)>1){if(s._h){s._h="";s.innerHTML=""}return}var io=i===V.pg,g=V.L[i][0],liv=io?S.liv:g[1],ar=io?S.area:g[2],vo=io?N.chiavi():N.temi(g);
    N.metti(s,N.mini(liv,ar,vo,1)+'<div class="tx"><p class="tg" style="background:'+N.COL[N.macro(g[0])]+'">'+ico(N.macro(g[0]))+e(vo.slice(0,4).map(N.voce).join(" + "))+"</p><h2>"+e(ar==null?t("Scegli dove"):N.nome(liv,ar))+"</h2><p>"+posti(N.punti(liv,ar,vo).n)+", "+giorni()+", "+t(liv==="comune"?"a piedi":"in auto")+"</p>"+(ar===g[2]&&liv===g[1]?"<ul>"+g[5].slice(0,2).map(function(f){return "<li><b>"+e(f[0])+"</b> "+(N.EN&&!/gusto|eventi/.test(N.macro(g[0]))?"":e(f[1]))+"</li>"}).join("")+"</ul>":"")+'<button class="crea" data-f="crea">'+t("Parti con questo giro")+'</button></div><div class="tl"><button data-f="ampio">'+ico("mappa")+"<span>"+t(N.LIV.filter(function(l){return l[0]===liv})[0][1])+'</span></button><button data-f="mix" data-v="1">'+ico("mix")+"<span>"+t("Mescola")+'</span></button><button data-f="piug">'+ico("giorni")+"<span>"+giorni()+"</span></button>"+(i<V.L.length-1?'<button data-f="avanti">'+ico("giu")+"<span>"+t("Altro")+"</span></button>":"")+"</div>")});
  var f=$(".mix",c),q=$(".sco",c);f.hidden=!V.mix;/* con «Mescola» aperto la scheda si stringe accanto (o sopra) al pannello: niente resta coperto */if(q.classList.contains("conmix")!==!!V.mix){q.classList.toggle("conmix",!!V.mix);sc.scrollTop=V.pg*sc.clientHeight}if(V.mix)N.metti(f,'<div class="ft"><h3>'+t("Mescola i temi")+'</h3><button data-f="mix" data-v="" aria-label="'+t("Chiudi")+'">'+ico("via")+'</button></div><div class="mcor">'+famiglie()+'<div class="gett" style="--c:'+N.COL[V.fam]+'">'+voci(V.fam).filter(function(x){return x[1]||S.voci[x[0]]}).map(function(x){return '<button data-f="voce" data-v="'+x[0]+'" aria-pressed="'+!!S.voci[x[0]]+'"><i>'+N.icoVoce(x[0])+"</i><span>"+e(N.voce(x[0]))+"</span><small>"+N.num(x[1])+"</small></button>"}).join("")+"</div>"+misto(1)+'</div><div class="mpie"><button class="crea" data-f="mix" data-v="">'+t("Vedi il giro")+"</button></div>")}
az.mix=function(v){V.mix=v};az.piug=function(){S.g=S.g%7+1};az.avanti=function(){var x=$(".sc");x.scrollTo({top:(V.pg+1)*x.clientHeight,behavior:"smooth"});return false};
az.ampio=function(){var o=["comune","citta","zona","regione"],i=o.indexOf(S.liv),n;for(var k=1;k<4;k++){n=o[(i+k)%4];if(n==="zona"&&S.liv!=="regione"&&!(N.I.comuni[S.area]&&N.I.comuni[S.area][5].length))continue;break}az.liv(n)};

/* ---- avvio ---- */
$("#luo-q").placeholder=t("Cerca un luogo in tutta la guida");$("#luo-q").setAttribute("aria-label",t("Cerca un luogo in tutta la guida"));$("#luo-x").setAttribute("aria-label",t("Chiudi"));T("[data-t]").forEach(function(x){x.textContent=t(x.textContent)});var li=$("#lingua");li.textContent=N.EN?"IT":"EN";li.setAttribute("aria-label",N.EN?"IT, versione italiana":"EN, English version");li.addEventListener("click",function(x){x.preventDefault();location.href="?lang="+(N.EN?"it":"en")+location.hash});
document.title=t("Imposta il viaggio")+" · Ach's Places";N.metti("#pill","<b>"+t("Dove andiamo?")+"</b>"+t("Quando, come"));$("h1")&&($("h1").textContent=t("Che viaggio ti va?"));
["#carr","#pronti","#luo"].forEach(function(q){var d=$(q);d.addEventListener("click",function(x){if(x.target===d)chiudi()});d.addEventListener("cancel",function(x){x.preventDefault();if(V.mix){V.mix="";N.agg()}else chiudi()})});
document.addEventListener("keydown",function(x){if(x.key==="Escape"&&aperto==="dove")chiudi()});
window.addEventListener("hashchange",function(){if(!aperto&&N.I){N.leggi(location.hash.slice(1));N.agg()}});
N.avvia(function(){if(history.state&&history.state.foglio)history.replaceState(null,"",location.href);N.leggi(location.hash.slice(1));monta();N.agg()});
})();
