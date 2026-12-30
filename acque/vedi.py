import asyncio
from playwright.async_api import async_playwright
B='https://achplaces.com/'
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch(); c=await w.new_context(viewport={'width':390,'height':844},locale='it-IT'); g=await c.new_page()
        g.on('pageerror',lambda e:print('ERR',str(e)[:200])); g.on('response',lambda r:r.status>=400 and print(r.status,r.url[:110]))
        await g.goto(B+'?lang=it'); await g.wait_for_selector('html.pronta',state='attached',timeout=60000); print(await g.inner_text('#pconta'))
        for q in ('Pentema','Pupaggi','Centopietre','Mazzorbo','castello di Montemassi'):
            print(q,await g.evaluate("q=>{const r=(SCORRI.cerca?SCORRI.cerca(q):[]);return r&&r.length}",q) if await g.evaluate("!!SCORRI.cerca") else '')
        for i in ('torriglia-ge--pentema','patu-le--centopietre'):
            await g.evaluate("i=>{document.getElementById('scheda').hidden=true;SCORRI.apriScheda(i)}",i); await g.wait_for_timeout(3000); print(i,(await g.inner_text('#scheda .stx'))[:160].replace('\n',' | ')); print(await g.evaluate("getComputedStyle(document.querySelector('#scheda .shero')).backgroundImage.slice(0,90)")); await g.screenshot(path='out/'+i[:8]+'.png')
        await g.wait_for_timeout(1500); h=await c.new_page(); await h.goto(B+'viaggio/index.html?lang=it#dove=torriglia-ge'); await h.wait_for_function('window.V&&V.G&&V.G.length',timeout=60000); print('viaggio',await h.evaluate("V.G.map(g=>g.righe.map(r=>r.x.n).join(', ')).join(' / ')")); await w.close()
asyncio.run(m())
