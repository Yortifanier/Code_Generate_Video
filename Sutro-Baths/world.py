"""Sutro Baths camera path, including one matched cut between eras."""

from geometry import *
from pathlib import Path

sun = (-0.82, -0.485, 0.782)
span = 104.0
historic = True


def fixed(after=False):
    with np.load(Path(__file__).with_name("baths.npz")) as a:
        p = "after" if after else "hall"
        return a[p + "V"], a[p + "I"]


def exposure(night):
    return 1.07


def ease(t):
    x = min(max(0, t), 1)
    return x * x * (3 - 2 * x)


cuts = [0, 12, 24, 32, 40, 52, 62, 72, 79, 86, 92, 96, 104, 113, 122, 132, 140, 144, 156, 166, 180]
change = 156


def camera(t):
    k = next((i for i, end in enumerate(cuts[1:]) if t < end), len(cuts) - 2)
    w = (t - cuts[k]) / (cuts[k + 1] - cuts[k])
    v = 0.55 * w + 0.45 * ease(w)

    def mix(a, b):
        return np.array(a) * (1 - v) + np.array(b) * v

    aperture = 0.55
    f = 46
    focus = None
    if k == 0:
        e = mix((-190, 48, 8), (-130, 97, 44))
        a = mix((-20, -46, 7), (-3, -3, 8))
        f = 46
    elif k == 1:
        e = mix((-67, 142, 41), (4, 104, 46))
        a = mix((11, 0, 5), (-6, -37, 8))
        f = 46
    elif k == 2:
        e = mix((41, -15.24, 12.86), (28, -15.24, 10.31))
        a = mix((6, -15.24, 5), (2, -15.24, 3))
        f = 55
    elif k == 3:
        e = mix((7.9, -16.45, 1.27), (12.6, -15.24, 3.25))
        a = mix((20, -15.24, 5.6), (33, -15.24, 13.37))
        f = 55
    elif k == 4:
        e = mix((25, -15.24, 9.32), (13.85, -14.9, 5.89))
        a = mix((-8, -9.32, 3.23), (-6, 6, 3.73))
        f = 64
    elif k == 5:
        e = mix((-22, 39, 3.86), (-23.5, 5.66, 1.16))
        a = mix((-26, -41, 7), (-18, -36, 4.7))
        f = 54
    elif k == 6:
        e = mix((-29, -21, 1.3), (-26, 1, 4))
        a = mix((-31, -2, 5.6), (-18, 20, 12.31))
        f = 62
    elif k == 7:
        e = mix((-25.21, 15, 3.4), (-20.51, 2.11, 1.42))
        a = mix((-17.52, 7, 2.07), (-18.2, -1.4, 2.42))
        f = 42
        aperture = 1.32
    elif k == 8:
        e = mix((-6, -2, 2.82), (2.6, 5.47, 1.74))
        a = mix((8, 4, 2.8), (10, 12.95, 2.73))
        f = 57
    elif k == 9:
        e = mix((-6, 6, 7.62), (-4, 23, 8.51))
        a = mix((4, 17, 0.4), (11, 32, 0.8))
        f = 69
    elif k == 10:
        e = mix((4.1, 35, 0.95), (5.26, 37.53, 1.24))
        a = (7.79, 30.88, 2.57)
        f = 47
        aperture = 1.5
    elif k == 11:
        e = mix((2.1, 28.6, 2.44), (-2.34, 39, 5.05))
        a = (0, 52.2, 8.62)
        f = 34
    elif k == 12:
        e = mix((-2.7, 36, 6.32), (-3.18, 3, 5.96))
        a = mix((13, 20, 4.52), (20, 1.2, 7.9))
        f = 63
    elif k == 13:
        e = mix((1.18, -1.0, 3.89), (4.43, -30, 7.63))
        a = mix((0, -14, 14.57), (-14, -43, 12.6))
        f = 65
    elif k == 14:
        e = mix((-4.21, -40, 8.01), (-2.21, -19, 4.64))
        a = mix((-3, 32, 6.89), (-15, 22, 6.95))
        f = 68
    elif k == 15:
        e = mix((-30, -37, 1.71), (-28, -18, 3.13))
        a = mix((-15, -36, 3.3), (-21, 12, 6.4))
        f = 52
    elif k == 16:
        e = mix((-9.2, -12, 2.83), (-4.2, -12.37, 3.89))
        a = (19, -15.24, 5.1)
        f = 52
    elif k in (17, 18):
        # Reverse the travel just after the date changes, keeping the buildings aligned.
        v = ease(w) if k == 17 else 1 - 0.49 * ease(w)
        e = mix((-86, -117, 44), (-119, -64, 77))
        a = mix((-1, -4, 9), (0, 0, 4))
        f = 52
    else:
        e = mix((-109, 88, 59), (-202, 151, 28))
        a = mix((-13, -21, 4), (-80, -66, 5))
        f = 50
    fade = min(ease(t / 2.2), ease((180 - t) / 4.5), 0.18 + 0.82 * ease(abs(t - change) / 0.94))
    return (
        e,
        a,
        f,
        np.linalg.norm(np.subtract(a, e)) if focus is None else focus,
        aperture,
        0.0,
        fade,
        k,
    )
