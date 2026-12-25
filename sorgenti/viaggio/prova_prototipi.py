#!/usr/bin/env python3
"""Prova dei tre prototipi del viaggio (casa, tavola, sfoglia; 25/12/2026): partenza, tasti, dintorni, link, telefono e PC.
uso: python3 sorgenti/viaggio/prova_prototipi.py [cartella per le schermate]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); male = 0


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d != "" else ""))


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RADICE)); threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}/viaggio/"
    async with async_playwright() as p:
        ch = "/usr/bin/google-chrome"; b = await p.chromium.launch(executable_path=ch if os.path.exists(ch) else None, args=["--no-sandbox"])
        for nome, w, h in (("tel", 390, 844), ("pc", 1366, 900)):
            for v in ("casa", "tavola", "sfoglia"):
                c = await b.new_context(viewport={"width": w, "height": h}, is_mobile=nome == "tel"); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e))); k = f"{v} {nome}"
                for x in ("routing.openstreetmap.de", "tile.openstreetmap.org", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
                az = lambda a, n=0: g.evaluate("([a,n])=>{const l=[...document.querySelectorAll('[data-az='+a+']')];l[n].click()}", [a, n]); st = lambda q: g.evaluate(q)
                giorno = lambda: st("V.G[V.q].righe.map(r=>r.x.id).concat(V.G[V.q].sera.map(e=>e.id),V.G[V.q].cena?V.G[V.q].cena.id:[])")
                await g.goto(U + v + "/"); await g.wait_for_selector("[data-az=parti]"); await g.click("[data-az=cerca]"); await g.fill("#citta", "ferr"); await g.click("#sugg button"); await g.click('#modulo [data-k=g][data-v="2"]'); await g.fill("#data", "2026-12-30"); await g.click("#modulo .vai")
                await g.wait_for_function("window.V&&V.G"); await g.wait_for_timeout(400); a = await giorno(); prova(k + ": il viaggio parte dal modulo", len(a) >= 6 and not await st("document.querySelector('dialog').open"), len(a))
                await st("V.az.cambia(V.G[0].righe[1].x.id)"); a2 = await giorno(); prova(k + ": cambia", a2 != a and len(a2) == len(a))
                await st("V.az.togli(V.G[0].righe[0].x.id)"); prova(k + ": togli", len(await giorno()) == len(a) - 1)
                d = await st("[V.din.luoghi.length,V.din.locali.length,V.din.eventi.length]"); prova(k + ": dintorni pieni", min(d) >= 8, d)
                if v == "tavola": await g.evaluate("V.az.menu('dintorni')")
                if v == "sfoglia": await az("apridint")
                for t in ("luoghi", "locali", "eventi"):
                    await g.evaluate("t=>V.az.dintorni(t)", t); prova(f"{k}: dintorni, {t}", await g.evaluate("t=>document.body.innerText.includes(V.din[t][0].x.n)", t))
                n = len(await giorno()); await st("V.az.metti(V.din.eventi[0].x.id)"); await st("V.az.metti(V.din.luoghi[0].x.id)"); prova(k + ": dai dintorni al giorno", len(await giorno()) == n + 2)
                r = await st("V.din.locali[0].x.id"); await g.evaluate("r=>V.az.cena(r)", r); prova(k + ": un locale dei dintorni per cena", await st("V.G[0].cena.id") == r)
                gi = await giorno(); g2 = await c.new_page(); await g2.goto(g.url); await g2.wait_for_function("window.V&&V.G"); prova(k + ": il link riapre lo stesso viaggio", await g2.evaluate("V.G[V.q].righe.map(r=>r.x.id).concat(V.G[V.q].sera.map(e=>e.id),V.G[V.q].cena?V.G[V.q].cena.id:[])") == gi); await g2.close()
                await g.evaluate("V.az.giorno(1)"); prova(k + ": secondo giorno", await st("V.q") == 1 and "31" in await g.inner_text("body"))
                prova(k + ": niente scorrimento di lato", await st("document.documentElement.scrollWidth<=innerWidth"), await st("document.documentElement.scrollWidth"))
                pic = await st("[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().height<40&&b.innerText).map(b=>b.innerText).slice(0,4)"); prova(k + ": tasti comodi", not pic, pic)
                bad = await st("[...document.querySelectorAll('main a')].map(a=>a.href).filter(h=>!/^http/.test(h))"); prova(k + ": collegamenti buoni", not bad, bad[:2])
                await g.goto("about:blank"); await g.goto(U + v + "/#c=chitignano-ar&d=2026-12-29&g=1&m=p"); await g.wait_for_function("window.V&&V.G"); await g.wait_for_timeout(300); d = await st("[V.din.luoghi.length,V.din.locali.length,V.din.eventi.length]"); prova(k + ": paese piccolo, i dintorni riempiono la pagina", d[0] >= 8 and d[1] >= 4, d)
                prova(k + ": nessun errore", not err, err[:2]); await c.close()
        await b.close()
    print(f"{male} MALE" if male else "tutto a posto"); sys.exit(1 if male else 0)
asyncio.run(main())
