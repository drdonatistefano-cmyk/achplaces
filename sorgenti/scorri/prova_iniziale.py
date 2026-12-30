#!/usr/bin/env python3
"""Prova della videata iniziale (Stefano 29/12/2026: «più elegante, in sintonia con quella dei viaggi … e un po' più di velocità»):
le prime schede stanno già nella pagina, uguali a quelle vere; restano le stesse quando arrivano i dati; un tocco fatto prima non si perde;
si arriva a cerca, zona, filtri, raggruppa, altre guide, Sostenitori, lingua. Uso: python3 sorgenti/scorri/prova_iniziale.py [cartella immagini]"""
import asyncio, functools, http.server, json, os, pathlib, sys, threading
from playwright.async_api import async_playwright
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import prima
QUI = prima.QUI; R = prima.R; male = 0; F = sys.argv[1] if len(sys.argv) > 1 else ""
VEDE = "(s)=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();return [r.left>=0&&r.right<=innerWidth+1&&r.top>=0,Math.round(r.width),Math.round(r.height)]}"


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if not ok else ""))


async def main():
    primi = json.loads((QUI / "primi.json").read_text())["l"]; p0 = json.loads((QUI / "prima.json").read_text()); v = await prima.leggi()
    prova("le schede scritte nella pagina sono uguali a quelle vere (se no: prima.py, poi costruisci.py)", v["schede"] == p0["schede"])
    prova("le categorie scritte nella pagina sono uguali a quelle vere", v["sezioni"] == p0["sezioni"])
    prova("ogni prima foto c'è, grande e piccola", all((R / "primi" / (x[0] + c)).stat().st_size > 3000 for x in primi for c in (".webp", "-p.webp")))
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(prima.Zitto, directory=str(R))); s.handle_error = lambda *a: None; threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}/scorri/index.html"
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get("MOTORE", "chromium")).launch()   # MOTORE=webkit: Safari
        for w, h in ((320, 640), (390, 844), (820, 1180), (1280, 720), (1470, 840), (1920, 1000)):
            for q in ("?lang=it", "?lang=en"):
                c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT", has_touch=w < 1000); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:120])); n = f"{w}{' inglese' if 'en' in q else ''}: "
                via = asyncio.Event()

                async def rete(r):
                    if "127.0.0.1" not in r.request.url: return await r.abort()
                    if "datis." in r.request.url: await via.wait()
                    await r.continue_()
                await c.route("**/*", rete)
                await g.goto(U + q); await g.wait_for_selector(".prima .voce"); await g.wait_for_timeout(1500)
                x = await g.evaluate("({n:document.querySelectorAll('.voce').length,velo:document.getElementById('carica').hidden,foto:[...document.querySelectorAll('.voce img')].filter(i=>i.getBoundingClientRect().top<innerHeight).every(i=>i.complete&&i.naturalWidth>90),dopo:document.querySelectorAll('.voce img[data-src]').length,pronta:document.documentElement.classList.contains('pronta')})")
                prova(n + "prima dei dati si vedono già le schede con le foto, senza velo", x["n"] == len(primi) and x["velo"] and x["foto"] and x["dopo"] > 15 and not x["pronta"], x)
                y0 = await g.evaluate("()=>{const v=document.querySelector('.voce');v._mia=1;return [v.getBoundingClientRect().top,document.querySelector('#strum').getBoundingClientRect().top]}")
                if q.endswith("it"): await g.click(".voce h4 .apri >> nth=1")
                via.set(); await g.wait_for_selector("html.pronta", state="attached", timeout=60000); await g.wait_for_timeout(900)
                if q.endswith("it"):
                    prova(n + "il tocco fatto prima dei dati apre la scheda giusta", await g.evaluate("!document.getElementById('scheda').hidden&&document.querySelector('#scheda h2').textContent.includes('Valle dei Templi')&&document.getElementById('carica').hidden")); await g.keyboard.press("Escape")
                y1 = await g.evaluate("()=>{const v=document.querySelector('.voce');return [v.getBoundingClientRect().top,document.querySelector('#strum').getBoundingClientRect().top,v._mia]}")
                prova(n + "arrivati i dati niente si muove e le foto restano le stesse", abs(y0[0] - y1[0]) < 2 and abs(y0[1] - y1[1]) < 2 and y1[2] == 1, (y0, y1)); prova(n + "poi arrivano anche le altre foto", await g.locator(".voce img[data-src]").count() == 0)
                for k in ("#cercab", "#filtrib", "#zonab", "nav.basso [data-v=mappa]", "nav.basso [data-v=viaggio]", "nav.basso [data-v=salvati]", "#langbtn"):
                    r = await g.evaluate(VEDE, k); prova(n + f"{k} si vede e si tocca bene", bool(r) and r[0] and r[1] >= 36 and r[2] >= 36, r)
                r = await g.evaluate("()=>({alt:[...document.querySelectorAll('.guide .tondo[data-g]')].filter(a=>a.offsetWidth>=30).length,sost:document.querySelectorAll('.sostP').length,sotto:(()=>{const e=document.querySelector('.strum');return e.scrollWidth-e.clientWidth})(),oriz:document.documentElement.scrollWidth-innerWidth,h:document.querySelector('header').offsetHeight/innerHeight,su:document.querySelector('.voce').getBoundingClientRect().top-document.querySelector('header').getBoundingClientRect().bottom})")
                prova(n + "tre guide sorelle e Sostenitori ci sono", r["alt"] == 3 and r["sost"] == 1, r); prova(n + "la pagina non sborda e la testata lascia spazio alle schede", r["oriz"] <= 0 and r["h"] < .36 and 0 <= r["su"] < 40, r)
                if w >= 700: prova(n + "filtri e zona stanno in una riga sola", r["sotto"] <= 1, r)
                t = await g.evaluate("document.querySelector('header').innerText"); prova(n + "la testata è nella lingua giusta", ("What would" in t and "All of Italy" in t and "Tutta" not in t) if "en" in q else ("Che cosa vuoi vedere?" in t and "Tutta Italia" in t), t[:200])
                if F: await g.screenshot(path=f"{F}/iniziale-{w}{'-en' if 'en' in q else ''}.png")
                await g.click("#sezioni button >> nth=5"); await g.wait_for_timeout(400); r = await g.evaluate("({n:SCORRI.lista().length,t:document.getElementById('pconta').textContent.replace(/\\D/g,''),k:[...window.S.cat].length})"); prova(n + "una categoria: il numero in alto è quello dell'elenco", r["k"] == 1 and str(r["n"]) == r["t"], r); await g.click("#sezioni button >> nth=0")
                await g.click("#formab [data-fo=fitto]"); await g.wait_for_timeout(500); r = await g.evaluate("(()=>{const v=[...document.querySelectorAll('.voce')].slice(0,30),L=v.map(x=>x.getBoundingClientRect());return {h:Math.max(...L.map(x=>x.height)),foto:Math.round(v[0].querySelector('img').getBoundingClientRect().width),info:v.every(x=>x.querySelector('.vinfo').textContent&&x.querySelector('.vinfo').getBoundingClientRect().width>20),visti:L.filter(x=>x.bottom<innerHeight).length,oriz:document.documentElement.scrollWidth-innerWidth}})()")
                prova(n + "elenco: righe basse, foto piccole, informazioni in linea", r["h"] <= 58 and r["foto"] == 46 and r["info"] and r["oriz"] <= 0, r); g2 = await c.new_page(); await g2.goto(U + q); await g2.wait_for_selector("html.pronta", state="attached", timeout=60000); prova(n + "la scelta dell'elenco si ricorda", await g2.evaluate("document.documentElement.classList.contains('fitto')&&document.querySelector('.voce').offsetHeight<60")); await g2.close()
                if F: await g.screenshot(path=f"{F}/elenco-{w}{'-en' if 'en' in q else ''}.png")
                await g.click("#formab [data-fo=medio]"); await g.wait_for_timeout(400); r = await g.evaluate("(()=>{const v=[...document.querySelectorAll('.voce')].slice(0,24).map(x=>x.getBoundingClientRect()),t=v.filter(r=>Math.abs(r.top-v[0].top)<2).length,q=document.querySelector('.voce .cop').getBoundingClientRect();return [t,Math.round(q.width),Math.round(q.height),Math.max(...v.map(r=>r.right))<=innerWidth,localStorage.getItem('ach-forma'),document.querySelector('#formab [aria-pressed=true]').dataset.fo]})()"); prova(n + "foto medie: quadrate, almeno tre per riga, dentro lo schermo, e la scelta resta", r[0] >= 3 and 90 <= r[1] <= 260 and abs(r[1] - r[2]) < 2 and r[3] and r[4] == r[5] == "medio", r)
                await g.click("#formab [data-fo='']"); await g.wait_for_timeout(300); prova(n + "si torna alle foto grandi", await g.evaluate("document.querySelector('.voce').offsetHeight>200"))
                await g.click("#gruppob"); await g.click("#foglio [data-g=r]"); await g.wait_for_timeout(400); prova(n + "raggruppa per regioni", await g.locator(".acard").count() == 20)
                await g.click(".attivi [data-azz]"); await g.wait_for_timeout(300); r = await g.evaluate(VEDE, ".voce a.vfoto"); prova(n + "tasto Foto su ogni scheda, comodo da toccare", r[1] >= 44 and r[2] >= 44 and await g.evaluate("[...document.querySelectorAll('.voce')].every(v=>/tbm=isch/.test((v.querySelector('a.vfoto')||{}).href)&&/^(Foto di|Photos? of)/.test(v.querySelector('a.vfoto').getAttribute('aria-label')))"), r); await g.click("#cercab"); await g.fill("#q", "castel del monte"); await g.wait_for_timeout(700); prova(n + "la ricerca trova", "Castel del Monte" in await g.evaluate("document.getElementById('vista').innerText"))
                prova(n + "nessun errore", not err, err[:2]); await c.close()
        # 29/12/2026 (Cobra): chi tocca appena la pagina si vede, prima che arrivi il programma in fondo (400 KB dopo), viene ascoltato
        for q, fatto in (("nav.basso [data-v=mappa]", "!!document.querySelector('#carta')"), ("#cercab", "!!document.querySelector('#vista #q')")):
            c = await b.new_context(viewport={"width": 390, "height": 844}, locale="it-IT"); g = await c.new_page()
            await c.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
            await (await c.new_cdp_session(g)).send("Emulation.setCPUThrottlingRate", {"rate": 4}) if b.browser_type.name == "chromium" else None
            await g.add_init_script("new MutationObserver(function(x,o){var e=document.querySelector(%s);if(e&&!window.TOCCATO){window.TOCCATO=!window.SCORRI;o.disconnect();e.click()}}).observe(document,{childList:true,subtree:true})" % json.dumps(q))
            await g.goto(U); await g.wait_for_selector("html.pronta", state="attached", timeout=60000); await g.wait_for_timeout(2500)
            r = await g.evaluate(f"[window.TOCCATO,{fatto}]"); prova(f"il tocco su {q} fatto prima del programma non si perde", r == [True, True], r); await c.close()
        # 30/12/2026 (Stefano, «mappa: velocità in rosso»): la mappa toccata subito mostra i cerchi delle regioni prima che arrivino i dati, e
        # quando arrivano diventa quella vera senza spostarsi
        c = await b.new_context(viewport={"width": 390, "height": 844}, locale="it-IT"); g = await c.new_page(); apri = asyncio.Event()
        async def strada(r):
            if "127.0.0.1" not in r.request.url: return await r.abort()
            if "datis." in r.request.url or "coord.json" in r.request.url: await apri.wait()
            await r.continue_()
        await c.route("**/*", strada); await g.goto(U, wait_until="commit"); await g.click("nav.basso [data-v=mappa]")
        await g.wait_for_selector("#carta .mbol", timeout=20000); B = "[...document.querySelectorAll('#carta .mbol')].map(e=>{const r=e.getBoundingClientRect();return [+e.innerText,r.x,r.y]}).sort((a,b)=>a[2]-b[2])"
        await g.wait_for_timeout(1200)   # la barra in basso finisce di scendere
        p1 = await g.evaluate(B); prova("la mappa si vede prima dei dati, con le 20 regioni", len(p1) == 20 and not await g.evaluate("PRESTO.pronta"), len(p1)); apri.set()
        await g.wait_for_selector("#mgrande", state="attached", timeout=60000); await g.wait_for_timeout(2500); p2 = await g.evaluate(B)
        prova("quando arrivano i dati diventa quella vera, stessi numeri e stesso posto", len(p2) == 20 and all(x[0] == y[0] and abs(x[1] - y[1]) < 6 and abs(x[2] - y[2]) < 6 for x, y in zip(sorted(p1), sorted(p2))), [p1[:3], p2[:3]]); await c.close()
        # e l'apertura non rifà cinque volte lo stesso elenco né raggruppa la mappa in un colpo solo
        h = (R / "scorri" / "index.html").read_text(encoding="utf-8")
        prova("l'elenco filtrato si calcola una volta per scelta; i gruppi della mappa a pezzi", "function listaVera(" in h and "(!d||d.timeRemaining()" not in h)
        c = await b.new_context(viewport={"width": 390, "height": 844}, locale="it-IT"); g = await c.new_page(); await c.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
        await g.goto(U + "#siena-si"); prova("un link a un comune non fa vedere prima l'elenco", await g.locator(".prima").count() == 0); await g.wait_for_selector(".profilo h2", timeout=60000); prova("e apre il comune", "Siena" in await g.inner_text(".profilo h2"))
        await b.close()
    print("TUTTO OK" if not male else f"{male} prove NON riuscite"); sys.exit(1 if male else 0)

asyncio.run(main())
