/* Tutto il viaggio sulla cartina (Stefano 30/12/2026 20:39: «se le location sono lontane tu le devi rappresentare sulla cartina … andrebbe visto il viaggio nella sua interezza e poi
   spezzettato di giorno in giorno, questo solo quando ci si muove sulla cartina, se invece stiamo nella stessa zona allora va bene esattamente come è in questo momento»).
   Vale solo per i viaggi con uno spostamento lungo (S.tr, da «Imposta»): una linguetta «Tutto» prima dei giorni, la cartina coi giorni numerati e la strada fra l'uno e l'altro, la stessa in cima al riepilogo. */
(function(){"use strict";
var $=V.$,e=V.esc,M=V.M,t=V.t,COL=V.COL,STRADE={};
/* la stessa soglia della domanda in «Imposta»: tre ore di auto in tutto, un traghetto o un giorno di solo spostamento */
V.lontano=function(){return !!(V.S.tr&&+V.S.g>1&&(V.S.tr.some(function(r){return r&&(r.v||r.nave)})||V.S.tr.reduce(function(s,r){return s+(r?r.a:0)},0)>=180))};
V.intero=false;V.az.intero=function(){V.intero=true;V.vista("giorno")};
var luoghi=function(g){return g.righe.filter(function(r){return r.x.t==="luogo"}).map(function(r){return r.x})};
/* le fermate: i giorni che hanno luoghi; quelli vicini fra loro (25 km) fanno una fermata sola */
function fermate(){var F=[];V.G.forEach(function(g,i){var l=luoghi(g),fuori=[];if(!l.length)return;/* una tappa a più di 25 km dalla base di quel giorno è una gita: ha il suo punto e il suo ramo */var bb=V.O.basi&&V.O.basi[i],b0=bb&&l.some(function(x){return M.km(x.q,bb.base)<=25})?bb.base:l[0].q,qui=l.filter(function(x){return M.km(x.q,b0)<=25});fuori=l.filter(function(x){return qui.indexOf(x)<0});l=qui;var u=F[F.length-1],q=[l.reduce(function(s,x){return s+x.q[0]},0)/l.length,l.reduce(function(s,x){return s+x.q[1]},0)/l.length];
    if(u&&M.km(u.q,q)<25){u.giorni.push(i);u.l=u.l.concat(l);u.gite=u.gite.concat(fuori.map(function(x){return {x:x,g:i}}));u.fine=l[l.length-1].q;return}
    var nave=false;for(var j=i;j>=0&&(j===i||!luoghi(V.G[j]).length);j--)if(V.S.tr[j]&&V.S.tr[j].nave)nave=true;F.push({q:q,giorni:[i],l:l,ini:l[0].q,fine:l[l.length-1].q,gite:fuori.map(function(x){return {x:x,g:i}}),nave:nave})});return F}
function nomi(l,m){var n=l.map(function(x){return x.n.split(/ [–(]/)[0]});return n.slice(0,m).join(", ")+(n.length>m?" +"+(n.length-m):"")}
/* finché non arriva la strada vera, un arco leggero: si vede che è un collegamento, non un percorso */
function arco(a,b){var r=[],mx=(a[0]+b[0])/2+(b[1]-a[1])*.14,my=(a[1]+b[1])/2-(b[0]-a[0])*.14;for(var i=0;i<=24;i++){var s=i/24,u=1-s;r.push([u*u*a[0]+2*u*s*mx+s*s*b[0],u*u*a[1]+2*u*s*my+s*s*b[1]])}return r}
function strada(a,b,poi){var k="car/route/v1/driving/"+[a,b].map(function(q){return q[1].toFixed(4)+","+q[0].toFixed(4)}).join(";")+"?overview=simplified&geometries=geojson",s=STRADE[k];if(s&&s.l)return s.l;
  if(!s)s=STRADE[k]={a:V.osrm(k).then(function(r){s.l=r.geometry.coordinates.map(function(c){return [c[1],c[0]]})}).catch(function(){})};s.a.then(function(){if(s.l)poi()});return null}
/* per la Sardegna la strada automatica passa dalla Corsica e dalla Francia: qui si va al porto, si attraversa e si riparte. La rotta è un esempio possibile, e lo si dice */
var ROTTE=[[[40.92,9.51],[44.41,8.91],0],[[40.92,9.51],[43.55,10.30],0],[[40.92,9.51],[42.09,11.79],0],[[39.21,9.11],[42.09,11.79],0],[[39.21,9.11],[40.84,14.27],0],[[39.21,9.11],[38.13,13.37],1]],sarda=function(q){return q[0]>38.8&&q[0]<41.35&&q[1]>8.05&&q[1]<9.9},sicula=function(q){return q[0]<38.35&&q[1]<15.62};
/* i pezzi di un collegamento: [linea, vera, mare] */
function pezzi(a,b,poi){var di=function(p,q){var v=strada(p,q,poi);return [v||arco(p,q),!!v,false]};if(sarda(a)===sarda(b))return [di(a,b)];var s=sarda(a)?a:b,c=sarda(a)?b:a,m=null;ROTTE.forEach(function(z){if(z[2]!==(sicula(c)?1:0))return;var d=M.km(s,z[0])+M.km(z[1],c);if(!m||d<m.d)m={d:d,z:z}});var x=[di(s,m.z[0]),[arco(m.z[0],m.z[1]),true,true],di(m.z[1],c)];return sarda(a)?x:x.reverse()}
var pen=null;function largo(n){if(!pen){pen=document.createElement("canvas").getContext("2d")}pen.font="600 13px Testo, sans-serif";return pen.measureText(n).width}
/* disegna su una cartina qualsiasi; tocca = che cosa fa il tocco su una fermata; solo = le due fermate di un giorno di spostamento */
function disegna(carta,st,tocca,solo){if(!carta||!carta._loaded)return;st.clearLayers();var F=fermate(),vivo=function(){return carta._loaded&&carta.hasLayer(st)},Z=carta.getSize();if(solo!=null)F=F.filter(function(f,i){var d=F.map(function(x){return x.giorni[0]});return f.giorni[f.giorni.length-1]<solo&&!(F[i+1]&&F[i+1].giorni[0]<solo)||f.giorni[0]>solo&&!(F[i-1]&&F[i-1].giorni[0]>solo)});
  F.forEach(function(f,i){if(!i)return;var p=F[i-1],c=COL[f.giorni[0]];pezzi(p.fine,f.ini,function(){if(vivo())disegna(carta,st,tocca,solo)}).forEach(function(z){var v=z[1];L.polyline(z[0],{color:"#fff",weight:v?8:6,opacity:.9,interactive:false}).addTo(st);L.polyline(z[0],{color:c,weight:v?4.5:3,opacity:v?1:.85,dashArray:z[2]||!v?"2 9":null,lineCap:"round",interactive:false}).addTo(st)})});
  if(solo==null)F.forEach(function(f){f.gite.forEach(function(z){var v=strada(f.fine,z.x.q,function(){if(vivo())disegna(carta,st,tocca,solo)}),l=v||arco(f.fine,z.x.q);L.polyline(l,{color:"#fff",weight:v?7:6,opacity:.9,interactive:false}).addTo(st);L.polyline(l,{color:COL[z.g],weight:v?3.5:3,opacity:.85,dashArray:v?null:"2 9",lineCap:"round",interactive:false}).addTo(st)})});
  F=punti(F,solo);
  /* i cartellini: a destra del punto, o dove non coprono un altro */
  var P=F.map(function(f){return carta.latLngToContainerPoint(f.q)}),R=P.map(function(p){return [p.x-17,p.y-17,p.x+17,p.y+17]}),B=F.map(function(f){var n=nomi(f.l,2),w=largo(n)+20;return {n:n,W:Math.min(178,Math.ceil(w)+1),H:w>178?52:36,z:"dx",r:null}});
  /* si riprova più volte: il posto di un nome dipende da quello degli altri */
  for(var giro=0;giro<4;giro++)B.forEach(function(y,i){var p=P[i],W=y.W,H=y.H,b=null;[["dx",p.x+21,p.y-H/2],["sx",p.x-21-W,p.y-H/2],["giu",p.x-W/2,p.y+20],["su",p.x-W/2,p.y-20-H]].forEach(function(z,k){var r=[z[1],z[2],z[1]+W,z[2]+H],c=k*.1;R.concat(B.map(function(o){return o.r})).forEach(function(o,j){if(!o||j===i||j===i+R.length)return;var x=Math.min(r[2],o[2])-Math.max(r[0],o[0]),v=Math.min(r[3],o[3])-Math.max(r[1],o[1]);if(x>-2&&v>-2)c+=2+Math.max(0,x)*Math.max(0,v)/900});if(r[0]<4||r[2]>Z.x-4)c+=6;if(r[1]<4||r[3]>Z.y-4)c+=3;if(!b||c<b.c)b={c:c,z:z[0],r:r}});y.z=b.z;y.r=b.r});
  F.forEach(function(f,i){var b=B[i],n=b.n,W=b.W;
    var g=f.giorni,et=g.length>1?(g[0]+1)+"-"+(g[g.length-1]+1):g[0]+1,ti=t(g.length>1?"Giorni {n}":"Giorno {n}",{n:et})+": "+f.l.map(function(x){return x.n}).join(", ");
    L.marker(f.q,{title:ti,alt:ti,keyboard:!!tocca,interactive:!!tocca,zIndexOffset:400,icon:L.divIcon({className:"segno",iconSize:null,html:'<span class="ferma '+b.z+'" style="--c:'+COL[g[0]]+";--w:"+Math.round(W)+'px"><i>'+et+"</i><b>"+e(n)+"</b></span>"})}).addTo(st).on("click",function(){if(tocca)tocca(g[0])})})}
/* tutti i punti da segnare: le fermate e le gite */
function punti(F,solo){return solo!=null?F:F.reduce(function(a,f){return a.concat([f],f.gite.map(function(z){return {q:z.x.q,giorni:[z.g],l:[z.x]}}))},[])}
function quadra(carta,solo,sotto,an){var q=[],F=fermate();F.forEach(function(f,i){if(solo==null||f.giorni[f.giorni.length-1]<solo&&!(F[i+1]&&F[i+1].giorni[0]<solo)||f.giorni[0]>solo&&!(F[i-1]&&F[i-1].giorni[0]>solo)){q.push(f.q);if(solo==null)f.gite.forEach(function(z){q.push(z.x.q)})}});if(q.length<2)return false;var z=carta.getSize(),c=z.y>345;
  carta.fitBounds(L.latLngBounds(q),{paddingTopLeft:[Math.min(70,z.x*.16),c?62:34],paddingBottomRight:[Math.min(110,z.x*.26),(c?44:30)+(sotto||0)],maxZoom:11,animate:!!an});return true}
V.intera={disegna:disegna,quadra:quadra,fermate:fermate};
/* l'elenco: un giorno per riga, con lo spostamento detto a parole; toccandolo si apre il giorno */
V.elencoIntero=function(){var tot=(V.S.tr||[]).reduce(function(s,r,i){return r&&!(i&&r.v&&V.S.tr[i-1]&&V.S.tr[i-1].v&&V.S.tr[i-1].s===r.s)?[s[0]+r.k,s[1]+r.a,s[2]||r.nave]:s},[0,0,false]);
  return '<p class="guida">'+t("{n} giorni, circa {k} km e {o} ore di auto",{n:V.G.length,k:Math.round(tot[0]/10)*10,o:Math.max(1,Math.round(tot[1]/60))})+(tot[2]?t(", più il traghetto"):"")+". "+(tot[2]?t("Sulla cartina il traghetto segue una rotta possibile.")+" ":"")+t("Tocca un giorno per vederlo da vicino.")+"</p>"+V.G.map(function(g,i){var l=luoghi(g),s=V.sposta(i),f=l.filter(function(x){return V.foto(x)})[0];
    return '<button class="gint" data-az="giorno" data-v="'+i+'" style="--c:'+COL[i]+'"><i>'+(i+1)+"</i><span><small>"+V.data(g.giorno,1)+"</small>"+(l.length?"<b>"+e(l.map(function(x){return x.n}).join(", "))+"</b>":"<b>"+t("In viaggio")+"</b>")+(s?"<em>"+e(s)+"</em>":"")+(g.pranzo||g.cena||g.sera.length?"<small>"+e([g.pranzo&&t("Pranzo")+": "+g.pranzo.n,g.cena&&t("Cena")+": "+g.cena.n].concat(g.sera.map(function(x){return t("Sera")+": "+x.n})).filter(Boolean).join(" · "))+"</small>":"")+"</span>"+(f?V.img(f,"",true):"")+"</button>"}).join("")};
V.gmapsIntero=function(){return M.mappe(punti(fermate()).map(function(f){return f.l[0].q}),"a")};
/* la stessa cartina in cima al riepilogo: ferma, un tocco la apre grande */
var piccola=null;
V.cartaRiepilogo=function(){return V.lontano()?'<div class="rmappa"><div id="rmappa" aria-hidden="true"></div><button data-az="apriintero">'+t("Vedi tutto il viaggio sulla cartina")+"</button></div>":""};
V.accendiRiepilogo=function(){var d=document.querySelector("#riepilogo #rmappa");if(piccola){piccola.remove();piccola=null}if(!d||!window.L)return;
  var c=piccola=L.map(d,{zoomControl:false,dragging:false,touchZoom:false,scrollWheelZoom:false,doubleClickZoom:false,boxZoom:false,keyboard:false,zoomSnap:.25,zoomAnimation:false,fadeAnimation:false});L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:19,attribution:'© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>'}).addTo(c);c.attributionControl.setPrefix(false);
  if(!quadra(c))c.setView(V.O.base,8);disegna(c,L.layerGroup().addTo(c),null);d.onclick=function(x){if(!x.target.closest("a"))V.az.apriintero()}};
V.az.apriintero=function(){V.az.chiudirie();V.az.intero()};
})();
