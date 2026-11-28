import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True, device_scale_factor=2, service_workers='block', locale='es-ES')
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await pg.goto('http://127.0.0.1:8138/index.html?intro=0&lang=es', wait_until='load')
        await pg.wait_for_function("typeof TILEMODE!=='undefined' && TILEMODE && map.getSource('a0')", timeout=60000)
        await pg.wait_for_timeout(2000)
        await cdp.send('Network.enable'); await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'downloadThroughput': 9e6/8, 'uploadThroughput': 9e6/8, 'latency': 60})
        await cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        await pg.evaluate("void (()=>{window.__ing=[]; const o=ingestTiles; ingestTiles=function(l){const t=performance.now(); o(l); window.__ing.push([l.length, Math.round(performance.now()-t), DATA.length]);}})()")
        for z,lo,la in [(12.0,13.40,52.52),(13.0,13.40,52.52),(13.0,13.30,52.50)]:
            await pg.evaluate("window.__ing=[]; window.__t=performance.now()"); 
            await pg.evaluate(f"void map.jumpTo({{center:[{lo},{la}], zoom:{z}, pitch:30}})")
            await pg.wait_for_timeout(15000)
            print(z, lo, la, await pg.evaluate("({ing:window.__ing, data:DATA.length, mem:Math.round(performance.memory.usedJSHeapSize/1e6)})"))
        await b.close()
asyncio.run(main())
