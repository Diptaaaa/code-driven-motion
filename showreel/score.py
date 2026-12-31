"""score.py OUT.wav -> original 40 s score, synthesised from scratch. 120 BPM (beat = .5 s) so picture cuts land on the grid.
Idea: a violin figure that keeps doubling its speed over slow low brass and a ticking clock; it is cut to silence at 33 s
and lands in D major at 34 s. The melody, figure and harmony are written for this film."""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR, LEN = 48000, 40.0
N, TAIL = round(SR * LEN), SR * 5
rng = np.random.default_rng(12)
dry, wet, duck = (np.zeros((2, N + TAIL)) for _ in range(3))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda n: np.arange(n) / SR
filt = lambda x, f, kind, o=2: sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
HOURS = [4 + 3 * (k / 12) ** .6 for k in range(1, 13)]                      # same list as reel.js
NEST = np.cumsum([29, .5, .4, .32, .26, .2, .17, .15]).tolist()             # same list as reel.js


def put(x, t, g=1., pan=0., send=.25, to=None):
    if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)]) * 1.414
    i = round(t * SR); n = min(x.shape[1], N + TAIL - i); to = dry if to is None else to
    to[:, i:i + n] += x[:, :n] * g; wet[:, i:i + n] += x[:, :n] * g * send


def body(x):                                                                # wooden body: a few broad resonances
    return .5 * x + .9 * filt(x, [240, 420], "band", 1) + .7 * filt(x, [800, 1500], "band", 1) + .55 * filt(x, [2300, 3600], "band", 1)


cache = {}
def bow(m, dur, short=True):                                                # small violin section, one bow stroke
    key = (m, round(dur, 3), short, rng.integers(3))
    if key not in cache:
        n = round((dur + .12) * SR); t = T(n); f = hz(m); x = np.zeros(n)
        for c in (-7, 0, 6):
            vib = 0 if short else 5 * np.minimum(1, t / .4) * np.sin(2 * np.pi * (5.3 + .1 * c / 6) * t + rng.random() * 6)
            ph = np.cumsum(f * 2 ** ((c + rng.normal(0, 1.5) + vib) / 1200)) / SR + rng.random()
            x += (ph % 1) * 2 - 1
        x = filt(x, min(9000, 2600 + f * 3), "low", 1); x += .5 * filt(rng.normal(0, 1, n), [1800, 6000], "band") * np.exp(-t / .02)
        e = np.minimum(1, t / (.012 if short else .22)) * np.clip((dur + .1 - t) / .1, 0, 1)
        if short: e *= .35 + .65 * np.exp(-t / .11)
        cache[key] = body(x) * e * .16
    return cache[key]


def section(notes, dur, att=.6, rel=.6, cut=3200, swell=0):                 # sustained strings, wide
    n = round((dur + rel) * SR); t = T(n); out = np.zeros((2, n))
    for m in notes:
        for v in range(6):
            ph = np.cumsum(hz(m) * 2 ** ((rng.normal(0, 7) + 5 * np.sin(2 * np.pi * rng.uniform(4.6, 5.8) * t + rng.random() * 6)) / 1200)) / SR + rng.random()
            a = (rng.uniform(-.8, .8) + 1) * np.pi / 4; s = (ph % 1) * 2 - 1; out[0] += s * np.cos(a); out[1] += s * np.sin(a)
    out = np.stack([body(filt(o, cut, "low", 1)) for o in out]) / len(notes) ** .7 * .09
    return out * np.clip(t / att, 0, 1) ** 1.3 * np.clip((dur + rel - t) / rel, 0, 1) * (1 + swell * (t / dur))


def brass(m, dur, att=.25, power=1.):                                       # brighter the louder it gets
    n = round((dur + .25) * SR); t = T(n); e = np.clip(t / att, 0, 1) ** 1.2 * np.clip((dur + .25 - t) / .25, 0, 1); f = hz(m); x = np.zeros(n)
    for c in (-6, 5):
        ph = 2 * np.pi * np.cumsum(f * 2 ** ((c + 3 * np.sin(2 * np.pi * 4.8 * t)) / 1200)) / SR
        for k in range(1, int(min(22, 7000 / f)) + 1): x += np.sin(k * ph) * e ** (1 + k * .22 / power) * min(1, 5 / k) / k ** .55
    return x * .06


def drum(f0, f1, sweep, d, click=.3, n=None):
    n = round((n or max(.5, d * 6)) * SR); t = T(n); ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t / sweep)) / SR
    return np.tanh(1.7 * np.sin(ph) * np.exp(-t / d)) + click * filt(rng.normal(0, 1, n), 2600, "low") * np.exp(-t / .009)


def boom(g, t, sub=True):
    put(drum(110, 42, .07, .5, .5, 3), t, .42 * g, send=.45); put(drum(170, 78, .05, .28, .5), t, .32 * g, -.25, .5); put(drum(210, 96, .05, .22, .5), t + .012, .24 * g, .3, .5)
    if sub: n = 3 * SR; put(np.sin(2 * np.pi * 36.7 * T(n)) * np.exp(-T(n) / .8) * np.minimum(1, T(n) / .01), t, .13 * g, send=0)


def tick(t, g, hi=True):
    n = round(.09 * SR); e = np.exp(-T(n) / .006); f = 2900 if hi else 2150
    put((np.sin(2 * np.pi * f * T(n)) + .6 * np.sin(2 * np.pi * f * 1.62 * T(n)) + .5 * rng.normal(0, 1, n)) * e, t, .13 * g, .25 if hi else -.25, .35)


def piano(m, d=1.6, bright=1.):
    n = round(3.2 * SR); t = T(n); f = hz(m)
    x = sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) ** .5 * t) * np.exp(-t * (.9 + .5 * k) / d) * bright ** (k - 1) / k ** 1.15 for k in range(1, 9) if f * k < 12000)
    return (x + .15 * filt(rng.normal(0, 1, n), 1800, "low") * np.exp(-t / .012)) * np.minimum(1, t / .002) * np.clip((3.2 - t) / .3, 0, 1) * .22


def sweep_noise(t0, peak, end, g, lo=300, hi=9000, pan=(-.6, .6)):
    n = round((end - t0) * SR); t = T(n); up = peak - t0; e = np.where(t < up, (t / up) ** 2.8, np.exp(-(t - up) / max(.02, (end - peak) * .25)))
    x = rng.normal(0, 1, n); ed = np.geomspace(lo, hi, 9); c = np.minimum(1, t / up) * 7; o = sum(filt(x, [ed[i], ed[i + 1]], "band") * np.exp(-((c - i) / 1.1) ** 2) for i in range(8))
    a = (np.linspace(*pan, n) + 1) * np.pi / 4; o = o * e * np.clip((end - peak - (t - up)) / .02, 0, 1); put(np.stack([o * np.cos(a), o * np.sin(a)]), t0, g, send=.3)


# ---------- harmony: (start, length, bass, chord from low to high)
H = [(0, 4, 38, (62, 65, 69)), (4, 2, 38, (62, 65, 69)), (6, 2, 34, (62, 65, 70)),
     (8, 2, 38, (62, 65, 69)), (10, 2, 34, (62, 65, 70)), (12, 2, 43, (62, 67, 70)), (14, 2, 45, (61, 64, 69)),
     (16, 2, 38, (62, 65, 69)), (18, 2, 41, (60, 65, 69)), (20, 2, 40, (64, 67, 70)),
     (22, 1.5, 41, (65, 68, 72)), (23.5, 1.5, 37, (65, 68, 73)), (25, 2, 46, (65, 70, 73)), (27, 2, 48, (64, 67, 72)),
     (29, 1, 41, (65, 68, 72)), (30, 1, 42, (66, 69, 73)), (31, 1, 43, (67, 70, 74)), (32, 1, 45, (69, 73, 76))]


def chord(t): return next(h for h in reversed(H) if h[0] <= t + 1e-6)
def ladder(ch): return [m + 12 * o for o in range(3) for m in ch]


# ---------- the violin figure, doubling up
FIG8, FIG16 = (0, 2, 1, 4), (0, 2, 1, 3, 2, 4, 3, 5)
FIG24 = (0, 1, 2, 3, 4, 5, 6, 5, 4, 5, 3, 2)
def figure(a, b, step, fig, g, up=0, second=0.):
    k = 0; t = a
    while t < b - 1e-6:
        _, _, _, ch = chord(t); L = ladder(ch); m = L[fig[k % len(fig)]] + up; acc = 1.25 if k % (len(fig) // 2) == 0 else .9
        gg = g(t) if callable(g) else g
        put(bow(m, step * .92), t + (0 if k % len(fig) == 0 else rng.normal(0, .002)), 1.7 * gg * acc, -.35, .35)
        if second and k % 2 == 0: put(bow(m - 12, step * 1.7), t, 1.6 * gg * acc * second, .4, .35)
        k += 1; t += step
ramp = lambda a, b, x, y: (lambda t: x + (y - x) * np.clip((t - a) / (b - a), 0, 1))
figure(4, 8, .25, FIG8, ramp(4, 8, .35, .7))
figure(8, 12, 1 / 6, (0, 2, 3, 4, 3, 2), ramp(8, 12, .65, .8), 0, .5)
figure(12, 20, .125, FIG16, ramp(12, 20, .75, .95), 0, .7)
figure(20, 22, .125, FIG16, ramp(20, 22, .8, 1.05), 12, .8)
figure(22, 29, 1 / 12, FIG24, ramp(22, 29, .85, 1.1), 0, .8)
figure(29, 31, 1 / 12, FIG24, 1.1, 0, .9); figure(31, 33, 1 / 16, FIG16 + (4, 5, 3, 4), ramp(31, 33, 1.05, 1.35), 0, .9)

# ---------- long tones and melody
for a, l, r, ch in H:
    lvl = .28 if a < 4 else .32 if a < 8 else .42 if a < 16 else .55 if a < 22 else .75
    put(section((r + 12, ch[0], ch[1], ch[2]), l, .9 if a < 8 else .15, .5 if a < 32 else .04, 1500 + 90 * a, .15), a, 1.35 * lvl, send=.35, to=duck)
    if a >= 8: put(section((r,), l, .08, .2 if a < 32 else .04, 900), a, .5, send=.1, to=duck)
for t, m, d, g in [(8, 50, 1.9, .5), (10, 46, 1.9, .5), (12, 43, 1.9, .65), (14, 45, 1.8, .75), (16, 50, 1.8, .7), (18, 53, 1.8, .75), (20, 52, 1.8, .9)]:
    put(brass(m, d, .5), t, g, -.1, .4); put(brass(m + 7 if m != 52 else 58, d, .5), t, g * .6, .15, .4)
# horn theme over the fast section
for t, m, d in [(22, 72, .7), (22.75, 68, .7), (23.5, 73, .95), (24.5, 72, .45), (25, 77, 1.2), (26.25, 75, .35), (26.625, 73, .35), (27, 76, 1.45), (28.5, 79, .45),
                (29, 80, .9), (30, 81, .9), (31, 82, .9), (32, 85, .98)]:
    put(brass(m - 12, d, .06, 1.3), t, 1.3, .1, .4); put(section((m,), d, .06, .12, 6000), t, 1.3, send=.4)
for t in np.arange(22, 33, .5): r = chord(t)[2]; put(brass(r if r > 40 else r + 12, .3, .03, 1.4), t, .4, -.1, .25)

# ---------- clock, drums, hits
for t in np.arange(.5, 4, .5): tick(t, .5, t % 1 == 0)
for h in HOURS: tick(h, 1.5); put(drum(330, 180, .02, .05, .3), h, .22, .1, .4)
for t in np.arange(8, 16, .25): tick(t, .55 if t % .5 else .8, t % .5 == 0)
for t in np.arange(16, 33, .25): tick(t, .5, t % .5 == 0)
put(piano(74, 1.2, .8), 2.0, .9, 0, 1.2); put(piano(86, .9, .5), 2.0, .45, 0, 1.2); put(piano(38, 2.4), 2.0, .8, 0, .6)       # the drop
for t, m in ((2.5, 81), (2.75, 77), (3, 74), (3.25, 82), (3.5, 69)): put(piano(m, .9, .5), t, .34, rng.uniform(-.6, .6), 1.1)
boom(.75, 7.0); boom(.45, 8.0, False); boom(.6, 12); boom(.7, 16); boom(.8, 20); boom(1, 22); boom(.9, 25)
for i, t in enumerate(np.arange(16, 20, .5)): put(drum(120, 52, .04, .16, .6), t, .33, 0, .25); put(drum(260, 170, .03, .07, .6), t + .25, .2, .3 * (-1) ** i, .4)
for t in np.arange(12, 16, .5): put(drum(115, 50, .04, .13, .3), t, .22, 0, .15)
for i, t in enumerate(np.arange(22, 29, .25)):
    put(drum(120, 50, .04, .14, .5), t, .32 if i % 2 == 0 else .14, 0, .2)
    for k in (.083, .167): put(drum(240, 150, .03, .05, .5), t + k, .11, .4 * (-1) ** i, .4)
for i, t in enumerate(NEST): boom(.45 + .05 * i, t, False)
t = 31.0; d = .15
while t < 33: put(drum(150, 70, .04, .12, .5), t, .24 + .2 * (t - 31), .4 * np.sin(t * 40), .3); t += d; d = max(.045, d * .94)
for i in range(18): put(piano(86 - 12 * (i % 2) + (0, 2, 5, 7)[i // 6], .5, .6), 25 + i * .125, .16, -.6 + i * .07, .6)     # 18 shops pop up
for a, p, e, g in ((1.2, 2.0, 2.15, .10), (7.3, 7.98, 8.3, .3), (11.3, 11.95, 12.3, .28), (15.4, 15.98, 16.2, .3), (19.4, 20, 20.4, .25), (21.2, 21.97, 22.3, .4), (24.4, 24.98, 25.3, .35), (29.5, 32.98, 33.0, .5)):
    sweep_noise(a, p, e, g)
n = round(4 * SR); tt = T(n)                                                 # endless-feeling rise into the silence
for o in range(6):
    p = (tt / 4 * 1.0 + o) / 6; f = 70 * 2 ** (p * 6); put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * p) ** 2 * (tt / 4) ** 2 * np.clip((4 - tt) / .012, 0, 1), 29, .17, 0, .15)

# ---------- silence 33-34, then home
for x in (dry, wet, duck): i = round(33 * SR); f = round(.012 * SR); x[:, i - f:i] *= np.linspace(1, 0, f); x[:, i:] = 0
CUT = 33.0
wet_a = wet.copy(); wet[:] = 0
tick(33.5, .5)
boom(1.15, 34)
put(piano(26, 3), 34, 1.0, 0, .4); put(piano(38, 3), 34, .8, 0, .4)
for m in (62, 69, 74, 78, 81): put(piano(m, 2.2, .9), 34, .45, (m - 71) / 14, .6)
n = 4 * SR; put(filt(rng.normal(0, 1, n), [3000, 14000], "band") * np.exp(-T(n) / .7) * np.minimum(1, T(n) / .003), 34, .11, 0, .4)
for a, l, r, ch in ((34, 2, 38, (62, 66, 69, 74)), (36, 1, 43, (62, 67, 71, 74)), (37, 1, 45, (61, 64, 69, 76)), (38, 1.3, 38, (62, 66, 69, 78))):
    put(section(ch, l, .03 if a == 34 else .12, .3 if a < 38 else .7, 4200), a, 1.15 if a == 34 else .85, send=.45, to=duck); put(section((r, r + 12), l, .03, .25, 1000), a, .7, send=.15, to=duck)
for m, g in ((50, .9), (57, .8), (62, .8), (66, .7)): put(brass(m, 1.7, .05, 1.4), 34, g, (m - 57) / 20, .45)
for t, m in ((34, 78), (34.75, 81), (35.5, 83), (36, 86), (36.5, 83), (37, 81), (37.5, 76), (38, 78)): put(section((m,), .72 if t < 38 else 1.3, .05, .25, 6500), t, .75, send=.5); put(piano(m, 1.6, .8), t, .5, .1, .7)
fin = [62, 69, 74, 78, 81, 78, 74, 69]
for i in range(32):
    t = 34 + i * .125
    if t < 38: ch = (62, 66, 69) if t < 36 else (62, 67, 71) if t < 37 else (61, 64, 69); put(bow(ladder(ch)[FIG16[i % 8]] + 12, .115), t, .75 - .012 * i, -.35, .4)
for t in np.arange(36, 38, .5): put(drum(115, 50, .04, .13, .3), t, .3, 0, .2)
boom(.4, 38, False)
for i, m in enumerate((62, 69, 74, 78, 86)): put(piano(m, 2.4, .7), 38 + i * .06, .42, -.4 + .2 * i, .8)

# ---------- mix
def reverb(w, length, d, seed):
    r = np.random.default_rng(seed); t = np.arange(round(length * SR)) / SR; o = []
    for c in (0, 1):
        ir = filt(filt(r.normal(0, 1, len(t)), 5200, "low", 1), 220, "high") * np.exp(-t / d); ir[:round(.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum()); o.append(fftconvolve(w[c], ir)[:N + TAIL])
    return np.stack(o)
ra, rb = reverb(wet_a, 2.6, .5, 1), reverb(wet, 3.2, .6, 2)
i = round(CUT * SR); ra[:, i:] *= np.exp(-np.arange(N + TAIL - i) / SR / .16)                    # the room dies quickly: real silence
x = filt(dry + duck + .5 * (ra + rb), 28, "high")[:, :N]
x = x + .5 * filt(x, 1400, "high", 1); t = T(N); x *= np.clip((LEN - t) / 1.3, 0, 1) ** 1.3
x = np.tanh(x / np.sqrt((x ** 2).mean()) * 10 ** (-18.5 / 20) * 1.05)
x *= 10 ** ((float(sys.argv[2]) if len(sys.argv) > 2 else 3) / 20)
g = np.minimum(1, 10 ** (-1.8 / 20) / np.maximum(np.abs(x).max(0), 1e-9)); print("limiter works at most", round(-20 * np.log10(g.min()), 1), "dB")
g = uniform_filter1d(minimum_filter1d(g, round(.05 * SR) | 1), round(.02 * SR) | 1); x *= g
wavfile.write(sys.argv[1], SR, (np.clip(x, -1, 1).T * 32767 + rng.uniform(-.5, .5, (N, 2))).round().astype(np.int16))
