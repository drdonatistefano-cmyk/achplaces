#!/usr/bin/env python3
"""Prova dell'ora di tappe, pranzo e cena (27/12/2026, Stefano 19:44): nella riga aperta e nella scheda, tasti e menu, link, annulla, eventi fermi.
uso: python3 sorgenti/viaggio/prova_orari.py [cartella per le schermate]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prova_pagina import RADICE, Zitto
import prova_trascina as P
prova = P.prova


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RADICE)); threading.Thread(target=s.serve_forever, daemon=True).start()
    U = f"http://127.0.0.1:{s.server_port}/viaggio/"; F = sys.argv[1] if len(sys.argv) > 1 else None
    async with async_playwright() as p:
        ch = "/usr/bin/google-chrome"; b = await p.chromium.launch(executable_path=ch if os.path.exists(ch) else None, args=["--no-sandbox"])
        for k, w, h in (("tel", 390, 844), ("pc", 1366, 900)):
            for lang in ("it", "en"):
                c = await b.new_context(viewport={"width": w, "height": h}, is_mobile=k == "tel", has_touch=k == "tel", device_scale_factor=2 if F else 1); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)))
                await c.route("**/tile.openstreetmap.org/**", lambda r: r.abort()); await c.route("**/upload.wikimedia.org/**", lambda r: r.abort()); await c.route("**/routing.openstreetmap.de/**", P.strada_finta)
                st = g.evaluate; n = f"{k} {lang}"; await g.goto(U + f"?lang={lang}#c=ravenna-ra&d=2026-12-28&g=2&m=p"); await g.wait_for_function("window.V&&V.G&&V.G[0].rit", timeout=20000); await g.wait_for_timeout(500)
                righe = lambda: st("[...document.querySelectorAll('.lista .r.g')].map(x=>[x.dataset.su,x.querySelector('time').textContent])"); prima = await righe()
                pr, ce = await st("[V.G[0].pranzo.id,V.G[0].cena.id]"); apri = lambda i: st("i=>{const r=[...document.querySelectorAll('.lista .r')].find(x=>x.dataset.su===i);if(!r.classList.contains('ap'))r.querySelector('.rt').click()}", i)
                foto = lambda x: g.screenshot(path=f"{F}/ore-{k}-{lang}-{x}.png") if F else asyncio.sleep(0)
                await apri(pr); await g.wait_for_timeout(400); await foto("pranzo"); await g.select_option(".r.ap .ora-s", "795"); await g.wait_for_timeout(300)
                prova(n + ": il pranzo va alle 13:15, dalla riga aperta", dict(await righe())[pr] == "13:15" and await st("document.querySelectorAll('.r.ap .orar .auto').length") == 1, (await righe()))
                await st("[...Array(17).keys()].map(i=>V.az.orario('0|p|'+(690+i*15)))"); prova(n + ": cambiando l'ora il ristorante resta lo stesso", await st("V.G[0].pranzo.id") == pr); await st("V.az.orario('0|p|795')")
                await g.wait_for_timeout(2500); prova(n + ": con le strade vere resta alle 13:15", dict(await righe())[pr] == "13:15" and [y for _, y in await righe()] == sorted(y for _, y in await righe())); await foto("dopo")
                await g.click(".r.ap .ofila button >> nth=1"); await g.wait_for_timeout(200); prova(n + ": il tasto + porta alle 13:30", dict(await righe())[pr] == "13:30" and await st("!!document.activeElement.closest('.ofila')"))
                await g.click("#detto [data-az=annulla]"); await g.wait_for_timeout(200); prova(n + ": Annulla rimette le 13:15", dict(await righe())[pr] == "13:15")
                await apri(ce); await g.wait_for_timeout(300); await g.click(".r.ap .cmd [data-az=scheda]"); await g.wait_for_timeout(300); await g.select_option("#scheda .ora-s", "1230"); await g.wait_for_timeout(300)
                await st("document.querySelector('#scheda .orasch').scrollIntoView({block:'center'})"); await foto("scheda"); prova(n + ": la cena va alle 20:30, dalla scheda", dict(await righe())[ce] == "20:30" and await g.input_value("#scheda .ora-s") == "1230")
                await st("V.az.chiudi()"); x = await st("V.G[0].righe.filter(r=>r.x.t==='luogo'&&r.ap).pop().x.id"); o = await st("i=>V.M.oreBuone(V.D.id[i],V.G[0].giorno,'',V.O.base)", x)
                await apri(x); await g.wait_for_timeout(200); v = await st("[...document.querySelectorAll('.r.ap .ora-s option')].map(y=>+y.value)"); prova(n + ": di una visita si vedono solo le ore in cui è aperto", all(any(f[0] <= m < f[1] for f in o["ap"]) for m in v), len(v))
                m = o["l"][0]; await g.select_option(".r.ap .ora-s", str(m)); await g.wait_for_timeout(400); prova(n + ": la visita va alla prima ora buona, il pranzo resta", (await st("i=>V.G[0].righe.find(r=>r.x.id===i).a", x)) == m and dict(await righe())[pr] == "13:15", await righe()); await foto("visita")
                z = await righe(); g2 = await c.new_page(); await g2.goto(g.url); await g2.wait_for_function("window.V&&V.G"); prova(n + ": il link riapre le stesse ore", await g2.evaluate("[...document.querySelectorAll('.lista .r.g')].map(x=>[x.dataset.su,x.querySelector('time').textContent])") == z); await g2.close()
                await st("i=>V.az.ordina([...document.querySelectorAll('.lista .r.g')].map(x=>x.dataset.su))", x); await st("V.az.orario('0|p|750')"); await g.wait_for_timeout(200); prova(n + ": anche in un giorno ordinato a mano il pranzo va alle 12:30", dict(await righe())[pr] == "12:30" and await st("V.amano(0)"), await righe())
                await st("V.az.orario('0|p|')"); prova(n + ": «Automatica» toglie l'ora scelta", await st("V.fissata(0,'p')===null"))
                await g.click("[data-az=proposta]"); await g.wait_for_timeout(300); prova(n + ": «Torna alla proposta» toglie anche le ore scelte", [y for y, _ in await righe()] == [y for y, _ in prima] and "&h=" not in g.url)
                await st("""()=>{const l=V.G[0].righe[1].x,e={t:'evento',id:'e:RA:p',tipo:'v',n:'Visita guidata di prova',luogo:'',c:'Ravenna',pv:'RA',dal:'2026-12-28',al:'2026-12-28',ora:'11:00',link:'',q:l.q};V.D.id[e.id]=e;V.D.e.push(e);V.az.nel('0|'+e.id)}"""); await g.wait_for_timeout(300)
                await st("V.az.orario('0|p|765')"); await g.wait_for_timeout(200); prova(n + ": un evento resta alla sua ora, senza maniglia", dict(await righe())["e:RA:p"] == "11:00" and await st("(()=>{const r=[...document.querySelectorAll('.lista .r')].find(x=>x.dataset.su==='e:RA:p');return r.dataset.fermo==='1'&&!r.querySelector('.presa')})()"), await righe())
                await apri("e:RA:p"); await g.wait_for_timeout(200); await foto("evento"); prova(n + ": e la sua riga lo dice, senza menu", await st("!!document.querySelector('.r.ap .orar p')&&!document.querySelector('.r.ap .ora-s')"))
                if lang == "en": prova(n + ": niente italiano nei comandi", not await st("/Pranzo|Cena|Visita|Aperto|ora scelta|Automatica/.test([...document.querySelectorAll('.orar,.r small')].filter(x=>!/prova/.test(x.textContent)).map(x=>x.textContent).join(' '))"))
                prova(n + ": nessun errore, niente fuori dalla pagina", not err and await st("document.documentElement.scrollWidth<=innerWidth"), "; ".join(err)[:200]); await c.close()
        await b.close()
    print("tutto a posto" if not P.male else f"{P.male} MALE"); sys.exit(1 if P.male else 0)

if __name__ == "__main__": asyncio.run(main())
