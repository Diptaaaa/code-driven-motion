"""Tiga belas hidangan, dilihat dari atas. Latar bening, 1200 x 1130."""
from dasar import *

W, H, X, Y, R = 1200, 1130, 600, 560, 520


def pola_bibir(jenis, warna, r, tebal):
    o = []
    if jenis == "ombak":
        for i in range(40):
            a = i * 9
            o.append(f'<g transform="rotate({a}) translate(0 {-r})">{p("M-30 14A30 30 0 0 1 30 14M-16 14A16 16 0 0 1 16 14", s=5, st=warna)}</g>')
    elif jenis == "cabai":
        for i in range(18):
            o.append(f'<g transform="rotate({i*20}) translate(0 {-r}) rotate(76)">{p("M-26-10C-8-16 6-8 12 4S26 20 34 20C14 28-10 20-20 6Z", warna, 0)}</g>')
    elif jenis == "segi":
        for i in range(30):
            o.append(f'<g transform="rotate({i*12}) translate(0 {-r})">{p("M0-19L17-9V9L0 19L-17 9V-9Z", s=4.5, st=warna)}</g>')
    elif jenis == "garis":
        o.append(e(0, 0, r + tebal * .22, s=6, st=warna) + e(0, 0, r - tebal * .22, s=6, st=warna))
    return "".join(o)


def mangkuk(isi, bibir=MERAH, dalam="#8E1428", kuah=("#F6B35A", "#E58A2C"), pola="ombak", warna_pola=KREM, seed=1, minyak=True, tebal=66, kering=False):
    rnd = random.Random(seed); ri = R - tebal
    d = radial("kuah", [(0, kuah[0]), (1, kuah[1])], .4, .34, .75) + radial("sisi", [(0, bibir), (.8, bibir), (1, dalam)], .5, .42, .6) + f'<clipPath id="k"><circle r="{ri-14}"/></clipPath>'
    o = [e(0, 34, R, R * .985, dalam, 12), e(0, 0, R, R, "url(#sisi)", 12), pola_bibir(pola, warna_pola, R - tebal / 2, tebal), e(0, 0, ri, ri, dalam, 11), e(0, 8, ri - 14, ri - 16, "url(#kuah)", 0)]
    if minyak:
        for _ in range(26):
            a, q, z = rnd.random() * 6.28, rnd.uniform(.35, .95) * (ri - 50), rnd.uniform(8, 24)
            o.append(e(math.cos(a) * q, math.sin(a) * q, z, z * .92, "#FFE08A" if not kering else "#fff", 0, opacity=".55") + p(f"M{math.cos(a)*q-z*.5:.1f} {math.sin(a)*q-z*.3:.1f}q{z*.4:.1f} {-z*.5:.1f} {z*.9:.1f} {-z*.2:.1f}", s=3, st="#fff", opacity=".7"))
    o.append(p(f"M{-R*.86:.0f} {-R*.3:.0f}A{R*.91:.0f} {R*.91:.0f} 0 0 1 {-R*.3:.0f} {-R*.86:.0f}", s=13, st="#fff", opacity=".5"))
    o.append(f'<g clip-path="url(#k)">{isi[0]}</g>{isi[1]}')
    return svg(W, H, f"<defs>{d}</defs>" + g("".join(o), X, Y - 14))


def mie(seed=1, n=11, w=21, warna=MIE, sudut=0, ombak=46, lebar=760, jarak=31, dx=0, dy=0):
    """Mie yang disisir: helai sejajar yang bergelombang bersama."""
    rnd = random.Random(seed); o = []
    f1, f2 = rnd.uniform(0, 6), rnd.uniform(0, 6)
    for i in range(n):
        y0 = (i - (n - 1) / 2) * jarak
        t = [(-lebar / 2 + lebar * j / 9, y0 + math.sin(j * .95 + f1 + i * .05) * ombak + math.sin(j * .4 + f2) * ombak * .8 + rnd.uniform(-4, 4)) for j in range(10)]
        o.append(helai(halus(t), w, warna))
    return g("".join(o), dx, dy, sudut)


def sarang(x, y, r=170, n=6, seed=2, w=21, warna=MIE):
    """Mie yang digulung dengan sumpit."""
    rnd = random.Random(seed); o = [e(0, 0, r + 8, (r + 8) * .92, "#D9A84A", 9)]
    for i in range(n):
        q = r - i * (r / n) * .98; a0, pj = rnd.uniform(0, 6.28), rnd.uniform(4.6, 5.8)
        t = [(math.cos(a0 + pj * j / 14) * q * (1 - j * .006), math.sin(a0 + pj * j / 14) * q * .92 * (1 - j * .006)) for j in range(15)]
        o.append(helai(halus(t), w, warna))
    return g("".join(o), x, y)


def telur(x, y, r=0, s=1):
    return g(p("M-92-4C-94-66-44-92 6-88C66-84 104-40 98 14C92 66 42 88-10 84C-62 80-90 46-92-4Z", "#FFFDF6", 9) + p("M-70 34C-40 66 30 72 74 34", s=9, st="#E9DDC4")
             + e(4, -4, 45, 42, "url(#kuning)", 7) + p("M-20-22C-12-32 2-36 14-32", s=8, st="#FFE9A8"), x, y, r, s)


DEF = radial("kuning", [(0, "#FFC44D"), (1, "#F08A1D")])


def nori(x, y, r=0, s=1):
    return g(p("M-86-104C-40-112 46-110 88-100C96-40 94 40 86 104C36 114-44 110-88 102C-96 40-94-44-86-104Z", "#1E3B35", 9)
             + p("M-58-70L46-76M-50-34H62M-60 4L30 0M-46 40L64 36M-58 74H34", s=5, st="#4C7568"), x, y, r, s)


def bawang(seed, n=16, r=300, x=0, y=0):
    rnd = random.Random(seed); o = []
    for _ in range(n):
        a, q = rnd.random() * 6.28, r * math.sqrt(rnd.random()); z = rnd.uniform(13, 21); w = rnd.choice(["#8DBB3C", "#A8CF56", "#6E9E2E"])
        o.append(g(e(0, 0, z, z * .82, w, 5) + e(0, 0, z * .42, z * .34, "#E9F3C4", 3.5), x + math.cos(a) * q, y + math.sin(a) * q, rnd.uniform(0, 180)))
    return "".join(o)


def wijen(seed, n=40, r=300, x=0, y=0):
    rnd = random.Random(seed); o = []
    for _ in range(n):
        a, q = rnd.random() * 6.28, r * math.sqrt(rnd.random())
        o.append(g(p("M0-11C7-5 7 7 0 10C-7 7-7-5 0-11Z", rnd.choice(["#FFF3D0", "#F3DDA6", "#FFF8EA"]), 2.5), x + math.cos(a) * q, y + math.sin(a) * q, rnd.uniform(0, 360)))
    return "".join(o)


def gulung(x, y, r=0, s=1):
    """Ayam gulung."""
    return g(e(0, 0, 104, 98, "#C9743A", 9) + e(2, -2, 88, 82, "#EFC79A", 0) + p("M-6-4C-2-18 22-12 20 8C18 34-26 36-38 8C-50-28-8-58 32-46C78-32 82 26 48 54C10 82-52 72-74 30", s=11, st="#A9582A")
             + p("M-60-44C-46-60-30-68-12-72", s=8, st="#fff", opacity=".6"), x, y, r, s)


def pangsit(x, y, r=0, s=1, w="#FFF0CC", isi="#F0C89A"):
    return g(p("M-96 26C-88-30-44-70 4-72C54-70 94-30 98 26C70 56 34 44 8 58C-24 46-66 58-96 26Z", w, 8) + p("M-50 18C-44-16-20-36 4-36C32-36 50-14 54 16C34 32-26 34-50 18Z", isi, 0, opacity=".75")
             + p("M4-72C-2-50 0-34 4-26M-34-62C-30-46-24-36-16-28M42-60C38-46 32-36 24-28M-78-28C-66-20-54-14-42-14M84-26C72-18 60-12 48-12", s=5), x, y, r, s)


def sawi(x, y, r=0, s=1):
    return g(p("M-34 124C-50 70-44 10-30-60H24C36 0 46 60 32 126C12 136-14 136-34 124Z", "#EEF5D2", 8) + p("M-20-4C-90-20-108-92-62-138C-22-176 54-170 78-118C100-64 50-10-6-2Z", "#5E9A3C", 8)
             + p("M-10-10C-6-60 4-100 14-140M-8-40C-30-60-48-70-70-76M-2-60C24-76 42-82 62-84M2-96C-14-112-26-120-40-126", s=5, st="#CFE59A") + p("M-8 20C-12 56-8 90 0 118", s=5, st="#B9D08A"), x, y, r, s)


def cincang(x, y, seed=5, n=44, r=130, w=("#9A5528", "#B96E38", "#7F4320")):
    rnd = random.Random(seed); t = sorted(((rnd.random() * 6.28, r * math.sqrt(rnd.random())) for _ in range(n)), key=lambda q: -q[1])
    return g("".join(p(gumpal(math.cos(a) * q, math.sin(a) * q * .85 - (r - q) * .22, rnd.uniform(18, 30), rnd.uniform(15, 24), rnd, 7, .22), rnd.choice(w), 5) for a, q in t), x, y)


def jagung(x, y, seed=3, n=26, r=86):
    rnd = random.Random(seed)
    return g("".join(g(p("M-15-10C-8-18 8-18 15-10C18 4 8 16 0 17C-8 16-18 4-15-10Z", rnd.choice(["#FFD54A", "#FFC629", "#FFE07A"]), 4.5), math.cos(a) * q, math.sin(a) * q * .8, rnd.uniform(0, 360)) for a, q in ((rnd.random() * 6.28, r * math.sqrt(rnd.random())) for _ in range(n))), x, y)


def cabai(x, y, r=0, s=1):
    return g(p("M-70-30C-46-52-14-46 4-24C28 6 58 30 100 38C48 60-22 48-54 8C-66-6-72-18-70-30Z", "#D8242B", 7) + p("M-44-24C-26-32-10-24 4-8C20 10 40 24 62 32", s=6, st="#FF9A8A") + p("M-74-28C-84-44-78-60-64-70C-52-62-44-48-46-38C-54-28-66-24-74-28Z", "#6E9E2E", 6) + p("M-66-68C-72-80-82-88-94-90", s=8), x, y, r, s)


def cincin(seed, n=14, r=260, x=0, y=0):
    """Irisan cabai."""
    rnd = random.Random(seed); o = []
    for _ in range(n):
        a, q = rnd.random() * 6.28, r * math.sqrt(rnd.random())
        o.append(g(e(0, 0, 19, 16, "#E0302F", 5) + e(0, 0, 9, 7, "#FFB59A", 3) + e(2, 0, 3, 3, "#FFF0B0", 0), x + math.cos(a) * q, y + math.sin(a) * q, rnd.uniform(0, 180)))
    return "".join(o)


def iris(x, y, r=0, s=1, w=("#8A4425", "#6B3019"), seed=1, arang=True):
    """Seiris daging panggang."""
    rnd = random.Random(seed)
    return g(p(gumpal(0, 0, 118, 66, rnd, 11, .1), w[0], 8) + p("M-84-22C-50-46 20-52 76-30", s=13, st="#D98A52", opacity=".8") + (p("M-62 22L-30-30M-14 34L18-30M34 32L64-20", s=9, st=w[1]) if arang else "") + p("M-40-40C-20-48 6-50 26-46", s=6, st="#fff", opacity=".55"), x, y, r, s)


def mahkota(n=11, r=300, seed=1, w=("#8A4425", "#6B3019"), s=1.05):
    """Irisan daging yang tersusun melingkar."""
    return "".join(iris(math.cos(a) * r, math.sin(a) * r, math.degrees(a) + 74, s, w, seed + i) for i, a in enumerate(6.283 * i / n - 1.2 for i in range(n)))


def setengah(x, y, s=1):
    """Telur setengah matang."""
    rnd = random.Random(4)
    return g(p(gumpal(0, 0, 150, 128, rnd, 10, .1), "#FFFDF6", 9) + e(8, 2, 64, 60, "url(#kuning)", 7) + p("M-28-24C-16-42 6-48 24-44", s=9, st="#FFE9A8") + p("M-104 44C-70 86 10 100 70 80", s=8, st="#E9DDC4"), x, y, 0, s)


def jamur(x, y, r=0, s=1):
    return g(p("M-20 6C-22 40-24 66-16 84C-6 92 10 92 18 84C24 64 22 40 20 6Z", "#FBEBCB", 7) + p("M-74 8C-78-48-36-78 2-78C42-78 78-46 74 8C40 22-40 22-74 8Z", "#B98152", 8) + p("M-48 2C-46-30-24-50 0-50C26-50 46-28 48 2C22 10-24 10-48 2Z", "#F6DDB4", 5) + p("M-24 2V-24M0 4V-32M24 2V-24", s=4), x, y, r, s)


def ikan(x, y, r=0, s=1):
    return g(p("M-250-40C-190-96 60-104 190-62C246-42 258 26 206 58C90 104-150 100-226 58C-262 34-270-14-250-40Z", "#A8511F", 9) + p("M-214-34C-120-74 70-78 180-44", s=16, st="#E08A45", opacity=".85")
             + p("M-176 58L-120-66M-96 76L-38-76M-14 82L46-78M72 76L128-66M148 58L192-40", s=13, st="#6B2C10") + p("M-150-58C-96-72-40-76 10-76", s=7, st="#fff", opacity=".5"), x, y, r, s)


def mentega(x, y, r=0, s=1):
    return g(p("M-56-28L20-52L66-12L-10 18Z", "#FFF0A8", 7) + p("M-56-28V8L-10 54V18Z", "#FFDF73", 7) + p("M-10 18L66-12V22L-10 54Z", "#F6C94A", 7), x, y, r, s)


def acar(x, y, seed=1, n=9):
    rnd = random.Random(seed)
    return g("".join(g(p("M-44-6C-20-18 20-16 46-4C24 14-18 14-44-6Z", rnd.choice(["#F48FA8", "#F7A9BB", "#E96E8E"]), 5.5), rnd.uniform(-46, 46), rnd.uniform(-34, 34), rnd.uniform(-60, 60)) for _ in range(n)), x, y)


def keripik(x, y, r=0, s=1):
    return g(p("M-90 60C-60-10-30-60 6-104C36-56 74-4 98 50C60 70 40 54 8 66C-26 58-56 78-90 60Z", "#F1B95A", 8) + p("M4-70C0-30-4 10 4 50M-34 22C-20 14-10 14-2 20M20 0C32-4 42 0 52 10", s=5, st="#C98526") + e(-34, 40, 9, 7, "#FFDf9a", 3.5) + e(46, 36, 8, 6, "#FFDf9a", 3.5), x, y, r, s)


def naruto(x, y, r=0, s=1):
    t = halus([(math.cos(i * math.pi / 9) * (72 if i % 2 else 62), math.sin(i * math.pi / 9) * (72 if i % 2 else 62)) for i in range(18)], True)
    return g(p(t, "#FFFDF6", 8) + p("M-4 4C-8-10 14-14 18 2C22 24-14 30-26 10C-36-16-8-40 20-30C44-20 48 8 40 24", s=10, st="#EE6C8C"), x, y, r, s)


def nasi(seed=1, n=230, r=400):
    rnd = random.Random(seed); o = [e(0, 0, r + 30, r + 26, "#FFFBF0", 0)]
    for _ in range(n):
        a, q = rnd.random() * 6.28, r * math.sqrt(rnd.random())
        o.append(g(e(0, 0, 21, 10.5, "#FFFFFF", 3, "#D9CDB2"), math.cos(a) * q, math.sin(a) * q, rnd.uniform(0, 180)))
    return "".join(o)


def udang_atas(x, y, r=0, s=1):
    return g(p("M-40 150C-78 90-74 10-36-70C-18-104 40-104 54-68C76 10 70 92 34 150C12 172-18 172-40 150Z", "#E9A23B", 8) + "".join(p(d, s=5, st="#A9611B") for d in ("M-44 90L-14 100M-54 30L-20 46M8 120L34 106M18 62L52 48M14 0L48-14")) + p("M-22-30C-16-60-6-74 8-80", s=8, st="#FFE2A0") + p("M8-86C-30-116-70-134-78-168C-46-170-14-152 10-126C26-158 58-182 94-182C94-142 62-104 24-84Z", "#E0403A", 8), x, y, r, s)


KED = dict(bibir="#2B2522", dalam="#15110F", pola="cabai", warna_pola=ORANYE)
BAR = dict(bibir="#EBDFC4", dalam="#B9A277", pola="segi", warna_pola="#A8893F", minyak=False)
PUTIH = ("#FFE9B8", "#F1C67A")

DAFTAR = {
    "bakmi-spesial": lambda: mangkuk([DEF + mie(3, 13, sudut=-18, dy=60) + sarang(-40, 70, 176, 6, 4) + bawang(2, 16, 340), nori(262, -300, 20, 1.15) + nori(176, -330, 4, 1.15) + pangsit(-250, 170, -24, 1.35) + pangsit(-90, 290, 8, 1.35) + telur(-240, -150, -20, 1.45) + gulung(210, 130, 0, 1.45) + naruto(-20, -210, 0, 1.25) + bawang(7, 9, 90, 30, -40) + wijen(3, 18, 120, 0, 60)], seed=2),
    "bakmi-putih": lambda: mangkuk([DEF + mie(8, 14, sudut=22, dy=20, warna="#FFEFB8") + sarang(30, 60, 190, 7, 9, warna="#FFEFB8") + bawang(5, 14, 330), sawi(-250, -130, -44, 1.25) + sawi(-150, -230, -14, 1.2) + telur(230, -160, 26, 1.45) + cincang(10, 60, 6, 50, 150, ("#D9A873", "#C48E55", "#EBC596")) + jamur(-240, 190, -30, 1.35) + jamur(-120, 280, 12, 1.3) + bawang(9, 14, 90, 230, 150) + wijen(5, 26, 200, 20, 80)], kuah=PUTIH, seed=5),
    "bakmi-wijen": lambda: mangkuk([DEF + mie(12, 13, sudut=-34, dy=50) + bawang(1, 10, 330) + cincin(4, 9, 340), nori(-300, -260, -26, 1.15) + jagung(-190, 150, 3, 30, 104) + cincang(70, 40, 8, 58, 164) + telur(-110, -200, -12, 1.4) + sawi(240, -170, 40, 1.25) + bawang(3, 15, 96, 200, 220) + wijen(8, 46, 250, 40, 60)], kuah=("#E9A25A", "#B9582A"), seed=8),
    "nasi-telur-kecap": lambda: mangkuk([DEF + nasi(3), cincang(-10, 10, 15, 96, 320, ("#7A3B1C", "#97502A", "#602A12", "#B06A3C")) + setengah(20, -10, 1.25) + acar(-250, 180, 3, 10) + bawang(4, 20, 210, 60, 30) + wijen(2, 60, 320)], pola="ombak", kuah=("#FFFBF0", "#F1E6CC"), minyak=False, seed=3),
    "mie-pedas-kuah": lambda: mangkuk([DEF + mie(21, 13, sudut=14, dy=40) + sarang(-10, 80, 180, 6, 14) + cincin(6, 20, 360) + bawang(3, 9, 340), telur(250, -120, 18, 1.45) + sawi(-230, -170, -36, 1.3) + pangsit(-210, 200, -20, 1.35) + cincang(40, 40, 9, 34, 120) + cabai(170, 230, 14, 1.25) + bawang(8, 12, 90, 0, -170) + wijen(4, 26, 240)], kuah=("#F47B34", "#C2281F"), seed=11, **KED),
    "mie-goreng-cabai": lambda: mangkuk([DEF + mie(31, 15, sudut=-26, warna="#E9A54A", dy=10) + mie(32, 9, sudut=48, warna="#F1B95A", dy=-20, lebar=560) + sarang(0, 30, 210, 7, 33, warna="#EDB04F"), keripik(250, -220, 18, 1.4) + keripik(150, -290, -10, 1.3) + cincang(0, 40, 16, 44, 140) + cabai(-240, 170, -30, 1.25) + telur(-210, -170, -30, 1.4) + bawang(6, 22, 130, 20, 20) + cincin(5, 14, 300) + wijen(9, 40, 300)], kuah=("#5A2A17", "#3A170C"), seed=12, kering=True, **KED),
    "mie-kuah-rempah": lambda: mangkuk([DEF + mie(41, 13, sudut=30, dy=30) + bawang(2, 12, 350), gulung(-180, 160, 0, 1.35) + gulung(-20, 270, 40, 1.3) + jamur(230, 130, 24, 1.4) + jamur(290, 0, 50, 1.25) + sawi(210, -210, 34, 1.25) + telur(-210, -140, -14, 1.45) + sarang(10, 0, 130, 5, 44) + bawang(4, 12, 70, 10, 0) + cincin(8, 8, 240)], kuah=("#E9A03C", "#A9561E"), seed=14, **KED),
    "pangsit-pedas": lambda: mangkuk(["", "".join(pangsit(math.cos(a) * q, math.sin(a) * q, math.degrees(a) * .4 + i * 31 % 50 - 25, 1.4) for i, (a, q) in enumerate([(0.2, 270), (1.25, 262), (2.3, 270), (3.35, 268), (4.4, 262), (5.4, 266), (1, 40)])) + cincin(3, 22, 330) + bawang(5, 24, 330) + wijen(7, 60, 340)], kuah=("#D9401F", "#8E1512"), seed=15, **KED),
    "nasi-sapi-bara": lambda: mangkuk([DEF + nasi(7), mahkota(12, 312, 2) + mahkota(7, 190, 40, s=.95) + setengah(0, 0, .95) + bawang(3, 16, 96) + wijen(4, 60, 380)], kuah=("#FFFBF0", "#F1E6CC"), seed=21, **BAR),
    "nasi-sapi-jamur": lambda: mangkuk([DEF + nasi(8), mahkota(12, 314, 60, ("#74351C", "#532210")) + jamur(-110, -60, -20, 1.35) + jamur(20, -110, 10, 1.4) + jamur(130, -30, 36, 1.35) + jamur(-60, 80, -60, 1.25) + setengah(90, 110, .72) + bawang(9, 14, 150) + wijen(3, 60, 380)], kuah=("#FFFBF0", "#F1E6CC"), seed=22, **BAR),
    "nasi-ayam-bara": lambda: mangkuk([DEF + nasi(9), mahkota(10, 305, 80, ("#C9702C", "#8E4212"), 1.18) + setengah(-10, -10, 1.08) + acar(215, 230, 5, 9) + bawang(6, 18, 110) + wijen(6, 70, 380)], kuah=("#FFFBF0", "#F1E6CC"), seed=23, **BAR),
    "nasi-ikan-mentega": lambda: mangkuk([DEF + nasi(10), ikan(-10, -120, -14, 1.3) + ikan(20, 130, -14, 1.3) + mentega(-10, 0, -8, 1.35) + acar(-260, 250, 8, 9) + bawang(8, 20, 220, 30, 20) + wijen(5, 50, 340)], kuah=("#FFFBF0", "#F1E6CC"), seed=24, **BAR),
    "produk": lambda: mangkuk([DEF + mie(51, 13, sudut=16, dy=50) + sarang(20, 60, 170, 6, 52) + bawang(12, 16, 340), nori(-250, -290, -22, 1.15) + telur(230, -190, 18, 1.45) + udang_atas(-150, -120, -40, 1.05) + udang_atas(-60, -190, -20, 1.05) + gulung(-200, 190, 0, 1.45) + gulung(0, 280, 40, 1.35) + jagung(270, 70, 6, 26, 92) + bawang(9, 14, 90, 60, 40) + wijen(12, 30, 240)], seed=31),
}
