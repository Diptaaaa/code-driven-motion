"""Satu pintu untuk semua langkah.

python buat.py seni                 gambar ulang semua SVG ke art/hasil
python buat.py lihat [showreel]     putar film langsung di browser, tanpa render
python buat.py flyover [--cepat]    render film 1 beserta musiknya ke keluaran/
python buat.py showreel [--cepat]   render film 2 beserta musiknya ke keluaran/
python buat.py ringkas              versi kecil 720p dari keluaran/ ke video/

--cepat: 30 fps dengan 4 subframe, untuk melihat hasil lebih dulu. Bawaannya 60 fps dengan 16 atau 8 subframe.
"""
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

AKAR = Path(__file__).resolve().parent
KELUAR, VIDEO, KERJA = AKAR / "keluaran", AKAR / "video", AKAR / "keluaran" / "kerja"
BAGIAN = 2                                                                  # showreel dirender dua potong sekaligus


def ffmpeg(*a):
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", *map(str, a)], check=True)


def py(*a):
    return [sys.executable, *map(str, a)]


def jalan(*a):
    subprocess.run(py(*a), check=True, cwd=AKAR)


def seni():
    jalan("art/buat.py")


def gabung(gambar, suara, hasil):
    ffmpeg("-i", gambar, "-i", suara, "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", hasil)


def flyover(cepat):
    KERJA.mkdir(parents=True, exist_ok=True)
    jalan("flyover/capture.py")
    jalan("flyover/render.py", KERJA / "flyover.mp4", 30 if cepat else 60, 4 if cepat else 16)
    jalan("flyover/music.py", KERJA / "flyover.wav")
    gabung(KERJA / "flyover.mp4", KERJA / "flyover.wav", KELUAR / "flyover.mp4")


def showreel(cepat):
    KERJA.mkdir(parents=True, exist_ok=True)
    fps, sub, potong = (30, 4, 40 / BAGIAN) if cepat else (60, 8, 40 / BAGIAN)
    anak = [subprocess.Popen(py("showreel/shoot.py", "film", KERJA / f"reel{i}.mp4", fps, sub, 17, i * potong, (i + 1) * potong, 8810 + i), cwd=AKAR) for i in range(BAGIAN)]
    musik = subprocess.Popen(py("showreel/score.py", KERJA / "showreel.wav"), cwd=AKAR)
    if any([a.wait() for a in (*anak, musik)]):
        sys.exit("Render gagal. Lihat pesan di atas.")
    (KERJA / "daftar.txt").write_text("".join(f"file 'reel{i}.mp4'\n" for i in range(BAGIAN)))
    ffmpeg("-f", "concat", "-i", KERJA / "daftar.txt", "-c", "copy", KERJA / "showreel.mp4")
    gabung(KERJA / "showreel.mp4", KERJA / "showreel.wav", KELUAR / "showreel.mp4")


def ringkas():
    VIDEO.mkdir(exist_ok=True)
    for nama, lebar in (("flyover", 900), ("showreel", 1280)):
        if not (KELUAR / f"{nama}.mp4").exists(): print(nama, "belum dirender, dilewati"); continue
        ffmpeg("-i", KELUAR / f"{nama}.mp4", "-vf", f"fps=30,scale={lebar}:-2:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", 27, "-maxrate", "2000k", "-bufsize", "4000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", VIDEO / f"{nama}.mp4")
        print(f"video/{nama}.mp4", (VIDEO / f"{nama}.mp4").stat().st_size // 1024, "KB")


def lihat(film):
    sys.path.insert(0, str(AKAR / "tools"))
    from cdp import serve
    if film == "flyover" and not (AKAR / "flyover/film/cap/layers.json").exists():
        jalan("flyover/capture.py")                                         # film 1 butuh potongan halaman
    s = serve(8790)
    alamat = f"http://127.0.0.1:8790/{'flyover/film/film' if film == 'flyover' else 'showreel/reel'}.html#play"
    print(alamat, "(Ctrl+C untuk berhenti)")
    webbrowser.open(alamat)
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt:
        s.shutdown()


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    cepat, perintah = "--cepat" in sys.argv, a[0] if a else ""
    if perintah in ("flyover", "showreel"): globals()[perintah](cepat); print("selesai:", KELUAR / f"{perintah}.mp4")
    elif perintah in ("seni", "ringkas"): globals()[perintah]()
    elif perintah == "lihat": lihat(a[1] if len(a) > 1 else "flyover")
    else: print(__doc__)
