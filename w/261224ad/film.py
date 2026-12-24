import asyncio, sys, subprocess, json
from pathlib import Path
from playwright.async_api import async_playwright
H=Path(__file__).resolve().parent; FPS=30; END=17.8
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        async def page():
            g=await b.new_page(viewport={"width":1080,"height":1920}); await g.goto((H/"ad.html").as_uri()); await g.evaluate("document.fonts.ready"); await g.wait_for_timeout(400); return g
        if sys.argv[1]=="still":
            g=await page()
            for t in sys.argv[2:]:
                await g.evaluate(f"render({t})"); await g.screenshot(path=f"/tmp/ad_{t}.jpg",type="jpeg",quality=88)
        else:
            n=int(END*FPS); (H/"fr").mkdir(exist_ok=True)
            async def w(k):
                g=await page()
                for i in range(k,n,2):
                    await g.evaluate(f"render({i/FPS})"); await g.screenshot(path=str(H/f"fr/{i:04d}.jpg"),type="jpeg",quality=95)
            await asyncio.gather(w(0),w(1))
        await b.close()
asyncio.run(main())
