import sys, asyncio
from playwright.async_api import async_playwright
url, out = sys.argv[1], sys.argv[2]
actions = sys.argv[3] if len(sys.argv) > 3 else ""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1320, "height": 900}, device_scale_factor=1.5)
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(url); await pg.wait_for_timeout(400)
        if actions: await pg.evaluate(actions); await pg.wait_for_timeout(300)
        await pg.screenshot(path=out, full_page=True)
        print("errors:", errs)
        await b.close()
asyncio.run(main())
