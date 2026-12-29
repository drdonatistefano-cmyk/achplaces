import asyncio
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch(); k=await p.chromium.launch()
        for i,(b,vw,vh) in enumerate(((w,390,800),(k,1440,860))):
            c=await b.new_context(viewport={'width':vw,'height':vh}); g=await c.new_page()
            g.on('pageerror',lambda e:print(i,'ERR',str(e)[:200])); g.on('response',lambda r:print(i,r.status,r.url[:170]) if r.status>=400 else None)
            r=await g.goto('https://achplaces.com/viaggio/?lang=it#c=matera-mt&d=2027-04-10&g=2&m=p'); await g.wait_for_function("window.V&&V.G&&V.G.length",timeout=60000); await g.wait_for_timeout(3000)
            await g.evaluate("V.az.riepilogo();document.querySelector('.ia-sei').scrollIntoView({block:'center'})"); await g.wait_for_timeout(1500); await g.screenshot(path=f'out/v{i}a.png')
            await g.click('.ia-sei .ia-o-bimbi'); await g.wait_for_timeout(800); print(i,r.status,await g.evaluate("[document.querySelectorAll('.ia-sei button').length,document.querySelector('#ia').open,document.querySelector('#ia [aria-pressed=true]').dataset.v]"))
        await w.close(); await k.close()
asyncio.run(m())
