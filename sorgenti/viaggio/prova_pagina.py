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


import datetime
DATA = datetime.date.today() + datetime.timedelta(7 + (2 - datetime.date.today().weekday()) % 7)  # un mercoledì, sempre futuro: con una data fissa la prova cadeva il giorno dopo (31/12/2026)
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
                await g.goto(U); await g.wait_for_url("**/imposta/**"); prova(k + ": senza un viaggio si comincia da «imposta»", True); await g.goto(U + "#dove=lecce-le"); await g.wait_for_function("window.V&&V.G"); await g.click("[data-az=cerca]"); await g.fill("#citta", ""); prova(k + ": senza un posto il tasto è spento", await g.is_disabled("#modulo .vai"))
                await g.click("[data-az=vicino]"); await g.wait_for_timeout(500); prova(k + ": «vicino a me» trova Siena", "Siena" in await g.input_value("#citta")); await g.fill("#citta", "ferr"); await g.click("#sugg button"); await g.click('#modulo [data-k=g][data-v="2"]'); await g.fill("#data", DATA.isoformat()); await g.click("#modulo .vai")
                await g.wait_for_function("window.V&&V.G"); await g.wait_for_timeout(400); a = await giorno(); prova(k + ": il viaggio parte dal modulo", len(a) >= 6 and not await st("document.querySelector('dialog').open"), len(a))
                await st("V.az.cambia(V.G[0].righe[1].x.id)"); a2 = await giorno(); prova(k + ": cambia", a2 != a and len(a2) == len(a))
                await st("V.az.togli(V.G[0].righe[0].x.id)"); prova(k + ": togli", len(await giorno()) == len(a) - 1)
                d = await st("[V.din.luoghi.length,V.din.locali.length,V.din.eventi.length]"); prova(k + ": dintorni pieni", min(d) >= 8, d)
                for t in ("luoghi", "locali", "eventi"):
                    await g.evaluate("t=>V.az.dintorni(t)", t); prova(f"{k}: dintorni, {t}", await g.evaluate("t=>document.body.innerText.includes(V.din[t][0].x.n)", t))
                n = len(await giorno()); await st("V.az.nel('0|'+V.din.eventi[0].x.id)"); await st("V.az.nel('0|'+V.din.luoghi[0].x.id)"); prova(k + ": dai dintorni al giorno", len(await giorno()) == n + 2)
                r = await st("V.din.locali[0].x.id"); await g.evaluate("r=>V.az.tavola('c0|'+r)", r); prova(k + ": un locale dei dintorni per cena", await st("V.G[0].cena.id") == r)
                await st("V.az.filtro('giorno')"); await g.wait_for_timeout(500); await g.click(".lista .r.g .rt >> nth=1"); await g.wait_for_timeout(500); prova(k + ": toccare una tappa la fa brillare", await st("document.querySelectorAll('.ora.brilla').length") == 1)
                z0 = await st("+document.querySelector('.leaflet-tile-pane').childElementCount&&document.querySelector('.leaflet-control-zoom-in').offsetHeight"); prova(k + ": + e − per ingrandire la mappa", z0 >= 34, z0)
                lar = await st("[...document.querySelectorAll('#giorni [role=tab]')].map(x=>Math.round(x.getBoundingClientRect().width)+'x'+Math.round(x.getBoundingClientRect().height))"); prova(k + ": i tasti dei giorni sono uguali", len(set(lar)) == 1, lar)
                gi = await giorno(); g2 = await c.new_page(); await g2.goto(g.url); await g2.wait_for_function("window.V&&V.G"); prova(k + ": il link riapre lo stesso viaggio", await g2.evaluate("V.G[V.q].righe.map(r=>r.x.id).concat(V.G[V.q].sera.map(e=>e.id),V.G[V.q].cena?V.G[V.q].cena.id:[])") == gi); await g2.close()
                await g.evaluate("V.az.giorno(0)")
                # la mappa e i giorni restano in vista scorrendo l'elenco fino in fondo; la pagina non scorre
                for y in (0, 500, 99999):
                    await g.evaluate("y=>{document.querySelector('.lista').scrollTop=y;scrollTo(0,y)}", y); await g.wait_for_timeout(120)
                    v_ = await st("['#carta','#giorni'].every(q=>{const r=document.querySelector(q).getBoundingClientRect();return r.height>40&&r.top>=-1&&r.bottom<=innerHeight+1})"); prova(f"{k}: mappa e giorni in vista a {y}", v_)
                n0 = await st("V.G.map(g=>g.righe.length)"); i_ = await st("V.G[0].righe[0].x.id"); await st("V.az.filtro('giorno')"); await g.click(".lista .r.g .rt >> nth=0"); await g.click(f'.lista [data-az=nel][data-v="1|{i_}"]'); prova(k + ": il tasto 2 sposta la tappa nel giorno 2", await st("V.dove(" + repr(i_) + ")") == 1 and await st("V.G[1].righe.some(r=>r.x.id===" + repr(i_) + ")"), n0)
                await st("V.az.dintorni('luoghi')"); await g.wait_for_timeout(900); prova(k + ": i luoghi che si leggono sono sulla mappa, sfumati", await st("document.querySelectorAll('.velo').length") >= 1); await g.click(".lista .rt >> nth=0"); await g.wait_for_timeout(1100); prova(k + ": toccare un riquadro lo fa brillare sulla mappa, dentro la cornice", await st("(()=>{const b=document.querySelectorAll('.velo.brilla'),m=document.querySelector('#carta').getBoundingClientRect(),a=b[0]&&b[0].getBoundingClientRect();return b.length===1&&a.left>m.left&&a.right<m.right&&a.top>m.top&&a.bottom<m.bottom&&document.querySelectorAll('.r.acceso').length===1&&!document.querySelector('dialog[open]')})()"))
                if F: await g.screenshot(path=f"{F}/{nome}-brilla.png")
                for _ in range(2): await g.click(".leaflet-control-zoom-in"); await g.wait_for_timeout(500)
                prova(k + ": con + il punto acceso resta nella mappa", await st("(()=>{const a=document.querySelector('.velo.brilla').getBoundingClientRect(),m=document.querySelector('#carta').getBoundingClientRect();return a.left>m.left&&a.right<m.right&&a.top>m.top&&a.bottom<m.bottom&&location.hash.length>5})()"))
                await g.click(".lista .r.ap [data-az=scheda]"); nome_ = await g.inner_text("#scheda h2"); prova(k + ": «Scheda» apre la scheda del luogo", len(nome_) > 3 and await g.is_visible("#scheda"), nome_)
                if F: await g.screenshot(path=f"{F}/{nome}-scheda.png")
                await g.click("#scheda .gg >> nth=1"); prova(k + ": dalla scheda al giorno 2, la scheda lo segna", await g.get_attribute("#scheda .gg >> nth=1", "aria-pressed") == "true" and await st("V.dove(V.aperta)") == 1); await g.click("#scheda [data-az=chiudi]"); prova(k + ": la scheda si chiude", not await st("document.querySelector('#scheda').open"))
                await st("V.az.giorno(0)"); await st("V.az.filtro('giorno')"); await g.click(".lista .r.g .rt >> nth=0"); await g.click(".lista .r.ap [data-az=scheda]"); f_ = [await st("V.aperta")]; prova(k + ": la prima scheda non ha la precedente", not await st("!!document.querySelector('.sfoglia .pre')"))
                if F: await g.screenshot(path=f"{F}/{nome}-sfoglia.png")
                while await st("!!document.querySelector('.sfoglia .suc')"): await g.click(".sfoglia .suc"); f_.append(await st("V.aperta"))
                prova(k + ": «Successiva» passa tutte le tappe del giorno in ordine", f_ == await st("V.tappeIds()"), len(f_)); await g.keyboard.press("ArrowLeft"); prova(k + ": «Precedente» torna indietro", await st("V.aperta") == f_[-2]); await g.keyboard.press("Escape")
                await st("V.az.dintorni('eventi')"); await g.click(".lista .rt >> nth=1"); await g.click(".lista .r.ap [data-az=scheda]"); await g.click(".sfoglia .suc"); prova(k + ": negli eventi si scorrono gli eventi", await st("V.aperta===document.querySelectorAll('.lista [data-su]')[2].dataset.su")); await g.keyboard.press("Escape")
                await st("V.az.dintorni('locali')"); await g.click(".lista .piu >> nth=0"); await g.click(".lista .r.ap [data-az=scheda]"); r_ = await st("V.aperta"); await g.click('#scheda .riga >> nth=1 >> text=Pranzo'); prova(k + ": un ristorante a pranzo del giorno 2", await st("V.G[1].pranzo.id") == r_); await g.keyboard.press("Escape")
                await st("V.az.dintorni('luoghi')"); await g.click("[data-az=lente]"); await g.fill("#cercaqui", "schifanoia"); await g.wait_for_timeout(300); prova(k + ": la ricerca per nome trova Schifanoia", "Schifanoia" in await g.inner_text(".lista")); await g.click("[data-az=lente]"); await st("V.az.filtro('giorno')"); await g.wait_for_timeout(400)
                prova(k + ": sigilli e tondini delle guide nel programma e sulla mappa", await st("document.querySelectorAll('.cinque .tg').length===3&&document.querySelectorAll('.r.g .n.logo .tg').length>=2&&document.querySelectorAll('#elenco .guide .sig').length===4&&document.querySelectorAll('.ora.logo .tg').length>=1&&document.querySelectorAll('.firma[href^=\"https://ach\"]').length===document.querySelectorAll('.firma').length"))
                await g.click(".fine [data-az=piatti]"); np = await st("document.querySelectorAll('#piatti .pt').length"); prova(k + ": la scheda dei piatti tipici li ha tutti, prima quelli della città", np >= 8 and np == await st("V.piatti().length") and await st("document.querySelector('#piatti h3').textContent") == "Di Ferrara", np)
                if F: await g.screenshot(path=f"{F}/{nome}-piatti.png")
                await g.click("#piatti [data-v=Dolce]"); prova(k + ": il filtro dei dolci", await st("(()=>{const l=[...document.querySelectorAll('#piatti .pt .meta')];return l.length>0&&l.length<V.piatti().length&&l.every(x=>x.textContent.startsWith('Dolce'))})()")); await g.click("#piatti [data-az=chiudipiatti]"); await g.click("#piattimappa"); prova(k + ": il tondino sulla mappa apre i piatti", await g.is_visible("#piatti")); await g.keyboard.press("Escape")
                await g.click(".fine [data-az=riepilogo]"); prova(k + ": il riepilogo ha tutti i giorni con ore, nomi e pasti", await st("(()=>{const a=[...document.querySelectorAll('#riepilogo .rg')];return a.length===2&&a.every((x,i)=>V.G[i].righe.every(r=>x.innerText.includes(r.x.n))&&(!V.G[i].cena||x.innerText.includes(V.G[i].cena.n)))})()"))
                if F: await g.screenshot(path=f"{F}/{nome}-riepilogo.png")
                await g.click("#riepilogo [data-az=sullamappa] >> nth=1"); await g.wait_for_timeout(500); prova(k + ": dal riepilogo al percorso del giorno 2 a mappa grande", await st("V.q===1&&(V.foglio.si()?document.querySelector('#elenco').getBoundingClientRect().top>innerHeight*.7:document.body.classList.contains('grande'))&&document.querySelector('#carta').clientHeight>innerHeight*.5"))
                if F: await g.screenshot(path=f"{F}/{nome}-grande.png")
                if nome == "pc": await g.click("#striscia .tp>:first-child >> nth=1"); prova(k + ": la striscia accende la tappa sulla mappa", await st("document.querySelectorAll('.ora.qui').length") == 1); await g.keyboard.press("Escape"); prova(k + ": Esc chiude la mappa grande", not await st("document.body.classList.contains('grande')")); await st("V.az.giorno(0)"); await st("V.foglio.alza()"); await g.wait_for_timeout(900)
                copre = """()=>{const r=[...document.querySelectorAll('.ora')].map(x=>x.getBoundingClientRect()),m=document.querySelector('#carta').getBoundingClientRect();let n=0;r.forEach((a,i)=>{if(a.left<m.left-1||a.right>m.right+1||a.top<m.top-1||a.bottom>m.bottom+1)n++;r.slice(i+1).forEach(b=>{if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>3&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>3)n++})});return [n,r.length]}"""; await g.wait_for_timeout(300)
                cc = await g.evaluate(copre); prova(k + ": i cartellini con l'ora non si coprono e stanno nella mappa", cc[0] == 0 and cc[1] >= 5, cc)
                if nome == "tel":      # il foglio: tre altezze col dito, solo transform, e il dito che trascina non preme i filtri
                    top = lambda: st("document.querySelector('#elenco').getBoundingClientRect().top")
                    async def tira(dy, passi=12, pausa=16, x=60):
                        r = await (await g.query_selector(".cinque")).bounding_box(); y = r["y"] + 25; await g.mouse.move(x, y); await g.mouse.down()
                        for q in range(1, passi + 1): await g.mouse.move(x, y + dy * q / passi); await g.wait_for_timeout(pausa)
                        await g.mouse.up(); await g.wait_for_timeout(700)
                    await st("V.az.filtro('luoghi')"); await g.wait_for_timeout(500); a0 = await top(); await tira(-260); a2 = await top(); prova(k + ": il foglio sale col dito", a2 < a0 - 150, (a0, a2)); prova(k + ": trascinando non si cambia filtro", await st("document.querySelector('.cinque [data-v=luoghi]').getAttribute('aria-pressed')") == "true")
                    fondo = await st("(()=>{const l=document.querySelector('.lista');l.scrollTop=1e6;const b=document.querySelector('.lista .nota').getBoundingClientRect(),n=document.querySelector('nav.basso').getBoundingClientRect();return b.bottom<=n.top+2})()"); prova(k + ": da alto si arriva in fondo all'elenco", fondo)
                    await tira(500, 6, 10); a1 = await top(); await tira(400); a3 = await top(); prova(k + ": una spinta in giù abbassa, fino in fondo", a3 > a0 + 100 and a1 > a2, (a1, a3))
                    await st("(()=>{const l=document.querySelector('.lista');l.scrollTop=1e6})()"); await g.click(".man"); await g.wait_for_timeout(700); prova(k + ": la maniglia lo riporta a metà", abs(await top() - a0) < 60)
                    fondo = await st("(()=>{const l=document.querySelector('.lista');l.scrollTop=1e6;const b=document.querySelector('.lista .nota').getBoundingClientRect(),n=document.querySelector('nav.basso').getBoundingClientRect();return b.bottom<=n.top+2})()"); prova(k + ": anche a metà si arriva in fondo all'elenco", fondo)
                    n_ = await st("(()=>{V.az.filtro('tutto');const r=document.querySelectorAll('.lista .r')[5];V.az.riga(r.dataset.su);const b=document.querySelector('.r.ap').getBoundingClientRect(),n=document.querySelector('nav.basso').getBoundingClientRect(),m=document.querySelector('.mani').getBoundingClientRect();return b.bottom<=n.top+1&&b.top>=m.bottom-1})()"); prova(k + ": la riga aperta si vede tutta, comandi compresi", n_)
                    z_ = await st("(()=>{let n=0;const o=new MutationObserver(l=>n+=l.length);o.observe(document.querySelector('.lista'),{childList:true});V.az.riga(document.querySelectorAll('.lista .r')[1].dataset.su);return new Promise(r=>setTimeout(()=>r(n),50))})()"); prova(k + ": toccare una riga ridisegna solo le due righe", z_ == 2, z_)
                    await g.mouse.click(190, 330) if False else await st("V.az.grande(true)"); await g.wait_for_timeout(800); prova(k + ": «Ingrandisci» lascia la cartina quasi intera", await top() > 640); await st("V.foglio.alza()"); await g.wait_for_timeout(800)
                for y, q in (("luoghi", "mus"), ("locali", "pizzeria"), ("eventi", "m")):
                    await st("V.az.filtro('" + y + "')"); a_ = await st("document.querySelectorAll('.lista [data-su]').length"); await st("V.az.sub('" + q + "')"); l_ = await st("[...document.querySelectorAll('.lista [data-su]')].map(x=>V.D.id[x.dataset.su]).every(x=>" + {"mus": "x.cat===1", "pizzeria": "!!x.pz", "m": "x.tipo==='m'"}[q] + ")"); prova(f"{k}: filtro {y}, {q}", a_ >= 8 and l_)
                await st("V.az.filtro('giorno')"); await g.wait_for_timeout(500)
                pr = await st("JSON.stringify(V.G.map(g=>g.righe.map(r=>r.x.id)))"); await st("V.az.filtro('giorno')"); await g.click(".lista .r.g .rt >> nth=0"); await g.click(".lista .r.ap [data-az=togli]"); await g.click("#detto button"); prova(k + ": «Annulla» rimette com'era", await st("JSON.stringify(V.G.map(g=>g.righe.map(r=>r.x.id)))") == pr)
                for da in ("giorno", "tutto", "locali"):      # «Aggiungi» deve fare qualcosa di visibile da qualunque punto, anche se si è già su «Tutto»
                    await st("V.az.filtro('" + da + "')"); await st("V.foglio.si()&&V.foglio.grande(true)"); await g.wait_for_timeout(500); await g.click("nav.basso [data-az=vai]"); await g.wait_for_timeout(700)
                    prova(f"{k}: «Aggiungi» da {da}: elenco aperto, ricerca e istruzione", await st("(()=>{const r=q=>{const b=document.querySelector(q);return b&&b.getBoundingClientRect()},c=r('#cercaqui'),a=r('.lista .guida'),p=[...document.querySelectorAll('.lista .piu')].filter(x=>{const y=x.getBoundingClientRect();return document.elementFromPoint(y.left+22,y.top+22)&&x.contains(document.elementFromPoint(y.left+22,y.top+22))}).length;return !!c&&!!a&&p>=4})()"))
                pr_ = await st("V.G[V.q].righe.length+V.G[V.q].sera.length"); await st("V.az.filtro('luoghi')"); await g.click(".lista .piu >> nth=0"); await g.wait_for_timeout(300); prova(k + ": il + mette il luogo nel giorno", await st("V.G[V.q].righe.length+V.G[V.q].sera.length") == pr_ + 1); await g.click("#detto button"); await st("V.az.filtro('giorno')"); await st("V.foglio.si()&&V.foglio.grande(true)"); await st("V.foglio.si()&&V.foglio.alza()"); await g.wait_for_timeout(700)
                await g.click("[data-az=piugiorno]"); await g.wait_for_timeout(200); prova(k + ": «+ giorno» aggiunge il terzo", await st("V.G.length") == 3 and await st("V.G[2].righe.length") > 0); await g.screenshot(path=f"{F}/{nome}-tre.png") if F else None
                g3 = await c.new_page(); await g3.goto(g.url); await g3.wait_for_function("window.V&&V.G"); prova(k + ": il link tiene i tre giorni ritoccati", await g3.evaluate("V.G.map(g=>g.righe.map(r=>r.x.id).join()).join('/')") == await st("V.G.map(g=>g.righe.map(r=>r.x.id).join()).join('/')")); await g3.close()
                await st("V.az.filtro('giorno')"); await g.click("[data-az=tologiorno]"); prova(k + ": «Elimina questo giorno» torna a due", await st("V.G.length") == 2)
                await g.wait_for_timeout(400); nu = await st("document.querySelectorAll('.leaflet-marker-icon .ora').length"); prova(k + ": la mappa ha tutte le tappe del giorno", nu == await st("V.G[V.q].righe.length+V.G[V.q].sera.length+(V.G[V.q].cena?1:0)"), nu)
                await st("document.querySelector('.leaflet-marker-icon .ora').click()"); prova(k + ": un punto della mappa apre la scheda", await g.is_visible("#scheda")); await g.keyboard.press("Escape")
                await g.evaluate("V.az.giorno(1)"); prova(k + ": secondo giorno", await st("V.q") == 1 and str((DATA + datetime.timedelta(1)).day) in await g.inner_text("#giorni [aria-selected=true]"))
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
                await g.goto("about:blank"); await g.goto(U + "#c=%3Cimg%3E&t=xx"); await g.wait_for_url("**/imposta/**"); prova(k + ": un link rotto apre l'inizio", True); await g.goto(U + "#dove=ferrara-fe"); await g.wait_for_function("window.V&&V.G")
                await c.unroute("**/routing.openstreetmap.de/**"); chiamate = []
                async def osrm(r):
                    u = r.request.url; chiamate.append(u); n = u.split("driving/")[1].split("?")[0].split(";"); await r.fulfill(json={"code": "Ok", "routes": [{"legs": [{"distance": 777, "duration": 600}] * (len(n) - 1), "geometry": {"coordinates": [list(map(float, x.split(","))) for x in n]}}]})
                await c.route("**/routing.openstreetmap.de/**", osrm); await apri("#c=ferrara-fe&d=2026-12-30&g=1&m=p"); await g.wait_for_timeout(6000); tt = await g.inner_text("main"); prova(k + ": tempi veri dalle strade", len(chiamate) >= 1 and "stima" not in tt.split("Aggiungi al viaggio")[0], len(chiamate)); await foto("giorno")
                await g.goto(U.replace("viaggio/", "scorri/")); await g.wait_for_selector(".voce", timeout=60000); await g.wait_for_timeout(1500); await g.click("nav.basso [data-v=viaggio]"); await g.wait_for_url("**/viaggio/**"); prova(k + ": il tasto «Viaggio» della guida apre la sezione", True)
                prova(k + ": nessun errore", not err, err[:2]); await c.close()
        await b.close()
    print(f"{male} MALE" if male else "tutto a posto"); sys.exit(1 if male else 0)
if __name__ == "__main__": asyncio.run(main())
