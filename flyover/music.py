"""music.py OUT.wav  -> original 14.5 s track, synthesised from scratch (no samples), timed to the film.
Tempo puts beat 20 exactly on 9.97 s, where the end card lands. Whooshes peak at 8.66 and 9.80 s."""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR, LEN, HIT = 48000, 14.5, 9.97
B = HIT / 20                                  # one beat, 120.4 BPM
N = round(SR * LEN)
rng = np.random.default_rng(7)
bus = {k: np.zeros((2, N + SR * 4)) for k in ("dry", "wet", "duck")}     # duck = dipped by the kick
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
filt = lambda x, f, kind, o=2: sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)


def put(x, t, g=1., pan=0., to="dry", send=.2):
    i = round(t * SR)
    if i < 0: x, i = x[-i:], 0
    a = (pan + 1) * np.pi / 4; s = np.stack([x * np.cos(a), x * np.sin(a)]) * g * 1.414
    n = min(s.shape[1], bus[to].shape[1] - i)
    bus[to][:, i:i + n] += s[:, :n]; bus["wet"][:, i:i + n] += s[:, :n] * send


def koto(m, dur=1.8, bright=.5):
    f = hz(m); n = round(dur * SR); s = .5 - .3 * bright; per = SR / f - s; k = int(per); fr = per - k
    x = np.zeros(n); burst = rng.uniform(-1, 1, k); burst = filt(burst, 2500 + 6500 * bright, "low", 1)
    x[:k] = burst - burst.mean(); d = max(1, int(k * .18)); x[d:] -= .8 * x[:-d].copy()
    g = .001 ** (1 / (f * (1.1 + 60 / m)))
    a = np.zeros(k + 3); a[0] = 1; a[k:k + 3] = -g * np.convolve([1 - fr, fr], [1 - s, s])
    y = lfilter([1], a, x); y *= np.minimum(1, np.arange(n)[::-1] / (.05 * SR))
    return y / np.abs(y).max()


def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)


def mallet(m, d=.35):
    n = round(1.4 * SR); t = np.arange(n) / SR; f = hz(m)
    return np.sin(2 * np.pi * f * t) * env(n, .002, d) + .25 * np.sin(2 * np.pi * f * 3.93 * t) * env(n, .001, d * .2)


def bass(m, dur):
    n = round(dur * SR); t = np.arange(n) / SR; f = hz(m)
    x = np.tanh(1.6 * (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)))
    return x * np.minimum(1, t / .006) * np.exp(-t / .6) * np.minimum(1, (dur - t) / .04)


def pad(notes, dur, cut=1500, att=.25, rel=.5):
    n = round((dur + rel) * SR); t = np.arange(n) / SR; out = []
    for side in (-1, 1):
        x = sum(((hz(m) * (1 + side * c) * t + rng.random()) % 1) * 2 - 1 for m in notes for c in (.0012, .0035, -.0022))
        out.append(filt(x, cut, "low", 2))
    e = np.minimum(1, t / att) * np.clip((dur + rel - t) / rel, 0, 1)
    return np.stack(out) * e / (len(notes) * 3)


def put2(x, t, g, to="duck", send=.25):
    i = round(t * SR); n = min(x.shape[1], bus[to].shape[1] - i)
    bus[to][:, i:i + n] += x[:, :n] * g; bus["wet"][:, i:i + n] += x[:, :n] * g * send


def drum(f0, f1, sweep, d, click=.2):
    n = round(max(.5, d * 6) * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / sweep)) / SR
    return np.tanh(1.5 * np.sin(ph) * env(n, .001, d)) + click * filt(rng.normal(0, 1, n), 3000, "low") * env(n, .0005, .008)


def noise(lo, hi, a, d, n=.4): n = round(n * SR); return filt(rng.normal(0, 1, n), [lo, hi], "band") * env(n, a, d)


def whoosh(peak, up, down, g, pan0, pan1):
    n = round((up + down) * SR); t = np.arange(n) / SR; e = np.where(t < up, (t / up) ** 2.6, np.exp(-(t - up) / (down * .28)))
    x = rng.normal(0, 1, n); out = np.zeros(n); edges = np.geomspace(250, 9000, 9)
    c = np.where(t < up, t / up, 1 - .5 * (t - up) / down) * 7                                        # sweeping band
    for i in range(8): out += filt(x, [edges[i], edges[i + 1]], "band") * np.exp(-((c - i) / 1.1) ** 2)
    out *= e * np.clip((up + down - t) / .05, 0, 1); a = (np.linspace(pan0, pan1, n) + 1) * np.pi / 4
    put2(np.stack([out * np.cos(a), out * np.sin(a)]), peak - up, g, "dry", .3)


# --- harmony: Bm7 G D A | G/A lift | D (card lands) G D
bars = [(0, 4, 47, (59, 62, 66, 69)), (4, 4, 43, (59, 62, 67, 69)), (8, 4, 50, (57, 62, 66, 69)), (12, 4, 45, (57, 61, 64, 69)),
        (16, 2, 43, (59, 62, 67, 71)), (18, 2, 45, (57, 62, 64, 69)), (20, 4, 38, (57, 62, 66, 74)), (24, 2, 43, (59, 62, 67, 74)), (26, 3.1, 38, (57, 62, 66, 69))]
for b, l, root, ch in bars:
    put2(pad(ch, l * B, 900 + 90 * min(b, 20), .5 if b == 0 else .12, 1.0 if b == 26 else .35), b * B, .62 if b < 20 else .66)
    if 4 <= b < 16:
        for o, ln in ((0, .9), (1.5, .45), (2.5, .45), (3, .8)): put(bass(root - (12 if root > 48 else 0), ln * B), (b + o) * B, .17, to="duck", send=.02)
    if b == 20:
        for o, ln in ((0, 1.4), (1.5, .45), (2.5, .45), (3, .8)): put(bass(root, ln * B), (b + o) * B, .19, to="duck", send=.02)
    if b in (24, 26): put(bass(root, 1.9 * B if b == 24 else 1.4), b * B, .19, to="duck", send=.02)

# --- koto melody (beat, note, level), yo scale on D
mel = [(0, 78, .9), (.5, 74, .6), (1, 76, .7), (1.5, 71, .6), (2, 74, .8), (3, 69, .6), (3.5, 71, .6),
       (4, 74, .9), (4.75, 76, .6), (5.5, 78, .8), (6, 81, .8), (7, 78, .6), (7.5, 76, .6),
       (8, 78, 1), (8.5, 81, .7), (9, 83, .8), (9.75, 81, .6), (10.5, 78, .8), (11, 76, .6), (11.5, 74, .6),
       (12, 76, 1), (12.75, 73, .6), (13.5, 76, .7), (14, 81, .8), (15, 78, .6), (15.5, 76, .6),
       (16, 74, .8), (16.5, 76, .7), (17, 78, .8), (17.5, 81, .8), (18, 83, .8), (18.5, 86, .8),
       (20, 86, 1), (20.75, 83, .6), (21.5, 81, .8), (22, 78, .7), (22.5, 81, .7), (23, 83, .7), (23.5, 81, .6),
       (24, 79, .9), (24.5, 78, .6), (25, 76, .7), (25.5, 73, .6), (26, 74, 1)]
for b, m, v in mel:
    t = b * B + (0 if b in (0, 20) else rng.normal(0, .003))
    put(koto(m, 2.2, .35 + .4 * v), t, .50 * v, .15, send=.32)
    if v >= .9: put(koto(m - 12, 2.2, .4), t + .012, .26, -.2, send=.3)
# flowing eighths underneath, and a strummed chord on the landing and at the end
for b, l, root, ch in bars[:7]:
    for i in range(int(l * 2)):
        if b >= 2: put(mallet(ch[(0, 2, 1, 3, 2, 1, 3, 2)[i % 8]] + 12), (b + i / 2) * B, .12 + .03 * (i % 2 == 0), -.45 if i % 2 else .45, send=.3)
for b, ch in ((20, (50, 57, 62, 66, 69, 74)), (26, (50, 57, 62, 66, 69, 74, 78))):
    for i, m in enumerate(ch): put(koto(m, 2.6, .6), b * B + i * (.004 if b == 20 else .028), .20, -.5 + i * .18, send=.4)

# --- rhythm
kicks = [4, 6, 8, 10, 10.5, 12, 14, 14.5, 20, 22, 22.5, 24, 26]
for b in kicks: put(drum(130, 47, .03, .11), b * B, .34, send=.03)
for b in (5, 7, 9, 11, 13, 15, 21, 23): put(noise(900, 6500, .001, .055), b * B, .20, .05, send=.3); put(drum(420, 300, .01, .025, 0), b * B, .16, .05, send=.2)
for i in range(4 * 4, 16 * 4):
    if i >= 8 * 4 or i % 2 == 0: put(noise(6500, 15000, .004, .018, .15), i / 4 * B, .085 * (1.5 if i % 4 == 2 else 1 if i % 2 == 0 else .55), .35, send=.05)
for i in range(20 * 4, 24 * 4): put(noise(6500, 15000, .004, .018, .15), i / 4 * B, .085 * (1.5 if i % 4 == 2 else 1 if i % 2 == 0 else .55), .35, send=.05)
for i, b in enumerate((18, 18.5, 19, 19.25, 19.5)): put(drum(150, 88, .04, .13, .3), b * B, .16 + .05 * i, -.3 + .15 * i, send=.35)       # taiko pickup
put(drum(95, 44, .06, .42, .5), HIT, .66, send=.35); put(drum(160, 82, .05, .25, .4), HIT, .38, -.25, send=.4)                             # taiko: card lands
put(noise(3500, 14000, .002, .55, 2.6), HIT, .12, .2, send=.4); put(drum(95, 47, .06, .3, .3), 26 * B, .42, send=.35)
whoosh(8.66, .75, .45, .30, -.6, .6); whoosh(9.80, .5, .28, .36, .5, -.1)

# --- mix
duck = np.ones(N + SR * 4)
for b in kicks: i = round(b * B * SR); n = round(.26 * SR); duck[i:i + n] = np.minimum(duck[i:i + n], 1 - .5 * np.exp(-np.arange(n) / (.08 * SR)))
rt = np.arange(round(1.7 * SR)) / SR
ir = np.stack([filt(filt(rng.normal(0, 1, len(rt)), 6000, "low", 1), 280, "high") * np.exp(-rt / .33) for _ in range(2)]); ir[:, :round(.012 * SR)] = 0
ir /= np.sqrt((ir ** 2).sum(1, keepdims=True))
wet = np.stack([fftconvolve(bus["wet"][c], ir[c])[:N + SR * 4] for c in (0, 1)])
x = filt(bus["dry"] + bus["duck"] * duck + .55 * wet, 32, "high")[:, :N]
t = np.arange(N) / SR
x *= np.clip((LEN - t) / 1.1, 0, 1) ** 1.4


def limit(x, ceil, win=.004):                 # look-ahead limiter, both channels together
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = np.minimum(1, ceil / np.maximum(np.abs(x).max(0), 1e-9)); w = round(win * SR) | 1
    g = minimum_filter1d(g, round(.05 * SR) | 1); return x * uniform_filter1d(g, w * 5)


x = x / np.sqrt((x ** 2).mean()) * 10 ** ((float(sys.argv[2]) if len(sys.argv) > 2 else -16) / 20)
raw = np.abs(x).max(); x = limit(x, 10 ** (-1.8 / 20))
print("peak before limiter", round(20 * np.log10(raw), 1), "dB; after", round(20 * np.log10(np.abs(x).max()), 1))
if "--check" in sys.argv:                      # tuning of every koto pitch used, in cents
    for m in sorted({m for _, m, _ in mel} | {50, 57, 62}):
        y = koto(m, 2.2, .6)[:SR]; F = np.abs(np.fft.rfft(y * np.hanning(SR), SR * 8)); f0 = hz(m); k = slice(int(f0 * .94 * 8), int(f0 * 1.06 * 8))
        print(m, round(1200 * np.log2((k.start + F[k].argmax()) / 8 / f0), 1), end=" | ")
    print()
wavfile.write(sys.argv[1], SR, (np.clip(x, -1, 1).T * 32767 + rng.uniform(-.5, .5, (N, 2))).round().astype(np.int16))
