"""Three glazed barrel roofs, after Sutro Baths roof section 033 and Taber 6860."""

from geometry import *

IRON, PAINT, TRIM, SEAM = 0x315B52, 0x528174, 0x86A598, 0x283F3B
BOARD, EDGING, GLASS = 0xD4C8AA, 0xFFECCC, 0xD3E6DD
STEP = 7.62
END = 7 * STEP
ROWS = [i * STEP for i in range(-7, 8)]
SECTIONS = [(-24, 11.5), (0, 11.5), (24, 17.2)]
RADIUS = (12**2 + 4.4**2) / (2 * 4.4)


def bow(x):
    return sqrt(RADIUS**2 - x * x) - RADIUS + 4.4


def beam(m, a, b, width, color=IRON, depth=None):
    """Rectangular bars. Omit hidden caps meeting neighbouring bars."""
    p, q = np.asarray(a), np.asarray(b)
    t = unit(q - p)
    u = unit(np.cross(t, (0, 1, 0) if abs(t[1]) < 0.99 else (1, 0, 0)))
    v = np.cross(t, u) * (depth or width) / 2
    u *= width / 2
    corners = (u + v, v - u, -u - v, u - v)
    for j, k in zip(corners[-1:] + corners[:-1], corners):
        m.face([p + j, p + k, q + k, q + j], color)


def along(m, x, z, width, color=IRON, depth=None):
    beam(m, (x, -END, z), (x, END, z), width, color, depth)


def roof(m, c, h):
    # Long continuous glazing strips. Orient the first texture axis along the ridge.
    def strip(x1, z1, x2, z2, tint):
        m.face(
            [
                (c + x2, -END, h + z2),
                (c + x2, END, h + z2),
                (c + x1, END, h + z1),
                (c + x1, -END, h + z1),
            ],
            tint,
            5,
        )

    for sign in (-1, 1):
        for k in range(4, 12, 2):
            a, b = sorted((sign * k, sign * (k + 2)))
            strip(a, bow(a), b, bow(b), GLASS)
            # Each purlin carries a thinner intermediate glazing bar.
            along(m, c + k * sign, h + bow(k) - 0.048, 0.18, IRON, 0.106)
            along(m, c + (k + 1) * sign, h + (bow(k) + bow(k + 1)) * 0.5, 0.065, SEAM, 0.046)
        edge = c + 4 * sign
        m.face(
            [
                (edge, -END, h + bow(4)),
                (edge, END, h + bow(4)),
                (edge, END, h + 5.12),
                (edge, -END, h + 5.12),
            ],
            0xA2C6BD,
            5,
        )
        a, b = sorted((0, sign * 4))
        strip(a, 6.38 - 0.315 * abs(a), b, 6.38 - 0.315 * abs(b), 0xE0E6D8)
        along(m, edge, h + 5.08, 0.19, PAINT, 0.18)
        along(m, c + sign * 2, h + 5.71, 0.12, IRON, 0.10)
    along(m, c, h + 6.36, 0.19, IRON, 0.22)
    # Raised metal laps across the roof, 8 lights to a structural bay.
    for i in range(-56, 57):
        y = i * STEP / 8
        for sign in (-1, 1):

            def seam(u, z, v, w, s=0.025):
                x, X = c + sign * u, c + sign * v
                m.face(
                    [
                        (x, y - s, h + z + 0.021),
                        (X, y - s, h + w + 0.021),
                        (X, y + s, h + w + 0.021),
                        (x, y + s, h + z + 0.021),
                    ],
                    SEAM,
                )
                m.face(
                    [
                        (x, y, h + z + 0.03),
                        (X, y, h + w + 0.03),
                        (X, y, h + w - 0.06),
                        (x, y, h + z - 0.06),
                    ],
                    IRON,
                )

            for k in range(4, 12, 2):
                seam(k, bow(k), k + 2, bow(k + 2))
            seam(0, 6.38, 4, 5.12)
            if i % 2 == 0:
                x = c + 4 * sign
                m.face(
                    [
                        (x + sign * 0.023, y - 0.05, h + bow(4)),
                        (x + sign * 0.023, y + 0.05, h + bow(4)),
                        (x + sign * 0.023, y + 0.05, h + 5.13),
                        (x + sign * 0.023, y - 0.05, h + 5.13),
                    ],
                    IRON,
                )


def arch(m, c, h, y):
    def bar(x, z, u, v, w=0.09, color=IRON, d=None, dy=0):
        beam(m, (c + x, y + dy, h + z), (c + u, y + dy, h + v), w, color, d)

    # Paired curved top chord with closely spaced batten plates.
    for x in range(-12, 12, 2):
        a, b = bow(x), bow(x + 2)
        bar(x, a - 0.135, x + 2, b - 0.135, 0.19, IRON, 0.245)
        bar(x, a - 0.46, x + 2, b - 0.46, 0.115, PAINT, 0.175)
        bar(x, a - 0.16, x, a - 0.47, 0.083, PAINT, 0.09)
        # Small connecting plates midway between the uprights.
        t = h + (a + b) * 0.5
        m.face(
            [
                (c + x + u, y, t - v)
                for u, v in ((0.96, 0.16), (1.04, 0.16), (1.04, 0.47), (0.96, 0.47))
            ],
            PAINT,
        )
    # Six panels in the lower chord. Crossed tension rods in middle two.
    rise = [-2.93, 0.0, 1.6, 2.16, 1.6, 0.0, -2.93]
    if c == 24 and y == -2 * STEP:
        rise[-1] = -1.98  # land above the gallery door lintel
    for i, z in enumerate(rise[:-1]):
        x = 4 * i - 12
        bar(x, z, x + 4, rise[i + 1], 0.133, IRON, 0.148)
        if i:
            bar(x, z, x, bow(x) - 0.45, 0.128, PAINT, 0.14)
            m.box((c + x, y, h + z), (0.27, 0.215, 0.31), PAINT)
    for s in (-1, 1):
        bar(12 * s, -0.46, 8 * s, 0, 0.093)
        bar(8 * s, bow(8) - 0.47, 4 * s, 1.6, 0.088)
        bar(4 * s, bow(4) - 0.46, 0, 2.16, 0.077, IRON, 0.065, 0.04)
        bar(4 * s, 1.6, 0, 3.94, 0.077, IRON, 0.065, -0.04)
        bar(4 * s, bow(4) - 0.2, 4 * s, 5.08, 0.12)
        bar(4 * s, 5.08, 0, 6.33, 0.129)
        bar(2 * s, 4.19, 2 * s, 5.70, 0.078)
    bar(0, 4.0, 0, 6.35, 0.109)
    bar(-4, 4.94, 4, 4.94, 0.086, PAINT)


def gable(m, c, h, side):
    # Timbered end screens, set behind the structural arch when seen from inside.
    y = side * (END + 0.125)

    def panel(x, z, u, v):
        base = 11.5
        m.face([(c + x, y, base), (c + u, y, base), (c + u, y, h + v), (c + x, y, h + z)], BOARD)

    def edge(x, z, u, v, d):
        p = y + side * 0.035
        beam(m, (c + x, p, h + z), (c + u, p, h + v), d, EDGING)

    for x in range(-12, 12, 2):
        za, zb = bow(x), bow(x + 2)
        if h == 11.5 and abs(x + 1) == 11:
            m.face(
                [
                    (c + x, y, h),
                    (c + x + 2, y, h),
                    (c + x + 1 - (1 if x > 0 else -1), y, h + max(za, zb)),
                ],
                BOARD,
            )
        else:
            panel(x, za, x + 2, zb)
        edge(x, za, x + 2, zb, 0.20)
        if x % 4 == 0 and abs(x) < 12:
            edge(x, 11.5 - h, x, za, 0.114)
    for s in (-1, 1):
        for k in [0, 2]:
            x = s * k
            u = x + 2 * s
            m.face(
                [
                    (c + x, y, h + bow(x)),
                    (c + u, y, h + bow(u)),
                    (c + u, y, h + 6.38 - 0.315 * (k + 2)),
                    (c + x, y, h + 6.38 - 0.315 * k),
                ],
                BOARD,
            )
        edge(4 * s, bow(4), 4 * s, 5.12, 0.142)
        edge(4 * s, 5.12, 0, 6.38, 0.215)
    for z in (11.5, h) if h > 11.5 else (h,):
        edge(-12, z - h, 12, z - h, 0.20)


def column(m, x, y, base, top):
    # Built-up section with flanges, gusset plates, foot and cap.
    def block(z, w, d, t, col):
        m.box((x, y, z), (w, d, t), col)

    dz = top - base
    z = (base + top) * 0.5
    block(z, 0.342, 0.083, dz, IRON)
    for s in (-1, 1):
        m.box((x + s * 0.168, y, z), (0.053, 0.32, dz), PAINT)
    block(base + 0.33, 0.51, 0.49, 0.66, IRON)
    block(base + 0.076, 0.652, 0.625, 0.152, PAINT)
    block(base + 0.697, 0.564, 0.542, 0.092, TRIM)
    block(top - 0.48, 0.421, 0.365, 1.04, IRON)
    block(top - 0.967, 0.449, 0.416, 0.099, PAINT)
    block(top - 0.095, 0.548, 0.505, 0.17, PAINT)
    if x == 12:
        block(11.4, 0.512, 0.462, 0.28, PAINT)


def clerestory(m, x):
    # The east gallery doorway occupies a 5 x 4 metre opening at the stair head.
    y0 = -2 * STEP
    east = x == 36
    boundaries = [-END, y0 - 2.5, y0 + 2.5, END] if east else [-END, END]
    for k, (a, b) in enumerate(zip(boundaries, boundaries[1:])):
        bottom = 15 if k == 1 else 11.5
        m.face([(x, a, bottom), (x, b, bottom), (x, b, 17.2), (x, a, 17.2)], 0xC6DFD7, 5)
        for z in (bottom + 0.085, 16.07, 17.16):
            beam(m, (x, a, z), (x, b, z), 0.17, PAINT, 0.18)
        if k != 1:
            beam(m, (x, a, 13.83), (x, b, 13.83), 0.115, IRON)
    for i in range(-28, 29):
        y = i * STEP / 4
        if i % 4 and not (east and abs(y - y0) < 2.5):
            beam(m, (x, y, 11.5), (x, y, 17.2), 0.1, IRON)
    if east:
        for y in (y0 - 2.59, y0 + 2.59):
            beam(m, (x, y, 11), (x, y, 17.2), 0.18, PAINT, 0.176)


def pendant(m, x, y, z):
    # Spun shade and frosted arc-light globe, based on slide 11.
    beam(m, (x, y, z), (x, y, z + 2.28), 0.036, SEAM)
    m.rod((x, y, z - 0.08), (x, y, z + 0.23), 0.142, IRON, n=6)
    for i in range(10):

        def point(j, r, d):
            a = tau * j / 10
            return x + r * cos(a), y + r * sin(a), z + d

        m.face(
            [
                point(i, 0.55, -0.26),
                point(i + 1, 0.55, -0.26),
                point(i + 1, 0.25, 0),
                point(i, 0.25, 0),
            ],
            TRIM,
        )
    m.ball((x, y, z - 0.33), (0.256, 0.256, 0.294), 0xFFDFAD, n=8, mat=3)


def build(m):
    for c, h in SECTIONS:
        roof(m, c, h)
        for i, y in enumerate(ROWS):
            arch(m, c, h, y)
            if i % 2:
                pendant(m, c, y, h)
        for side in (-1, 1):
            gable(m, c, h, side)
    for x in (-36, -12, 12, 36):
        top = 17.2 if x >= 12 else 11.5
        along(m, x, top - 0.14, 0.35, IRON, 0.381)
        for y in ROWS:
            base = 10 if x == 36 else 0.42
            if x == 36 and y == -2 * STEP:
                base = 15
            if x == 12 and y == -2 * STEP:
                # Carry this bay on a transfer beam. Preserve the stair axis.
                base = 10.96
                beam(m, (x, y - 3.06, 11.14), (x, y + 3.06, 11.14), 0.54, IRON, 0.43)
                for sign in [-1, 1]:
                    column(m, x, y + sign * 2.91, 0.42, 11.12)
                    beam(m, (x, y + sign * 2.91, 9.12), (x, y + sign * 1.14, 11.09), 0.17, PAINT)
            column(m, x, y, base, top)
        if x >= 12:
            clerestory(m, x)
