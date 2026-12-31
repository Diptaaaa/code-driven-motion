"""check_film.py VIDEO [VIDEO2 ...]  (consecutive parts)  -> flashing, frozen frames, and a strip sheet every half second.
Flash rule of thumb (WCAG 2.3.1): no more than 3 general or red flashes in any one second over a quarter of the picture."""
import re, subprocess, sys
import numpy as np, imageio_ffmpeg
from PIL import Image

ff, w, h = imageio_ffmpeg.get_ffmpeg_exe(), 160, 90
V = [np.frombuffer(subprocess.run([ff, "-v", "error", "-i", v, "-vf", f"scale={w}:{h}:flags=area:in_color_matrix=bt709,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, h, w, 3) for v in sys.argv[2:]]
A = np.concatenate(V); fps = float(re.search(r"([\d.]+) fps", subprocess.run([ff, "-i", sys.argv[2]], capture_output=True, text=True).stderr)[1]); print(len(A), "frames,", fps, "fps")
L = ((A / 255.) ** 2.2); Y = L @ [.2126, .7152, .0722]
d = np.abs(np.diff(A.astype(float), axis=0)).mean((1, 2, 3)); print("identical neighbours at", [round((i + 1) / fps, 2) for i in np.where(d < .02)[0]][:20])


def blocks(S, b=5):                         # a flash is an area changing together, so average small patches (1/32 of the width) first
    n, hh, ww = S.shape; return S.reshape(n, hh // b, b, ww // b, b).mean((2, 4))


def swings(S, thr, dark=None):                 # broadcast rule: opposing changes that happen together over >= 25% of the picture
    n, hh, ww = S.shape; ext, dirn = S[0].copy(), np.zeros((hh, ww)); U, D = np.zeros((n, hh, ww), bool), np.zeros((n, hh, ww), bool)
    for i in range(1, n):
        x = S[i]; up, dn = x - ext >= thr, ext - x >= thr
        if dark is not None: up &= ext < dark; dn &= x < dark
        U[i], D[i] = up & (dirn <= 0), dn & (dirn >= 0); dirn = np.where(up, 1, np.where(dn, -1, dirn))
        ext = np.where(up | dn, x, np.where(dirn > 0, np.maximum(ext, x), np.where(dirn < 0, np.minimum(ext, x), ext)))
    k = max(1, int(round(fps / 12))); ev = []; last = 0        # "together" = within 1/12 s
    for i in range(n):
        u, d = U[max(0, i - k + 1):i + 1].any(0).mean(), D[max(0, i - k + 1):i + 1].any(0).mean()
        s = 1 if u >= .25 and u >= d else -1 if d >= .25 else 0
        if s and s != last: ev.append(i / fps); last = s
    return ev


for nme, S, thr, dk in (("general", Y, .1, .8), ("red", np.where(L[..., 0] / np.maximum(L.sum(-1), 1e-6) >= .8, np.maximum(0, (L[..., 0] - L[..., 1] - L[..., 2])), 0), .0625 * 5, None)):
    e = swings(blocks(S), thr, dk); c = [(sum(x <= y < x + 1 for y in e) / 2, round(x, 2)) for x in e] or [(0, 0)]
    print(f"{nme}: at most {max(c)[0]} flashes in one second, from {max(c)[1]} s (limit 3);  seconds above 2:", [x for x in c if x[0] > 2])
n = int(len(A) / fps * 2); cols = 10; o = Image.new("RGB", (cols * w, -(-n // cols) * h))
for i in range(n): o.paste(Image.fromarray(A[int((i + .5) / 2 * fps) if i < n - 1 else -1]), (i % cols * w, i // cols * h))
o.save(sys.argv[1], quality=88)
