import asyncio
from playwright.async_api import async_playwright
B='https://achplaces.com/'
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch(); k=await p.chromium.launch()
        for i,(b,vw,vh,u) in enumerate(((w,390,800,'?lang=it'),(k,1440,860,'?lang=it'),(w,1470,860,'?lang=en'),(k,390,800,'?lang=en'))):
            c=await b.new_context(viewport={'width':vw,'height':vh},locale='it-IT'); g=await c.new_page(); n=0
            g.on('pageerror',lambda e:print(i,'ERR',str(e)[:200])); g.on('response',lambda r:print(i,r.status,r.url[:150]) if r.status>=400 and 'wikimedia' not in r.url else None)
            async def foto(): nonlocal n; await g.wait_for_timeout(1600); await g.screenshot(path=f'out/v{i}{n}.png'); n+=1
            try:
                await g.goto(B+u); await g.wait_for_selector('html.pronta',state='attached',timeout=60000)
                await g.click('#cercab'); await g.fill('#q','la rocca di lugo'); await g.wait_for_selector('.risultato'); print(i,(await g.inner_text('.risultato >> nth=0')).replace('\n',' | ')); await foto()
                await g.click('.risultato >> nth=0'); await g.wait_for_selector('#scheda .stx h2'); print(i,(await g.inner_text('.stx')).replace('\n',' | ')); await foto(); await g.click('#scheda .sx')
                await g.click('#chiediAch'); await g.wait_for_selector('#ach h2'); print(i,(await g.inner_text('#ach'))[:120].replace('\n',' | ')); await foto()
                await g.goto(B+'viaggio/'+u+'#c=ravenna-ra&d=2027-04-10&g=3&m=a'); await g.wait_for_selector('.rim',timeout=60000); t=await g.inner_text('body'); print(i,'rimasti fuori',await g.locator('.rim').count(),'Rocca di Lugo' in t); await g.evaluate("document.querySelector('.rim').scrollIntoView()"); await foto()
                r=await g.goto(B+('en/' if 'en' in u else '')+'comune/lugo-ra/'); print(i,r.status,await g.inner_text('h1'),await g.evaluate("getComputedStyle(document.body).backgroundColor+getComputedStyle(document.querySelector('h1')).fontFamily")); await foto()
                r=await g.goto(B+'fonti/'); print(i,'fonti',r.status,await g.locator('.fgrp p').count()); await foto()
            except Exception as x: print(i,'MALE',str(x)[:300]); await g.screenshot(path=f'out/v{i}x.png')
        await w.close(); await k.close()
asyncio.run(m())
