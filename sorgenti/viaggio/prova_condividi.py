#!/usr/bin/env python3
"""«Condividi» nel viaggio e «Mescola» (Stefano 29/12/2026 15:01). Il link aperto da un'altra persona deve dare lo stesso viaggio: giorni, date, tappe,
ordine, ore e ristoranti, anche quando il viaggio non è stato toccato. uso: python3 sorgenti/viaggio/prova_condividi.py [--webkit] [--cartella DOVE]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); DOVE = sys.argv[sys.argv.index("--cartella") + 1] if "--cartella" in sys.argv else ""
class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start(); B = f"http://127.0.0.1:{S.server_port}/viaggio/"
fatte = [0, 0]
def prova(ok, che):
    fatte[0] += bool(ok); fatte[1] += 1; print("OK " if ok else "NO ", che)
FOTO = "V.G.map(g=>({d:g.giorno,t:g.righe.map(r=>r.x.id+' '+V.M.hhmm(r.a)),c:g.cena&&g.cena.id,p:g.pranzo&&g.pranzo.id}))"
PRONTO = "window.V&&V.G&&V.G.length"
MODI = {"non toccato": "0", "tappa tolta e giorno in più": "(V.az.togli(V.G[0].righe.find(r=>r.x.t==='luogo').x.id),V.az.piugiorno())",
        "ordine e ora cambiati a mano": "(()=>{const l=V.G[0].righe.map(r=>r.x.id);l.push(l.shift());V.az.ordina(l,l[l.length-1]);const r=V.G[0].righe.find(r=>r.x.t==='luogo');V.az.orario('0|'+r.x.id+'|'+(r.a+30))})()"}
async def main():
    async with async_playwright() as p:
        b = await (p.webkit if "--webkit" in sys.argv else p.chromium).launch(); W = "--webkit" in sys.argv
        async def pagina(w, h, tel=False):
            c = await b.new_context(viewport={"width": w, "height": h}, has_touch=tel, is_mobile=tel, device_scale_factor=2 if tel else 1); g = await c.new_page(); g.err = []
            g.on("pageerror", lambda e: g.err.append(str(e))); await c.route(lambda x: x.startswith("http") and "127.0.0.1" not in x, lambda r: r.abort()); return g
        for nome, u in (("Matera a piedi", "?lang=it#c=matera-mt&d=2027-04-10&g=2&m=p"), ("Siena in auto, inglese", "?lang=en#c=siena-si&d=2027-05-03&g=4&m=a")):
            for modo, fai in MODI.items():
                g = await pagina(1440, 860); await g.goto(B + u); await g.wait_for_function(PRONTO, timeout=60000); await g.wait_for_timeout(500); await g.evaluate(fai); await g.wait_for_timeout(400)
                io = await g.evaluate(FOTO); l = await g.evaluate("V.linkViaggio()"); a = await pagina(390, 800, True); await a.goto(l); await a.wait_for_function(PRONTO, timeout=60000); await a.wait_for_timeout(600); tu = await a.evaluate(FOTO)
                prova(io == tu, f"{nome}, {modo}: chi apre il link vede lo stesso viaggio" + ("" if io == tu else f"\n   mio {io}\n   suo {tu}")); prova(await a.evaluate("V.EN") == ("lang=en" in u) and "&t=" in l and len(l) < 6000, f"{nome}, {modo}: lingua giusta, tappe nel link, {len(l)} caratteri"); prova(not g.err and not a.err, f"{nome}, {modo}: nessun errore {g.err + a.err}")
                await g.context.close(); await a.context.close()
        # un viaggio nato dai temi
        g = await pagina(1440, 860); await g.goto(B + "imposta/?lang=it"); await g.click(".bg"); await g.wait_for_timeout(400); await g.click("#pronti [data-v=scorri]"); await g.wait_for_timeout(800)
        for lg, w, h, tel in (("it", 1470, 840, False), ("it", 390, 700, True), ("en", 320, 568, True)):
            m = await pagina(w, h, tel); await m.goto(B + "imposta/?lang=" + lg); await m.click(".bg"); await m.wait_for_timeout(400); await m.click("#pronti [data-v=scorri]"); await m.wait_for_timeout(800); await m.click(".sc section[data-i='0'] [data-f=mix]"); await m.wait_for_timeout(300); viste = set(); male = []
            for f in ("storia", "arte", "sacro", "borghi", "natura", "gusto", "eventi"):
                await m.click(f".mix [data-f=fam][data-v={f}]"); await m.wait_for_timeout(120)
                r = await m.evaluate("""()=>{const q=s=>document.querySelector(s),R=e=>e.getBoundingClientRect(),p=R(q('.mix')),c=R(q('.mix .crea')),s=R(q('.sc')),l=[...document.querySelectorAll('.mix .gett button')];return {n:l.length,ic:l.map(x=>x.querySelector('svg').innerHTML),alti:l.every(x=>x.offsetHeight>=44&&R(x).right<=p.right),numero:l.every(x=>parseFloat(getComputedStyle(x.querySelector('small')).fontSize)<parseFloat(getComputedStyle(x).fontSize)),tasto:c.bottom<=Math.min(p.bottom,innerHeight)&&c.top>=p.top,coperta:(()=>{const t=R(document.querySelector('.sc section h2'));return t.bottom<=p.top+1||t.right<=p.left+1})(),lato:q('.mcor').scrollWidth-q('.mcor').clientWidth}}""")
                viste |= set(r.pop("ic"))
                if not (r["n"] and r["alti"] and r["numero"] and r["tasto"] and r["coperta"] and r["lato"] <= 0): male.append((f, r))
                if DOVE and f in ("arte", "natura"): await m.screenshot(path=f"{DOVE}/mescola-{w}-{f}.png")
            prova(not male, f"Mescola {lg} {w}: sette categorie in ordine, tasto verde intero, titolo della scheda scoperto {male[:2]}"); prova(len(viste) > 25, f"Mescola {lg} {w}: {len(viste)} icone diverse"); await m.context.close()
        prova(await g.evaluate("Object.keys(ICOVOCI).length===N.I.voci.length&&N.I.voci.every(v=>ICOVOCI[v[1]])"), "ogni tema ha la sua icona")
        await g.click(".sc section[data-i='0'] [data-f=crea]"); await g.wait_for_function(PRONTO, timeout=60000); await g.wait_for_timeout(1000); io = await g.evaluate(FOTO); l = await g.evaluate("V.linkViaggio()"); a = await pagina(390, 800, True); await a.goto(l); await a.wait_for_function(PRONTO, timeout=60000); await a.wait_for_timeout(1000); tu = await a.evaluate(FOTO)
        prova(io == tu, "giro pronto a tema: chi apre il link vede lo stesso viaggio" + ("" if io == tu else f"\n   mio {io}\n   suo {tu}"))
        # il tasto, in ogni schermata a tutto schermo
        for lg, w, h, tel in (("it", 1440, 860, False), ("en", 1470, 840, False), ("it", 390, 800, True), ("en", 320, 568, True)):
            g = await pagina(w, h, tel); n = f"{lg} {w}"; await g.add_init_script("window.dato=null;navigator.share=x=>{window.dato=x;return Promise.resolve()}" if tel else "Object.defineProperty(navigator,'clipboard',{value:{writeText:x=>{window.copiato=x;return Promise.resolve()}}})")
            await g.goto(B + f"?lang={lg}#c=matera-mt&d=2027-04-10&g=2&m=p"); await g.wait_for_function(PRONTO, timeout=60000); await g.wait_for_timeout(500); await g.evaluate("V.az.riepilogo()"); await g.click("#lb"); await g.wait_for_selector(".gv-via"); male = []
            async def guarda(dove, sel):
                r = await g.evaluate("s=>{const b=document.querySelector(s+' .cnd'),r=b.getBoundingClientRect(),o=[...b.parentNode.querySelectorAll('button,b,#fn')].filter(x=>x!==b&&!b.contains(x)&&x.offsetParent);return [b.innerText.trim(),r.top>=0&&r.top<70&&r.right<=innerWidth&&r.left>innerWidth*.4&&r.height>=44,o.every(x=>{const q=x.getBoundingClientRect();return q.right<=r.left+1||q.left>=r.right-1||q.bottom<=r.top||q.top>=r.bottom}),b.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))]}", sel)
                if r != ["Condividi" if lg == "it" else "Share", True, True, True]: male.append((dove, r))
                if DOVE: await g.screenshot(path=f"{DOVE}/condividi-{w}-{dove}.png")
            await guarda("copertina", "#gv"); await g.click(".gv-via"); K = await g.evaluate("LETTORE.capitoli().length")
            for i in (0, 1, 2, K - 1): await g.evaluate(f"LETTORE.vai({i})"); await g.wait_for_timeout(60); await guarda(f"cap{i}", "#gv")
            await g.click("#gv header .cnd"); await g.wait_for_timeout(200)
            if tel: d = await g.evaluate("window.dato"); prova(d and d["url"] == await g.evaluate("V.linkViaggio()") and d["title"], n + ": sul telefono si apre la condivisione del telefono")
            else:
                if DOVE: await g.screenshot(path=f"{DOVE}/condividi-{w}-menu.png")
                v = await g.evaluate("[...document.querySelectorAll('#cmenu>*')].map(x=>[x.innerText.trim(),x.href||''])"); prova([x[0] for x in v] == (["Copia il link", "WhatsApp", "Email"] if lg == "it" else ["Copy link", "WhatsApp", "Email"]) and v[1][1].startswith("https://wa.me/?text=") and "matera-mt" in v[1][1], n + ": sul computer Copia il link, WhatsApp, Email")
                await g.keyboard.press("Escape"); prova(await g.evaluate("!document.querySelector('#cmenu')&&document.querySelector('#gv').open"), n + ": Esc chiude il menu, non la guida"); await g.click("#gv header .cnd"); await g.click("[data-az=copialink]"); prova(await g.evaluate("window.copiato===V.linkViaggio()"), n + ": il link si copia")
            await g.evaluate("document.querySelector('#gv').close();V.az.riepilogo();V.az.fototutte(0)"); await g.wait_for_timeout(300); await guarda("foto", "#fotone"); prova(not male, f"{n}: «Condividi» in alto a destra in copertina, nei capitoli e nelle foto {male[:2]}"); prova(not g.err, f"{n}: nessun errore {g.err}"); await g.context.close()
        await b.close()
asyncio.run(main()); print(f"prova condividi: {fatte[0]}/{fatte[1]}"); sys.exit(fatte[0] != fatte[1])
