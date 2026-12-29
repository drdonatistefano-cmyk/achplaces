#!/usr/bin/env python3
"""Prova delle larghezze di schermo (Stefano 28/12/2026 21:27-21:28: «tutto tagliato sulla destra… curare la visualizzazione in relazione alla risoluzione degli schermi»):
su telefono, tablet, portatile e schermo grande, in italiano e in inglese, niente esce a destra; dal tablet in su le categorie stanno tutte in vista e le scritte non si toccano.
uso: python3 sorgenti/scorri/prova_larghezze.py [--foto]"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def copyfile(self, a, b):
        try: super().copyfile(a, b)
        except OSError: pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
MISURE = ((360, 740), (390, 800), (430, 900), (740, 900), (768, 1024), (820, 1180), (1024, 768), (1100, 800), (1180, 820), (1280, 720), (1366, 768), (1440, 780), (1470, 800), (1536, 800), (1728, 1000), (1920, 1000), (2560, 1300))
PAGINE = ("scorri/", "scorri/?lang=en", "scorri/#mappa", "viaggio/?lang=it", "viaggio/?lang=it#c=bologna-bo&d=2027-01-10&g=2&m=p&r=giusto&k=1", "comune/bologna-bo", "comuni/")
JS = """()=>{const v=innerWidth,o=[],nome=e=>(e.id||e.className||e.tagName).toString().slice(0,30)+' «'+e.textContent.trim().slice(0,18)+'»';
if(document.documentElement.scrollWidth>v+2)o.push('la pagina scorre di lato: '+document.documentElement.scrollWidth);
const scorre=e=>{for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement){const s=getComputedStyle(p);if(/(auto|scroll)/.test(s.overflowX)&&p.scrollWidth>p.clientWidth+2)return p}return null};
for(const e of document.querySelectorAll('button,a,h1,h2,h3,input,select')){if(!e.checkVisibility({visibilityProperty:true,opacityProperty:true})||e.closest('svg,.leaflet-container'))continue;const r=e.getBoundingClientRect();if(!r.width||r.bottom<0||r.top>innerHeight||r.left>=v&&!scorre(e))continue;
if(r.right>v+1&&(v>=740||!scorre(e)))o.push('tagliato '+nome(e)+' '+Math.round(r.right))}
const q=document.getElementById('sezioni');if(q&&q.checkVisibility()){if(v>=740&&q.scrollWidth>q.clientWidth+2)o.push('categorie fuori: '+q.scrollWidth+' in '+q.clientWidth);
let prima=-9;if(v>=740)for(const e of q.querySelectorAll('.bl')){const d=document.createRange();d.selectNodeContents(e);const r=d.getBoundingClientRect();if(r.left<prima+1)o.push('scritte attaccate: '+e.textContent);prima=r.right;if(e.scrollHeight>e.clientHeight+2)o.push('scritta troncata: '+e.textContent)}}
const ca=document.querySelector('.ca'),te=document.querySelector('.ds');if(v>=960&&ca&&te&&ca.checkVisibility()&&te.checkVisibility()&&te.getBoundingClientRect().bottom>ca.getBoundingClientRect().top+2)o.push('la barra copre la carta: '+Math.round(te.getBoundingClientRect().bottom)+' su '+Math.round(ca.getBoundingClientRect().top));
for(const i of document.querySelectorAll('input[placeholder]'))if(i.checkVisibility()&&!i.value){const k=document.createElement('canvas').getContext('2d'),s=getComputedStyle(i);k.font=s.font;if(k.measureText(i.placeholder).width>i.getBoundingClientRect().width-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight)+1)o.push('invito troncato: '+i.placeholder)}
return [...new Set(o)].slice(0,8)}"""
async def main():
    male = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # 29/12/2026: sei finestre insieme (una alla volta erano 432 secondi)
        posti = asyncio.Semaphore(6)
        async def una(u, w, h):
            async with posti:
                c = await b.new_context(viewport={"width": w, "height": h}); g = await c.new_page(); await g.route(lambda x: "127.0.0.1" not in x, lambda r: r.abort())
                await g.goto(f"http://127.0.0.1:{S.server_port}/{u}"); await g.wait_for_timeout(3500)
                male.extend(f"{u} a {w}: {x}" for x in await g.evaluate(JS))
                if "--foto" in sys.argv: await g.screenshot(path=f"/tmp/larghezza-{PAGINE.index(u)}-{w}.png")
                await c.close()
        await asyncio.gather(*(una(u, w, h) for u in PAGINE for w, h in MISURE))
        await b.close()
    print("prova larghezze: " + ("MALE\n" + "\n".join(male) if male else f"{len(PAGINE) * len(MISURE)} su {len(PAGINE) * len(MISURE)}, tutto a posto")); sys.exit(bool(male))
asyncio.run(main())
