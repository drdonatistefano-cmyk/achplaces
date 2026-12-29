import asyncio
from playwright.async_api import async_playwright
B='https://achplaces.com/'
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch()
        for i,(vw,vh,q) in enumerate(((390,844,'it'),(1470,860,'en'))):
            c=await w.new_context(viewport={'width':vw,'height':vh},locale='it-IT'); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',str(e)[:200])); g.on('response',lambda r:r.status>=400 and print(r.status,r.url[:120]))
            await g.goto(B+'?lang='+q); await g.wait_for_selector('html.pronta',state='attached',timeout=60000); await g.click('#formab [data-fo=medio]'); await g.wait_for_timeout(5000); await g.screenshot(path=f'out/m{i}.png')
            print(q,await g.evaluate("(()=>{const v=[...document.querySelectorAll('.voce .cop')].slice(0,12).map(x=>x.getBoundingClientRect());return [v.filter(r=>Math.abs(r.top-v[0].top)<2).length,Math.round(v[0].width),Math.round(v[0].height)]})()"),await g.inner_text('#formab'))
            await g.reload(); await g.wait_for_selector('html.pronta',state='attached',timeout=60000); print('resta',await g.evaluate("document.documentElement.className"))
            await g.evaluate("SCORRI.apriComune('bologna-bo')"); await g.wait_for_timeout(4000); print('Bologna',await g.locator('#pgrid .voce').count(),'senza foto',await g.locator('#pgrid .senzafoto').count()); await g.evaluate("document.querySelector('.pagina').scrollTop=900"); await g.wait_for_timeout(4000); await g.screenshot(path=f'out/b{i}.png')
        await w.close()
asyncio.run(m())
