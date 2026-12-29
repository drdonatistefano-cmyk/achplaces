import asyncio
from playwright.async_api import async_playwright
B='https://achplaces.com/'
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch(); k=await p.chromium.launch()
        for i,(b,vw,vh,u) in enumerate(((w,390,800,'?lang=it'),(k,1440,860,'?lang=it'),(w,1470,860,'?lang=en'),(k,390,800,'?lang=it'))):
            c=await b.new_context(viewport={'width':vw,'height':vh},locale='it-IT'); g=await c.new_page()
            g.on('pageerror',lambda e:print(i,'ERR',str(e)[:200])); g.on('response',lambda r:print(i,r.status,r.url[:170]) if r.status>=400 else None)
            try:
                r=await g.goto(B+u,wait_until='commit'); await g.wait_for_selector('.voce img'); await g.wait_for_function("[...document.querySelectorAll('.voce img')].slice(0,2).every(i=>i.complete&&i.naturalWidth>90)"); t=await g.evaluate("Math.round(performance.now())")
                await g.wait_for_selector('html.pronta',state='attached',timeout=60000); t2=await g.evaluate("Math.round(performance.now())"); await g.wait_for_timeout(2500); await g.screenshot(path=f'out/v{i}a.png')
                print(i,r.status,'foto',t,'pronta',t2,await g.inner_text('.pillc'),await g.locator('.voce a.vfoto').count(),await g.evaluate("document.documentElement.scrollWidth-innerWidth"))
                await g.click('.voce h4 .apri >> nth=0'); await g.wait_for_selector('#scheda h2'); await g.wait_for_timeout(1500); await g.screenshot(path=f'out/v{i}b.png'); print(i,await g.inner_text('#scheda h2'),await g.locator('#scheda [data-salva]').count()); await g.keyboard.press('Escape')
                await g.click('#cercab'); await g.fill('#q','castel del monte'); await g.wait_for_timeout(1500); print(i,'cerca',(await g.inner_text('#vista'))[:80].replace('\n',' | '))
                await g.click('nav.basso [data-v=mappa]'); await g.wait_for_function('SCORRI.punti()>0',timeout=60000); await g.wait_for_timeout(2500); await g.screenshot(path=f'out/v{i}c.png'); await g.click('nav.basso [data-v=viaggio]'); await g.wait_for_url('**/viaggio/**',timeout=30000); print(i,'mappa e viaggio ok')
            except Exception as x: print(i,'MALE',str(x)[:300]); await g.screenshot(path=f'out/v{i}x.png')
        await w.close(); await k.close()
asyncio.run(m())
