#!/usr/bin/env python3
"""Prova della pagina «Organizza il viaggio» (25/12/2026): partenza, tasti, dintorni, link, inglese, strade vere e senza rete, telefono e PC.
uso: python3 sorgenti/viaggio/prova_pagina.py [cartella per le schermate]"""
import asyncio, functools, http.server, os, re, sys, threading
from playwright.async_api import async_playwright
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); male = 0


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d != "" else ""))


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle(self):
        try: super().handle()
        except (BrokenPipeError, ConnectionResetError): pass


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RADICE)); threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}/viaggio/"; F = sys.argv[1] if len(sys.argv) > 1 else None
    async with async_playwright() as p:
        ch = "/usr/bin/google-chrome"; b = await p.chromium.launch(executable_path=ch if os.path.exists(ch) else None, args=["--no-sandbox"])
        for nome, w, h in (("tel", 390, 844), ("pc", 1366, 900)):
            for v in ("viaggio",):
                c = await b.new_context(viewport={"width": w, "height": h}, is_mobile=nome == "tel", permissions=["geolocation"], geolocation={"latitude": 43.318, "longitude": 11.33}); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e))); k = f"{v} {nome}"
                for x in ("routing.openstreetmap.de", "tile.openstreetmap.org", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
                az = lambda a, n=0: g.evaluate("([a,n])=>{const l=[...document.querySelectorAll('[data-az='+a+']')];l[n].click()}", [a, n]); st = lambda q: g.evaluate(q)
                giorno = lambda: st("V.G[V.q].righe.map(r=>r.x.id).concat(V.G[V.q].sera.map(e=>e.id),V.G[V.q].cena?V.G[V.q].cena.id:[])")
                await g.goto(U); await g.wait_for_selector("[data-az=parti]"); await g.click("[data-az=cerca]"); prova(k + ": senza un posto il tasto è spento", await g.is_disabled("#modulo .vai"))
                await g.click("[data-az=vicino]"); await g.wait_for_timeout(500); prova(k + ": «vicino a me» trova Siena", "Siena" in await g.input_value("#citta")); await g.fill("#citta", "ferr"); await g.click("#sugg button"); await g.click('#modulo [data-k=g][data-v="2"]'); await g.fill("#data", "2026-12-30"); await g.click("#modulo .vai")
                await g.wait_for_function("window.V&&V.G"); await g.wait_for_timeout(400); a = await giorno(); prova(k + ": il viaggio parte dal modulo", len(a) >= 6 and not await st("document.querySelector('dialog').open"), len(a))
                await st("V.az.cambia(V.G[0].righe[1].x.id)"); a2 = await giorno(); prova(k + ": cambia", a2 != a and len(a2) == len(a))
                await st("V.az.togli(V.G[0].righe[0].x.id)"); prova(k + ": togli", len(await giorno()) == len(a) - 1)
                d = await st("[V.din.luoghi.length,V.din.locali.length,V.din.eventi.length]"); prova(k + ": dintorni pieni", min(d) >= 8, d)
                for t in ("luoghi", "locali", "eventi"):
                    await g.evaluate("t=>V.az.dintorni(t)", t); prova(f"{k}: dintorni, {t}", await g.evaluate("t=>document.body.innerText.includes(V.din[t][0].x.n)", t))
                n = len(await giorno()); await st("V.az.nel('0|'+V.din.eventi[0].x.id)"); await st("V.az.nel('0|'+V.din.luoghi[0].x.id)"); prova(k + ": dai dintorni al giorno", len(await giorno()) == n + 2)
                r = await st("V.din.locali[0].x.id"); await g.evaluate("r=>V.az.tavola('c0|'+r)", r); prova(k + ": un locale dei dintorni per cena", await st("V.G[0].cena.id") == r)
                await g.evaluate("scrollTo(0,0)"); await g.wait_for_timeout(400); await g.click("#giornata .tappa .rigo time >> nth=1"); await g.wait_for_timeout(300); prova(k + ": toccare una tappa la fa brillare", await st("document.querySelectorAll('.ora.brilla').length") == 1)
                z0 = await st("+document.querySelector('.leaflet-tile-pane').childElementCount&&document.querySelector('.leaflet-control-zoom-in').offsetHeight"); prova(k + ": + e − per ingrandire la mappa", z0 >= 34, z0)
                lar = await st("[...document.querySelectorAll('#giorni button')].map(x=>Math.round(x.getBoundingClientRect().width)+'x'+Math.round(x.getBoundingClientRect().height))"); prova(k + ": i tasti dei giorni sono uguali", len(set(lar)) == 1, lar)
                gi = await giorno(); g2 = await c.new_page(); await g2.goto(g.url); await g2.wait_for_function("window.V&&V.G"); prova(k + ": il link riapre lo stesso viaggio", await g2.evaluate("V.G[V.q].righe.map(r=>r.x.id).concat(V.G[V.q].sera.map(e=>e.id),V.G[V.q].cena?V.G[V.q].cena.id:[])") == gi); await g2.close()
                await g.evaluate("V.az.giorno(0)")
                # la mappa e i giorni restano in vista scorrendo fino in fondo
                for y in (0, 1500, 99999):
                    await g.evaluate("y=>scrollTo(0,y)", y); await g.wait_for_timeout(120)
                    v_ = await st("['#carta','#giorni'].every(q=>{const r=document.querySelector(q).getBoundingClientRect();return r.height>40&&r.top>=-1&&r.bottom<=innerHeight+1})"); prova(f"{k}: mappa e giorni in vista a {y}", v_)
                n0 = await st("V.G.map(g=>g.righe.length)"); i_ = await st("V.G[0].righe[0].x.id"); await g.evaluate("scrollTo(0,0)"); await g.click(f'#giornata [data-az=nel][data-v="1|{i_}"]'); prova(k + ": il tasto 2 sposta la tappa nel giorno 2", await st("V.dove(" + repr(i_) + ")") == 1 and await st("V.G[1].righe.some(r=>r.x.id===" + repr(i_) + ")"), n0)
                await st("V.az.dintorni('luoghi')"); await g.click("#dint .voce .foto >> nth=0"); await g.wait_for_timeout(700); prova(k + ": toccare un riquadro lo fa brillare sulla mappa, dentro la cornice", await st("(()=>{const b=document.querySelectorAll('.velo.brilla'),m=document.querySelector('#carta').getBoundingClientRect(),a=b[0]&&b[0].getBoundingClientRect();return b.length===1&&a.left>m.left&&a.right<m.right&&a.top>m.top&&a.bottom<m.bottom&&document.querySelectorAll('.voce.acceso').length===1&&!document.querySelector('dialog[open]')})()")); prova(k + ": i luoghi che si leggono sono sulla mappa, sfumati", await st("document.querySelectorAll('.velo:not(.brilla)').length") >= 1)
                if F: await g.screenshot(path=f"{F}/{nome}-brilla.png")
                for _ in range(2): await g.click(".leaflet-control-zoom-in"); await g.wait_for_timeout(500)
                prova(k + ": con + il punto acceso resta nella mappa", await st("(()=>{const a=document.querySelector('.velo.brilla').getBoundingClientRect(),m=document.querySelector('#carta').getBoundingClientRect();return a.left>m.left&&a.right<m.right&&a.top>m.top&&a.bottom<m.bottom&&location.hash.length>5})()"))
                await g.click("#dint .voce [data-az=scheda] >> nth=0"); nome_ = await g.inner_text("#scheda h2"); prova(k + ": «Scheda» apre la scheda del luogo", len(nome_) > 3 and await g.is_visible("#scheda"), nome_)
                if F: await g.screenshot(path=f"{F}/{nome}-scheda.png")
                await g.click("#scheda .gg >> nth=1"); prova(k + ": dalla scheda al giorno 2, la scheda lo segna", await g.get_attribute("#scheda .gg >> nth=1", "aria-pressed") == "true" and await st("V.dove(V.aperta)") == 1); await g.click("#scheda [data-az=chiudi]"); prova(k + ": la scheda si chiude", not await st("document.querySelector('#scheda').open"))
                await st("V.az.giorno(0)"); await g.click("#giornata .tappa [data-az=scheda] >> nth=0"); f_ = [await st("V.aperta")]; prova(k + ": la prima scheda non ha la precedente", not await st("!!document.querySelector('.sfoglia .pre')"))
                if F: await g.screenshot(path=f"{F}/{nome}-sfoglia.png")
                while await st("!!document.querySelector('.sfoglia .suc')"): await g.click(".sfoglia .suc"); f_.append(await st("V.aperta"))
                prova(k + ": «Successiva» passa tutte le tappe del giorno in ordine", f_ == await st("V.tappeIds()"), len(f_)); await g.keyboard.press("ArrowLeft"); prova(k + ": «Precedente» torna indietro", await st("V.aperta") == f_[-2]); await g.keyboard.press("Escape")
                await st("V.az.dintorni('eventi')"); await g.click("#dint [data-az=scheda] >> nth=1"); await g.click(".sfoglia .suc"); prova(k + ": negli eventi si scorrono gli eventi", await st("V.aperta===V.din.eventi[2].x.id")); await g.keyboard.press("Escape")
                await st("V.az.dintorni('locali')"); await g.click("#dint .mini .bt >> nth=0"); r_ = await st("V.aperta"); await g.click('#scheda .riga >> nth=1 >> text=Pranzo'); prova(k + ": un ristorante a pranzo del giorno 2", await st("V.G[1].pranzo.id") == r_); await g.keyboard.press("Escape")
                await st("V.az.dintorni('luoghi')"); await g.fill("#cercaqui", "schifanoia"); prova(k + ": la ricerca per nome trova Schifanoia", "Schifanoia" in await g.inner_text("#voci")); await g.fill("#cercaqui", "")
                prova(k + ": sigilli e tondini delle guide nel programma e sulla mappa", await st("document.querySelectorAll('.pasto .testata .sig').length===document.querySelectorAll('.pasto').length&&!document.querySelector('.piatto')&&document.querySelectorAll('.capo .sig').length===1&&document.querySelectorAll('#elenco .guide .sig').length===4&&document.querySelectorAll('.ora.logo .tg').length>=1&&document.querySelectorAll('.firma[href^=\"https://ach\"]').length===document.querySelectorAll('.firma').length"))
                await g.click(".testa [data-az=piatti]"); np = await st("document.querySelectorAll('#piatti .pt').length"); prova(k + ": la scheda dei piatti tipici li ha tutti, prima quelli della città", np >= 8 and np == await st("V.piatti().length") and await st("document.querySelector('#piatti h3').textContent") == "Di Ferrara", np)
                if F: await g.screenshot(path=f"{F}/{nome}-piatti.png")
                await g.click("#piatti [data-v=Dolce]"); prova(k + ": il filtro dei dolci", await st("(()=>{const l=[...document.querySelectorAll('#piatti .pt .meta')];return l.length>0&&l.length<V.piatti().length&&l.every(x=>x.textContent.startsWith('Dolce'))})()")); await g.click("#piatti [data-az=chiudipiatti]"); await g.click("#piattimappa"); prova(k + ": il tondino sulla mappa apre i piatti", await g.is_visible("#piatti")); await g.keyboard.press("Escape")
                await g.click(".testa [data-az=riepilogo]"); prova(k + ": il riepilogo ha tutti i giorni con ore, nomi e pasti", await st("(()=>{const a=[...document.querySelectorAll('#riepilogo .rg')];return a.length===2&&a.every((x,i)=>V.G[i].righe.every(r=>x.innerText.includes(r.x.n))&&(!V.G[i].cena||x.innerText.includes(V.G[i].cena.n)))})()"))
                if F: await g.screenshot(path=f"{F}/{nome}-riepilogo.png")
                await g.click("#riepilogo [data-az=sullamappa] >> nth=1"); await g.wait_for_timeout(500); prova(k + ": dal riepilogo al percorso del giorno 2 a mappa grande", await st("V.q===1&&document.body.classList.contains('grande')&&document.querySelector('#carta').clientHeight>innerHeight*.5"))
                if F: await g.screenshot(path=f"{F}/{nome}-grande.png")
                await g.click("#striscia button >> nth=1"); prova(k + ": la striscia accende la tappa sulla mappa", await st("document.querySelectorAll('.ora.qui').length") == 1); await g.keyboard.press("Escape"); prova(k + ": Esc chiude la mappa grande", not await st("document.body.classList.contains('grande')")); await st("V.az.giorno(0)")
                copre = """()=>{const r=[...document.querySelectorAll('.ora')].map(x=>x.getBoundingClientRect()),m=document.querySelector('#carta').getBoundingClientRect();let n=0;r.forEach((a,i)=>{if(a.left<m.left-1||a.right>m.right+1||a.top<m.top-1||a.bottom>m.bottom+1)n++;r.slice(i+1).forEach(b=>{if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>3&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>3)n++})});return [n,r.length]}"""; await g.wait_for_timeout(300)
                cc = await g.evaluate(copre); prova(k + ": i cartellini con l'ora non si coprono e stanno nella mappa", cc[0] == 0 and cc[1] >= 5, cc)
                await g.click("[data-az=vicini]"); prova(k + ": «Altri luoghi» mostra i luoghi da aggiungere", await st("document.querySelectorAll('.puntino').length") > 5); await g.click("[data-az=vicini]")
                pr = await st("JSON.stringify(V.G.map(g=>g.righe.map(r=>r.x.id)))"); await g.click("#giornata .tappa [data-az=togli] >> nth=0"); await g.click("#detto button"); prova(k + ": «Annulla» rimette com'era", await st("JSON.stringify(V.G.map(g=>g.righe.map(r=>r.x.id)))") == pr)
                await g.click("nav.basso [data-az=vai]"); await g.wait_for_timeout(700); prova(k + ": «Aggiungi» porta ai luoghi", await st("(()=>{const y=document.querySelector('#dint').getBoundingClientRect().top;return y>=0&&y<innerHeight*.7})()"))
                await g.click("#giorni .nuovo"); await g.wait_for_timeout(200); prova(k + ": «+ giorno» aggiunge il terzo", await st("V.G.length") == 3 and await st("V.G[2].righe.length") > 0); await g.screenshot(path=f"{F}/{nome}-tre.png") if F else None
                g3 = await c.new_page(); await g3.goto(g.url); await g3.wait_for_function("window.V&&V.G"); prova(k + ": il link tiene i tre giorni ritoccati", await g3.evaluate("V.G.map(g=>g.righe.map(r=>r.x.id).join()).join('/')") == await st("V.G.map(g=>g.righe.map(r=>r.x.id).join()).join('/')")); await g3.close()
                await g.click("[data-az=menogiorno]"); prova(k + ": «Elimina questo giorno» torna a due", await st("V.G.length") == 2)
                nu = await st("document.querySelectorAll('.leaflet-marker-icon .ora').length"); prova(k + ": la mappa ha tutte le tappe del giorno", nu == await st("V.G[V.q].righe.length+V.G[V.q].sera.length+(V.G[V.q].cena?1:0)"), nu)
                await st("document.querySelector('.leaflet-marker-icon .ora').click()"); prova(k + ": un punto della mappa apre la scheda", await g.is_visible("#scheda")); await g.keyboard.press("Escape")
                await g.evaluate("V.az.giorno(1)"); prova(k + ": secondo giorno", await st("V.q") == 1 and "31" in await g.inner_text("body"))
                prova(k + ": niente scorrimento di lato", await st("document.documentElement.scrollWidth<=innerWidth"), await st("document.documentElement.scrollWidth"))
                pic = await st("[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&!b.closest('h3,b')&&b.getBoundingClientRect().height<40&&b.innerText).map(b=>b.innerText).slice(0,4)"); prova(k + ": tasti comodi", not pic, pic)
                bad = await st("[...document.querySelectorAll('main a')].map(a=>a.href).filter(h=>!/^http/.test(h))"); prova(k + ": collegamenti buoni", not bad, bad[:2])
                await g.goto("about:blank"); await g.goto(U + "#c=chitignano-ar&d=2026-12-29&g=1&m=p"); await g.wait_for_function("window.V&&V.G"); await g.wait_for_timeout(300); d = await st("[V.din.luoghi.length,V.din.locali.length,V.din.eventi.length]"); prova(k + ": paese piccolo, i dintorni riempiono la pagina", d[0] >= 8 and d[1] >= 4, d)
                manca = set(); await c.expose_function("manca_en", lambda x: manca.add(x)); en = open(RADICE + "/viaggio/inglese.js", encoding="utf-8").read()
                await c.route("**/inglese.js*", lambda r: r.fulfill(content_type="text/javascript; charset=utf-8", body=en + "INGLESE=new Proxy(INGLESE,{get:function(o,k){if(!(k in o)&&/[a-zà-ù]/.test(k))manca_en(k);return o[k]}});"))  # ogni frase senza inglese si fa viva
                async def apri(h): await g.goto("about:blank"); await g.goto(U + h); await g.wait_for_function("window.V&&V.G"); await g.wait_for_timeout(500); return await g.inner_text("body")
                async def foto(x):
                    if F: await g.screenshot(path=f"{F}/{nome}-{x}.png")
                await apri("#c=ferrara-fe&d=2026-12-30&g=1&m=p&k=2&tp=trattoria&gd=slowfood"); prova(k + ": solo Slow Food: Noemi a cena, a pranzo solo un locale Slow Food più lontano o nessuno", "Noemi" in await st("V.G[0].cena.n") and await st("!V.G[0].pranzo||(V.G[0].altPranzo[0].oltre&&V.G[0].pranzo.gu.some(x=>/^SF_/.test(x)))"))
                await st("V.az.allarga()"); await g.wait_for_timeout(300); prova(k + ": togliere tipo e guida trova il pranzo", bool(await st("V.G[0].pranzo")))
                await g.goto("about:blank"); await g.goto(U + "#dove=siena-si"); await g.wait_for_function("window.V&&V.G"); prova(k + ": dalla guida arriva con la città", "Siena" in await g.inner_text("h1"))
                await apri("?lang=en#c=ferrara-fe&d=2026-12-29&g=2&m=p"); await foto("en"); tt = await g.evaluate("document.body.innerText+[...document.querySelectorAll('[aria-label],[title]')].map(x=>(x.getAttribute('aria-label')||'')+' '+x.title).join(' ')"); it = [x for x in ("Pranzo", "Cambia", "Togli", "Aperto", "entro ", "a piedi", "Mostra ", "dicembre", "Aggiungi", "Dintorni", "Mappa", "Scheda", "Giorno", "tappe", "Riepilogo", "Ingrandisci", "Annulla", "dalle ", "La ricetta", "Guida", "Chiudi", "undefined") if x in tt]; prova(k + ": in inglese non resta italiano nei comandi", "Two days in Ferrara" in tt and "Lunch" in tt and not it, it)
                await g.click("[data-az=cerca]"); await foto("en-modulo"); tt = await g.inner_text("dialog"); it = [x for x in ("Dove", "giorn", "piedi", "Crea", "Quanto", "Tutt", "Trattorie") if x in tt]; prova(k + ": modulo in inglese", not it, it); await g.keyboard.press("Escape")
                for x in ("bologna-bo", "napoli-na", "milano-mi", "firenze-fi", "roma-rm", "chitignano-ar"):
                    for m in "pa":
                        await apri(f"?lang=en#c={x}&d=2026-12-31&g=3&m={m}")
                        for y in ("V.G[0].righe[0]&&V.G[0].righe[0].x.id", "V.din.locali[0]&&V.din.locali[0].x.id", "V.din.eventi[0]&&V.din.eventi[0].x.id"):
                            await g.evaluate("(()=>{const i=" + y + ";if(i)V.az.scheda(i);V.az.chiudi()})()")
                        for q in (0, 1, 2):
                            await g.evaluate("q=>V.az.giorno(q)", q)
                            for y in ("luoghi", "locali", "eventi"): await g.evaluate("t=>V.az.dintorni(t)", y)
                        await g.evaluate("V.az.piatti();V.az.chiudipiatti()")
                prova(k + ": ogni frase ha il suo inglese", not (manca := {x for x in manca if not re.search(r"^\d+ k?m$|^50 Top|Michelin$|^(Bib Gourmand|Emilia-Romagna a Tavola|Falstaff|Gambero Rosso|Il Golosario|Golosario|Identità Golose|Slow Food)$", x)}), sorted(manca)[:40]); await apri("?lang=en#c=ferrara-fe&d=2026-12-29&g=2&m=p")
                await g.click("#lingua"); await g.wait_for_function("window.V&&V.G"); prova(k + ": il tasto IT torna in italiano sullo stesso viaggio", "Due giorni a Ferrara" in await g.inner_text("h1"))
                await g.goto("about:blank"); await g.goto(U); await g.wait_for_timeout(900); await foto("inizio")
                await g.goto("about:blank"); await g.goto(U + "#c=%3Cimg%3E&t=xx"); await g.wait_for_timeout(500); prova(k + ": un link rotto apre l'inizio", not await st("V.G&&V.G.length"))
                await c.unroute("**/routing.openstreetmap.de/**"); chiamate = []
                async def osrm(r):
                    u = r.request.url; chiamate.append(u); n = u.split("driving/")[1].split("?")[0].split(";"); await r.fulfill(json={"code": "Ok", "routes": [{"legs": [{"distance": 777, "duration": 600}] * (len(n) - 1), "geometry": {"coordinates": [list(map(float, x.split(","))) for x in n]}}]})
                await c.route("**/routing.openstreetmap.de/**", osrm); await apri("#c=ferrara-fe&d=2026-12-30&g=1&m=p"); await g.wait_for_timeout(6000); tt = await g.inner_text("main"); prova(k + ": tempi veri dalle strade", len(chiamate) >= 1 and "stima" not in tt.split("Aggiungi al viaggio")[0], len(chiamate)); await foto("giorno")
                await g.goto(U.replace("viaggio/", "scorri/")); await g.wait_for_selector(".voce", timeout=60000); await g.wait_for_timeout(1500); await g.click("nav.basso [data-v=viaggio]"); await g.wait_for_url("**/viaggio/**"); prova(k + ": il tasto «Viaggio» della guida apre la sezione", True)
                prova(k + ": nessun errore", not err, err[:2]); await c.close()
        await b.close()
    print(f"{male} MALE" if male else "tutto a posto"); sys.exit(1 if male else 0)
asyncio.run(main())
