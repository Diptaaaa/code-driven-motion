"""Jalankan dari folder utama: python -m unittest discover tests

Tes gambar dan musik tidak butuh browser. Tes film memakai Chrome atau Edge yang sudah terpasang.
"""
import asyncio
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "art"), str(ROOT / "tools")]

import buat as seni  # noqa: E402  (art/buat.py)
from cdp import Chrome, serve  # noqa: E402

REEL, SCORE = (ROOT / "showreel/reel.js").read_text("utf-8"), (ROOT / "showreel/score.py").read_text("utf-8")
PAGE, FILM, MUSIC = (ROOT / "flyover/site/index.html").read_text("utf-8"), (ROOT / "flyover/film/film.js").read_text("utf-8"), (ROOT / "flyover/music.py").read_text("utf-8")


def dari_score(nama):
    """Nilai satu daftar di score.py tanpa menjalankan sintesis musiknya."""
    baris = re.search(rf"^{nama} = ([^#\n]+)", SCORE, re.M)[1]
    return list(eval(baris, {"np": np}))


class Gambar(unittest.TestCase):
    def test_hasil_sama_dengan_kode(self):
        for nama, gambar in seni.DAFTAR.items():
            with self.subTest(nama):
                self.assertEqual((ROOT / "art/hasil" / f"{nama}.svg").read_text("utf-8"), gambar(), "jalankan: python buat.py seni")

    def test_svg_sah_dan_mandiri(self):
        for f in (ROOT / "art/hasil").glob("*.svg"):
            with self.subTest(f.name):
                t = f.read_text("utf-8"); ET.fromstring(t)
                self.assertNotRegex(t.replace("http://www.w3.org/2000/svg", ""), r"<image|https?://|href=")

    def test_semua_gambar_yang_dipakai_ada(self):
        dipakai = set(re.findall(r"art/hasil/([\w-]+)\.svg", PAGE + FILM)) | set(re.findall(r'load\("([\w-]+)"', REEL))
        dipakai |= set(re.findall(r'"([\w-]+)"', re.search(r"BOWLS = \[(.*?)\]", REEL)[1])) | set(re.findall(r'\[+"([a-z-]+)", \["', REEL[REEL.index("const MENU"):REEL.index("const HD")]))
        self.assertGreater(len(dipakai), 20)
        self.assertEqual(dipakai - set(seni.DAFTAR), set())

    def test_film_tidak_memakai_foto(self):
        for d in ("art", "flyover/site", "showreel"):
            self.assertEqual([p.name for p in (ROOT / d).rglob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")], [])


class Musik(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); d = Path(cls.tmp.name)
        kerja = [subprocess.Popen([sys.executable, str(ROOT / f), str(d / o)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for f, o in (("flyover/music.py", "a.wav"), ("showreel/score.py", "b.wav"))]
        for k in kerja:
            pesan = k.communicate()[0].decode()
            if k.returncode: raise RuntimeError(pesan)
        (cls.sr, a), (_, b) = wavfile.read(d / "a.wav"), wavfile.read(d / "b.wav")
        cls.a, cls.b = a / 32768, b / 32768

    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()

    def db(self, x, t0, t1): return 20 * np.log10(np.sqrt((x[round(t0 * self.sr):round(t1 * self.sr)] ** 2).mean()) + 1e-9)

    def test_panjang_dan_format(self):
        self.assertEqual((self.sr, self.a.shape, self.b.shape), (48000, (round(14.5 * 48000), 2), (40 * 48000, 2)))

    def test_tidak_pecah(self):
        for x in (self.a, self.b): self.assertLess(np.abs(x).max(), 10 ** (-1.5 / 20))

    def test_hening_lalu_meledak_di_detik_34(self):
        self.assertLess(self.db(self.b, 33.75, 33.97), -50)
        self.assertGreater(self.db(self.b, 34, 34.4), -22)

    def test_ketukan_jatuh_saat_kartu_mendarat(self):
        self.assertGreater(self.db(self.a, 9.97, 10.07) - self.db(self.a, 9.87, 9.965), 3)


class Selaras(unittest.TestCase):
    """Gambar dan musik dihitung terpisah, jadi angkanya harus sama."""

    def test_jumlah_toko(self):
        nada = int(re.search(r"for i in range\((\d+)\): put\(piano.*shops pop up", SCORE)[1])
        kota = re.findall(r'"([A-Z]+)"', re.search(r"const CITY = \[(.*?)\]", REEL)[1])
        self.assertEqual(nada, 18); self.assertIn("18 outlet di 12 kota", PAGE)
        self.assertEqual([k.lower() for k in kota], [k.lower() for k in re.findall(r"<li>(\w+)</li>", PAGE)])

    def test_kartu_mendarat_di_ketukan_20(self):
        self.assertEqual(float(re.search(r"HIT = [\d., ]*?([\d.]+)$", MUSIC, re.M)[1]), 9.97)
        self.assertIn("(t - 9.47) / .5", FILM)


SIDIK = "(()=>{gl.bindFramebuffer(gl.FRAMEBUFFER,null);const p=new Uint8Array(cv.width*cv.height*4);gl.readPixels(0,0,cv.width,cv.height,gl.RGBA,gl.UNSIGNED_BYTE,p);let h=2166136261;for(let i=0;i<p.length;i+=4)h=Math.imul(h^(p[i]|p[i+1]<<8|p[i+2]<<16),16777619);return h})()"


class Showreel(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        asyncio.get_running_loop().slow_callback_duration = 60               # menyalakan browser memang butuh waktu
        self.s = serve(8797); self.c = Chrome(9397); await self.c.__aenter__()
        await self.c.goto("http://127.0.0.1:8797/showreel/reel.html", 1920, 1080); await self.c.js("ready.then(()=>1)")

    async def asyncTearDown(self): await self.c.__aexit__(); self.s.shutdown(); self.s.server_close()

    async def test_film(self):
        js = self.c.js
        with self.subTest("ketukan gambar sama dengan musik"):
            for nama in ("HOURS", "NEST"):
                np.testing.assert_allclose(await js(nama), dari_score(nama), atol=1e-9)
            self.assertEqual(await js("SHOPS.length"), 18)
        with self.subTest("frame hanya bergantung pada waktu"):
            a = [await js(f"seek({t},4);{SIDIK}") for t in (5.6, 21.2, 32.1)]
            b = [await js(f"seek({t},4);{SIDIK}") for t in (32.1, 21.2, 5.6)]
            self.assertEqual(a, b[::-1]); self.assertEqual(len(set(a)), 3)
        with self.subTest("semua teks masih di dalam layar"):
            await js("window.lewat=[];{const asli=letters;window.letters=function(s,x,y,z,k,al,fn){const w=width(s,z),kiri=al==='center'?x-w/2:al==='right'?x-w:x;if(kiri<30||kiri+w>W-30)lewat.push([s,Math.round(kiri),Math.round(kiri+w)]);return asli(s,x,y,z,k,al,fn)}}1")
            await js("for(let t=0;t<40;t+=.25)seek(t,1);1")
            self.assertEqual(await js("lewat"), [])
            self.assertLess(await js("110+Math.max(width('HANGATNYA',168),width('SAMPAI SINI',168))"), 1600 - 640)
            self.assertEqual(await js("gl.getError()||+gl.isContextLost()"), 0)


class Flyover(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        asyncio.get_running_loop().slow_callback_duration = 60               # menyalakan browser memang butuh waktu
        if not (ROOT / "flyover/film/cap/layers.json").exists():
            subprocess.run([sys.executable, str(ROOT / "flyover/capture.py")], check=True, stdout=subprocess.DEVNULL)
        self.s = serve(8798); self.c = Chrome(9398); await self.c.__aenter__()
        await self.c.goto("http://127.0.0.1:8798/flyover/film/film.html", 1440, 1152); await self.c.js("ready.then(()=>1)")

    async def asyncTearDown(self): await self.c.__aexit__(); self.s.shutdown(); self.s.server_close()

    async def test_film(self):
        js = self.c.js
        a = np.array(await js("Array.from({length:871},(_,i)=>{const k=camera(i/60);return [i/60,k.ly,k.d,k.th]})"))
        t, v = a[:-1, 0], np.diff(a[:, 1]) * 60
        with self.subTest("kamera"):
            self.assertTrue((np.diff(v[t < 1.6]) >= -.01).all(), "laju awal tidak boleh melambat")
            self.assertLess(np.ptp(v[(t >= 1.65) & (t <= 7.25)]), 2, "laju jelajah harus rata")
            self.assertTrue((v[t < 8.3] >= -.01).all(), "kamera tidak boleh mundur")
            self.assertTrue((np.diff(a[:555, 2]) >= -1e-6).all(), "hanya menjauh sebelum detik 9,25")
            self.assertAlmostEqual(await js("F/camera(9.97).d"), await js("CARD_S"), places=6)
        with self.subTest("frame hanya bergantung pada waktu"):
            x = [await js(f"seek({t},4);{SIDIK}") for t in (2.4, 6.4, 12)]
            y = [await js(f"seek({t},4);{SIDIK}") for t in (12, 6.4, 2.4)]
            self.assertEqual(x, y[::-1]); self.assertEqual(len(set(x)), 3)
        with self.subTest("tidak ada galat GPU"):
            await js("for(let t=0;t<14.5;t+=.25)seek(t,1);1"); self.assertEqual(await js("gl.getError()||+gl.isContextLost()"), 0)


if __name__ == "__main__":
    unittest.main()
