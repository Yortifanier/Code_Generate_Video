"""Pool promenades, rounded fresh-water tank, chutes and apparatus. Metres."""

from geometry import *

DARK = 0x264039
JADE = 0x397366
STONE = 0xD2C2A2
CREAM = 0xF9E8CB
GOLD = 0xC39951
WOOD = 0xA16037
RED = 0xB5492C
Z = 0.42
tanks = [(-7.2, 1.55), (2.7, 10.4), (11.55, 19.25), (20.4, 28.1), (29.25, 43.95)]


def rail(m, a, b, h=0.91):
    def rod(p, q, r):
        m.rod(p, q, r, JADE, 4, 1)

    n = ceil(hypot(a[0] - b[0], a[1] - b[1]) / 2.25)
    for t in np.linspace(0, 1, n + 1):
        p = np.array(a) * (1 - t) + np.array(b) * t
        rod((*p, Z), (*p, Z + h), 0.044)
    for z in [Z + h, Z + h * 0.5]:
        rod((*a, z), (*b, z), 0.038)


def steps(m, x, y, h, dx):
    for d in [-0.32, 0.32]:
        m.rod((x + dx, y + d, 0.2), (x, y + d, h + 0.63), 0.045, CREAM, 5)
    for z in np.arange(0.27, h, 0.31):
        xx = x + dx * (1 - z / h)
        m.rod((xx, y - 0.32, z), (xx, y + 0.32, z), 0.044, GOLD, 5, 1)


def chute(m, x, y, s, h):
    # Polished timber slide, concave run-out, braces and a dipping ladder.
    m.box((x, y, h), (1.7, 1.43, 0.16), JADE)
    for d in [-0.57, 0.57]:
        m.rod((x, y + d, -0.2), (x, y + d, h + 0.93), 0.082, DARK, 6)
        m.rod((x, y + d, 0.24), (x + s * 3.5, y + d, h * 0.51), 0.068, JADE, 5)
        m.rod((x, y + d, h + 0.90), (x + s * 1.16, y + d, h + 0.90), 0.05, GOLD, 5, 1)
        m.rod((x + s * 1.16, y + d, h + 0.90), (x + s * 1.16, y + d, h - 0.4), 0.05, JADE, 5)
    steps(m, x - 0.55 * s, y, h, -s * 0.92)
    prev = None
    for t in np.linspace(0, 1, 14):
        u = t * t * (3.0 - 2 * t)
        X = x + s * (0.37 + 7.0 * t)
        H = 0.31 + (h - 0.21) * (1 - u) + 0.08 * sin(t * tau)
        b = np.array(
            [(X, y + d, H + hh) for d, hh in [(-0.55, 0.19), (-0.46, 0), (0.46, 0), (0.55, 0.19)]]
        )
        if prev is not None:
            for j in range(3):
                m.face([prev[j], prev[j + 1], b[j + 1], b[j]], [RED, 0xDBA063, RED][j], 7)
            for j in [0, 3]:
                m.rod(prev[j], b[j], 0.054, CREAM, 4)
        prev = b


def ring(m, x, y, z, r, life=False):
    for i in range(16):
        a = tau * i / 16
        b = a + tau / 16

        def p(t):
            return x, y + r * cos(t), z + r * sin(t)

        col = (RED if i % 4 == 0 else CREAM) if life else GOLD
        m.rod(p(a), p(b), r * 0.215, col, 4, 1)


def build(m):
    def deck(a, b, c, d, col=STONE):
        m.box(((a + b) / 2, (c + d) / 2, -0.08), (b - a, d - c, 1.0), col, mat=9)

    def lip(a, b):
        m.rod((*a, 0.394), (*b, 0.394), 0.083, CREAM, 4)
        m.rod((*a, 0.178), (*b, 0.178), 0.074, JADE, 4)

    deck(-40, -34.2, -76, 76)
    deck(-34.2, -13.35, -76, -47.6)
    deck(-34.2, -13.35, 44.1, 76)
    deck(-13.35, -10.7, -76, 76)
    deck(10.85, 36, -76, 76)
    deck(-10.7, 10.85, -76, -20.64)
    deck(-10.7, 3.42, -20.64, -9.84)
    deck(10.62, 10.85, -20.64, -9.84)
    deck(-10.7, 10.85, -9.84, -7.2)
    deck(-10.7, 10.85, 43.95, 76)
    for x in [-34.2, -13.35]:
        lip((x, -47.6), (x, 44.1))
    for y in [-47.6, 44.1]:
        lip((-34.2, y), (-13.35, y))
    for j, (y0, y1) in enumerate(tanks):
        if j:
            deck(-10.7, 10.85, tanks[j - 1][1], y0)
        lip((-10.7, y0), (-10.7, y1))
        for y in [y0, y1]:
            lip((-10.7, y), (10.85, y))
        lip((10.85, y0), (10.85, y1))
        if j in [1, 2, 3]:
            yc = (y0 + y1) / 2
            deck(10.1, 10.85, yc - 1.72, yc + 1.72)
            steps(m, 10.08, yc, 1.05, -0.53)
        if j == 4:
            m.face([(10.85, y1, 0.42), (7.5, y1, 0.42), (10.85, y1 - 3.35, 0.42)], STONE, 9)
            lip((7.5, y1), (10.85, y1 - 3.35))
        rail(m, (-10.73, y1 + 0.12), (10.78, y1 + 0.12))
        if j == 0:
            rail(m, (-10.73, y0 - 0.14), (10.78, y0 - 0.14))
        chute(m, 9.55, y0 + 1.62, -1, 3.38 + 0.58 * (j % 3))
    for y in [-34.9, 20.2]:
        chute(m, -13.62, y, -1, 4.45)
    for y in [-41, -26, -11, 5, 33]:
        m.box((-14.19, y, 1.13), (5.8, 0.78, 0.142), WOOD, mat=7)
        m.box((-13.25, y, 0.74), (0.88, 0.7, 0.72), JADE)
        m.box((-16.77, y, 1.2), (0.14, 0.8, 0.068), CREAM)
        steps(m, -13.39, y + 0.81, 1.06, -0.53)
        ring(m, -12.45, y + 1.28, 1.42, 0.39, True)
        m.box((-12.29, y + 1.28, 1.13), (0.15, 0.12, 1.47), JADE)
    # Rounded corners of the independent plunge at the stair foot.
    rim = []
    for a in range(4):
        cx = 7.02 + copysign(2.05, cos((a + 0.5) * pi / 2))
        cy = -15.24 + copysign(3.85, sin((a + 0.5) * pi / 2))
        corner = (7.02 + copysign(3.60, cx - 7.02), -15.24 + copysign(5.40, cy + 15.24), Z)
        pts = [
            (cx + 1.55 * cos(q), cy + 1.55 * sin(q))
            for q in np.linspace(a * pi / 2, (a + 1) * pi / 2, 8)
        ]
        for p, q in zip(pts, pts[1:]):
            m.face([(*p, Z), corner, (*q, Z)], STONE, 9)
        rim.extend(pts)
    for j, p in enumerate(rim):
        lip(rim[j - 1], p)
    steps(m, 10.73, -15.24, 1.21, -0.71)
    for y in [-25, -19.27, -8.25, 44.62]:
        rail(m, (-10.4, y), (1.42, y))
    for i in range(15):
        y = -26 + 3.6 * i
        for x in [-18.4, -17.52]:
            z = 2.15 + 0.51 * cos(1.5 * i)
            m.rod((x, y, 13.95), (x, y, z + 0.163), 0.025, 0x927349, 4)
            ring(m, x, y, z, 0.177)
