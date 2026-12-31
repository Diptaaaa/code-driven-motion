"""python art/buat.py  ->  semua gambar film sebagai SVG di art/hasil. Tidak ada foto dan tidak ada gambar dari luar."""
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import gerai, hidangan, lambang                                             # noqa: E402

DAFTAR = {**hidangan.DAFTAR, **gerai.DAFTAR, **lambang.DAFTAR}


def tulis(ke=D / "hasil"):
    ke.mkdir(parents=True, exist_ok=True)
    for nama, gambar in DAFTAR.items():
        (ke / f"{nama}.svg").write_text(gambar(), encoding="utf-8", newline="\n")
    return len(DAFTAR)


if __name__ == "__main__":
    n = tulis()
    print(n, "gambar,", sum(f.stat().st_size for f in (D / "hasil").glob("*.svg")) // 1024, "KB di art/hasil")
