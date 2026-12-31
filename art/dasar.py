"""Alat gambar bersama: semua gambar di kedua film ditulis sebagai SVG oleh kode ini."""
import math, random

N, MERAH, ORANYE, KUNING, EMAS, KREM, MIE, HIJAU, LAUT = "#1B2A5C", "#C8203A", "#F47C26", "#F2A225", "#D9B04A", "#FFF8EA", "#FBE39A", "#7FA23A", "#1D3E9E"

def svg(w, h, isi, kotak=None):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{kotak or f"0 0 {w} {h}"}">{isi}</svg>'


def g(isi, x=0, y=0, r=0, s=1, **k):
    t = f"translate({x:.1f} {y:.1f})" + (f" rotate({r:.1f})" if r else "") + (f" scale({s if isinstance(s, str) else f'{s:.3f}'})" if s != 1 else "")
    return f'<g transform="{t}"{ats(k)}>{isi}</g>'


def ats(k):
    return "".join(f' {a.replace("_", "-")}="{v}"' for a, v in k.items() if v is not None)


def p(d, fill="none", s=8, st=N, **k):
    return f'<path d="{d}" fill="{fill}" stroke="{st if s else "none"}" stroke-width="{s}" stroke-linejoin="round" stroke-linecap="round"{ats(k)}/>'


def e(cx, cy, rx, ry=None, fill="none", s=8, st=N, **k):
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{(ry or rx):.1f}" fill="{fill}" stroke="{st if s else "none"}" stroke-width="{s}"{ats(k)}/>'


def kt(x, y, w, h, r=0, fill="none", s=8, st=N, **k):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{st if s else "none"}" stroke-width="{s}" stroke-linejoin="round"{ats(k)}/>'


def tulis(t, x, y, z, fill=N, f="Bahnschrift, sans-serif", b=700, a="middle", **k):
    return f'<text x="{x}" y="{y}" font-family="{f}" font-weight="{b}" font-size="{z}" text-anchor="{a}" fill="{fill}"{ats(k)}>{t}</text>'


def halus(t, tutup=False):
    """Catmull-Rom lewat semua titik."""
    n = len(t); at = (lambda i: t[i % n]) if tutup else (lambda i: t[max(0, min(n - 1, i))])
    d = f"M{t[0][0]:.1f} {t[0][1]:.1f}"
    for i in range(n if tutup else n - 1):
        q, b, c, w = at(i - 1), at(i), at(i + 1), at(i + 2)
        d += f"C{b[0]+(c[0]-q[0])/6:.1f} {b[1]+(c[1]-q[1])/6:.1f} {c[0]-(w[0]-b[0])/6:.1f} {c[1]-(w[1]-b[1])/6:.1f} {c[0]:.1f} {c[1]:.1f}"
    return d + ("Z" if tutup else "")


def helai(d, w=20, warna=MIE, t=5):
    return (p(d, s=w + 2 * t) + p(d, s=w, st=warna) + p(d, s=w * .2, st="#fff", opacity=".55", transform=f"translate({-w*.16:.1f} {-w*.2:.1f})"))


def gumpal(cx, cy, rx, ry, rnd, n=9, kasar=.12):
    """Bentuk membulat yang tidak rata, untuk potongan lauk."""
    a0 = rnd.random() * 6.28
    return halus([(cx + math.cos(a0 + i * 6.283 / n) * rx * (1 + rnd.uniform(-kasar, kasar)), cy + math.sin(a0 + i * 6.283 / n) * ry * (1 + rnd.uniform(-kasar, kasar))) for i in range(n)], True)


def radial(nama, isi, cx=.42, cy=.36, r=.7):
    return f'<radialGradient id="{nama}" cx="{cx}" cy="{cy}" r="{r}">' + "".join(f'<stop offset="{o}" stop-color="{w}"/>' for o, w in isi) + "</radialGradient>"


def linier(nama, isi, x2=0, y2=1):
    return f'<linearGradient id="{nama}" x1="0" y1="0" x2="{x2}" y2="{y2}">' + "".join(f'<stop offset="{o}" stop-color="{w}"/>' for o, w in isi) + "</linearGradient>"
