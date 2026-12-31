"""Capture the landing page flat (layers hidden) plus every [data-layer] alone on transparent, at 2x."""
import asyncio, io, json, os, sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cdp import Chrome, serve, ROOT

PAD, DSF = 28, 2
OUT = os.path.join(ROOT, "flyover", "film", "cap"); os.makedirs(OUT, exist_ok=True)


async def tall(c, H):
    im = Image.new("RGBA", (1440 * DSF, H * DSF))
    for y in range(0, H, 1200):
        h = min(1200, H - y)
        im.paste(Image.open(io.BytesIO(await c.shot(0, y, 1440, h))).convert("RGBA").resize((1440 * DSF, h * DSF)), (0, y * DSF))
    return im


async def main():
    s = serve(8791)
    async with Chrome() as c:
        await c.goto("http://127.0.0.1:8791/flyover/site/index.html", 1440, 1152, DSF)
        await c.js("document.fonts.ready.then(()=>Promise.all([...document.images].map(i=>i.decode())).then(()=>1))")
        H = await c.js("document.documentElement.scrollHeight")
        await c.js(f"window.scrollTo(0,{H})"); await c.js("window.scrollTo(0,0)")
        (await tall(c, H)).convert("RGB").save(OUT + "/full.png")
        L = await c.js("""[...document.querySelectorAll('[data-layer]')].map(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);
            return {id:e.dataset.layer,x:r.x,y:r.y+scrollY,w:r.width,h:r.height,r:parseFloat(s.borderTopLeftRadius)||0}})""")
        T = await c.js("""[...document.querySelectorAll('h1,h2,section,header,footer')].map(e=>{const r=e.getBoundingClientRect();
            return [e.tagName+'#'+(e.id||e.textContent.slice(0,24)),Math.round(r.y+scrollY),Math.round(r.height)]})""")
        await c.js("document.documentElement.classList.add('flat')")
        (await tall(c, H)).convert("RGB").save(OUT + "/page.png")
        await c.js("document.documentElement.classList.replace('flat','solo')")
        await c.cmd("Emulation.setDefaultBackgroundColorOverride", color=dict(r=0, g=0, b=0, a=0))
        for l in L:
            await c.js(f"document.querySelectorAll('.on').forEach(e=>e.classList.remove('on'));document.querySelector('[data-layer={l['id']}]').classList.add('on')")
            png = await c.shot(l["x"] - PAD, l["y"] - PAD, l["w"] + 2 * PAD, l["h"] + 2 * PAD)
            open(f"{OUT}/{l['id']}.png", "wb").write(png)
        json.dump(dict(W=1440, H=H, pad=PAD, layers=L), open(OUT + "/layers.json", "w"), indent=1)
        print("H", H, "layers", len(L)); [print(*t) for t in T]
    s.shutdown()

asyncio.run(main())
