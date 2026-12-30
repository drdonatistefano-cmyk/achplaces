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
  if(no.length)o.male.push(nomi+' mancano '+no.map(i=>L[i][0]));if(Object.values(v).some(x=>x>1))o.male.push(nomi+' ripetuti');if(N.S.solo&&Object.keys(v).length>sc.size)o.male.push(nomi+' solo questi, ma ce ne sono altri');if(G.length>7||G.some(d=>!d.r.length))o.male.push(nomi+' giorni vuoti')
  const z=N.stato();N.leggi(z);if(N.stato()!==z)o.male.push(nomi+' indirizzo')}
 return o}"""
FAV = ["siena-si--piazza-del-campo", "siena-si--torre-del-mangia"]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); B = f"http://127.0.0.1:{S.server_port}/"; c = await b.new_context(locale="it-IT"); g = await c.new_page()
        await g.goto(B + "viaggio/imposta/"); await g.wait_for_function("window.N&&N.ci&&N.pronto"); o = await g.evaluate(CASO, [160, 7])
        prova(f"{o['n']} scelte a caso: ogni luogo c'è, una volta sola", not o["male"], str(o["male"][:6])); prova("il viaggio si compone in fretta", o["ms"] < 2500, str(o["ms"])); print("il più lento", round(o["ms"]), "ms"); await c.close()
        for nome, w, h, lg in (("telefono", 390, 780, "it"), ("piccolo", 360, 640, "en"), ("pc", 1280, 800, "it")):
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
            await g.click(".gd1"); await g.wait_for_selector("#gv[open]", timeout=40000); prova(n + "la guida è in cima al viaggio, a un tocco", True)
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
            await g.click("#carr .sw"); await g.locator("#carr .crea").click(); await g.wait_for_url("**/viaggio/#*", timeout=30000); await g.wait_for_function("(new URLSearchParams(location.hash.slice(1)).get('t')||'').length>5&&!location.hash.includes('so=1')", timeout=30000)
            u = await g.evaluate("new URLSearchParams(location.hash.slice(1)).get('t')"); prova(n + "senza altri posti: solo i suoi", sorted(x for x in u.replace("|", "~").split("~") if x) == sorted(FAV), u)
            # cuori in mezza Italia: si parte dalla regione che ne ha di più
            await g.goto(B + "viaggio/imposta/?lang=" + lg + "&r=1#zona..1...giusto..roma-rm--fontana-di-trevi_" + "_".join(FAV) + "_taormina-me--teatro-antico-di-taormina"); await g.wait_for_selector("#carr[open] .regi", timeout=30000); prova(n + "salvati lontani: prima la regione con più cuori", await g.evaluate("N.S.pl") == FAV); await foto(7)
            await g.click(".regi [data-v=tutti]"); prova(n + "e con un tocco tutti", await g.evaluate("N.S.pl.length") == 4)
            # un luogo scelto che chiude presto passa davanti alle aggiunte (30/12/2026: la Torre del Mangia finiva alle 16:10, dopo la chiusura)
            for luoghi in ("siena-si--piazza-del-campo_siena-si--torre-del-mangia", "siena-si--torre-del-mangia", "siena-si--santa-maria-della-scala_siena-si--torre-del-mangia"):
                await g.goto(B + "viaggio/imposta/?lang=it&q=" + str(len(luoghi)) + "#zona..1.2027-01-14..giusto.." + luoghi); await g.wait_for_function("window.N&&N.ci&&N.scelti_().length===N.S.pl.length&&N.S.pl.length>0"); await g.evaluate("N.fai('crea')"); await g.wait_for_url("**/viaggio/#*", timeout=30000)
                await g.wait_for_function("[...document.querySelectorAll('time')].some(x=>/Torre del Mangia/.test(x.closest('button').textContent))", timeout=30000); q = await g.evaluate("[...document.querySelectorAll('time')].map(x=>x.closest('button').parentElement.parentElement.textContent).filter(x=>/Torre del Mangia/.test(x)&&/chiuso/.test(x)).length"); prova(n + "la Torre del Mangia si trova aperta (" + luoghi[-40:] + ")", not q)
            prova(n + "nessun errore", not er, str(er[:3])); await c.close()
        await b.close()
asyncio.run(main()); print(f"prova scegli: {ok} riuscite, {len(male)} fallite"); sys.exit(1 if male else 0)
