"""The rocks of Naiad Cove at the time of the second Cliff House.

The edge of the cove and the distant headlands are scenic approximations.
Point Lobos is north. The polygonal towers and lantern of the 1896 hotel
are based on the silhouette in WNP 15.280, looking south from the point.
"""

from geometry import *
import random


def blend(a, b, k):
    k = min(1, max(0, k))
    return sum(round((a >> i & 255) * (1 - k) + (b >> i & 255) * k) << i for i in (16, 8, 0))


def rise(x):
    t = max(0, min(1, x))
    return t * t * (3 - 2 * t)


def shore(y):
    """Line of the headlands, excluding the manmade edge of the Baths."""
    if y < 0:
        return (
            -17
            - 45 * exp(-(((y + 133) / 55) ** 2))
            + 128 * rise((-y - 194) / 232)
            + 4 * sin(y * 0.18)
            + 3 * sin(y * 0.71)
        )
    return (
        -32
        - 60 * exp(-(((y - 145) / 32) ** 2))
        - 44 * exp(-(((y - 278) / 47) ** 2))
        + 77 * rise((y - 246) / 154)
        + 4 * cos(y * 0.16)
        + 3 * sin(y * 0.41)
    )


def elevation(x, y):
    a = abs(y)
    r = x - shore(y)
    # The eastern approach lies on a level bench over the main hall.
    if x >= 36:
        u = rise((x - 62) / 121)
        h = 10.51 + u * (
            36 + 9 * sin(y * 0.021) + 6 * cos(x * 0.027) + 7.3 * sin(x * 0.01 + y * 0.05)
        )
        h += min(1, max(0, (x - 62) / 22)) * (
            0.12 * min(88, x - 62) + 1.6 * sin(x * 0.16 + y * 0.12) + 1.1 * sin(x * 0.19 - y * 0.21)
        )
        h += rise((a - 76) / 75) * (13 + 5 * sin(y * 0.12 + x * 0.066))
        h += rise((x - 195) / 133) * (21 * cos(y * 0.032) + 12 * sin(x * 0.045))
        return min(h, (-5 + r * 0.92)) if a > 215 else h
    if a <= 76:
        return -0.82
    q = rise((a - 76) / 46)
    grain = (
        2.6 * sin(0.19 * x + 0.051 * y)
        + 2.13 * cos(0.12 * y + 0.07 * x)
        + 1.1 * sin(0.617 * y + 0.24 * x)
    )
    if y > 0:
        # An indentation for the former aquarium/settling pond.
        d = hypot((x + 9) / 26.5, (y - 96) / 16)
        h = 1.1 + q * (16.3 + 10 * exp(-(((x + 47) / 32) ** 2)) + grain)
        if d < 1.5:
            h = min(h, 1.55 + 11 * (d - 1.14))
        h += rise((y - 142) / 44) * (10 + 8 * cos(0.05 * y) + 0.07 * x)
    else:
        h = 1.62 + q * (18 + grain)
        # Rock shelf just underneath the hotel.
        f = max(abs((x + 18) / 32), abs((y + 143) / 24))
        h += (20.2 - h) * rise((1.2 - f) * 5)
        h -= rise((-y - 167) / 88) * 14
    h = min(h, -3.35 + 1.45 * r + grain * 0.49)
    h += rise((x - 23) / 13) * (elevation(36, y) - h)
    return h


def ground(m, rng):
    xs = [
        -131,
        -108,
        -94,
        -82,
        -71,
        -64,
        -58,
        -53,
        -48,
        -43,
        -38,
        -34,
        -29,
        -23,
        -17,
        -10,
        -4,
        2,
        9,
        15,
        21,
        27,
        32,
        36,
        45,
        62,
        66,
        74,
        82,
        94,
        110,
        127,
        150,
        179,
        219,
        274,
        370,
        535,
        850,
    ]
    ys = [
        -540,
        -414,
        -349,
        -292,
        -246,
        -211,
        -189,
        -174,
        -167,
        -162,
        -153,
        -144,
        -136,
        -128,
        -119,
        -112,
        -104,
        -97,
        -90,
        -84,
        -80,
        -76,
        -47,
        -23,
        0,
        25,
        51,
        76,
        80,
        84,
        88,
        93,
        99,
        104,
        108,
        113,
        118,
        124,
        131,
        139,
        145,
        151,
        157,
        164,
        172,
        183,
        194,
        207,
        224,
        247,
        264,
        281,
        302,
        331,
        372,
        421,
        539,
        755,
    ]

    def point(x, y):
        if x < 36 and abs(y) > 76:
            x += rng.uniform(-1.5, 1.5)
            y += rng.uniform(-1.45, 1.45)
        if x > 62 and abs(y) > 76:
            y += rng.uniform(-1.47, 1.47)
        return (x, y, elevation(x, y))

    grid = [[point(x, y) for x in xs] for y in ys]
    for i, y in enumerate(ys[:-1]):
        for j, x in enumerate(xs[:-1]):
            if -76 <= y < 76 and x < 36:
                continue
            a, b = grid[i][j : j + 2]
            d, c = grid[i + 1][j : j + 2]
            if x == 36 and -76 <= y < 76:
                m.face([(36, y, -2), a, d, (36, d[1], -2)], 0x6B5746, 8)
            if rng.random() < 0.5:
                a, b, c, d = b, c, d, a
            for l in [(a, b, c), (c, d, a)]:
                if max(v[2] for v in l) < -0.2:
                    continue
                ctr = np.mean(l, axis=0)
                n = unit(np.cross(np.subtract(l[1], l[0]), np.subtract(l[2], l[0])))
                if n[2] < 0.62 or ctr[2] < 3.6:
                    tint = blend(0x383943, 0xB3997A, rng.uniform(0.26, 0.69))
                else:
                    tone = (
                        0.5 + 0.28 * cos(ctr[1] * 0.076 + 0.12 * ctr[0]) + 0.18 * sin(0.15 * ctr[1])
                    )
                    tint = blend(0x454F3E, 0xA59666, tone + rng.uniform(-0.11, 0.11))
                    if x >= 36 and x < 66 and abs(y) < 86:
                        tint = 0xAF9473
                m.face(l, tint, 8)
    # Close the sides of the approach terrace at the two ends of the building.
    for sign in (-1, 1):
        m.face(
            [
                (32, sign * 76, -1.5),
                (36, sign * 76, -1.5),
                (36, sign * 76, 10.51),
                (32, sign * 76, -0.82),
            ],
            0x726456,
            8,
        )


def stack(m, rng, x, y, base, rx, ry, h, angle, tones=None, n=6):
    """A split, tilted boulder, with a wet foot and broad sunlit cap."""
    tones = tones or (0x3A4248, 0x6D6260, 0x968475)
    tilt = rng.uniform(-0.39, 0.41)
    sy = sin(angle)
    cx = cos(angle)
    steps = [(rng.uniform(-0.15, 0.15) + tau * i / n, rng.uniform(0.79, 1.16)) for i in range(n)]
    rings = []
    for size, z in [(1.09, -0.23), (0.97, 0.41), (0.64, 1)]:
        pts = []
        for a, s in steps:
            u = rx * (s * size * cos(a) + tilt * z + rng.uniform(-0.072, 0.072))
            v = ry * s * size * sin(a)
            pts.append(
                (
                    x + cx * u - sy * v,
                    y + sy * u + cx * v,
                    base + h * (z + 0.11 * cos(a) + rng.uniform(-0.13, 0.13)),
                )
            )
        rings.append(pts)
    for i, (l, b) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            shade = blend(tones[i], tones[i + 1], rng.uniform(0.13, 0.83))
            m.face([l[j - 1], l[j], b[j]], shade, 8)
            m.face([l[j - 1], b[j], b[j - 1]], blend(shade, tones[i + 1], 0.17), 8)
    m.face(rings[-1], blend(tones[1], tones[2], 0.71), 8)


def waterside(m, rng):
    # Parallel Point to the north, and the more precipitous shelf to the south.
    for sign in (-1, 1):
        for i in range(34):
            y = sign * (82.2 + i * 3.03 + rng.uniform(-0.83, 0.83))
            x = shore(y) + rng.uniform(1, 6)
            r = min((abs(y) - 76) * 0.69, rng.uniform(3, 8))
            h = 1.6 + min(1, (abs(y) - 76) / 35) * rng.uniform(4, 16)
            stack(m, rng, x, y, -1, r, r * 0.83, h, rng.uniform(-1, 1))
        for i in range(20):
            y = sign * rng.uniform(85, 202)
            x = shore(y) - rng.uniform(4, 18)
            r = rng.uniform(1.3, 4.5)
            stack(m, rng, x, y, -1, r, r * 0.84, 1.5 + r * 0.56, rng.uniform(-1, 1), n=5)
    for j in range(31):
        y = -73 + j * 4.73
        r = rng.uniform(1.6, 3.7)
        stack(m, rng, -46.45 - r * 0.41, y, -0.81, r * 0.61, r, rng.uniform(1.2, 2.6), 1.4, n=5)
    # Seal Rocks sit offshore to the southwest.
    for x, y, r, h in [
        (-130, -183, 12, 12),
        (-150, -173, 8, 9),
        (-126, -154, 15, 17),
        (-161, -142, 9, 7),
        (-102, -198, 7, 6),
        (-96, -124, 4, 3),
        (-91, -205, 9, 6),
    ]:
        stack(m, rng, x, y, -1, r, r * 0.54, h, -0.91, n=7)
        for i in range(4):
            a = tau * i / 4
            stack(
                m,
                rng,
                x + 0.83 * r * cos(a),
                y + 0.62 * r * sin(a),
                -1,
                r * 0.51,
                r * 0.42,
                h * rng.uniform(0.18, 0.58),
                -0.76,
                n=5,
            )
    # Low masonry collar around the open-air settling pond.
    for j in range(38):
        a = j * tau / 38
        b = a + tau / 38

        def pt(s, r, z):
            return (-9 + r * 26.5 * cos(s), 96 + r * 15.6 * sin(s), z)

        m.face(
            [pt(a, 0.97, 1.57), pt(a, 0.97, -0.66), pt(b, 0.97, -0.66), pt(b, 0.97, 1.57)],
            0x64574C,
            8,
        )
        m.face(
            [pt(a, 0.97, 1.57), pt(b, 0.97, 1.57), pt(b, 1.03, 1.57), pt(a, 1.03, 1.57)],
            0xAB9F84,
            8,
        )
        m.face(
            [pt(a, 1.03, -1), pt(a, 1.03, 1.57), pt(b, 1.03, 1.57), pt(b, 1.03, -1)], 0x776E66, 8
        )


def pines(m, rng):
    # Windswept coastal cypress groves clustered high up the hillside.
    for a, b, n in [
        (106, -93, 12),
        (127, -51, 9),
        (162, -144, 10),
        (114, 108, 9),
        (131, 68, 8),
        (163, 40, 5),
        (112, -163, 8),
        (204, 1, 7),
        (97, 17, 3),
    ]:
        for j in range(n):
            x = a + rng.uniform(-14, 14)
            y = b + rng.uniform(-22, 22)
            z = elevation(x, y)
            h = rng.uniform(5.5, 10.7)
            m.rod((x, y, z - 3), (x + 1.9, y + 0.4, z + h * 0.91), h * 0.041, 0x3E3830, n=4, mat=7)
            k = rng.choice([0x244537, 0x2C483B, 0x405442, 0x344D40])
            colors = (0x172E2D, k, blend(k, 0x8D9E52, 0.53))
            stack(m, rng, x + 1.2, y, z + h * 0.42, 0.44 * h, h * 0.36, 0.55 * h, 0.29, colors, n=5)
            if j % 2 == 0:
                stack(
                    m,
                    rng,
                    x + 4.8,
                    y + 0.53,
                    z + h * 0.66,
                    0.35 * h,
                    h * 0.33,
                    0.37 * h,
                    0.29,
                    colors,
                    n=5,
                )


def cliff_house(m):
    # The chateau on the bluff, deliberately lighter than the rockwork.
    stone = 0x9C8B71
    clap = 0xE9DABC
    cream = 0xFFEFCE
    shingle = 0x404150
    frame = 0xAF8A62
    glass = 0x364654

    def box(x, y, z, w, d, h, k, mat=0):
        m.box((x - 17, y - 143, z), (w, d, h), k, mat=mat)

    def loft(x, y, z, w, d, wt, dt, h, k):
        p = [
            (x - 17 + u * r, y - 143 + v * s, z + dz)
            for r, s, dz in [(w * 0.5, d * 0.5, 0), (wt * 0.5, dt * 0.5, h)]
            for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        for i in range(4):
            m.face([p[i - 1 if i else 3], p[i], p[i + 4], p[(i - 1) % 4 + 4]], k, 7)
        m.face(p[4:], k, 7)

    def corner(x, y, w, z, h, spire):
        def level(r, d):
            return [
                (x - 17 + r * cos((k + 0.5) * tau / 8), y - 143 + r * sin((k + 0.5) * tau / 8), d)
                for k in range(8)
            ]

        bottom = level(w, z)
        eave = level(w, z + h)
        tip = level(0.075, z + h + spire)
        for i in range(8):
            m.face([bottom[i - 1], bottom[i], eave[i], eave[i - 1]], clap, 7)
            m.face([eave[i - 1], eave[i], tip[i], tip[i - 1]], shingle, 7)
            p = np.array([bottom[i - 1], bottom[i]])
            shift = unit(np.mean(p, axis=0) - [x - 17, y - 143, z]) * 0.03
            for f in range(3):
                a, b = 0.25 * p[0] + 0.75 * p[1] + shift, 0.75 * p[0] + 0.25 * p[1] + shift
                q = np.array([0, 0, h - 3.1 - f * 3.47])
                v = np.array([0, 0, 2.1])
                m.face([a + q, b + q, b + q + v, a + q + v], glass, 5)
        for i in range(3):
            m.rod(
                (x - 17, y - 143, z + h - i * 3.47),
                (x - 17, y - 143, z + h + 0.25 - i * 3.47),
                w + 0.17,
                cream,
                n=8,
            )
        m.rod(
            (x - 17, y - 143, z + h + spire - 0.24),
            (x - 17, y - 143, z + h + spire + 1.65),
            0.088,
            frame,
            n=4,
        )

    def window(x, y, z, w, h, west=False):
        p = np.array([x - 17, y - 143, z])
        u = np.array([0, 1, 0]) if west else np.array([1, 0, 0])
        n = np.array([-1, 0, 0]) if west else np.array([0, 1, 0])
        v = np.array([0, 0, 1])
        for width, height, l, k, mat in [
            (w + 0.34, h + 0.41, 0.069, cream, 7),
            (w, h, 0.11, glass, 5),
            (0.115, h, 0.14, clap, 7),
        ]:
            a = p + l * n
            x1 = u * (width * 0.5)
            y1 = v * (height * 0.5)
            m.face([a - x1 - y1, a + x1 - y1, a + x1 + y1, a - x1 + y1], k, mat)

    box(0, 0, 10.9, 50, 31, 23.0, stone, 6)
    box(0, 0, 22.5, 51, 31.6, 0.69, cream)
    box(0, 0, 27.6, 45, 24, 11, clap, 7)
    for i in range(4):
        box(0, 0, 22.8 + i * 3.48, 45.7, 24.7, 0.39, cream, 7)
    for x in range(-19, 20, 3):
        for i in range(3):
            window(x, 12, 24.64 + i * 3.48, 1.62, 2.24)
    for y in range(-9, 10, 3):
        for i in range(3):
            window(-22.5, y, 24.64 + i * 3.48, 1.66, 2.21, True)
    loft(0, 0, 33.2, 46.2, 25.1, 39, 16, 5.8, shingle)
    box(0, 0, 39, 39.4, 16.6, 0.38, frame, 7)
    for side in (-1, 1):
        corner(side * 20.4, 10.4, 3.84, 23.1, 14.1, 7.83)
        corner(side * 20.4, -10.4, 3.41, 23, 13.4, 6.45)
    for x in (-12.8, -7.9, 7.9, 12.8):
        box(x, 10.8, 34.9, 2.3, 3.18, 3, clap, 7)
        loft(x, 10.8, 36.4, 2.89, 3.82, 0.14, 3, 2.11, shingle)
        window(x, 12.39, 34.9, 1.5, 2.21)
    box(0, 10, 32.6, 11.6, 6.89, 19.9, clap, 7)
    for z in [24.6, 28.14, 31.62, 35.1, 39.2]:
        for x in (-4.1, -2.07, 0, 2.07, 4.1):
            window(x, 13.445, z, 1.29, 2.64)
    for z in [33.22, 37.1, 41.16, 42.31]:
        box(0, 10, z, 12.2, 7.4, 0.49, cream)
    loft(0, 10, 42.5, 12.65, 8.1, 5.01, 4.5, 8.72, shingle)
    for side in (-1, 1):
        corner(side * 5.47, 12.4, 1.14, 32, 10.82, 3.91)
    box(0, 10, 51.26, 5.5, 4.97, 0.46, frame)
    for x in (-2.29, 2.29):
        box(x, 10, 52.6, 0.15, 0.15, 3.54, cream)


def build(m):
    """Add rocky coast, adjacent wooded slopes and the distant Cliff House."""
    rng = random.Random(18960314)
    ground(m, rng)
    waterside(m, rng)
    pines(m, rng)
    cliff_house(m)
