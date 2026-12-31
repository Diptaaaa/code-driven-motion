"""Gambar gerai: tampak depan, ruang makan, lesehan, dan konter untuk tiga brand contoh."""
import zlib

from dasar import *
import hidangan as h

KAYU, KAYU2, KAYU3 = "#B9793F", "#8E5528", "#D9A060"
TEMA = {
    "bakmi": dict(dinding="#FBEFD6", dinding2="#F0DDB6", lis="#7F1225", kain=MERAH, tulis=KREM, papan=MERAH, nama="BAKMI CONTOH", lampu="#FFE3A3", lampion=MERAH, lantai="#D9A060", lantai2="#C68A48", kursi=MERAH, meja="#A8652F", langit=("#BFE3EE", "#FDF3DC"), malam=False),
    "kedai": dict(dinding="#FFB45C", dinding2="#F79A3A", lis="#B34700", kain=ORANYE, tulis="#FFFDF6", papan="#2B2522", nama="KEDAI CONTOH", lampu="#FFF0B0", lampion=KUNING, lantai="#E9C9A0", lantai2="#D9B284", kursi=ORANYE, meja="#FFF8EA", langit=("#13203F", "#3B4E86"), malam=True),
    "bara": dict(dinding="#33251E", dinding2="#251A15", lis="#D9B04A", kain="#15120E", tulis=EMAS, papan="#15120E", nama="BARA CONTOH", lampu="#FFD27A", lampion="#E0B64A", lantai="#5B3C27", lantai2="#4A2F1E", kursi="#7A4B2B", meja="#8E5528", langit=("#1B1420", "#4A2A2A"), malam=True),
}


def sidik(*a):
    """Nomor id yang selalu sama setiap kali dijalankan (hash() bawaan Python berubah-ubah)."""
    return zlib.crc32(repr(a).encode()) % 10**8


def cahaya(x, y, r, w="#FFE3A3", o=.5):
    n = f"c{sidik(round(x), round(y), round(r), w)}"
    return f'<defs>{radial(n, [(0, w), (1, w + "00")], .5, .5, .5)}</defs>' + e(x, y, r, r, f"url(#{n})", 0, opacity=o)


def lampion(x, y, s=1, w=MERAH, tulis_=KREM, tali=60):
    return g(p(f"M0 {-tali-58}V-58", s=6) + e(0, 0, 52, 60, w, 7) + p("M-40-38Q0-26 40-38M-51-10Q0 4 51-10M-49 20Q0 34 49 20M-34 44Q0 54 34 44", s=3.5, opacity=".4") + kt(-24, -68, 48, 14, 5, N, 0) + kt(-24, 54, 48, 14, 5, N, 0) + p("M-10 70V94M0 70V100M10 70V94", s=5, st=EMAS)
             + p("M-34-22C-40-6-38 12-32 26", s=7, st="#fff", opacity=".5"), x, y, 0, s)


def kap(x, y, s=1, w=N, tali=260, terang="#FFE3A3"):
    return cahaya(x, y + 60 * s, 230 * s, terang, .55) + g(p(f"M0 {-tali}V-40", s=6) + p("M-74 34C-70-16-40-44 0-44S70-16 74 34Z", w, 7) + e(0, 34, 74, 13, terang, 6), x, y, 0, s)


def noren(x, y, w, t, n, kain, tulis_, lambang="ombak"):
    o = [p(f"M{x-26} {y}H{x+w+26}", s=18) + p(f"M{x-26} {y}H{x+w+26}", s=8, st=KAYU3)]; b = w / n
    for i in range(n):
        a = x + i * b
        o.append(p(f"M{a+2:.0f} {y+4}H{a+b-2:.0f}L{a+b-5:.0f} {y+t}Q{a+b/2:.0f} {y+t+12} {a+5:.0f} {y+t}Z", kain, 6))
        q = min(b * .3, t * .26); cx, cy = a + b / 2, y + t * .54
        o.append(e(cx, cy, q, q, "none", 5, tulis_) + (p(f"M{cx-q*.55:.0f} {cy-q*.1:.0f}H{cx+q*.55:.0f}C{cx+q*.5:.0f} {cy+q*.4:.0f} {cx+q*.2:.0f} {cy+q*.6:.0f} {cx:.0f} {cy+q*.6:.0f}S{cx-q*.5:.0f} {cy+q*.4:.0f} {cx-q*.55:.0f} {cy-q*.1:.0f}M{cx-q*.2:.0f} {cy-q*.3:.0f}V{cy-q*.6:.0f}M{cx+q*.2:.0f} {cy-q*.3:.0f}V{cy-q*.6:.0f}", tulis_, 4, tulis_)))
    return "".join(o)


def mangkuk_kecil(x, y, s=1, w=MERAH, isi=MIE):
    return g(p("M-46 0C-42-30-20-34-10-20C-4-36 14-34 18-20C28-30 44-20 46 0Z", isi, 5) + p("M-54 0H54C52 28 34 42 20 46V54H-20V46C-34 42-52 28-54 0Z", w, 6) + p("M-46 12H46", s=5, st=KREM), x, y, 0, s)


def kepul(x, y, s=1, w="#fff"):
    return g("".join(p(f"M{a} 0C{a-16}-20 {a+16}-36 {a}-58S{a-10}-88 {a+4}-104", s=8, st=w, opacity=".75") for a in (-26, 0, 26)), x, y, 0, s)


def bangku(x, y, s=1, w=MERAH):
    return g(p("M-34 0L-44 92M34 0L44 92M-38 52H38", s=16) + p("M-34 0L-44 92M34 0L44 92M-38 52H38", s=6, st=KAYU3) + kt(-50, -20, 100, 24, 11, w, 6), x, y, 0, s)


def meja(x, y, s, t, isi=2, lebar=300):
    a = lebar / 2
    return g(kt(-a + 26, 0, 20, 140, 3, KAYU2, 6) + kt(a - 46, 0, 20, 140, 3, KAYU2, 6) + kt(-a, -18, lebar, 28, 9, t["meja"], 7) + p(f"M{-a+16}-8H{a-16}", s=4, st="#fff", opacity=".45")
             + "".join(mangkuk_kecil(-a * .5 + i * a / max(1, isi - 1) if isi > 1 else 0, -72, .95, t["kursi"] if t["kursi"] != "#7A4B2B" else "#EBDFC4", MIE if t["papan"] != "#15120E" else "#8A4425") for i in range(isi)) + kt(-9, -66, 20, 48, 6, "#E0302F", 5) + p("M-6-68L0-82L6-68", "#fff", 5), x, y, 0, s)


def lantai(W, H, y, t, n=9):
    o = [kt(-20, y, W + 40, H - y + 20, 0, t["lantai"], 0), p(f"M0 {y}H{W}", s=8)]
    for i in range(1, 6): q = y + (H - y) * (i / 6) ** 1.5; o.append(p(f"M0 {q:.0f}H{W}", s=3.5, st=t["lantai2"]))
    for i in range(-3, n + 4): a = W / n * i; o.append(p(f"M{a:.0f} {y}L{W/2+(a-W/2)*1.8:.0f} {H}", s=3.5, st=t["lantai2"]))
    return "".join(o)


def tanaman(x, y, s=1, pot=MERAH):
    d = "".join(g(p("M0 0C-22-30-18-80 0-112C18-80 22-30 0 0Z", w, 6) + p("M0-8V-86", s=4, st="#CFE59A"), 0, -40, r) for r, w in [(-58, "#4F8636"), (58, "#4F8636"), (-30, "#6E9E2E"), (30, "#6E9E2E"), (0, "#7FB03A")])
    return g(d + p("M-44-46H44L34 30H-34Z", pot, 7) + kt(-52, -58, 104, 20, 6, pot, 7), x, y - 30, 0, s)


def awan(x, y, s=1, w="#fff"):
    return g(p("M-90 20C-120 20-124-20-90-22C-88-58-34-68-18-40C2-66 54-56 56-22C92-26 98 20 66 20Z", w, 0, opacity=".9"), x, y, 0, s)


def bintang(W, H, seed=1, n=46):
    r = random.Random(seed)
    return "".join(e(r.uniform(0, W), r.uniform(0, H), z := r.uniform(1.6, 4.2), z, "#FFF3C4", 0, opacity=f"{r.uniform(.4, 1):.2f}") for _ in range(n))


def depan(nama, W, H):
    t = TEMA[nama]; d = f'<defs>{linier("lg", [(0, t["langit"][0]), (1, t["langit"][1])])}</defs>'; tn = H * .82
    o = [d, kt(0, 0, W, H, 0, "url(#lg)", 0)]
    if t["malam"]: o.append(bintang(W, H * .4, 4) + e(W * .87, H * .13, 46, 46, "#FFF0B0", 0) + e(W * .87 + 20, H * .13 - 12, 40, 40, t["langit"][0], 0))
    else: o.append(e(W * .88, H * .15, 54, 54, "#FFD66B", 0) + awan(W * .12, H * .16, 1.3) + awan(W * .7, H * .1, 1))
    for i, (a, b) in enumerate([(0, .42), (.13, .33), (.8, .38), (.9, .46)]):                                  # gedung di belakang
        o.append(kt(W * a - 30, H * b, W * .17, H, 0, "#24345F" if t["malam"] and nama == "kedai" else "#2E2028" if t["malam"] else "#CFE0D8", 0) + "".join(kt(W * a + 6 + k % 3 * 50, H * b + 40 + k // 3 * 64, 24, 32, 2, "#FFD98A" if t["malam"] and (k * 7 + i) % 3 else "#ffffff55", 0) for k in range(12)))
    L, Rg = W * .1, W * .9; w = Rg - L; atap = H * .27
    o.append(kt(0, tn, W, H - tn, 0, "#CDBFA6" if not t["malam"] else "#3A3F57", 0) + p(f"M0 {tn}H{W}", s=8) + "".join(p(f"M{x} {tn+4}L{x+(x-W/2)*.5:.0f} {H}", s=4, st="#00000022") for x in range(0, int(W) + 1, 110)))
    o.append(kt(L, atap, w, tn - atap, 0, t["dinding"], 9) + kt(L, tn - 74, w, 74, 0, t["dinding2"], 7) + "".join(p(f"M{L+w*k/16:.0f} {tn-70}V{tn-4}", s=3, st="#00000033") for k in range(1, 16)))
    # atap genting
    g_ = atap - H * .1
    o.append(p(f"M{L-70} {atap+16}L{L+20} {g_}H{Rg-20}L{Rg+70} {atap+16}Z", t["lis"] if nama != "bara" else "#1D1512", 9) + "".join(p(f"M{L+20+(w-40)*k/26:.0f} {g_+6}L{L-70+(w+140)*k/26:.0f} {atap+10}", s=4, st="#00000044" if nama != "bara" else "#D9B04A55") for k in range(1, 26)) + p(f"M{L-78} {atap+18}H{Rg+78}", s=20) + p(f"M{L-78} {atap+18}H{Rg+78}", s=8, st=EMAS))
    # papan nama
    pw, ph = min(w * .62, 720), H * .13; px, py = W / 2 - pw / 2, g_ - ph * .62
    if t["malam"]: o.append(cahaya(W / 2, py + ph / 2, pw * .62, "#FFB347" if nama == "kedai" else "#D9B04A", .55))
    o.append(kt(px, py, pw, ph, 16, t["papan"], 9) + kt(px + 11, py + 11, pw - 22, ph - 22, 9, "none", 4, t["tulis"]) + tulis(t["nama"], W / 2, py + ph * .69, ph * (.56 if W > H else .38), t["tulis"] if nama != "kedai" else ORANYE, letter_spacing="4"))
    # jendela dan pintu
    dw = w * (.26 if W > H else .4); dx, dy = W / 2 - dw / 2, atap + 58; jl = (w - dw) / 2 - 56; jy, jt = atap + 96, tn - 74 - atap - 118
    kaca = "#FFE9B0" if t["malam"] else "#DFF1EE"
    for jx in (L + 28, Rg - 28 - jl):
        o.append((cahaya(jx + jl / 2, jy + jt / 2, jl * .9, "#FFD27A", .5) if t["malam"] else "") + kt(jx, jy, jl, jt, 8, kaca, 9) + kt(jx + 10, jy + jt * .62, jl - 20, 14, 4, KAYU, 5))
        for k in range(2 if W > H else 1): o.append(mangkuk_kecil(jx + jl * ((k + .5) / (2 if W > H else 1)), jy + jt * .62 - 46, .8, t["kursi"]))
        for k in range(2 if W > H else 1): xx = jx + jl * ((k + .5) / (2 if W > H else 1)); o.append(p(f"M{xx:.0f} {jy+6}V{jy+26}", s=5) + p(f"M{xx-30:.0f} {jy+50}C{xx-26:.0f} {jy+28} {xx+26:.0f} {jy+28} {xx+30:.0f} {jy+50}Z", t["lampion"], 5))
        o.append(p(f"M{jx+jl/2:.0f} {jy}V{jy+jt}", s=8) + p(f"M{jx+18} {jy+jt*.5}L{jx+jl*.3:.0f} {jy+20}", s=9, st="#fff", opacity=".7"))
    o.append((cahaya(W / 2, tn - 90, dw, "#FFD27A", .6) if t["malam"] else "") + kt(dx, dy, dw, tn - dy, 0, "#FFE9B0" if t["malam"] else "#7A4B2B", 9) + kt(dx + 14, dy + 60, dw / 2 - 18, tn - dy - 64, 4, "#FFF6DA" if t["malam"] else "#FBEFD6", 6) + kt(dx + dw / 2 + 4, dy + 60, dw / 2 - 18, tn - dy - 64, 4, "#FFF6DA" if t["malam"] else "#FBEFD6", 6))
    for s_ in (0, 1): bx = dx + 14 + s_ * (dw / 2 - 10); o.append("".join(p(f"M{bx:.0f} {dy+60+(tn-dy-64)*k/4:.0f}H{bx+dw/2-18:.0f}", s=4) for k in (1, 2, 3)) + p(f"M{bx+(dw/2-18)/2:.0f} {dy+62}V{tn-4}", s=4))
    o.append(noren(dx - 8, dy + 14, dw + 16, (tn - dy) * .4, 4 if W > H else 3, t["kain"], t["tulis"]))
    n = 4 if W > H else 2
    for i in range(n):
        x = L + 60 + i * 150 if i < n / 2 else Rg - 60 - (n - 1 - i) * 150
        if t["malam"]: o.append(cahaya(x, atap + 104, 110, "#FFB347", .6))
        o.append(lampion(x, atap + 104, .74, t["lampion"], tali=22))
    # papan menu berdiri dan tanaman
    if W > H: o.append(g(p("M-46 0L-62 156M46 0L62 156", s=14) + kt(-62, -34, 124, 150, 8, "#2E4A3E", 7) + tulis("MENU", 0, 8, 32, KREM) + p("M-38 36H38M-38 58H20M-38 80H32", s=6, st="#E9F3C4"), W / 2 - dw / 2 - 96, tn - 66, 0, .8))
    o.append(tanaman(L + 46, tn + 38, .9, t["kursi"]) + tanaman(Rg - 46, tn + 38, .9, t["kursi"]))
    return svg(W, H, "".join(o))


def pigura(x, y, w, t, isi, warna="#FFFDF6"):
    return kt(x, y, w, t, 6, KAYU2, 7) + kt(x + 13, y + 13, w - 26, t - 26, 2, warna, 4) + isi


def ruang(nama, W, H):
    t = TEMA[nama]; ln = H * .56; o = [kt(0, 0, W, H, 0, t["dinding"], 0)]
    o.append(kt(0, ln - H * .17, W, H * .17, 0, t["dinding2"], 0) + p(f"M0 {ln-H*.17}H{W}", s=7) + "".join(p(f"M{x} {ln-H*.17}V{ln}", s=3, st="#00000030") for x in range(0, W, 62)))
    if nama == "bakmi":
        jx, jw = W * .06, W * .24; o.append(kt(jx, H * .1, jw, H * .27, 10, "#CDE9EC", 9) + awan(jx + jw * .6, H * .2, .8) + p(f"M{jx+jw/2:.0f} {H*.1}V{H*.37}M{jx} {H*.235}H{jx+jw}", s=8))
        o.append(pigura(W * .39, H * .09, W * .22, H * .26, h_mini(W * .5, H * .22, .17, "bakmi-spesial")))
        o.append(kt(W * .69, H * .2, W * .26, 16, 4, KAYU, 6) + "".join(mangkuk_kecil(W * .69 + 50 + k * 86, H * .2 - 54, .86, [MERAH, LAUT, KUNING][k % 3]) for k in range(int((W * .26 - 20) // 86))) + kt(W * .69, H * .34, W * .26, 16, 4, KAYU, 6) + tanaman(W * .74, H * .36, .56, LAUT) + mangkuk_kecil(W * .85, H * .34 - 54, .86, MERAH))
    elif nama == "kedai":
        o.append(g(p("M-190-60C-120-150 0-130 60-60C110 0 170 40 270 60C160 160 0 130-90 40C-160-20-200-20-190-60Z", "#E8402A", 11) + p("M-196-56C-240-90-220-150-170-166C-140-130-120-110-76-104C-100-70-150-40-196-56Z", "#6E9E2E", 10) + p("M-172-160C-184-200-210-220-244-224", s=26) + p("M-172-160C-184-200-210-220-244-224", s=12, st="#6E9E2E") + e(-30, -20, 13, 17, N, 0) + e(60, 24, 13, 17, N, 0) + p("M-10 24C6 48 34 58 54 48", s=10), W * .5, H * .2, -6, W / 1020))
        o.append("".join(p(f"M{W*a:.0f} {H*b:.0f}l10-26l10 26l26 6l-22 16l4 28l-22-16l-22 16l4-28l-22-16Z", KUNING, 5) for a, b in [(.12, .12), (.86, .1), (.9, .3), (.08, .3)]))
    else:
        for k in range(3): x = W * (.06 + k * .32); o.append(kt(x, H * .08, W * .25, H * .3, 6, "#F4E3BF", 9) + "".join(p(f"M{x+W*.25*q/4:.0f} {H*.08}V{H*.38}", s=5) for q in (1, 2, 3)) + p(f"M{x} {H*.18}H{x+W*.25}M{x} {H*.28}H{x+W*.25}", s=5))
    o.append(lantai(W, H, ln, t))
    n = 4 if W > H else 2
    for i in range(n): o.append(kap(W * (i + .5) / n, H * .1, .92, t["kursi"] if nama != "bara" else "#15120E", H * .2, t["lampu"]))
    for y, s, n_ in [(.63, .62, 4), (.76, .9, 3)] if W > H else [(.62, .66, 2), (.78, 1.02, 1.4)]:
        for i in range(int(n_ + .9)):
            x = W * ((i + .5) / n_) + (0 if n_ == int(n_) else W * -.08)
            o.append(bangku(x - 100 * s, H * y + 34 * s, s * .9, t["kursi"]) + bangku(x + 100 * s, H * y + 34 * s, s * .9, t["kursi"]) + meja(x, H * y, s, t) + bangku(x - 60 * s, H * y + 108 * s, s, t["kursi"]) + bangku(x + 60 * s, H * y + 108 * s, s, t["kursi"]))
    return svg(W, H, "".join(o))


def h_mini(x, y, s, nama):
    """Hidangan kecil di dalam gambar lain."""
    i = h.DAFTAR[nama](); i = i[i.index(">") + 1:-6]; tanda = f"m{sidik(nama, round(x), round(y))}"
    for q in ("kuah", "sisi", "k", "kuning"): i = i.replace(f'id="{q}"', f'id="{tanda}{q}"').replace(f"url(#{q})", f"url(#{tanda}{q})")
    return f'<g transform="translate({x-600*s:.1f} {y-556*s:.1f}) scale({s})">{i}</g>'


def lesehan(W, H):
    t = TEMA["bakmi"]; ln = H * .5; o = [kt(0, 0, W, H, 0, "#FBEFD6", 0)]
    for k in range(5):                                                                                          # panel geser
        x = W * k / 5
        if k == 2: o.append(kt(x + 6, 34, W / 5 - 12, ln - 40, 0, "#CDE9EC", 9) + awan(x + 130, 120, .8) + e(x + 200, 330, 130, 90, "#7FB03A", 0) + e(x + 70, 350, 120, 80, "#5E9A3C", 0) + p(f"M{x+140} 340V200", s=18) + "".join(e(x + 140 + a, 190 + b, 44, 38, "#F7A9BB", 6) for a, b in [(-40, 10), (0, -26), (42, 6), (0, 22)]) + kt(x + 6, 34, W / 5 - 12, ln - 40, 0, "none", 9))
        else: o.append(kt(x + 6, 34, W / 5 - 12, ln - 40, 0, "#FFFDF3", 9) + "".join(p(f"M{x+6+(W/5-12)*q/4:.0f} 38V{ln-10}", s=5, st=KAYU2) for q in (1, 2, 3)) + "".join(p(f"M{x+8} {34+(ln-40)*q/5:.0f}H{x+W/5-8}", s=5, st=KAYU2) for q in (1, 2, 3, 4)))
    o.append(kt(-10, -10, W + 20, 40, 0, KAYU2, 7) + kt(0, ln - 10, W, H - ln + 10, 0, "#D8CF8E", 8))
    for i in range(4): o.append(p(f"M{W*i/4:.0f} {ln}L{W/2+(W*i/4-W/2)*1.7:.0f} {H}", s=16, st="#5E7A3A"))
    o.append(p(f"M0 {H*.68}H{W}", s=14, st="#5E7A3A") + "".join(p(f"M0 {ln+q}H{W}", s=2, st="#BDB26A") for q in range(14, int(H - ln), 15)))
    for i in range(3): o.append(lampion(W * (.2 + i * .3), 120, .9, MERAH, tali=80))
    for x, y, s in [(W * .2, H * .62, .8), (W * .52, H * .6, .76), (W * .82, H * .62, .8), (W * .34, H * .84, 1.1), (W * .72, H * .84, 1.1)]:
        bantal = lambda a, b, w: g(p("M-62-14C-40-24 40-24 62-14C70 4 66 18 56 24C30 32-30 32-56 24C-66 18-70 4-62-14Z", w, 7) + e(0, 4, 7, 5, KREM, 4), a, b)
        o.append(g(bantal(-190, 26, LAUT) + bantal(190, 26, MERAH) + bantal(-70, -34, MERAH) + bantal(70, -34, LAUT) + kt(-120, 10, 20, 46, 3, KAYU2, 6) + kt(100, 10, 20, 46, 3, KAYU2, 6) + p("M-150 14L-122-26H122L150 14Z", KAYU, 7) + kt(-152, 12, 304, 18, 6, KAYU2, 7) + mangkuk_kecil(-60, -46, .9) + mangkuk_kecil(60, -46, .9, LAUT) + kepul(-60, -70, .5) + bantal(-70, 96, LAUT) + bantal(70, 96, MERAH), x, y, 0, s))
    return svg(W, H, "".join(o))


def konter(nama, W, H):
    t = TEMA[nama]; kn = H * .62; o = [kt(0, 0, W, H, 0, t["dinding2"] if nama != "bakmi" else "#F6E3BC", 0)]
    ub = {"bakmi": "#FFFBF0", "kedai": "#FFD9A0", "bara": "#2B1F1A"}[nama]
    o.append("".join(kt(x + (30 if j % 2 else 0) - 30, 150 + j * 34, 60, 34, 0, ub, 3, "#00000022" if nama != "bara" else "#D9B04A33") for j in range(int((kn - 150) // 34) + 1) for x in range(0, W + 60, 60)))
    o.append(noren(20, 60, W - 40, 170, 5, t["kain"], t["tulis"]) + kt(-10, -10, W + 20, 56, 0, KAYU2, 7))
    rak = H * .36
    o.append(kt(40, rak, W - 80, 18, 4, KAYU, 7))
    if nama == "bakmi":
        o.append("".join(mangkuk_kecil(96 + k * 126, rak - 56 - q * 26, .95, [MERAH, LAUT, KUNING][(k + q) % 3], "none" if q == 0 else "none") for k in range(6) for q in (0, 1)))
        o.append(p(f"M70 {rak+18}V{rak+70}M150 {rak+18}V{rak+60}", s=7) + e(70, rak + 104, 30, 34, "#C9D3DA", 7) + e(150, rak + 90, 26, 30, "#C9D3DA", 7))
        for x, s in [(W * .3, 1.25), (W * .72, 1.05)]: o.append(g(p("M-120-90V20C-120 60-90 74-60 74H60C90 74 120 60 120 20V-90Z", "#C9D3DA", 9) + p("M-120-50H-160V-10H-122M120-50H160V-10H122", s=14) + e(0, -90, 120, 30, "#FBEFD6", 9) + e(0, -86, 98, 20, "#F0B45C", 6) + p("M40-100L120-220", s=26) + p("M40-100L120-220", s=12, st=KAYU3), x, kn - 92, 0, s) + kepul(x, kn - 230 * s, 1.5 * s, "#fff"))
    elif nama == "kedai":
        for k in range(6):
            x = 96 + k * 126; w = ["#D8242B", "#F47C26", "#F2A225", "#8E1512", "#6E9E2E", "#D8242B"][k]
            o.append(g(kt(-44, -100, 88, 98, 16, "#EAF4F2", 7) + p("M-38-62C-20-72 20-54 38-64V-14C38-8 34-6 30-6H-30C-34-6-38-8-38-14Z", w, 0) + kt(-38, -122, 76, 24, 6, N, 6) + kt(-26, -56, 52, 34, 4, KREM, 4) + tulis(str(k + 1), 0, -28, 32, MERAH), x, rak))
        for x, s in [(W * .3, 1.1), (W * .72, 1.1)]: o.append(g(p("M-150-60C-140 30-70 60 0 60S140 30 150-60Z", "#3A3F57", 9) + e(0, -60, 150, 34, "#5A2A17", 9) + "".join(helai(d, 13, "#F1B95A", 4) for d in ("M-100-62C-70-96-40-40-10-66S50-94 90-60", "M-80-46C-50-76-20-30 20-52S70-70 110-52", "M-60-74C-30-100 10-60 40-82S80-80 96-72")) + h.cabai(-30, -74, 10, .5) + p("M150-60L250-110", s=28) + p("M150-60L250-110", s=12, st=KAYU3), x - 20, kn - 70, 0, s * .9) + kepul(x, kn - 170, 1.3))
    else:
        for k in range(5): o.append(g(p("M-20-96H20V-74C34-66 38-54 38-40V0H-38V-40C-38-54-34-66-20-74Z", ["#1F3B35", "#5A2A17", "#24345F", "#7A5A1E", "#5A1A1A"][k], 7) + kt(-24, -46, 48, 32, 3, "#F4E3BF", 4), 110 + k * 150, rak))
        o.append(cahaya(W / 2, kn - 90, 360, "#FF7A1F", .75) + kt(W * .12, kn - 110, W * .76, 110, 10, "#2A282C", 9) + "".join(p(gumpal(W * .16 + k * 46, kn - 92, 26, 18, random.Random(k), 7, .2), "#3B3A3F" if k % 3 else "#FF7A1F", 4, "#0A0A0C") for k in range(int(W * .7 // 46))))
        o.append("".join(g(p("M34 4C38 20 56 28 56 52C56 68 45 76 32 76C18 76 8 67 8 52C8 40 16 34 19 24C23 28 25 32 26 37C33 29 36 18 34 4Z", w, 5), W * .16 + k * 84, kn - 196, 0, 1.1) for k, w in enumerate(["#F4661E", "#FFB347", "#F4661E", "#FFB347", "#F4661E", "#FFB347", "#F4661E"])) + p(f"M{W*.08} {kn-128}H{W*.92}", s=16) + p(f"M{W*.08} {kn-128}H{W*.92}", s=6, st=EMAS))
        o.append("".join(h.iris(W * (.26 + k * .24), kn - 160, -6 + k * 5, .92, seed=k + 3) for k in range(3)) + "".join(kepul(W * (.26 + k * .24), kn - 220, .9, "#E9D9BC") for k in range(3)))
    for i in range(3): o.append(kap(W * (.2 + i * .3), H * .27, .62, t["kursi"] if nama != "bara" else "#15120E", 60, t["lampu"]))
    o.append(kt(-10, kn, W + 20, 40, 0, KAYU3 if nama != "bara" else KAYU, 9) + kt(0, kn + 40, W, H - kn - 40, 0, KAYU if nama != "bara" else "#3B2618", 8) + "".join(p(f"M{x} {kn+44}V{H}", s=4, st="#00000044") for x in range(46, W, 92)))
    o.append("".join(mangkuk_kecil(W * (.2 + k * .3), kn - 40, 1.05, t["kursi"] if nama != "bara" else "#EBDFC4", MIE if nama != "bara" else "#8A4425") for k in range(3)) if nama != "bakmi" else kt(W * .47, kn - 60, 46, 60, 6, KREM, 7) + p(f"M{W*.47+10} {kn-60}L{W*.47-2} {kn-126}M{W*.47+22} {kn-60}V{kn-134}M{W*.47+34} {kn-60}L{W*.47+48} {kn-122}", s=9, st=MERAH))
    o.append(kt(0, H * .93, W, H * .07 + 10, 0, t["lantai"], 8) + "".join(bangku(W * (.17 + k * .22), H * .8, 1.45, t["kursi"]) for k in range(4)))
    return svg(W, H, "".join(o))


def meja_atas(W, H):
    """Empat mangkuk di atas meja, dilihat dari atas."""
    o = [kt(0, 0, W, H, 0, "#24345F", 0)] + [p(f"M0 {y}H{W}", s=4, st="#1B2A5C") for y in range(60, H, 92)] + [p(f"M{x} {y}q40-14 90 0", s=4, st="#33467A") for x, y in ((90, 104), (520, 196), (240, 470), (700, 652), (80, 838), (560, 930))]
    o += [e(x, y + 16, 236 * s, 236 * s, "#101B40", 0, opacity=".55") for x, y, s in _LETAK_BAYANG]
    o += [h_mini(x, y, .43 * s, n) for (x, y, s), n in zip(_LETAK_BAYANG, ("bakmi-putih", "mie-pedas-kuah", "bakmi-wijen", "mie-kuah-rempah"))]
    o.append(g(p("M0 0H330M8 30H330", s=20) + p("M0 0H330M8 30H330", s=9, st=KUNING), W * .37, H * .5, 38))
    return svg(W, H, "".join(o))


_LETAK_BAYANG = [(232, 230, 1), (640, 330, 1.04), (214, 690, 1.04), (616, 794, 1)]
L_, P_ = (1410, 803), (825, 972)
_isi = [("bakmi-depan", lambda: depan("bakmi", *L_)), ("bakmi-ruang", lambda: ruang("bakmi", *L_)), ("bakmi-lesehan", lambda: lesehan(*L_)), ("bakmi-konter", lambda: konter("bakmi", *P_)),
        ("kedai-depan", lambda: depan("kedai", *L_)), ("kedai-ruang", lambda: ruang("kedai", *L_)), ("meja-atas", lambda: meja_atas(*P_))]
DAFTAR = dict(_isi)
