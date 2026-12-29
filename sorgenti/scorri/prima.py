#!/usr/bin/env python3
"""Le prime schede e le categorie della videata iniziale, scritte già nella pagina (Stefano 29/12/2026: «più elegante … e più veloce»).
Apre scorri/index.html, prende le schede dei luoghi di primi.json come le disegna la pagina (funzione voce) e la fila delle categorie, e le
scrive in prima.json; costruisci.py le mette nella pagina. Da lanciare quando cambia l'aspetto delle schede o primi.json, poi costruisci.py.
prova_iniziale.py controlla che siano uguali a quelle vere. Uso: python3 sorgenti/scorri/prima.py"""
import asyncio, functools, http.server, json, os, pathlib, sys, threading
from playwright.async_api import async_playwright
QUI = pathlib.Path(__file__).resolve().parent; R = QUI.parent.parent
LEGGI = """()=>({schede:%s.map((x,i)=>SCORRI.voce(x[0],i)),sezioni:document.getElementById('sezioni').innerHTML.replace(/<small>[^<]*<\\/small>/g,'<small></small>')})"""


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def leggi():
    primi = json.loads((QUI / "primi.json").read_text(encoding="utf-8"))["l"]
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=str(R))); threading.Thread(target=s.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get("MOTORE", "chromium")).launch(); g = await b.new_page(locale="it-IT")
        await g.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
        await g.goto(f"http://127.0.0.1:{s.server_port}/scorri/index.html"); await g.wait_for_selector("html.pronta", state="attached", timeout=90000)
        v = await g.evaluate(LEGGI % json.dumps(primi)); await b.close(); return v


if __name__ == "__main__":
    v = asyncio.run(leggi()); (QUI / "prima.json").write_text(json.dumps(v, ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(v["schede"]), "schede scritte in prima.json: ora costruisci.py"); sys.exit(0)
