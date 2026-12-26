#!/usr/bin/env python3
"""Prova dei prototipi «imposta il viaggio» (viaggio/prototipi/): ogni giro pronto si compone, sta nell'area, non ripete un posto, rispetta i temi;
i cinque aspetti si usano toccando davvero i bottoni, su telefono e PC, senza errori né pezzi fuori dallo schermo.  uso: python3 sorgenti/viaggio/prova_temi.py"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
male = []; ok = 0
def prova(n, c, d=""):
    global ok
    if c: ok += 1
    else: male.append(n); print("MALE", n, d)
GIRI = """()=>{const o={n:0,male:[],vuoti:0,ms:0};N.I.giri.forEach((g,i)=>{N.az.giro(i);N.S.g=3;const t=performance.now(),G=N.componi();o.ms=Math.max(o.ms,performance.now()-t);o.n++;const nome=N.titolo(),f=N.dentro(N.S.liv,N.S.area),v=new Set();
 if(!G.length||!G[0].r.length){o.vuoti++;o.male.push('vuoto '+nome);return}
 G.forEach(d=>{let p=0;d.r.forEach(x=>{const k=x.t+x.n+x.la;if(v.has(k))o.male.push('ripetuto '+x.n+' in '+nome);v.add(k);if(x.t==='l'&&!f(x.c))o.male.push('fuori area '+x.n+' in '+nome);if(x.ora<p)o.male.push('ora indietro '+nome);p=x.ora;if(!(x.la>35&&x.la<48&&x.lo>6&&x.lo<19))o.male.push('punto '+x.n)})})});return o}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for nome, w, h in (("telefono", 390, 780), ("telefono piccolo", 360, 640), ("pc", 1280, 760)):
            c = await b.new_context(viewport={"width": w, "height": h}, has_touch=w < 500, is_mobile=w < 500); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:200]))
            await c.route("**/tile.openstreetmap.org/**", lambda r: r.abort())
            await g.goto(f"http://127.0.0.1:{S.server_port}/viaggio/prototipi/#1"); await g.wait_for_function("window.N&&N.pronto", timeout=30000)
            if nome == "telefono":
                r = await g.evaluate(GIRI); prova(f"{r['n']} giri pronti composti", not r["male"], str(r["male"][:6])); prova("giro composto in meno di 1,5 secondi", r["ms"] < 1500, str(r["ms"])); print("giro più lento:", round(r["ms"]), "ms")
                m = await g.evaluate("()=>{const S=N.S;S.liv='zona';S.area=N.I.zone.indexOf('Tuscia');S.g=2;S.voci={};S.voci[N.vk.etruschi]=2;S.voci[N.vk.abbazie]=2;const G=N.componi(),q=G.flatMap(d=>d.r).filter(x=>x.t==='l').map(x=>x.q);return [q.filter(x=>x===N.vk.etruschi).length,q.filter(x=>x===N.vk.abbazie).length]}"); prova("viaggio misto: ci sono tutti e due i temi", min(m) >= 2, str(m))
                x = await g.evaluate("()=>{const S=N.S;S.liv='comune';S.area=N.I.comuni.findIndex(c=>c[0]==='Orvieto');N.az.liv('citta');const a=S.area;N.az.liv('zona');N.az.liv('regione');const r=N.nome();N.az.liv('comune');return [N.I.comuni[a][0],r,S.area!=null]}"); prova("si allarga e si stringe restando lì", x[0] == "Orvieto" and x[1] == "Umbria" and x[2], str(x))
            for i in range(1, 6):
                n = f"{nome}, aspetto {i}: "
                await g.evaluate("()=>{N.S.voci={};N.S.area=N.S.base=null;N.S.liv='zona';N.S.g=2}"); await g.click(f"#scelta [data-v='{i}']"); await g.wait_for_timeout(500)
                prova(n + "niente fuori dallo schermo", await g.evaluate("()=>[...document.querySelectorAll('#main button,#main input')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('[data-sc],svg,.tb')&&(r.left<-1||r.right>innerWidth+1)}).map(e=>e.className+e.textContent.slice(0,20)).join()") == "")
                if i == 2:
                    await g.click("[data-v=tema]"); await g.click(".pn .gett button >> nth=0"); await g.click("[data-v=dove]"); await g.wait_for_timeout(500)
                if i in (1, 2, 5):
                    await g.wait_for_timeout(400); q = g.locator(".eti rect"); prova(n + "etichette sulla cartina", await q.count() >= (3 if w < 380 else 5), str(await q.count())); await q.first.click(); await g.wait_for_timeout(500); prova(n + "toccare la cartina sceglie la zona", await g.evaluate("N.S.area!=null"))
                if i == 1: await g.click(".gett button:not([disabled]) >> nth=0")
                if i == 3: await g.click(".el [data-f=piu] >> nth=0"); await g.click(".cons button >> nth=0")
                if i == 4:
                    a = await g.evaluate("N.nome()"); await g.click("[data-f=avanti] >> nth=0"); await g.wait_for_timeout(1200); prova(n + "scorrere cambia giro", await g.evaluate("N.nome()+N.chiavi()") != a)
                    l = await g.evaluate("N.S.liv"); await g.locator("section").nth(1).locator("[data-f=ampio]").click(); prova(n + "cambia ampiezza", await g.evaluate("N.S.liv") != l)
                    await g.locator("section").nth(1).locator("[data-v=mix]").click(); k = await g.evaluate("N.chiavi().length"); altri = ".fo4 .gett button:not([disabled])[aria-pressed=false]"
                    for mm in ("sacro", "borghi", "gusto", "storia"):
                        await g.click(f".fo4 [data-f=macro][data-v={mm}]")
                        if await g.locator(altri).count(): break
                    await g.click(altri + " >> nth=0"); prova(n + "mescola un secondo tema", await g.evaluate("N.chiavi().length") == k + 1); await g.click(".fo4 .crea")
                if i == 5: await g.locator(".cu input").first.evaluate("e=>{e.value=3;e.dispatchEvent(new Event('change',{bubbles:true}))}"); prova(n + "le proporzioni si vedono", await g.locator(".prop i").count() == 1)
                prova(n + "tema scelto", await g.evaluate("N.chiavi().length>0"))
                await g.locator("[data-f=crea]:visible").nth(1 if i == 4 and False else 0).click() if i != 4 else await g.locator("section").nth(1).locator(".crea").click()
                await g.wait_for_selector("#giro[open] ol li", timeout=8000); prova(n + "il giro si apre con le tappe", await g.locator("#giro ol li").count() >= 3); await g.click("[data-f=gg] >> nth=1"); await g.wait_for_timeout(200); await g.click("[data-f=chiudi]")
            prova(nome + ": nessun errore", not err, str(err[:3])); await c.close()
        await b.close()
    print(f"prova temi: {ok} riuscite, {len(male)} fallite"); sys.exit(1 if male else 0)
asyncio.run(main())
