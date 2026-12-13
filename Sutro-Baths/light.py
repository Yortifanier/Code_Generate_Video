"""One diffuse bounce from lit surfaces, stored at mesh vertices."""

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from geometry import unit


def transfer(v, idx, span, sun):
    # Surface cells of a coarse voxel volume exchange light using a Gaussian
    # kernel. Irradiance and sky visibility are sampled along receiver normals.
    vs = v[idx.reshape(-1, 3)]
    a, b, c = vs[:, 0, :], vs[:, 1, :], vs[:, 2, :]
    xyz = (a[:, :3] + b[:, :3] + c[:, :3]) / 3
    area = np.linalg.norm(np.cross(a[:, :3] - b[:, :3], c[:, :3] - b[:, :3]), axis=-1) * 0.5
    step = span / 122
    base = np.array([-span, -span, -0.06 * span], dtype="f")
    cell = ((xyz - base) / step).astype(int)
    dims = (244, 244, 82)
    ok = np.logical_and(cell >= 0, cell < dims).all(axis=1)
    cell = cell[ok]
    loc = tuple(cell.T)
    weights = np.minimum(area / (step * step), 8.0)[ok]
    src = (
        a[:, 6:9]
        * np.where((a[:, 11] == 2)[:, None], 3.0, 0.09 + 0.91 * np.abs(a[:, 3:6] @ sun)[:, None])
    )[ok]
    coords = ((v[:, :3] - base) / step + v[:, 3:6] * 1.1).T

    def scatter(x):
        arr = np.zeros(dims, dtype="f")
        np.add.at(arr, loc, x * weights)
        g = gaussian_filter(arr, 2.25, truncate=2.65)
        return map_coordinates(g, coords, order=1, mode="constant", cval=0)

    mass = scatter(1.0)
    col = [scatter(src[:, i]) / (0.17 + mass) for i in range(3)]
    ao = 1 / (1 + mass * 1.35)
    return np.column_stack((*col, ao)).astype("f")
