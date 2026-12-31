/* il custode (Stefano 31/12/2026: «gira la rotella e non va», «non vorrei che qualche utente rimanesse bloccato»): se la pagina non si apre entro
   dieci secondi, o un file non arriva, si dice che cosa succede e c'è «Riprova». Sta dentro la pagina perché i file esterni sono proprio ciò che può mancare. Lo mette versioni.py da sorgenti/viaggio/custode.js */
(function(){var D=document,R=D.documentElement,T0=Date.now(),err=0,P,en=/[?&]lang=en\b/.test(location.search);
try{if(!/[?&]lang=/.test(location.search))en=localStorage.getItem("lang")==="en"}catch(e){}
/*@@RETE@@*/
function pronta(){var m=D.querySelector("main"),d=D.querySelector("dialog[open]");return !!d&&(d.innerText||"").trim().length>20||!/\bdritto\b/.test(R.className)&&!!m&&(m.innerText||"").trim().length>200}
function pannello(){var t=err?(en?["The page did not load","Check your connection and try again."]:["La pagina non si è caricata","Controlla la rete e riprova."]):(en?["The connection is slow","Wait a little longer, or try again."]:["La rete è lenta","Aspetta ancora un momento, oppure riprova."]);
  if(!P){P=D.createElement("div");P.id="custode";P.setAttribute("role","alert");P.style.cssText="position:fixed;left:0;right:0;top:0;bottom:0;z-index:99999;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:24px;text-align:center;background:#f3f8f5;color:#17231d;font:400 17px/1.45 Testo,-apple-system,sans-serif";
    P.innerHTML='<b style="font:700 24px/1.2 Titoli,-apple-system,sans-serif"></b><p style="margin:8px 0 22px;color:#56635c"></p><button type="button" style="min-height:50px;padding:0 34px;border:0;border-radius:99px;background:#1f6b4f;color:#fff;font:600 17px/1 Testo,-apple-system,sans-serif;cursor:pointer">'+(en?"Try again":"Riprova")+'</button><a href="'+(/\/imposta\//.test(location.pathname)?"../../":"../")+'scorri/" style="display:inline-flex;align-items:center;min-height:48px;margin-top:8px;color:#1f6b4f;font-weight:600;text-decoration:none">'+(en?"Back to the guide":"Torna alla guida")+"</a>";
    P.querySelector("button").onclick=function(){location.reload()};
    /* un foglio di stile che non arriva tiene bianca la pagina: si lascia andare */
    [].forEach.call(D.querySelectorAll('link[rel="stylesheet"]'),function(l){if(!l.sheet)l.remove()});R.appendChild(P)}
  P.querySelector("b").textContent=t[0];P.querySelector("p").textContent=t[1]}
function guarda(){if(pronta()){if(P)P.remove();clearInterval(Z);window.CUSTODE=1;return}var s=Date.now()-T0;if(err&&Date.now()-err>1500||s>10000)pannello()}
function guasto(){if(!err)err=Date.now()}
window.guasto=guasto;var Z=setInterval(guarda,400);
addEventListener("error",function(e){var x=e.target;if(x===window||x&&(x.tagName==="SCRIPT"&&x.src.indexOf(location.origin)===0||x.tagName==="LINK"&&x.rel==="stylesheet"))guasto()},true);
addEventListener("unhandledrejection",guasto)})()
