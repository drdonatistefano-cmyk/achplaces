/* Le foto del viaggio (Stefano 26/12/2026). Due posti:
   1) tasto «Foto» nella riga aperta, accanto a «Togli»: apre la ricerca immagini di Google su quel posto (Stefano 27/12/2026; prima
      era una striscia di foto da Wikimedia Commons);
   2) nel riepilogo il tasto che apre tutte le foto dell'itinerario; le file di foto sotto ogni giorno non ci sono più: facevano
      del riepilogo un doppione del libretto (Stefano 31/12/2026).
   Ogni foto toccata si apre a schermo intero e si scorre di lato, col suo autore. Si carica prima di elenco.js e vista.js. */
(function(){"use strict";
var e=V.esc,M=V.M,t=V.t,LISTA=[],TUTTE=[],vis=null;
var IC='<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5"/><circle cx="8.500" cy="10" r="1.600"/><path d="m4 17 5-4.500 3.500 3 3.500-4 4.500 5"/></svg>';
function voce(x,k){var f=V.foto(x);return {id:x.id,n:x.n,x:x,f:f?f.grande:"",mini:f?f.mini:"",cred:f?f.credito:"",pag:f?f.pagina:"",ora:k?k.ora:"",num:k?k.num:"",g:k?k.g:-1}}
function img(src,mini,alt,pigra){return '<img src="'+e(src)+'"'+(mini?' data-mini="'+e(mini)+'"':"")+' alt="'+e(alt)+'"'+(pigra?' loading="lazy"':"")+' decoding="async" referrerpolicy="no-referrer-when-downgrade">'}
function cred(v){return v.cred?'<a class="fcred" href="'+V.web(v.pag)+'" target="_blank" rel="noopener">'+t("Foto")+": "+e(v.cred)+"</a>":""}
function misura(u,px){return u.replace(/\/960px-/,"/"+px+"px-")}

/* ---- 1. la riga aperta: la ricerca immagini di Google, come nella scheda della guida (solo un collegamento, nessun dato di Google) ---- */
V.fotoTasto=function(x){return '<a class="fpt" href="https://www.google.com/search?tbm=isch&amp;q='+e(encodeURIComponent(x.n+" "+x.c))+'" target="_blank" rel="noopener" aria-label="'+e((V.EN?"Photos of ":"Foto di ")+x.n)+'">'+IC+(V.EN?"Photos":"Foto")+"</a>"};

/* un ristorante si apre su Google Maps, dove ci sono le sue foto (Stefano 1/1/2027 15:40: «devono essere le foto di Google Map»): solo un collegamento */
V.fotoMaps=function(x){return '<a href="https://www.google.com/maps/search/?api=1&amp;query='+e(encodeURIComponent(x.n+", "+x.c))+'" target="_blank" rel="noopener" aria-label="'+e(t("Foto su Google Maps"))+'">'+"<i>"+IC+"</i><span>"+t("Foto")+"</span></a>"};

/* il tasto «Foto» in testa alla scheda, fra il ritorno e il riepilogo (Stefano 2/1/2027 14:55) */
V.fotoTesta=function(x){var l=x.t==="locale",q=encodeURIComponent(x.n+(l?", ":" ")+(x.t==="evento"&&x.luogo&&x.luogo!==x.c?x.luogo+" ":"")+x.c);return '<a class="fot" href="https://www.google.com/'+(l?"maps/search/?api=1&amp;query=":"search?tbm=isch&amp;q=")+e(q)+'" target="_blank" rel="noopener" aria-label="'+e((V.EN?"Photos of ":"Foto di ")+x.n)+'">'+IC+"<span>"+(V.EN?"Photos":"Foto")+"</span></a>"};
/* ---- 2. il riepilogo ---- */
function tutte(){var r=[];V.G.forEach(function(g,i){var n=0;g.righe.forEach(function(k){if(k.x.t!=="luogo")return;n++;var v=voce(k.x,{ora:M.hhmm(k.a),num:n,g:i});if(v.f)r.push(v)})});return r}
V.fotoTutte=function(){TUTTE=tutte();return TUTTE.length>1?'<button class="ftutte" data-az="fototutte" data-v="0">'+IC+"<span>"+t("Tutte le foto dell'itinerario")+"</span><b>"+TUTTE.length+"</b></button>":""};
/* le foto di un giorno stanno dietro il suo bottone (Stefano 31/12/2026 08:07): [la prima, quante sono] */
V.fotoDi=function(i){var k=0,n=0;V.G.forEach(function(g,j){g.righe.forEach(function(r){if(r.x.t==="luogo"&&V.foto(r.x)){if(j<i)k++;else if(j===i)n++}})});return [k,n]};
V.az.fototutte=function(i){TUTTE=tutte();LISTA=TUTTE;if(LISTA.length)apri(Math.min(+i,LISTA.length-1))};

/* ---- lo schermo intero: uno scatto per foto, col dito, con le frecce o dalle miniature ---- */
function sotto(v){var g=v.g>=0?'<span class="fquando" style="--c:'+V.COL[v.g]+'"><i class="n">'+v.num+"</i><b>"+v.ora+"</b> "+(V.G.length>1?t("Giorno {n}",{n:v.g+1})+", ":"")+V.data(V.G[v.g].giorno,1)+"</span>":"";return "<figcaption>"+g+"<strong>"+e(v.n)+"</strong>"+cred(v)+"</figcaption>"}
function apri(i){if(!vis){vis=document.body.appendChild(document.createElement("dialog"));vis.id="fotone";vis.setAttribute("aria-label",V.EN?"Photos":"Foto");
    vis.addEventListener("keydown",function(k){if(k.key==="ArrowRight"||k.key==="ArrowLeft"){k.preventDefault();k.stopPropagation();vai(qui()+(k.key==="ArrowRight"?1:-1),true)}})}
  vis.innerHTML='<div class="fcima"><span id="fn" aria-live="polite"></span>'+V.tastoCondividi()+'<button class="tondo" autofocus data-az="fotochiudi" aria-label="'+t("Chiudi")+'"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div><div class="fgiro">'+
    LISTA.map(function(v,j){return "<figure>"+img(v.f,v.mini,v.n,Math.abs(j-i)>1)+sotto(v)+"</figure>"}).join("")+"</div>"+(LISTA.length>1?'<div class="fmini">'+LISTA.map(function(v,j){return '<button data-az="fotovai" data-v="'+j+'" aria-label="'+e(t("Foto {n} di {m}",{n:j+1,m:LISTA.length})+": "+v.n)+'">'+img(v.mini||misura(v.f,250),"","",true)+"</button>"}).join("")+"</div>":"");
  if(!vis.open)vis.showModal();vis.querySelector(".fgiro").addEventListener("scroll",segna,{passive:true});vai(i);segna()}
function qui(){var g=vis.querySelector(".fgiro");return Math.round(g.scrollLeft/(g.clientWidth||1))}
function vai(i,liscio){var g=vis.querySelector(".fgiro");g.scrollTo({left:Math.max(0,Math.min(LISTA.length-1,i))*g.clientWidth,behavior:liscio&&!matchMedia("(prefers-reduced-motion:reduce)").matches?"smooth":"instant"})}
function segna(){var i=qui(),x=LISTA.length>1?t("{n} di {m}",{n:i+1,m:LISTA.length}):"",o=vis.querySelector("#fn");if(o.textContent!==x)o.textContent=x;
  [].forEach.call(vis.querySelectorAll(".fmini button"),function(b,j){var si=i===j,era=b.getAttribute("aria-current")==="true";if(si===era)return;b.setAttribute("aria-current",si);if(si){var p=b.parentNode;p.scrollLeft=b.offsetLeft-p.clientWidth/2+27}})}
addEventListener("resize",function(){if(vis&&vis.open){var g=vis.querySelector(".fgiro"),b=vis.querySelector('.fmini [aria-current="true"]');if(b)g.scrollTo({left:+b.dataset.v*g.clientWidth,behavior:"instant"})}});
V.az.fotovai=function(i){vai(+i,true)};V.az.fotochiudi=function(){vis.close()};
/* una foto che non si apre toglie il suo riquadro dalla striscia, invece di lasciarlo vuoto */
document.addEventListener("error",function(x){var i=x.target;if(i.tagName!=="IMG"||i.dataset.mini&&i.src.indexOf(i.dataset.mini.slice(6))<0)return;var b=i.closest(".fmini button");if(b&&!i.dataset.mini)b.hidden=true},true);
})();
