#!/usr/bin/env python3
"""Prova della scelta dei singoli luoghi (Stefano 30/12/2026 14:26: «poter scegliere anche i luoghi dopo aver fatto una selezione o anche prima, affinché poi
sia costruito il viaggio e la guida direttamente»): i luoghi scelti ci sono tutti e una volta sola, anche se chiusi quel giorno; si scelgono dalla zona, per nome,
dai Salvati e dalla guida; il viaggio e la guida nascono con un tocco.  uso: python3 sorgenti/viaggio/prova_scegli.py [cartella del sito]   (FOTO=cartella per le foto)"""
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
            # dopo una selezione: la zona e un tema restringono l'elenco
            await g.evaluate("N.S.liv='zona';N.S.area=N.trova('zona','chianti');N.S.voci={[N.I.voci.findIndex(v=>v[1]==='medioevo')]:2};N.agg()"); await foto(1); await g.click(".bl"); await g.wait_for_selector(".ll .lr")
            prova(n + "l'elenco sta nella zona e nel tema", await g.evaluate("[...document.querySelectorAll('.ll .lr')].every(b=>{const i=N.FL&&N.I.luoghi.findIndex((l,i)=>N.idDi(i)===b.dataset.v);return N.dentro('zona',N.S.area)(N.I.luoghi[i][1])})")); await foto(2)
            await g.locator(".ll .lr").nth(0).click(); await g.locator(".ll .lr").nth(1).click(); prova(n + "due luoghi scelti", await g.evaluate("N.S.pl.length") == 2)
            # per nome, fuori dalla zona
            await g.fill("#luo-q", "torre di pisa"); await g.wait_for_function("[...document.querySelectorAll('.ll .lr b')].some(b=>/pisa|pendente/i.test(b.textContent))"); await g.locator(".ll .lr").nth(0).click(); prova(n + "un luogo cercato per nome entra", await g.evaluate("N.S.pl.length") == 3)
            await g.click(".lt [data-v=salvati]"); await g.wait_for_selector(".ll .tutti"); prova(n + "i Salvati sono quelli della guida", await g.evaluate("[...document.querySelectorAll('.ll .lr')].map(b=>b.dataset.v)") == FAV); await foto(3)
            await g.click(".ll .tutti button"); await g.wait_for_function("N.S.pl.length===5"); await g.click(".lt [data-v=scelti]"); await g.wait_for_timeout(200); prova(n + "i Scelti sono cinque", await g.locator(".ll .lr").count() == 5)
            prova(n + "tasti abbastanza grandi", not (q := await g.evaluate("[...document.querySelectorAll('#luo button')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.width<41.5||r.height<41.5)}).map(e=>e.textContent)")), str(q))
            await g.click(".lp .crea"); await g.wait_for_selector("#carr[open]"); await g.wait_for_timeout(300); await foto(4)
            prova(n + "«Il tuo viaggio» mostra i luoghi e i due tasti", await g.evaluate("document.querySelectorAll('.tuoi li').length===5&&[...document.querySelectorAll('.due2 .crea')].every(b=>{const r=b.getBoundingClientRect();return r.bottom<=innerHeight+1&&b.scrollWidth<=b.clientWidth+1})"))
            await g.locator(".tuoi li button").first.click(); prova(n + "un luogo si toglie", await g.evaluate("N.S.pl.length") == 4); pl = await g.evaluate("N.S.pl")
            await g.click("#carr [data-f=guida]"); await g.wait_for_url("**/viaggio/#*", timeout=30000); await g.wait_for_function("window.VIAGGIO||window.V||document.querySelector('#gv[open]')", timeout=30000)
            await g.wait_for_selector("#gv[open]", timeout=40000); prova(n + "la guida si apre da sola", True); await foto(5)
            u = await g.evaluate("new URLSearchParams(location.hash.slice(1)).get('t')||''"); prova(n + "i luoghi scelti sono nel viaggio, anche quelli chiusi", all(x in u for x in pl), u + " / " + str(pl)); prova(n + "la guida non si riapre da sola la volta dopo", "gu=1" not in g.url)
            # prima: dalla guida, dai Salvati
            await g.goto(B + "scorri/?lang=" + lg + "#salvati"); await g.wait_for_selector(".invsal", timeout=30000); await foto(6); await g.click(".invsal"); await g.wait_for_url("**/imposta/**"); await g.wait_for_selector("#carr[open]", timeout=30000)
            prova(n + "dai Salvati si arriva coi luoghi già scelti", await g.evaluate("N.S.pl") == FAV and await g.locator(".tuoi li").count() == 2); await foto(7)
            await g.click("#carr [data-f=solo][data-v='1']"); await g.locator(".due2 .crea").first.click(); await g.wait_for_url("**/viaggio/#*", timeout=30000); await g.wait_for_function("(new URLSearchParams(location.hash.slice(1)).get('t')||'').length>5&&!location.hash.includes('so=1')", timeout=30000)
            u = await g.evaluate("new URLSearchParams(location.hash.slice(1)).get('t')"); prova(n + "«Solo questi»: nient'altro", sorted(x for x in u.replace("|", "~").split("~") if x) == sorted(FAV), u); await foto(8)
            # un luogo scelto che chiude presto passa davanti alle aggiunte (30/12/2026: la Torre del Mangia finiva alle 16:10, dopo la chiusura)
            for luoghi in ("siena-si--piazza-del-campo_siena-si--torre-del-mangia", "siena-si--torre-del-mangia", "siena-si--santa-maria-della-scala_siena-si--torre-del-mangia"):
                await g.goto(B + "viaggio/imposta/?lang=it&q=" + str(len(luoghi)) + "#zona..1.2027-01-14..giusto.." + luoghi); await g.wait_for_function("window.N&&N.ci&&N.scelti_().length===N.S.pl.length&&N.S.pl.length>0"); await g.evaluate("N.fai('crea')"); await g.wait_for_url("**/viaggio/#*", timeout=30000)
                await g.wait_for_function("[...document.querySelectorAll('time')].some(x=>/Torre del Mangia/.test(x.closest('button').textContent))", timeout=30000); q = await g.evaluate("[...document.querySelectorAll('time')].map(x=>x.closest('button').parentElement.parentElement.textContent).filter(x=>/Torre del Mangia/.test(x)&&/chiuso/.test(x)).length"); prova(n + "la Torre del Mangia si trova aperta (" + luoghi[-40:] + ")", not q)
            prova(n + "nessun errore", not er, str(er[:3])); await c.close()
        await b.close()
asyncio.run(main()); print(f"prova scegli: {ok} riuscite, {len(male)} fallite"); sys.exit(1 if male else 0)
