"""An interpretive afterimage using the pool grid. Not a survey of today's site."""

from geometry import *
from plunge import tanks
from coast import ground, waterside, pines
import random


def build(m):
    rng = random.Random(18960314)
    ground(m, rng)
    waterside(m, rng)
    pines(m, rng)

    def wall(a, b, w, h, delta=0.22):
        ax, ay = a
        bx, by = b
        n = ceil(hypot(ax - bx, ay - by) / 2.3)
        for i in range(n):
            p = (i + 0.5) / n
            z = h + rng.uniform(-delta, delta)
            if z < 0.06:
                continue
            m.box(
                (ax + (bx - ax) * p, ay + (by - ay) * p, (z - 1.6) * 0.5),
                (hypot(bx - ax, by - ay) / n + 0.02, w, z + 1.6),
                rng.choice([0x827967, 0x857D70, 0x726F64]),
                atan2(by - ay, bx - ax),
                8,
            )

    for x in [-37, -13.35, -11.21, 11.26, 34.9]:
        wall((x, -74), (x, 75), 1.29, 1.6 if x in (-37, 34.9) else 0.92, 0.4)
    for y in [-74, -47.6, 44.31, 75]:
        wall((-37, y), (-12, y), 1.26, 1.1, 0.51)
    for y in [-74, -52, -32, -22, -7.6, 2.06, 10.88, 19.78, 28.78, 44.35, 56, 74]:
        wall((-11.27, y), (11.3, y), 0.86, 0.59, 0.42)
        wall((11.26, y), (34.9, y), 1, 0.88, 0.71)
    for x in [-30, -25, -19, 0, 5, 18]:
        wall((x, -73), (x, -51), 0.83, 0.64, 0.4)
        wall((x, 49), (x, 73), 0.9, 0.76, 0.6)
    for x in np.arange(14.0, 36.0):
        z = (x - 13) / 2.19
        wall((x, -74), (x, 75), 1.15, z, 0.115)
    for j in range(670):
        x = rng.choice([rng.uniform(-44, -37), rng.uniform(11.2, 18)])
        m.ball(
            (x, rng.uniform(-74, 74), max(0.02, (x - 13) / 2.1)),
            (rng.uniform(0.4, 1.53), 1.54, rng.uniform(0.38, 1.57)),
            rng.choice([0x514B40, 0x73654F, 0x786E5E, 0x5B6042]),
            5,
            8,
        )
