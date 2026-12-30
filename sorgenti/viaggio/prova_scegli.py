#!/usr/bin/env python3
"""Prova della scelta dei singoli luoghi (Stefano 30/12/2026 14:26: «poter scegliere anche i luoghi dopo aver fatto una selezione o anche prima, affinché poi
sia costruito il viaggio e la guida direttamente»): i luoghi scelti ci sono tutti e una volta sola, anche se chiusi quel giorno; si scelgono dalla zona, per nome,
coi cuori sulle foto della guida; il viaggio nasce con un tasto e ha la guida in cima.  uso: python3 sorgenti/viaggio/prova_scegli.py [cartella del sito]   (FOTO=cartella per le foto)"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright
RAD = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
class Z(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def copyfile(self, a, b):
        try: super().copyfile(a, b)
        except (BrokenPipeError, ConnectionResetError): pass  # muto: il browser ha cambiato pagina
S = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Z, directory=RAD)); threading.Thread(target=S.serve_forever, daemon=True).start()
male = []; ok = 0; FOTO = os.environ.get("FOTO")
def prova(n, c, d=""):
    global ok
    if c: ok += 1
    else: male.append(n); print("MALE", n, d)
# insiemi a caso (seme fisso): vicini fra loro o sparsi, da 1 a 40 luoghi, da 1 a 7 giorni, con e senza zona, temi e «solo questi»
CASO = """async([n,seme])=>{let s=seme;const r=m=>{s=(s*1103515245+12345)&0x7fffffff;return s%m},L=N.I.luoghi,o={n:0,male:[],ms:0};
 for(let k=0;k<n;k++){const a=L[r(L.length)],vic=k%3?L.map((l,i)=>[Math.hypot(l[2]-a[2],(l[3]-a[3])*.74)*111,i]).filter(x=>x[0]<(k%3===1?6:45)).map(x=>x[1]):L.map((_,i)=>i),q=k%7===0?40:1+r(14),sc=new Set();for(let j=0;j<q*3&&sc.size<Math.min(q,vic.length);j++)sc.add(vic[r(vic.length)]);
  await Promise.all([...new Set([...sc].map(i=>N.I.comuni[L[i][1]][1]))].map(N.entra));N.S.liv=k%2?'zona':'citta';N.S.area=k%5===0?(N.S.liv==='zona'?r(N.I.zone.length):a[1]):null;N.S.voci=k%4===0?{[r(20)]:2}:{};N.S.pl=[...sc].map(N.idDi);N.S.solo=k%3===0;N.S.g=1+r(7);N.S.ri=['calmo','giusto','pieno'][r(3)];
  const t=performance.now(),G=N.componi();o.ms=Math.max(o.ms,performance.now()-t);o.n++;const v={};G.forEach(d=>d.r.forEach(x=>{if(x.t==='l')v[x.i]=(v[x.i]||0)+1}));const no=[...sc].filter(i=>v[i]!==1),nomi='caso '+k+' ('+sc.size+' luoghi, '+N.S.g+' giorni)';
  if(no.length)o.male.push(nomi+' mancano '+no.map(i=>L[i][0]));if(Object.values(v).some(x=>x>1))o.male.push(nomi+' ripetuti');if(N.S.solo&&Object.keys(v).length>sc.size)o.male.push(nomi+' solo questi, ma ce ne sono altri');if(G.length>7||G.some(d=>!d.r.length&&!d.v)||G.length>N.S.g||G[0].v||G[G.length-1].v)o.male.push(nomi+' giorni vuoti')
  const z=N.stato();N.leggi(z);if(N.stato()!==z)o.male.push(nomi+' indirizzo')}
 return o}"""
FAV = ["siena-si--piazza-del-campo", "siena-si--torre-del-mangia"]
async def tardi(r):
    await asyncio.sleep(1.5)
    try: await r.continue_()
    except Exception: pass  # muto: la pagina è già cambiata
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/"; c = await b.new_context(locale="it-IT"); g = await c.new_page()
        await g.goto(B + "viaggio/imposta/"); await g.wait_for_function("window.N&&N.ci&&N.pronto"); o = await g.evaluate(CASO, [160, 7])
        prova(f"{o['n']} scelte a caso: ogni luogo c'è, una volta sola", not o["male"], str(o["male"][:6])); prova("il viaggio si compone in fretta", o["ms"] < 2500, str(o["ms"])); print("il più lento", round(o["ms"]), "ms"); await c.close()
        for nome, w, h, lg in (("telefono", 390, 780, "it"), ("piccolo", 360, 640, "en"), ("pc", 1280, 800, "it"), ("macbasso", 1180, 520, "it")):
            c = await b.new_context(viewport={"width": w, "height": h}, locale="it-IT"); g = await c.new_page(); er = []; g.on("pageerror", lambda e: er.append(str(e))); n = nome + ": "
            await g.add_init_script("if(!localStorage.fav){localStorage.setItem('fav',%r);localStorage.setItem('lang','%s')}" % (str(FAV).replace("'", '"'), lg))
            async def foto(k):
                if FOTO: await g.wait_for_timeout(500); await g.screenshot(path=os.path.join(FOTO, f"{nome}-{k}.png"))
            await g.goto(B + "viaggio/imposta/?lang=" + lg); await g.wait_for_function("window.N&&N.ci&&N.pronto")
            # dopo una selezione: la zona e un tema restringono l'elenco; per nome si cerca ovunque
            await g.evaluate("N.S.liv='zona';N.S.area=N.trova('zona','chianti');N.S.voci={[N.I.voci.findIndex(v=>v[1]==='medioevo')]:2};N.agg()"); await foto(1); await g.click(".bl"); await g.wait_for_selector(".ll .lr")
            prova(n + "l'elenco sta nella zona e nel tema", await g.evaluate("[...document.querySelectorAll('.ll .lr')].every(b=>{const i=N.I.luoghi.findIndex((l,i)=>N.idDi(i)===b.dataset.v);return N.dentro('zona',N.S.area)(N.I.luoghi[i][1])})"))
            await g.locator(".ll .lr").nth(0).click(); await g.locator(".ll .lr").nth(1).click(); prova(n + "due luoghi scelti", await g.evaluate("N.S.pl.length") == 2)
            await g.fill("#luo-q", "torre di pisa"); await g.wait_for_function("[...document.querySelectorAll('.ll .lr b')].some(b=>/pendente/i.test(b.textContent))"); await g.locator(".ll .lr").nth(0).click(); prova(n + "un luogo cercato per nome entra", await g.evaluate("N.S.pl.length") == 3); await foto(2)
            prova(n + "tasti abbastanza grandi", not (q := await g.evaluate("[...document.querySelectorAll('#luo button')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.width<41.5||r.height<41.5)}).map(e=>e.textContent)")), str(q))
            await g.click(".lp .crea"); await g.wait_for_selector("#carr[open]"); await g.wait_for_timeout(300); await foto(3)
            prova(n + "«Il tuo viaggio»: le foto dei luoghi e un tasto solo, in vista", await g.evaluate("(()=>{const c=[...document.querySelectorAll('#carr .crea')],r=c[0].getBoundingClientRect();return c.length===1&&r.bottom<=innerHeight+1&&document.querySelectorAll('#carr .fila [data-f=luogo]').length===3})()"))
            await g.locator("#carr .fila [data-f=luogo]").first.click(); prova(n + "toccando la foto il luogo esce", await g.evaluate("N.S.pl.length") == 2); pl = await g.evaluate("N.S.pl")
            await g.click("#carr .crea"); await g.wait_for_url("**/viaggio/#*", timeout=30000); await g.wait_for_selector(".gd1", timeout=30000); await foto(4)
            u = await g.evaluate("new URLSearchParams(location.hash.slice(1)).get('t')||''"); prova(n + "i luoghi scelti sono nel viaggio, anche quelli chiusi", all(x in u for x in pl), u + " / " + str(pl))
            await g.click("#riepilogo [data-az=chiudirie]"); await g.click(".gd1"); await g.wait_for_selector("#gv[open]", timeout=40000); prova(n + "la guida è in cima al viaggio, a un tocco", True)
            # prima: il cuore sulle foto della guida, poi un tasto (Stefano 30/12/2026 15:06)
            await g.evaluate("localStorage.setItem('fav','[]')"); await g.goto(B + "scorri/?lang=" + lg); await g.wait_for_selector("html.pronta", state="attached", timeout=60000); await g.wait_for_timeout(600); prova(n + "senza cuori nessun tasto in più", not await g.locator("#fav").is_visible())
            c1 = g.locator(".voce .vcuore"); q = await g.evaluate("(()=>{const v=document.querySelector('.voce'),c=v.querySelector('.cop').getBoundingClientRect(),h=v.querySelector('.vcuore').getBoundingClientRect(),f=v.querySelector('a.vfoto').getBoundingClientRect();return [h.left-c.left,c.right-f.right,h.top-f.top,h.width,f.left-h.right,getComputedStyle(v.querySelector('.vcuore'),'::before').backgroundColor===getComputedStyle(v.querySelector('a.vfoto'),'::before').backgroundColor&&getComputedStyle(v.querySelector('.vcuore')).backgroundColor==='rgba(0, 0, 0, 0)']})()")
            prova(n + "cuore a sinistra, specchio del tasto delle foto", abs(q[0] - q[1]) < 1.5 and abs(q[2]) < 1 and q[3] >= 43.5 and q[4] > 0 and q[5], str(q))
            u0 = g.url; await c1.nth(0).click(); await c1.nth(1).click(); prova(n + "il cuore salva e non apre la scheda", await g.evaluate("JSON.parse(localStorage.fav).length") == 2 and g.url == u0); await foto(5)
            await c1.nth(1).click(); prova(n + "un altro tocco toglie", await g.evaluate("JSON.parse(localStorage.fav).length") == 1); prova(n + "il tasto del viaggio non copre l'assistente", await g.evaluate("document.getElementById('fav').getBoundingClientRect().right<document.getElementById('chiediAch').getBoundingClientRect().left"))
            for forma in ("medio", "fitto"):
                await g.evaluate("f=>{document.documentElement.classList.remove('medio','fitto');document.documentElement.classList.add(f)}", forma); await g.wait_for_timeout(200)
                prova(n + forma + ": cuore e foto non si toccano", await g.evaluate("[...document.querySelectorAll('.voce')].slice(0,6).every(v=>{const a=v.querySelector('.vcuore').getBoundingClientRect(),b=v.querySelector('a.vfoto').getBoundingClientRect(),t=v.querySelector('h4').getBoundingClientRect();return (a.right<=b.left+3)&&(a.top>=t.bottom||a.bottom<=t.top||t.right<=a.left+1)})")); await foto(forma)
            await g.evaluate("f=>localStorage.setItem('fav',f)", str(FAV).replace("'", '"')); await g.reload(); await g.wait_for_selector("#fav:not([hidden])", timeout=30000); await g.click("#fav"); await g.wait_for_url("**/imposta/**"); await g.wait_for_selector("#carr[open]", timeout=30000)
            prova(n + "dai cuori si arriva coi luoghi già scelti", await g.evaluate("N.S.pl") == FAV); await foto(6)
            prova(n + "quattro domande e gli altri luoghi, tutte spente", await g.evaluate("[...document.querySelectorAll('.vuoi button')].map(b=>b.getAttribute('aria-checked')).join()") == "false,false,false,false,false")
            prova(n + "dietro non c'è un'altra pagina", not await g.locator("#main").is_visible()); prova(n + "ogni voce ha nome e spiegazione, e niente è coperto dal tasto", await g.evaluate("(()=>{const f=document.querySelector('.fg').getBoundingClientRect(),p=document.querySelector('.giu2').getBoundingClientRect(),v=[...document.querySelectorAll('.vuoi button')];return v.length===5&&v.every(b=>b.querySelector('b').textContent.length>3&&b.querySelector('small').textContent.length>10)&&f.bottom<=p.top+1&&p.bottom<=innerHeight+1})()"))
            await g.locator(".vuoi button").last.scroll_into_view_if_needed(); prova(n + "l'ultima voce si legge tutta", await g.evaluate("document.querySelector('.vuoi li:last-child').getBoundingClientRect().bottom<=document.querySelector('.giu2').getBoundingClientRect().top+1"))
            await g.locator("#carr .crea").click(); await g.wait_for_url("**/viaggio/#*", timeout=30000); await g.wait_for_function("(new URLSearchParams(location.hash.slice(1)).get('t')||'').length>5&&!location.hash.includes('so=1')", timeout=30000)
            u = await g.evaluate("new URLSearchParams(location.hash.slice(1)).get('t')"); prova(n + "senza altri posti: solo i suoi", sorted(x for x in u.replace("|", "~").split("~") if x) == sorted(FAV), u)
            await g.wait_for_selector("#riepilogo[open]", timeout=30000); q = await g.evaluate("V=>[document.querySelectorAll('#riepilogo .rg li button').length,/Pranzo|Cena|Lunch|Dinner/.test(document.querySelector('#riepilogo ol').textContent),!!document.querySelector('#riepilogo #lb')]"); prova(n + "si arriva sul riepilogo, col libretto in cima e senza pasti non chiesti", q == [2, False, True], str(q)); prova(n + "nella stessa zona niente cartina intera", await g.evaluate("!document.querySelector('[data-az=intero]')&&!document.querySelector('.rmappa')")); await foto(8)
            await g.click("#riepilogo #lb"); await g.wait_for_selector("#gv[open]", timeout=40000); prova(n + "il libretto si apre dal riepilogo", True)
            await g.reload(); await g.wait_for_selector("time", timeout=30000); prova(n + "riaperto il link, i pasti non tornano", not await g.evaluate("/Pranzo|Cena|Lunch|Dinner/.test([...document.querySelectorAll('#elenco time')].map(x=>x.closest('button').textContent).join())"))
            # tutto chiesto: pranzo, cena, visita guidata, sera (Roma ha tutto)
            await g.goto(B + "viaggio/imposta/?lang=" + lg + "&r=2#zona..1...giusto..roma-rm--fontana-di-trevi_roma-rm--galleria-borghese"); await g.wait_for_selector("#carr[open] .vuoi", timeout=30000)
            for k in "pcvs": await g.click(f".vuoi [data-v={k}]")
            await foto(9); await g.click("#carr .crea"); await g.wait_for_selector("#riepilogo[open]", timeout=40000); await foto(10)
            u = await g.evaluate("[new URLSearchParams(location.hash.slice(1)).get('t'),document.querySelector('#riepilogo').textContent]"); prova(n + "pranzo e cena nel riepilogo", bool(__import__("re").search("(Pranzo|Lunch).*(Cena|Dinner)", u[1], 16)), u[1][:300]); prova(n + "visite e serate: ci sono, o si dice che mancano", u[0].count("e:RM") + len(__import__("re").findall("Non ho trovato|I found no", u[1])) >= 2, u[0]); prova(n + "una proposta appena fatta non chiede di tornare alla proposta", not await g.locator("[data-az=proposta]").count())
            # un cuore toccato prima che arrivino i dati si salva e non apre niente
            await g.evaluate("localStorage.setItem('fav','[]')"); await g.route("**/scorri/*.json*", lambda r: asyncio.create_task(tardi(r))); await g.goto(B + "scorri/?lang=" + lg, wait_until="commit"); await g.wait_for_selector(".voce .vcuore"); await g.locator(".voce .vcuore").first.click(); pr = await g.evaluate("!document.documentElement.classList.contains('pronta')")
            await g.wait_for_selector("html.pronta", state="attached", timeout=60000); await g.wait_for_timeout(500); q = await g.evaluate("[JSON.parse(localStorage.fav).length,document.getElementById('scheda').hidden,document.querySelector('.vcuore').classList.contains('salvato'),document.getElementById('schermo').hidden]"); prova(n + "cuore toccato presto (" + str(pr) + ")", q == [1, True, True, True], str(q)); await g.unroute("**/scorri/*.json*")
            await g.route("**/imposta/*.json*", lambda r: asyncio.create_task(tardi(r))); await g.goto(B + "viaggio/imposta/?lang=" + lg + "&r=3#zona..1...giusto.." + "_".join(FAV), wait_until="commit"); vis = []
            for _ in range(12): vis.append(await g.evaluate("(()=>{const m=document.getElementById('main');return !!m&&getComputedStyle(m).visibility!=='hidden'})()")); await g.wait_for_timeout(150)
            await g.wait_for_selector("#carr[open] .vuoi", timeout=30000); prova(n + "con la rete lenta non si vede mai la pagina di prima", not any(vis), str(vis)); await g.unroute("**/imposta/*.json*")
            # gli Etruschi: dal filtro della guida al viaggio
            await g.evaluate("localStorage.setItem('fav','[]')"); await g.goto(B + "scorri/?lang=" + lg); await g.wait_for_selector("html.pronta", state="attached", timeout=60000)
            await g.locator("#sezioni button", has_text=__import__("re").compile("Archeologia|Archaeology")).first.click(); await g.wait_for_timeout(500); await g.locator("#filtri button", has_text=__import__("re").compile("Etruschi|Etruscan")).first.click(); await g.wait_for_timeout(700)
            nomi = "[...document.querySelectorAll('.voce')].slice(0,5).map(v=>v.dataset.pid)"; etr = await g.evaluate(nomi)
            for k in (0, 2, 3): await g.locator(".voce .vcuore").nth(k).click()
            sc = [etr[k] for k in (0, 2, 3)]; await foto(11); await g.click("#fav"); await g.wait_for_selector("#carr[open] .vuoi", timeout=30000); prova(n + "Etruschi: i tre siti scelti col filtro sono nel foglio", await g.evaluate("N.S.pl") == sc, str(sc)); await foto(12)
            await g.click("#carr [data-f=indietro]"); await g.wait_for_url("**/scorri/**", timeout=30000); await g.wait_for_selector("html.pronta", state="attached", timeout=60000); await g.wait_for_timeout(700); prova(n + "chiudendo si torna alla guida col filtro com'era", await g.evaluate(nomi) == etr)
            await g.click("#fav"); await g.wait_for_selector("#carr[open] .vuoi", timeout=30000); await g.click(".vuoi [data-v=v]"); await g.click("#carr .crea"); await g.wait_for_selector("#riepilogo[open]", timeout=40000)
            u = await g.evaluate("new URLSearchParams(location.hash.slice(1)).get('t')"); prova(n + "Etruschi: nel viaggio ci sono tutti e tre", all(x in u for x in sc), u); await foto(13)
            # luoghi distanti e traghetti: un viaggio solo, e due domande (Stefano 30/12/2026 20:09)
            CINQUE = "braies-bz--lago-di-braies_baunei-nu--cala-goloritze_bagnoregio-vt--civita-di-bagnoregio_firenze-fi--ponte-vecchio_alberobello-ba--trulli-siamesi"
            await g.goto(B + "viaggio/imposta/?lang=" + lg + "&r=1#zona..1...giusto.." + CINQUE); await g.wait_for_selector("#carr[open] .lont", timeout=30000)
            q = await g.evaluate("[N.S.pl.length,document.querySelectorAll('.lont').length,N.S.g,N.conto(),document.querySelector('.fg').textContent.includes('viaggi diversi')]"); prova(n + "un viaggio solo con tutti e cinque, e si chiede di distanze e traghetto", q[0] == 5 and q[1] == 2 and not q[4] and len(q[3]["nave"]) == 1 and 1200 < q[3]["k"] < 2600 and q[2] >= 5, str(q)); await foto(7)
            await g.click("[data-f=nave][data-v=no]"); prova(n + "senza traghetto Cala Goloritzé resta fuori", await g.evaluate("[N.S.pl.length,N.S.pl.join().includes('goloritze')]") == [4, False]); await g.click("[data-f=nave][data-v=si]"); prova(n + "e si può ripensarci", await g.evaluate("N.S.pl.length") == 5)
            await g.click("[data-f=zona][data-v=una]"); await g.wait_for_selector(".sel select"); prova(n + "una zona sola: si sceglie quale", await g.locator(".sel option").count() == 5 and await g.evaluate("N.S.pl.length") == 1); await foto(14); await g.click("[data-f=zona][data-v=tutti]"); prova(n + "e si torna a tutti", await g.evaluate("N.S.pl.length") == 5)
            gg = await g.evaluate("N.S.g"); await g.click(".vuoi [data-v=c]"); await g.click("#carr .crea"); await g.wait_for_selector("#riepilogo[open]", timeout=60000); q = await g.evaluate("[document.querySelectorAll('#riepilogo .rg').length,[...document.querySelectorAll('#riepilogo .spo')].map(x=>x.textContent),new URLSearchParams(location.hash.slice(1)).get('t')]")
            prova(n + "nel riepilogo gli spostamenti sono scritti, traghetto compreso", q[0] == gg and len(q[1]) >= 3 and any("traghetto" in x or "ferry" in x for x in q[1]) and all(x in q[2] for x in CINQUE.split("_")), str(q)); prova(n + "tutti e cinque si vedono davvero nel riepilogo, non solo nell'indirizzo", await g.evaluate("l=>{const v=new Set([...document.querySelectorAll('#riepilogo .rg li button')].map(b=>b.dataset.v));return l.filter(x=>!v.has(x))}", CINQUE.split("_")) == [], str(await g.evaluate("[...document.querySelectorAll('#riepilogo .rg li button')].map(b=>b.dataset.v)"))); await foto(15)
            prova(n + "in cima al riepilogo c'è la cartina con tutte le fermate", await g.locator("#rmappa .ferma").count() >= 4, str(await g.locator("#rmappa .ferma").count()))
            q = await g.evaluate("[...document.querySelectorAll('#riepilogo .rg')].map(x=>(x.querySelector('.az a')||{}).href||'')"); prova(n + "Google Maps di ogni giorno parte dalla base di quel giorno", sum("origin=40.0318" in x for x in q) == 1, str(q))
            await g.click(".rmappa button"); await g.wait_for_timeout(900); FE = "[...document.querySelectorAll('#carta .ferma')].map(x=>{const r=x.querySelector('i').getBoundingClientRect(),c=document.getElementById('carta').getBoundingClientRect();return r.left>=c.left&&r.right<=c.right&&r.top>=c.top&&r.bottom<=c.bottom})"
            q = await g.evaluate(FE); prova(n + "«Tutto»: la cartina mostra il viaggio intero, ogni fermata dentro", len(q) >= 4 and all(q) and await g.evaluate("document.querySelector('[data-az=intero]').getAttribute('aria-selected')") == "true", str(q)); prova(n + "ogni luogo ha il suo punto, anche la gita in giornata", len(q) == 5, str(q)); prova(n + "e sotto un giorno per riga", await g.locator("#elenco .gint").count() == gg); await foto(17)
            q = await g.evaluate("(()=>{const b=[...document.querySelectorAll('#carta .ferma b')].map(x=>x.getBoundingClientRect());let n=0;b.forEach((x,i)=>b.forEach((y,j)=>{if(j>i&&Math.min(x.right,y.right)-Math.max(x.left,y.left)>4&&Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top)>4)n++}));return n})()"); prova(n + "i nomi sulla cartina non si coprono", q == 0, str(q))
            # togliere un luogo lontano: il viaggio si accorcia e si rifà lì per lì, e si può annullare (Stefano 30/12/2026 21:29)
            await g.wait_for_function("[...document.querySelectorAll('.ln small')].some(x=>/traghetto|ferry/.test(x.textContent))", timeout=60000); prova(n + "sotto ogni luogo lontano c'è quanto si risparmia", True); await foto(19); h0 = await g.evaluate("V.G.length"); t0 = await g.evaluate("performance.now()")
            await g.click(".tv[data-v='baunei-nu--cala-goloritze']"); await g.wait_for_function("!document.body.classList.contains('aspetta')&&!V.G.some(g=>g.righe.some(r=>r.x.id==='baunei-nu--cala-goloritze'))", timeout=30000); ms = await g.evaluate("performance.now()") - t0
            q = await g.evaluate("[V.G.length,V.S.tr.some(x=>x&&x.nave),V.G.flatMap(g=>g.righe.map(r=>r.x.id)).filter(x=>x.includes('--')).length,V.intero,document.querySelector('#detto').textContent]"); prova(n + "tolta la Sardegna: meno giorni, niente traghetto, gli altri quattro restano", q[0] < h0 and not q[1] and q[2] == 4 and q[3], str(q)); prova(n + "in meno di tre secondi", ms < 3000, str(ms)); print(nome, "rifatto in", round(ms), "ms", q[4]); await g.wait_for_timeout(600); await foto(20)
            await g.click("#detto button"); await g.wait_for_function("V.G.some(g=>g.righe.some(r=>r.x.id==='baunei-nu--cala-goloritze'))", timeout=30000); prova(n + "«Annulla» rimette tutto", await g.evaluate("V.G.length") == h0 and await g.evaluate("V.intero"))
            await g.locator("#elenco .gint").nth(1).click(); await g.wait_for_timeout(900); prova(n + "il giorno di spostamento mostra da dove a dove", await g.locator("#carta .ferma").count() == 2 and await g.locator("#elenco .spo").count() == 1, str(await g.locator("#carta .ferma").count())); await foto(18)
            await g.locator("#giorni [data-az=giorno]").nth(2).click(); await g.wait_for_timeout(700); prova(n + "gli altri giorni restano da vicino, come sempre", await g.locator("#carta .ferma").count() == 0 and await g.locator("#elenco .rt").count() >= 1); await g.click("[data-az=intero]"); await g.wait_for_timeout(500); prova(n + "e si torna a tutto il viaggio", await g.locator("#carta .ferma").count() >= 4)
            await g.click(".man") if await g.locator(".man").is_visible() else None
            await g.evaluate("V.az.riepilogo();document.querySelector('#riepilogo .spo').scrollIntoView()"); await foto(16); await g.reload(); await g.wait_for_selector("#giorni", state="attached", timeout=30000); await g.wait_for_timeout(500); prova(n + "riaperto il link, gli spostamenti restano", "tr=" in g.url)
            # vicini: nessuna domanda
            await g.goto(B + "viaggio/imposta/?lang=" + lg + "&r=9#zona..1...giusto.." + "_".join(FAV)); await g.wait_for_selector("#carr[open] .vuoi", timeout=30000); prova(n + "luoghi vicini: nessuna domanda", await g.locator(".lont").count() == 0)
            # un luogo scelto che chiude presto passa davanti alle aggiunte (30/12/2026: la Torre del Mangia finiva alle 16:10, dopo la chiusura)
            for luoghi in ("siena-si--piazza-del-campo_siena-si--torre-del-mangia", "siena-si--torre-del-mangia", "siena-si--santa-maria-della-scala_siena-si--torre-del-mangia"):
                await g.goto(B + "viaggio/imposta/?lang=it&q=" + str(len(luoghi)) + "#zona..1.2027-01-14..giusto.." + luoghi); await g.wait_for_function("window.N&&N.ci&&N.scelti_().length===N.S.pl.length&&N.S.pl.length>0"); await g.evaluate("N.fai('crea')"); await g.wait_for_url("**/viaggio/#*", timeout=30000)
                await g.wait_for_function("[...document.querySelectorAll('time')].some(x=>/Torre del Mangia/.test(x.closest('button').textContent))", timeout=30000); q = await g.evaluate("[...document.querySelectorAll('time')].map(x=>x.closest('button').parentElement.parentElement.textContent).filter(x=>/Torre del Mangia/.test(x)&&/chiuso/.test(x)).length"); prova(n + "la Torre del Mangia si trova aperta (" + luoghi[-40:] + ")", not q)
            prova(n + "nessun errore", not er, str(er[:3])); await c.close()
        await b.close()
asyncio.run(main()); print(f"prova scegli: {ok} riuscite, {len(male)} fallite"); sys.exit(1 if male else 0)
