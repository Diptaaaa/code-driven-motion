"""python tools/cuplikan.py  -> cuplikan bergerak untuk README dari video di keluaran/ (docs/*.webp)"""
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

AKAR = Path(__file__).resolve().parent.parent
FPS = 12
POTONG = {                                                                  # detik awal dan akhir tiap adegan yang ditampilkan
    "showreel": (720, [(1.0, 2.6), (5.4, 7.6), (9.2, 11.3), (17.0, 18.5), (20.5, 21.4), (22.7, 23.7), (25.5, 26.9), (33.9, 39.4)]),
    "flyover": (600, [(0, 12.4)]),
}


def buat(nama):
    lebar, bagian = POTONG[nama]
    pilih = "+".join(f"between(t,{a},{b})" for a, b in bagian)
    hasil = AKAR / "docs" / f"{nama}.webp"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-i", str(AKAR / "keluaran" / f"{nama}.mp4"), "-an",
                    "-vf", f"fps={FPS},select='{pilih}',setpts=N/{FPS}/TB,scale={lebar}:-2:flags=lanczos", "-r", str(FPS),
                    "-c:v", "libwebp_anim", "-quality", "58", "-compression_level", "5", "-loop", "0", str(hasil)], check=True)
    print(hasil.name, hasil.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    for n in sys.argv[1:] or POTONG: buat(n)
