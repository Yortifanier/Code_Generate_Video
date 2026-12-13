"""Meters. Right-handed coordinates, east X, north Y, up Z."""

from math import *
from functools import lru_cache
import numpy as np


def unit(v):
    v = np.asarray(v, dtype=float)
    return v / max(1.0e-8, np.linalg.norm(v))


def rot(a):
    c = cos(a)
    s = sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


@lru_cache(None)
def rgb(c):
    return tuple(((c >> j) & 255) / 255.0 for j in (16, 8, 0))


class Mesh:
    def __init__(self):
        self.verts = []
        self.ind = []

    def face(self, pts, color, mat=0, uv=None):
        p = np.asarray(pts)
        a = p[1] - p[0]
        b = p[-1] - p[0]
        n = unit(np.cross(a, b))
        if uv is None:
            u = unit(a)
            v = np.cross(n, u)
            uv = (p - p[0]) @ np.column_stack((u, v))
        k = len(self.verts)
        col = rgb(int(color))
        self.verts.extend([(*q, *n, *col, *tc, float(mat)) for q, tc in zip(p, uv)])
        for i in range(1, len(p) - 1):
            self.ind.extend((k, k + i, k + i + 1))

    def box(self, center, dimensions, color, angle=0, mat=0):
        a, b, c = np.array(dimensions) * 0.5
        base = (
            np.array(
                [
                    (-a, -b, -c),
                    (a, -b, -c),
                    (a, b, -c),
                    (-a, b, -c),
                    (-a, -b, c),
                    (a, -b, c),
                    (a, b, c),
                    (-a, b, c),
                ]
            )
            @ rot(angle).T
            + center
        )
        for ii in [
            [0, 3, 2, 1],
            [4, 5, 6, 7],
            [0, 1, 5, 4],
            [1, 2, 6, 5],
            [2, 3, 7, 6],
            [3, 0, 4, 7],
        ]:
            self.face(base[ii], color, mat)

    def rod(self, a, b, r, color, n=8, mat=0):
        a, b = np.asarray(a), np.asarray(b)
        d = unit(b - a)
        u = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < 0.99 else (1, 0, 0)))
        v = np.cross(d, u)
        p = [r * (u * cos(i * tau / n) + v * sin(i * tau / n)) for i in range(n)]
        for i in range(n):
            self.face([a + p[i - 1], a + p[i], b + p[i], b + p[i - 1]], color, mat)
        self.face(a + p[::-1], color, mat)
        self.face(b + p, color, mat)

    def ball(self, center, radii, color, n=10, mat=0):
        def loop(a):
            return np.asarray(center) + np.asarray(radii) * np.asarray(
                [(cos(tau * i / n) * cos(a), sin(tau * i / n) * cos(a), sin(a)) for i in range(n)]
            )

        h = max(3, n // 2)
        for j in range(h):
            bot = loop(pi * (j / h - 0.5))
            top = loop(pi * ((j + 1) / h - 0.5))
            for i in range(n):
                p = [bot[i - 1], bot[i], top[i], top[i - 1]]
                self.face(p[1:] if j == 0 else p[:3] if j == h - 1 else p, color, mat)

    def arrays(self):
        return np.asarray(self.verts, dtype="f4"), np.asarray(self.ind, dtype="i4")


def view(eye, at, up=(0, 0, 1)):
    f = unit(np.subtract(at, eye))
    r = unit(np.cross(f, up))
    u = np.cross(r, f)
    m = np.eye(4)
    m[:3, :3] = [r, u, -f]
    m[:3, 3] = m[:3, :3] @ -np.asarray(eye)
    return m


def perspective(fov, ratio=16 / 9, near=0.35, far=1500.0):
    k = 1 / tan(radians(fov) * 0.5)
    return np.array(
        [
            [k / ratio, 0, 0, 0],
            [0, k, 0, 0],
            [0, 0, (far + near) / (near - far), 2 * far * near / (near - far)],
            [0, 0, -1, 0],
        ]
    )


def rigid(pose):
    if isinstance(pose, np.ndarray):
        return pose
    x, y, z, yaw = pose
    m = np.eye(4)
    m[:3, :3] = rot(yaw)
    m[:3, 3] = [x, y, z]
    return m
