"""Sutro Baths. East vestibule, planted terraces and the spectators' galleries.
The grand flights and gallery framing are a visual reconstruction after
the Billington vestibule view and images of the east stands. Dimensions of
joinery, planting beds and benches are estimates. Coordinates in metres.
"""

from geometry import *
import random

CENTRE = -15.24
FIRST = 13.0
PITCH = 5.5
RUN = 4.5
RISE = 2.645
BASE = 0.42
CORNER = 10.6
IRON = 0x315B52
PATINA = 0x66917D
DEEP = 0x1E3B37
BRASS = 0xC49A54
GILT = 0xE7C781
MILK = 0xEEDCBD
STONE = 0xC8AC86
SHADE = 0x94735C
OAK = 0x9E6139
CEDAR = 0xB37646
WALNUT = 0x633822
WINE = 0x773D31
UMBRA = 0x37281F
SAGE = 0x81978B
CREAM = 0xF9EBCB
FROST = 0xC2D9CC
LEAVES = (0x29503A, 0x42764E, 0x588657, 0x7F9950, 0x386339)
BARK = 0x624536


def height(x):
    """Piecewise linear eye-path baseline. Includes the three intermediate landings."""
    return BASE + RISE * sum(max(0.0, min(1.0, (x - FIRST - PITCH * i) / RUN)) for i in range(4))


def _bar(m, a, b, w, h, tint, mat=0):
    # Constant-width square beam between two points at different elevations.
    x, y, z = a
    u, v, q = b
    l = w * 0.5 / hypot(u - x, v - y)
    dx = (v - y) * l
    dy = (x - u) * l
    f, g = [
        [
            (X + dx, Y + dy, Z - h * 0.5),
            (X - dx, Y - dy, Z - h * 0.5),
            (X - dx, Y - dy, Z + h * 0.5),
            (X + dx, Y + dy, Z + h * 0.5),
        ]
        for X, Y, Z in (a, b)
    ]
    for i in range(4):
        m.face([f[i - 1], f[i], g[i], g[i - 1]], tint, mat)
    m.face(f, tint, mat)
    m.face(g, tint, mat)


def _rect(m, x, y, z, w, h, k, mat=0):
    """Painted or glazed surface on a wall facing west."""
    m.face(
        [(x, y - w / 2, z), (x, y + w / 2, z), (x, y + w / 2, z + h), (x, y - w / 2, z + h)], k, mat
    )


def _side(m, y, x, z, w, h, k, mat=0):
    m.face(
        [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h)], k, mat
    )


def _lathe(m, x, y, z, profile, n=8):
    def ring(r, h):
        return [(x + r * cos(tau * i / n), y + r * sin(tau * i / n), z + h) for i in range(n)]

    a = ring(*profile[0][:2])
    for r, h, col, mat in profile[1:]:
        b = ring(r, h)
        for i in range(n):
            m.face([a[i - 1], a[i], b[i], b[i - 1]], col, mat)
        a = b
    m.face(a, col, mat)


def _palm(m, x, y, z, seed):
    rng = random.Random(seed)
    h = 3.45 + rng.uniform(-0.22, 0.22)
    # A banded tapering trunk with a bulbous crown.
    profile = [(0.21, 0)]
    for j in range(8):
        r = 0.156 - 0.005 * j
        profile.extend(
            [(r, h * (j + 0.74) / 8, BARK, 7), (r + 0.022, h * (j + 1) / 8, 0x926C45, 7)]
        )
    profile.extend([(0.203, h + 0.21, 0x6C6438, 7), (0.146, h + 0.41, LEAVES[0], 0)])
    _lathe(m, x, y, z, profile)
    for i in range(18):
        a = i * 2.39996323 + rng.uniform(-0.13, 0.13)
        d = cos(a), sin(a)
        l = (2.15 - 0.059 * i) * rng.uniform(0.91, 1.08)
        peak = 0.6 + i * 0.055
        drop = 1.85 - i * 0.088
        start = z + h + 0.2

        def leaf(t, w=0, bend=0):
            return (
                x + l * t * d[0] - w * d[1],
                y + l * t * d[1] + w * d[0],
                start + peak * 1.8 * t - drop * 1.57 * t * t - bend,
            )

        # A folded midrib and alternating paired pinnae.
        tone = rng.choice(LEAVES)
        for j in range(7):
            t0 = j / 7
            t1 = (j + 1) / 7
            m.face([leaf(t0, -0.02), leaf(t0, 0.02), leaf(t1, 0.016), leaf(t1, -0.016)], 0x849045)
            for s in [-1, 1]:
                u = t0 + 0.026
                wid = 0.024 + 0.239 * sin(pi * (u + 0.055)) ** 0.64
                end = min(1.064, u + 0.16)
                m.face(
                    [
                        leaf(u),
                        leaf(u + 0.14),
                        leaf(end + 0.075, s * wid * 0.78, wid * 0.91),
                        leaf(end, s * wid, wid * 0.64),
                    ],
                    tone if j % 3 else LEAVES[(i + j) % 5],
                )
        m.face([leaf(0.94, -0.068), leaf(0.94, 0.068), leaf(1.11, 0, 0.139)], tone)


def _fern(m, x, y, z, size, rng):
    for i in range(9):
        a = i * 2.39996 + rng.uniform(-0.35, 0.35)
        l = size * rng.uniform(0.48, 1.0) * (1 - i * 0.063)
        r = size * rng.uniform(0.55, 0.86)

        def p(t, w=0):
            return (
                x + cos(a) * l * t - sin(a) * w,
                y + sin(a) * l * t + cos(a) * w,
                z + r * (t * (2.11 + 0.05 * i) - t * t * 1.65),
            )

        k = rng.choice(LEAVES)
        m.face([p(0), p(0.5, size * 0.097), p(1.08), p(0.49, -size * 0.104)], k)


def _garden(m):
    rng = random.Random(1896)
    for s in (-1, 1):
        mid = CENTRE + s * 4.94
        for i in range(4):
            start = FIRST + i * PITCH
            end = start + PITCH if i < 3 else 35.88
            w = end - start
            top = BASE + RISE * i + 0.95
            # Terraced masonry beds, pale stone coping and dark loam.
            m.box(((start + end) / 2, mid, (top + BASE) / 2), (w, 4.31, top - BASE), STONE)
            m.box(((start + end) / 2, mid, top + 0.057), (w - 0.14, 4.12, 0.115), 0x483525)
            for sy in (-1, 1):
                m.box(((start + end) / 2, mid + sy * 2.15, top + 0.12), (w, 0.18, 0.29), MILK)
            m.box((start + 0.083, mid, top + 0.088), (0.197, 4.45, 0.31), MILK)
            m.box((start - 0.033, mid, top - 0.06), (0.068, 4.42, 0.075), SHADE)
            for ix in range(4):
                for iy in range(3):
                    x = start + 0.68 + ix * 1.25 + rng.uniform(-0.21, 0.22)
                    y = mid + (iy - 1) * 1.24 + rng.uniform(-0.18, 0.18)
                    _fern(m, x, y, top + 0.11, rng.uniform(0.78, 1.43), rng)
            if i == 1:
                _palm(m, start + 1.26, mid, top + 0.09, 243 + s)
            for side in [-1, 1]:
                x = start + 4.23
                y = mid + side * 0.98
                _fern(m, x, y, top + 0.08, 1.79, rng)


def _newel(m, x, y, z, lamp):
    m.box((x, y, z + 0.39), (0.45, 0.45, 1.01), STONE)
    m.box((x, y, z + 0.105), (0.568, 0.56, 0.25), MILK)
    m.box((x, y, z + 0.852), (0.544, 0.54, 0.106), MILK)
    m.box((x, y, z + 0.942), (0.59, 0.59, 0.088), CREAM)
    _lathe(
        m,
        x,
        y,
        z,
        [
            (0.134, 0.986),
            (0.126, 1.033, BRASS, 1),
            (0.079, 1.105, IRON, 1),
            (0.136, 1.141, BRASS, 1),
        ],
    )
    if lamp:
        m.ball((x, y, z + 1.296), (0.184, 0.184, 0.21), 0xFFE6A7, 8, 3)
        m.rod((x, y, z + 1.491), (x, y, z + 1.55), 0.063, BRASS, 6, 1)
    else:
        m.ball((x, y, z + 1.21), (0.118, 0.118, 0.12), GILT, 6, 1)


def _stair(m):
    # Sixty-four risers. Each tread includes its moulded lip and a bronze wear strip.
    for j in range(4):
        start = FIRST + j * PITCH
        z = BASE + j * RISE
        end = start + RUN
        stop = start + PITCH if j < 3 else 36.0
        for k in range(16):
            x = start + RUN * k / 16
            u = x + RUN / 16
            h = z + RISE * k / 16
            v = h + RISE / 16

            def span(a, b, tint, mat=0):
                m.face(
                    [
                        (a[0], CENTRE - 2.52, a[1]),
                        (a[0], CENTRE + 2.52, a[1]),
                        (b[0], CENTRE + 2.52, b[1]),
                        (b[0], CENTRE - 2.52, b[1]),
                    ],
                    tint,
                    mat,
                )

            span((x, h), (x, v - 0.034), STONE)
            span((x - 0.012, v - 0.034), (x - 0.012, v), CREAM)
            span((x - 0.012, v), (x + 0.025, v), BRASS, 1)
            span((x + 0.025, v), (u, v), CREAM if k % 2 else MILK)
            span((x, v - 0.034), (x - 0.012, v - 0.034), STONE)
        m.box(
            ((end + stop) * 0.5, CENTRE, (BASE + z + RISE) * 0.5),
            (stop - end, 5.26, z + RISE - BASE),
            MILK,
        )
        for s in (-1, 1):
            y = CENTRE + s * 2.611
            for a, b, h, q in [(start, end, z, z + RISE), (end, stop, z + RISE, z + RISE)]:
                for d, col in [(-0.2, STONE), (0.2, SHADE)]:
                    y0 = y + s * d
                    m.face(
                        [(a, y0, BASE), (b, y0, BASE), (b, y0, q + 0.68), (a, y0, h + 0.68)], col
                    )
                _bar(m, (a, y, h + 0.645), (b, y, q + 0.645), 0.455, 0.201, MILK)
                _bar(m, (a, y, h + 0.756), (b, y, q + 0.756), 0.381, 0.055, CREAM)
                _bar(m, (a, y, h + 0.813), (b, y, q + 0.813), 0.145, 0.083, OAK, 7)
                _bar(
                    m,
                    (a, y - s * 0.223, h + 0.462),
                    (b, y - s * 0.223, q + 0.462),
                    0.026,
                    0.057,
                    BRASS,
                    1,
                )
            _newel(m, start, y, z, j == 0)
            _newel(m, end, y, z + RISE, j == 3)


def _wings(m):
    # Symmetric dressing-room wings flank the stair. Sash windows, string courses
    # and scalloped garlands follow the framing in the Billington photograph.
    for s in (-1, 1):
        y = CENTRE + s * 7.22
        m.box((24.5, CENTRE + s * 8.91, 6.37), (23, 3.38, 11.9), 0x997A5B, 0, 7)
        for j in range(4):
            z = 0.45 + 3.005 * j
            for delta, height, width, col in [
                (0, 0.21, 0.23, MILK),
                (0.235, 0.075, 0.27, BRASS),
                (0.393, 0.24, 0.149, OAK),
            ]:
                m.box(
                    (24.5, y - s * 0.067, z + delta),
                    (23, width, height),
                    col,
                    0,
                    7 if col == OAK else 0,
                )
            for k in range(8):
                x = 14.42 + k * 2.875
                if height_of_bed(x) > z + 2.51:
                    continue
                u = z + 0.74

                def f(d, a, b, w, h, col, mat=0):
                    _side(m, y - s * d, x + a, u + b, w, h, col, mat)

                f(0.03, 0, 0, 1.61, 2.03, UMBRA)
                f(0.04, 0, 0.07, 1.42, 1.87, SAGE, 5)
                f(0.054, 0, 0.08, 1.39, 0.69, WALNUT, 7)
                f(0.068, 0, 0.73, 1.49, 0.086, CREAM)
                f(0.068, 0, 1.29, 1.49, 0.048, MILK)
                for dx in (-0.72, -0.237, 0.237, 0.72):
                    f(0.079, dx, 0.79, 0.046, 1.14, MILK)
                m.box((x, y - s * 0.104, u - 0.015), (1.78, 0.23, 0.131), MILK)
                if j >= 2:
                    for i in range(7):

                        def a(v):
                            return (
                                x - 1.26 + v * 2.52,
                                y - s * 0.163,
                                z + 0.467 - 0.296 * sin(pi * v),
                            )

                        p, q = a(i / 7), a((i + 1) / 7)
                        m.face([p, q, (q[0], q[1], q[2] - 0.081), (p[0], p[1], p[2] - 0.081)], GILT)
                    m.ball((x - 1.26, y - s * 0.168, z + 0.462), (0.107, 0.061, 0.105), GILT, 4, 1)
        for k in range(5):
            x = 13.18 + 5.654 * k
            m.box((x, y - s * 0.14, 6.45), (0.235, 0.211, 11.92), WALNUT, 0, 7)
            m.box((x, y - s * 0.27, 6.45), (0.112, 0.045, 11.92), BRASS, 0, 1)
        m.box((24.5, CENTRE + s * 8.91, 12.42), (23, 3.38, 0.22), STONE)
        m.box((24.5, y - s * 0.113, 12.48), (23, 0.41, 0.14), MILK)
        # West-facing panelled ends with cast-iron upper balustrades.
        for j in range(4):
            z = 0.42 + j * 3
            mid = CENTRE + 8.91 * s
            _rect(m, 12.984, mid, z + 0.23, 2.81, 2.51, WALNUT, 7)
            _rect(m, 12.974, mid, z + 0.38, 2.54, 2.23, SAGE, 5)
            m.box((12.925, mid, z + 0.145), (0.253, 3.38, 0.236), MILK)
            m.box((12.897, mid, z + 1.15), (0.115, 3.38, 0.135), BRASS, 0, 1)
            for k in range(-7, 8):
                _rect(m, 12.894, mid + k * 0.19, z + 0.241, 0.048, 0.91, IRON)
            for k in (-1, 0, 1):
                m.box((12.937, mid + k * 1.42, z + 1.548), (0.15, 0.091, 2.81), PATINA, 0, 7)


def height_of_bed(x):
    return BASE + RISE * min(3, max(0, int((x - FIRST) / PITCH))) + 0.95


def _rail(m, x, y0, y1, z):
    # Slim crossed slats, with separate posts and a polished timber cap.
    runs = max(1, round((y1 - y0) / 2.8))
    width = (y1 - y0) / runs
    for h, w, d, col, mat in [
        (0.115, 0.104, 0.126, IRON, 1),
        (0.982, 0.117, 0.116, IRON, 1),
        (1.073, 0.156, 0.081, OAK, 7),
        (0.88, 0.053, 0.043, BRASS, 1),
    ]:
        m.box((x, (y0 + y1) / 2, z + h), (w, y1 - y0, d), col, 0, mat)
    for i in range(runs + 1):
        y = y0 + width * i
        m.box((x, y, z + 0.561), (0.135, 0.134, 1.146), IRON, 0, 1)
        m.box((x, y, z + 1.13), (0.165, 0.163, 0.076), BRASS, 0, 1)
        if i == runs:
            break
        for k in range(1, 15):
            Y = y + k * width / 15
            _rect(m, x, Y, z + 0.16, 0.038, 0.806, DEEP)
            _side(m, Y, x, z + 0.16, 0.038, 0.806, IRON)


def _stands(m, a, b, bays):
    # Dressing cubicles open onto the lower promenade.
    y = (a + b) * 0.5
    run = b - a
    m.box((25.74, y, 1.811), (20.47, run, 2.776), 0xAC8860, 0, 7)
    m.box((24.34, y, 3.343), (22.99, run, 0.288), OAK, 0, 7)
    m.box((12.887, y, 3.169), (0.198, run, 0.221), STONE)
    m.box((12.845, y, 3.403), (0.251, run, 0.089), CREAM)
    n = round(run / 1.78)
    for j in range(n):
        Y = a + (j + 0.5) * run / n
        _rect(m, 15.48, Y, 0.48, 1.43, 2.48, WALNUT, 7)
        _rect(m, 15.46, Y, 0.54, 1.24, 2.34, CREAM)
        _rect(m, 15.44, Y, 0.65, 1.01, 1.32, STONE)
        _rect(m, 15.44, Y, 2.14, 1.01, 0.52, SAGE, 5)
        _rect(m, 15.427, Y, 2.36, 1.04, 0.038, MILK)
        m.box((15.394, Y + 0.471, 1.53), (0.082, 0.119, 0.085), BRASS, 0, 1)
        m.box((15.404, Y, 2.994), (0.156, 1.536, 0.107), IRON)
        if j % 3 == 0:
            m.box((13.55, Y, 1.81), (0.159, 0.152, 2.776), IRON, 0, 1)
            m.box((13.55, Y, 2.946), (0.253, 0.253, 0.311), PATINA, 0, 1)
    _rail(m, 13.0, a + 0.12, b - 0.12, 3.491)
    _rail(m, 23.82, a + 0.12, b - 0.12, 8.001)
    for level in range(2):
        x0 = 15.57 + 10.59 * level
        z0 = 3.49 + 4.51 * level
        if level:
            m.box((29.853, y, 7.399), (12.26, run, 1.198), WALNUT, 0, 7)
            m.box((23.706, y, 7.882), (0.138, run, 0.158), MILK)
            m.box((23.681, y, 7.458), (0.15, run, 0.17), OAK, 0, 7)
        for row in range(9):
            x = x0 + row * 0.91
            z = z0 + row * 0.415
            # Raked timber deck, continuous seats broken by narrow stair aisles.
            m.box((x + 0.459, y, (z + z0 + 0.02) * 0.5), (0.919, run, z - z0 + 0.045), WALNUT, 0, 7)
            for j in range(bays):
                w = run / bays
                Y = a + (j + 0.5) * w
                tint = (CEDAR, OAK, 0xB27A50)[(row + j) % 3]
                m.box((x + 0.41, Y, z + 0.374), (0.47, w - 1.26, 0.102), tint, 0, 7)
                m.box((x + 0.648, Y, z + 0.521), (0.074, w - 1.26, 0.479), OAK, 0, 7)
                m.box((x + 0.64, Y, z + 0.768), (0.129, w - 1.255, 0.061), STONE)
                # Uprights and half-risers visible from the aisles.
                for sign in (-1, 1):
                    m.box(
                        (x + 0.43, Y + sign * (w * 0.5 - 0.773), z + 0.193),
                        (0.291, 0.12, 0.329),
                        IRON,
                        0,
                        1,
                    )
                if j and row != 8:
                    m.box((x + 0.69, Y - 0.5 * w, z + 0.131), (0.456, 1.214, 0.206), CEDAR, 0, 7)
        if level:
            m.box((35.157, y, 9.685), (1.678, run, 3.401), OAK, 0, 7)
        else:
            m.box((23.91, y, 5.168), (0.43, run, 3.393), OAK, 0, 7)
        for j in range(1, bays):
            Y = a + run * j / bays - 0.571
            _bar(m, (x0, Y, z0 + 0.78), (x0 + 8.19, Y, z0 + 4.515), 0.071, 0.087, BRASS, 1)
            for k in range(5):
                m.box((x0 + k * 1.82, Y, z0 + 0.4 + k * 0.83), (0.071, 0.071, 0.81), IRON, 0, 1)


def build(m):
    _stair(m)
    _garden(m)
    _wings(m)
    _stands(m, -51.26, CENTRE - CORNER, 2)
    _stands(m, CENTRE + CORNER, 51.26, 4)
