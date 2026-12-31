/* un dato della guida che non risponde in 12 secondi si richiede una volta; poi è un errore, mai un'attesa senza fine */
(function(){var F=window.fetch;if(F&&window.AbortController)window.fetch=function(u,o){if(typeof u!=="string"||/^https?:/.test(u)||o&&o.signal)return F.apply(this,arguments);
  var una=function(x){var c=new AbortController(),z=setTimeout(function(){c.abort()},12000),k={};for(var i in x)k[i]=x[i];k.signal=c.signal;return F(u,k).then(function(r){clearTimeout(z);return r},function(e){clearTimeout(z);throw e})};
  return una(o||{}).catch(function(){return una({cache:"reload"})})};})();
