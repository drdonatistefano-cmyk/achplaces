#!/usr/bin/env python3
"""I viaggi automatici rispettano la scelta (Stefano 30/12/2026 11:50: «accertati che i viaggi automatici siano adeguati alla effettiva selezione di ogni
singolo comune, regione, zona»). Compone il viaggio in «Imposta», lo apre nella schermata del viaggio e guarda le tappe vere, dopo i cambi per chiusure e buio.
uso: python3 sorgenti/viaggio/prova_aree.py [uno ogni quanti comuni, 12] [giorni, 2]     (1 = tutti i comuni: una decina di minuti)"""
import asyncio, functools, http.server, json, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PASSO, GG = int((sys.argv[1:] or [12])[0]), int((sys.argv[2:] or [2])[0])
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
AREE = """p=>{const I=N.I,A=[];I.regioni.forEach((_,i)=>A.push(['regione',i,-1]));I.zone.forEach((_,i)=>A.push(['zona',i,-1]));I.comuni.forEach((c,i)=>{if(i%p==0){A.push(['comune',i,-1]);A.push(['citta',i,-1])}});
 I.giri.forEach((g,i)=>{if(i%(p*3)==0&&!/gusto|eventi/.test(N.macro(g[0])))A.push([g[1],g[2],i])});return A}"""
URL = """async([L,g])=>{const S=N.S,I=N.I,o=[];for(const [l,a,q] of L){S.base=null;S.voci={};S.gd=[];S.ri='giusto';S.liv=l;S.area=a;S.g=g;if(q>=0)N.az.giro(q);S.d='2027-01-08';const f=N.dentro(l,a),C=[],T=N.chiavi();I.comuni.forEach((c,i)=>{if(f(i))C.push(c[0]+'|'+c[1])});
 const n=I.luoghi.filter(x=>f(x[1])).length;o.push({l,q,nome:N.nome(l,a)+(q>=0?' · '+N.titolo():''),n,g:S.g,u:await N.collega(N.stato()),C,casa:l==='citta'?C.length&&I.comuni[a][0]+'|'+I.comuni[a][1]:'',ric:l==='citta'?I.comuni[a][6]:0,T:T.map(i=>I.voci[i][1])})}return o}"""
VIA = """async L=>{const R=[];for(const x of L){const {l,q,nome,n,u,C,g,casa,ric,T}=x,r={l,q,nome,n,chiesti:g,ric,T:T.length};R.push(r);if(!u)continue;const K=new Set(C);const prima=V.G;history.replaceState(null,'',u.replace('../','./'));const t0=performance.now();dispatchEvent(new HashChangeEvent('hashchange'));while(V.G===prima&&performance.now()-t0<20000)await new Promise(r=>setTimeout(r,4));
 if(V.G===prima)continue;const G=V.G,lu=G.map(d=>d.righe.filter(r=>r.x.t==='luogo')),P=lu.flat(),ids=P.map(r=>r.x.id);r.g=G.length;r.tappe=lu.map(x=>x.length);r.fuori=P.filter(r=>!K.has(r.x.c+'|'+r.x.pv)).map(r=>r.x.n+' ('+r.x.c+')');r.dop=ids.length-new Set(ids).size;r.strada=Math.max(...G.map(d=>d.righe.reduce((s,r)=>s+(r.s?r.s.m:0),0)));
 r.casa=!casa||P.some(r=>r.x.c+'|'+r.x.pv===casa);r.capi=new Set(lu.map(x=>{const m={};x.forEach(y=>m[y.x.c]=(m[y.x.c]||0)+1);return Object.keys(m).sort((a,b)=>m[b]-m[a])[0]})).size;r.tema=T.length?P.filter(r=>V.tema(r.x)).length:0}return R}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/viaggio/"; R = []; err = []
        async def pagina(u, cond):
            c = await b.new_context(locale="it-IT", viewport={"width": 1200, "height": 800})
            for x in ("tile.openstreetmap.org", "routing.openstreetmap.de", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
            await c.route("**/*.webp", lambda r: r.abort()); g = await c.new_page(); g.on("pageerror", lambda e: err.append(str(e)[:200])); g.set_default_timeout(0); await g.goto(B + u); await g.wait_for_function(cond); return g
        a0 = await pagina("imposta/?lang=it", "window.N&&N.pronto"); A = sorted(await a0.evaluate(AREE, PASSO)); Q = [A[i:i + 40] for i in range(0, len(A), 40)][::-1]
        async def lavora(k):
            a = a0 if not k else await pagina("imposta/?lang=it", "window.N&&N.pronto"); v = await pagina("#c=siena-si&d=2027-01-08&g=1&m=p&r=giusto&k=1&n=Siena", "window.V&&V.G")
            n = 0
            while Q:
                l = Q.pop(); R.extend(await v.evaluate(VIA, await a.evaluate(URL, [l, GG]))); n += 1
                if n % 25 == 0: await v.context.close(); v = await pagina("#c=siena-si&d=2027-01-08&g=1&m=p&r=giusto&k=1&n=Siena", "window.V&&V.G")      # la memoria del browser non cresce senza fine
        await asyncio.gather(*(lavora(k) for k in range(2))); await b.close()
    male = 0; json.dump(R, open(os.environ.get("AREE_FUORI", os.devnull), "w"), ensure_ascii=False)
    def prova(n, l, soglia=0):
        nonlocal male; print("ok  " if len(l) <= soglia else "MALE", n, f"({len(l)} casi)" if l else "", "" if len(l) <= soglia else str([(x["nome"], x.get("tappe"), x.get("fuori")) for x in l[:6]])[:700]); male += len(l) > soglia
    ok = [x for x in R if "g" in x]; print(len(R), "viaggi:", {l: sum(x["l"] == l and x["q"] < 0 for x in R) for l in ("regione", "zona", "citta", "comune")}, "e", sum(x["q"] >= 0 for x in R), "giri a tema")
    prova("ogni scelta diventa un viaggio", [x for x in R if "g" not in x]); prova("nessuna tappa fuori dalla scelta", [x for x in ok if x["fuori"]]); prova("nessun giorno senza luoghi", [x for x in ok if x["n"] > 1 and not all(x["tappe"])], len(ok) // 300)
    prova("nessun luogo ripetuto", [x for x in ok if x["dop"]]); prova("i giorni sono quelli chiesti, se i luoghi bastano", [x for x in ok if x["q"] < 0 and x["g"] < x["chiesti"] and x["n"] >= 2 * x["chiesti"]], len(ok) // 100)
    prova("i dintorni passano dal comune scelto", [x for x in ok if x["l"] == "citta" and x["q"] < 0 and x["ric"] > 2 and not x["casa"]], len(ok) // 60); prova("una regione cambia paese ogni giorno", [x for x in ok if x["l"] == "regione" and x["q"] < 0 and x["capi"] < min(x["g"], 3)], 3)      # Roma e Matera riempiono due giorni da sole
    prova("un giro a tema ha il suo tema", [x for x in ok if x["T"] and x["tema"] < x["g"]], len(ok) // 100); prova("mai più di tre ore di strada in un giorno", [x for x in ok if x["strada"] > 185], len(ok) // 200); prova("nessun errore", [{"nome": e} for e in err])
    print("tutto a posto" if not male else f"{male} MALE"); sys.exit(1 if male else 0)
asyncio.run(main())
