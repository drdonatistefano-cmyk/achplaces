import asyncio
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch(); c=await w.new_context(locale='it-IT')
        for d,n in (('torriglia-ge','Pentema'),('sellano-pg','Pupaggi'),('molazzana-lu','Sassi'),('comano-ms','Crespiano')):
            h=await c.new_page(); h.on('response',lambda r:r.status>=400 and print(r.status,r.url[:100])); h.on('pageerror',lambda e:print('ERR',str(e)[:200])); await h.goto('https://achplaces.com/viaggio/index.html?lang=it#dove='+d); 
            try: await h.wait_for_function('window.V&&V.G&&V.G.length',timeout=40000)
            except Exception: print(d,'NON PARTE',(await h.inner_text('body'))[:200].replace('\n',' ')); await h.close(); continue
             await h.wait_for_timeout(1500)
            print(d,'nei dati' if await h.evaluate("n=>Object.values(V.D.id).some(x=>x.n===n)",n) else 'NON nei dati','|',await h.evaluate("V.G.map(g=>g.righe.map(r=>r.x.n).join(', ')).join(' / ')"),'| rimasti fuori:',await h.evaluate("(document.querySelector('.rim')||{innerText:''}).innerText.replace(/\\n/g,' ').slice(0,200)")); await h.close()
        await w.close()
asyncio.run(m())
