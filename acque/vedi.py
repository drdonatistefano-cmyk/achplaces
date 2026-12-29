import asyncio
from playwright.async_api import async_playwright
B='https://achplaces.com/'
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch(); b=w
        c=await b.new_context(viewport={'width':390,'height':844},locale='it-IT'); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:200])); g.on('response',lambda r:print(r.status,r.url[:150]) if r.status>=400 and 'wikimedia' not in r.url else None)
        for q in ('it','en'):
            await g.goto(B+'?lang='+q); await g.wait_for_selector('html.pronta',state='attached',timeout=60000); print(q,(await g.inner_text('.pillc')).replace('\n',' | '))
            await g.click('#cercab')
            for x in ('castello di montalto dora','castello di brucoli','torre malatestiana castel colonna'):
                await g.fill('#q',x); await g.wait_for_timeout(500); print(q,x,'->',(await g.inner_text('.risultato >> nth=0')).replace('\n',' | '))
            await g.fill('#q','castello di montalto dora'); await g.click('.risultato >> nth=0'); await g.wait_for_selector('#scheda .stx h2'); await g.wait_for_timeout(2500); await g.screenshot(path=f'out/{q}1.png'); print((await g.inner_text('.lead'))[:160]); await g.click('#scheda .sx')
        await g.goto(B+'#bologna-bo'); await g.wait_for_selector('.ptesto h2',timeout=60000); await g.wait_for_timeout(1500); await g.evaluate("document.querySelector('.pagina').scrollTop=2600"); await g.wait_for_timeout(3500); await g.screenshot(path='out/bo.png'); print('Bologna senza foto',await g.locator('.voce .senzafoto').count(),'di',await g.locator('.voce').count())
        await w.close()
asyncio.run(m())
