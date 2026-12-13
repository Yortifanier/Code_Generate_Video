"""Exterior masses and the interior end galleries."""

from geometry import *

I = 0x315B52
P = 0x658C7B
V = 0xF1E6CA
G = 0xB6D5D2
W = 0x945732
B = 0x8D4634


def rectangle(m, x1, x2, y1, y2, z1, z2, col, mat=0):
    m.box(((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2), (x2 - x1, y2 - y1, z2 - z1), col, mat=mat)


def window(m, x, y, z, w, h, rotation=0, tint=0x56716D):
    # Flat recessed lights, incl. sill and lintel
    def bl(a, b, u, v, c):
        m.box((x + cos(rotation) * a, y + sin(rotation) * a, z + b), (u, 0.115, v), c, rotation)

    p = np.array([x, y, z])
    m.face(
        [
            p + rot(rotation) @ np.array([a, 0, b])
            for a, b in [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
        ],
        tint,
        5,
    )
    bl(0, 0, w + 0.41, 0.12, V)
    bl(0, h, w + 0.23, 0.17, V)
    bl(0, h * 0.55, w, 0.08, V)
    for s in (-1, 1):
        bl(s * w / 2, h / 2, 0.096, h, V)


def segment(m, x, y, z, r, Z, R, c, mat=0, n=24):
    def pt(i, w, z):
        return x + w * sin(tau * i / n), y + w * cos(tau * i / n), z

    for j in range(n):
        m.face([pt(j, r, z), pt(j, R, Z), pt(j + 1, R, Z), pt(j + 1, r, z)], c, mat)


def build(m):
    # Ocean wall with a glazed light between every two columns.
    box = lambda *a: rectangle(m, *a)
    box(-36.1, -35.88, -53.34, 53.34, 0.42, 1.92, 0xD8C096)
    for z in (1.85, 4.99, 8.23, 11.36):
        box(-36.15, -35.82, -53.34, 53.34, z, z + 0.13, P)
        box(-36.08, -35.73, -53.34, 53.34, z - 0.12, z, V)
    for j in range(-7, 7):
        y = j * 7.62
        m.face([(-36, y, 1.92), (-36, y + 7.62, 1.92), (-36, y + 7.62, 11.5), (-36, y, 11.5)], G, 5)
        for k in range(1, 4):
            d = y + k * 1.905
            box(-36.05, -35.88, d - 0.042, d + 0.042, 1.9, 11.4, I)
    box(35.93, 36.1, -53.34, 53.34, 0.42, 11.0, 0xD4C099)
    for s in (-1, 1):
        y = 53.34 * s
        box(-36, 36, y - 0.12, y + 0.12, 0.4, 11.52, 0xD8CBA9, 7)
        for j in range(-9, 10):
            m.box((j * 3.81, y, 5.97), (0.188, 0.45, 10.94), P)
        for z in [1, 4.9, 8.7, 11.12]:
            m.box((0, y, z), (72, 0.51, 0.19), V)
        for j in range(-6, 7):
            window(m, 5.13 * j, y - 0.138 * s, 5.9, 2.45, 2.21)
        # Viewing balcony with timber balusters
        yc = 49.72 * s
        m.box((0, 51.39 * s, 4.59), (71.95, 3.42, 0.28), I)
        for z in [4.68, 5.17, 5.77]:
            m.box((0, yc, z), (72, 0.155, 0.132), W, mat=7)
        for j in range(-102, 103):
            x = 0.35 * j
            m.face(
                [
                    (x - 0.046, yc, 4.74),
                    (x + 0.046, yc, 4.74),
                    (x + 0.046, yc, 5.76),
                    (x - 0.046, yc, 5.76),
                ],
                I,
            )
        for j in range(-6, 7):
            x = 5.13 * j
            m.box((x, yc, 2.5), (0.22, 0.24, 4.2), P)
            for d in (-1, 1):
                m.rod((x, yc, 3.14), (x + d * 1.28, yc, 4.58), 0.115, P, 4)
            m.box((x, y - 0.234 * s, 1.89), (1.94, 0.165, 2.92), W, mat=7)
            m.box((x, y - 0.33 * s, 2.53), (1.52, 0.085, 0.72), 0x49534B)
            m.box((x, y - 0.33 * s, 3.38), (2.25, 0.19, 0.195), V)
    # Dial above the north gallery, hands stopped just before opening
    m.rod((0, 52.22, 8.69), (0, 52.48, 8.69), 1.98, I, 32)
    m.rod((0, 52.15, 8.69), (0, 52.23, 8.69), 1.78, V, 32)
    for j in range(12):
        a = j * tau / 12

        def p(r):
            return r * sin(a), 52.13, 8.69 + r * cos(a)

        m.rod(p(1.4), p(1.68), 0.055, I, 4)
    for a, r in [(-0.4, 1.43), (2.08, 0.98)]:
        m.rod((0, 52.06, 8.69), (r * sin(a), 52.06, 8.69 + r * cos(a)), 0.072, I, 5)
    # The end annexes and the northern boiler stack.
    box(-40, -37.9, -76, 76, -3.7, 0.7, 0x756A58, 6)
    for y in (-76, 76):
        box(-40, 41, y - 0.4, y + 0.4, -3.7, 1.34, 0x756A58, 6)
    for j in range(-7, 8):
        y = j * 10
        m.rod((-43, y, -0.38), (-39.32, y, 0.87), 0.57, 0x625D4D, 5)
    for x, y, w, d, h, c in [
        (-26, -64.4, 16, 21.8, 8, V),
        (-9, -64.4, 18, 21.8, 14, V),
        (9, -64.4, 18, 21.8, 14, V),
        (27, -64.4, 18, 21.8, 16, V),
        (-3, 63.72, 46, 20.46, 7.4, B),
    ]:
        box(x - w * 0.5, x + w * 0.5, y - d * 0.5, y + d * 0.5, 0.42, h, c, 6 if c == B else 7)
        for s in (-1, 1):
            X = x + s * (w * 0.5 + 0.4)
            m.face(
                [
                    (X, y - d * 0.5 - 0.3, h),
                    (X, y + d * 0.5 + 0.3, h),
                    (x, y + d * 0.5 + 0.3, h + 2.87),
                    (x, y - d * 0.5 - 0.3, h + 2.87),
                ],
                0x748079,
                1,
            )
            Y = y + s * d * 0.5
            m.face([(x - w * 0.5, Y, h), (x + w * 0.5, Y, h), (x, Y, h + 2.87)], c)
            m.box((x, Y, h - 0.16), (w + 0.31, 0.42, 0.25), V)
            for i in np.arange(x - w * 0.5 + 2, x + w * 0.5, 3.81):
                window(m, i, Y + 0.10 * s, h - 3.44, 1.53, 2.41)
    for z, r, zz, R, c in [
        (7.5, 2.65, 29, 1.51, B),
        (29, 1.64, 29.42, 1.64, 0x783822),
        (29.42, 1.44, 32, 1.57, B),
        (32, 1.57, 33.24, 1.91, 0x69332A),
        (33.24, 1.98, 34, 1.98, B),
    ]:
        segment(m, 5, 65, z, r, zz, R, c, 6)
    m.rod((5, 65, 33.65), (5, 65, 33.82), 1.91, 0x161A18, 24)
    # Upper vestibule, raised lanterns and portal surround
    yc = -15.24
    box(36, 62, -30, -0.48, 10.64, 11, V, 9)
    for s in (-1, 1):
        y = yc + s * 14.76
        box(36, 62, y - 0.16, y + 0.16, 11, 21, 0xD8CBA9)
        for j in range(6):
            window(m, 38.5 + 4.13 * j, y + 0.19 * s, 14.8, 2.91, 4.93)
        m.face([(35.8, y, 21), (62.37, y, 21), (62.37, yc, 25.25), (35.8, yc, 25.25)], 0x889489, 1)
        Y = yc + s * 7.4
        x = 49
        m.rod((x, Y, 21.48), (x, Y, 25.81), 2.51, G, 12, 5)
        for j in range(12):
            m.rod(
                (x + 2.51 * cos(j * tau / 12), Y + 2.51 * sin(j * tau / 12), 21.87),
                (x + 2.51 * cos(j * tau / 12), Y + 2.51 * sin(j * tau / 12), 26),
                0.149,
                V,
                5,
            )
        m.rod((x, Y, 25.8), (x, Y, 26.04), 2.85, V, 16)
        m.ball((x, Y, 26), (2.64, 2.64, 2.86), 0x699388, 16, 1)
        m.rod((x, Y, 28.72), (x, Y, 30.48), 0.151, I, 6)
        m.ball((x, Y, 29.16), (0.32, 0.32, 0.32), 0xBE8F38, 8, 1)
    for x in [36.31, 62]:
        m.face([(x, -30, 21), (x, -0.48, 21), (x, yc, 25.25)], V, 7)
        if x > 50:
            box(61.88, 62.13, -30, -0.48, 11, 21, 0xDBD3B4, 7)
            for j in range(-2, 3):
                window(m, 61.83, yc + j * 5, 13, 3.93, 6.73, pi / 2, 0xC4D7CB)
        else:
            box(36.21, 36.42, -30, -0.48, 16.96, 21, V, 7)
    for s in (-1, 1):
        m.rod((35.6, yc + s * 2.82, 11), (35.6, yc + s * 2.82, 15), 0.31, V, 10)
        m.box((35.6, yc + s * 2.82, 14.97), (0.81, 0.81, 0.4), 0xD0B779)
    m.box((35.77, yc, 15.36), (0.76, 6.7, 0.48), V)
    # Windowed western elevations of boiler house and southern service annex
    for side, x, top in [(1, -26.0, 7.4), (-1, -34.0, 8.0)]:
        yy = 63.72 if side > 0 else -64.4
        for j in range(-2, 3):
            window(m, x - 0.08, yy + j * 3.78, 2.91, 2.42, 3.37, pi / 2, 0x86A19D)
            m.box((x - 0.1, yy + j * 3.78, 6.47), (0.37, 2.84, 0.21), V)
            m.box((x - 0.1, yy + j * 3.78, 4.47), (0.17, 0.09, 3.38), V)
        for h in [1.19, top - 0.27]:
            m.box((x - 0.06, yy, h), (0.41, 20.8, 0.26), V)
    # Lit screen in the entry pavilion when looking up the steps
    for j in range(-1, 2):
        y = yc + 4.46 * j
        x = 47.45
        m.face(
            [(x, y - 2.09, 11.1), (x, y + 2.09, 11.1), (x, y + 2.09, 19.1), (x, y - 2.09, 19.1)],
            0xFFEDCD,
            5,
        )
        for d in (-2.11, 2.11):
            m.rod((x, y + d, 11), (x, y + d, 19), 0.17, I, 6)
        for k in range(16):

            def p(a):
                return x - 0.07, y + 2.1 * cos(a), 16.25 + 2.1 * sin(a)

            m.rod(p(k * pi / 16), p((k + 1) * pi / 16), 0.084, I, 6)
