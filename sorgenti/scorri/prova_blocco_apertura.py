#!/usr/bin/env python3
"""Quanto si blocca il telefono aprendo la guida (29/12/2026, Cobra; Stefano: «dai un'occhiata a tutte le velocità»).
La velocità di ogni mattina arriva il giorno dopo e balla con la macchina che la misura. Questa prova sta nel cancello, prima di pubblicare:
fa prima un conto sempre uguale e rallenta il browser quanto basta perché ogni macchina vada alla stessa velocità, poi somma le attese oltre
i 50 ms (il «blocco»). Cinque aperture, vale quella di mezzo; se passa il limite si rifà una volta. Il limite è
la soglia del verde. Tarata il 29/12: 324-400 ms prima della correzione, 59-84 dopo.
Uso: python3 sorgenti/scorri/prova_blocco_apertura.py [cartella]"""
import functools, http.server, pathlib, statistics, sys, threading
from playwright.sync_api import sync_playwright
R = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2])
LIMITE, PASSO = 200, 110   # ms di blocco; ms che deve durare il conto
CONTO = """()=>{const t=performance.now();let a=[];for(let i=0;i<60000;i++)a.push({id:'comune-'+i%900+'--'+i,n:(i*7919)%60000});
 a=a.filter(x=>x.id.length>3).sort((x,y)=>x.n-y.n);const m={};for(const x of a)m[x.id]=x;return performance.now()-t}"""
ASCOLTA = "window.__l=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>__l.push(e.duration))).observe({type:'longtask',buffered:true})"


class Zitto(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Zitto, directory=str(R))); s.handle_error = lambda *a: None
threading.Thread(target=s.serve_forever, daemon=True).start()


def giro(b):
    v = []
    for _ in range(5):
        c = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="it-IT"); g = c.new_page()
        c.route("**/*", lambda r: r.continue_() if "127.0.0.1" in r.request.url else r.abort())
        g.goto("about:blank"); conto = min(g.evaluate(CONTO) for _ in range(6)); lento = max(1.0, PASSO / conto)
        c.new_cdp_session(g).send("Emulation.setCPUThrottlingRate", {"rate": lento}); g.add_init_script(ASCOLTA)
        g.goto(f"http://127.0.0.1:{s.server_address[1]}/scorri/"); g.wait_for_selector("html.pronta", state="attached", timeout=60000); g.wait_for_timeout(5500)
        v.append((sum(max(0, d - 50) for d in g.evaluate("__l")), lento)); c.close()
    return statistics.median(a for a, _ in v), v


with sync_playwright() as p:
    b = p.chromium.launch(); r, v = giro(b)
    if r > LIMITE: r, v = min((r, v), giro(b))
    b.close()
print(f"{'ok  ' if r <= LIMITE else 'MALE'} apertura: blocco {r:.0f} ms (limite {LIMITE}; aperture {', '.join(f'{a:.0f}' for a, _ in v)}; browser rallentato {statistics.median(k for _, k in v):.1f} volte)")
sys.exit(0 if r <= LIMITE else 1)
