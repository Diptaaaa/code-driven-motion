"""Tiny Chrome DevTools client (uses the Chrome or Edge already installed; no Playwright needed)."""
import asyncio, base64, functools, http.server, json, os, shutil, subprocess, sys, tempfile, threading, urllib.request
import websockets

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLACES = [r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
          r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
          "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


def browser():
    found = [os.environ.get("CHROME")] + [p for p in PLACES if os.path.exists(p)] + [shutil.which(n) for n in ("google-chrome", "chromium", "microsoft-edge")]
    return next((p for p in found if p), None) or sys.exit("Chrome or Edge not found. Put its path in the CHROME environment variable.")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header("Cache-Control", "no-store"); super().end_headers()


def serve(port, handler=Quiet):
    h = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(handler, directory=ROOT))
    threading.Thread(target=h.serve_forever, daemon=True).start()
    return h


class Chrome:
    def __init__(self, port=9333): self.port, self.n = port, 0

    async def __aenter__(self):
        self.tmp = tempfile.mkdtemp(prefix="motion_")
        self.p = subprocess.Popen([browser(), "--headless=new", f"--remote-debugging-port={self.port}", f"--user-data-dir={self.tmp}",
            *(["--use-angle=d3d11"] if os.name == "nt" else []), "--enable-gpu", "--ignore-gpu-blocklist", "--no-first-run", "--hide-scrollbars",
            "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--force-color-profile=srgb", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(80):
            try:
                t = [x for x in json.load(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json")) if x["type"] == "page"]
                if t: break
            except OSError: pass
            await asyncio.sleep(.25)
        self.ws = await websockets.connect(t[0]["webSocketDebuggerUrl"], max_size=None, ping_interval=None)
        self.events = []
        await self.cmd("Page.enable"); await self.cmd("Runtime.enable")
        return self

    async def __aexit__(self, *a):
        try: await self.cmd("Browser.close")
        except Exception: pass
        try: self.p.wait(8)
        except Exception: self.p.kill()
        shutil.rmtree(self.tmp, ignore_errors=True)

    async def cmd(self, m, **k):
        self.n += 1; i = self.n
        await self.ws.send(json.dumps(dict(id=i, method=m, params=k)))
        while True:
            r = json.loads(await self.ws.recv())
            if r.get("id") == i:
                if "error" in r: raise RuntimeError(f"{m}: {r['error']}")
                return r["result"]
            if r.get("method") == "Runtime.consoleAPICalled":
                print("[console]", *[a.get("value", a.get("description")) for a in r["params"]["args"]], flush=True)
            elif r.get("method") == "Runtime.exceptionThrown":
                print("[error]", json.dumps(r["params"]["exceptionDetails"])[:900], flush=True)

    async def js(self, code):
        r = await self.cmd("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r: raise RuntimeError(json.dumps(r["exceptionDetails"])[:1500])
        return r["result"].get("value")

    async def goto(self, url, w, h, dsf=1):
        await self.cmd("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=dsf, mobile=False)
        await self.cmd("Page.navigate", url=url)
        for _ in range(200):
            await asyncio.sleep(.1)
            if await self.js(f"location.href!=='about:blank' && document.readyState==='complete'"): break

    async def shot(self, x, y, w, h, scale=1):
        r = await self.cmd("Page.captureScreenshot", format="png", captureBeyondViewport=True,
                           clip=dict(x=x, y=y, width=w, height=h, scale=scale))
        return base64.b64decode(r["data"])
