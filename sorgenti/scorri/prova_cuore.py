#!/usr/bin/env python3
"""Prova del cuore ovunque (Stefano 2/1/2027 13:53: «il cuore lo devi sempre lasciare quando navigo sulla guida»): borghi, comuni, scheda del comune, pagine dei comuni e luogo aperto
hanno il cuore, che salva un luogo vero della guida e fa comparire «Crea il viaggio».  uso: python3 sorgenti/scorri/prova_cuore.py [cartella]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FOTO = os.environ.get("FOTO")
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def copyfile(self, a, b):
        try: super().copyfile(a, b)
        except (BrokenPipeError, ConnectionResetError): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
male = 0
def prova(n, c, d=""):
    global male
    if not c: male += 1
    print("OK  " if c else "MALE", n, "" if c else d)
FAV = "JSON.parse(localStorage.getItem('fav')||'[]')"
# il cuore si vede, sta dentro il riquadro e niente gli sta sopra
TOCCA = """s=>[...document.querySelectorAll(s)].slice(0,4).map(a=>{let b=a.querySelector('.vcuore');if(!b)return 'manca';let r=b.getBoundingClientRect(),q=a.getBoundingClientRect();if(r.bottom>innerHeight-90||r.top<0)return '';
 let e=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);let i=a.querySelector('.ainfo'),o=i&&i.getBoundingClientRect();return !b.contains(e)?'coperto':r.left<q.left-4||r.right>q.right+4?'fuori':o&&!(o.left>=r.right-9||o.right<=r.left+9)?'sulla i':''}).filter(Boolean)"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/"
        for n, w, h in (("telefono", 390, 844), ("tavoletta", 820, 1180), ("computer", 1280, 800)):
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)))
            await g.goto(B + "scorri/#regione-piemonte"); await g.wait_for_selector(".alede", timeout=40000); await g.wait_for_timeout(1500)
            await g.evaluate("S.ideal=new Set(['borghi']);SCORRI.cambiaZona('regione-piemonte');SCORRI.tutto()"); await g.wait_for_selector(".acard"); await g.wait_for_timeout(900)
            if await g.locator(".acard").count() == 0 or await g.evaluate("!document.querySelector('.acard .an')"): prova(n + ": borghi", False)
            for fo in ("", "medio", "fitto"):
                await g.evaluate("f=>document.querySelector(`[data-fo=\"${f}\"]`).click()", fo); await g.wait_for_timeout(600); x = await g.evaluate(TOCCA, ".acard"); prova(f"{n} {fo or 'grandi'}: il cuore su ogni borgo", not x, str(x))
                if FOTO: await g.screenshot(path=f"{FOTO}/borghi-{n}-{fo or 'grandi'}.png")
            await g.evaluate("document.querySelector('[data-fo=\"\"]').click()"); await g.wait_for_timeout(500)
            v = await g.evaluate("SCORRI.stato.vista"); await g.click(".acard .vcuore >> nth=0"); await g.click(".acard .vcuore >> nth=1"); await g.wait_for_timeout(300)
            x = await g.evaluate("[" + FAV + ",[...document.querySelectorAll('.acard .vcuore.salvato')].length,document.getElementById('fav').hidden,document.getElementById('fav').href,SCORRI.stato.vista," + FAV + ".every(i=>{let p=CUR.find(q=>q.id===i);return p&&p.borgo})]")
            prova(n + ": il cuore del borgo mette il borgo nel viaggio, senza aprirlo", len(x[0]) == 2 and x[1] == 2 and not x[2] and "_".join(x[0]) in x[3] and x[4] == v and x[5], str(x))
            if FOTO: await g.screenshot(path=f"{FOTO}/borghi-{n}-scelti.png")
            await g.click(".acard .vcuore >> nth=0"); prova(n + ": un altro tocco lo toglie", len(await g.evaluate(FAV)) == 1)
            await g.click(".acard .an >> nth=1"); await g.wait_for_selector(".pgrid .voce"); await g.wait_for_timeout(500); x = await g.evaluate("[document.querySelectorAll('.pgrid .voce').length,document.querySelectorAll('.pgrid .voce .vcuore').length,document.querySelectorAll('.pgrid .vcuore.salvato').length]"); prova(n + ": nel borgo ogni luogo ha il cuore e quello scelto è rosso", x[0] > 0 and x[0] == x[1] and x[2] == 1, str(x))
            await g.evaluate("S.ideal.clear();SCORRI.stato.vista='comuni';SCORRI.cambiaZona('provincia-bs');SCORRI.stato.vista='comuni';SCORRI.tutto()"); await g.wait_for_timeout(900); x = await g.evaluate("[document.querySelectorAll('.acard').length,document.querySelectorAll('.acard .vcuore').length]"); prova(n + ": il cuore su ogni comune", x[0] > 5 and x[0] == x[1], str(x))
            await g.evaluate("S.ideal.clear();SCORRI.cambiaZona('tutti');SCORRI.tutto()"); await g.wait_for_timeout(1500); ids = set(await g.evaluate("CUR.map(p=>p.id)")); prova(n + ": la guida intera c'è", len(ids) > 20000, str(len(ids)))
            for pag, sel in (("comune/barolo-cn/", ".lu"), ("comune/bologna-bo/", ".lu"), ("comune/venezia-ve/", ".lu"), ("regione/toscana/", ".lu")):
                if not os.path.isdir(os.path.join(RAD, pag)): continue
                await g.goto(B + pag); await g.wait_for_selector(".lu .cuo"); await g.wait_for_timeout(500)
                x = await g.evaluate("[document.querySelectorAll('.luoghi .lu').length,[...document.querySelectorAll('.luoghi .lu [data-cuo]')].map(b=>b.dataset.cuo),document.documentElement.scrollWidth<=innerWidth]"); q = [i for i in x[1] if i not in ids]
                prova(f"{n} {pag}: il cuore su ogni luogo, col nome giusto", x[0] == len(x[1]) > 0 and x[2] and not q, str((x[0], len(x[1]), x[2], q[:4])))
                k = len(await g.evaluate(FAV)); await g.locator(".luoghi .lu .cuo:not(.si)").first.click(); x = await g.evaluate("[" + FAV + ".length,!!document.querySelector('dialog.sl[open]'),document.querySelector('.viag').hidden]"); prova(f"{n} {pag}: si salva senza aprire", x == [k + 1, False, False], str(x))
                if FOTO: await g.locator(".luoghi").scroll_into_view_if_needed(); await g.screenshot(path=f"{FOTO}/pagina-{n}-{pag.split('/')[1]}.png")
            await g.goto(B + "comune/barolo-cn/"); await g.wait_for_selector(".lu .cuo"); await g.evaluate("localStorage.setItem('fav','[]')"); await g.click(".lu .l2 h3 >> nth=0"); await g.wait_for_selector("dialog.sl[open] .cuo"); await g.click("dialog.sl .cuo"); await g.wait_for_timeout(200)
            if FOTO: await g.screenshot(path=f"{FOTO}/luogo-{n}.png")
            x = await g.evaluate("[" + FAV + ",document.querySelector('dialog.sl .cuo').classList.contains('si'),document.querySelector('.lu .cuo').classList.contains('si')]"); prova(n + ": il luogo aperto si salva", len(x[0]) == 1 and x[1] and x[2], str(x))
            prova(n + ": nessun errore", not err, str(err[:2])); await c.close()
        await b.close()
asyncio.run(main()); sys.exit(1 if male else 0)
