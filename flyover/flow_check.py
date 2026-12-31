"""flow_check.py VIDEO  -> optical flow (affine Lucas-Kanade, coarse to fine) between consecutive frames.
v = vertical motion at frame centre (px of 1152, per frame), z = horizontal scale change per frame (<0 = zooming out)."""
import subprocess, sys
import numpy as np, imageio_ffmpeg
from scipy import ndimage as ndi

w, h, S = 360, 288, 4
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", sys.argv[1], "-t", "9.98", "-vf", f"scale={w}:{h}:flags=area,format=gray",
                      "-f", "rawvideo", "-"], capture_output=True).stdout
A = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
pyr = [A, ndi.zoom(ndi.gaussian_filter(A, (0, 1, 1)), (1, .5, .5), order=1), ndi.zoom(ndi.gaussian_filter(A, (0, 2.2, 2.2)), (1, .25, .25), order=1)]


def pair(i, p0):
    p = p0.copy()                                # u = p0 + p1 x + p2 y ; v = p3 + p4 x + p5 y  in full-small px, x,y centred
    for lv in (2, 1, 0):
        a, b = pyr[lv][i], pyr[lv][i + 1]; f = 2 ** lv; H, W = a.shape
        a, b = ndi.gaussian_filter(a, 1), ndi.gaussian_filter(b, 1)
        gy, gx = np.gradient(a)
        y0, y1, x0, x1 = int(H * .3), int(H * .72), int(W * .06), int(W * .94)
        yy, xx = np.mgrid[y0:y1, x0:x1]; X, Y = (xx - W / 2) * f, (yy - H / 2) * f
        for _ in range(7):
            u, v = p[0] + p[1] * X + p[2] * Y, p[3] + p[4] * X + p[5] * Y
            r = ndi.map_coordinates(b, [yy + v / f, xx + u / f], order=1, mode="nearest") - a[y0:y1, x0:x1]
            Gx, Gy = gx[y0:y1, x0:x1] / f, gy[y0:y1, x0:x1] / f
            wt = 1 / (1 + (r / 9) ** 2)
            J = np.stack([Gx, Gx * X, Gx * Y, Gy, Gy * X, Gy * Y], -1).reshape(-1, 6); wr = wt.ravel()
            M = J.T @ (J * wr[:, None]); M[np.diag_indices(6)] *= 1.0005
            dp = np.linalg.solve(M, -(J * wr[:, None]).T @ r.ravel()); p += dp
            if np.abs(dp[[0, 3]]).max() < .002: break
    return p, np.abs(r).mean()


fps = 30; p = np.zeros(6); R = []
for i in range(len(A) - 1):
    p, e = pair(i, p); R.append((i / fps, p[3] * S, p[1], e))
R = np.array(R)
for a in np.arange(0, 9.9, .3):
    m = R[(R[:, 0] >= a - 1e-6) & (R[:, 0] < a + .3 - 1e-6)]
    print(f"{a:4.1f}s  v {np.median(m[:,1]):7.2f}  [{m[:,1].min():6.1f} {m[:,1].max():6.1f}]  zoom {np.median(m[:,2])*100:6.2f}%  [{m[:,2].min()*100:5.2f} {m[:,2].max()*100:5.2f}]  err {m[:,3].mean():.1f}")
