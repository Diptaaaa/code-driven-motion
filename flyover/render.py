"""render.py OUT.mp4 FPS SUBFRAMES [CRF]  -> renders the whole film on the GPU and pipes it to ffmpeg"""
import asyncio, subprocess, sys, time
from pathlib import Path
import imageio_ffmpeg

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cdp import Chrome, serve, Quiet

OUT, FPS, SUB = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
CRF = sys.argv[4] if len(sys.argv) > 4 else "14"
W, H, LEN = 1440, 1152, 14.5
N = round(LEN * FPS)
enc = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", CRF, "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-color_range", "tv", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
got = [0]


class Sink(Quiet):
    def do_POST(self):
        n = int(self.headers["Content-Length"]); i = int(self.path.split("=")[1]); buf = self.rfile.read(n)
        ok = i == got[0] and n == W * H * 4
        if ok: enc.stdin.write(buf); got[0] += 1
        self.send_response(200 if ok else 500); self.send_header("Content-Length", "0"); self.end_headers()


async def main():
    s = serve(8794, Sink); t0 = time.time()
    async with Chrome(9336) as c:
        await c.goto("http://127.0.0.1:8794/flyover/film/film.html", W, H)
        print(await c.js("window.ready"), await c.js("[document.fonts.check('500 74px Geist'),document.fonts.check('italic 82px \"Instrument Serif\"')]"), flush=True)
        for a in range(0, N, 30):
            b = min(N, a + 30)
            await c.js(f"""(async()=>{{for(let i={a};i<{b};i++){{ seek(i/{FPS},{SUB},{FPS});
                const d=g2.getImageData(0,0,{W},{H}).data; const r=await fetch('/frame?i='+i,{{method:'POST',body:d}}); if(!r.ok) throw Error('frame '+i); }} return 1}})()""")
            if a % 120 == 0: print(b, "/", N, round(time.time() - t0), "s", flush=True)
    enc.stdin.close(); enc.wait(); s.shutdown()
    print("done", got[0], "frames", round(time.time() - t0), "s, ffmpeg exit", enc.returncode)

asyncio.run(main())
