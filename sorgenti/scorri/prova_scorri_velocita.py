#!/usr/bin/env python3
"""Velocità del prototipo «Scorri» di Places (Stefano 3/12 11:15: «è molto lenta, va a scatti, fa fatica a caricare»).
Telefono simulato lento (processore 4 volte più lento): misura il primo elenco, il tocco su una categoria e su un livello
dell'aggregatore, lo scorrimento (fotogrammi persi), quanti dati e foto scarica. Stampa i numeri; esce con 1 se superano
le soglie. Uso: python3 sorgenti/scorri/prova_scorri_velocita.py
"""
import asyncio
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import prova_scorri_giro as P  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

SOGLIE = {"primo elenco (s)": 6.0, "tocco categoria (ms)": 400, "tocco aggregatore (ms)": 500, "fotogrammi lenti (%)": 20, "salti del contenuto": 0, "apertura mappa (ms)": 2500, "apertura mappa: blocco più lungo (ms)": 200, "mappa: spostare e zoomare (ms)": 900, "mappa: cerchi che restano fermi (%)": 70}


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        cdp = await pg.context.new_cdp_session(pg)
        await cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        peso = {"foto": [0, 0], "altro": [0, 0]}
        grossi = []

        async def conta(r):
            try:
                n = len(await r.body())
            except Exception:
                return
            k = "foto" if "/f/" in r.url else "altro"
            peso[k][0] += 1
            peso[k][1] += n
            if k == "altro":
                grossi.append((n, r.url.split("/")[-1][:40]))
        pg.on("response", lambda r: asyncio.ensure_future(conta(r)))
        await pg.route("**/*", P.dal_disco)
        t0 = await pg.evaluate("performance.now()") if False else None
        await pg.goto(P.URL)
        await pg.wait_for_function("document.documentElement.classList.contains('pronta')", timeout=90000)
        primo = await pg.evaluate("performance.now()/1000")
        await pg.wait_for_timeout(2500)

        async def tocco(sel):
            return await pg.evaluate(f"""()=>new Promise(r=>{{const t=performance.now();document.querySelector({sel!r}).click();
                requestAnimationFrame(()=>requestAnimationFrame(()=>r(performance.now()-t)))}})""")
        cat = await tocco("#sezioni button:nth-child(4)")
        await pg.wait_for_timeout(500)
        await tocco("#sezioni button:nth-child(1)")
        await pg.wait_for_timeout(500)
        await pg.click("#gruppob")
        agg = await tocco("#foglio [data-g=c]")
        await pg.wait_for_timeout(500)
        await pg.click("#gruppob"); await tocco("#foglio [data-g=p]")
        await pg.wait_for_timeout(800)
        lenti = await pg.evaluate("""()=>new Promise(r=>{const el=document.querySelector('.pagina');let n=0,l=0,ult=performance.now(),t0=ult;
            function f(){const ora=performance.now();if(ora-ult>34)l++;n++;ult=ora;el.scrollTop+=40;if(ora-t0<4000)requestAnimationFrame(f);else r(100*l/n)}requestAnimationFrame(f)})""")
        # v10: scorrendo giù e su (la testata sparisce e torna) il contenuto non deve saltare
        await pg.evaluate("SCORRI.cambiaZona('provincia-bo');SCORRI.tutto()")
        await pg.wait_for_timeout(1500)
        await pg.mouse.move(200, 500)
        salti = 0
        for d in [300, 300, 300, -120, -120, -120, 300, -120]:
            y0 = await pg.evaluate("document.querySelector('.voce:nth-of-type(3)').getBoundingClientRect().top")
            await pg.mouse.wheel(0, d)
            await pg.wait_for_timeout(400)
            y1 = await pg.evaluate("document.querySelector('.voce:nth-of-type(3)').getBoundingClientRect().top")
            sc = await pg.evaluate("document.querySelector('.pagina').scrollTop")
            if sc > 0 and abs((y0 - y1) - d) > 2:
                salti += 1
        nodi = await pg.evaluate("document.getElementsByTagName('*').length")
        # v17: la mappa con tutti i luoghi della zona si apre in fretta e non si blocca quando la si muove
        await pg.evaluate("SCORRI.cambiaZona('tutti');SCORRI.tutto()")
        await pg.wait_for_timeout(800)
        # v22 (Stefano 3/12 19:50 «c'è uno scatto quando la apro»): il blocco più lungo mentre la mappa si apre
        await pg.wait_for_timeout(4000)
        await pg.evaluate("window.__lm=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>__lm=Math.max(__lm,e.duration))).observe({type:'longtask'})")
        tm = await pg.evaluate("performance.now()")
        await pg.click("nav.basso [data-v=mappa]")
        await pg.wait_for_function("SCORRI.punti()>0", timeout=60000)
        apm = await pg.evaluate("performance.now()") - tm
        await pg.wait_for_timeout(1500)
        blocco = await pg.evaluate("__lm")
        await pg.evaluate("window.__lt=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>__lt+=e.duration)).observe({type:'longtask'})")
        await pg.mouse.move(200, 450)
        for dx, dy in [(0, -120), (80, 0), (0, 120)]:
            await pg.mouse.down(); await pg.mouse.move(200 + dx, 450 + dy, steps=8); await pg.mouse.up(); await pg.wait_for_timeout(500)
        for z in (9, 13):
            await pg.evaluate(f"SCORRI.vaiMappa(41.895,12.48,{z})"); await pg.wait_for_timeout(500)
        mov = await pg.evaluate("__lt")
        # v21 (Stefano 3/12 19:37): spostando la mappa i cerchi già visibili restano gli stessi (niente lampeggi)
        await pg.evaluate("SCORRI.vaiMappa(44.49,11.34,9)"); await pg.wait_for_timeout(300)
        a = set(await pg.evaluate("SCORRI.idStrati()"))
        await pg.evaluate("SCORRI.sposta(60,40)"); await pg.wait_for_timeout(200)
        bb = set(await pg.evaluate("SCORRI.idStrati()"))
        fermi = round(100 * len(a & bb) / max(1, len(a)))
        await b.close()
    r = {"primo elenco (s)": round(primo, 2), "tocco categoria (ms)": round(cat), "tocco aggregatore (ms)": round(agg),
         "fotogrammi lenti (%)": round(lenti, 1), "salti del contenuto": salti,
         "apertura mappa (ms)": round(apm), "apertura mappa: blocco più lungo (ms)": round(blocco), "mappa: spostare e zoomare (ms)": round(mov), "mappa: cerchi che restano fermi (%)": fermi}
    for k, v in r.items():
        print(f"{k:26s} {v:>8}   (soglia {SOGLIE[k]})")
    print(f"{'elementi nella pagina':26s} {nodi:>8}")
    print(f"{'foto scaricate':26s} {peso['foto'][0]:>8}   {peso['foto'][1]//1024} KB")
    print(f"{'altri file':26s} {peso['altro'][0]:>8}   {peso['altro'][1]//1024} KB")
    for n, u in sorted(grossi, reverse=True)[:6]:
        print(f"   {u:40s} {n//1024:>6} KB")
    ko = [k for k, v in r.items() if (v < SOGLIE[k] if "fermi" in k else v > SOGLIE[k])]  # «fermi»: almeno la soglia
    print("velocità:", "OK" if not ko else "LENTO in " + ", ".join(ko))
    return 1 if ko else 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
