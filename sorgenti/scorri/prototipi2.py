"""Seconda serie di prototipi della pagina iniziale (Stefano 31/12/2026: «nessuna… qualcosa di consultabile con un link»). Solo sul ramo claude/places-prototipi.
Una pagina sola, scorri/prova.html, con i numeri in basso per passare da un disegno all'altro: cambia solo lo stile, i dati e i tasti sono quelli della guida.
uso: python3 sorgenti/scorri/prototipi2.py"""
import re, pathlib
R = pathlib.Path(__file__).resolve().parents[2] / "scorri"
s = (R / "index.html").read_text(encoding="utf-8")
G = "html:not(.medio):not(.fitto) "
P = G + "#vista>.elenco-pag"; V = P + " .voce"
MED, MAC = "@media (min-width:700px)", "@media (min-width:1100px)"
LATI = "max(40px,calc(50vw - 710px))"
COM = """@font-face{font-family:Titoli;src:url(../font/space-grotesk-500.woff2) format("woff2");font-weight:500;font-display:swap}
.voce h4 .apri{font-weight:500!important}.nconta{font-weight:500!important}
.voce .vcuore::before,.voce a.vfoto::before{background:rgba(16,28,21,.24)!important;-webkit-backdrop-filter:blur(9px);backdrop-filter:blur(9px)}
html.fitto .voce .vcuore::before,html.fitto .voce a.vfoto::before{-webkit-backdrop-filter:none;backdrop-filter:none}
.voce .vcuore svg,.voce a.vfoto svg{width:19px!important;height:19px!important;stroke-width:1.5!important}
.chiedi{padding-right:6px!important}.chiedi span{display:none!important}
#prove{position:fixed;z-index:30;left:50%;transform:translateX(-50%);bottom:calc(var(--basso) + env(safe-area-inset-bottom) + 12px);display:flex;gap:2px;padding:5px;border-radius:27px;background:#fff;box-shadow:0 4px 24px rgba(16,30,22,.24)}
#prove button{min-width:42px;height:44px;padding:0 8px;border-radius:22px;font:600 15px var(--sans);color:var(--ink)}#prove button[aria-pressed=true]{background:var(--ink);color:#fff}
@media (max-width:1099px){body.confav #prove{bottom:calc(var(--basso) + env(safe-area-inset-bottom) + 70px)}}@media (min-width:1100px){#prove{bottom:22px}}body.inmappa #prove,body.inscorri #prove{display:none}
"""
CHIARE = """#sezioni button .bub,#sezioni button.ric .bub{background:none!important;border:1px solid var(--line);color:var(--ink)!important}#sezioni button .bub .isv{stroke-width:1.35!important}
#sezioni .bl{font-weight:400!important}#sezioni button.on .bl{font-weight:600!important}
#sezioni button.on .bub,#sezioni button.ric.on .bub{background:color-mix(in srgb,var(--cc) 12%,#fff)!important;color:var(--cc)!important;border-color:var(--cc)}
#sezioni button:hover:not(.on) .bub{background:#fff!important;border-color:var(--ink)}
"""
RIGA = """#sezioni{gap:22px!important;padding:8px 20px 4px!important;justify-content:safe center!important}
#sezioni button{flex:0 0 auto!important;width:auto!important;min-width:0!important;max-width:none!important;padding:0!important;min-height:44px;flex-direction:row!important;align-items:center;gap:7px!important}
#sezioni button .bub,#sezioni button.on .bub,#sezioni button.ric .bub,#sezioni button:hover:not(.on) .bub{width:20px!important;height:20px!important;margin:0!important;background:none!important;border:0!important;color:var(--cc)!important}#sezioni button .bub .isv{width:19px!important;height:19px!important;stroke-width:1.5!important}
#sezioni .bl{font-size:14.5px!important;font-weight:400!important;white-space:nowrap!important;display:block!important}#sezioni button.on .bl{font-weight:600!important;box-shadow:0 1.5px 0 var(--ink)}
"""
C = {}
# 1 · QUADRERIA: ogni foto come una stampa incorniciata, su fondo avorio
C[1] = "Quadreria", CHIARE + f"""
:root{{--bg:#faf8f3}}#strum>button,nav.basso button{{background:none!important}}@media (min-width:1100px){{nav.basso{{background:none!important}}}}header,.riga1,#strum,#filtri,.sezioni{{background:#faf8f3!important}}.pagina{{background:#faf8f3!important}}#sezioni button .bub{{background:#fff!important}}
.attivi{{background:#faf8f3!important;box-shadow:0 -40px 0 0 #faf8f3,0 1px 0 0 var(--line)!important}}
{P}{{column-gap:12px!important;row-gap:12px!important}}#vista>.elenco-pag::before{{margin-bottom:-12px!important}}
{V}{{background:#fff!important;padding:9px 9px 15px!important;box-shadow:0 0 0 1px #ece7db,0 6px 18px rgba(74,60,30,.05)!important;border-radius:3px!important}}
{V} .cop{{border-radius:1px!important;aspect-ratio:1/1.12!important}}{V} .corpo{{padding:13px 4px 0!important;text-align:center}}{V} h4 .apri,{V} .vcom{{text-align:center}}
{V} .vl{{margin-top:3px;font-size:12.5px!important;letter-spacing:.02em}}{V} .vd{{display:none}}
{MED}{{{P}{{column-gap:20px!important;row-gap:22px!important}}#vista>.elenco-pag::before{{margin-bottom:-22px!important}}{V}{{padding:14px 14px 22px!important}}{V} .corpo{{padding-top:18px!important}}{V} .vl{{font-size:14px!important}}}}
{MAC}{{{P}{{column-gap:28px!important;row-gap:30px!important}}#vista>.elenco-pag::before{{margin-bottom:-30px!important}}}}
"""
# 2 · VETRO: il nome su una targhetta di vetro dentro la foto
C[2] = "Vetro", RIGA + f"""
{P}{{column-gap:10px!important;row-gap:10px!important}}#vista>.elenco-pag::before{{margin-bottom:-10px!important}}
{V}{{position:relative}}{V} .cop{{aspect-ratio:3/4.3!important;border-radius:24px!important}}
{V} .corpo{{position:absolute;z-index:2;left:7px;right:7px;bottom:7px;padding:9px 12px 10px!important;border-radius:18px;background:rgba(255,255,255,.8);-webkit-backdrop-filter:blur(16px) saturate(1.5);backdrop-filter:blur(16px) saturate(1.5)}}
{V} h4{{font-size:15.5px!important}}{V} .vl{{font-size:13px!important;color:#3d4842!important}}{V} .vd{{display:none}}
{MED}{{{P}{{column-gap:16px!important;row-gap:16px!important}}#vista>.elenco-pag::before{{margin-bottom:-16px!important}}{V} .corpo{{left:10px;right:10px;bottom:10px;padding:12px 16px 13px!important}}{V} h4{{font-size:17.5px!important}}}}
"""
# 3 · BENVENUTO: una domanda grande e leggera, categorie a tessere, foto orizzontali
C[3] = "Benvenuto", f"""
#sezioni{{gap:9px!important;padding:8px 14px 6px!important}}
#sezioni button{{flex:0 0 98px!important;width:98px!important;min-width:0!important;height:80px;align-items:flex-start!important;justify-content:space-between!important;padding:11px 10px 10px!important;border-radius:16px;background:color-mix(in srgb,var(--cc) 8%,#fff)!important}}
#sezioni button .bub,#sezioni button.ric .bub,#sezioni button.on .bub,#sezioni button:hover:not(.on) .bub{{width:24px!important;height:24px!important;margin:0!important;background:none!important;color:var(--cc)!important}}#sezioni button .bub .isv{{width:24px!important;height:24px!important;stroke-width:1.4!important}}
#sezioni .bl{{flex:none;min-height:0!important;max-width:100%;font-size:13px!important;font-weight:600!important;text-align:left!important;color:var(--ink);white-space:normal!important;line-height:1.15!important;overflow:visible!important;display:block!important}}
#sezioni button.on{{background:color-mix(in srgb,var(--cc) 20%,#fff)!important}}
#vista>.elenco-pag:not(:has(>.attivi))::before{{content:"Dove ti porta l’Italia?";height:auto!important;padding:calc(var(--h1) + 20px) 0 0;margin-bottom:-8px!important;font:500 33px/1.08 Titoli,sans-serif;letter-spacing:-.035em;color:var(--ink)}}
{V} .cop{{aspect-ratio:1/1!important;border-radius:20px!important}}{V} .vd{{display:none}}
{MED}{{{V} .cop{{aspect-ratio:3/2.1!important}}#vista>.elenco-pag:not(:has(>.attivi))::before{{font-size:54px;padding-top:calc(var(--h1) + 30px);text-align:center;margin-bottom:4px!important}}#sezioni button{{flex:0 1 112px!important;width:112px!important;height:88px}}#sezioni .bl{{font-size:13.5px!important}}}}
{MAC}{{{P}{{grid-template-columns:repeat(4,minmax(0,1fr))!important}}#sezioni .bl{{font-size:14px!important}}}}
"""
# 4 · INDICE: righe sottili, angoli netti, nome e comune sulla stessa riga
C[4] = "Indice", RIGA + f"""
#strum .forme{{border-radius:4px}}#strum .forme button{{border-radius:3px!important}}
{P}{{column-gap:16px!important;row-gap:26px!important}}#vista>.elenco-pag::before{{margin-bottom:-26px!important}}
{V}{{display:flex!important;flex-direction:column!important;border-top:1px solid var(--ink)!important;padding-top:9px!important}}
{V} .corpo{{order:0;padding:0 0 11px!important;min-height:66px}}{V} .cop{{order:1;border-radius:0!important;aspect-ratio:4/4.6!important}}
{V} h4{{font-size:16.5px!important}}{V} .vl{{font-size:13px!important}}{V} .vd{{display:none}}
{MED}{{{P}{{column-gap:26px!important;row-gap:44px!important}}#vista>.elenco-pag::before{{margin-bottom:-44px!important}}{V} .corpo{{min-height:78px}}{V} h4{{font-size:21px!important}}{V} .vl{{font-size:14.5px!important}}}}
{MAC}{{{P}{{grid-template-columns:repeat(4,minmax(0,1fr))!important}}}}
"""
# 5 · PASSEGGIATA: colonne sfalsate, foto di altezze diverse, tanta aria
C[5] = "Passeggiata", CHIARE + f"""
{P}{{column-gap:18px!important;row-gap:34px!important;align-items:start}}#vista>.elenco-pag::before{{margin-bottom:-34px!important}}
{V} .cop{{border-radius:14px!important;aspect-ratio:3/4!important}}{V} .vd{{display:none}}{V} h4{{font-size:16.5px!important}}
@media (max-width:699px){{{V}[data-i]:nth-of-type(even){{transform:translateY(46px)!important}}{V}:nth-of-type(4n+1) .cop,{V}:nth-of-type(4n+4) .cop{{aspect-ratio:3/4.3!important}}{V}:nth-of-type(4n+2) .cop,{V}:nth-of-type(4n+3) .cop{{aspect-ratio:3/3.7!important}}}}
{MED}{{{P}{{column-gap:34px!important;row-gap:54px!important}}#vista>.elenco-pag::before{{margin-bottom:-54px!important}}{V} h4{{font-size:20px!important}}}}
@media (min-width:700px) and (max-width:1099px){{{V}:nth-of-type(3n+2){{transform:translateY(60px)!important}}}}
{MAC}{{{P}{{grid-template-columns:repeat(4,minmax(0,1fr))!important;column-gap:52px!important;padding-left:max(64px,calc(50vw - 640px))!important;padding-right:max(64px,calc(50vw - 640px))!important}}{V}:nth-of-type(even){{transform:translateY(70px)!important}}}}
{P}>.altri,{P}>.piede{{margin-top:80px!important}}
"""
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
stili = "<style>%s</style>" % COM + "".join('<style data-prova="%d" media="not all">%s</style>' % (n, c[1]) for n, c in C.items())
SCELTA = """<script>/* il disegno scelto, prima che la pagina si veda */function PROVA(n){document.querySelectorAll("style[data-prova]").forEach(function(x){x.media=x.dataset.prova==n?"all":"not all"});document.querySelectorAll("#prove button").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.n==n)});try{localStorage.setItem("ach-prova",n)}catch(e){}
var h=document.querySelector("header");if(h){document.documentElement.style.setProperty("--alto",h.offsetHeight+"px");var p=document.querySelector("#vista>.pagina");if(p)p.scrollTop=0}}
var PN=(/[?&]n=([1-5])/.exec(location.search)||[])[1];try{PN=PN||localStorage.getItem("ach-prova")}catch(e){}PROVA(PN||1)</script>"""
sub("</head>", '<meta name="robots" content="noindex">' + stili + SCELTA + "\n</head>")
sub('<div class="favz" id="favz">', '<div id="prove" role="group" aria-label="Prototipi">' + "".join('<button data-n="%d" title="%s" onclick="PROVA(%d)">%d</button>' % (n, c[0], n, n) for n, c in C.items()) + '</div><script>PROVA(PN||1)</script><div class="favz" id="favz">')
s = s.replace('sizes="(max-width:699px) 30vw, (max-width:1099px) 31vw, 270px"', 'sizes="(max-width:699px) 46vw, 320px"')
(R / "prova.html").write_text(s, encoding="utf-8"); print("ok")
