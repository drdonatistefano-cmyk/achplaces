#!/usr/bin/env python3
"""Prova di come ci si muove (Stefano 1/1/2027 18:02): in auto, in auto e a piedi, a piedi, scelti creando il viaggio e cambiabili dentro; il segno di ogni giorno dice il vero,
tempi e chilometri in vista.  uso: python3 sorgenti/viaggio/prova_mezzi.py [cartella]   (FOTO=cartella)"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def copyfile(self, a, b):
        try: super().copyfile(a, b)
        except (BrokenPipeError, ConnectionResetError): pass  # muto: il browser ha cambiato pagina
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
male = 0; FOTO = os.environ.get("FOTO")
def prova(n, c, d=""):
    global male
    if not c: male += 1
    print("OK  " if c else "MALE", n, "" if c else d)
VERO = "V.G.every((g,i)=>{const z=V.mezzi(i),s=g.righe.map(r=>r.s).filter(s=>s&&s.m>0),a=s.some(x=>!x.piedi)||!!(V.S.tr&&V.S.tr[i]),p=s.filter(x=>x.piedi&&!x.barca).reduce((t,x)=>t+x.m,0)>=3;return !s.length&&!a||z.k===(a?p?'x':'a':'p')})"
VICINI = "siena-si--torre-del-mangia_siena-si--piazza-del-campo_siena-si--duomo-di-siena-e-pavimento"
LONTANI = "siena-si--piazza-del-campo_pisa-pi--torre-pendente"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/"
        for nome, w, h, lg in (("tavoletta", 820, 1180, "it"), ("telefono", 390, 780, "en"), ("computer", 1280, 800, "it")):
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page(); er = []; g.on("pageerror", lambda e: er.append(str(e))); n = nome + ": "; at = g.wait_for_timeout
            async def crea(l, v=None):
                await g.goto(B + f"viaggio/imposta/?lang={lg}&x={l[-4:]}#zona..1...giusto.." + l); await g.wait_for_selector("#carr[open] .mez button", timeout=40000); await at(500)
                if v: await g.locator(f"#carr .mez [data-v={v}]").click(); await at(200)
            async def via():
                await g.click("#carr .crea"); await g.wait_for_url("**/viaggio/**#*", timeout=30000); await g.wait_for_selector("#riepilogo[open]", timeout=30000); await at(600)
            await crea(VICINI); prova(n + "tre modi, con icona, nome e spiegazione", await g.evaluate("[...document.querySelectorAll('#carr .mez button')].map(x=>x.querySelectorAll('svg').length+(x.querySelector('b').textContent.length>4?'':'!')+(x.querySelector('small').textContent.length>6?'':'!')).join()") == "1,2,1")
            prova(n + "in una città sola si parte a piedi", await g.evaluate("N.mezzo()") == "p"); prova(n + "si toccano bene e stanno nello schermo", await g.evaluate("[...document.querySelectorAll('#carr .mez button')].every(e=>{const r=e.getBoundingClientRect();return r.width>=44&&r.height>=44&&r.left>=0&&r.right<=innerWidth&&e.scrollWidth<=e.clientWidth+1})"))
            await crea(LONTANI); prova(n + "luoghi distanti: misto, e solo a piedi non si può", await g.evaluate("N.mezzo()+document.querySelector('#carr .mez [data-v=p]').disabled") == "xtrue")
            if FOTO: await g.screenshot(path=os.path.join(FOTO, nome + "-mezzi1.png"))
            await g.locator("#carr .mez [data-v=a]").click(); prova(n + "la scelta resta nel link", "giusto-a" in g.url); await via()
            prova(n + "in auto arriva al viaggio", await g.evaluate("V.mezzo()+M(0)".replace("M(0)", "new URLSearchParams(location.hash.slice(1)).get('mm')")) == "aa"); prova(n + "il segno di ogni giorno dice il vero", await g.evaluate(VERO))
            prova(n + "nel riepilogo tempi e chilometri in auto, in vista", await g.evaluate("/\\d+ km/.test(document.querySelector('#riepilogo .rie').innerText)&&!!document.querySelector('#riepilogo .rie .ma')&&document.querySelectorAll('#riepilogo .rg h3 .mz').length===V.G.length"))
            if FOTO: await g.screenshot(path=os.path.join(FOTO, nome + "-mezzi2.png"))
            await crea(VICINI); await via(); prova(n + "a piedi: nessun tratto in auto", await g.evaluate("V.mezzo()==='p'&&!V.mezzi().a[0]") and await g.evaluate(VERO)); await g.evaluate("V.az.chiudirie()"); await at(300)
            prova(n + "ogni tratto ha icona, minuti e distanza", await g.evaluate("(()=>{const l=[...document.querySelectorAll('#elenco .tra')];return l.length>1&&l.every(x=>x.querySelector('small').textContent.length>3&&(!x.querySelector('b')||x.querySelector('svg')&&/\\d+ (m|km)$/.test(x.textContent.trim())))})()"))
            prova(n + "la somma in cima è quella dei tratti", await g.evaluate("V.mezzi(V.q).p[0]===V.G[V.q].righe.reduce((s,r)=>s+(r.s&&r.s.m>=1?r.s.m:0),0)")); t0 = await g.evaluate("V.G.map(g=>g.righe.filter(r=>r.x.t==='luogo').map(r=>r.x.id).sort().join()).join('|')")
            prova(n + "i tre tasti del giorno si toccano bene", await g.evaluate("[...document.querySelectorAll('.mu3 button')].every(e=>{const r=e.getBoundingClientRect();return r.width>=44&&r.height>=44})"))
            await g.evaluate("document.querySelector('.mu3 [data-v=a]').click()"); await at(900); prova(n + "si cambia dentro il viaggio e le tappe restano", await g.evaluate("V.mezzo()+new URLSearchParams(location.hash.slice(1)).get('mm')+document.querySelector('.mu3 [data-v=a]').getAttribute('aria-pressed')") == "aatrue" and await g.evaluate("V.G.map(g=>g.righe.filter(r=>r.x.t==='luogo').map(r=>r.x.id).sort().join()).join('|')") == t0 and await g.evaluate(VERO))
            await g.reload(); await g.wait_for_selector(".muo", timeout=30000); await at(500); prova(n + "ricaricando resta", await g.evaluate("V.mezzo()") == "a"); tx = await g.evaluate("document.querySelector('.muo').innerText+document.querySelector('.mu3').getAttribute('aria-label')"); prova(n + "la lingua è una sola", ("Getting around" in tx and "piedi" not in tx) if lg == "en" else "Come ti muovi" in tx, tx)
            if FOTO: await g.screenshot(path=os.path.join(FOTO, nome + "-mezzi3.png"))
            await g.goto(B + f"viaggio/?lang={lg}#c=siena-si&d=2027-05-03&g=2&m=a"); await g.wait_for_selector(".muo", timeout=30000); prova(n + "un link di prima vale ancora", await g.evaluate("V.mezzo()") == "x")
            await g.goto(B + f"viaggio/imposta/?lang={lg}&y=1"); await g.wait_for_function("window.N&&N.ci", timeout=40000); await g.evaluate("N.az.apri('pronti');N.agg()"); await at(700); prova(n + "ogni giro pronto dice come ci si muove", await g.evaluate("(()=>{const l=[...document.querySelectorAll('.pc .gg button')];return l.length>5&&l.every(x=>x.querySelector('.mzr svg')&&x.querySelector('.mzr').textContent.length>5)})()"))
            prova(n + "nessun errore", not er, str(er)); await c.close()
        await b.close()
asyncio.run(main()); sys.exit(1 if male else 0)
