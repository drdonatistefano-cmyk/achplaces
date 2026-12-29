import asyncio
from playwright.async_api import async_playwright
B='https://achplaces.com/viaggio/'
F="V.G.map(g=>[g.giorno,g.righe.map(r=>r.x.id).join(),g.cena&&g.cena.id].join('|'))"
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch()
        for i,(vw,vh,l) in enumerate(((1470,840,'it'),(390,780,'it'),(390,780,'en'))):
            async def nuova():
                c=await w.new_context(viewport={'width':vw,'height':vh}); g=await c.new_page(); g.on('pageerror',lambda e:print(i,'ERR',str(e)[:200])); g.on('response',lambda r:print(i,r.status,r.url[:170]) if r.status>=400 else None); return g
            try:
                g=await nuova(); await g.goto(B+'imposta/?lang='+l); await g.click('.bg'); await g.wait_for_timeout(700); await g.click('#pronti [data-v=scorri]'); await g.wait_for_timeout(2500); await g.screenshot(path=f'out/v{i}a.png')
                await g.click(".sc section[data-i='0'] [data-f=mix]"); await g.wait_for_timeout(500); await g.click('.mix [data-f=fam][data-v=storia]'); await g.wait_for_timeout(600); await g.screenshot(path=f'out/v{i}b.png'); print(i,l,await g.evaluate("[document.querySelectorAll('.mix .gett svg').length,document.querySelectorAll('.mix .gett button').length]"))
                await g.goto(B+f'?lang={l}#c=matera-mt&d=2027-04-10&g=2&m=p'); await g.wait_for_function('window.V&&V.G&&V.G.length',timeout=60000); await g.wait_for_timeout(9000)
                await g.evaluate('V.az.riepilogo()'); await g.click('#lb'); await g.wait_for_selector('.gv-via',timeout=30000); await g.click('.gv-via'); await g.evaluate('LETTORE.vai(3)'); await g.wait_for_timeout(2500); await g.screenshot(path=f'out/v{i}c.png')
                u=await g.evaluate('V.linkViaggio()'); io=await g.evaluate(F); a=await nuova(); await a.goto(u); await a.wait_for_function('window.V&&V.G&&V.G.length',timeout=60000); await a.wait_for_timeout(9000); tu=await a.evaluate(F); print(i,l,'stesso viaggio:',io==tu,u[:60]); 
                if io!=tu: print(io,tu)
            except Exception as x: print(i,'MALE',str(x)[:400])
        await w.close()
asyncio.run(m())
