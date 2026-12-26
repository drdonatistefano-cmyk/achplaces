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
        # la pagina scelta (Carrello, 26/12 12:25): quattro varianti, i giri dietro il pulsante, Scorri, posti con poco, e la schermata del viaggio di sempre
        for nome, w, h in (("telefono", 390, 780), ("telefono piccolo", 360, 640), ("pc", 1280, 760)):
            c = await b.new_context(viewport={"width": w, "height": h}, has_touch=w < 500, is_mobile=w < 500, locale="it-IT"); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:200]))
            for x in ("tile.openstreetmap.org", "routing.openstreetmap.de", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
            U = f"http://127.0.0.1:{S.server_port}/viaggio/prototipi/integrato.html"
            for v in range(1, 5):
                n = f"{nome}, carrello {v}: "; await g.goto("about:blank"); await g.goto(U + "#" + str(v)); await g.wait_for_function("window.N&&N.pronto", timeout=30000); await g.wait_for_timeout(400)
                if v % 2 == 0: await g.click("#scelta .rv")
                prova(n + "niente fuori dallo schermo", await g.evaluate("()=>[...document.querySelectorAll('#main button,#main input,header button,header a,nav a,#scelta button')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('[data-sc],svg')&&(r.left<-1||r.right>innerWidth+1)}).map(e=>e.className+e.textContent.slice(0,20)).join()") == "")
                prova(n + "senza temi non si crea", await g.is_disabled(".cr .crea"))
                await g.click(".el .gett button >> nth=0" if v == 4 else ".el [data-f=piu] >> nth=0"); await g.click(".cons button >> nth=0"); k = await g.evaluate("[N.nome(),N.chiavi().join()].join()")
                await g.click("[data-f=pronti]"); prova(n + "giri pronti in elenco", await g.locator("#pronti .gg button").count() >= 4); await g.click("#pronti [data-v=scorri]"); await g.wait_for_timeout(300); await g.click("#pronti [data-f=avanti] >> nth=0"); await g.wait_for_timeout(1000)
                prova(n + "scorrendo si guarda un altro giro", await g.evaluate("[N.nome(),N.chiavi().join()].join()") != k); await g.click("#pronti [data-f=pronti]"); await g.wait_for_timeout(200)
                prova(n + "chiudendo torna il mio carrello", await g.evaluate("[N.nome(),N.chiavi().join()].join()") == k)
                await g.click(".cr .crea"); await g.wait_for_function("window.V&&V.G", timeout=15000); await g.wait_for_timeout(300)
                r = await g.evaluate("[document.querySelector('h1').textContent,V.G.every(x=>x.righe.length>=2),V.G.some(x=>x.righe.some(r=>r.chiuso&&r.x.t==='luogo'&&!V.M.aperto(r.x,x.giorno).length)),!!document.querySelector('.r')]"); prova(n + "si apre la schermata del viaggio già piena", bool(r[0]) and r[1] and r[3], str(r)); prova(n + "nessun luogo chiuso quel giorno", not r[2])
                te = await g.evaluate("document.querySelectorAll('.lista .tema').length"); prova(n + ("con le revisioni ogni tappa dice il suo tema" if v % 2 == 0 else "senza revisioni la schermata resta com'era"), te > 0 if v % 2 == 0 else te == 0 and not await g.evaluate("!!V.TM"), str(te))
                await g.click("nav.basso [data-az=vai]"); await g.wait_for_timeout(500)
                if v % 2 == 0: prova(n + "filtro «I tuoi temi»", await g.locator("[data-az=sub][data-v=tem]").count() == 1); await g.click("#giorni .nuovo"); await g.wait_for_timeout(400); prova(n + "il giorno aggiunto segue i temi", await g.evaluate("V.G[V.q].righe.some(r=>r.x.t==='luogo'&&V.tema(r.x))")); await g.click("nav.basso [data-az=vai]"); await g.wait_for_timeout(400)
                pr = await g.evaluate("V.G[V.q].righe.length+V.G[V.q].sera.length"); await g.click(".lista .piu >> nth=0"); await g.wait_for_timeout(300); prova(n + "il viaggio si rielabora", await g.evaluate("V.G[V.q].righe.length+V.G[V.q].sera.length") >= pr)
                await g.click(".pillola"); await g.wait_for_function("window.N&&N.pronto", timeout=30000); prova(n + "dalla barra si torna alle scelte", await g.evaluate("[N.nome(),N.chiavi().join()].join()") == k)
                if v % 2 == 0: prova(n + "si può riprendere il viaggio che si stava facendo", await g.locator(".ripr").count() == 1)
                await g.click(".pillola"); await g.wait_for_timeout(300); await g.locator(".ds input[data-cerca]").fill("Matera"); await g.click(".ds .sugg button >> nth=0"); prova(n + "dalla testata si cambia posto", await g.evaluate("N.nome()") == "Matera"); await g.click(".fatto"); prova(n + "la testata lo dice", "Matera" in await g.inner_text("#pill"))
            await g.evaluate("()=>{N.S.liv='comune';N.S.area=N.I.comuni.findIndex(c=>c[0]==='Gerace');N.S.voci={};N.S.voci[N.vk.etruschi]=2;N.agg()}"); prova(nome + ": posto con poco, si propone di allargare", await g.locator(".pochi button").count() >= 1); q = await g.evaluate("N.quanti()"); await g.click(".pochi button >> nth=0"); prova(nome + ": allargando i posti crescono", await g.evaluate("N.quanti()") > q)
            if nome == "telefono":
                m = await g.evaluate("""async()=>{const male=[];for(let i=0;i<N.I.giri.length;i++){N.az.giro(i);N.S.g=2;const u=await N.collega('x');if(!u){male.push('vuoto '+N.titolo());continue}const h=new URLSearchParams(u.split('#')[1]),b=(h.get('b')||h.get('c')).split('.');if(h.get('t').split('|').some(x=>!x)||/undefined|null/.test(u)||b.some(x=>!x))male.push(N.titolo()+' '+u.slice(0,200))}return male}"""); prova("ogni giro pronto diventa un viaggio", not m, str(m[:4]))
            prova(nome + ": carrello senza errori", not err, str(err[:3])); await c.close()
        await b.close()
    print(f"prova temi: {ok} riuscite, {len(male)} fallite"); sys.exit(1 if male else 0)
asyncio.run(main())
