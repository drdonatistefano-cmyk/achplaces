#!/usr/bin/env python3
"""Prova della cartina che si ingrandisce e delle icone (Stefano 30/12/2026 11:10-11:11): rotella, due dita, tasti e trascinamento; più comuni senza nomi
sovrapposti o nascosti; un trascinamento non sceglie un posto; ogni scelta ha la sua icona, anche in inglese. uso: python3 sorgenti/viaggio/prova_cartina.py"""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); IMP = os.path.join(RAD, "viaggio", "imposta")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
ok, male = 0, []
def prova(n, v, d=""):
    global ok
    if v: ok += 1
    else: male.append(n); print("NO ", n, d)
VISTA = "document.querySelector('.cart').getAttribute('viewBox').split(' ').map(Number)"
SOPRA = """()=>{const R=x=>x.getBoundingClientRect(),e=[...document.querySelectorAll('.eti text')].map(x=>[x.textContent,R(x)]),c=[...document.querySelectorAll('.ds>*,.ch,.zoom')].map(R).filter(r=>r.width&&r.height),t=(a,b)=>a.left<b.right-1&&a.right>b.left+1&&a.top<b.bottom-1&&a.bottom>b.top+1,m=[];
 e.forEach((a,i)=>{e.slice(i+1).forEach(b=>{if(t(a[1],b[1]))m.push(a[0]+' / '+b[0])});c.forEach(b=>{if(t(a[1],b))m.push(a[0]+' coperto')})});return m}"""
SENZA = """q=>[...document.querySelectorAll(q)].filter(b=>b.getBoundingClientRect().width&&!b.querySelector('svg')).map(b=>b.textContent.trim())"""
async def main():
    d = json.load(open(os.path.join(IMP, "contorni.json"), encoding="utf-8")); prova("confini precisi di 20 regioni, con la fonte", len(d["r"]) == 20 and all(d["r"]) and "ISTAT" in d["fonte"] and d["p"] and d["n"]); prova("confini leggeri", os.path.getsize(os.path.join(IMP, "contorni.json")) < 420e3)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for nome, w, h, lg, minimo in (("pc", 1440, 860, "it", 38), ("pc stretto", 980, 700, "en", 14), ("telefono", 390, 800, "it", 18), ("telefono piccolo", 360, 640, "en", 7)):
            tel = w < 500; n = nome + ": "; c = await b.new_context(viewport={"width": w, "height": h}, has_touch=tel, is_mobile=tel, locale="it-IT"); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:200])); chiesti = []; g.on("request", lambda r: chiesti.append(r.url))
            await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/imposta/?lang={lg}#comune..2.2099-01-02..giusto."); await g.wait_for_function("window.N&&N.pronto", timeout=30000)
            x = await g.evaluate(SENZA, "#sx .livelli button,.riga,.aiuto button,.bg"); prova(n + "ogni scelta ha l'icona", not x, x)
            if tel: await g.click(".pillola")
            await g.wait_for_timeout(500); nomi = g.locator(".eti"); q0 = await nomi.count(); prova(n + "più comuni sull'Italia intera", q0 >= minimo, q0); x = await g.evaluate(SOPRA); prova(n + "Italia: nessun nome sovrapposto o coperto", not x, x[:4])
            prova(n + "i confini precisi non si scaricano prima del bisogno", not any("contorni.json" in u for u in chiesti)); v0 = await g.evaluate(VISTA)
            r = await g.evaluate("(()=>{const r=document.querySelector('.ca').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()"); cx, cy = r[0] + r[2] * .46, r[1] + r[3] * .42
            for _ in range(2): await g.click("[data-z='1']"); await g.wait_for_timeout(450)
            v1 = await g.evaluate(VISTA); prova(n + "il + avvicina", v1[3] < v0[3] * .4, str((v0, v1))); await g.wait_for_timeout(500); prova(n + "da vicino arrivano i confini precisi", any("contorni.json" in u for u in chiesti) and await g.evaluate("document.querySelector('.rg path').getAttribute('d')") == d["r"][0])
            x = await g.evaluate(SOPRA); prova(n + "da vicino: nessun nome sovrapposto o coperto", not x, x[:4])
            if tel:
                cd = await c.new_cdp_session(g); T = lambda t, l: cd.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [{"x": a, "y": z, "id": i} for i, (a, z) in enumerate(l)]})
                await T("touchStart", [(cx - 30, cy), (cx + 30, cy)])
                for k in range(1, 7): await T("touchMove", [(cx - 30 - k * 9, cy), (cx + 30 + k * 9, cy)]); await g.wait_for_timeout(20)
                await T("touchEnd", []); await g.wait_for_timeout(350); v2 = await g.evaluate(VISTA); prova(n + "due dita avvicinano", v2[2] < v1[2] * .6, str((v1, v2)))
                await T("touchStart", [(cx, cy)])
                for k in range(1, 7): await T("touchMove", [(cx - k * 14, cy + k * 5)]); await g.wait_for_timeout(20)
                await T("touchEnd", [])
            else:
                v1 = await g.evaluate(VISTA); await g.mouse.move(cx, cy); await g.mouse.wheel(0, -300); await g.wait_for_timeout(350); v2 = await g.evaluate(VISTA); prova(n + "la rotella avvicina", v2[2] < v1[2] * .9, str((v1, v2)))
                fermo = lambda v: ((v[0] + (cx - r[0]) * v[2] / r[2]), (v[1] + (cy - r[1]) * v[3] / r[3])); a, z = fermo(v1), fermo(v2); prova(n + "e il punto sotto il cursore resta fermo", abs(a[0] - z[0]) < 1 and abs(a[1] - z[1]) < 1, str((a, z)))
                await g.mouse.move(cx, cy); await g.mouse.down(); await g.mouse.move(cx - 60, cy + 20, steps=6); await g.mouse.move(cx - 84, cy + 30, steps=3); await g.mouse.up()
            await g.wait_for_timeout(400); v3 = await g.evaluate(VISTA); prova(n + "trascinando si sposta, senza cambiare misura", v3[0] > v2[0] and abs(v3[2] - v2[2]) < .01, str((v2, v3))); prova(n + "trascinare non sceglie un posto", await g.evaluate("N.S.area===null"))
            q = await nomi.count(); prova(n + "nomi anche da vicino", q >= 5, q); await nomi.nth(q // 2).click(); await g.wait_for_timeout(500); v4 = await g.evaluate(VISTA); prova(n + "toccare un nome lo sceglie e la cartina resta lì", await g.evaluate("N.S.area!==null") and v4 == v3, str((v3, v4)))
            prova(n + "il posto scelto si vede", await g.locator(".eti.on").count() == 1); await g.evaluate("N.fai('voce',0)"); await g.wait_for_timeout(300); prova(n + "aggiungere un tema non sposta la cartina", await g.evaluate(VISTA) == v3); await g.evaluate("N.fai('voce',0)")
            # il tasto può spegnersi mentre lo si preme (lo zoom è al limite): il tocco si dà senza aspettare che sia acceso
            for _ in range(9):
                if await g.locator("[data-z='1']").is_disabled(): break
                await g.evaluate("document.querySelector(\"[data-z='1']\").click()"); await g.wait_for_timeout(500)
            prova(n + "c'è un limite, e non è troppo lontano", await g.locator("[data-z='1']").is_disabled() and min((await g.evaluate(VISTA))[2:]) < 24); prova(n + "i comuni senza spazio restano puntini da toccare", await g.evaluate("document.querySelectorAll('.eti,.solo').length") >= 1)
            await g.click(".tutta"); v5 = None
            for _ in range(12):   # la cartina scivola: su una macchina carica ci mette di più
                await g.wait_for_timeout(300); v5 = await g.evaluate(VISTA)
                if max(abs(a - z) for a, z in zip(v0, v5)) < 1: break
            await g.wait_for_timeout(200); prova(n + "«Tutta Italia» torna all'inizio", max(abs(a - z) for a, z in zip(v0, v5)) < 1 and await g.evaluate("N.S.area===null") and not await g.locator(".tutta").is_visible(), str((v0, v5)))
            for _ in range(4):
                if await g.locator("[data-z='-1']").is_disabled(): break
                await g.evaluate("document.querySelector(\"[data-z='-1']\").click()"); await g.wait_for_timeout(500)
            v6 = await g.evaluate(VISTA); prova(n + "non si va oltre l'Italia", v6[2] <= max(v0[2] * 1.2, 1040 * r[2] / r[3] * 1.4), str(v6))
            x = await g.evaluate("()=>{const t0=performance.now();for(let i=0;i<20;i++)N.agg();return (performance.now()-t0)/20}"); prova(n + "si ridisegna in fretta", x < 120, f"{x:.0f} ms")
            if tel: await g.go_back(); await g.wait_for_timeout(300)
            await g.click(".vc"); await g.click(".alt summary"); x = await g.evaluate(SENZA, "#carr button"); prova(n + "il foglio del viaggio: ogni tasto ha l'icona", not x, x)
            await g.click("[data-f=gd][data-v=slowfood]"); await g.wait_for_timeout(250); x = await g.evaluate("(()=>{const i=getComputedStyle(document.querySelector('[data-f=gd][data-v=slowfood] i'));return [i.color,i.backgroundColor]})()"); prova(n + "la guida scelta si legge, anche col cursore sopra", x == ["rgb(255, 255, 255)", "rgb(31, 107, 79)"], str(x))
            x = await g.evaluate("()=>{const d=document.querySelector('#carr'),r=d.getBoundingClientRect();return [...d.querySelectorAll('button b')].filter(b=>{const q=b.getBoundingClientRect(),p=b.parentNode.getBoundingClientRect();return q.left<r.left||q.right>r.right||b.scrollWidth>p.width+1}).map(b=>b.textContent)}"); prova(n + "nessuna scritta esce", not x, x)
            prova(n + "nessun errore", not err, str(err[:3])); await c.close()
        # la schermata del viaggio: filtri, azioni e modulo
        for w, h in ((1280, 800), (390, 800)):
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page()
            for x in ("tile.openstreetmap.org", "routing.openstreetmap.de", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
            await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/#c=siena-si&d=2099-01-02&g=2&m=p&r=giusto&k=1&n=Siena"); await g.wait_for_function("window.V&&V.G", timeout=20000); await g.click("nav.basso [data-az=vai]"); await g.wait_for_timeout(400); m = []
            for f in ("tutto", "luoghi", "locali", "eventi"): await g.click(f"[data-az=filtro][data-v={f}]"); m += await g.evaluate(SENZA, ".ff button")
            await g.click("[data-az=filtro][data-v=giorno]"); m += await g.evaluate(SENZA, ".fine button"); await g.evaluate("V.az.cerca()"); await g.wait_for_timeout(300); m += await g.evaluate(SENZA, ".scelte [data-k=m],.scelte [data-k=r],.scelte [data-k=i],.scelte [data-k=tp],.scelte [data-k=gd]"); prova(f"viaggio a {w}: filtri, azioni e modulo hanno le icone", not m, m); await c.close()
        await b.close()
    print(f"prova cartina: {ok} riuscite, {len(male)} fallite"); sys.exit(1 if male else 0)
asyncio.run(main())
