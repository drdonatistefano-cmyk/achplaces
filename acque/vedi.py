import asyncio
from playwright.async_api import async_playwright
B='https://achplaces.com/'
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch(); c=await w.new_context(viewport={'width':390,'height':844},locale='it-IT'); g=await c.new_page()
        g.on('pageerror',lambda e:print('ERR',str(e)[:200])); g.on('response',lambda r:r.status>=400 and print(r.status,r.url[:110]))
        await g.goto(B+'?lang=it'); await g.wait_for_selector('html.pronta',state='attached',timeout=60000)
        await g.click('#chiediAch'); await g.click('.achR >> nth=0'); await g.wait_for_function('window.ACH_SAGOME',timeout=30000); await g.wait_for_timeout(600)
        print('regioni',await g.locator('#ach .gri .zsag').count(),'sagome',await g.locator('#ach .gri svg.sag path').count()); await g.screenshot(path='out/v1.png')
        await g.click('#ach .gri button >> nth=4'); await g.wait_for_timeout(400); print('province',await g.locator('#ach .gri svg.sag path').count()); await g.click('.achR >> nth=0'); await g.click('.achG button >> nth=2'); await g.wait_for_timeout(400)
        print('tipi',await g.locator('#ach .gri i svg').count()); await g.screenshot(path='out/v2.png'); await w.close()
asyncio.run(m())
