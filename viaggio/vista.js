
(function(){"use strict";
var $=V.$,e=V.esc,M=V.M,t=V.t,carta=null,fg=$("#foglio");
var IC={cambia:'<path d="M4 9h13l-3.5-3.5M20 15H7l3.5 3.5"/>',togli:'<path d="M6 6l12 12M18 6 6 18"/>',piu:'<path d="M12 5v14M5 12h14"/>'};
function tondo(az,v,ic,et){return '<button class="tondo" data-az="'+az+'" data-v="'+e(v)+'" aria-label="'+e(et)+'" title="'+e(et)+'"><svg viewBox="0 0 24 24">'+IC[ic]+"</svg></button>"}
function pill(){var r=V.riassunto();$("#pill").innerHTML="<b>"+e(r[0])+"</b>"+e(r[1]+", "+r[2].toLowerCase())}
V.IMPOSTA="imposta/";
V.az.cerca=function(){if(V.S.z){location.href=V.IMPOSTA+"#"+V.S.z;return}fg.firstElementChild.innerHTML='<div class="cima"><h2>'+t("Il tuo viaggio")+'</h2><button class="tondo" data-az="chiudi" aria-label="'+t("Chiudi")+'"><svg viewBox="0 0 24 24">'+IC.togli+"</svg></button></div>"+V.modulo();fg.showModal()};
fg.addEventListener("click",function(x){if(x.target===fg)fg.close()});
var COL=V.COL;
/* ---- la scheda: luogo, ristorante o evento, letta senza lasciare il viaggio ---- */
var sch=$("#scheda");
V.az.chiudi=function(){fg.close();sch.close();V.aperta=""};sch.addEventListener("click",function(x){if(x.target===sch)V.az.chiudi()});sch.addEventListener("close",function(){V.aperta=""});
/* precedente e successiva: si scorre l'elenco da cui la scheda è stata aperta */
var FILA=[];V.tappeIds=function(){return tappeOra(V.G[V.q]).map(function(k){return k.id})};
function fila(id,b){var g=tappeOra(V.G[V.q]).map(function(k){return k.id}),n=b&&b.closest&&b.closest("#elenco .lista"),l;if(g.indexOf(id)>=0)return g;
  if(n)l=[].map.call(n.querySelectorAll("[data-su]"),function(x){return x.dataset.su});
  else l=[V.din.luoghi,V.din.locali,V.din.eventi].map(function(z){return z.map(function(v){return v.x.id})}).filter(function(z){return z.indexOf(id)>=0})[0]||[id];
  return l.indexOf(id)<0?[id]:l}
function sfoglia(id){var i=FILA.indexOf(id),n=FILA.length;if(i<0||n<2)return "";function b(j,cl,et){var x=V.D.id[FILA[j]];return x?'<button data-az="sfoglia" data-v="'+e(x.id)+'" class="'+cl+'" aria-label="'+e(t(et)+": "+x.n)+'"><svg viewBox="0 0 24 24"><path d="'+(cl==="pre"?"M15 5l-7 7 7 7":"M9 5l7 7-7 7")+'"/></svg><span><b>'+t(et)+"</b><small>"+e(x.n)+"</small></span></button>":'<span class="vuoto-s"></span>'}
  return '<nav class="sfoglia" aria-label="'+t("Altre schede")+'">'+b(i-1,"pre","Precedente")+"<i>"+(i+1)+"/"+n+"</i>"+b(i+1,"suc","Successiva")+"</nav>"}
V.az.sfoglia=function(id,b){var cl=b&&b.className;V.aperta=id;var d=sch.firstElementChild;d.innerHTML=scheda(id);d.scrollTop=0;var k=d.querySelector(".sfoglia ."+(cl||"suc"))||d.querySelector(".sfoglia button");if(k)k.focus({preventScroll:true})};
document.addEventListener("keydown",function(x){if(!sch.open||x.target.closest("input")||x.key!=="ArrowLeft"&&x.key!=="ArrowRight")return;var k=sch.querySelector(".sfoglia ."+(x.key==="ArrowLeft"?"pre":"suc"));if(k){x.preventDefault();k.click()}});
/* col dito: di lato si cambia scheda */
var tx=null;sch.addEventListener("touchstart",function(x){tx=x.touches.length===1?[x.touches[0].clientX,x.touches[0].clientY]:null},{passive:true});
sch.addEventListener("touchend",function(x){if(!tx)return;var f=x.changedTouches[0],dx=f.clientX-tx[0],dy=f.clientY-tx[1];tx=null;if(Math.abs(dx)<70||Math.abs(dx)<Math.abs(dy)*2)return;var k=sch.querySelector(".sfoglia ."+(dx>0?"pre":"suc"));if(k)k.click()},{passive:true});
V.az.scheda=function(id,b){FILA=fila(id,b);V.aperta=id;sch.firstElementChild.innerHTML=scheda(id);if(!sch.open)sch.showModal();sch.firstElementChild.scrollTop=0};
V.guasti=function(id,q){var g=V.G[q],r=(g.rigaCena&&g.rigaCena.x.id===id?[g.rigaCena]:g.righe.filter(function(y){return y.x.id===id}))[0];return (r&&r.avvisi||[]).filter(function(a){return a!==r.x.nota}).map(function(a){return '<div class="avv">'+e(a)+"</div>"}).join("")};
function vendita(x){var p=V.partner(x.link);return p?'<a href="'+e(p.u)+'" target="_blank" rel="noopener sponsored" data-goatcounter-click="partner/'+e(p.h)+'/viaggio" data-goatcounter-title="Partner: '+p.n+'">'+t("Biglietti su {n} (partner)",{n:p.n})+"</a>":fuori(x.link,"Dettagli")}
function fuori(u,et){return V.web(u)?'<a href="'+V.web(u)+'" target="_blank" rel="noopener">'+t(et)+"</a>":""}
function scheda(id){var x=V.D.id[id],g=V.G[V.dove(id)]||V.G[V.q],ap=M.aperto(x,g.giorno),im=x.t==="luogo"?V.img(x,"",false):"",q=x.q||x.qc,h="",dov=V.dove(id);
  var strada_=q?V.strada(M.strada(V.O.base,q,"a")):"";
  h='<div class="cop'+(im?"":x.t==="luogo"?" senza":" sigillo")+'"'+(x.t==="luogo"?"":' style="--g:'+(x.t==="evento"?"#3d5f7d":"#8a6d1f")+'"')+">"+tondo("chiudi","","togli",t("Chiudi"))+(x.t==="luogo"?"":V.firma(V.guida(x),x.t==="locale"?V.pagDin(x):"",t(x.t==="locale"?"Dalla guida dei ristoranti":"Dalla guida degli eventi")))+im+(im?V.credito(x):"")+'</div><div class="testo"><h2 id="sch-t">'+e(x.n)+'</h2><div class="meta">';
  if(x.t==="luogo")h+=[e(x.c),strada_&&t("a {d} dal centro",{d:strada_}),t("{m} di visita",{m:V.minuti(x.min)}),x.gratis?t("gratis"):"",x.unesco?t("patrimonio UNESCO"):""].filter(Boolean).join(", ")+"</div>"+(x.perche?"<p>"+e(V.testo(x))+"</p>":"")+(x.nota?'<div class="att">'+e(V.nota(x))+"</div>":"");
  else if(x.t==="locale")h+=e(V.tipo(x))+", "+e(x.c)+(strada_?", "+t("a {d} dal centro",{d:strada_}):"")+'</div><div class="premi">'+V.premi(x)+"</div>";
  else h+=V.genere(x)+", "+e(x.luogo||x.c)+(x.luogo&&x.luogo!==x.c?", "+e(x.c):"")+"<br>"+V.quando(x)+"</div>";
  if(x.t!=="evento")h+='<dl><dt>'+V.data(g.giorno)+"</dt><dd>"+(ap?ap.length?t("Aperto")+" "+V.ore(ap):t("Chiuso"):t("Orario non noto: controlla prima di andare"))+"</dd>"+(x.prezzo&&!x.gratis&&!V.EN?"<dt>"+t("Biglietto")+"</dt><dd>"+e(x.prezzo)+"</dd>":"")+"</dl>";
  var qo=dov>=0?dov:V.G.map(function(y){return (y.pranzo||{}).id===id||(y.cena||{}).id===id}).indexOf(true);if(qo>=0){var oh=V.ora(x,qo);if(oh)h+='<div class="scegli orasch" style="--c:'+COL[qo]+'"><h3>'+t("A che ora")+"</h3>"+oh+V.guasti(x.id,qo)+"</div>"}
  h+='<div class="scegli"><h3>'+t(x.t==="locale"?"Quando ci mangi?":dov<0?"In che giorno lo metti?":"In che giorno ci vai?")+"</h3>";
  h+=V.G.map(function(y,i){if(x.t==="evento"&&!M.giorniEvento(x,y.giorno))return "";var et="<b>"+t("Giorno {n}",{n:i+1})+"</b> "+V.data(y.giorno,1);
    if(x.t==="locale"){var a=M.aperto(x,y.giorno),no=a&&!a.length;return '<div class="riga" style="--c:'+COL[i]+'"><span>'+et+(no?" "+t("(chiuso)"):"")+"</span>"+[["p","Pranzo",y.pranzo],["c","Cena",y.cena]].map(function(z){var qui=(z[2]||{}).id===id;return '<button data-az="tavola" data-v="'+z[0]+i+"|"+e(id)+'" aria-pressed="'+qui+'">'+t(z[1])+"</button>"}).join("")+"</div>"}
    return '<button class="gg" data-az="nel" data-v="'+i+"|"+e(id)+'" aria-pressed="'+(dov===i)+'" style="--c:'+COL[i]+'"><span>'+et+"</span><small>"+(dov===i?t("è qui"):x.t==="evento"?V.quando(x):(function(a){return a?a.length?t("Aperto")+" "+V.ore(a):t("Chiuso"):tappe(y)})(M.aperto(x,y.giorno)))+"</small></button>"}).join("");
  if(dov>=0)h+='<button class="liscio" data-az="leva" data-v="'+e(id)+'">'+t("Togli dal viaggio")+"</button>";
  h+='</div><div class="lk">'+(x.t==="luogo"?'<a href="'+V.pagLuogo(x)+'">'+t("Scheda completa nella guida")+"</a>"+fuori(x.ore&&x.ore.f||x.orari,"Orari ufficiali"):x.t==="locale"?fuori(V.pagDin(x),"Scheda su Dinners"):vendita(x))+(q?fuori(M.mappe([q],"p"),"Portami qui"):"")+"</div></div>"+sfoglia(id);return h}
function tappe(g){var n=g.righe.filter(function(r){return r.x.t!=="locale"}).length+g.sera.length;return t(n===1?"{n} tappa":"{n} tappe",{n:n})}

/* ---- la mappa: una sola, sempre in vista. Fa vedere un giorno alla volta: la strada con le frecce, e per ogni tappa numero e ora.
   I cartellini non si coprono mai: se due luoghi sono vicini il cartellino si sposta e una lineetta lo lega al punto vero ---- */
var strati=null,sotto=null,ultimoG="",SEGNI={},ORA="",LUCE="",VISTI=[],DOVE="",MANO=false,velo=null,ultimoQ=-1;
function pt(q){return carta.latLngToContainerPoint(q)}
function ll(x,y){return carta.containerPointToLatLng([x,y])}
function icona(q,html,titolo,f,z,str){return L.marker(q,{title:titolo,alt:titolo,interactive:!!f,keyboard:!!f,zIndexOffset:z||0,icon:L.divIcon({className:"segno",iconSize:null,html:html})}).addTo(str||strati).on("click",f||function(){})}
/* le tappe del giorno con numero e ora, cena compresa: servono alla mappa, alla striscia e al riepilogo */
function tappeOra(g){var n=0,l=g.righe.map(function(r){var c=r.x.t==="locale",v=r.x.t==="evento";if(!c&&!v)r.n=++n;return {id:r.x.id,q:r.x.q,a:r.a,b:r.b,n:c||v?0:n,x:r.x,s:r.s,cibo:c?"Pranzo":"",r:r}});
  g.sera.forEach(function(x){l.push({id:x.id,q:x.q,a:M.minutiOra(x.ora)||1260,n:0,x:x,cibo:""})});if(g.cena)l.push({id:g.cena.id,q:g.cena.q,a:g.cenaAlle,n:0,x:g.cena,cibo:"Cena"});
  return l.sort(function(a,b){return a.a-b.a})}
V.tappeOra=tappeOra;
V.invitoIA=function(){return '<button class="ia-in" data-az="ia"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3.500h8.500L19 8v12.500H6zM14 3.500V8.500h5M9.500 16.500l1-2.800 2.800-1-2.800-1-1-2.700-1 2.700-2.500 1"/></svg><span><b>'+t("Guida con la storia e viaggio a tavola")+"</b><small>"+t("Scritti dalla tua intelligenza artificiale, con altre idee da stampare")+'</small></span></button>'};
/* il segno di una tappa: numero per i luoghi, tondino della guida per eventi e ristoranti */
function segno(k){return k.n?k.n:V.tg(V.guida(k.x))}
function tinta(k){return k.cibo?"#8a6d1f":k.x.t==="evento"?"#3d5f7d":COL[V.q]}
function posti(T,via){var W=carta.getSize().x,H=carta.getSize().y,messi=[{x:W-54,y:0,w:54,h:142},{x:0,y:H-54,w:($(".suimappa")||{offsetWidth:240}).offsetWidth+14,h:54},{x:W-190,y:H-20,w:190,h:20}].concat(V.sotto?[{x:0,y:H-V.sotto-24,w:W,h:V.sotto+24}]:[]),pp=T.map(function(k){return pt(k.q)}),out=[],st=[],W0=via.map(pt);
  for(var i=0;i+1<W0.length;i++){var d=W0[i].distanceTo(W0[i+1]);for(var k=0;k<=d;k+=10)st.push({x:W0[i].x+(W0[i+1].x-W0[i].x)*k/(d||1),y:W0[i].y+(W0[i+1].y-W0[i].y)*k/(d||1)})}      // la strada, un punto ogni 10 pixel: i cartellini la lasciano libera
  function tocca(a,b){var x=Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x),y=Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y);return x>0&&y>0?x*y:0}
  T.forEach(function(k,i){var w=84,h=30,p=pp[i],best=null,bv=1e9;[24,34,46,60,76,94,114].forEach(function(r){for(var a=0;a<16;a++){var an=a*Math.PI/8,cx=p.x+Math.cos(an)*(r+Math.abs(Math.cos(an))*24),cy=p.y+Math.sin(an)*r,R={x:cx-w/2,y:cy-h/2,w:w,h:h},v=r*1.1+(Math.sin(an)>.3?3:0);
      st.forEach(function(z){if(z.x>R.x-5&&z.x<R.x+w+5&&z.y>R.y-5&&z.y<R.y+h+5)v+=9});messi.forEach(function(m){v+=tocca({x:R.x-3,y:R.y-3,w:w+6,h:h+6},m)*4});pp.forEach(function(z){v+=tocca(R,{x:z.x-8,y:z.y-8,w:16,h:16})*1.5});
      v+=Math.max(0,3-R.x,R.x+w+3-W)*60+Math.max(0,3-R.y,R.y+h+3-H)*60;if(v<bv){bv=v;best={c:[cx,cy],R:R}}}});messi.push(best.R);out.push(best.c)});return out}
/* le frecce sulla strada, a distanza regolare sullo schermo */
function frecce(l){var P=l.map(pt),fuori=0,passo=78,W=carta.getSize();for(var i=0;i+1<P.length;i++){var a=P[i],b=P[i+1],d=a.distanceTo(b),an=Math.atan2(b.y-a.y,b.x-a.x)*180/Math.PI;for(var k=passo/2-fuori;k<d;k+=passo){if(k<0)continue;var x=a.x+(b.x-a.x)*k/d,y=a.y+(b.y-a.y)*k/d;if(x>-200&&y>-200&&x<W.x+200&&y<W.y+200)icona(ll(x,y),'<svg class="freccia" style="transform:translate(-50%,-50%) rotate('+an+'deg)" viewBox="0 0 12 12"><path d="M3.500 1.500 8.500 6l-5 4.500"/></svg>',"",null,-300,sotto)}fuori=(fuori+d)%passo}}
var ca=0,ZOOM=-1;function cartellini(){if(!ca)ca=requestAnimationFrame(function(){ca=0;disegnaCartellini()})}
/* spostata col dito, stesso ingrandimento: i segni sono già al loro posto; si rifà solo se entra una tappa senza cartellino */
function mossa(){if(MANO&&carta.getZoom()===ZOOM&&V.G){var Z=carta.getSize();if(tappeOra(V.G[V.q]).every(function(k){if(!k.q||SEGNI[k.id])return true;var z=pt(k.q);return z.x<-6||z.y<-6||z.x>Z.x+6||z.y>Z.y+6}))return}cartellini()}
/* tutto il viaggio, o il giorno in cui ci si sposta e basta: la cartina larga (intero.js) */
function largo(){return V.intero&&V.lontano()?-1:V.lontano()&&V.S.tr[V.q]&&V.S.tr[V.q].v&&!V.G[V.q].righe.length?V.q:null}
function disegnaCartellini(){if(!carta||!V.G)return;ZOOM=carta.getZoom();var la=largo();if(la!==null){strati.clearLayers();SEGNI={};V.intera.disegna(carta,sotto,function(i){V.az.giorno(i)},la<0?null:la);return}var g=V.G[V.q];sotto.clearLayers();sotto._giro=(sotto._giro||0)+1;strati.clearLayers();SEGNI={};var Z=carta.getSize(),T=tappeOra(g).filter(function(k){if(!k.q)return false;var z=pt(k.q);return z.x>-6&&z.y>-6&&z.x<Z.x+6&&z.y<Z.y+6}),q=V.punti(g),l=g.linea||q;
  if(l.length>1){L.polyline(l,{color:"#fff",weight:10,opacity:.95,interactive:false}).addTo(sotto);L.polyline(l,{color:COL[V.q],weight:6,opacity:g.linea?1:.6,interactive:false}).addTo(sotto);frecce(l);
    /* il ritorno all'inizio, tratteggiato: il giro si chiude ad anello */if(q.length>2){var rt=g.rit||[l[l.length-1],q[0]];L.polyline(rt,{color:"#fff",weight:7,opacity:.8,interactive:false}).addTo(sotto);L.polyline(rt,{color:COL[V.q],weight:4,opacity:.8,dashArray:"1 9",interactive:false}).addTo(sotto)}}
  var c=T.filter(function(k){return k.cibo==="Cena"})[0],u=g.righe[g.righe.length-1];if(c&&u)L.polyline([u.x.q,c.q],{color:"#8a6d1f",weight:3,opacity:.85,dashArray:"3 8",interactive:false}).addTo(sotto);
  var pz=T.map(function(k){return pt(k.q)}),xs=pz.map(function(z){return z.x}),ys=pz.map(function(z){return z.y}),stretti=T.length>2&&Math.max.apply(0,xs)-Math.min.apply(0,xs)<70&&Math.max.apply(0,ys)-Math.min.apply(0,ys)<70;
  /* cartina molto larga (si guarda un posto lontano): il giorno diventa solo punti, senza cartellini uno sull'altro */
  if(stretti){T.forEach(function(k){icona(k.q,'<span class="punto" style="--c:'+tinta(k)+'"></span>',"",null,100)});return veli()}
  var W=posti(T,l);T.forEach(function(k,i){var p=pt(k.q),w=W[i];L.polyline([k.q,ll(w[0],w[1])],{color:tinta(k),weight:2.5,interactive:false}).addTo(sotto);icona(k.q,'<span class="punto" style="--c:'+tinta(k)+'"></span>',"",null,100)});
  T.forEach(function(k,i){var m=icona(ll(W[i][0],W[i][1]),'<span class="ora'+(k.n?"":" logo")+(k.id===ORA||k.id===LUCE?" qui":"")+(k.id===LUCE?" brilla":"")+'" style="--c:'+tinta(k)+'"><i>'+segno(k)+"</i>"+M.hhmm(k.a)+"</span>",M.hhmm(k.a)+", "+(k.cibo?t(k.cibo)+": ":"")+k.x.n,function(){V.az.scheda(k.id)},500+(k.id===ORA?500:0));SEGNI[k.id]=m});veli()}
/* i riquadri che si stanno leggendo (altri ristoranti, luoghi, eventi) si vedono sulla cartina, sfumati; quello toccato brilla e ha il nome */
function posto(id){var x=V.D.id[id];return x&&(x.q||x.qc)}
function inVista(id){return V.riquadri().some(function(b){return b.dataset.su===id})}
/* il nome acceso resta dentro la cartina anche vicino ai bordi */
function lato(x,n,y){var m=Math.min(190,n.length*7.6+18)/2+8,W=carta.getSize().x-(y<210?58:0);return Math.round(x<m?m-x:x>W-m?W-m-x:0)}
function veli(){if(!velo)return;velo.clearLayers();var ids=VISTI.concat(LUCE&&VISTI.indexOf(LUCE)<0?[LUCE]:[]);ids.forEach(function(i){var x=V.D.id[i],q=posto(i),si=i===LUCE;if(!q||SEGNI[i]||!x.q&&!si)return;
    icona(q,'<span class="velo '+x.t+(si?" brilla":"")+(pt(q).y<60?" giu":"")+'">'+V.tg(V.guida(x))+(si?'<b style="margin-left:'+lato(pt(q).x,x.n,pt(q).y)+'px">'+e(x.n)+"</b>":"")+"</span>",x.n,function(){V.az.scheda(i)},si?1500:-100,velo)});
  document.querySelectorAll("#elenco [data-su]").forEach(function(b){b.classList.toggle("acceso",b.dataset.su===LUCE)})}
function fuoriVista(id){var q=posto(id);if(!q)return false;var z=pt(q),W=carta.getSize();return z.x<24||z.y<24||z.x>W.x-60&&z.y<150||z.x>W.x-24||z.y>W.y-54-(V.sotto||0)}
function spegni(){if(!LUCE)return;var k=SEGNI[LUCE]&&SEGNI[LUCE].getElement();LUCE="";if(k)k.firstElementChild.classList.remove("qui","brilla");veli()}
/* a elenco fermo si aggiornano i punti sfumati; la cartina si riquadra solo quando cambia il filtro, mai mentre si scorre (Stefano 26/12: niente scatti) */
var fp=0;function fraPoco(){clearTimeout(fp);fp=setTimeout(function(){if(!carta||!V.G||document.body.classList.contains("grande"))return;var T={};tappeOra(V.G[V.q]).forEach(function(k){T[k.id]=1});
    var ids=V.riquadri().map(function(b){return b.dataset.su}).filter(function(i){return !T[i]&&V.D.id[i]&&V.D.id[i].q}),d=V.zona(),nuovo=d!==DOVE;if(!nuovo&&ids.join()===VISTI.join())return;
    VISTI=ids;DOVE=d;if(nuovo)MANO=false;if(nuovo&&!MANO&&(ids.some(fuoriVista)||!ids.length))cornice(ids.concat(LUCE||[]),true);else veli()},180)}
V.guarda=fraPoco;V.riquadra=function(){if(!MANO)cornice(VISTI.concat(LUCE||[]),true)};
addEventListener("scroll",function(x){if(x.target.classList&&x.target.classList.contains("lista"))fraPoco()},{passive:true,capture:true});
V.az.luce=function(id){var x=V.D.id[id];if(!x)return;spegni();LUCE=id;MANO=false;if(!posto(id)){veli();return V.detto(t("Di questo non sappiamo il punto sulla mappa"))}if(!x.q)V.detto(t("Il posto preciso non lo sappiamo: sulla mappa vedi il centro di {c}",{c:x.c}));
  if(fuoriVista(id))cornice(VISTI.concat(id),true);else cartellini()};
document.addEventListener("click",function(x){var b=x.target.closest&&x.target.closest("#elenco [data-su]");if(b&&!x.target.closest("a,button,summary,input"))V.az.luce(b.dataset.su)});
function mappa(){var g=V.G[V.q];if(!carta){carta=L.map("carta",{zoomControl:false,scrollWheelZoom:false,zoomSnap:.25,markerZoomAnimation:true});L.control.zoom({position:"topright"}).addTo(carta);L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,updateWhenZooming:false,keepBuffer:3,attribution:'© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>'}).addTo(carta);carta.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
    sotto=L.layerGroup().addTo(carta);velo=L.layerGroup().addTo(carta);strati=L.layerGroup().addTo(carta);carta.setView(V.O.base,14,{animate:false});carta.on("zoomend moveend",mossa);if(window.ResizeObserver){var ro;new ResizeObserver(function(){clearTimeout(ro);ro=setTimeout(function(){carta.invalidateSize({animate:false});if(MANO)cartellini();else cornice(VISTI)},60)}).observe($("#carta"))}
    /* chi ingrandisce o sposta a mano comanda: la cartina non si muove più da sola finché non si passa a un'altra parte della pagina */
    var cc=$("#carta"),mano=function(){MANO=true};carta.on("dragstart dblclick",mano);cc.addEventListener("touchstart",function(x){if(x.touches.length>1)mano()},{passive:true});cc.addEventListener("wheel",function(){if(carta.scrollWheelZoom.enabled())mano()},{passive:true});$(".leaflet-control-zoom").addEventListener("click",function(x){mano();var q=LUCE&&posto(LUCE),b=x.target.closest("a");if(!q||!b)return;x.preventDefault();x.stopPropagation();carta.setView(q,carta.getZoom()+(/zoom-in/.test(b.className)?1:-1))},true);
    carta.on("click",function(){if(V.foglio.si())V.az.grande(true)})}
  var chi=(V.intero?"tutto":"")+V.q+"|"+tappeOra(g).map(function(k){return k.id}).join();if(V.q!==ultimoQ){ultimoQ=V.q;LUCE="";VISTI=[];DOVE=""}if(chi!==ultimoG){ultimoG=chi;ORA="";MANO=false;cornice(VISTI)}else cartellini();striscia();fraPoco()}
/* tutto il giorno dentro la mappa, col margine per i cartellini */
function cornice(altri,piano){var la=largo();if(la!==null&&V.intera.quadra(carta,la<0?null:la,V.sotto))return cartellini();var g=V.G[V.q],q=tappeOra(g).filter(function(k){return k.q&&(k.cibo!=="Cena"||$("#carta").clientHeight>330&&(g.modo==="a"||M.km(V.O.base,k.q)<4))}).map(function(k){return k.q}).concat(g.linea||[],g.rit||[]),b=$("#carta").clientHeight>330;
  altri.forEach(function(i){var z=posto(i);if(z)q.push(z)});var an=!!piano&&!matchMedia("(prefers-reduced-motion:reduce)").matches;
  if(q.length>1)carta.fitBounds(L.latLngBounds(q),{paddingTopLeft:b?[70,60]:[46,30],paddingBottomRight:b?[70,(V.sotto?44:80)+(V.sotto||0)]:[60,50],maxZoom:18,animate:an});else carta.setView(q[0]||V.O.base,15,{animate:an});cartellini()}
function evidenzia(id,vai){if(id===ORA&&!vai)return;ORA=id;for(var k in SEGNI){var x=SEGNI[k].getElement();if(x){x.firstElementChild.classList.toggle("qui",k===id||k===LUCE);SEGNI[k].setZIndexOffset(k===id?1000:500)}}document.querySelectorAll("#striscia .tp").forEach(function(b){var si=b.firstElementChild.dataset.v===id;b.classList.toggle("qui",si);if(si&&vai)b.scrollIntoView({block:"nearest",inline:"center",behavior:"smooth"})})}
/* mappa grande: tutto lo schermo, con la striscia delle tappe sotto */
function striscia(){$("#striscia").innerHTML=tappeOra(V.G[V.q]).map(function(k){return '<div class="tp" style="--c:'+COL[V.q]+'"><button data-az="punta" data-v="'+e(k.id)+'" style="--c:'+COL[V.q]+'"><i class="n'+(k.n?"":" logo")+'">'+segno(k)+"</i><span><b>"+M.hhmm(k.a)+"</b> "+(k.cibo?t(k.cibo)+": ":"")+e(k.x.n)+"</span></button>"+V.via(k.x)+"</div>"}).join("")}
V.az.punta=function(id){spegni();evidenzia(id,true);var x=V.D.id[id];if(x&&x.q)carta.panTo(x.q,{animate:!matchMedia("(prefers-reduced-motion:reduce)").matches})};
V.az.grande=function(si){if(V.foglio.si())return V.foglio.grande(si);var c=document.body.classList;if(si===true)c.add("grande");else c.toggle("grande");var g=c.contains("grande"),k=$("#ingr");MANO=false;k.lastChild.textContent=t(g?"Chiudi mappa":"Ingrandisci");k.setAttribute("aria-pressed",g);if(g)carta.scrollWheelZoom.enable();else carta.scrollWheelZoom.disable()};
document.addEventListener("keydown",function(x){if(x.key==="Escape"&&document.body.classList.contains("grande")&&!document.querySelector("dialog[open]"))V.az.grande()});

/* ---- i piatti tipici: una scheda a parte (Stefano 26/12), mai legati a un ristorante. Prima quelli della città, poi i dintorni, poi il resto della provincia ---- */
var PORTATE=[["","Tutti"],["Antipasto","Antipasti"],["Primo","Primi"],["Secondo","Secondi"],["Piatto unico","Piatti unici"],["Dolce","Dolci"],["Pane e lievitati","Pane"]],PORT="",pia=null,PCHI="",PL=[];
V.piatti=function(){var O=V.O,k=O.nome+O.pv;if(k===PCHI)return PL;var dove={};V.IDX.comuni.forEach(function(c){dove[c[0]+"|"+c[1]]=[c[3],c[4]]});
  PL=V.D.p.map(function(p){var q=dove[p.c+"|"+p.pv],km=p.c===O.nome&&p.pv===O.pv?0:q?M.km(O.base,q):null;return {p:p,km:km,z:km===0?0:km!==null&&km<=25?1:p.pv===O.pv?2:9}}).filter(function(x){return x.z<9}).sort(function(a,b){return a.z-b.z||(a.km===null?999:a.km)-(b.km===null?999:b.km)||b.p.curato-a.p.curato||a.p.n.localeCompare(b.p.n)});PCHI=k;PORT="";return PL};
function tastoPiatti(){return '<button class="tastopiatti" data-az="piatti">'+V.sig("dishes")+"<span><b>"+t("Piatti tipici")+"</b><small>"+t("{n} da cercare qui",{n:V.piatti().length})+"</small></span></button>"}
function piatto(x){var p=x.p,m=(p.ric||[]).filter(Boolean);return '<article class="pt"><h4>'+e(p.n)+'</h4><div class="meta">'+e(t((PORTATE.filter(function(z){return z[0]===p.portata})[0]||[])[0]||p.portata))+(p.c&&x.km!==0?", "+e(p.c)+(x.km?" "+t("a {d}",{d:V.dist(x.km)}):""):"")+"</div>"+(p.desc&&!V.EN?"<p>"+e(p.desc)+"</p>":"")+(p.vino?'<div class="bere"><b>'+t("Da bere")+"</b> "+e(p.vino)+"</div>":"")+'<div class="pie"><a href="'+V.pagDis(p)+'" target="_blank" rel="noopener" aria-label="'+e(t("La ricetta")+": "+p.n)+'">'+t("La ricetta")+"</a>"+m.map(function(y){return "<i>"+e(y==="PAT"?t("Prodotto tradizionale"):y)+"</i>"}).join("")+"</div></article>"}
function schedaPiatti(){var L=V.piatti(),l=L.filter(function(x){return !PORT||x.p.portata===PORT}),c=e(V.O.nome);
  return '<div class="ptop">'+tondo("chiudipiatti","","togli",t("Chiudi"))+V.firma("dishes","",t("Dalla guida delle ricette"))+'<h2 id="pt-t">'+t("Piatti tipici da cercare")+"</h2><p>"+t("Tienili a mente quando apri un menu: sono i piatti di {c} e dei dintorni.",{c:c})+'</p></div><div class="pfiltri">'+PORTATE.map(function(z){var n=z[0]?L.filter(function(x){return x.p.portata===z[0]}).length:L.length;return n?'<button data-az="portata" data-v="'+z[0]+'" aria-pressed="'+(PORT===z[0])+'">'+V.ico("pt"+z[0])+"<b>"+t(z[1])+"</b> <small>"+n+"</small></button>":""}).join("")+'</div><div class="pcorpo">'+
    [t("Di {c}",{c:c}),t("Nei dintorni"),t("Nel resto della provincia")].map(function(n,z){var g=l.filter(function(x){return x.z===z});return g.length?"<section><h3>"+n+'</h3><div class="pgriglia">'+g.map(piatto).join("")+"</div></section>":""}).join("")+'<p class="aiuto">'+t("Sono i piatti del posto, non il menu di un ristorante: chiedi al locale se li fa.")+"</p></div>"}
V.az.piatti=function(){if(rie.open)rie.close();if(!pia){pia=document.body.appendChild(document.createElement("dialog"));pia.id="piatti";pia.setAttribute("aria-labelledby","pt-t");pia.appendChild(document.createElement("div"));pia.addEventListener("click",function(x){if(x.target===pia)pia.close()})}pia.firstElementChild.innerHTML=schedaPiatti();if(!pia.open)pia.showModal();pia.firstElementChild.scrollTop=0};
V.az.portata=function(v){PORT=v;var b=pia.querySelector(".pfiltri").scrollLeft;pia.firstElementChild.innerHTML=schedaPiatti();pia.querySelector(".pfiltri").scrollLeft=b;pia.firstElementChild.scrollTop=0;pia.querySelector('.pfiltri [aria-pressed="true"]').focus({preventScroll:true})};
V.az.chiudipiatti=function(){pia.close()};

/* ---- il riepilogo: tutto il viaggio in una pagina sola, giorno per giorno, dall'alto in basso come si fa ---- */
var rie=$("#riepilogo"),vg=V.az.giorno;
rie.addEventListener("click",function(x){if(x.target===rie)rie.close()});
V.az.riepilogo=function(){rie.firstElementChild.innerHTML=riepilogo();if(!rie.open)rie.showModal();V.accendiRiepilogo();rie.firstElementChild.scrollTop=0};
V.az.chiudirie=function(){rie.close()};
V.az.sullamappa=function(i){rie.close();if(+i!==V.q||V.intero)vg(i);V.az.grande(true)};
V.az.modifica=function(i){rie.close();document.body.classList.contains("grande")&&V.az.grande();V.az.giorno(i)};
V.az.stampa=function(){var d=$("#carta-stampa")||document.body.appendChild(Object.assign(document.createElement("div"),{id:"carta-stampa"}));d.innerHTML=riepilogo();if(rie.open)rie.close();setTimeout(function(){print()},60)};
function riepilogo(){var O=V.O,tf=V.fotoTutte();/* in alto, sempre in vista, il ritorno al viaggio con le sue parole (Stefano 30/12/2026 22:34: «un bottone in alto che dica torna alla progettazione, deve fare la funzione della X») */return '<div class="tornap"><button data-az="chiudirie"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg><span>'+t("Torna alla progettazione")+'</span></button></div><h2 id="rie-t">'+e(V.titolo(O.nome))+'</h2><p class="quando">'+(V.G.length>1?t("Dal {a} al {b}",{a:V.data(V.G[0].giorno,1),b:V.data(V.G[V.G.length-1].giorno,1)})+", "+t("{n} giorni",{n:V.G.length}):V.data(V.G[0].giorno))+"</p>"+(V.manca||[]).map(function(x){return '<div class="avv">'+e(x)+"</div>"}).join("")+
  /* la scaletta: una colonna per giorno, solo l'essenziale; storie e foto stanno nel libretto, subito sotto (Stefano 31/12/2026: «molto più sintetico, se no diventa un doppione del libretto») */'<div class="scal'+(V.G.length===4||V.G.length===2?" pari":"")+'">'+
  V.G.map(function(g,i){var T=tappeOra(g),sp=V.sposta(i,true);return '<section class="rg" style="--c:'+COL[i]+'"><h3><b>'+t("Giorno {n}",{n:i+1})+"</b>"+V.data(g.giorno,1)+"</h3>"+(sp?'<p class="spo">'+e(sp)+"</p>":"")+(T.length?"<ol>"+
    T.map(function(k){var st=k.r&&k.r.chiuso?"<em>"+t("Chiuso quel giorno")+"</em>":k.x.t==="evento"&&k.x.tipo==="v"&&(!/\d/.test(k.x.ora)||M.giorniEvento(k.x,g.giorno)!==2)?"<em>"+t("Giorno e ora da confermare sul sito")+"</em>":k.cibo?"<small>"+t(k.cibo)+"</small>":k.x.t==="luogo"?"<small>"+V.minuti(k.b-k.a)+(k.x.gratis?", "+t("gratis"):"")+"</small>":"<small>"+e(V.genere(k.x))+"</small>";return '<li><button data-az="scheda" data-v="'+e(k.id)+'"><time>'+M.hhmm(k.a)+"</time><span><b>"+e(k.x.n)+"</b>"+st+"</span></button></li>"}).join("")+"</ol>":sp?"":'<p class="tot">'+t("Ancora vuoto: aggiungi i luoghi.")+"</p>")+(g.righe.length>1?'<p class="tot">'+V.tempi(g)+"</p>":"")+
    '<div class="az"><button data-az="sullamappa" data-v="'+i+'">'+t("Percorso")+'</button><button data-az="modifica" data-v="'+i+'">'+t("Modifica")+"</button>"+(g.righe.length?'<a href="'+V.gmaps(g)+'" target="_blank" rel="noopener" aria-label="Google Maps">Maps</a>':"")+"</div></section>"}).join("")+"</div>"+V.invitoLibretto()+tf+V.cartaRiepilogo()+
  (V.piatti().length?tastoPiatti():"")+V.guide("strette")+''+V.tondiIA()+'<div class="fondo"><button class="pieno" data-az="condividi">'+t("Condividi il viaggio")+'</button><button class="vuoto" data-az="stampa">'+t("Stampa")+"</button></div>"}
function guscio(){$("#main").innerHTML='<div class="piano"><div id="titolo"></div><section class="fisso" aria-label="'+t("Mappa e giorni")+'"><div class="giorni" id="giorni"></div><div class="tela"><div class="mappa" id="carta"></div>'+(V.piatti().length?'<button id="piattimappa" data-az="piatti" aria-label="'+t("Piatti tipici da cercare")+'" title="'+t("Piatti tipici da cercare")+'">'+V.tg("dishes")+"</button>":"")+'<div class="suimappa"><button id="ingr" data-az="grande" aria-pressed="false"><svg viewBox="0 0 24 24"><path d="M9 4H4v5M15 4h5v5M9 20H4v-5M15 20h5v-5"/></svg><span>'+t("Ingrandisci")+'</span></button></div></div><div class="striscia" id="striscia"></div><div class="barra" id="barra"></div></section><div class="elenco" id="elenco"></div></div>';carta=null;ultimoG=""}

var dopo=0;V.vista=function(perche){pill();if(perche==="dintorni")return V.filtra(V.scheda);
  if(fg.open)fg.close();var g=V.G[V.q],O=V.O;
  if(!$("#carta")||perche==="nuovo")guscio()
  $("#giorni").innerHTML='<div class="linguette" role="tablist">'+(V.lontano()?'<button role="tab" data-az="intero" aria-selected="'+V.intero+'" style="--c:#174f3a"><b>'+t("Tutto")+"</b><small>"+t("il viaggio")+"</small></button>":(V.intero=false,""))+V.G.map(function(x,i){return '<button role="tab" data-az="giorno" data-v="'+i+'" aria-selected="'+(i===V.q&&!V.intero)+'" style="--c:'+COL[i]+'"><b>'+t("Giorno {n}",{n:i+1})+"</b><small>"+V.data(x.giorno,1)+"</small></button>"}).join("")+"</div>"+'<div class="nuovo"><button data-az="tologiorno" aria-label="'+t("Togli questo giorno")+'" title="'+t("Togli questo giorno")+'"'+(V.G.length<2?" disabled":"")+"><b>−</b></button><small>"+t("giorno")+'</small><button data-az="piugiorno" aria-label="'+t("Aggiungi un giorno")+'" title="'+t("Aggiungi un giorno")+'"'+(V.G.length>=V.MAXG?" disabled":"")+"><b>+</b></button></div>";
  var gs=$("#giorni [aria-selected=true]");if(gs){var gb=$("#giorni");if(gs.offsetLeft-gb.offsetLeft<gb.scrollLeft+30||gs.offsetLeft-gb.offsetLeft+gs.offsetWidth>gb.scrollLeft+gb.clientWidth-30)gb.scrollLeft=gs.offsetLeft-gb.offsetLeft-(gb.clientWidth-gs.offsetWidth)/2}
  document.body.classList.toggle("intero",V.intero);$("#barra").innerHTML=V.intero?'<span></span><a href="'+V.gmapsIntero()+'" target="_blank" rel="noopener">'+t("Apri in Google Maps")+"</a>":"<span>"+(largo()===null?V.tempi(g):"")+"</span>"+(g.righe.length?'<a href="'+V.gmaps(g)+'" target="_blank" rel="noopener">'+t("Apri in Google Maps")+"</a>":"");
  tappeOra(g);document.body.classList.add("inviaggio");$("#titolo").innerHTML="<h1>"+e(V.titolo(O.nome))+"</h1>";
  V.elenco(perche,V.guide("strette")+'<p class="nota">'+t("I tempi di visita sono stime. Gli orari vengono dai gestori, dal Ministero della Cultura e da OpenStreetMap e possono cambiare: dove non vedi «Aperto» non li conosciamo. Controlla prima di partire.")+" "+t("Dati del {d}.",{d:V.EN?V.IDX.agg:V.IDX.agg.split("-").reverse().join("/")})+' <a href="https://www.openstreetmap.org/fixthemap" target="_blank" rel="noopener">'+t("Segnala un errore della mappa")+"</a></p>");
  /* prima l'elenco, che è quello che si è toccato; la cartina nel fotogramma dopo */
  if(carta){cancelAnimationFrame(dopo);dopo=requestAnimationFrame(function(){dopo=requestAnimationFrame(mappa)})}else mappa();if(rie.open){rie.firstElementChild.innerHTML=riepilogo();V.accendiRiepilogo()}if(sch.open){if(V.aperta&&V.D.id[V.aperta]){var sy=sch.firstElementChild.scrollTop;sch.firstElementChild.innerHTML=scheda(V.aperta);sch.firstElementChild.scrollTop=sy}else sch.close()}
  if(perche==="nuovo")scrollTo(0,0);if(V.intero)setTimeout(V.pesaLuoghi,perche==="nuovo"?600:0)};
V.az.vai=function(){if(V.intero)V.az.giorno(V.q);if(document.body.classList.contains("grande"))V.az.grande();V.aggiungi()};
document.title=t("Organizza il viaggio")+" · Ach's Places";document.querySelectorAll("[data-t]").forEach(function(x){x.textContent=t(x.textContent)});
(function(){var b=$("#lingua"),n=V.EN?"it":"en";b.textContent=n.toUpperCase();b.lang=n;b.title=V.EN?"Versione italiana":"English version";b.onclick=function(x){x.preventDefault();try{localStorage.setItem("lang",n)}catch(y){}location.href=location.pathname+"?lang="+n+location.hash}})();
/* senza un viaggio nell'indirizzo si comincia da «Imposta il viaggio» (Stefano 26/12/2026) */
V.avvia(function(){location.replace(V.IMPOSTA+location.search)});
})();
