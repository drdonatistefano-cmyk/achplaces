#!/usr/bin/env python3
"""I locali di Dinners segnalati dalle guide, letti dalla sua pagina scorri (25/12/2026), per dati.py.
uso: python3 sorgenti/viaggio/leggi_dinners.py CARTELLA_achdinners.com USCITA.json"""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=os.path.abspath(sys.argv[1]))); threading.Thread(target=s.serve_forever, daemon=True).start()
    ch = "/usr/bin/google-chrome"
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=ch if os.path.exists(ch) else None, args=["--no-sandbox"]); g = await b.new_page()
        async def h(r):
            x = await r.fetch(); t = await x.text(); assert "let ULT=[];" in t, "la pagina di Dinners è cambiata"
            await r.fulfill(response=x, body=t.replace("let ULT=[];", "let ULT=[];window.__L=function(){return L};", 1), headers={**x.headers, "content-type": "text/html; charset=utf-8"})
        await g.route("**/scorri/", h); await g.goto(f"http://127.0.0.1:{s.server_port}/scorri/#vicino=44.5,11.3,3,x", wait_until="load")
        await g.wait_for_function("()=>window.__L&&__L().filter(x=>x.s>0&&x.la!=null).length>1000", timeout=90000); await g.wait_for_timeout(2000)
        L = await g.evaluate("()=>__L().filter(x=>x.s>0&&x.la!=null).map(x=>({n:x.n,c:x.c,p:x.p,la:x.la,lo:x.lo,s:x.s,cu:x.cu,st:x.st,pz:!!x.pz,g2:x.g2,fam:x.fam,ns:x.ns||0,nb:x.nb||0}))")
        json.dump(L, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False); print("locali segnalati col punto", len(L)); await b.close()
asyncio.run(main())
