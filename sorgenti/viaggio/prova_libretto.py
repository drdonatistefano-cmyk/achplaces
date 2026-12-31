#!/usr/bin/env python3
"""Prova di «La guida della tua vacanza» (Stefano 29/12/2026): il PDF creato nel telefono dal riepilogo del viaggio.
Senza rete usa un'enciclopedia finta (stesso formato di Wikipedia); con --vero chiede a Wikipedia davvero e scrive quali voci ha preso (nell'officina di GitHub).
uso: python3 sorgenti/viaggio/prova_libretto.py [--vero] [--cartella DOVE]"""
import time
import asyncio, base64, functools, http.server, json, re, sys, threading
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from playwright.async_api import async_playwright
RADICE = Path(__file__).resolve().parents[2]; VERO = "--vero" in sys.argv; DOVE = Path(sys.argv[sys.argv.index("--cartella") + 1]) if "--cartella" in sys.argv else Path("/tmp/libretti"); DOVE.mkdir(parents=True, exist_ok=True)
class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=str(RADICE))); threading.Thread(target=S.serve_forever, daemon=True).start()
esiti = []
def prova(ok, che): esiti.append(bool(ok)); print("OK " if ok else "NO ", che, flush=True)
FRASE = "Il testo di prova racconta la fondazione dell'edificio nel sec. XII, voluta da S. Rocco e finita nel 1320 d.C. con molte aggiunte. "
VIAGGI = [("telefono", 390, 844, "it", "c=matera-mt&d=2027-04-10&g=2&m=p"), ("telefono piccolo", 320, 640, "it", "c=siena-si&d=2027-05-03&g=7&m=a"), ("PC inglese", 1280, 860, "en", "c=ferrara-fe&d=2027-04-10&g=1&m=p")]
if VERO: VIAGGI += [("lago", 390, 844, "it", "c=como-co&d=2027-05-08&g=3&m=a"), ("Roma", 390, 844, "it", "c=roma-rm&d=2027-05-08&g=2&m=p"), ("paese", 390, 844, "it", "c=thiene-vi&d=2027-05-08&g=2&m=a"), ("Firenze inglese", 390, 844, "en", "c=firenze-fi&d=2027-05-08&g=2&m=p")]
async def main():
    async with async_playwright() as p:
        b = await (p.webkit if "--webkit" in sys.argv else p.chromium).launch()
        # le regole dei nomi e dei tagli, da sole
        g = await b.new_page(); await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/libretto/LICENZA-inter.txt"); await g.add_script_tag(path=str(RADICE / "viaggio/libretto/guida.js"))
        for n, t, c, v in (("Duomo di Siena", "Duomo di Siena", "Siena", 1), ("Palazzo Spada", "Galleria Spada", "Roma", 0), ("Chiesa di San Rocco", "Chiesa di San Pietro", "Lenna", 0), ("Castello di Thiene", "Castello di Thiene", "Thiene", 1), ("Chiesa di San Giovanni Battista", "Battistero di San Giovanni", "Pisa", 0), ("Museo Civico", "Museo civico (Siena)", "Siena", 1), ("Villa Giulia", "Palazzo Giulia", "Bellagio", 1), ("Torre del Mangia", "Piazza del Campo", "Siena", 0), ("Basilica di San Francesco", "Chiesa di San Francesco (Ferrara)", "Ferrara", 1)):
            r = await g.evaluate("a=>GUIDA_PDF.uguale(a[0],a[1],a[2])", [n, t, c]); prova(bool(r) == bool(v), f"nomi: «{n}» e «{t}» {'sono' if v else 'non sono'} lo stesso ({r})")
        r = await g.evaluate("GUIDA_PDF.frasi('Fu voluta da S. Rocco nel sec. XII. Poi venne il resto della storia, lunga e noiosa.',50)"); prova(r == "Fu voluta da S. Rocco nel sec. XII.", "il taglio finisce sempre a fine frase: " + r)
        r = await g.evaluate("GUIDA_PDF.sezioni('Intro qui.\\n\\n== Origini del nome ==\\nIl nome antico è una riga lunga abbastanza da poter finire per sbaglio nel testo.\\n== Storia ==\\nUna riga di storia abbastanza lunga da restare nel testo.\\n=== Medioevo ===\\nUn\\'altra riga di storia abbastanza lunga da restare nel testo.\\n=== Origine del nome ===\\nIl nome antico è una riga lunga abbastanza da poter finire per sbaglio nel testo.\\n== Note ==\\nNiente di utile, ma lungo abbastanza da poter finire per sbaglio nel testo.')"); prova("Medioevo" not in r["storia"] and "nome antico" not in r["storia"] and "altra riga" in r["storia"] and "Niente" not in str(r), "sezioni di una voce: storia sì, note no")
        T = lambda *l: {"zona": "Baunei", "giorni": [{"tappe": [{"t": "luogo", "id": i, "c": c, "rk": r, "foto": {"grande": i} if f else None} for i, c, r, f in l]}]}
        for che, x, v in (("tappe anche a Ferrara: solo foto di Baunei", T(("estense", "Ferrara", 1, 1), ("goloritze", "Baunei", 9, 1), ("mariolu", "Baunei", 12, 1)), ["goloritze", "mariolu"]), ("una sola foto di lì", T(("estense", "Ferrara", 1, 1), ("goloritze", "Baunei", 9, 1)), ["goloritze", "goloritze"]),
                          ("nessuna foto di lì: niente foto di un'altra città", T(("estense", "Ferrara", 1, 1), ("grotta", "Baunei", 9, 0)), ["estense", None])):
            r = await g.evaluate("x=>{const f=GUIDA_PDF.fotoZona(x);return [f.cop&&f.cop.id,f.zona&&f.zona.id]}", x); prova(r == v, f"foto d'apertura, {che} ({r})")
        await g.close()
        for n, w, h, lin, dove in VIAGGI:
            c = await b.new_context(viewport={"width": w, "height": h}, accept_downloads=True, has_touch=w < 700, device_scale_factor=2 if w < 700 else 1); g = await c.new_page(); err, pesi, chiesti = [], [], []
            g.on("pageerror", lambda e: err.append(str(e))); g.on("request", lambda r: chiesti.append(r.url)); stati = []; g.on("response", lambda r: stati.append(r.status) if "wikipedia.org" in r.url else None); g.on("requestfailed", lambda r: stati.append("rotta") if "wikipedia.org" in r.url else None)
            via = asyncio.Event()
            if not VERO:
                async def finta(rt):
                    q = {k: v[0] for k, v in parse_qs(urlparse(rt.request.url).query).items()}; A = await g.evaluate("[].concat.apply([],V.G.map(g=>V.tappeOra(g).filter(k=>k.x.t==='luogo').map(k=>[k.x.n,k.x.q])))")
                    if q.get("list") == "geosearch":
                        la, lo = map(float, q["gscoord"].split("|")); r = {"geosearch": [{"title": a[0], "dist": 12} for i, a in enumerate(A) if abs(a[1][0] - la) + abs(a[1][1] - lo) < 1e-6 and i % 3] + [{"title": "Fontana Finta", "dist": 3}]}
                    elif q.get("prop") == "coordinates": r = {"pages": [{"title": q["titles"].split("|")[0], "coordinates": [dict(zip(("lat", "lon"), await g.evaluate("V.O.base")))]}]}
                    elif q.get("prop") == "langlinks": r = {"pages": [{"title": q["titles"], "langlinks": [{"lang": "en", "title": "English " + q["titles"]}]}]}
                    else: r = {"pages": [{"title": q["titles"], "extract": FRASE * 6 + "\n\n== Storia ==\n" + FRASE * 14 + "\n== Descrizione ==\n" + FRASE * 9 + "\n== Curiosità ==\n" + FRASE * 5 + "\n== Note ==\nNON DEVE USCIRE " + FRASE}]}
                    await via.wait(); await asyncio.sleep(.1); await rt.fulfill(json={"query": r}, headers={"access-control-allow-origin": "*"})
                await g.route("**/*wikipedia.org/**", finta)
            await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/?lang={lin}#{dove}"); await g.wait_for_function("window.V&&V.G&&V.G.length", timeout=60000); await g.wait_for_timeout(1500)
            await g.evaluate("V.az.riepilogo()"); prova(not [u for u in chiesti if "libretto/" in u or "wikipedia.org" in u], n + ": prima del tocco non si scarica niente")
            prova(await g.evaluate("(()=>{var a=document.querySelector('#riepilogo #lb'),c=a.closest('.lb'),r=c.getBoundingClientRect();return c.previousElementSibling.classList.contains('scal')&&r.height>=150&&r.right<=innerWidth&&[...c.querySelectorAll('button')].length===2&&[...c.querySelectorAll('button')].every(b=>b.getBoundingClientRect().height>=44&&b.scrollWidth<=b.clientWidth)})()"), n + ": il libretto viene subito dopo la scaletta, con «Sfoglia» e «Stampa»")
            await g.screenshot(path=str(DOVE / f"{n.replace(' ', '-')}-1.png")); T0 = time.time(); await g.click("#lb"); await g.wait_for_selector("#gv[open]", timeout=20000)
            prova(await g.evaluate("!!document.querySelector('#gv .gv-a i')||!!document.querySelector('#gv .gv-via')"), n + ": la copertina si apre subito")
            try: await g.wait_for_selector("#gv .gv-via", timeout=400000)
            except Exception: pass
            ok = await g.query_selector("#gv .gv-via"); prova(ok, n + ": la guida è pronta"); T0 = time.time() - T0; prova(await g.evaluate("(()=>{const c=getComputedStyle(document.querySelector('#gv'));return c.backgroundSize==='cover'&&c.backgroundRepeat==='no-repeat'&&c.backgroundImage!=='none'})()"), n + ": in copertina la miniatura riempie lo schermo, una sola"); prova(T0 < 2.5, f"{n}: si legge subito, senza aspettare Wikipedia ({T0:.1f} s)"); await g.screenshot(path=str(DOVE / f"{n.replace(' ', '-')}-2.png"))
            if not ok: print(err); continue
            # la lettura: tutti i capitoli in ordine, col tasto Avanti; niente si muove di lato, niente resta tagliato
            tocca = g.tap if w < 700 else g.click
            await tocca(".gv-via")
            # la storia arriva mentre si legge: ciò che si sta leggendo non si sposta
            dove_e = "(()=>{const d=document.querySelector('#gv'),r=d.querySelector('h2').getBoundingClientRect();return [Math.round(r.top),Math.round(r.left)]})()"
            if not VERO:
                await g.evaluate("LETTORE.vai(3)"); prova(await g.is_visible("#gv .gv-at") or await g.evaluate("!!document.querySelector('#gv .gv-at')"), n + ": senza storia il capitolo si legge già e lo dice"); prima = await g.evaluate(dove_e); await g.screenshot(path=str(DOVE / f"{n.replace(' ', '-')}-attesa.png"))
                via.set(); await g.wait_for_function("!document.querySelector('#gv .gv-at')", timeout=20000); prova(await g.evaluate(dove_e) == prima, n + ": la storia arriva e la pagina resta ferma"); 
            await g.wait_for_function("V.guidaPronta()", timeout=400000); prova(await g.evaluate("(LETTORE.vai(0),!document.querySelector('#gv .gv-at'))"), n + ": tutte le storie sono arrivate")
            K = await g.evaluate("LETTORE.capitoli()"); male = []; LETTI = []
            for i, k in enumerate(K):
                await g.wait_for_timeout(60)
                r = await g.evaluate("""()=>{const d=document.querySelector('#gv'),m=d.querySelector('main'),b=d.getBoundingClientRect(),v=[...d.querySelectorAll('button,a')].filter(x=>x.offsetParent);return {n:d.querySelector('header b').textContent,lato:Math.max(d.scrollWidth-d.clientWidth,m.scrollWidth-m.clientWidth,document.documentElement.scrollWidth-innerWidth),pag:scrollY,cima:m.scrollTop,x:b.left,fuori:v.filter(x=>{const r=x.getBoundingClientRect();return r.right>b.right+1||r.left<b.left-1}).length,piccoli:v.filter(x=>x.tagName==='BUTTON'&&x.offsetHeight<44).length,t:m.innerText,piede:Math.round(b.bottom-d.querySelector('footer').getBoundingClientRect().bottom)}}""")
                if i == 0: pag0, x0 = r["pag"], r["x"]
                if r["n"] not in (f"{i + 1} di {len(K)}", f"{i + 1} of {len(K)}") or r["lato"] > 0 or r["cima"] or r["fuori"] or r["piccoli"] or r["pag"] != pag0 or r["x"] != x0 or r["piede"]: male.append((k, {a: b for a, b in r.items() if a != "t"}))
                LETTI.append(r["t"]); 
                if i in (0, 1, 2, 3, len(K) - 1): await g.screenshot(path=str(DOVE / f"{n.replace(' ', '-')}-cap{i:02d}.png"))
                if i == 3: await g.evaluate("document.querySelector('#gv main').scrollTop=520;document.querySelector('#gv article').scrollTop=520"); await g.wait_for_timeout(120); await g.screenshot(path=str(DOVE / f"{n.replace(' ', '-')}-cap{i:02d}b.png"))
                if w < 900 or i < len(K) - 1: await tocca(".gv-av")
            prova(not male, f"{n}: {len(K)} capitoli uno dopo l'altro, fermi nello schermo {male[:2]}")
            prova(await g.evaluate("[...document.querySelectorAll('#gv .gv-n button,#gv .gv-nl button')].filter(x=>x.offsetParent).length") == len(K), n + ": l'indice c'è, completo")
            if w >= 900:   # sul computer: indice sempre a sinistra, la rotella scorre ovunque, dati pratici di fianco al testo
                await g.evaluate("LETTORE.vai(3)"); await g.mouse.move(w * .4, h * .5); await g.mouse.wheel(0, 400); await g.wait_for_timeout(400)
                r = await g.evaluate("""()=>{const q=s=>document.querySelector('#gv '+s),R=s=>q(s).getBoundingClientRect(),g=q('').getBoundingClientRect;return {gira:q('main').scrollTop,cur:q('.gv-nl [aria-current]').dataset.n,nav:R('nav').right<=R('main').left+1,fianco:R('.gv-pr').left>=R('.gv-tx').right,pieno:document.querySelector('#gv').offsetWidth===innerWidth&&document.querySelector('#gv').offsetHeight===innerHeight,larga:R('.gv-tx').width}}""".replace("g=q('').getBoundingClientRect;",";").replace(",;",";"))
                prova(r["gira"] > 100 and r["cur"] == "3" and r["nav"] and r["fianco"] and r["pieno"] and r["larga"] > 400, f"{n}: sul computer indice, testo e dati pratici insieme {r}"); await g.keyboard.press("ArrowRight"); prova((await g.inner_text("#gv header b")).startswith("5 "), n + ": le frecce della tastiera voltano pagina"); await g.screenshot(path=str(DOVE / f"{n.replace(' ', '-')}-indice.png"))
            await tocca(f'#gv {".gv-n" if w < 900 else ".gv-nl"} [data-n="2"]'); await g.wait_for_timeout(60); prova((await g.inner_text("#gv header b")).startswith("3 "), n + ": dall'indice si va al capitolo giusto")
            await tocca("#gv .gv-ie"); await g.wait_for_timeout(60); prova((await g.inner_text("#gv header b")).startswith("2 "), n + ": Indietro torna indietro di uno"); await tocca("#gv .gv-p button"); await g.wait_for_timeout(60); prova((await g.inner_text("#gv header b")).startswith("3 "), n + ": dal programma del giorno si apre la tappa")
            letto = " ".join(LETTI); prova("NON DEVE USCIRE" not in letto and not re.search(r"undefined|NaN|\[object|&amp;|&#", letto), n + ": testi della lettura puliti"); prova("Wikipedia" in letto, n + ": Wikipedia citata nella lettura")
            await g.evaluate(f"LETTORE.vai({len(K) - 1})"); prova(not [u for u in chiesti if "jspdf" in u], n + ": il programma del PDF si scarica solo per salvare"); await tocca("[data-az=librettopdf]"); await g.wait_for_selector(".gv-s a[download], .gv-s [data-az=librettodai]", timeout=90000); prova(True, n + ": il PDF si può salvare")
            await tocca("#gv header [data-x]"); await g.wait_for_timeout(200); await g.evaluate("V.az.stampalibretto()"); await g.wait_for_timeout(700); prova(await g.is_visible("#gv .gv-s .gv-stampa, #gv .gv-s [data-az=librettodai]"), n + ": «Stampa la guida» porta al PDF pronto da stampare")
            f = DOVE / f"{n.replace(' ', '-')}.pdf"; f.write_bytes(base64.b64decode(await g.evaluate("V.ultimoLibretto.output('datauristring').split(',')[1]"))); k = await g.evaluate("V.ultimoLibretto.conta")
            import pymupdf as fitz
            D = fitz.open(f); T = [x.get_text() for x in D]; tutto = " ".join(" ".join(T).split()); nomi = await g.evaluate("[].concat.apply([],V.G.map(g=>V.tappeOra(g).map(k=>k.x.n)))")
            prova(len(D) == k["pagine"] and 6 < len(D) < 140, f"{n}: {len(D)} pagine, {k['luoghi']} luoghi, {k['voci']} voci, {k['foto']} foto, {f.stat().st_size // 1024} KB")
            sp = lambda s: re.sub(r"[^a-z0-9]", "", s.lower()); manca = [x for x in nomi if sp(re.sub(r"[^\x00-\xff]", "", x))[:30] not in sp(tutto)]; prova(not manca, f"{n}: tutte le {len(nomi)} tappe ci sono {manca}")
            prova("NON DEVE USCIRE" not in tutto and not re.search(r"undefined|NaN|\[object|<span|&amp;|google\.com/search", tutto), n + ": testo pulito")
            prova(all(x["page"] < len(D) for y in D for x in y.get_links() if x["kind"] == 1) and all(len([x for x in D[i].get_links() if x["kind"] == 1]) >= 2 for i in range(1, len(D))), n + ": indice e tasti portano a pagine vere")
            fuori = [i + 1 for i, y in enumerate(D) for bl in y.get_text("blocks") if bl[0] < 5 or bl[2] > y.rect.width - 5 or bl[3] > y.rect.height]; prova(not fuori, f"{n}: niente fuori dai bordi {fuori[:5]}")
            vuote = [i + 1 for i, x in enumerate(T) if i > 1 and len(x) < 150]; prova(len(vuote) <= len(D) * .12, f"{n}: quasi nessuna pagina vuota {vuote[:8]}")
            prova((k["voci"] == 0) or "Wikipedia" in tutto and "CC BY-SA 4.0" in tutto, n + ": Wikipedia citata con la licenza")
            if lin == "en": prova("Il testo della guida" not in tutto and "Contents" in tutto and "Perché" not in tutto, n + ": in inglese")
            if VERO:
                (DOVE / f"{n.replace(' ', '-')}-wk.json").write_text(json.dumps(await g.evaluate("V.guidaPronta()"), ensure_ascii=False))
                print("    risposte di Wikipedia:", {x: stati.count(x) for x in set(stati)})
                for a, t in await g.evaluate("V.datiLibretto().then(d=>[].concat.apply([['_zona',(V.guidaPronta()._zona||{}).t]],d.giorni.map(g=>g.tappe.filter(k=>k.t==='luogo').map(k=>[k.n+' ('+k.c+')',(V.guidaPronta()[k.id]||{}).t]))))"): print("   ", a, "→", t or "-")
            await g.evaluate("LETTORE.vai(3)"); segno = await g.inner_text("#gv h2"); await tocca("#gv header [data-x]"); await g.wait_for_timeout(200); prova(await g.is_visible("#riepilogo #lb") and (await g.inner_text("#lb")) in ("Continua a leggere", "Continue reading"), n + ": chiudendo si torna al riepilogo"); await tocca("#lb"); await g.wait_for_timeout(200); prova(await g.is_visible("#gv footer"), n + ": riaprendo si riprende da dov'era")
            prova(await g.inner_text("#gv h2") == segno, n + ": la guida tiene il segno"); await tocca("#gv header [data-x]"); await g.evaluate("(()=>{const f=V.tappeOra;V.tappeOra=g=>f(g).map(k=>Object.assign({},k,{a:k.a+7}))})()"); await g.evaluate("V.az.riepilogo()"); await g.wait_for_timeout(150); await tocca("#lb"); await g.wait_for_timeout(500)
            prova(await g.inner_text("#gv h2") == segno and await g.is_visible("#gv footer"), n + ": se cambiano le ore la guida si aggiorna e tiene il segno"); prova(not [u for u in chiesti if "object" in u or "undefined" in u], n + ": nessun indirizzo sbagliato"); prova(not err, n + ": nessun errore " + " ".join(err)[:200]); await c.close()
        if not VERO:   # senza rete: la guida si fa lo stesso, coi soli testi della guida
            # «Stampa la guida» senza averlo mai aperto: dalla copertina fino alla stampa (31/12/2026)
            g = await b.new_page(viewport={"width": 1280, "height": 800}); await g.route("**/*wikipedia.org/**", lambda r: r.abort()); await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/?lang=it#c=matera-mt&d=2027-04-10&g=1&m=p"); await g.wait_for_function("window.V&&V.G&&V.G.length", timeout=60000); await g.evaluate("V.az.riepilogo()"); await g.click(".lbs"); await g.wait_for_selector(".gv-stampa", timeout=90000)
            prova(await g.evaluate("(async()=>{const a=document.querySelector('.gv-stampa'),b=await (await fetch(a.href)).blob();return a.target==='_blank'&&b.type==='application/pdf'&&b.size>20000})()"), "«Stampa la guida» dal riepilogo, mai aperto prima: PDF pronto da aprire e stampare"); await g.close()
            g = await b.new_page(viewport={"width": 390, "height": 844}); await g.route("**/*wikipedia.org/**", lambda r: r.abort()); await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/?lang=it#c=matera-mt&d=2027-04-10&g=1&m=p"); await g.wait_for_function("window.V&&V.G&&V.G.length", timeout=60000); await g.wait_for_timeout(1000); await g.evaluate("V.az.riepilogo()"); await g.click("#lb"); await g.wait_for_selector("#gv .gv-via", timeout=60000); await g.wait_for_function("V.guidaPronta()", timeout=60000); prova(await g.evaluate("Object.keys(V.guidaPronta()).length") == 0, "Wikipedia ferma: la guida si crea lo stesso")
        await b.close()
asyncio.run(main()); print(f"prova libretto: {sum(esiti)}/{len(esiti)}"); sys.exit(0 if all(esiti) else 1)
