/* Le frecce delle file che scorrono (Stefano 30/12/2026 22:30: «Gratis e le icone a destra non sono cliccabili, occorre una barra per scorrere o qualcosa di simile»; 22:31 i luoghi scelti).
   Solo col mouse: sul telefono si scorre col dito. Una freccia compare da una parte solo se da quella parte c'è altro. La usano il viaggio e «Imposta». */
(function(){"use strict";
var CHI=".ff,.pfiltri,.striscia,.giorni,.fila,[data-sc]",EN=document.documentElement.lang==="en"||/[?&]lang=en/.test(location.search),TUTTE=[],FATTI=new WeakMap(),att=0;
if(!matchMedia("(hover:hover) and (pointer:fine)").matches)return;
var st=document.createElement("style");st.textContent=".frec{position:absolute;z-index:4;display:grid;place-items:center;width:36px;height:36px;padding:0;border:1px solid #d5ded8;border-radius:50%;background:#fff;color:#174f3a;box-shadow:0 2px 10px rgba(10,20,14,.2);cursor:pointer}.frec:hover{background:#174f3a;color:#fff}.frec[hidden]{display:none}.frec svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}@media print{.frec{display:none}}";document.head.appendChild(st);
function freccia(x,v){var b=document.createElement("button");b.type="button";b.className="frec";b.hidden=true;b.setAttribute("aria-label",EN?v<0?"Scroll back":"Scroll on":v<0?"Scorri indietro":"Scorri avanti");b.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+(v<0?"M15 5l-7 7 7 7":"M9 5l7 7-7 7")+'"/></svg>';
  b.onclick=function(e){e.stopPropagation();e.preventDefault();x.scrollBy({left:v*Math.max(120,x.clientWidth*.75),behavior:"smooth"})};x.parentNode.insertBefore(b,x.nextSibling);return b}
function posa(x){var f=FATTI.get(x);if(!f)return;var W=x.clientWidth,oltre=x.scrollWidth-W,s=x.scrollLeft,si=W>60&&oltre>6&&getComputedStyle(x).overflowX!=="visible";
  /* all'altezza delle foto o delle icone, non delle scritte sotto */var fisso=x.querySelector(".nuovo"),k=x.querySelector("i.lf,button>i,button"),y=x.offsetTop+x.clientHeight/2-18;if(k&&x.matches(".fila,.ff,.pfiltri")&&k.offsetHeight){var a=k.getBoundingClientRect(),b=x.getBoundingClientRect();y=x.offsetTop+a.top-b.top+a.height/2-18}
  [[0,si&&s>4,x.offsetLeft+2],[1,si&&s<oltre-4,x.offsetLeft+W-38-(fisso?fisso.offsetWidth+8:0)]].forEach(function(z){var q=f[z[0]];q.hidden=!z[1];if(z[1]){q.style.left=z[2]+"px";q.style.top=y+"px"}})}
function giro(){att=0;TUTTE=TUTTE.filter(function(x){if(x.isConnected)return true;(FATTI.get(x)||[]).forEach(function(b){b.remove()});return false});
  document.querySelectorAll(CHI).forEach(function(x){var f=FATTI.get(x);if(!f||!f[0].isConnected){if(x.scrollWidth-x.clientWidth<=6)return;var nuovo=!f;FATTI.set(x,[freccia(x,-1),freccia(x,1)]);if(nuovo){TUTTE.push(x);x.addEventListener("scroll",function(){posa(x)},{passive:true});
      /* la voce accesa si vede intera anche quando la fila è appena stata ridisegnata */var p=x.matches(".ff,.pfiltri")&&x.querySelector("[aria-pressed=true]");if(p){var a=p.getBoundingClientRect(),b=x.getBoundingClientRect();if(a.right>b.right-40||a.left<b.left+40)x.scrollLeft+=a.left-b.left-(b.width-a.width)/2}}}posa(x)})}
function poi(){if(!att)att=setTimeout(giro,60)}
new MutationObserver(function(l){if(l.some(function(m){return !(m.target.closest&&m.target.closest(".leaflet-container"))}))poi()}).observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:["open","class"]});
addEventListener("resize",poi);addEventListener("load",poi);poi();
})();
