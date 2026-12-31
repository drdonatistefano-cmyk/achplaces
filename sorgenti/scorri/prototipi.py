"""Cinque prototipi della pagina iniziale dei luoghi (Stefano 31/12/2026 13:21). Solo sul ramo claude/places-prototipi: non va su main.
Parte da scorri/index.html già costruita e scrive scorri/prototipo-1.html … -5.html: stessi dati, filtri e tre visualizzazioni, cambia il disegno di «Grandi».
Le foto vere sono larghe 480 punti per i primi 42 luoghi (classe «gr») e 168 per gli altri: nessun disegno le ingrandisce oltre.
uso: python3 sorgenti/scorri/prototipi.py"""
import re, pathlib
R = pathlib.Path(__file__).resolve().parents[2] / "scorri"
BASE = (R / "index.html").read_text(encoding="utf-8")

def sub(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90]); return s.replace(a, b)

G = "html:not(.medio):not(.fitto) "           # solo «Grandi»
P = G + "#vista>.elenco-pag"
V = P + " .voce"
TEL, MED, MAC = "@media (max-width:699px)", "@media (min-width:700px)", "@media (min-width:1100px)"

# categorie: linguette di solo testo, o targhette
LING = """#sezioni{justify-content:safe center!important;gap:0!important;padding:2px 10px 0!important;border-bottom:1px solid var(--line)}
#sezioni button{flex:0 0 auto!important;width:auto!important;min-width:0!important;max-width:none!important;flex-direction:row!important;align-items:center;gap:7px!important;min-height:46px;padding:0 13px!important;position:relative}
#sezioni button .bub,#sezioni button.ric .bub,#sezioni button.on .bub,#sezioni button:hover:not(.on) .bub{width:20px!important;height:20px!important;margin:0!important;background:none!important;color:var(--cc)!important}
#sezioni button .bub .isv{width:19px!important;height:19px!important}
#sezioni .bl{font-size:14.5px!important;white-space:nowrap!important;display:block!important}
#sezioni button.on::after{content:"";position:absolute;left:13px;right:13px;bottom:-1px;height:2px;background:var(--ink)}
"""
CSS = {}
# 1 · COPERTINA: il primo luogo apre la pagina come la copertina di una rivista, poi una griglia ariosa
CSS[1] = LING + f"""
{P}{{padding-left:0!important;padding-right:0!important}}
{TEL}{{{P}{{padding:0 18px 120px!important;row-gap:30px!important}}
{V}.gr[data-i="0"]{{grid-column:1/-1;margin:0 -18px 4px!important}}
{V}.gr[data-i="0"] .cop{{aspect-ratio:1/1.06!important;border-radius:0!important}}
{V}.gr[data-i="0"] .corpo{{position:relative;width:calc(100% - 44px);margin-top:-74px;padding:20px 20px 0 18px!important;background:#fff;border-radius:0 26px 0 0}}
{V}.gr[data-i="0"] h4{{font-size:42px!important;line-height:1!important}}}}
{V}.gr[data-i="0"] h4 .apri{{line-height:1.02;letter-spacing:-.04em;padding:0 0 .14em}}
{V}.gr[data-i="0"] .vl{{margin-top:7px;font-size:16px!important;color:var(--ink)!important}}{V}.gr[data-i="0"] .vd{{font-size:16px!important}}
{V}:not([data-i="0"]) .cop{{aspect-ratio:1/1.16!important;border-radius:6px!important}}
{MED}{{{P}{{padding:0 24px 120px!important}}{V}.gr[data-i="0"]{{grid-column:1/-1;display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);align-items:end;gap:40px!important;margin-bottom:14px!important}}
{V}.gr[data-i="0"] .cop{{order:2;aspect-ratio:480/350!important;border-radius:0 0 0 90px!important}}
{V}.gr[data-i="0"] .corpo{{padding:0 0 30px!important}}{V}.gr[data-i="0"] h4{{font-size:clamp(46px,7.2vw,60px)!important;line-height:.94!important}}{V}.gr[data-i="0"] h4 .apri{{line-height:1;letter-spacing:-.05em;padding:0 0 .18em}}
{V}.gr[data-i="0"] .vl{{margin-top:4px;font-size:20px!important}}{V}.gr[data-i="0"] .vd{{font-size:18px!important;max-width:36ch}}}}
{MAC}{{{P}{{padding:0 max(40px,calc(50vw - 710px)) 100px!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;column-gap:26px!important;row-gap:40px!important}}#vista>.elenco-pag::before{{margin-bottom:-40px!important}}
{V}.gr[data-i="0"]{{margin-right:calc(-1*max(40px,calc(50vw - 710px)))!important;grid-template-columns:1fr minmax(0,560px)}}{V}.gr[data-i="0"] h4{{font-size:clamp(84px,8.6vw,128px)!important}}}}
"""
# 2 · MOSAICO: foto accostate di misure diverse, il nome sopra la foto
CSS[2] = f"""
#sezioni{{gap:7px!important;padding:4px 14px 4px!important;justify-content:safe center!important}}
#sezioni button{{flex:0 0 auto!important;width:auto!important;min-width:0!important;max-width:none!important;flex-direction:row!important;align-items:center;gap:7px!important;min-height:38px;padding:0 14px 0 10px!important;border-radius:10px;background:color-mix(in srgb,var(--cc) 9%,#fff)!important}}
#sezioni button .bub,#sezioni button.ric .bub,#sezioni button.on .bub,#sezioni button:hover:not(.on) .bub{{width:20px!important;height:20px!important;margin:0!important;background:none!important;color:var(--cc)!important}}
#sezioni button .bub .isv{{width:19px!important;height:19px!important}}#sezioni .bl{{font-size:14px!important;white-space:nowrap!important;display:block!important;color:var(--ink)}}
#sezioni button.on{{box-shadow:inset 0 0 0 1.5px var(--cc)!important}}
{P}{{padding:0 0 110px!important;gap:3px!important;grid-auto-flow:dense;grid-template-rows:var(--h1);grid-auto-rows:94px;align-content:start}}#vista>.elenco-pag::before{{margin-bottom:-3px!important}}
{P}>*:not(.voce){{grid-row:auto}}{P}{{overflow-anchor:none}}{P}::before{{grid-row:1}}{P}:has(>.attivi),{P}:has(>.alede){{grid-template-rows:var(--h1) auto}}{P}:has(>.attivi):has(>.alede){{grid-template-rows:var(--h1) auto auto}}{P}>.piede,{P}>.attivi,{P}>.alede{{margin-left:18px!important;margin-right:18px!important}}{P}>.piede{{grid-row:span 6}}
{V}{{position:relative;grid-row:span 2;contain-intrinsic-size:auto 190px}}{V}[data-m="0"].gr{{grid-column:span 2;grid-row:span 3}}{V}[data-m="1"],{V}[data-m="3"]{{grid-row:span 3}}
{V} .cop{{position:absolute!important;inset:0;height:100%;aspect-ratio:auto!important;border-radius:0!important}}
{V} .cop::after{{display:block!important;content:"";position:absolute;inset:auto 0 0;height:62%;background:linear-gradient(transparent,rgba(12,18,15,.74))!important}}
{V} .corpo{{position:absolute;z-index:2;left:0;right:0;bottom:0;padding:0 12px 11px!important;color:#fff}}
{V} h4{{color:#fff!important;font-size:16px!important}}{V} .vl{{color:rgba(255,255,255,.92)!important;font-size:13.5px!important}}{V} .vd{{display:none}}
{V}.gr[data-m="0"] h4{{font-size:27px!important}}{V}.gr[data-m="0"] .vl{{font-size:15px!important}}
{V} .vcuore::before,{V} a.vfoto::before{{background:none!important}}{V} .vcuore svg,{V} a.vfoto svg{{filter:drop-shadow(0 0 3px rgba(0,0,0,.65))}}
{MED}{{{P}{{grid-template-columns:repeat(4,minmax(0,1fr))!important;grid-auto-rows:110px}}{V}[data-m]{{grid-row:span 2}}{V}.gr[data-m="0"]{{grid-column:span 2;grid-row:span 4}}{V}.gr[data-m="5"],{V}.gr[data-m="8"]{{grid-row:span 4}}}}
{MAC}{{{P}{{grid-template-columns:repeat(auto-fill,minmax(225px,1fr))!important;grid-auto-rows:116px;padding:0 0 100px!important}}{V} .corpo{{padding:0 16px 14px!important}}{V}.gr[data-m="0"] h4{{font-size:38px!important}}{V} h4{{font-size:18px!important}}}}
"""
# 3 · SCAFFALI: una fila per tema, che scorre di lato
CSS[3] = f"""
{G}#vista>.elenco-pag.scaf{{display:block!important;padding-left:0!important;padding-right:0!important}}
{G}#vista>.elenco-pag.scaf::before{{margin:0!important}}
.scaf .ripiano{{margin:0 0 30px}}.scaf .rt{{display:flex;align-items:baseline;gap:12px;padding:6px 18px 11px}}.scaf .rt h3{{font:700 23px/1.15 var(--serif);letter-spacing:-.025em;color:var(--ink)}}
.scaf .rt button{{margin-left:auto;min-height:36px;padding:0 2px;color:var(--terra);font-size:14.5px;font-weight:600;white-space:nowrap}}.scaf .rt button:hover{{text-decoration:underline;text-underline-offset:3px}}
.scaf .fila{{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x proximity;scroll-padding:0 18px;padding:0 18px 2px;scrollbar-width:none;overscroll-behavior-x:contain}}.scaf .fila::-webkit-scrollbar{{display:none}}
.scaf .fila .voce{{content-visibility:visible;flex:0 0 152px;width:152px;scroll-snap-align:start;contain-intrinsic-size:152px 220px}}.scaf .fila .cop{{aspect-ratio:1!important;border-radius:16px!important}}.scaf .fila .vd{{display:none}}
.scaf .fila .voce h4{{font-size:15.5px!important}}.scaf .fila .voce .vl{{font-size:13.5px!important}}
.scaf .primo .voce{{flex-basis:262px;width:262px;contain-intrinsic-size:262px 400px}}.scaf .primo .cop{{aspect-ratio:4/4.7!important;border-radius:22px!important}}.scaf .primo .voce h4{{font-size:20px!important}}.scaf .primo .vd{{display:-webkit-box}}
html.medio .scaf .fila .voce{{flex-basis:116px;width:116px}}html.medio .scaf .primo .voce{{flex-basis:160px;width:160px}}html.medio #vista>.elenco-pag.scaf{{display:block!important;padding-left:0!important;padding-right:0!important}}
.scaf>.piede{{margin-left:18px!important;margin-right:18px!important}}
{MAC}{{.scaf .rt{{padding:8px max(40px,calc(50vw - 710px)) 14px}}.scaf .rt h3{{font-size:27px}}.scaf .fila{{gap:20px;padding:0 max(40px,calc(50vw - 710px)) 4px;scroll-padding:0 max(40px,calc(50vw - 710px))}}.scaf .fila .voce{{flex-basis:172px;width:172px}}.scaf .primo .voce{{flex-basis:300px;width:300px}}html.medio .scaf .fila .voce{{flex-basis:132px;width:132px}}html.medio .scaf .primo .voce{{flex-basis:190px;width:190px}}.scaf>.piede{{margin-left:40px!important;margin-right:40px!important}}}}
"""
# 4 · RIVISTA: comandano le parole; nome grande, foto piccola, una volta a destra e una a sinistra
CSS[4] = f"""
#sezioni{{gap:20px!important;padding:6px 18px 4px!important;justify-content:safe center!important}}
#sezioni button{{flex:0 0 auto!important;width:auto!important;min-width:0!important;max-width:none!important;padding:0!important;min-height:44px;justify-content:center}}#sezioni .bub{{display:none!important}}
#sezioni .bl{{font:700 19px/1.1 var(--serif)!important;letter-spacing:-.02em;white-space:nowrap!important;display:block!important;color:#76817a}}#sezioni button.on .bl{{color:var(--ink);text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:7px;text-decoration-color:var(--terra)}}
{P}{{grid-template-columns:minmax(0,1fr)!important;row-gap:0!important;padding-left:18px!important;padding-right:18px!important}}#vista>.elenco-pag::before{{margin-bottom:0!important}}
{V}{{display:flex!important;flex-direction:row!important;align-items:center;gap:20px!important;padding:22px 0!important;border-bottom:1px solid var(--line)!important;contain-intrinsic-size:auto 215px}}
{V} .cop{{flex:0 0 40%!important;width:40%!important;aspect-ratio:4/4.7!important;border-radius:4px!important}}{V}:not(.gr) .cop{{aspect-ratio:1!important}}
{V}[data-d="1"]{{flex-direction:row-reverse!important}}
{V} .corpo{{flex:1;min-width:0;padding:0!important}}
{V} h4{{font-size:27px!important}}{V} h4 .apri{{-webkit-line-clamp:4;line-height:1.06;letter-spacing:-.03em;overflow-wrap:break-word}}{V} .vl{{margin-top:7px;font-size:15px!important;color:var(--ink)!important}}{V} .vd{{font-size:15px!important;-webkit-line-clamp:3!important}}
{V} .vcuore{{top:0;left:0}}{V} a.vfoto{{top:0;right:0}}{V} .vcuore::before,{V} a.vfoto::before{{inset:7px}}{V} .vcuore svg,{V} a.vfoto svg{{width:18px;height:18px}}
{MED}{{{P}{{grid-template-columns:repeat(2,minmax(0,1fr))!important;column-gap:56px!important}}{V}{{gap:28px!important;padding:30px 0!important}}}}
{MAC}{{{P}{{padding-left:max(40px,calc(50vw - 640px))!important;padding-right:max(40px,calc(50vw - 640px))!important;column-gap:90px!important}}{V}{{padding:38px 0!important;gap:34px!important}}{V} .cop{{flex-basis:44%!important;width:44%!important}}{V} h4{{font-size:42px!important}}{V} h4 .apri{{line-height:1.02}}{V} .vl{{margin-top:12px;font-size:17px!important}}{V} .vd{{font-size:16.5px!important}}#sezioni{{gap:32px!important}}#sezioni .bl{{font-size:21px!important}}}}
"""
# 5 · VETRINA: una scheda grande alla volta, si sfoglia di lato; sul Mac le categorie stanno in una colonna a sinistra
SCH = f"""{V}{{grid-row:span 2;scroll-snap-align:center;display:flex!important;flex-direction:column!important;height:100%;background:#fff!important;border-radius:26px!important;overflow:hidden!important;box-shadow:0 1px 2px rgba(16,30,22,.05),0 10px 30px rgba(16,30,22,.09)!important;contain-intrinsic-size:auto 300px auto 480px}}
{V}:not(.gr){{grid-row:span 1;border-radius:20px!important}}
{V} .cop{{flex:1 1 0!important;min-height:0;aspect-ratio:auto!important;border-radius:0!important}}
{V} .corpo{{flex:none;padding:15px 20px 18px!important}}{V}:not(.gr) .corpo{{padding:9px 14px 12px!important}}{V}:not(.gr) .vd{{display:none}}
{V}.gr h4{{font-size:27px!important}}{V}.gr h4 .apri{{letter-spacing:-.03em}}{V}.gr .vl{{font-size:16px!important}}{V}.gr .vd{{font-size:15.5px!important;min-height:2.84em}}"""
CSS[5] = f"""
{G}#vista>.elenco-pag{{background:#f3f5f1;display:grid!important;grid-template-columns:none!important;grid-template-rows:repeat(2,minmax(0,1fr))!important;grid-auto-flow:column;grid-auto-columns:min(80vw,350px);gap:14px!important;overflow-x:auto!important;overflow-y:hidden!important;scroll-snap-type:x mandatory;padding:calc(var(--h1) + 16px) 10vw 84px!important;scrollbar-width:none;align-content:stretch}}
{G}#vista>.elenco-pag::before,{G}#vista>.elenco-pag::after{{display:none!important}}
{P}>*:not(.voce){{grid-row:1/-1;grid-column:auto!important;align-self:center}}{P}>.solovoce{{grid-row:1}}{P}>.attivi{{display:none!important}}{P}>.piede{{border:0!important;margin:0!important;max-height:100%;overflow:auto}}{P}>.altri{{margin:0!important}}
{SCH}
.gfr{{display:none}}
{TEL}{{.chiedi{{padding-right:6px!important}}.chiedi span{{display:none}}{V}.gr .corpo{{padding-right:62px!important}}}}
{MED}{{{G}#vista>.elenco-pag{{grid-auto-columns:320px;scroll-snap-type:x proximity;padding-left:24px!important;padding-right:24px!important;gap:18px!important}}{V}{{scroll-snap-align:start}}}}
{MAC}{{header{{background:none!important;pointer-events:none}}header>*{{pointer-events:auto}}.riga1{{background:#fff}}
#sezioni{{position:absolute!important;top:var(--h1);left:0;width:232px;height:calc(100vh - var(--h1));flex-direction:column!important;justify-content:flex-start!important;gap:2px!important;padding:18px 12px!important;background:#fff;overflow:hidden auto!important;container:none!important}}
#sezioni button{{flex:none!important;width:100%!important;max-width:none!important;flex-direction:row!important;align-items:center;gap:12px!important;min-height:50px;padding:0 12px!important;border-radius:14px}}
#sezioni button .bub,#sezioni button.ric .bub,#sezioni button.on .bub,#sezioni button:hover:not(.on) .bub{{width:26px!important;height:26px!important;margin:0!important;background:none!important;color:var(--cc)!important}}
#sezioni .bl{{font-size:15px!important;text-align:left!important;white-space:nowrap!important;color:var(--ink)}}#sezioni button.on{{background:color-mix(in srgb,var(--cc) 11%,#fff)!important}}#sezioni button:hover:not(.on){{background:#f3f5f1!important}}
#strum,#filtri{{margin-left:232px;background:#f3f5f1}}#strum{{padding:14px 32px 8px!important}}
#vista:has(>.pagina){{left:232px!important}}
{G}#vista>.elenco-pag{{grid-auto-columns:340px;padding:calc(var(--h1) + 10px) 32px 34px!important;scroll-padding:0 32px;gap:22px!important}}{V}.gr h4{{font-size:30px!important}}{V}.gr .cop img{{transition:transform .5s}}
{G}.gfr{{position:fixed;z-index:12;top:56%;display:grid;place-items:center;width:52px;height:52px;border:0;border-radius:50%;background:#fff;color:var(--ink);box-shadow:0 3px 18px rgba(16,30,22,.2);cursor:pointer}}.gfr svg{{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}.gfr.av{{right:22px}}.gfr.in{{left:242px}}
body:not(:has(#vista>.elenco-pag)) .gfr,.gfr[hidden]{{display:none!important}}.gfr:hover{{background:#f3f5f1}}
.favz,body.compatta .favz{{left:256px}}
#strum>button{{background:none!important}}.chiedi{{right:auto!important;left:18px!important}}}}
"""
NOMI = {1: "Copertina", 2: "Mosaico", 3: "Scaffali", 4: "Rivista", 5: "Vetrina"}
FRECCE = """<button class="gfr in" hidden aria-label="Indietro"><svg viewBox="0 0 24 24"><path d="m14.500 5-7 7 7 7"/></svg></button><button class="gfr av" aria-label="Avanti"><svg viewBox="0 0 24 24"><path d="m9.500 5 7 7-7 7"/></svg></button>
<script>(function(){var V=document.getElementById("vista"),A=document.querySelector(".gfr.av"),I=document.querySelector(".gfr.in");
function P(){var p=V.querySelector(":scope>.elenco-pag");return p&&p.scrollWidth>p.clientWidth+4&&getComputedStyle(p).gridAutoFlow.indexOf("column")>=0?p:null}
A.onclick=function(){var p=P();if(p)p.scrollBy({left:p.clientWidth*.8,behavior:"smooth"})};I.onclick=function(){var p=P();if(p)p.scrollBy({left:-p.clientWidth*.8,behavior:"smooth"})};
/* la rotella del mouse, che va in giù, sfoglia di lato */
V.addEventListener("wheel",function(e){var p=P();if(!p||Math.abs(e.deltaX)>Math.abs(e.deltaY)||e.ctrlKey)return;e.preventDefault();p.scrollLeft+=e.deltaY},{passive:false});
V.addEventListener("scroll",function(){var p=P();I.hidden=!p||p.scrollLeft<20},true)})()</script>"""
SCAF_JS = """var TEMI=["Da non perdere"];function scaffali(l){var g={},o=[],h;for(var i=0;i<l.length;i++){var k=catDi(l[i]).k;if(!g[k]){g[k]=[];o.push(k)}if(g[k].length<18&&(i>=10||l.length<40))g[k].push(i)}
  var R=function(t,k,a,c){return '<section class="ripiano'+(c||"")+'"><div class="rt"><h3>'+esc(t)+"</h3>"+(k?'<button data-tema="'+k+'">Vedi tutto</button>':"")+'</div><div class="fila">'+a.map(function(i){return voce(l[i],i)}).join("")+"</div></section>"};
  h=R("Da non perdere","",l.slice(0,10).map(function(p,i){return i})," primo");FVM.forEach(function(m){if(g[m.k]&&g[m.k].length>2)h+=R(m.l,m.k,g[m.k])});return h}
document.getElementById("vista").addEventListener("click",function(e){var b=e.target.closest("[data-tema]");if(!b)return;e.stopPropagation();var n=FVMM[b.dataset.tema].l,x=Array.from(document.querySelectorAll("#sezioni button")).find(function(y){return y.querySelector(".bl").textContent===n});if(x)x.click()},true);
"""
# le schede già scritte nella pagina: le stesse file, da subito
SCAF_PRIMI = """<script>if(!document.documentElement.classList.contains("fitto"))(function(){var p=document.querySelector("#vista>.prima");if(!p)return;var v=Array.from(p.querySelectorAll(".voce")),N={};document.querySelectorAll("#sezioni button").forEach(function(b){N[b.style.getPropertyValue("--cc").trim()]=N[b.style.getPropertyValue("--cc").trim()]||b.querySelector(".bl").textContent});
function R(t,a,c){var s=document.createElement("section");s.className="ripiano"+c;s.innerHTML='<div class="rt"><h3>'+t+'</h3>'+(c?"":"<button>Vedi tutto</button>")+'</div><div class="fila"></div>';a.forEach(function(x){s.lastChild.append(x)});return s}
var f=[R("Da non perdere",v.slice(0,10)," primo")];Object.keys(N).forEach(function(k){var a=v.slice(10).filter(function(x){return x.style.getPropertyValue("--cc").trim()===k});if(a.length)f.push(R(N[k],a,""))});p.classList.add("scaf");p.prepend.apply(p,f)})()</script>"""

for n in CSS:
    s = BASE
    s = sub(s, "</head>", '<meta name="robots" content="noindex"><style>/* prototipo %d */\n%s</style>\n</head>' % (n, CSS[n]))
    # «gr»: foto larga 480; data-m e data-d: il posto nel disegno
    s = sub(s, """'<article class="voce" data-i="'+i+'" data-pid=""", """'<article class="voce'+(P?" gr":"")+'" data-m="'+i%10+'" data-d="'+(i%2)+'" data-i="'+i+'" data-pid=""")
    s = re.sub(r'<article class="voce" data-i="(\d+)"', lambda m: '<article class="voce gr" data-m="%d" data-d="%d" data-i="%s"' % (int(m[1]) % 10, int(m[1]) % 2, m[1]), s)
    if n in (1, 2, 3, 5):   # foto più larghe: il browser scelga quella da 480
        s = s.replace('sizes="(max-width:699px) 30vw, (max-width:1099px) 31vw, 270px"', 'sizes="(max-width:699px) %s, 480px"' % ("80vw" if n in (3, 5) else "60vw"))
    if n == 3:
        s = sub(s, "function vistaElenco(l,salvPag){", SCAF_JS + "function vistaElenco(l,salvPag){")
        s = sub(s, "for(var i=0;i<mostra;i++)h+=voce(l[i],i);", "var SCAF=!salvPag&&!gg&&!S.cat.size&&!nFiltri()&&forma()!==\"fitto\";if(SCAF){h=h.replace('elenco-pag\"','elenco-pag scaf\"')+scaffali(l);mostra=l.length}else for(var i=0;i<mostra;i++)h+=voce(l[i],i);")
        i = s.index("<script>/* 29/12/2026: finché i dati non ci sono"); s = s[:i] + SCAF_PRIMI + s[i:]
    if n == 5:
        s = sub(s, 'rootMargin:"900px 0px"', 'rootMargin:"900px"')
        s = sub(s, 'pos=sc&&sc.classList.contains("elenco-pag")', 'pos=sc&&sc.classList.contains("elenco-pag")')
        i = s.index('<div class="favz" id="favz">'); s = s[:i] + FRECCE + s[i:]
    (R / f"prototipo-{n}.html").write_text(s, encoding="utf-8")
print("scritti", len(CSS))
