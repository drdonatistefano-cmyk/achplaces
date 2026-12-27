/* Le foto del viaggio (Stefano 26/12/2026). Due posti:
   1) tasto «Foto» nella riga aperta, accanto a «Togli»: fino a 10 foto di quel posto, la nostra per prima e le altre da Wikimedia Commons,
      cercate solo quando si tocca il tasto («direi la 4»); non le ha guardate nessuno, e la pagina lo dice;
   2) nel riepilogo, sotto ogni giorno, le foto di tutte le tappe in file giustificate, e in cima il tasto che le apre tutte
      («tutte le foto dell'itinerario… sulla sintesi dell'itinerario… in modo molto ordinato»).
   Ogni foto toccata si apre a schermo intero e si scorre di lato, col suo autore. Si carica prima di elenco.js e vista.js. */
(function(){"use strict";
var e=V.esc,M=V.M,t=V.t,APERTA="",ALTRE={},LISTA=[],RIGA=[],TUTTE=[],vis=null,MASSIMO=10;
var IC='<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5"/><circle cx="8.500" cy="10" r="1.600"/><path d="m4 17 5-4.500 3.500 3 3.500-4 4.500 5"/></svg>';
function voce(x,k){var f=V.foto(x);return {id:x.id,n:x.n,x:x,f:f?f.grande:"",mini:f?f.mini:"",cred:f?f.credito:"",pag:f?f.pagina:"",ora:k?k.ora:"",num:k?k.num:"",g:k?k.g:-1}}
function img(src,mini,alt,pigra){return '<img src="'+e(src)+'"'+(mini?' data-mini="'+e(mini)+'"':"")+' alt="'+e(alt)+'"'+(pigra?' loading="lazy"':"")+' decoding="async" referrerpolicy="no-referrer-when-downgrade">'}
function cred(v){return v.cred?'<a class="fcred" href="'+V.web(v.pag)+'" target="_blank" rel="noopener">'+t("Foto")+": "+e(v.cred)+"</a>":""}
function commons(x){return "https://commons.wikimedia.org/w/index.php?ns6=1&search="+encodeURIComponent(x.n+" "+x.c)}
function misura(u,px){return u.replace(/\/960px-/,"/"+px+"px-")}

/* ---- 1. la riga aperta ---- */
V.fotoTasto=function(x){return '<button class="fpt" data-az="foto" data-v="'+e(x.id)+'" aria-pressed="'+(APERTA===x.id)+'">'+IC+(V.EN?"Photos":"Foto")+"</button>"};
V.fotoRiga=function(x){if(APERTA!==x.id)return "";var l=ALTRE[x.id];if(!l)return '<p class="fpdice" role="status">'+t("Cerco le foto…")+"</p>";
  RIGA=l;var nostre=V.foto(x)?1:0;
  if(!l.length)return '<div class="fpno">'+V.tg("places")+"<span>"+t(l.rotto?"Le foto non arrivano: riprova fra poco.":"Di questo posto non abbiamo ancora una foto.")+'</span><a href="'+e(commons(x))+'" target="_blank" rel="noopener">'+t("Cerca su Wikimedia Commons")+"</a></div>";
  return '<div class="fpst">'+l.map(function(v,i){return '<button data-az="fotoriga" data-v="'+i+'" aria-label="'+e(t("Apri la foto {n} di {m}",{n:i+1,m:l.length}))+'">'+img(misura(v.f,500),v.mini,"")+"</button>"}).join("")+"</div>"+(l.length>nostre?'<p class="fpdice">'+t(nostre?"Dalla seconda: Wikimedia Commons, non controllate":"Da Wikimedia Commons, non controllate da noi")+"</p>":"")};
V.az.foto=function(id){var x=V.D.id[id],era=APERTA;APERTA=era===id?"":id;if(era&&era!==id)V.rigaRifatta(era);V.rigaRifatta(id);
  if(APERTA&&!ALTRE[id])cerca(x).then(function(l){if(!l.rotto||l.length)ALTRE[id]=l;else{ALTRE[id]=l;setTimeout(function(){delete ALTRE[id]},15000)}if(APERTA===id)V.rigaRifatta(id)})};
V.az.fotoriga=function(i){LISTA=RIGA;apri(+i)};
/* Commons: prima nome e comune; se non c'è niente, per scavi e natura le foto scattate lì (punto vero) o il solo nome proprio (Norchia).
   Per chiese, palazzi e musei il nome senza il comune porterebbe foto di un'altra città: ci si ferma. */
var NO=/^(di|del|dello|della|dei|degli|delle|de|la|le|lo|il|i|gli|e|a|al|alla|in|da|san|santa|sant|santo|area|sito|centro|storico)$/i,TIPO=/^(necropoli|rupestre|rupestri|etrusca|etrusco|etrusche|archeologico|archeologica|romano|romana|antica|antico|tomba|tombe|scavi|resti|riserva|naturale|parco|regionale|lago|sentiero|cascata|cascate)$/i,
  CITTA=/chies|basilic|duomo|cattedral|santuari|muse|palazz|villa|torre|teatr|piazz|port[ai]\b|pont[ei]\b|convent|monaster|abbazi|castell|rocca|pinacotec|galleri|bibliotec|centro storico|borgo|mercat|fontan|pieve|cappell|oratori|giardin/i,SCARTI=/\b(map|mappa|pianta|plan|stemma|logo|coat of arms|cartolina|locator)\b/i;
function parole(x){return x.n.replace(/[–,(].*$/,"").replace(/(^|\s)[A-Za-z]{1,5}['’]/g," ").replace(/[^A-Za-zÀ-ÿ ]/g," ").split(/\s+/).filter(function(p){return p&&!NO.test(p)})}
function chiedi(q){var c=new AbortController(),z=setTimeout(function(){c.abort()},9000);
  return fetch("https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&generator=search&gsrnamespace=6&gsrlimit=20&gsrsearch="+encodeURIComponent(q+" filetype:bitmap")+"&prop=imageinfo&iiprop=url%7Cextmetadata%7Cmime%7Csize&iiurlwidth=960&iiextmetadatafilter=Artist%7CLicenseShortName",{signal:c.signal}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){clearTimeout(z);if(j.error)throw 0;var p=j.query&&j.query.pages||{};return Object.keys(p).map(function(k){return p[k]}).sort(function(a,b){return a.index-b.index})})}
function cerca(x){var w=parole(x),io=voce(x),l=io.f?[io]:[],prima=l.length,propri=w.filter(function(p){return !TIPO.test(p)}),passi=[];
  function metti(P){P.forEach(function(y){var i=y.imageinfo&&y.imageinfo[0];if(!i||i.mime!=="image/jpeg"||i.width<1000||SCARTI.test(y.title||"")||l.length>=MASSIMO||l.some(function(v){return v.pag===i.descriptionurl}))return;var m=i.extmetadata||{},d=document.createElement("template");d.innerHTML=(m.Artist||{}).value||"";
    l.push({id:x.id,n:x.n,x:x,f:i.thumburl,mini:"",cred:((d.content.textContent||"").replace(/\s+/g," ").trim().slice(0,40)||t("autore sulla pagina"))+", "+((m.LicenseShortName||{}).value||""),pag:i.descriptionurl,ora:"",num:"",g:-1})})}
  if(w.length||/^centro storico/i.test(x.n))passi.push((w.join(" ")||"centro storico")+" "+x.c);
  if(!CITTA.test(x.n)){if(x.vero&&x.q)passi.push("nearcoord:250m,"+x.q[0]+","+x.q[1]);if(propri.length)passi.push('"'+propri.join(" ")+'"')}
  function passo(k){if(k>=passi.length||l.length>prima)return Promise.resolve(l);return chiedi(passi[k]).then(function(P){metti(P);return passo(k+1)})}
  return passo(0).catch(function(){l.rotto=1;return l})}

/* ---- 2. il riepilogo ---- */
/* file giustificate: al massimo tre per fila, e nessuna fila lasciata a metà (4 = 2+2, 5 = 3+2, 7 = 3+2+2) */
function file(n){var r=Math.ceil(n/3),f=[],i;for(i=0;i<r;i++)f.push(Math.floor(n/r)+(i<n%r?1:0));return f}
function tutte(){var r=[];V.G.forEach(function(g,i){var n=0;g.righe.forEach(function(k){if(k.x.t!=="luogo")return;n++;var v=voce(k.x,{ora:M.hhmm(k.a),num:n,g:i});if(v.f)r.push(v)})});return r}
V.fotoTutte=function(){TUTTE=tutte();return TUTTE.length>1?'<button class="ftutte" data-az="fototutte" data-v="0">'+IC+"<span>"+t("Tutte le foto dell'itinerario")+"</span><b>"+TUTTE.length+"</b></button>":""};
V.fotoGiorno=function(i){var l=[],k=0,h="";TUTTE.forEach(function(v,j){if(v.g===i)l.push([v,j])});if(!l.length)return "";
  file(l.length).forEach(function(n){for(var j=0;j<n;j++,k++)h+='<button data-az="fototutte" data-v="'+l[k][1]+'" style="grid-column:span '+12/n+'" aria-label="'+e(l[k][0].num+", "+l[k][0].n)+'">'+img(l[k][0].f,l[k][0].mini,"",true)+'<i class="n">'+l[k][0].num+"</i></button>"});
  return '<div class="fgiorno">'+h+"</div>"};
V.az.fototutte=function(i){TUTTE=tutte();LISTA=TUTTE;if(LISTA.length)apri(Math.min(+i,LISTA.length-1))};

/* ---- lo schermo intero: uno scatto per foto, col dito, con le frecce o dalle miniature ---- */
function sotto(v){var g=v.g>=0?'<span class="fquando" style="--c:'+V.COL[v.g]+'"><i class="n">'+v.num+"</i><b>"+v.ora+"</b> "+(V.G.length>1?t("Giorno {n}",{n:v.g+1})+", ":"")+V.data(V.G[v.g].giorno,1)+"</span>":"";return "<figcaption>"+g+"<strong>"+e(v.n)+"</strong>"+cred(v)+"</figcaption>"}
function apri(i){if(!vis){vis=document.body.appendChild(document.createElement("dialog"));vis.id="fotone";vis.setAttribute("aria-label",V.EN?"Photos":"Foto");
    vis.addEventListener("keydown",function(k){if(k.key==="ArrowRight"||k.key==="ArrowLeft"){k.preventDefault();k.stopPropagation();vai(qui()+(k.key==="ArrowRight"?1:-1),true)}})}
  vis.innerHTML='<div class="fcima"><span id="fn" aria-live="polite"></span><button class="tondo" data-az="fotochiudi" aria-label="'+t("Chiudi")+'"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div><div class="fgiro">'+
    LISTA.map(function(v,j){return "<figure>"+img(v.f,v.mini,v.n,Math.abs(j-i)>1)+sotto(v)+"</figure>"}).join("")+"</div>"+(LISTA.length>1?'<div class="fmini">'+LISTA.map(function(v,j){return '<button data-az="fotovai" data-v="'+j+'" aria-label="'+e(t("Foto {n} di {m}",{n:j+1,m:LISTA.length})+": "+v.n)+'">'+img(v.mini||misura(v.f,250),"","",true)+"</button>"}).join("")+"</div>":"");
  if(!vis.open)vis.showModal();vis.querySelector(".fgiro").addEventListener("scroll",segna,{passive:true});vai(i);segna()}
function qui(){var g=vis.querySelector(".fgiro");return Math.round(g.scrollLeft/(g.clientWidth||1))}
function vai(i,liscio){var g=vis.querySelector(".fgiro");g.scrollTo({left:Math.max(0,Math.min(LISTA.length-1,i))*g.clientWidth,behavior:liscio&&!matchMedia("(prefers-reduced-motion:reduce)").matches?"smooth":"instant"})}
function segna(){var i=qui(),x=LISTA.length>1?t("{n} di {m}",{n:i+1,m:LISTA.length}):"",o=vis.querySelector("#fn");if(o.textContent!==x)o.textContent=x;
  [].forEach.call(vis.querySelectorAll(".fmini button"),function(b,j){var si=i===j,era=b.getAttribute("aria-current")==="true";if(si===era)return;b.setAttribute("aria-current",si);if(si){var p=b.parentNode;p.scrollLeft=b.offsetLeft-p.clientWidth/2+27}})}
addEventListener("resize",function(){if(vis&&vis.open){var g=vis.querySelector(".fgiro"),b=vis.querySelector('.fmini [aria-current="true"]');if(b)g.scrollTo({left:+b.dataset.v*g.clientWidth,behavior:"instant"})}});
V.az.fotovai=function(i){vai(+i,true)};V.az.fotochiudi=function(){vis.close()};
/* una foto che non si apre toglie il suo riquadro dalla striscia, invece di lasciarlo vuoto */
document.addEventListener("error",function(x){var i=x.target;if(i.tagName!=="IMG"||i.dataset.mini&&i.src.indexOf(i.dataset.mini.slice(6))<0)return;var b=i.closest(".fpst button,.fmini button");if(b&&!i.dataset.mini)b.hidden=true},true);
})();
