import asyncio
from playwright.async_api import async_playwright
B='https://servizi.achplaces.com/anteprima/places/claude/places-viaggio-prompt/viaggio/'
async def m():
    async with async_playwright() as p:
        w=await p.webkit.launch()
        for i,u in enumerate((B+'prova-ia.html',B+'index.html#c=matera-mt&d=2027-04-10&g=2&m=p&r=giusto&k=1')):
            c=await w.new_context(viewport={'width':390,'height':800}); g=await c.new_page()
            g.on('pageerror',lambda e:print(i,'ERR',str(e)[:200])); g.on('console',lambda e:print(i,'CON',e.text[:200]) if e.type=='error' else None); g.on('response',lambda r:print(i,r.status,r.url[:170]) if r.status>=400 else None)
            r=await g.goto(u); print(i,'pagina',r.status,g.url[:140],dict(r.headers).get('content-type')); await g.wait_for_timeout(9000)
            print(i,(await g.inner_text('body'))[:300].replace('\n',' | ')); await g.screenshot(path=f'out/v{i}.png')
            try:
                await g.evaluate("i=>{if(i)document.querySelector('.ia-in').scrollIntoView({block:'center'})}",i); await g.wait_for_timeout(1500); await g.screenshot(path=f'out/v{i}b.png')
            except Exception as e: print(i,'IA',str(e)[:200])
        await w.close()
asyncio.run(m())
