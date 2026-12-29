#!/usr/bin/env python3
"""Prova di «La guida della tua vacanza» (Stefano 29/12/2026): il PDF creato nel telefono dal riepilogo del viaggio.
Senza rete usa un'enciclopedia finta (stesso formato di Wikipedia); con --vero chiede a Wikipedia davvero e scrive quali voci ha preso (nell'officina di GitHub).
uso: python3 sorgenti/viaggio/prova_libretto.py [--vero] [--cartella DOVE]"""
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
        b = await p.chromium.launch()
        # le regole dei nomi e dei tagli, da sole
        g = await b.new_page(); await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/libretto/LICENZA-inter.txt"); await g.add_script_tag(path=str(RADICE / "viaggio/libretto/guida.js"))
        for n, t, c, v in (("Duomo di Siena", "Duomo di Siena", "Siena", 1), ("Palazzo Spada", "Galleria Spada", "Roma", 0), ("Chiesa di San Rocco", "Chiesa di San Pietro", "Lenna", 0), ("Castello di Thiene", "Castello di Thiene", "Thiene", 1), ("Chiesa di San Giovanni Battista", "Battistero di San Giovanni", "Pisa", 0), ("Museo Civico", "Museo civico (Siena)", "Siena", 1), ("Villa Giulia", "Palazzo Giulia", "Bellagio", 1), ("Torre del Mangia", "Piazza del Campo", "Siena", 0), ("Basilica di San Francesco", "Chiesa di San Francesco (Ferrara)", "Ferrara", 1)):
            r = await g.evaluate("a=>GUIDA_PDF.uguale(a[0],a[1],a[2])", [n, t, c]); prova(bool(r) == bool(v), f"nomi: «{n}» e «{t}» {'sono' if v else 'non sono'} lo stesso ({r})")
        r = await g.evaluate("GUIDA_PDF.frasi('Fu voluta da S. Rocco nel sec. XII. Poi venne il resto della storia, lunga e noiosa.',50)"); prova(r == "Fu voluta da S. Rocco nel sec. XII.", "il taglio finisce sempre a fine frase: " + r)
        r = await g.evaluate("GUIDA_PDF.sezioni('Intro qui.\\n\\n== Origini del nome ==\\nIl nome antico è una riga lunga abbastanza da poter finire per sbaglio nel testo.\\n== Storia ==\\nUna riga di storia abbastanza lunga da restare nel testo.\\n=== Medioevo ===\\nUn\\'altra riga di storia abbastanza lunga da restare nel testo.\\n=== Origine del nome ===\\nIl nome antico è una riga lunga abbastanza da poter finire per sbaglio nel testo.\\n== Note ==\\nNiente di utile, ma lungo abbastanza da poter finire per sbaglio nel testo.')"); prova("Medioevo" not in r["storia"] and "nome antico" not in r["storia"] and "altra riga" in r["storia"] and "Niente" not in str(r), "sezioni di una voce: storia sì, note no")
        await g.close()
        for n, w, h, lin, dove in VIAGGI:
            c = await b.new_context(viewport={"width": w, "height": h}, accept_downloads=True); g = await c.new_page(); err, pesi, chiesti = [], [], []
            g.on("pageerror", lambda e: err.append(str(e))); g.on("request", lambda r: chiesti.append(r.url)); stati = []; g.on("response", lambda r: stati.append(r.status) if "wikipedia.org" in r.url else None); g.on("requestfailed", lambda r: stati.append("rotta") if "wikipedia.org" in r.url else None)
            if not VERO:
                async def finta(rt):
                    q = {k: v[0] for k, v in parse_qs(urlparse(rt.request.url).query).items()}; A = await g.evaluate("[].concat.apply([],V.G.map(g=>V.tappeOra(g).filter(k=>k.x.t==='luogo').map(k=>[k.x.n,k.x.q])))")
                    if q.get("list") == "geosearch":
                        la, lo = map(float, q["gscoord"].split("|")); r = {"geosearch": [{"title": a[0], "dist": 12} for i, a in enumerate(A) if abs(a[1][0] - la) + abs(a[1][1] - lo) < 1e-6 and i % 3] + [{"title": "Fontana Finta", "dist": 3}]}
                    elif q.get("prop") == "coordinates": r = {"pages": [{"title": q["titles"].split("|")[0], "coordinates": [dict(zip(("lat", "lon"), await g.evaluate("V.O.base")))]}]}
                    elif q.get("prop") == "langlinks": r = {"pages": [{"title": q["titles"], "langlinks": [{"lang": "en", "title": "English " + q["titles"]}]}]}
                    else: r = {"pages": [{"title": q["titles"], "extract": FRASE * 6 + "\n\n== Storia ==\n" + FRASE * 14 + "\n== Descrizione ==\n" + FRASE * 9 + "\n== Curiosità ==\n" + FRASE * 5 + "\n== Note ==\nNON DEVE USCIRE " + FRASE}]}
                    await asyncio.sleep(.25); await rt.fulfill(json={"query": r}, headers={"access-control-allow-origin": "*"})
                await g.route("**/*wikipedia.org/**", finta)
            await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/?lang={lin}#{dove}"); await g.wait_for_function("window.V&&V.G&&V.G.length", timeout=60000); await g.wait_for_timeout(1500)
            await g.evaluate("V.az.riepilogo()"); prova(not [u for u in chiesti if "libretto/" in u or "wikipedia.org" in u], n + ": prima del tocco non si scarica niente")
            prova(await g.evaluate("(()=>{var a=document.querySelector('#riepilogo #lb'),r=a.getBoundingClientRect();return a.previousElementSibling.className==='cima'&&r.top<innerHeight*.5&&[...a.querySelectorAll('button,a')].every(b=>b.offsetHeight>=43&&b.getBoundingClientRect().right<=innerWidth)})()"), n + ": il bottone è in cima, tutto nello schermo")
            await g.screenshot(path=str(DOVE / f"{n.replace(' ', '-')}-1.png")); await g.click("[data-az=libretto]"); await g.wait_for_timeout(300); prova(await g.is_visible("#lb progress"), n + ": si vede a che punto è")
            try: await g.wait_for_selector("#lb a.pieno, #lb p[role=status]+button.pieno", timeout=400000)
            except Exception: pass
            ok = await g.query_selector("#lb a.pieno"); prova(ok, n + ": la guida è pronta"); await g.screenshot(path=str(DOVE / f"{n.replace(' ', '-')}-2.png"))
            if not ok: print(err); continue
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
                print("    risposte di Wikipedia:", {x: stati.count(x) for x in set(stati)})
                for a, t in await g.evaluate("V.datiLibretto().then(d=>[].concat.apply([['_zona',(V.ultimoLibretto.wk._zona||{}).t]],d.giorni.map(g=>g.tappe.filter(k=>k.t==='luogo').map(k=>[k.n+' ('+k.c+')',(V.ultimoLibretto.wk[k.id]||{}).t]))))"): print("   ", a, "→", t or "-")
            await g.evaluate("V.az.piudata&&0;V.az.riepilogo()"); prova(await g.is_visible("#lb a.pieno"), n + ": riaprendo il riepilogo la guida è ancora lì"); prova(not err, n + ": nessun errore " + " ".join(err)[:200]); await c.close()
        if not VERO:   # senza rete: la guida si fa lo stesso, coi soli testi della guida
            g = await b.new_page(viewport={"width": 390, "height": 844}); await g.route("**/*wikipedia.org/**", lambda r: r.abort()); await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/?lang=it#c=matera-mt&d=2027-04-10&g=1&m=p"); await g.wait_for_function("window.V&&V.G&&V.G.length", timeout=60000); await g.wait_for_timeout(1000); await g.evaluate("V.az.riepilogo()"); await g.click("[data-az=libretto]"); await g.wait_for_selector("#lb a.pieno", timeout=60000); prova((await g.evaluate("V.ultimoLibretto.conta.voci")) == 0, "Wikipedia ferma: la guida si crea lo stesso")
        await b.close()
asyncio.run(main()); print(f"prova libretto: {sum(esiti)}/{len(esiti)}"); sys.exit(0 if all(esiti) else 1)
