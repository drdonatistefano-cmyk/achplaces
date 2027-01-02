/* Muoversi nel viaggio (Stefano 1/1/2027 15:40: «non so come tornare al riepilogo, non so come tornare alla mappa … devi mettere qualche bottone in più che
   consente di ritornare sempre alla visualizzazione precedente»).
   1) in basso ci sono sempre Mappa, Tappe e Riepilogo, con acceso il posto dove sei; 2) ogni scheda ha in alto il ritorno con scritto dove porta, e gli altri due posti;
   3) il tasto Indietro del telefono chiude la finestra aperta, invece di uscire dal viaggio. Si carica dopo vista.js. */
(function(){"use strict";
var D=document,t=V.t,A=V.az,NOMI={m:"Torna alla mappa",e:"Torna alle tappe",r:"Torna al riepilogo"},DA="e";
var IC={dietro:'<path d="M15 5l-7 7 7 7"/>',m:'<path d="M9 4.500 3.500 7v12.500L9 17l6 2.500 5.500-2.500V4.500L15 7 9 4.500zM9 4.500V17M15 7v12.500"/>',r:'<rect x="4.500" y="3.500" width="15" height="17" rx="2.500"/><path d="M8.500 8.500h7M8.500 12h7M8.500 15.500h4"/>'};
function ic(k){return '<svg viewBox="0 0 24 24" aria-hidden="true">'+IC[k]+"</svg>"}
function grande(){return V.foglio.si()?V.foglio.pos()===0:D.body.classList.contains("grande")}
function aperto(id){var d=D.getElementById(id);return !!d&&d.open}
function chiudiTutto(){[].slice.call(D.querySelectorAll("dialog[open]")).reverse().forEach(function(d){d.close()});V.aperta=""}
/* da dove si è aperta la scheda: dal riepilogo, da un segno della mappa o dall'elenco */
V.daDove=function(b){DA=aperto("riepilogo")?"r":b&&b.closest&&b.closest("#elenco")?"e":"m"};
/* in mezzo, le foto: quelle di Google su quel posto, o su Google Maps per un ristorante (Stefano 2/1/2027 14:55) */
V.ritorno=function(x){return '<div class="torna2"><button class="ind" data-az="chiudi">'+ic("dietro")+"<span>"+t(NOMI[DA])+"</span></button>"+(x?V.fotoTesta(x):"")+(DA==="m"?"":'<button class="alt" data-az="vmappa">'+ic("m")+"<span>"+t("Mappa")+"</span></button>")+(DA==="r"?"":'<button class="alt" data-az="riepilogo">'+ic("r")+"<span>"+t("Riepilogo")+"</span></button>")+"</div>"};
A.vmappa=function(){chiudiTutto();if(!grande())A.grande(true);barra()};
A.vtappe=function(){chiudiTutto();if(grande()&&!V.foglio.si())A.grande(false);A.filtro("giorno");barra()};
/* il posto di questa scheda sulla mappa, acceso e col suo nome */
A.sullamia=function(id){A.vmappa();setTimeout(function(){A.luce(id)},340)};
function barra(){var g=grande();[["vmappa",g],["vtappe",!g]].forEach(function(z){var b=D.querySelector('nav.basso [data-az="'+z[0]+'"]');if(!b)return;b.classList.toggle("on",z[1]);if(z[1])b.setAttribute("aria-current","true");else b.removeAttribute("aria-current")})}
V.barra=barra;new MutationObserver(barra).observe(D.body,{attributes:true,attributeFilter:["class"]});addEventListener("resize",barra);barra();
/* ---- Indietro: con una finestra aperta c'è una voce in più nella cronologia, e tornarci la chiude ---- */
var voce=false,miei=false,fuori=false,pila=[],vero=HTMLDialogElement.prototype.showModal;
function aperte(){pila=pila.filter(function(d){return d.open&&d.isConnected});return pila}
function metti(){if(!voce){history.pushState({finestra:1},"",location.href);voce=true}}
/* l'indirizzo è il viaggio: quello di adesso vale anche dopo essere tornati alla voce di prima */
function tieni(h){V.zitto=true;if(location.hash!==h)history.replaceState(null,"",h);clearTimeout(tieni.z);tieni.z=setTimeout(function(){V.zitto=false},250)}
var ORA=location.hash,rs=history.replaceState;history.replaceState=function(a,b,u){var r=rs.apply(history,arguments);ORA=location.hash;return r};
HTMLDialogElement.prototype.showModal=function(){vero.call(this);if(D.activeElement&&D.activeElement.matches('[data-az^="chiudi"]')){this.tabIndex=-1;this.focus({preventScroll:true})}pila=aperte().filter(function(d){return d!==this},this).concat(this);metti()};
addEventListener("beforeunload",function(){fuori=true;setTimeout(function(){fuori=false},1500)});
D.addEventListener("close",function(){setTimeout(function(){if(voce&&!aperte().length&&!fuori){voce=false;miei=true;V.zitto=true;history.back()}},60)},true);
addEventListener("popstate",function(){var h=ORA;if(miei){miei=false;return tieni(h)}if(!voce){ORA=location.hash;return}voce=false;var l=aperte(),d=l[l.length-1];tieni(h);if(d)d.close();if(aperte().length)metti()});
})();
