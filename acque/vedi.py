import asyncio
from playwright.async_api import async_playwright
B='https://achplaces.com/'
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch()
        for i,u in enumerate(('viaggio/index.html?scheda=ia#c=matera-mt&d=2027-04-10&g=2&m=p','viaggio/index.html?lang=en&scheda=ia#c=siena-si&d=2027-05-03&g=3&m=a'))):
            c=await w.new_context(viewport={'width':390,'height':800}); g=await c.new_page()
            g.on('pageerror',lambda e:print(i,'ERR',str(e)[:200])); g.on('response',lambda r:print(i,r.status,r.url[:170]) if r.status>=400 else None)
            r=await g.goto(B+u); await g.wait_for_timeout(9000); print(i,r.status,(await g.inner_text('body'))[:160].replace('\n',' | ')); await g.screenshot(path=f'out/v{i}.png')
        await w.close()
asyncio.run(m())
