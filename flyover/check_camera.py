"""Speed down the page and zoom, sampled at 60 fps from the film's own camera()."""
import asyncio, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cdp import Chrome, serve
async def main():
    s = serve(8793)
    async with Chrome(9335) as c:
        await c.goto("http://127.0.0.1:8793/flyover/film/film.html", 1440, 1152); await c.js("window.ready.then(()=>1)")
        a = await c.js("Array.from({length:871},(_,i)=>{const k=camera(i/60);return [i/60,k.ly,k.d,k.th*57.29578]})")
    s.shutdown()
    v = [(a[i][0], (a[i+1][1]-a[i][1])*60) for i in range(870)]
    f = [x for t, x in v if 1.6 <= t <= 7.3]; print("cruise px/s min/max", round(min(f)), round(max(f)))
    r = [x for t, x in v if t < 1.6]; print("ramp never slows:", all(r[i+1] >= r[i]-.01 for i in range(len(r)-1)))
    print("slowest 7.3-8.3:", round(min(x for t, x in v if 7.3 <= t < 8.3)), " any backward before 8.3:", any(x < -.01 for t, x in v if t < 8.3))
    print("zoom never goes in before 9.25:", all(a[i+1][2] >= a[i][2]-1e-6 for i in range(554)))
    for t in (8.0, 8.3, 8.5, 8.65, 8.95, 9.25, 9.47, 9.97, 14.5): k = a[round(t*60)]; print(t, "ly", round(k[1]), "d", round(k[2]), "tilt", round(k[3], 1))
asyncio.run(main())
