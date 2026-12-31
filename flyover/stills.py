"""stills.py OUTDIR SUBFRAMES t t t ...  -> PNG stills from the film page"""
import asyncio, base64, os, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cdp import Chrome, serve


async def main():
    out, n, ts = sys.argv[1], int(sys.argv[2]), [float(x) for x in sys.argv[3:]]
    os.makedirs(out, exist_ok=True); s = serve(8792)
    async with Chrome(9334) as c:
        await c.goto("http://127.0.0.1:8792/flyover/film/film.html", 1440, 1152)
        print(await c.js("window.ready"))
        for t in ts:
            t0 = time.time()
            d = await c.js(f"seek({t},{n});document.getElementById('out').toDataURL('image/png')")
            open(f"{out}/still_{t:05.2f}.png", "wb").write(base64.b64decode(d.split(",")[1]))
            print(t, "s", round(time.time() - t0, 2), "sec", flush=True)
    s.shutdown()

asyncio.run(main())
