"""shoot.py sheet OUT.jpg COLS SUBFRAMES t t t ...        contact sheet of single frames
shoot.py film OUT.mp4 FPS SUBFRAMES CRF FROM TO [PORT]   render a stretch of the film (seconds)"""
import asyncio, subprocess, sys, time
from pathlib import Path
import imageio_ffmpeg, numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cdp import Chrome, serve, Quiet

W, H, a = 1920, 1080, sys.argv[1:]
film = a[0] == "film"; port = int(a[7]) if film and len(a) > 7 else 8810 if film else 8800
frames, got, enc = {}, [0], None


class Sink(Quiet):
    def do_POST(self):
        i = int(self.path.split("=")[1]); buf = self.rfile.read(int(self.headers["Content-Length"])); ok = len(buf) == W * H * 4
        if film:
            ok = ok and i == got[0]
            if ok: enc.stdin.write(buf); got[0] += 1
        else: frames[i] = Image.fromarray(np.frombuffer(buf, np.uint8).reshape(H, W, 4)[::-1, :, :3].copy())
        self.send_response(200 if ok else 500); self.send_header("Content-Length", "0"); self.end_headers()


async def main():
    global enc
    s = serve(port, Sink)
    async with Chrome(port + 500) as c:
        await c.goto(f"http://127.0.0.1:{port}/showreel/reel.html", W, H); print(await c.js("window.ready"), flush=True)
        t0 = time.time()
        if film:
            fps, sub, crf, f0, f1 = int(a[2]), int(a[3]), a[4], float(a[5]), float(a[6]); n = round((f1 - f0) * fps)
            enc = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                "-vf", "vflip,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", "-c:v", "libx264", "-preset", "medium" if fps > 30 else "veryfast", "-crf", crf, "-maxrate", "40M", "-bufsize", "60M",
                "-profile:v", "high", "-g", "120", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", a[1]], stdin=subprocess.PIPE)
            for b in range(0, n, 20):
                await c.js(f"(async()=>{{for(let i={b};i<{min(n, b + 20)};i++){{seek({f0}+i/{fps},{sub},{fps});await grab('/f?i='+i)}}if(gl.isContextLost()||gl.getError())throw new Error('GPU context lost');return 1}})()")
                if b % 240 == 0: print(b, "/", n, round(time.time() - t0), "s", flush=True)
            enc.stdin.close(); enc.wait(); print("done", got[0], "of", n, "frames", round(time.time() - t0), "s, exit", enc.returncode)
        else:
            ts = [float(x) for x in a[4:]]; cols = int(a[2]); w = 1800 // cols; h = w * 9 // 16; o = Image.new("RGB", (w * cols, h * -(-len(ts) // cols)))
            for i, t in enumerate(ts):
                await c.js(f"(async()=>{{seek({t},{a[3]},60);await grab('/f?i={i}');return 1}})()"); m = frames[i].resize((w, h), Image.LANCZOS); ImageDraw.Draw(m).text((6, 4), f"{t:.2f}", fill="white", stroke_width=2, stroke_fill="black"); o.paste(m, (i % cols * w, i // cols * h))
            o.save(a[1], quality=88); print(len(ts), "frames", round(time.time() - t0, 1), "s")
    s.shutdown()

asyncio.run(main())
