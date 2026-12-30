import asyncio
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        w = await p.webkit.launch(); c = await w.new_context(locale='it-IT')
        for d in ('molazzana-lu', 'comano-ms', 'torriglia-ge'):
            h = await c.new_page(); h.on('response', lambda r: r.status >= 400 and print(r.status, r.url[:100])); h.on('pageerror', lambda e: print('ERR', str(e)[:200]))
            await h.goto('https://achplaces.com/viaggio/index.html?lang=it#dove=' + d)
            try:
                await h.wait_for_function('window.V&&V.G&&V.G.length', timeout=40000)
                await h.wait_for_timeout(1500); print(d, 'ok', await h.evaluate("V.G.map(g=>g.righe.map(r=>r.x.n).join(', ')).join(' / ')"), '|', await h.evaluate("[...document.querySelectorAll('.rim')].map(x=>x.parentNode.innerText).join(' ').replace(/\\n/g,' ').slice(0,300)"))
            except Exception as e:
                print(d, 'NON PARTE', h.url, (await h.inner_text('body'))[:200].replace('\n', ' '))
            await h.close()
        await w.close()
asyncio.run(m())
