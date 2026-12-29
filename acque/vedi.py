import asyncio
from playwright.async_api import async_playwright
B='https://achplaces.com/'
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch(); k=await p.chromium.launch()
        for i,(b,vw,vh,u) in enumerate(((w,390,800,'viaggio/?lang=it#c=matera-mt&d=2027-04-10&g=2&m=p'),(k,1440,860,'viaggio/?lang=it#c=matera-mt&d=2027-04-10&g=2&m=p'),(w,390,800,'viaggio/?lang=en#c=siena-si&d=2027-05-03&g=3&m=a'))):
            c=await b.new_context(viewport={'width':vw,'height':vh}); g=await c.new_page()
            g.on('pageerror',lambda e:print(i,'ERR',str(e)[:200])); g.on('response',lambda r:print(i,r.status,r.url[:170]) if r.status>=400 else None)
            try:
                r=await g.goto(B+u); await g.wait_for_function("window.V&&V.G&&V.G.length",timeout=60000); await g.wait_for_timeout(4000)
                await g.evaluate("V.az.riepilogo()"); await g.wait_for_timeout(1500); await g.screenshot(path=f'out/v{i}a.png'); await g.click('#lb'); await g.wait_for_selector('.gv-via',timeout=30000); await g.wait_for_timeout(2000); await g.screenshot(path=f'out/v{i}b.png'); await g.click('.gv-via')
                await g.wait_for_function("V.guidaPronta()",timeout=120000); n=await g.evaluate("LETTORE.capitoli().length"); wk=await g.evaluate("Object.keys(V.guidaPronta()).length")
                await g.evaluate("LETTORE.vai(3)"); await g.wait_for_timeout(2500); await g.screenshot(path=f'out/v{i}c.png')
                await g.evaluate(f"LETTORE.vai({n-1})"); await g.click('[data-az=librettopdf]'); await g.wait_for_selector('.gv-s a[download], .gv-s [data-az=librettodai]',timeout=90000)
                print(i,r.status,n,'capitoli',wk,'storie, PDF pagine',await g.evaluate("V.ultimoLibretto.getNumberOfPages()"))
            except Exception as x: print(i,'MALE',str(x)[:300]); await g.screenshot(path=f'out/v{i}x.png')
        await w.close(); await k.close()
asyncio.run(m())
