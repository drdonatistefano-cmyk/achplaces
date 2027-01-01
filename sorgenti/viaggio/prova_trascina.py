#!/usr/bin/env python3
"""Prova del trascinamento delle tappe (27/12/2026, Stefano 18:34): mouse, dito, tastiera; orari, cartina, link e annulla; giro ad anello.
uso: python3 sorgenti/viaggio/prova_trascina.py [cartella per le schermate]"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import functools, http.server, threading
from prova_pagina import RADICE, Zitto
male = 0


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d != "" else ""))


def strada_finta(r):
    """una strada «vera» senza rete: linee dritte fra i punti chiesti"""
    q = [[float(y) for y in x.split(",")] for x in r.request.url.split("/driving/")[1].split("?")[0].split(";")]
    d = [((a[0] - b[0]) ** 2 * 6200 + (a[1] - b[1]) ** 2 * 12300) ** .5 * 1000 for a, b in zip(q, q[1:])]
    return r.fulfill(json={"code": "Ok", "routes": [{"legs": [{"duration": x / 1.3, "distance": x} for x in d], "geometry": {"coordinates": q}}]}, headers={"access-control-allow-origin": "*"})


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RADICE)); threading.Thread(target=s.serve_forever, daemon=True).start()
    U = f"http://127.0.0.1:{s.server_port}/viaggio/"; F = sys.argv[1] if len(sys.argv) > 1 else None
    async with async_playwright() as p:
        ch = "/usr/bin/google-chrome"; b = await p.chromium.launch(executable_path=ch if os.path.exists(ch) else None, args=["--no-sandbox"])
        for k, w, h in (("tel", 390, 844), ("pc", 1366, 900)):
            for lang in ("it", "en"):
                c = await b.new_context(viewport={"width": w, "height": h}, is_mobile=k == "tel", has_touch=k == "tel", device_scale_factor=2 if F else 1); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)))
                await c.route("**/tile.openstreetmap.org/**", lambda r: r.abort()); await c.route("**/upload.wikimedia.org/**", lambda r: r.abort()); await c.route("**/routing.openstreetmap.de/**", strada_finta)
                st = g.evaluate; n = f"{k} {lang}"; await g.goto(U + f"?lang={lang}#c=ravenna-ra&d=2026-12-28&g=2&m=p"); await g.wait_for_function("window.V&&V.G&&V.G[0].rit", timeout=20000); await g.wait_for_timeout(500)
                ids = lambda: st("[...document.querySelectorAll('.lista .r.g')].map(x=>x.dataset.su)"); linea = lambda: st("V.punti(V.G[V.q]).join('|')"); num = lambda: st("[...document.querySelectorAll('.lista .r.g')].map(x=>x.querySelector('time').textContent)")
                cdp = await c.new_cdp_session(g) if k == "tel" else None

                async def trascina(i, j, puntini=False, dopo=None):
                    await st("document.querySelector('.lista').scrollTop=0")
                    q = await st("[...document.querySelectorAll('.lista .r.g')].map(x=>{const r=x.getBoundingClientRect();return [r.left,r.top,r.width,r.height]})")
                    x = q[i][0] + (20 if puntini else q[i][2] * .5); y = q[i][1] + q[i][3] / 2; y2 = q[j][1] + q[j][3] / 2 + (8 if j > i else -8)
                    if k == "pc":
                        await g.mouse.move(x, y); await g.mouse.down(); await g.mouse.move(x, y + (9 if j > i else -9)); await g.mouse.move(x, y2, steps=8); await g.wait_for_timeout(220)
                        if dopo: await dopo()
                        await g.mouse.up()
                    else:
                        t = lambda tipo, yy: cdp.send("Input.dispatchTouchEvent", {"type": tipo, "touchPoints": [] if tipo == "touchEnd" else [{"x": x, "y": yy}]})
                        await t("touchStart", y); await g.wait_for_timeout(60 if puntini else 420)
                        for z in range(1, 9): await t("touchMove", y + (y2 - y) * z / 8); await g.wait_for_timeout(16)
                        await g.wait_for_timeout(220)
                        if dopo: await dopo()
                        await t("touchEnd", y2)
                    await g.wait_for_timeout(500)
                a = await ids(); la = await linea(); oa = await num(); prova(n + ": la cartina chiude il giro col ritorno", await st("V.G[V.q].rit.length>1&&V.torna(V.G[V.q]).m>0&&/tornare|get back/.test(document.querySelector('#barra').textContent)"))
                foto = (lambda: g.screenshot(path=f"{F}/{k}-{lang}-durante.png")) if F else None
                if k == "tel": await st("V.az.maniglia()"); await g.wait_for_timeout(450)      # foglio alzato: ogni riga ha sopra il suo tratto di strada (1/1/2027)
                await trascina(0, 1, k == "tel", foto); z = await ids(); prova(n + ": la prima tappa scende al secondo posto", z == [a[1], a[0]] + a[2:], [a.index(x) for x in z])
                prova(n + ": cambiano percorso e orari", await linea() != la and sorted(await num()) == await num() and await st("[...document.querySelectorAll('.lista .r.g i.n:not(.logo)')].map(x=>+x.textContent).every((x,i)=>x===i+1)"))
                await g.wait_for_timeout(2600); prova(n + ": la strada vera si rifà da sola", await st("!!V.G[V.q].linea&&V.G[V.q].linea.length>=V.G[V.q].righe.length"))
                if F: await g.screenshot(path=f"{F}/{k}-{lang}-dopo.png")
                g2 = await c.new_page(); await g2.goto(g.url); await g2.wait_for_function("window.V&&V.G"); prova(n + ": il link riapre lo stesso ordine", await g2.evaluate("[...document.querySelectorAll('.lista .r.g')].map(x=>x.dataset.su)") == z); await g2.close()
                pr = await st("V.G[V.q].pranzo.id"); i = z.index(pr); await trascina(i, i - 1); y = await ids(); prova(n + ": il ristorante del pranzo sale di un posto", y.index(pr) == i - 1 and [q for q in y if q != pr] == [q for q in z if q != pr])
                await g.click("#detto [data-az=annulla]"); await g.wait_for_timeout(300); prova(n + ": Annulla rimette com'era", await ids() == z)
                if k == "pc":      # uno strappo in un solo movimento (27/12/2026: sul sito vero la riga restava ferma)
                    q = await st("[...document.querySelectorAll('.lista .r.g')].map(x=>{const r=x.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})"); u = max(i for i, y_ in enumerate(q) if y_[1] < h - 20)
                    await g.mouse.move(*q[u]); await g.mouse.down(); await g.mouse.move(q[2][0], q[2][1] - 6); await g.mouse.up(); await g.wait_for_timeout(300); prova(n + ": anche uno strappo veloce sposta la riga", (await ids()).index(z[u]) == 2); await st("V.az.annulla()")
                ce = await st("V.G[V.q].cena.id"); y = [q for q in z if q != ce]; y.insert(0, ce); await st("l=>V.az.ordina(l)", y); prova(n + ": la cena portata sopra il pranzo diventa il pranzo", await st("[V.G[V.q].pranzo.id,V.G[V.q].cena.id]") == [ce, pr]); await st("V.az.annulla()")
                y = z[1:] + [z[0]]; await st("l=>V.az.ordina(l)", y); await g.wait_for_timeout(200); prova(n + ": una tappa messa sotto la cena resta l'ultima prima della cena", (await ids())[-2:] == [z[0], ce]); await st("V.az.annulla()")
                await g.focus(".presa >> nth=1"); await g.keyboard.press("ArrowUp"); await g.wait_for_timeout(200); prova(n + ": da tastiera, freccia su", await ids() == [z[1], z[0]] + z[2:] and await st("document.activeElement.closest('.r').dataset.su") == z[1])
                nu = await st("V.din.luoghi[0].x.id"); pri = [q for q in await ids()]; await st("i=>V.az.nel('0|'+i)", nu); d = [q for q in await ids() if q != nu]; prova(n + ": aggiungere una tappa non cambia il tuo ordine", [q for q in d if q in pri and q != ce] == [q for q in pri if q != ce], (await ids()).index(nu))
                await st("i=>V.az.togli(i)", nu); prova(n + ": toglierla nemmeno", [q for q in await ids() if q != ce] == [q for q in pri if q != ce])
                await g.click("[data-az=anello]"); await g.wait_for_timeout(300); f = await ids(); prova(n + ": «Riordina ad anello» torna al giro del motore", [q for q in f if not q.startswith("r:")] == [q for q in a if not q.startswith("r:")] and not await st("V.amano(0)"))
                pro = await st("V.G.map(g=>g.righe.map(r=>r.x.id).concat(g.cena.id))")
                await st("i=>{V.az.nel('0|'+i);V.az.togli(V.G[0].righe[0].x.id);V.az.nel('1|'+V.G[0].righe.filter(r=>r.x.t==='luogo')[1].x.id)}", nu); await st("V.az.ordina([...document.querySelectorAll('.lista .r.g')].map(x=>x.dataset.su).reverse())"); await g.wait_for_timeout(300)
                g2 = await c.new_page(); await g2.goto(g.url); await g2.wait_for_function("window.V&&V.G"); await g2.click("[data-az=proposta]"); await g2.wait_for_timeout(300); prova(n + ": «Torna alla proposta» anche riaprendo il link", [q for q in await g2.evaluate("V.G[0].righe.map(r=>r.x.id)") if q[:2] != "r:"] == [q for q in a if q[:2] != "r:"]); await g2.close()
                if F: await g.evaluate("document.querySelector('.lista').scrollTop=0"); await g.screenshot(path=f"{F}/{k}-{lang}-proposta.png")
                await g.click("[data-az=proposta]"); await g.wait_for_timeout(400); prova(n + ": «Torna alla proposta» rimette tappe, ordine e ristoranti", await ids() == a and not await st("document.querySelectorAll('[data-az=proposta]').length"), len(a))
                prova(n + ": la tappa spostata è uscita dall'altro giorno", await st("new Set(E_=V.G.flatMap(g=>g.righe.map(r=>r.x.id))).size===E_.length"))
                await g.click(".lista .r.g .rt >> nth=1"); prova(n + ": un tocco semplice apre ancora la riga", await st("document.querySelectorAll('.r.ap').length") == 1); await g.click(".r.ap .presa"); prova(n + ": un tocco sui puntini la chiude", await st("document.querySelectorAll('.r.ap').length") == 0)
                await st("V.az.giorno(1)"); await g.wait_for_timeout(300)
                if k == "tel" and await st("document.querySelectorAll('.lista .r.g')[2].getBoundingClientRect().bottom>innerHeight-110"): await st("V.az.maniglia()"); await g.wait_for_timeout(450)      # foglio alzato: la terza riga non deve stare sotto la barra
                e = await ids(); await trascina(1, 2); q = await ids(); prova(n + ": anche nel secondo giorno, e il primo non si tocca", q[1] == e[2] and q[2] == e[1] and not await st("V.amano(0)"))
                if k == "tel":      # fermi sul bordo basso, l'elenco scorre da solo
                    await st("document.querySelector('.lista').scrollTop=0"); r_ = await st("(()=>{const r=document.querySelector('.lista .r.g').getBoundingClientRect();return [r.top+r.height/2]})()"); t_ = lambda tipo, yy: cdp.send("Input.dispatchTouchEvent", {"type": tipo, "touchPoints": [] if tipo == "touchEnd" else [{"x": 20, "y": yy}]})
                    await t_("touchStart", r_[0]); await t_("touchMove", r_[0] + 30); await t_("touchMove", 772); await g.wait_for_timeout(1300); prova(n + ": sul bordo l'elenco scorre da solo", await st("document.querySelector('.lista').scrollTop") > 40); await g.keyboard.press("Escape"); await t_("touchEnd", 772); await g.wait_for_timeout(200)
                # un viaggio nato da «Imposta»: la proposta sono le sue tappe
                t_ = [q for q in a if q[:2] != "r:"][:4]; g3 = await c.new_page(); await g3.goto(U + "?x=1#c=ravenna-ra&d=2026-12-28&g=1&m=p&n=Prova&s=x&t=" + "~".join(t_)); await g3.wait_for_function("window.V&&V.G"); v0 = await g3.evaluate("V.G[0].righe.map(r=>r.x.id)")
                await g3.evaluate("V.az.togli(V.G[0].righe[1].x.id)"); await g3.goto(g3.url.replace("x=1", "x=2")); await g3.wait_for_function("window.V&&V.G"); await g3.click("[data-az=proposta]"); await g3.wait_for_timeout(200); prova(n + ": da «Imposta», la proposta sono le tappe arrivate da lì, anche dal link", await g3.evaluate("V.G[0].righe.map(r=>r.x.id)") == v0 and len(v0) >= 4); await g3.close()
                prova(n + ": nessun errore, niente fuori dalla pagina", not err and await st("document.documentElement.scrollWidth<=innerWidth"), "; ".join(err)[:200]); await c.close()
        await b.close()
    print("tutto a posto" if not male else f"{male} MALE"); sys.exit(1 if male else 0)

if __name__ == "__main__": asyncio.run(main())
