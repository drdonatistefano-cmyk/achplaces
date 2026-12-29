#!/usr/bin/env python3
"""Scelte e filtri con le icone (Stefano 29/12/2026 21:49-21:50: «una cosa elegante con le icone», «non voglio dei filtri così», «dappertutto»): ogni tipo di luogo ha la sua icona,
tutte diverse; ogni regione e provincia della guida ha la sua sagoma; in assistente e filtri le voci stanno in colonne pari e non si sovrappongono.  Uso: python3 sorgenti/scorri/prova_icone.py"""
import asyncio, functools, http.server, json, os, pathlib, sys, threading
from playwright.async_api import async_playwright
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import prima
male = 0
# le voci di una griglia: stessa colonna = stesso centro, nessun nome sopra un altro, l'icona o la sagoma c'è
GRI = """s=>{const m=[];document.querySelectorAll(s+' .gri').forEach(g=>{const c=new Set(),r=[...g.children].filter(b=>b.offsetParent);if(!r.length)return;const L=r[0].getBoundingClientRect().width;
 r.forEach((b,i)=>{const q=b.getBoundingClientRect();c.add(Math.round(q.left));if(Math.abs(q.width-L)>1)m.push('larga '+b.textContent);const v=b.querySelector('i svg,.fe svg');if(!v||!v.children.length||v.getBoundingClientRect().width<20)m.push('senza icona '+b.textContent);
  const n=b.querySelector('b,.fl'),z=r[i+1];if(n&&z&&Math.abs(z.getBoundingClientRect().top-q.top)<2){const a=document.createRange();a.selectNodeContents(n);const d=document.createRange();d.selectNodeContents(z.querySelector('b,.fl'));if(a.getBoundingClientRect().right>d.getBoundingClientRect().left-1)m.push('si toccano '+n.textContent+' e '+z.textContent)}});
 if(c.size>7)m.push('colonne '+c.size)});return document.querySelector(s+' .gri')?m:['nessuna griglia']}"""


def prova(n, x):
    global male; male += bool(x); print(("MALE " if x else "ok   ") + n + (f"  {x[:5]}" if x else ""))


async def main():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(prima.Zitto, directory=str(prima.R))); s.handle_error = lambda *a: None; threading.Thread(target=s.serve_forever, daemon=True).start(); B = f"http://127.0.0.1:{s.server_port}/scorri/index.html?lang="
    async with async_playwright() as p:
        b = await getattr(p, os.environ.get("MOTORE", "chromium")).launch()
        for w, h, q in ((320, 640, "it"), (390, 780, "it"), (390, 780, "en"), (820, 1180, "it"), (1440, 860, "en")):
            n = f"{w} {q}: "; c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:160])); await c.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
            await g.goto(B + q); await g.wait_for_selector("html.pronta", state="attached", timeout=60000)
            await g.click("#filtrib"); await g.click("#filtrifoglio [data-m=sub]"); await g.wait_for_timeout(300); prova(n + "filtri, tutti i tipi", await g.evaluate(GRI, "#filtrifoglio"))
            if w == 390 and q == "it":
                t = dict(await g.evaluate("[...document.querySelectorAll('#filtrifoglio [data-o=sub]')].map(b=>[b.dataset.k.split('|')[1],b.querySelector('.fe svg').innerHTML])")); I = json.loads((pathlib.Path(__file__).parent / "icone_tipi.json").read_text())
                prova("ogni tipo ha la sua icona, tutte diverse", [x for x in t if x not in I] + (["doppie"] if len(set(t.values())) < len(t) else []))
            for k in ("cat", "price", "ideal", "time"): await g.click("#filtrifoglio .ftesta [data-su]"); await g.click(f"#filtrifoglio [data-m={k}]"); prova(n + "filtri, " + k, await g.evaluate(GRI, "#filtrifoglio"))
            await g.click("#filtrifoglio .fopz >> nth=0"); prova(n + "la scelta si vede", [] if await g.locator("#filtrifoglio .gri [aria-pressed=true]").count() == 1 else ["no"]); await g.click("#filtrifoglio .fopz >> nth=0"); await g.click("#filtrifoglio .ftesta [data-chiudi]")
            await g.click("#zonab"); await g.wait_for_function("window.ACH_SAGOME"); prova(n + "zona, regioni", await g.evaluate(GRI, "#zonafoglio")); await g.click("#zonafoglio [data-r] >> nth=8"); prova(n + "zona, province", await g.evaluate(GRI, "#zonafoglio")); await g.click("#zonafoglio .ftesta [data-chiudi]")
            await g.click("#chiediAch"); await g.click(".achR >> nth=0"); await g.wait_for_selector("#ach .gri"); prova(n + "assistente, regioni", await g.evaluate(GRI, "#ach"))
            if w == 390 and q == "it": prova("ogni provincia della guida ha la sua sagoma", await g.evaluate("ACH_CHIEDI.posti().filter(x=>x.k==='prov'&&!ACH_SAGOME.p[x.z.slice(10).toUpperCase()]||x.k==='reg'&&!ACH_SAGOME.r[x.n]).map(x=>x.n)"))
            await g.click("#ach .gri button >> nth=8"); prova(n + "assistente, province", await g.evaluate(GRI, "#ach")); await g.click(".achR >> nth=0"); await g.click(".achG button >> nth=2"); prova(n + "assistente, tipi", await g.evaluate(GRI, "#ach")); await g.click(".achV .pr"); prova(n + "assistente, preferenze", await g.evaluate(GRI, "#ach"))
            prova(n + "nessun errore", err); await c.close()
        await b.close()
    print("TUTTO OK" if not male else f"{male} MALE"); sys.exit(bool(male))
asyncio.run(main())
