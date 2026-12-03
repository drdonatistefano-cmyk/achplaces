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

SOGLIE = {"primo elenco (s)": 6.0, "tocco categoria (ms)": 400, "tocco aggregatore (ms)": 500, "fotogrammi lenti (%)": 20, "salti del contenuto": 0}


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
        await pg.wait_for_function("document.querySelectorAll('.voce').length>0", timeout=90000)
        primo = await pg.evaluate("performance.now()/1000")
        await pg.wait_for_timeout(2500)

        async def tocco(sel):
            return await pg.evaluate(f"""()=>new Promise(r=>{{const t=performance.now();document.querySelector({sel!r}).click();
                requestAnimationFrame(()=>requestAnimationFrame(()=>r(performance.now()-t)))}})""")
        cat = await tocco("#sezioni button:nth-child(4)")
        await pg.wait_for_timeout(500)
        await tocco("#sezioni button:nth-child(1)")
        await pg.wait_for_timeout(500)
        agg = await tocco(".aggin button:nth-child(2)")
        await pg.wait_for_timeout(500)
        await tocco(".aggin button:nth-child(1)")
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
        await b.close()
    r = {"primo elenco (s)": round(primo, 2), "tocco categoria (ms)": round(cat), "tocco aggregatore (ms)": round(agg),
         "fotogrammi lenti (%)": round(lenti, 1), "salti del contenuto": salti}
    for k, v in r.items():
        print(f"{k:26s} {v:>8}   (soglia {SOGLIE[k]})")
    print(f"{'elementi nella pagina':26s} {nodi:>8}")
    print(f"{'foto scaricate':26s} {peso['foto'][0]:>8}   {peso['foto'][1]//1024} KB")
    print(f"{'altri file':26s} {peso['altro'][0]:>8}   {peso['altro'][1]//1024} KB")
    for n, u in sorted(grossi, reverse=True)[:6]:
        print(f"   {u:40s} {n//1024:>6} KB")
    ko = [k for k, v in r.items() if v > SOGLIE[k]]
    print("velocità:", "OK" if not ko else "LENTO in " + ", ".join(ko))
    return 1 if ko else 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
