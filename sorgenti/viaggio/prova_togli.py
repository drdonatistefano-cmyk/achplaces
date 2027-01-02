#!/usr/bin/env python3
"""Prova di tre richieste di Stefano del 2/1/2027: 14:55 il tasto «Foto» in testa a ogni scheda, fra il ritorno e il riepilogo; 14:56 «Togli dal viaggio» su tutte le tappe (luoghi, ristoranti, eventi);
14:57 tolta una tappa si passa alla vicina, che ha ancora «Togli dal viaggio».  uso: python3 sorgenti/viaggio/prova_togli.py [cartella per le schermate]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prova_pagina import RADICE, Zitto
male = 0


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d != "" and not ok else ""))


# ogni tappa del giorno, cena ed eventi compresi
TAPPE = "V.tappeOra(V.G[V.q]).map(k=>k.id)"


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RADICE)); threading.Thread(target=s.serve_forever, daemon=True).start()
    U = f"http://127.0.0.1:{s.server_port}/viaggio/"; F = sys.argv[1] if len(sys.argv) > 1 else None
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for k, w, h in (("piccolo", 320, 640), ("tel", 390, 844), ("pc", 1280, 800)):
            for lang in ("it", "en"):
                n = f"{k} {lang}: "; c = await b.new_context(viewport={"width": w, "height": h}); await c.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort()); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)))
                st = g.evaluate; await g.goto(U + f"?lang={lang}#c=ravenna-ra&d=2027-03-06&g=2&m=p"); await g.wait_for_function("window.V&&V.G&&V.G[0].righe.length", timeout=20000); await g.wait_for_timeout(600)
                await st("""(()=>{let g=V.G[0],l=Object.values(V.D.id).filter(x=>x.t==='locale'&&x.q&&x.id!==(g.pranzo||{}).id);if(!g.cena)V.az.tavola('c0|'+l[0].id);let ev=Object.values(V.D.id).filter(x=>x.t==='evento'&&V.M.giorniEvento(x,V.G[0].giorno)&&V.giornoDi(x.id)<0)[0];if(ev)V.az.nel('0|'+ev.id)})()"""); await g.wait_for_timeout(500)
                l = await st(TAPPE); tipi = await st(f"[...new Set({TAPPE}.map(i=>V.D.id[i].t))].sort()"); prova(n + "nel giorno ci sono luoghi, ristoranti ed eventi", tipi == ["evento", "locale", "luogo"], tipi)
                for i in l:
                    await st("i=>V.az.scheda(i)", i); await g.wait_for_timeout(60)
                    x = await st("""i=>{let s=document.querySelector('#scheda'),f=s.querySelector('.torna2 .fot'),o=[...s.querySelectorAll('.torna2>*')].map(e=>e.getBoundingClientRect()),r=f&&f.getBoundingClientRect();
                        return [!!s.querySelector('[data-az=leva]'),!!f&&/^https:\\/\\/www\\.google\\.com\\//.test(f.href)&&f.href.includes(encodeURIComponent(V.D.id[i].n).slice(0,12)),!!r&&o.indexOf(r)<0&&s.querySelector('.torna2').children[1]===f&&r.height>=44&&r.width>=44,o.every((a,j)=>a.left>=0&&a.right<=innerWidth+.5&&(!j||a.left>=o[j-1].right-.5))]}""", i)
                    if not all(x): prova(n + "scheda di " + i, False, x)
                prova(n + "ogni tappa ha «Foto» in mezzo e «Togli dal viaggio»", True)
                if F: await st("i=>V.az.scheda(i)", l[1]); await g.wait_for_timeout(300); await g.screenshot(path=f"{F}/foto-{k}-{lang}.png"); await st("V.az.scheda(V.G[0].cena.id);document.querySelector('#scheda [data-az=leva]').scrollIntoView()"); await g.wait_for_timeout(300); await g.screenshot(path=f"{F}/cena-{k}-{lang}.png")
                # si tolgono dalla loro scheda un ristorante, un evento e un luogo
                for t in ("locale", "evento", "luogo"):
                    l = await st(TAPPE); i = await st(f"t=>{TAPPE}.filter(i=>V.D.id[i].t===t)[0]", t); await st("i=>V.az.scheda(i)", i); await g.click("#scheda [data-az=leva]"); await g.wait_for_timeout(450)
                    x = await st("i=>[document.querySelector('#scheda').open,V.aperta!==i&&!!V.aperta,V.giornoDi(i),!!document.querySelector('#scheda [data-az=leva]'),document.querySelector('#sch-t').textContent===V.D.id[V.aperta].n,document.querySelector('#scheda>*').scrollTop]", i)
                    prova(n + f"tolto un {t}: si passa alla tappa vicina, che si può togliere", x == [True, True, -1, True, True, 0] and i not in await st(TAPPE), x)
                while len(await st(TAPPE)) > 1 and await st("document.querySelector('#scheda').open"): await g.click("#scheda [data-az=leva]"); await g.wait_for_timeout(200)
                if await st("document.querySelector('#scheda').open"): await g.click("#scheda [data-az=leva]"); await g.wait_for_timeout(300)
                prova(n + "si possono togliere tutte, una dopo l'altra", len(await st(TAPPE)) == 0 and not await st("document.querySelector('#scheda').open"), await st(TAPPE)); prova(n + "nessun errore", not err, err[:2]); await c.close()
        await b.close()
    print("TUTTO OK" if not male else f"{male} NON riuscite"); sys.exit(1 if male else 0)


asyncio.run(main())
