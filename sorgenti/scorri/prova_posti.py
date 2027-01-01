#!/usr/bin/env python3
"""Prova delle schede dei posti (Stefano 1/1/2027 18:37): comune, provincia, regione e zona hanno la stessa scheda, con foto, numeri, luoghi, mappa, tavola, eventi, viaggio e dintorni; i filtri,
la ricerca dei comuni e i link interni funzionano; niente esce dallo schermo; in inglese è tutto in inglese.  uso: python3 sorgenti/scorri/prova_posti.py [cartella]   (FOTO=cartella)"""
import asyncio, functools, glob, http.server, os, re, sys, threading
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
if not os.path.isdir(os.path.join(RAD, "comune", "grosseto-gr")): print("copia senza le pagine: non si prova"); sys.exit(0)
# ---- tutte le pagine, senza browser: una forma sola, nessun link rotto
T = {k: sorted(glob.glob(os.path.join(RAD, k, "*", "index.html"))) for k in ("comune", "provincia", "regione", "zona")}; rotti, forma, doppi = set(), [], []
c_ = {}
def esiste(u):
    if u not in c_: c_[u] = os.path.exists(os.path.join(RAD, u.strip("/"), "index.html"))
    return c_[u]
for k, l in T.items():
    for f in l:
        h = open(f, encoding="utf-8").read()
        if any(x not in h for x in ('class="posto"', 'id="luoghi"', 'id="mappa"', 'id="tavola"', 'id="eventi"', 'id="viaggio"', "/posti.css?v=", "/posti.js?v=")): forma.append(f)
        for u in re.findall(r'href="(/(?:comune|luogo|provincia|regione|zona)/[^"#]*)', h):
            if not esiste(u): rotti.add(u)
        i = re.findall(r' id="([^"]+)"', h)
        if len(i) != len(set(i)): doppi.append(f)
prova(f"{sum(map(len, T.values()))} schede, tutte con la stessa forma", not forma and len(T["provincia"]) > 100 and len(T["zona"]) > 100 and len(T["regione"]) == 20, str(forma[:3]) + str({k: len(v) for k, v in T.items()})); prova("nessun link interno rotto", not rotti, str(sorted(rotti)[:5])); prova("nessun segno doppio nella pagina", not doppi, str(doppi[:5]))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/"
        for nome, w, h in (("telefono", 390, 844), ("piccolo", 320, 568), ("tavoletta", 820, 1180), ("computer", 1280, 800)):
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT")
            for u in ("comune/grosseto-gr", "comune/campagnatico-gr", "provincia/gr", "regione/toscana", "zona/maremma", "en/comune/grosseto-gr", "en/regione/toscana"):
                g = await c.new_page(); er = []; g.on("pageerror", lambda e: er.append(str(e))); n = f"{nome} {u}: "; await g.goto(B + u + "/"); await g.wait_for_function("document.documentElement.classList.contains('viva')", timeout=20000)
                prova(n + "niente fuori dallo schermo", await g.evaluate("document.documentElement.scrollWidth<=innerWidth"), str(await g.evaluate("[...document.querySelectorAll('.posto *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1&&!e.closest('.carte,.salti,.filtri')).slice(0,4).map(e=>e.className||e.tagName)")))
                prova(n + "nome, azioni e foto in testa", await g.evaluate("document.querySelector('h1').getBoundingClientRect().bottom<innerHeight*1.1&&document.querySelectorAll('.azioni a').length===3&&document.querySelectorAll('.mos a').length>0"))
                prova(n + "i comandi si toccano bene", await g.evaluate("[...document.querySelectorAll('.azioni a,.salti a,.filtri button,.gg a,.largo')].every(e=>{const r=e.getBoundingClientRect();return !r.width||r.height>=44})"))
                if await g.locator(".filtri button").count() > 1:
                    await g.evaluate("document.querySelectorAll('.filtri button')[1].click()"); prova(n + "il filtro tiene solo i suoi, tanti quanti dice", await g.evaluate("(()=>{const q=document.querySelectorAll('.filtri button')[1],v=[...document.querySelectorAll('.luoghi .lu')].filter(l=>!l.hidden);return v.length===+q.querySelector('small').textContent&&v.every(l=>l.dataset.c===q.dataset.f.slice(2))&&q.getAttribute('aria-pressed')==='true'})()")); await g.evaluate("document.querySelectorAll('.filtri button')[0].click()")
                if "toscana" in u:
                    await g.fill(".cerca input", "volt"); prova(n + "si cerca un comune", await g.evaluate("[...document.querySelectorAll('#comuni .po')].filter(x=>!x.hidden).every(x=>/volt/i.test(x.textContent))&&[...document.querySelectorAll('#comuni .po')].some(x=>!x.hidden)")); await g.fill(".cerca input", "")
                await g.evaluate("document.querySelector('#mappa').scrollIntoView()"); await g.wait_for_function("document.querySelectorAll('.pn').length>0&&!document.querySelector('#tavola').hidden", timeout=20000); prova(n + "mappa coi punti, locali e piatti arrivano", await g.evaluate("document.querySelectorAll('#v-locali .vv,#v-piatti .vv').length") > 1)
                if u.startswith("en/"): x = await g.evaluate("document.querySelector('.posto').innerText"); prova(n + "le parole della pagina sono in inglese", not re.search(r"\b(Da non perdere|luoghi|Abitanti|Informazioni|Tutti|giorni|Cosa vedere|Dove mangiare|Spettacolo)\b", x), str(re.findall(r".{20}\b(?:Da non perdere|luoghi|Abitanti|Informazioni|Tutti|giorni|Cosa vedere|Dove mangiare|Spettacolo)\b.{10}", x)[:4])); prova(n + "i link restano in inglese", await g.evaluate("[...document.querySelectorAll('.po,.carta,.mos a,.azioni .pr,.gg a')].every(a=>/\\/en\\/|lang=en/.test(a.href))"))
                if FOTO: await g.evaluate("scrollTo(0,0)"); await g.screenshot(path=os.path.join(FOTO, f"posti-{nome}-{u.replace('/', '-')}.png"))
                prova(n + "nessun errore", not er, str(er)); await g.close()
            await c.close()
        await b.close()
asyncio.run(main()); sys.exit(1 if male else 0)
