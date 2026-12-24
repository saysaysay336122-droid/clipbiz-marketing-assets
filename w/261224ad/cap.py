import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); out={}
        c = await b.new_context(viewport={"width":390,"height":900}, is_mobile=True, has_touch=True, device_scale_factor=3, locale="ko-KR", timezone_id="Asia/Seoul",
            user_agent="Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36")
        pg = await c.new_page()
        await pg.goto("https://hongchaksa.kr/2027?notrack=1", wait_until="load"); await pg.wait_for_timeout(9000)
        bt = await pg.evaluate("""()=>[...document.querySelectorAll('button')].filter(e=>e.offsetParent&&/띠\\n/.test(e.innerText)).map(e=>{const r=e.getBoundingClientRect();return [e.innerText.split('\\n')[0],r.x,r.y+scrollY,r.width,r.height,e.outerHTML.slice(0,240)]})""")
        print(bt[0], bt[3]); out["tiles"]=[x[:5] for x in bt]
        # 광고에는 생년을 쓰지 않으므로 띠 칸의 생년 줄만 가린다
        await pg.evaluate("""()=>{for(const e of document.querySelectorAll('button')){if(e.offsetParent&&/띠\\n/.test(e.innerText)){const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(/\\d/.test(n.data))n.parentElement.closest('small')&&(n.parentElement.closest('small').style.display='none')}}}const st=document.createElement('style');st.textContent='button.ez-b{height:88px!important;min-height:88px!important;display:flex!important;align-items:center!important;justify-content:center!important}';document.head.append(st)}""")
        await pg.screenshot(path="s_land.png", full_page=True)
        for z in ("양","토끼"):
            await pg.goto("https://hongchaksa.kr/2027?notrack=1", wait_until="load"); await pg.wait_for_timeout(1500)
            bs = pg.locator("button:visible"); n=await bs.count()
            for i in range(n):
                if (await bs.nth(i).inner_text()).strip().startswith(z+"띠"): await bs.nth(i).click(); break
            await pg.wait_for_timeout(8000)
            out[z]=await pg.evaluate("""()=>{const o=[];for(const e of document.querySelectorAll('h1,h2,p,b,strong,div,span,small')){if(!e.offsetParent)continue;const t=(e.innerText||'').trim();if(t&&t.length<60&&!t.includes('\\n')){const r=e.getBoundingClientRect();o.push([e.tagName,t,Math.round(r.x),Math.round(r.y+scrollY),Math.round(r.width),Math.round(r.height)])}}return o.slice(0,24)}""")
            await pg.screenshot(path=f"s_{'yang' if z=='양' else 'tokki'}.png")
        json.dump(out,open("cap.json","w"),ensure_ascii=False,indent=0)
        print(await pg.evaluate("getComputedStyle(document.body).backgroundColor+getComputedStyle(document.body).fontFamily+getComputedStyle(document.querySelector('h1')).fontFamily")); await b.close()
        for r in out["양"]: print(r)
asyncio.run(main())
