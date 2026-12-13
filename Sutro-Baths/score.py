"""Sutro Baths · San Francisco, 1896
An original chamber waltz, with the sound of the Pacific and the glass pool hall.
Every instrument and every sound effect is made mathematically from scratch.
"""

from pathlib import Path
from functools import lru_cache
from time import perf_counter
import numpy as np
from scipy import signal as dsp
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d

# Timeline and acoustic space. Synthesis at 32 kHz, final output at 48 kHz.
R = np.random.default_rng(18960314)
fs = 32000
tau = 2 * np.pi
N = fs * 180
dry = np.zeros((2, N), "f")
hall, plate = np.zeros_like(dry), np.zeros_like(dry)
start = perf_counter()


def times(d):
    return np.arange(round(d * fs), dtype="f") / fs


def shape(t, *points):
    x, y = np.array(points).reshape(-1, 2).T
    return np.interp(t, x, y).astype("f")


def gate(t, a=0.008, b=0.09):
    return (
        np.sin(0.25 * tau * np.minimum(1, t / a)) ** 2
        * np.sin(0.25 * tau * np.minimum(1, (t[-1] - t) / b)) ** 2
    )


def phase(f):
    return (np.cumsum(f, dtype="d") * (tau / fs)).astype("f")


def hz(n):
    if isinstance(n, str):
        n = 12 * (1 + int(n[-1])) + "C D EF G A B".index(n[0]) + ("#" in n) - ("b" in n)
    return 440.0 * 2 ** ((n - 69) / 12.0)


def band(x, lo, hi):
    h = dsp.butter(2, [lo, hi], fs=fs, btype="bandpass", output="sos")
    return dsp.sosfilt(h, x).astype("f")


def noise(t, lo, hi):
    a = band(R.standard_normal(t.size, dtype="f"), lo, hi)
    return a / (a.std() + 1e-9)


def add(at, y, amp, p=0, near=0.16, far=0.15):
    a = round(at * fs)
    b = min(a + y.size, N)
    if b <= 0 or a >= N:
        return
    if not np.isscalar(p):
        p = p[max(0, -a) : b - a]
    y = y[max(0, -a) : b - a]
    a = max(0, a)
    theta = 0.125 * tau * (p + 1.0)
    for k, g in enumerate((np.cos(theta), np.sin(theta))):
        v = y * np.float32(g) * np.float32(amp)
        dry[k, a:b] += v
        if near:
            plate[k, a:b] += v * near
        if far:
            hall[k, a:b] += v * far


def diffuse(bus, d, predelay, seed):
    rng = np.random.default_rng(seed)
    t = times(d)
    for k in range(2):
        x = rng.standard_normal(t.size, dtype="f")
        low = band(x, 90, 600) * np.exp(-6.7 * t / d)
        mid = band(x, 550, 2160) * np.exp(-7.1 * t / d)
        hi = band(x, 2080, 9610) * np.exp(-13 * t / d)
        impulse = (0.92 * low + mid + 0.66 * hi) * gate(t, 0.035 * d, 0.04 * d)
        impulse *= 0.75 / np.linalg.norm(impulse)
        impulse = np.pad(impulse, (round(fs * predelay), 0))
        for i in range(17):
            j = round((predelay + rng.uniform(0.001, 0.112)) * fs)
            impulse[j] += rng.uniform(-0.093, 0.093)
        cross = 0.87 * bus[k] + 0.29 * bus[1 - k]
        dry[k] += dsp.oaconvolve(cross, impulse)[:N]


def wind(a, d, lo, hi, amp, points=None, wet=0.04):
    t = times(d)
    e = gate(t, 0.012, 0.02) * shape(t, *(points or [0, 0, d * 0.41, 1, d, 0]))
    for p in (-0.94, 0.94):
        add(a, noise(t, lo, hi) * e, 0.71 * amp, p, 0.12, wet)


def sea(a, d, amp=1, interval=5.4):
    # Three moving layers: low breaker, then foam and retreating wash.
    i = 0.0
    while i < d:
        w = R.uniform(0.86, 1.27) * interval
        level = amp * R.uniform(0.68, 1.17)
        for f1, f2, dt, peak, g in [
            (58, 263, 0, 0.235, 0.036),
            (245, 1060, 0.14, 0.27, 0.026),
            (940, 6380, 0.43, 0.41, 0.017),
        ]:
            dur = min(w * 1.54, d - i - dt)
            if dur < 0.08:
                continue
            pts = [
                0,
                0,
                dur * peak * 0.65,
                0.36,
                dur * peak,
                1,
                dur * 0.61,
                0.43,
                dur * 0.84,
                0.29,
                dur,
                0,
            ]
            wind(a + i + dt, dur, f1, f2, g * level, pts, 0.09)
        i += w * 0.83


def finish(path, automation, output_gain):
    diffuse(plate, 1.43, 0.013, 162)
    diffuse(hall, 4.13, 0.064, 831)
    t = times(180)
    x = band(dry, 26, 14600)
    x *= gate(t, 0.41, 2.65) * shape(t, *automation) * output_gain
    # Stereo linked look-ahead gain, with a soft knee for brief transients.
    peak = maximum_filter1d(np.abs(x).max(axis=0), round(0.036 * fs))
    g = 1 / np.maximum(1.0, peak / 0.808)
    smooth = dsp.butter(1, 39, fs=fs, output="sos")
    x *= dsp.sosfilt(smooth, g)
    x /= np.power(1 + (x / 0.96) ** 6, 1 / 6)
    x = dsp.resample_poly(x, 3, 2, axis=1)
    pcm = np.clip(x * 32767.0, -31600, 31600).T.astype("<i2")
    wavfile.write(str(path), 48000, pcm)
    print(path.name, pcm.shape, round(perf_counter() - start, 2), "seconds", flush=True)


# The pit ensemble. Measurements are seconds, pitches use scientific notation.
def up(n, k=1):
    return n[:-1] + str(int(n[-1]) + k)


@lru_cache(144)
def walnut(n, muted=False):
    """A light upright piano, with slightly stretched partials and unisons."""
    f = hz(n)
    t = times(4.21 if f < 295 else 3.68)
    q = tau * f * (t + 0.00014 * (1 - np.exp(-32 * t)))
    x = np.zeros_like(t)
    for h, g in enumerate(
        [0.82, 0.57, 0.31, 0.156, 0.125, 0.072, 0.046, 0.032, 0.025, 0.014, 0.008], 1
    ):
        p = h * (1 + 0.000096 * h * h) * q
        z = (
            np.sin(p + 0.2 * h)
            + 0.62 * np.sin(p * 0.99823 + 0.12 * h)
            + 0.43 * np.sin(p * 1.0017 + 0.1 * h)
        )
        level = g * ((0.78 if muted else 0.96) ** (h - 1))
        x += level * z * np.exp(-t * (0.648 + 0.236 * h**1.25 + 0.00078 * f))
    short = times(0.14)
    x[: short.size] += (noise(short, 303, 1122) * 0.22 + noise(short, 1740, 3910) * 0.11) * np.exp(
        -73 * short
    )
    return x * gate(t, 0.005, 0.44) * 0.57


def key(a, n, amp=0.127, pan=-0.23, muted=False):
    z = walnut(n, muted)
    add(a, z, amp, pan, 0.38, 0.168)
    add(a + 0.016, z, amp * 0.106, -pan * 0.9, 0.31, 0.13)


def arpeggio(a, notes, amp=0.116, delay=0.062, soft=True):
    for j, n in enumerate(notes.split()):
        key(a + j * delay + R.uniform(-0.011, 0.013), n, amp * 0.938**j, -0.39 + 0.071 * j, soft)


def pizz(a, n, amp=0.14, pan=0.31):
    # Bridge and fingerboard modes decaying against one another.
    t = times(0.98)
    f = hz(n)
    q = tau * f * (t + 0.00033 * (1 - np.exp(-51 * t)))
    v = np.zeros_like(t)
    x0 = R.uniform(0.144, 0.237)
    for h in range(1, 12):
        g = np.sin(np.pi * x0 * h) / (h**1.18)
        v += (
            g
            * np.sin(q * h * (1.0 + 0.000036 * h * h))
            * np.exp(-t * (4.36 + 0.93 * h + 0.00132 * f * h))
        )
    z = times(0.062)
    v[: z.size] += noise(z, 442, 2110) * 0.063 * np.exp(-z * 131)
    add(a, v * gate(t, 0.0013, 0.16), amp, pan, 0.31, 0.17)


def bowed(a, n, d, amp=0.072, pan=0.07, from_n=None, cell=False, soft=False):
    # Independent vibrato and bow pressure for each player, with a slight
    # portamento in the lyrical passages and formants from the wooden body.
    f = hz(n)
    t = times(d)
    prev = hz(from_n) if from_n else f * R.uniform(0.988, 1.004)
    glide = 0.039 if cell else 0.031
    vibr = R.uniform(4.46, 5.4)
    v = R.uniform(-0.25, 0.25)
    breath = 0.61 + 0.39 * np.sin(t * 2.66 + v)
    p = tau * (
        f * t
        + glide * (prev - f) * (1 - np.exp(-t / glide))
        + (0.00018 if cell else 0.000155) * f * np.sin(t * tau * vibr + v) * breath
        + 0.000227 * f * np.sin(4.1 * t + v)
    )
    x = np.zeros_like(t)
    for h in range(1, min(16, int(13000 / f))):
        fr = f * h
        if cell:
            shell = (
                0.75
                + 0.52 * np.exp(-(((fr - 184) / 50) ** 2))
                + 0.31 * np.exp(-(((fr - 673) / 271) ** 2))
            )
        else:
            shell = (
                0.78
                + 0.51 * np.exp(-(((fr - 443) / 141) ** 2))
                + 0.42 * np.exp(-(((fr - 1740) / 520) ** 2))
            )
        color = np.exp(-fr / (2350 if soft else 4220))
        g = shell * color / (h ** (1.34 if soft else 1.14))
        x += np.sin(p * h + 0.13 * h) * g
    x += noise(t, 860, 3480) * (0.013 + 0.037 * np.exp(-20 * t))
    x *= gate(t, min(0.27 if cell else 0.18, d * 0.27), min(0.35, d * 0.37))
    x *= 0.88 + 0.116 * np.cos(t * 3.21 + v) + 0.035 * np.sin(t * 29 + v)
    add(a, x, amp, pan, 0.24, 0.196)


def reed(a, n, d, amp=0.092, pan=0.16, from_n=None):
    f = hz(n)
    t = times(d)
    f0 = hz(from_n) if from_n else f * 0.991
    p = tau * (
        t * f
        + 0.039 * (f0 - f) * (1 - np.exp(-t / 0.039))
        + 0.000085 * f * np.sin(t * 31) * np.minimum(t * 1.82, 1.0)
    )
    # Odd modes dominate below the clarinet break.
    x = np.sin(p) + 0.126 * np.sin(2 * p + 0.32) + 0.337 * np.sin(3 * p) + 0.083 * np.sin(4 * p)
    x += 0.126 * np.sin(5 * p - 0.16) + 0.048 * np.sin(7 * p) + 0.03 * np.sin(9 * p)
    x += noise(t, 1090, 3610) * (0.015 + 0.064 * np.exp(-t * 21))
    x *= gate(t, min(0.136, d * 0.26), min(0.239, d * 0.41)) * (0.91 + 0.085 * np.sin(6.1 * t))
    add(a, x, amp, pan, 0.32, 0.26)


def body(a, n, d, amp=0.119):
    f = hz(n)
    t = times(d)
    q = tau * f * (t + 0.00049 * np.sin(t * 3.2))
    x = (
        np.sin(q)
        + 0.47 * np.sin(q * 2 + 0.16)
        + 0.33 * np.sin(q * 3 - 0.45)
        + 0.142 * np.sin(q * 4)
        + 0.079 * np.sin(q * 5)
    )
    x *= gate(t, min(0.31, d * 0.29), min(0.47, d * 0.44)) * (0.77 + 0.22 * np.cos(t * 1.52))
    add(a, x, amp, -0.074, 0.18, 0.155)


# Shoreline and architectural acoustics ----------------------------------
def gull(a, f, d, amp, pan):
    t = times(d)
    k = shape(t, 0, 0.57, d * 0.21, 0.92, d * 0.33, 1.0, d * 0.51, 0.964, d * 0.77, 0.89, d, 0.59)
    q = phase(f * k * (1 + 0.009 * np.sin(t * taumod()) + 0.003 * np.sin(t * 96)))
    v = np.sin(q) + 0.41 * np.sin(q * 2) + 0.197 * np.sin(q * 3) + 0.096 * np.sin(q * 4)
    v += noise(t, 965, 3963) * 0.073
    add(a, v * gate(t, d * 0.31, d * 0.58), amp, pan, 0.27, 0.41)


def taumod():
    return R.uniform(19, 27) * tau


def whistle(a, f, d, amp):
    t = times(d)
    p = tau * f * (t - 0.0021 * (1 - np.exp(-t / 0.19)) + 0.00044 * np.sin(t * 5.1))
    x = np.sin(p) + 0.288 * np.sin(2 * p) + 0.148 * np.sin(3 * p) + noise(t, 250, 1950) * 0.095
    add(a, x * gate(t, 0.54, 0.89), amp, -0.57, 0.18, 0.52)


def step(a, amp, pan):
    t = times(0.35)
    p = tau * (104 * t + 164 * 0.031 * (1.0 - np.exp(-t / 0.031)))
    x = noise(t, 132, 734) + noise(t, 1290, 3600) * 0.54 + np.sin(p) * 1.18
    y = x * (np.exp(-t * 37) + 0.37 * np.exp(-np.abs(t - 0.081) * 43)) * gate(t, 0.0021, 0.09)
    add(a, y, amp, pan, 0.49, 0.224)
    add(a + 0.084, y, 0.245 * amp, -pan, 0.32, 0.26)


def drip(a, amp, p, hi=1.0, echo=0.36):
    # An air bubble rings at a frequency that rises as it leaves the surface.
    t = times(0.348)
    f = R.uniform(355, 1570) * hi
    q = tau * f * (t - 0.0093 * (1.0 - np.exp(-81 * t)))
    x = (np.sin(q) + 0.18 * np.sin(2 * q)) * np.exp(-t * R.uniform(21.0, 42.0))
    x += noise(t, 1290, 5640) * 0.148 * np.exp(-t * 149)
    z = x * gate(t, 0.0014, 0.12)
    add(a, z, amp, p, 0.32, 0.51)
    add(a + 0.119, z, amp * echo, -p, 0.29, 0.52)
    add(a + 0.248, z, amp * echo**1.8, p * 0.61, 0.27, 0.52)


def splash(a, pan, amp=1):
    # Compression, a spreading sheet and then isolated falling drops.
    t = times(0.91)
    q = tau * (81 * t + 97 * 0.056 * (1 - np.exp(-t / 0.056)))
    impact = np.sin(q) * 0.92 + noise(t, 84, 382) * 1.13 + noise(t, 573, 2490) * 0.46
    add(a, impact * np.exp(-t * 10) * gate(t, 0.008, 0.32), amp * 0.105, pan, 0.35, 0.39)
    for duration, lo, hi, g, delay in [
        (0.57, 240, 1330, 0.068, 0.018),
        (1.38, 1210, 7380, 0.048, 0.073),
        (2.14, 330, 2060, 0.036, 0.176),
    ]:
        z = times(duration)
        v = noise(z, lo, hi)
        h = shape(
            z, 0, 0, duration * 0.132, 1, duration * 0.381, 0.39, duration * 0.72, 0.18, duration, 0
        )
        x = v * gate(z, 0.014, 0.1) * h
        add(a + delay, x, amp * g, pan, 0.28, 0.54)
        add(a + delay + 0.081, x, amp * g * 0.325, -pan, 0.37, 0.31)
    for i in range(62):
        dt = R.random() ** 1.4 * 1.73
        drip(
            a + dt + 0.135,
            R.uniform(0.008, 0.041) * amp * np.exp(-dt * 0.732),
            np.clip(pan + R.uniform(-0.34, 0.34), -0.93, 0.93),
            R.uniform(0.85, 1.61),
            0.23,
        )


def exterior():
    sea(0, 36.6, 1.29, 6.96)
    wind(0, 28, 44, 199, 0.033, [0, 0, 3, 0.7, 8, 1, 14, 0.47, 19, 0.62, 28, 0])
    wind(0, 35, 570, 1900, 0.013, [0, 0, 4, 0.61, 12, 0.27, 17, 0.79, 21, 0.31, 25, 1, 35, 0])
    whistle(2.56, hz("C3"), 3.67, 0.039)
    whistle(5.08, hz("F3"), 2.66, 0.027)
    for a, f, d, g, p in [
        (1.58, 1093, 0.96, 0.054, -0.48),
        (2.77, 894, 0.73, 0.031, -0.27),
        (6.49, 982, 0.89, 0.041, 0.51),
        (7.39, 1107, 0.48, 0.027, 0.43),
        (13.89, 857, 0.84, 0.031, 0.29),
        (14.36, 1190, 0.61, 0.018, -0.59),
        (21.27, 1033, 0.94, 0.04, 0.73),
        (22.33, 921, 0.69, 0.026, 0.63),
        (26.32, 884, 0.78, 0.028, -0.26),
        (27.17, 1088, 0.43, 0.021, -0.37),
    ]:
        gull(a, f, d, g, p)
    # Wood deck under the glazed entry.
    for j in range(23):
        u = j / 22
        step(
            25.14 + u * 13.05 + R.uniform(-0.039, 0.039),
            0.063 * (0.38 + 0.62 * np.sin(np.pi * u)) * (0.84 if j % 2 else 1.0),
            -0.5 + u * 0.9,
        )
    wind(26.0, 13.8, 120, 693, 0.017)
    wind(36.23, 4.93, 331, 2536, 0.021, wet=0.37)


def interior():
    # The early reflections remain audible but the sky and surf have receded.
    for j in range(13):
        a = 37.21 + j * 7.51
        d = R.uniform(9.7, 13.3)
        wind(a, d, 137, 583, 0.017, [0, 0, d * 0.21, 0.65, d * 0.52, 1, d * 0.81, 0.36, d, 0], 0.34)
        wind(
            a + 0.38,
            d,
            743,
            4620,
            0.009,
            [0, 0, d * 0.25, 0.41, d * 0.5, 0.86, d * 0.77, 0.57, d, 0],
            0.4,
        )
    for j in range(258):
        a = R.uniform(39.3, 142.28)
        drip(a, R.uniform(0.012, 0.036), R.uniform(-0.92, 0.92), R.uniform(0.6, 1.67))
    for a, p, g in [
        (41.37, -0.41, 0.69),
        (47.31, 0.34, 0.46),
        (51.47, -0.22, 0.79),
        (58.04, 0.62, 0.46),
        (63.72, -0.62, 0.48),
        (69.41, 0.27, 0.68),
        (75.07, 0.47, 0.98),
        (76.64, -0.31, 0.55),
        (83.06, -0.56, 0.74),
        (89.72, 0.46, 0.41),
        (94.18, -0.27, 0.89),
        (100.25, 0.31, 0.45),
        (108.48, -0.55, 0.44),
        (114.11, 0.54, 0.54),
        (121.32, 0.42, 0.74),
        (127.66, -0.48, 0.68),
        (132.17, 0.39, 0.86),
        (137.73, -0.39, 0.46),
    ]:
        splash(a, p, g)
    # Distant plinks from the far side of the glass vault.
    for i in range(7):
        drip(95.1 + i * 0.89, 0.067 - i * 0.004, -0.53 + 0.15 * i, 0.76, 0.55)
    print("Pacific and glass hall", round(perf_counter() - start, 1), flush=True)


def last_waves():
    sea(139.43, 40.57, 1.39, 7.71)
    wind(
        140,
        40,
        63,
        279,
        0.032,
        [0, 0, 6.0, 0.66, 10, 0.88, 17, 0.39, 25, 0.61, 31, 1, 37, 0.67, 40, 0],
    )
    wind(142, 37.0, 610, 2400, 0.014, [0, 0, 6.0, 0.86, 10, 0.26, 19, 0.43, 31, 0.68, 37, 0])
    whistle(143.64, hz("C3"), 3.91, 0.038)
    for a, f, d, g, p in [
        (145.41, 953, 0.97, 0.041, 0.51),
        (146.31, 1168, 0.63, 0.026, 0.63),
        (153.26, 857, 0.94, 0.032, -0.41),
        (165.47, 1042, 0.86, 0.034, -0.63),
        (166.21, 918, 0.51, 0.021, -0.68),
        (174.16, 1027, 0.82, 0.029, 0.41),
    ]:
        gull(a, f, d, g, p)


# A waltz for the glass palace. The key names are also the bass labels in the
# conductor's part. For each bar, the first note belongs to the double bass,
# followed by the piano's left and right hands, spread around the cello.
CHORD = {
    "F": "F2 C3 F3 A3 C4 F4",
    "F6": "F2 C3 D3 A3 C4 F4",
    "F9": "F2 C3 F3 A3 C4 G4",
    "F/A": "A2 C3 F3 A3 C4 F4",
    "F/C": "C2 C3 F3 A3 C4 F4",
    "F7": "F2 C3 Eb3 A3 C4 F4",
    "Bb": "Bb1 F2 Bb2 D3 F3 D4",
    "Bb6": "Bb1 F2 Bb2 D3 G3 D4",
    "BbM": "Bb1 F2 A2 D3 F3 D4",
    "Bbm": "Bb1 F2 Bb2 Db3 F3 Db4",
    "Bb/D": "D2 Bb2 D3 F3 Bb3 D4",
    "Gm": "G2 D3 G3 Bb3 D4 G4",
    "Gm7": "G2 D3 F3 Bb3 D4 F4",
    "G7/B": "B1 G2 D3 F3 G3 D4",
    "G/B": "B1 G2 B2 D3 G3 D4",
    "C": "C2 G2 C3 E3 G3 C4",
    "Csus": "C2 G2 C3 F3 G3 C4",
    "C7": "C2 G2 Bb2 E3 G3 C4",
    "C/E": "E2 C3 E3 G3 C4 E4",
    "Am": "A2 E3 A3 C4 E4 A4",
    "A7": "A2 E3 G3 C#4 E4 A4",
    "A/C#": "C#2 A2 E3 G3 A3 C#4",
    "Dm": "D2 A2 D3 F3 A3 D4",
    "Dm/C": "C2 A2 D3 F3 A3 D4",
    "Dm7": "D2 A2 C3 F3 A3 D4",
    "D7": "D2 A2 C3 F#3 A3 D4",
    "Eb": "Eb2 Bb2 Eb3 G3 Bb3 D4",
}

# Melody strings group the six eighths of a measure, with '-' indicating
# free space. Consecutive phrase endings and all landings breathe a little.
opening = "F C/E Dm A/C# BbM F/A Gm7 C7".split()
theme = [
    "A4:3 C5 F5:2",
    "E5:4 C5:2",
    "A4:2 D5:3 F5",
    "E5:3 C#5 A4 -",
    "Bb4:3 D5 F5:2",
    "C5:4 A4:2",
    "G4:2 A4 Bb4 D5:2",
    "C5:3 G4:2 -",
]
land = "F C/E Dm7 Am Bb F/A Gm7 C7".split()
answer = [
    "A4:2 C5 F5 G5:2",
    "E5:3 D5 C5:2",
    "D5:3 A4 C5:2",
    "E5:2 C5:2 -:2",
    "D5:2 F5:2 Bb5:2",
    "A5:3 F5 C5:2",
    "D5:3 C5 Bb4:2",
    "G4:3 - C5:2",
]
bridge = "Dm Dm/C BbM A7 Dm D7 Gm C7".split()
bridge_tune = [
    "F4:3 A4 D5:2",
    "C5:2 A4:2 F4:2",
    "D4:2 F4:2 A4:2",
    "G4:3 E4 C#4:2",
    "D4:2 F4:2 A4:2",
    "C5:3 A4 F#4:2",
    "G4:2 Bb4:3 D5",
    "E5:3 C5:2 -",
]
finale = "Bb F/A Gm7 Dm7 BbM Bbm F/C C7".split()
finale_tune = [
    "F5:3 G5 A5 Bb5",
    "A5:4 C5:2",
    "D5:3 Bb4 D5 F5",
    "A5:3 F5 D5:2",
    "D5:2 F5:2 A5:2",
    "Ab5:3 F5 Db5:2",
    "C5:2 A4:2 F4:2",
    "G4:4 C5 -",
]


def notes(s):
    elapsed = 0
    for v in s.split():
        n, _, length = v.partition(":")
        count = int(length or 1)
        if n != "-":
            yield elapsed, count, n
        elapsed += count
    assert elapsed == 6, s


def melody(t0, bar, part, voice, level, octave=0, phrase=0.0):
    old = None
    end = -10
    for i, measure in enumerate(part):
        for pos, length, n in notes(measure):
            n = up(n, octave)
            onset = t0 + bar * (i + pos / 6)
            late = 0.013 * np.sin(i * 1.52 + pos * 0.28) + R.uniform(-0.009, 0.009)
            if pos == 0:
                late -= 0.009
            d = length * (bar / 6)
            g = (level if np.isscalar(level) else level[i]) * (1.0 if not pos else 0.89)
            g *= R.uniform(0.94, 1.06) * (1.0 if length > 1 else 0.86)
            prev = (
                old if old and abs(np.log2(hz(old) / hz(n))) < 0.29 and onset - end < 0.06 else None
            )
            onset += late + phrase
            if voice == "piano":
                key(onset, n, g, -0.13, True)
            elif voice == "reed":
                reed(onset, n, d * (1.0 if length <= 2 else 0.95) + 0.039, g, 0.19, prev)
            elif voice == "pizz":
                pizz(onset, n, g, 0.31)
            else:
                cello = voice == "cello"
                soft = voice != "concert"
                bowed(onset - 0.03, n, d + 0.11, g, -0.34 if cello else 0.32, prev, cello, soft)
            old, end = n, onset + d


def bars(t0, bar, chords, levels, style):
    for j, label in enumerate(chords):
        a = t0 + j * bar
        beat = bar / 3
        g = levels if np.isscalar(levels) else levels[j]
        ns = CHORD[label].split()

        def spot(offset):
            return a + offset * beat + R.uniform(-0.011, 0.011)

        if style == "shore":
            if j % 2 == 0:
                arpeggio(a, " ".join(ns[:4]), 0.068 * g, 0.178)
            else:
                key(a + 0.04, ns[1], 0.071 * g, -0.38, True)
                key(a + 1.2 * beat, ns[3], 0.062 * g, -0.11, True)
            bowed(a - 0.16, ns[2], bar + 0.31, 0.051 * g, -0.4, None, True, True)
            if j in [2, 3, 5, 6]:
                bowed(a + 0.44, ns[4], bar * 0.77, 0.031 * g, 0.44, None, False, True)
        if style == "steps":
            pizz(a, up(ns[0]), 0.146 * g, -0.41)
            if j % 2 == 0:
                key(a, ns[0], 0.067 * g, -0.27, True)
            for p in range(1, 3):
                key(spot(p), ns[3], 0.059 * g, -0.34, True)
                key(
                    spot(p) + 0.027,
                    ns[4 if p == 1 else 5],
                    (0.055 if p == 1 else 0.038) * g,
                    -0.26,
                    True,
                )
        if style in ("hall", "dance", "arc"):
            big = style == "arc"
            flowing = style == "hall"
            if flowing or big:
                body(a - 0.047, ns[0], bar * (1.02 if big else 0.88), 0.081 * g)
                bowed(a - 0.06, ns[2], bar + 0.11, 0.044 * g, -0.38, None, True, True)
                bowed(a + 0.16, ns[4], bar * 0.86, 0.03 * g, 0.53, None, False, True)
            if big:
                bowed(a + 0.055, ns[3], bar * 0.98, 0.041 * g, 0.07, None, False, True)
                # The keyboards move against the sustained strings.
                for step, idx in enumerate(
                    ([0, 1, 3, 4, 5, 3] if j % 2 == 0 else [0, 2, 3, 5, 4, 3])
                ):
                    key(
                        spot(step * 0.5),
                        ns[idx],
                        g * (0.087 if step == 0 else 0.059),
                        -0.24,
                        step != 0,
                    )
                if j % 4 < 3:
                    pizz(spot(1.03), ns[5], 0.111 * g)
            elif flowing:
                key(spot(0), ns[0], 0.08 * g, -0.29, True)
                key(spot(0.54), ns[1], 0.051 * g, -0.29, True)
                for p in [1.0, 1.98]:
                    key(spot(p), ns[3], g * (0.066 if p == 1.0 else 0.048), -0.36, True)
                    key(spot(p) + 0.026, ns[4], g * (0.061 if p == 1.0 else 0.048), -0.24, True)
                    if j % 4 in (0, 2):
                        pizz(spot(p), ns[5], 0.114 * g)
            else:
                pizz(spot(0), up(ns[0]), 0.212 * g, -0.36)
                key(spot(0), ns[0], 0.075 * g, -0.32, True)
                for p in (1, 2):
                    pizz(spot(p), ns[3], g * 0.145, 0.44)
                    pizz(spot(p) + 0.026, ns[4], g * 0.12, 0.25)
                    key(spot(p), ns[5], g * 0.048, -0.19)
                if j % 2 == 0:
                    bowed(a - 0.02, ns[2], bar * 0.89, 0.049 * g, -0.34, None, True, True)


def music():
    # Shore. Two outlines of the tune wander through the breakers.
    bars(6.0, 2.25, opening, [0.83, 0.89, 1.0, 0.95, 1.0, 1.02, 0.89, 0.77], "shore")
    melody(6.0, 2.25, theme, "piano", [0.126, 0.139, 0.14, 0.11, 0.136, 0.129, 0.122, 0.106])
    melody(15.0, 2.25, theme[4:], "reed", 0.04, -1, 0.089)
    # Entrance. The beat is suggested by the plucks, not by the footsteps.
    bars(24.0, 2.0, land, [0.73, 0.72, 0.8, 0.91, 1.0, 0.99, 1.06, 0.89], "steps")
    melody(24.0, 2.0, answer, "cello", [0.058, 0.06, 0.065, 0.056, 0.071, 0.076, 0.067, 0.058], -1)
    for j, n in [(2, "A4"), (3, "C5"), (5, "F5"), (6, "D5"), (7, "G4")]:
        key(25.31 + 2 * j, n, 0.084, -0.14, True)
    # Main pool hall, an unhurried statement and a darker reply in D minor.
    bars(40.0, 2.0, opening, [1.0, 1.02, 0.98, 0.84, 1.04, 1.0, 1.0, 0.88], "hall")
    melody(40.0, 2.0, theme, "reed", [0.105, 0.105, 0.108, 0.092, 0.109, 0.098, 0.102, 0.09])
    melody(
        40.0,
        2.0,
        [
            "F4:6",
            "G4:4 -:2",
            "F4:5 -",
            "E4:5 -",
            "D4:4 F4:2",
            "F4:3 C4:3",
            "Bb3:4 D4:2",
            "E4:4 -:2",
        ],
        "violin",
        0.047,
    )
    bars(56.0, 2.0, bridge, [0.88, 0.86, 0.94, 0.89, 1.0, 0.96, 1.04, 0.93], "hall")
    melody(56.0, 2.0, bridge_tune, "violin", 0.099)
    melody(
        56.0,
        2.0,
        [
            "A3:5 -",
            "A3:3 F3:3",
            "F3:6",
            "G3:4 -:2",
            "A3:4 D4:2",
            "A3:5 -",
            "D4:4 G4:2",
            "G4:3 E4:2 -",
        ],
        "reed",
        0.041,
    )
    # Ripples. A faster dance passes from piano to plucked strings.
    bars(72.0, 1.5, land, [1.0, 1.0, 1.0, 0.86, 1.12, 1.0, 1.0, 0.94], "dance")
    melody(72.0, 1.5, answer, "piano", 0.131)
    melody(72.0, 1.5, answer, "pizz", 0.122, -1, 0.042)
    quick = [
        "Bb Gm7 Dm F7 Bb6 F/C Csus C7".split(),
        [
            "D5:2 F5:2 Bb5 A5",
            "G5:2 F5 D5 Bb4:2",
            "A4 D5 F5 A5 F5 D5",
            "C5:2 A4:2 -:2",
            "Bb4 D5 F5 G5 F5 D5",
            "C5 A4 F4 A4 C5 F5",
            "G5:2 F5:2 D5:2",
            "E5 G5 C5:2 -:2",
        ],
    ]
    bars(84.0, 1.5, quick[0], [0.98, 1.0, 1.05, 0.8, 0.99, 0.93, 0.81, 0.68], "dance")
    melody(84.0, 1.5, quick[1], "reed", 0.074, -1)
    melody(84.0, 1.5, quick[1], "piano", 0.097)
    # Let the pool's reflections fill a break in the music.
    arpeggio(95.94, "F2 C3 A3 F4", 0.063, 0.22)
    bowed(96.0, "F3", 4.18, 0.042, -0.29, None, True, True)
    bowed(99.83, "E3", 4.37, 0.037, -0.29, None, True, True)
    arpeggio(100.17, "C3 G3 E4", 0.065, 0.34)
    # Full strings, then a long pass under the glass roof.
    bars(104.0, 2.25, land, [0.91, 1.0, 1.02, 0.95, 1.06, 1.05, 1.05, 1.02], "arc")
    melody(104.0, 2.25, answer, "concert", [0.084, 0.092, 0.101, 0.08, 0.102, 0.107, 0.096, 0.087])
    melody(104.0, 2.25, answer, "reed", 0.051, -1, 0.026)
    bars(122.0, 2.25, finale, [1.11, 1.07, 1.15, 1.16, 1.12, 0.96, 0.83, 0.69], "arc")
    melody(
        122.0, 2.25, finale_tune, "concert", [0.102, 0.11, 0.113, 0.118, 0.108, 0.108, 0.093, 0.077]
    )
    melody(122.0, 2.25, finale_tune, "cello", 0.079, -2, 0.028)
    melody(
        122.0,
        2.25,
        ["D4:6", "F4:6", "G4:4 Bb4:2", "F4:6", "F4:6", "F4:6", "F4:4 A4:2", "E4:5 -"],
        "reed",
        0.044,
    )
    arpeggio(139.97, "F2 C3 F3 A3 C4", 0.091, 0.073)
    bowed(139.86, "F4", 3.03, 0.061, 0.28, None, False, True)
    # The opening returns as surf covers the foot of the building.
    bars(144.0, 2.5, opening, [0.68, 0.69, 0.85, 0.77, 0.91, 0.86, 0.86, 0.67], "shore")
    melody(144.0, 2.5, theme, "piano", [0.118, 0.113, 0.114, 0.109, 0.127, 0.112, 0.11, 0.091])
    melody(144.0, 2.5, theme, "cello", 0.048, -1, 0.072)
    for a, ch, g in [(164.0, "Bb", 0.081), (166.59, "Bbm", 0.073), (169.31, "F/C", 0.068)]:
        ns = CHORD[ch].split()
        arpeggio(a, " ".join(ns), g, 0.153)
        bowed(a, ns[2], 2.69, 0.046, -0.41, None, True, True)
    for a, n, g in [
        (164.0, "D5", 0.123),
        (165.56, "F5", 0.099),
        (166.62, "Db5", 0.106),
        (168.24, "Bb4", 0.082),
        (169.34, "A4", 0.097),
        (170.99, "C5", 0.078),
        (172.13, "F4", 0.092),
        (173.89, "A4", 0.061),
        (174.43, "F5", 0.048),
    ]:
        key(a, n, g, -0.17, True)
    arpeggio(172.06, "F2 C3 A3 C4", 0.078, 0.223)
    bowed(171.78, "F3", 4.96, 0.047, -0.44, None, True, True)
    print("Chamber ensemble", round(perf_counter() - start, 1), flush=True)


if __name__ == "__main__":
    exterior()
    interior()
    last_waves()
    music()
    finish(
        Path(__file__).with_name("score.wav"),
        [
            0,
            0.96,
            6,
            0.99,
            16,
            0.97,
            24,
            0.95,
            30,
            1.12,
            40,
            0.93,
            56,
            0.94,
            72,
            1.04,
            88,
            1.03,
            96,
            1.0,
            101,
            1.04,
            106,
            0.88,
            122,
            0.93,
            128,
            0.92,
            139,
            0.96,
            144,
            1.0,
            174,
            0.94,
            180,
            0.82,
        ],
        1.77,
    )
