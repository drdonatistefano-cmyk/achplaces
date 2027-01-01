#!/usr/bin/env python3
"""Prova di «Imposta il viaggio» (viaggio/imposta/): dati coerenti, frasi tutte tradotte, ogni giro pronto diventa un viaggio vero, e la pagina usata toccando
davvero i bottoni su telefono, telefono piccolo e computer: niente errori né pezzi fuori dallo schermo.  uso: python3 sorgenti/viaggio/prova_temi.py [cartella del sito]"""
import asyncio, functools, glob, http.server, json, os, re, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
male = []; ok = 0
def prova(n, c, d=""):
    global ok
    if c: ok += 1
    else: male.append(n); print("MALE", n, d)
GIRI = """([q,di])=>{const o={n:0,male:[],vuoti:0,ms:0};N.I.giri.forEach((g,i)=>{if(i%di!==q)return;N.az.giro(i);const t=performance.now(),G=N.componi();o.ms=Math.max(o.ms,performance.now()-t);o.n++;const nome=N.titolo(),f=N.dentro(N.S.liv,N.S.area),v=new Set();
 if(G.length<N.S.g||G.some(d=>!d.r.length)){o.vuoti++;o.male.push('vuoto '+nome);return}
 G.forEach(d=>{let p=0;d.r.forEach(x=>{const k=x.t+x.n+x.la;if(v.has(k))o.male.push('ripetuto '+x.n+' in '+nome);v.add(k);if(x.t==='l'&&!f(x.c))o.male.push('fuori area '+x.n+' in '+nome);if(x.ora<p)o.male.push('ora indietro '+nome);p=x.ora;if(!(x.la>35&&x.la<48&&x.lo>6&&x.lo<19))o.male.push('punto '+x.n)})})});return o}"""
FUORI = "()=>[...document.querySelectorAll('header button,header a,nav a,#main button,#main input,#main a,dialog[open] button,dialog[open] input')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&e.checkVisibility()&&!e.closest('[data-sc],svg,.sc,.fila')&&!(innerWidth<960&&e.closest('.dx')&&!document.body.classList.contains('concarta'))&&(r.left<-1||r.right>innerWidth+1)}).map(e=>e.className+'|'+e.textContent.slice(0,20)).join()"
PICCOLI = "()=>[...document.querySelectorAll('#main button,dialog[open] button,header a,header button')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&e.checkVisibility()&&(r.width<43.5||r.height<41.5)}).map(e=>e.className+'|'+e.dataset.f+'|'+e.textContent.slice(0,20)+Math.round(e.getBoundingClientRect().height)).join()"
SCELTE = "[N.nome(),N.S.g,N.chiavi().map(i=>i+':'+N.S.voci[i]).join()].join()"
def dati():
    D = os.path.join(RAD, "viaggio", "imposta"); I = json.load(open(os.path.join(D, "indice.json"))); LU = json.load(open(os.path.join(D, "luoghi.json"))); prova("i luoghi hanno l'impronta dell'indice, e i conti di partenza tornano", LU["v"] == I["v"] and I["nl"] == len(LU["l"]) == sum(c[6] for c in I["comuni"])); I["luoghi"] = LU["l"]; n = 0; b = 0
    for f in glob.glob(os.path.join(D, "fatti", "*.json")):
        x = json.load(open(f)); n += len(x["l"]); b += x["v"] != I["v"]
    prova("i fatti hanno l'impronta dell'indice", not b, str(b)); prova("un fatto per ogni luogo", n == len(I["luoghi"]), f"{n} {len(I['luoghi'])}")
    g = json.load(open(os.path.join(D, "giri.json"))); prova("i giri hanno l'impronta dell'indice e citano voci e zone che esistono", g["v"] == I["v"] and all(x[0] < len(I["voci"]) and x[7] < len(I["voci"]) and x[2] < len({"zona": I["zone"], "regione": I["regioni"]}.get(x[1], I["comuni"])) for x in g["g"]))
    t = open(os.path.join(RAD, "sorgenti", "viaggio", "temi.py"), encoding="utf-8").read(); prova("l'impronta cambia se cambiano voci o zone", bool(re.search(r"IMPRONTA = .*for v in V\].*for z in zone\]", t)))
    js = "".join(open(os.path.join(D, f), encoding="utf-8").read() for f in ("cuore.js", "imposta.js")); fr = open(os.path.join(D, "frasi.js"), encoding="utf-8").read()
    ch = set(re.findall(r'"((?:[^"\\]|\\.)*)":"', fr)); us = set()
    for m in re.finditer(r"\bt\(", js):          # tutte le frasi fra virgolette dentro t(…), anche quelle scelte con ? e :
        i = m.end(); k = 1; j = i
        while k and j < len(js):
            if js[j] == '"': j = js.index('"', j + 1)
            k += {"(": 1, ")": -1}.get(js[j], 0); j += 1
        a = re.sub(r"\{\w:.*", "", js[i:j - 1]); us |= {q for q in re.findall(r'(?<![=!]=)"([^"]+)"', a) if "&&" not in q and re.search(r"[a-zà-ù]{2}", q) and not re.fullmatch(r"[a-z]+", q) or q in ("poco", "medio", "molto", "zona", "regione")}
    us |= {m[1] for m in I["macro"]} | {r[0] for r in I["regioni"]}; manca = sorted(us - ch); prova(f"{len(us)} frasi tutte in inglese", not manca, str(manca[:8])); prova("ogni voce ha il nome inglese", all(v[4] for v in I["voci"]))
async def main():
    dati()
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/viaggio/"
        for nome, w, h, lg in (("telefono", 390, 780, "it"), ("telefono piccolo", 360, 640, "en"), ("pc", 1280, 760, "it"), ("pc stretto", 980, 700, "en")):
            tel = w < 500; n = nome + ": "
            # 29/12/2026 (Stefano: «il caricamento mi sembra lento»): la schermata c'è prima dei luoghi, coi conti giusti; un tocco non si perde
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page(); via = asyncio.Event()
            async def tieni(r): await via.wait(); await r.continue_()
            await c.route("**/imposta/luoghi.json", tieni); await g.goto(B + "imposta/?lang=" + lg); await g.wait_for_selector(".el .riga", timeout=20000); PR = "[document.querySelector('.el').innerText,N.aree('zona').slice(0,9).join()].join()"; p0 = await g.evaluate(PR)
            await g.click(".el .riga >> nth=0"); via.set(); await g.wait_for_function("window.N&&N.pronto", timeout=30000); prova(n + "il tocco fatto prima dei luoghi vale", await g.evaluate("N.chiavi().length") == 1); await g.evaluate("N.S.voci={};N.agg()"); prova(n + "i conti mostrati prima sono quelli veri", await g.evaluate(PR) == p0, p0[:200]); await c.close()
            c = await b.new_context(viewport={"width": w, "height": h}, has_touch=tel, is_mobile=tel, locale="it-IT"); g = await c.new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:200]))
            for x in ("tile.openstreetmap.org", "routing.openstreetmap.de", "upload.wikimedia.org"): await c.route(f"**/{x}/**", lambda r: r.abort())
            pronto = lambda: g.wait_for_function("window.N&&N.pronto", timeout=30000)
            await g.goto(B + "?lang=" + lg); await g.wait_for_url("**/viaggio/imposta/**"); await pronto(); await g.wait_for_timeout(400)
            prova(n + "«Viaggio» comincia da qui, nella lingua giusta", ("Che viaggio" if lg == "it" else "What kind") in await g.inner_text("h1"))
            async def guarda(che): prova(n + che + ", niente fuori dallo schermo", not (x := await g.evaluate(FUORI)), x); y = await g.evaluate(PICCOLI); prova(n + che + ", tasti grandi abbastanza", not y, y)
            await guarda("apertura"); prova(n + "all'inizio non si crea a vuoto", await g.is_disabled(".cr .crea"))
            if nome == "telefono":
                # 29/12/2026: i giri sono passati da 120 a 7.059: li guardano quattro pagine insieme, sempre tutti
                fogli = [g]
                for _ in range(3): x = await c.new_page(); await x.goto(B + "imposta/"); await x.wait_for_function("window.N&&N.pronto", timeout=30000); fogli.append(x)
                pezzi = await asyncio.gather(*(x.evaluate(GIRI, [i, 4]) for i, x in enumerate(fogli))); r = {"n": sum(x["n"] for x in pezzi), "male": sum((x["male"] for x in pezzi), []), "ms": max(x["ms"] for x in pezzi)}; prova(f"{r['n']} giri pronti composti", r["n"] > 5000 and not r["male"], str(r["male"][:6])); prova("giro composto in meno di 1,5 secondi", r["ms"] < 1500, str(r["ms"])); print("giro più lento:", round(r["ms"]), "ms")
                m = await g.evaluate("()=>{const S=N.S;S.liv='zona';S.area=N.I.zone.indexOf('Tuscia');S.g=2;S.voci={};S.voci[N.vk.etruschi]=2;S.voci[N.vk.abbazie]=2;const G=N.componi(),q=G.flatMap(d=>d.r).filter(x=>x.t==='l').map(x=>x.q);return [q.filter(x=>x===N.vk.etruschi).length,q.filter(x=>x===N.vk.abbazie).length]}"); prova("viaggio misto: ci sono tutti e due i temi", min(m) >= 2, str(m))
                x = await g.evaluate("()=>{const S=N.S;S.liv='comune';S.area=N.I.comuni.findIndex(c=>c[0]==='Orvieto');N.az.liv('citta');const a=S.area;N.az.liv('zona');N.az.liv('regione');const r=N.nome();N.az.liv('comune');return [N.I.comuni[a][0],r,S.area!=null]}"); prova("si allarga e si stringe restando lì", x[0] == "Orvieto" and x[1] == "Umbria" and x[2], str(x))
                coll = """async([q,di])=>{const male=[];for(let i=q;i<N.I.giri.length;i+=di){N.az.giro(i);N.S.g=2;const u=await N.collega('x');if(!u){male.push('vuoto '+N.titolo());continue}const h=new URLSearchParams(u.split('#')[1]),b=(h.get('b')||h.get('c')).split('.');if(h.get('t').split('|').some(x=>!x)||/undefined|null/.test(u)||b.some(x=>!x)||!/^[a-z.]+$/.test(h.get('tm')))male.push(N.titolo()+' '+u.slice(0,200))}return male}"""; m = sum(await asyncio.gather(*(x.evaluate(coll, [i, 4]) for i, x in enumerate(fogli))), []); [await x.close() for x in fogli[1:]]; prova("ogni giro pronto diventa un viaggio", not m, str(m[:4]))
                m = await g.evaluate("()=>{const v={},d=[];['regione','zona','comune'].forEach(l=>(l==='regione'?N.I.regioni:l==='zona'?N.I.zone:N.I.comuni).forEach((x,i)=>{const s=N.slug(l,i);if(!s||/[._]/.test(s)||v[l+s])d.push(l+' '+s);v[l+s]=1;if(l!=='comune'&&N.trova(l,s)!==i)d.push('!'+s)}));return d}"); prova("un nome d'indirizzo per ogni posto", not m, str(m[:6]))
                m = await g.evaluate("()=>{N.leggi('citta.siena-si.3.2099-01-02.medici-1_abbazie-3.calmo.michelin_slowfood');return [N.nome(),N.stato()]}"); prova("le scelte si leggono dall'indirizzo", m[0] == "Siena e dintorni" and "abbazie-3" in m[1] and "medici-1" in m[1] and m[1].endswith("calmo.michelin_slowfood"), str(m))
                m = await g.evaluate("()=>{const a=N.stato();N.leggi('zona.<img>.9.2001-01-01.x-9_constructor-2.boh.<b>');return [N.S.area,N.S.g,N.chiavi().length,N.S.gd.length]}"); prova("un indirizzo sbagliato non fa danni", m[0] is None and m[1] in (1, 2, 3) and m[2] == 0 and m[3] == 0, str(m))
                await g.goto("about:blank"); await g.goto(B + "imposta/"); await pronto()
            # temi: tutta la riga aggiunge e toglie, + e − danno il peso
            await g.click(".el .riga >> nth=0"); prova(n + "la riga aggiunge il tema", await g.evaluate("N.chiavi().length") == 1); await g.click(".el .riga >> nth=0"); prova(n + "la riga lo toglie", await g.evaluate("N.chiavi().length") == 0)
            await g.click(".el [data-f=piu] >> nth=0"); await g.click(".el [data-f=piu] >> nth=0"); prova(n + "con + pesa di più", await g.evaluate("Object.values(N.S.voci)[0]") == 3); prova(n + "consigli su dove andare", await g.locator(".cons button").count() >= 3); await guarda("tema scelto")
            y0 = await g.evaluate("document.querySelector('.fam').getBoundingClientRect().top"); await g.evaluate("document.querySelector('#sx').scrollTop=400"); await g.wait_for_timeout(150); prova(n + "le famiglie restano in vista", await g.evaluate("(()=>{const a=document.querySelector('.fam').getBoundingClientRect(),b=document.querySelector('#sx').getBoundingClientRect();return a.top>=b.top-1&&a.top<b.bottom-60})()"), str(y0))
            await g.click(".cons button >> nth=0"); k = await g.evaluate(SCELTE); prova(n + "il consiglio sceglie il posto", await g.evaluate("N.S.area!=null"))
            # la cartina
            await g.click(".pillola"); await g.wait_for_timeout(600); prova(n + "etichette sulla cartina", await g.locator(".eti").count() >= 1); await guarda("cartina")
            await g.click(".tutta"); await g.wait_for_timeout(600); q = g.locator(".eti rect"); prova(n + "l'Italia ha le sue etichette", await q.count() >= (3 if h < 700 else 5), str(await q.count())); await q.nth(1).click(); await g.wait_for_timeout(500); prova(n + "toccare la cartina sceglie", await g.evaluate("N.S.area!=null"))
            await g.fill("[data-cerca]", "Matera"); await g.keyboard.press("Enter"); prova(n + "si cerca un posto e si preme Invio", await g.evaluate("N.nome()") == "Matera")
            if tel: await g.go_back(); await g.wait_for_timeout(300); prova(n + "il tasto Indietro chiude la cartina", "concarta" not in await g.evaluate("document.body.className") and "/imposta/" in g.url and not await g.evaluate("document.querySelector('#sx').inert"))
            prova(n + "la testata dice il posto", "Matera" in await g.inner_text("#pill"))
            await g.evaluate("()=>{N.S.liv='comune';N.S.area=N.I.comuni.findIndex(c=>c[0]==='Gerace');N.S.voci={};N.S.voci[N.vk.etruschi]=2;N.agg()}"); prova(n + "posto con poco: si propone di allargare", await g.locator(".cons.poco button").count() >= 1); q = await g.evaluate("N.quanti()"); await g.click(".cons.poco button >> nth=0"); prova(n + "allargando i posti crescono", await g.evaluate("N.quanti()") > q)
            await g.evaluate("()=>{N.leggi('zona.tuscia.2.'+N.piu(N.oggi,1)+'.etruschi-3_abbazie-1.giusto.');N.agg()}"); k = await g.evaluate(SCELTE)
            # tanti giri, più zone, più argomenti e più durate (Stefano 28/12/2026)
            q = await g.evaluate("(()=>{const I=N.I.giri;return [new Set(I.map(x=>x[1]+x[2])).size,new Set(I.map(x=>N.temi(x).join())).size,[1,2,3,4,5,6,7].map(d=>I.filter(x=>x[6]===d).length),new Set(I.filter(x=>x[1]==='zona').map(x=>x[2])).size,N.I.zone.length]})()"); prova(n + "giri in più di 600 posti e su più di 80 temi, da 1 a 7 giorni", q[0] > 600 and q[1] > 80 and min(q[2]) > 40 and q[3] > q[4] * .8, str(q))
            await g.evaluate("()=>{window._p=N.stato();N.az.italia();N.S.voci={};N.agg()}"); await g.click(".bg"); await g.wait_for_timeout(300); prova(n + "ogni durata ha il suo tasto", await g.locator("#pronti .gio button").count() == 8); await g.click("#pronti [data-f=gg][data-v='1']"); await g.wait_for_timeout(200); x = await g.locator("#pronti .gg button em:not(.mzr)").all_inner_texts()
            prova(n + "chiedendo un giorno i giri durano un giorno", len(x) == 18 and sum(bool(re.search(r"\b1 (giorno|day)\b", y)) for y in x) >= 16, str(x[:3])); await g.click("#pronti .altri"); prova(n + "«Altri giri» ne mostra altri", await g.locator("#pronti .gg button").count() == 36); await guarda("giri per durata")
            await g.keyboard.press("Escape"); await g.wait_for_timeout(300); await g.evaluate("()=>{N.leggi(window._p);N.agg()}")
            # giri pronti
            await g.click(".bg"); await g.wait_for_timeout(300); prova(n + "giri pronti in elenco", await g.locator("#pronti .gg button").count() >= 4); await guarda("giri pronti"); await g.click("#pronti [data-v=scorri]"); await g.wait_for_timeout(300);
            # cartina di Scorri chiara e distinguibile (Stefano 29/12/2026 14:53)
            r = await g.evaluate("""async()=>{const q=s=>getComputedStyle(document.querySelector('.sc .mini '+s)),L=c=>{const v=c.match(/[\\d.]+/g).slice(0,3).map(x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*v[0]+.7152*v[1]+.0722*v[2]},K=(a,b)=>{a=L(a);b=L(b);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)};
              const terra=q('use:not([class])').fill,mare=getComputedStyle(document.querySelector('.sc .mini')).backgroundColor,estero=q('.int').fill,costa=q('.costa').stroke,conf=q('use:not([class])').stroke,x=await fetch(document.querySelector('.sc .int').getAttribute('href').split('#')[0]);
              return {fondo:K(terra,'rgb(15,22,19)'),mare:K(costa,mare),terra:K(costa,terra),conf:K(conf,terra),punti:Math.min(...[...document.querySelectorAll('.sc .mini .pt:not(.om)')].map(p=>K(getComputedStyle(p).stroke,terra))),filtro:[...document.querySelectorAll('.sc .mini .pt')].some(p=>getComputedStyle(p).filter!=='none'),diversi:new Set([terra,mare,estero]).size,file:x.ok&&(await x.text()).includes('id="intorno"')}}""")
            prova(n + "Scorri: terra, mare, costa e confini si distinguono", r["fondo"] > 2.5 and r["mare"] > 4.5 and r["terra"] > 3 and r["conf"] > 3 and r["diversi"] == 3 and r["punti"] > 2.2 and not r["filtro"] and r["file"], str(r)); await g.click("#pronti [data-f=avanti] >> nth=0"); await g.wait_for_timeout(1000)
            prova(n + "scorrendo si guarda un altro giro", await g.evaluate(SCELTE) != k); z = g.locator(".sc section").nth(1); l = await g.evaluate("N.S.liv"); await z.locator("[data-f=ampio]").click(); prova(n + "cambia ampiezza", await g.evaluate("N.S.liv") != l)
            await z.locator("[data-f=mix]").click(); u = await g.evaluate("N.chiavi().length"); altri = ".mix .gett button[aria-pressed=false]"
            for mm in ("sacro", "borghi", "gusto", "storia"):
                await g.click(f".mix [data-f=fam][data-v={mm}]")
                if await g.locator(altri).count(): break
            await g.click(altri + " >> nth=0"); prova(n + "mescola un secondo tema", await g.evaluate("N.chiavi().length") == u + 1); await guarda("mescola"); await g.click(".mix .crea"); await g.keyboard.press("Escape"); await g.wait_for_timeout(300)
            prova(n + "chiudendo tornano le mie scelte", await g.evaluate(SCELTE) == k and not await g.evaluate("!!document.querySelector('dialog[open]')"))
            # carrello
            await g.click(".vc"); await g.click(".alt summary"); await g.click("[data-f=gd][data-v=michelin]"); await g.click("[data-f=ri][data-v=calmo]"); await guarda("carrello"); prova(n + "le preferenze restano aperte e scelte", await g.locator(".alt[open] [aria-pressed=true]").count() == 2)
            await g.click("#carr .crea"); await g.wait_for_function("window.V&&V.G", timeout=15000); await g.wait_for_timeout(400)
            r = await g.evaluate("[document.querySelector('h1').textContent,V.G.every(x=>x.righe.length>=2),V.G.some(x=>x.righe.some(r=>r.chiuso&&r.x.t==='luogo'&&!V.M.aperto(r.x,x.giorno).length)),V.S.r,V.S.gd.join(),V.EN]"); prova(n + "si apre il viaggio già pieno, con ritmo e guide scelti", bool(r[0]) and r[1] and r[3] == "calmo" and r[4] == "michelin" and r[5] == (lg == "en"), str(r)); prova(n + "nessun luogo chiuso quel giorno", not r[2])
            prova(n + "ogni tappa a tema dice perché c'è", await g.evaluate("document.querySelectorAll('.lista .tema').length") > 0); await g.click("nav.basso [data-az=vai]"); await g.wait_for_timeout(500); prova(n + "filtro «I tuoi temi»", await g.locator("[data-az=sub][data-v=tem]").count() == 1)
            await g.click("[data-az=piugiorno]"); await g.wait_for_timeout(400); prova(n + "il giorno aggiunto segue i temi", await g.evaluate("V.G[V.q].righe.some(r=>r.x.t==='luogo'&&V.tema(r.x))")); await g.click("nav.basso [data-az=vai]"); await g.wait_for_timeout(400)
            pr = await g.evaluate("V.G[V.q].righe.length+V.G[V.q].sera.length"); await g.click(".lista .piu >> nth=0"); await g.wait_for_timeout(300); prova(n + "il viaggio si rielabora", await g.evaluate("V.G[V.q].righe.length+V.G[V.q].sera.length") >= pr)
            await g.reload(); await g.wait_for_function("window.V&&V.G", timeout=15000); prova(n + "il viaggio salvato si riapre uguale", await g.evaluate("V.G.length") == 3 and await g.evaluate("!!V.TM"))
            await g.click(".pillola"); await pronto(); prova(n + "dalla testata si torna alle scelte", await g.evaluate(SCELTE) == k, await g.evaluate(SCELTE)); prova(n + "si può riprendere il viaggio", await g.locator(".ultimo a").count() == 1); await guarda("con il viaggio da riprendere")
            await g.click(".ultimo a"); await g.wait_for_function("window.V&&V.G", timeout=15000); prova(n + "riprende quello modificato", await g.evaluate("V.G.length") == 3)
            await g.goto(g.url.split("#")[0]); await g.wait_for_url("**/imposta/**"); await pronto(); await g.click("[data-f=scorda]"); prova(n + "e si può scordare", await g.locator(".ultimo").count() == 0)
            # senza temi: il meglio di un posto
            await g.evaluate("()=>{N.leggi('citta.lecce-le.1.'+N.piu(N.oggi,1)+'..giusto.');N.agg()}"); await g.click(".cr .crea"); await g.wait_for_function("window.V&&V.G", timeout=15000); await g.wait_for_timeout(300); prova(n + "un viaggio senza temi", await g.evaluate("V.G[0].righe.length>=3&&!V.S.tm&&/Lecce/.test(document.querySelector('h1').textContent)"))
            # sette giorni (Stefano 27/12): si scelgono, si creano, si aggiungono fino a sette e il link li riapre
            await g.goto(g.url.split("viaggio/")[0] + "viaggio/imposta/"); await pronto(); await g.evaluate("()=>{N.leggi('zona.tuscia.2.'+N.piu(N.oggi,1)+'..giusto.');N.agg()}"); x = await g.evaluate("()=>{const q=k=>document.querySelector('.tempo .giorni button:'+k),v=[];while(!q('last-child').disabled&&v.length<9){q('last-child').click();v.push(N.S.g)}while(!q('first-child').disabled&&v.length<19){q('first-child').click();v.push(N.S.g)}return v.join()}"); prova(n + "giorni da 1 a 7, col meno e il più", x == "3,4,5,6,7,6,5,4,3,2,1", x)
            await g.evaluate("()=>{N.S.g=7;N.agg()}"); await g.click(".cr .crea"); await g.wait_for_function("window.V&&V.G", timeout=15000); prova(n + "un viaggio di 7 giorni, tutti pieni", await g.evaluate("V.G.length===7&&V.G.every(x=>x.righe.length>=2)"), await g.evaluate("V.G.map(x=>x.righe.length)"))
            prova(n + "nessun luogo ripetuto in 7 giorni", await g.evaluate("(()=>{const a=V.G.flatMap(x=>x.righe.filter(r=>r.x.t==='luogo').map(r=>r.x.id));return new Set(a).size===a.length})()")); prova(n + "all'ottavo non si arriva", await g.locator("[data-az=piugiorno][disabled]").count() == 1)
            await g.evaluate("V.az.menogiorno()"); await g.wait_for_timeout(200); await g.evaluate("V.az.piugiorno()"); await g.wait_for_timeout(300); prova(n + "tolto e rimesso un giorno, il settimo si vede", await g.evaluate("(()=>{const b=document.querySelector('#giorni [aria-selected=true]').getBoundingClientRect();return V.G.length===7&&V.q===6&&b.left>=0&&b.right<=innerWidth+1})()"))
            await g.reload(); await g.wait_for_function("window.V&&V.G", timeout=15000); prova(n + "il link riapre i 7 giorni", await g.evaluate("V.G.length") == 7)
            prova(n + "nessun errore", not err, str(err[:3])); await c.close()
        await b.close()
    print(f"prova temi: {ok} riuscite, {len(male)} fallite"); sys.exit(1 if male else 0)
asyncio.run(main())
