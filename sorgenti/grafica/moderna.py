#!/usr/bin/env python3
"""Grafica «moderna» di Places, sul modello di Events (28/11/2026, Stefano: «garantire un look moderno anche a
Places come Events, le funzioni vanno bene, ragiona solo sulla grafica, mantieni il tema del verde»).

Solo aspetto: fondo chiaro freddo con una luce verde in alto, schede bianche «in rilievo» con il filetto della
categoria a sinistra, testata compatta, tasti e caselle sollevati, Guida/Mappa come interruttore, barra dei filtri
in basso di vetro. Nessuna funzione cambia: è un solo foglio di stile <style id="moderna"> messo in fondo alla pagina,
nel modello (template.html) e nella pagina (index.html). Rilanciabile; --togli lo leva del tutto.
Uso: python3 sorgenti/grafica/moderna.py [--togli]
"""
import os, re, sys

QUI = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.dirname(os.path.dirname(QUI))
PAGINE = [os.path.join(os.path.dirname(QUI), "template.html"), os.path.join(CASA, "index.html")]

# colori del tema chiaro (il verde resta quello della coccarda: #2f7a5c)
CHIARO = ("--bg:#edf2ef;--paper:#fff;--ink:#16211b;--mute:#5a6861;--faint:#5d6a63;--line:#dde5e0;--line2:#cbd7d0;"
          "--terra:#2f7a5c;--terra-ink:#225c45;--terra-soft:#e3f0e9;--verde-scuro:#1d4a38;"
          "--ril-1:0 1px 2px rgba(16,40,28,.06),0 2px 6px -2px rgba(16,40,28,.08),0 12px 28px -10px rgba(16,40,28,.18);"
          "--ril-2:0 2px 4px rgba(16,40,28,.08),0 18px 36px -12px rgba(16,40,28,.26);--luce:inset 0 1px 0 rgba(255,255,255,.9);"
          "--fondo:radial-gradient(1200px 520px at 50% -140px,#d6e8dd 0%,transparent 70%),#edf2ef;--vetro:rgba(237,242,239,.82)")
SCURO = ("--ril-1:0 1px 0 rgba(255,255,255,.04) inset,0 2px 6px rgba(0,0,0,.35),0 14px 30px -12px rgba(0,0,0,.7);"
         "--ril-2:0 18px 40px -12px rgba(0,0,0,.85);--luce:inset 0 1px 0 rgba(255,255,255,.05);"
         "--fondo:radial-gradient(1200px 520px at 50% -140px,#16261e 0%,transparent 70%),var(--bg);--vetro:rgba(20,18,16,.8)")

def _gettoni():
    """Le icone a tratto (grafica/icone.css) diventano bianche su un gettone verde in rilievo, come in Events."""
    try:
        ic = open(os.path.join(QUI, "icone.css"), encoding="utf-8").read()
    except OSError:
        return ""
    m = re.search(r"\n([^\n{]*\.em)\{display:inline-block!important[^}]*width:28px", ic)
    if not m:
        return ""
    sel = m.group(1)
    prima = ",".join(s.strip() + "::before" for s in sel.split(","))
    return (sel + "{background:linear-gradient(145deg,#3d8c6b,#24624a)!important;border-radius:9px!important;"
            "box-shadow:inset 0 1px 0 rgba(255,255,255,.4),inset 0 -2px 4px rgba(0,0,0,.12),0 5px 12px -5px rgba(47,122,92,.7)!important}"
            + prima + "{background:#fff!important;filter:drop-shadow(0 1px 1px rgba(0,0,0,.18))}")


GETTONI = _gettoni()
CSS = (
    # temi
    # (più forte di «:root:not([data-theme=dark])» del 17/11, solo quando il tema è chiaro)
    "@media not (prefers-color-scheme:dark){html:root:not([data-theme=\"dark\"]){" + CHIARO + "}}"
    "html:root[data-theme=\"light\"]{" + CHIARO + "}"
    "@media (prefers-color-scheme:dark){:root:not([data-theme=\"light\"]){" + SCURO + "}}"
    ":root[data-theme=\"dark\"]{" + SCURO + "}"
    # fondo e caratteri
    "html body{background:var(--fondo)!important;background-attachment:fixed!important;"
    "font-family:Inter,system-ui,-apple-system,\"Segoe UI\",Roboto,sans-serif}"
    # testata compatta, come Events
    "html .hero{padding-bottom:6px!important}"
    "html .hero .kick{border-bottom:0!important;padding-bottom:4px!important;margin-bottom:8px!important}"
    "html .hero h1{font-size:clamp(1.35rem,4.6vw,2.1rem)!important;line-height:1.12!important;letter-spacing:-.02em!important;margin:2px 0 12px!important}"
    "html .hero h1 em{background:none!important;color:var(--terra)!important;font-style:normal!important}"
    "html .ach-guide__btn .ach-guide__ico{box-shadow:var(--luce),var(--ril-1)!important;border-radius:50%!important}"
    "html .ach-mlink,html #langbtn{background:var(--paper)!important;border:1px solid var(--line)!important;box-shadow:var(--luce),var(--ril-1)!important}"
    # Guida / Mappa come interruttore
    "html .topnav #nav-guida,html .topnav #nav-luoghi{border-radius:999px!important;box-shadow:var(--luce),var(--ril-1)!important;border:1px solid var(--line)!important}"
    "html .topnav [aria-current=\"page\"],html .topnav .on{background:#2a6e53!important;color:#fff!important;border-color:transparent!important;"
    "box-shadow:inset 0 1px 0 rgba(255,255,255,.25),0 6px 14px -6px rgba(47,122,92,.7)!important}"
    # barra ferma di vetro
    # (niente backdrop-filter qui: dentro la barra ci sono pannelli fissi che resterebbero «presi» dalla barra)
    "html #bar.bar{background:var(--bg)!important;border-bottom:0!important}"
    "html .status.conta{background-color:var(--bg)!important}"
    # ricerca, tasti e aggregatore sollevati (WebAbility 28/11: bordo della ricerca >= 3:1 e fuoco visibile)
    "html #bar .search input:focus-visible,html #bar .search input:focus{outline:3px solid var(--terra)!important;outline-offset:2px!important}"
    "html :is(button,a,select,input):focus-visible{outline:3px solid var(--terra);outline-offset:2px}"
    "html #bar .search input{background:var(--paper)!important;border:1px solid #74847c!important;border-radius:14px!important;box-shadow:var(--luce),var(--ril-1)!important}"
    "html #bar .iconbtn{background:var(--paper)!important;border:1px solid rgba(16,40,28,.08)!important;border-radius:14px!important;box-shadow:var(--luce),var(--ril-1)!important}"
    "html .aggpm .pm,html .aggpm .aggliv{background:var(--paper)!important;border:1px solid rgba(16,40,28,.08)!important;border-radius:16px!important;box-shadow:var(--luce),var(--ril-1)!important}"
    "html .aggpm .aggdots i.on{background:var(--terra)!important;box-shadow:0 0 8px rgba(47,122,92,.55)}"
    # titolo dell'elenco
    "html .status.conta h2{font-size:1.35rem!important;letter-spacing:-.015em!important}"
    # schede dell'elenco: carta sollevata, filetto della categoria a sinistra
    "html #grid .card{border:1px solid rgba(16,40,28,.06)!important;border-top:1px solid rgba(16,40,28,.06)!important;border-radius:20px!important;background:var(--paper)!important;"
    "box-shadow:var(--luce),var(--ril-1)!important;position:relative;overflow:hidden;transition:transform .18s ease,box-shadow .18s ease}"
    "html #grid .card::before{content:\"\";display:block!important;position:absolute!important;left:0!important;top:14px!important;bottom:14px!important;width:4px!important;border-radius:0 4px 4px 0;z-index:1;"
    "background:linear-gradient(180deg,color-mix(in srgb,var(--g,var(--terra)) 70%,#fff),var(--g,var(--terra)));"
    "box-shadow:0 0 12px color-mix(in srgb,var(--g,var(--terra)) 45%,transparent)}"
    "@media (hover:hover){html #grid .card:hover{transform:translateY(-2px);box-shadow:var(--luce),var(--ril-2)!important}}"
    "html #grid .card:active{transform:scale(.99)}"
    # numeri: tondino verde pieno come nel sito pubblicato (WebAbility 0 problemi), non toccato qui
    "html #grid .card .title{letter-spacing:-.015em}"
    "html #grid .card .csub{font-weight:650}"
    "html #grid .card .cph{border-radius:14px!important;box-shadow:0 8px 18px -10px rgba(16,40,28,.45)}"
    "html #grid .card .cmeta .mst{background:color-mix(in srgb,var(--g,var(--terra)) 11%,var(--paper))!important;color:var(--terra-ink)!important;border-radius:999px!important;"
    "padding:0 9px!important;height:22px!important;box-shadow:inset 0 0 0 1px color-mix(in srgb,var(--g,var(--terra)) 20%,transparent)}"
    "html #grid .card .cmeta .mst+.mst::before{content:none!important}"
    "html #grid .card .cmeta{gap:6px!important}"
    "html #grid .card .cbtn{border:1px solid rgba(16,40,28,.09)!important;background:var(--paper)!important;border-radius:999px!important;box-shadow:var(--luce),0 2px 6px -3px rgba(16,40,28,.25)!important}"
    "html #grid .card .cbtn.pri{background:#2a6e53!important;color:#fff!important;border-color:transparent!important;"
    "box-shadow:inset 0 1px 0 rgba(255,255,255,.3),0 6px 14px -6px rgba(47,122,92,.75)!important}"
    # barra in basso (Filtri e conteggio) e tasti tondi: vetro verde scuro
    "html #nAm{background:linear-gradient(180deg,rgba(38,94,71,.92),rgba(29,74,56,.94))!important;backdrop-filter:blur(14px) saturate(1.4);-webkit-backdrop-filter:blur(14px) saturate(1.4);"
    "box-shadow:inset 0 1px 0 rgba(255,255,255,.18),0 14px 30px -10px rgba(16,40,28,.55)!important;border:1px solid rgba(255,255,255,.1)!important}"
    # (.aggfl e #giu, i tasti che compaiono in basso, restano come sono: verdi con la scritta bianca. 29/11)
    # pannello dei filtri e scheda aperta: fogli bianchi arrotondati
    "html #qbar.fpanel{border-radius:24px 24px 0 0!important;box-shadow:0 -20px 50px -20px rgba(16,40,28,.35)!important;border:0!important}"
    "html .qc,html .aw,html .fbtn,html #qbar .chip{background:var(--paper)!important;border:1px solid rgba(16,40,28,.08)!important;border-radius:16px!important;"
    "box-shadow:var(--luce),var(--ril-1)!important;transition:transform .15s ease,box-shadow .15s ease}"
    "@media (hover:hover){html .qc:hover,html .aw:hover,html .fbtn:hover{transform:translateY(-1px);box-shadow:var(--luce),var(--ril-2)!important}}"
    "html .qc[aria-pressed=\"true\"],html .aw[aria-pressed=\"true\"],html .fbtn[aria-expanded=\"true\"]{border-color:color-mix(in srgb,var(--terra) 55%,transparent)!important;"
    "box-shadow:var(--luce),0 0 0 2px color-mix(in srgb,var(--terra) 28%,transparent),var(--ril-2)!important}"
    + GETTONI +
    "html #sheet.sheet{border-radius:24px 24px 0 0!important;box-shadow:0 -20px 50px -20px rgba(16,40,28,.35)!important}"
    "@media (min-width:700px){html #sheet.sheet{border-radius:24px!important}}"
    "html #sheet .cbtn.pri,html #sheet .act.pri{background:#2a6e53!important}"
    # Precedente / Successivo nella scheda: pillole come gli altri tasti
    "html .gnav{display:flex!important;align-items:center;justify-content:space-between;gap:8px;margin:8px 0 6px}"
    "html .gnav button{appearance:none;-webkit-appearance:none;height:34px;padding:0 14px;border-radius:999px;border:1px solid rgba(16,40,28,.09);"
    "background:var(--paper);color:var(--terra-ink);font:600 13.5px/1 Inter,system-ui,sans-serif;box-shadow:var(--luce),0 2px 6px -3px rgba(16,40,28,.25);cursor:pointer}"
    "html .gnav button:disabled{opacity:.4;box-shadow:none;cursor:default}"
    "html .gnav span{font:600 12.5px/1 Inter,system-ui,sans-serif;color:var(--mute);font-variant-numeric:tabular-nums}"
    # telefono: aggregatore e numero restano fermi in alto insieme, in un blocco di vetro (Stefano 28/11 19:38)
    "@media (max-width:759px){html .status.conta{background:var(--bg)!important;backdrop-filter:blur(16px) saturate(1.5);-webkit-backdrop-filter:blur(16px) saturate(1.5);"
    "margin:0 -16px!important;padding:10px 16px 10px!important;z-index:6!important;box-shadow:0 10px 24px -18px rgba(16,40,28,.45)}"
    "html .status.conta{flex-wrap:wrap!important}html .status.conta #count{flex:1 1 auto!important;min-width:9em;white-space:nowrap;overflow:visible!important}"
    "html .status.conta #aggpm{display:flex!important;flex:0 0 100%!important;width:100%!important;gap:8px;margin:8px 0 0!important;height:40px}html .status.conta #aggpm .aggliv{flex:1 1 auto!important;min-width:0}html .status.conta #aggpm .pm{width:40px!important;height:40px!important;border-radius:13px!important}"
    "html .status.conta #aggpm .aggliv{height:40px!important}html .status.conta #count{font-size:1.2rem!important}}"
    # iPad e computer: i 7 tasti verdi (Ingresso, Ideale per, Tempo, UNESCO, Beni FAI, Borghi, Bandiere) in un sottomenu
    # sotto un solo tasto «Filtri» (Stefano 28/11 19:48); sul telefono stanno già nel pannello Filtri
    "html #verdi{display:none}"
    "@media (min-width:760px){html #verdi{display:inline-flex;align-items:center;gap:10px;height:44px;padding:0 16px 0 8px;margin:2px 0 10px;border-radius:16px;"
    "border:1px solid rgba(16,40,28,.08);background:var(--paper);color:var(--ink);font:650 15px/1 Inter,system-ui,sans-serif;cursor:pointer;box-shadow:var(--luce),var(--ril-1)}"
    "html #verdi .g{width:28px;height:28px;border-radius:9px;display:grid;place-items:center;background:linear-gradient(145deg,#3d8c6b,#24624a);"
    "box-shadow:inset 0 1px 0 rgba(255,255,255,.4),inset 0 -2px 4px rgba(0,0,0,.12),0 5px 12px -5px rgba(47,122,92,.7)}"
    "html #verdi .g svg{width:16px;height:16px;stroke:#fff;fill:none;stroke-width:2;stroke-linecap:round}"
    "html #verdi .cv{color:var(--mute);font-size:11px;transition:transform .2s}html #verdi[aria-expanded=\"true\"] .cv{transform:rotate(180deg)}"
    "html #verdi .nv{min-width:20px;height:20px;padding:0 6px;border-radius:999px;background:var(--terra);color:#fff;font-size:12px;display:inline-grid;place-items:center}"
    "html #verdi .nv:empty{display:none}"
    "html #verdi[aria-expanded=\"true\"]{border-color:color-mix(in srgb,var(--terra) 55%,transparent);box-shadow:var(--luce),0 0 0 2px color-mix(in srgb,var(--terra) 28%,transparent),var(--ril-2)}"
    "html body:not(.verdi-aperti) #facets{display:none!important}"
    "html body.verdi-aperti #facets{animation:verdiGiu .18s ease}"
    "@keyframes verdiGiu{from{opacity:0;transform:translateY(-6px)}}}"
    # gli elementi portati in vista (tastiera, link interni) non finiscono sotto le parti ferme in alto (WCAG 2.4.11)
    "@media (max-width:759px){html{scroll-padding-top:150px;scroll-padding-bottom:96px}html main#guide{padding-bottom:96px}}"
    # iPad e computer: la fascia con ricerca, categorie e filtri scorre via con la pagina (Stefano 29/11 08:31: con un filtro
    # restava bloccata in alto con tutti i menu, mezza pagina); fermi in alto restano solo numero e aggregatore, come sul telefono
    "@media (min-width:760px){html #bar.bar{position:static!important}html .status.conta{top:0!important;z-index:6!important}html{scroll-padding-top:130px}html #nAm{display:inline-flex!important}}"   # la barra «Filtri» in basso anche su iPad orizzontale e computer, ora che la fascia in alto scorre via
    # con una scheda aperta i comandi fissi in basso (barra «Filtri», − +, «Azzera») non coprono i tasti della scheda (29/11)
    "html body:has(#sheet.open) :is(#nAm,.aggfl,#giu){opacity:0!important;pointer-events:none!important;transform:translate(-50%,160%)!important}"
    "html body:has(#sheet.open) .aggfl{transform:translateY(160%)!important}"
    # la pillola «Azzera i filtri» in basso (#giu) finiva sotto la barra «Filtri» (Stefano 29/11 09:05, iPad): quando la barra
    # c'è, la pillola non serve («Azzera i filtri» resta nel blocco fermo in alto)
    "html body:has(#nAm.vis) #giu{display:none!important}"
    # piè di pagina
    "html footer.mini{border-top:0!important;color:var(--mute)!important}html footer.mini p{color:var(--mute)!important}"
    # chi ha chiesto meno movimento
    "@media (prefers-reduced-motion:reduce){html #grid .card{transition:none}}"
)

# iPad e computer: tasto «Filtri» che apre e chiude il gruppo dei tasti verdi (#facets); il numero conta i filtri attivi.
JS_VERDI = ("(function(){var f=document.getElementById('facets');if(!f||document.getElementById('verdi'))return;"
      "var b=document.createElement('button');b.type='button';b.id='verdi';b.setAttribute('aria-expanded','false');b.setAttribute('aria-controls','facets');"
      "var en=(document.documentElement.lang||'').indexOf('en')===0;"
      "b.innerHTML='<span class=\"g\" aria-hidden=\"true\"><svg viewBox=\"0 0 24 24\"><path d=\"M4 6h16M7 12h10M10 18h4\"/></svg></span>'+(en?'Filters':'Filtri')+'<span class=\"nv\"></span><span class=\"cv\" aria-hidden=\"true\">▼</span>';"
      "f.parentNode.insertBefore(b,f);"
      "function conta(){var n=0;f.querySelectorAll('.fbtn .n').forEach(function(x){var v=parseInt(x.textContent,10);if(v>0)n+=v});"
      "b.querySelector('.nv').textContent=n?String(n):''}"
      "b.addEventListener('click',function(){var a=!document.body.classList.contains('verdi-aperti');document.body.classList.toggle('verdi-aperti',a);b.setAttribute('aria-expanded',a?'true':'false')});"
      "document.addEventListener('click',function(){setTimeout(conta,60)});setTimeout(conta,800)})();")

# Computer e iPad orizzontale (da 1024 px): la barra «Filtri» in basso riporta alla fascia dei filtri in alto (sotto i 1024 px
# lo fa già la pagina). 29/11/2026.
JS_BARRA = ("(function(){var n=document.getElementById('nAm'),b=document.getElementById('bar');if(!n||!b)return;"
      "n.addEventListener('click',function(){if(matchMedia('(min-width:1024px)').matches)"
      "window.scrollTo({top:Math.max(0,b.getBoundingClientRect().top+window.scrollY-8),behavior:'smooth'})})})();")

# Telefono: la pagina tiene l'aggregatore nella barra in alto (che scorre via); qui lo si porta nel blocco del numero,
# che resta fermo, come la pagina fa già da sola su iPad e computer (posto() in min-width:760px). Gira dopo posto().
JS = ("(function(){var w=document.getElementById('aggpm');if(!w)return;var casa=w.parentNode,dopo=w.nextSibling,"
      "mq=matchMedia('(max-width:759px)');function sposta(){var c=document.getElementById('count');c=c&&c.parentNode;"
      "if(mq.matches&&c){if(w.parentNode!==c)c.appendChild(w)}else if(!mq.matches&&w.parentNode!==casa&&!matchMedia('(min-width:760px)').matches){casa.insertBefore(w,dopo)}}"
      "mq.addEventListener('change',function(){setTimeout(sposta,0)});"
      "if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',sposta);else sposta();setTimeout(sposta,600)})();")


INIZIO, FINE = "<!-- moderna: inizio -->", "<!-- moderna: fine -->"


def main():
    togli = "--togli" in sys.argv
    for p in PAGINE:
        t = open(p, encoding="utf-8").read()
        t2 = re.sub(re.escape(INIZIO) + r".*?" + re.escape(FINE), "", t, flags=re.S)
        if not togli:
            blocco = f'{INIZIO}<style id="moderna">{CSS}</style><script id="moderna-js">{JS}{JS_VERDI}{JS_BARRA}</script>{FINE}'
            # in fondo alla pagina, così a parità di regola vince sugli altri fogli
            if t2.count("</body>") != 1:
                raise SystemExit(f"FERMO: </body> non è uno solo in {p}")
            t2 = t2.replace("</body>", blocco + "</body>", 1)
        if t2 != t:
            open(p, "w", encoding="utf-8").write(t2)
        print(os.path.relpath(p, CASA), "tolta" if togli else "messa", "" if t2 != t else "(già così)")


if __name__ == "__main__":
    main()
