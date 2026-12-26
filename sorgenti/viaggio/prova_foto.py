#!/usr/bin/env python3
"""Prova dei quattro modi del tasto «Foto» (prototipo viaggio/foto-prove.js, 26/12/2026). uso: python3 sorgenti/viaggio/prova_foto.py [cartella per le schermate]
Commons è finto: qui si prova la pagina, non la rete."""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright
RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); male = 0
GIRO = "#c=tuscania-vt&d=2026-12-27&g=2&m=a&r=pieno&k=5&n=Antica+Roma+%2B+Scavi+e+musei+archeologici&tm=romani.scavi"


def prova(n, ok, d=""):
    global male; male += not ok; print(("ok   " if ok else "MALE ") + n + (f"  [{d}]" if d != "" else ""))


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def handle(self):
        try: super().handle()
        except (BrokenPipeError, ConnectionResetError): pass


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=RADICE)); s.handle_error = lambda *a: None; threading.Thread(target=s.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{s.server_port}/viaggio/"; F = sys.argv[1] if len(sys.argv) > 1 else None
    finto = {"query": {"pages": {str(i): {"index": i, "imageinfo": [{"mime": "image/jpeg", "width": 2000, "thumburl": f"{U}../g/{x}.webp", "descriptionurl": f"https://commons.wikimedia.org/wiki/File:{i}", "extmetadata": {"Artist": {"value": "<a href=x>Prova</a>"}, "LicenseShortName": {"value": "CC BY-SA 4.0"}}}]} for i, x in enumerate(["viterbo-vt--palazzo-farnese", "viterbo-vt--piazza-del-plebiscito"], 1)}}}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        for nome, w, h in (("tel", 390, 844), ("pc", 1366, 900)):
            c = await b.new_context(viewport={"width": w, "height": h}, is_mobile=nome == "tel", has_touch=nome == "tel", device_scale_factor=2); g = await c.new_page(); err = []; g.on("pageerror", lambda x: err.append(str(x)))
            for x in ("routing.openstreetmap.de", "tile.openstreetmap.org", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
            await c.route("**/commons.wikimedia.org/w/api.php**", lambda r: r.fulfill(json=finto, headers={"access-control-allow-origin": "*"}))
            for m in (1, 2, 3, 4):
                k = f"{nome} {m}"; st = g.evaluate
                await g.goto("about:blank"); await g.goto(f"{U}?foto={m}{GIRO}"); await g.wait_for_function("window.V&&V.G"); await st("V.az.giorno(1)"); await g.wait_for_timeout(500)
                ids = await st("V.G[1].righe.filter(r=>r.x.t==='luogo').map(r=>[r.x.id,!!V.foto(r.x)])"); con = [i for i, f in ids if f][0]; senza = [i for i, f in ids if not f][0]
                for quale, i in (("con", con), ("senza", senza)):
                    await g.click(f'.lista [data-su="{i}"] .rt'); await g.wait_for_timeout(450)
                    if F and m == 1: await g.screenshot(path=f"{F}/{nome}-0-{quale}.png")
                    ult = await st("(()=>{const l=[...document.querySelectorAll('.r.ap .cmd button')];return l.map(x=>x.textContent)})()"); prova(f"{k}, {quale} foto: il tasto «Foto» sta nella parte gialla, dopo «Togli»", ult[-2:] == ["Togli", "Foto"], ult)
                    gr = """(()=>{const f={};[...document.querySelectorAll('.r.ap .cmd button')].forEach(x=>{const r=x.getBoundingClientRect();(f[Math.round(r.top)]=f[Math.round(r.top)]||[]).push([Math.round(r.left),Math.round(r.right),Math.round(r.width),x.scrollWidth<=x.clientWidth+1])});return Object.keys(f).map(Number).sort((a,b)=>a-b).map(k=>f[k])})()"""
                    file_ = await st(gr); prova(f"{k}, {quale}: tasti giustificati, tre per fila, larghi uguali e senza testo tagliato", [len(x) for x in file_] == [3, 3] and len({(x[0][0], x[-1][1]) for x in file_}) == 1 and len({b[2] for x in file_ for b in x}) <= 2 and all(b[3] for x in file_ for b in x), file_ if len(file_) != 2 else "")
                    await g.click(".r.ap [data-az=foto]"); await g.wait_for_timeout(500)
                    if m != 3:
                        prova(f"{k}, {quale}: nessuna fila di tasti tagliata a metà", await st("(()=>{const m=document.querySelector('.mani').getBoundingClientRect().bottom;return [...document.querySelectorAll('.r.ap .cmd button')].every(x=>{const r=x.getBoundingClientRect();return r.bottom<=m+1||r.top>=m-1})})()"))
                        prova(f"{k}, {quale}: la foto parte dal bordo dei tasti", await st("(()=>{const f=document.querySelector('.fpuna,.fpst'),q=f.classList.contains('fpst')?null:f.getBoundingClientRect(),s=f.querySelector('.qui')||f.firstElementChild,b=[...document.querySelectorAll('.r.ap .cmd button')];if(!q)return Math.abs(s.getBoundingClientRect().left-b[0].getBoundingClientRect().left)<3||f.scrollLeft>0;return Math.abs(q.left-b[0].getBoundingClientRect().left)<2&&Math.abs(q.right-b[2].getBoundingClientRect().right)<2})()"))
                    if m == 1: prova(f"{k}, {quale}: foto o riquadro nella riga", await st("!!document.querySelector('.fpuna" + (" button img" if quale == "con" else ".no a") + "')"))
                    if m == 2: n = await st("document.querySelectorAll('.fpst>button').length"); prova(f"{k}, {quale}: tutte le tappe del giorno, con questa accesa e in vista", n == len(ids) and await st("(()=>{const r=document.querySelector('.fpst .qui').getBoundingClientRect(),s=document.querySelector('.fpst').getBoundingClientRect();return r.left>=s.left-1&&r.right<=s.right+1})()"), n)
                    if m == 3: prova(f"{k}, {quale}: schermo intero sulla foto toccata", await st("(()=>{const l=document.querySelector('.fpgiro');return [...l.children][Math.round(l.scrollLeft/l.clientWidth)].querySelector('strong').textContent})()") == await st(f"V.D.id['{i}'].n"))
                    if m == 4: n = await st("document.querySelectorAll('.fpst>button').length"); prova(f"{k}, {quale}: foto della guida e di Commons", n == (3 if quale == "con" else 2), n)
                    if m != 3: prova(f"{k}, {quale}: il pannello si vede tutto", await st("(()=>{const q=document.querySelector('.fpuna,.fpst').getBoundingClientRect(),n=document.querySelector('nav.basso').getBoundingClientRect(),m=document.querySelector('.mani').getBoundingClientRect();return q.bottom<=(innerWidth<960?n.top:innerHeight)+1&&q.top>=m.bottom-1})()"))
                    if F: await g.screenshot(path=f"{F}/{nome}-{m}-{quale}.png")
                    if m == 3: await g.keyboard.press("ArrowRight"); await g.wait_for_timeout(600); prova(f"{k}, {quale}: si scorre", (await g.inner_text("#fpn")).startswith(str([z for z, _ in ids].index(i) + 2)), await g.inner_text("#fpn")); await g.click("[data-az=fotochiudi]")
                    elif quale == "con": await g.click(".fpuna button, .fpst button >> nth=0"); await g.wait_for_timeout(300); prova(f"{k}: dalla foto allo schermo intero, e si chiude", await st("document.querySelector('#fpvis').open")); await g.click("[data-az=fotochiudi]"); await g.click(".r.ap [data-az=foto]"); prova(f"{k}: ritoccato, si richiude", not await st("!!document.querySelector('.fpuna,.fpst')")); 
            prova(f"{nome}: nessun errore di pagina", not err, err[:3])
        await b.close()
    print("TUTTO OK" if not male else f"{male} prove NON riuscite"); sys.exit(1 if male else 0)

asyncio.run(main())
