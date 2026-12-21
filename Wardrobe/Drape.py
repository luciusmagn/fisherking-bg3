"""Shared pieces for the outfits that are cut to their own concept sheet.

Coordinates are metres on the fitted body. Plain lengths are for the human
pattern and are multiplied by the garment's scale where they are used.
"""
from math import sin, cos, pi, sqrt, exp

import numpy as np
from scipy.spatial import ConvexHull, cKDTree

from model import unit
from Tailor import blend


class Envelope:
    """The body and whatever lies on it so far, as points with outward normals.

    Loose pieces such as a mantle or a basket are drawn where they look right
    and then moved clear of everything beneath them."""

    def __init__(self, body):
        r = body.r
        points = r.pos.astype(float)
        faces = np.asarray(r.faces)
        cross = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
        normal = np.zeros_like(points)
        for k in range(3):
            np.add.at(normal, faces[:, k], cross)
        # Skin faces are wound one way throughout. Find which from the chest.
        torso = np.isin(r.major, ['Spine2_M', 'Chest_M'])
        middle = points[torso].mean(0)
        if ((points[torso] - middle) * normal[torso])[:, [0, 2]].sum() < 0:
            normal, cross = -normal, -cross
        self.points = np.vstack([points, points[faces].mean(1)])
        self.normals = unit(np.vstack([normal, cross]))
        self.skin = len(self.points)
        self.tree = cKDTree(self.points)

    def lay(self, garment, start, end=None):
        """Add the garment's vertices from start to end as a new outer layer."""
        points = np.asarray(garment.p[start:end], dtype=float)
        if not len(points):
            return
        faces = np.asarray(garment.f)
        last = len(garment.p) if end is None else end
        faces = faces[(faces[:, 0] >= start) & (faces[:, 0] < last)] - start
        cross = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
        normal = np.zeros_like(points)
        for k in range(3):
            np.add.at(normal, faces[:, k], cross)
        normal = unit(normal)
        # Whichever way a panel is wound, out is away from the skin.
        _, near = cKDTree(self.points[:self.skin]).query(points)
        away = self.normals[near]
        normal[(normal * away).sum(1) < 0] *= -1
        dead = np.linalg.norm(normal, axis=1) < .5
        normal[dead] = away[dead]
        self.points = np.vstack([self.points, points])
        self.normals = np.vstack([self.normals, normal])
        self.tree = cKDTree(self.points)

    def depth(self, points):
        """Signed distance outside the nearest surface, and which sample that was."""
        _, near = self.tree.query(points)
        return ((points - self.points[near]) * self.normals[near]).sum(1), near

    def clear(self, points, margin, rounds=4):
        """Move points out until each is at least margin from what lies beneath."""
        points = np.array(points, dtype=float)
        flat = points.reshape(-1, 3)
        margin = np.broadcast_to(np.asarray(margin, dtype=float), flat.shape[:1])
        for _ in range(rounds):
            depth, near = self.depth(flat)
            short = np.clip(margin - depth, 0, None)
            if short.max() < 1e-5:
                break
            flat += self.normals[near] * short[:, None]
        return flat.reshape(points.shape)


def settle(grid, env, margin, rounds=3, closed=False, keep=()):
    """Smooth a grid of points and keep it clear of what lies beneath."""
    grid = np.array(grid, dtype=float)
    for _ in range(rounds):
        padded = np.pad(grid, ((1, 1), (1, 1), (0, 0)), mode='edge')
        if closed:
            padded[:, 0] = padded[:, -3]
            padded[:, -1] = padded[:, 2]
        mean = (padded[:-2, 1:-1] + padded[2:, 1:-1] + padded[1:-1, :-2] + padded[1:-1, 2:]) / 4
        fresh = .5 * grid + .5 * mean
        for rows in keep:
            fresh[rows] = grid[rows]
        grid = env.clear(fresh, margin)
        if closed:
            grid[:, -1] = grid[:, 0]
    return grid


def sampler(grid, closed=False):
    """A grid of points as a function of u and v from 0 to 1."""
    grid = np.asarray(grid, dtype=float)
    m, n = grid.shape[0] - 1, grid.shape[1] - 1

    def at(u, v):
        u = u % 1. if closed else min(max(u, 0.), 1.)
        x, y = u * n, min(max(v, 0.), 1.) * m
        i, j = min(int(x), n - 1), min(int(y), m - 1)
        a, b = x - i, y - j
        return (grid[j, i] * (1 - a) + grid[j, i + 1] * a) * (1 - b) + (grid[j + 1, i] * (1 - a) + grid[j + 1, i + 1] * a) * b
    return at


def normals(grid, closed=False, smooth=0):
    """Unit normals of a grid, on the side that Garment.grid draws by default.

    closed says the last column repeats the first; smooth averages each normal
    with its neighbours that many times, which steadies whatever is laid on a
    creased surface."""
    if closed:
        ring = np.concatenate([grid[:, -2:-1], grid, grid[:, 1:2]], axis=1)
        across = np.gradient(ring, axis=1)[:, 1:-1]
    else:
        across = np.gradient(grid, axis=1)
    out = unit(np.cross(np.gradient(grid, axis=0), across))
    for _ in range(smooth):
        padded = np.pad(out, ((1, 1), (1, 1), (0, 0)), mode='edge')
        if closed:
            padded[:, 0] = padded[:, -3]
            padded[:, -1] = padded[:, 2]
        out = unit(out + padded[:-2, 1:-1] + padded[2:, 1:-1] + padded[1:-1, :-2] + padded[1:-1, 2:])
        if closed:
            out[:, -1] = out[:, 0]
    return out


def table(g, n, m, fn):
    """Sample fn on the grid a panel of n by m takes at this level of detail."""
    a, b = max(3, round(n * g.rate)), max(2, round(m * g.rate))
    return np.array([[fn(i / a, j / b) for i in range(a + 1)] for j in range(b + 1)], dtype=float)


def sheet(g, grid, mat, flip=False, rect=(0, 0, 1, 1)):
    """Draw a sampled grid as one face."""
    b, a = grid.shape[0] - 1, grid.shape[1] - 1
    g.grid(a, b, lambda u, v: grid[round(v * b), round(u * a)], mat, flip, rect)


def slab(g, n, m, fn, mat, thick=.003, flip=False, lining=None, rect=(0, 0, 1, 1), rim=None, edges=(0, 1, 2, 3)):
    """A panel with a back and turned edges, such as felt or strap leather.

    fn(u, v) is the outer face. Returns that face as a function. edges lists
    which sides get an edge strip: 0 and 1 are u = 0 and 1, 2 and 3 are v."""
    outer = table(g, n, m, fn)
    b, a = outer.shape[0] - 1, outer.shape[1] - 1
    out = normals(outer) * (-1 if flip else 1)
    inner = outer - out * thick * g.s
    lining = mat if lining is None else lining
    rim = lining if rim is None else rim
    sheet(g, outer, mat, flip, rect)
    sheet(g, inner, lining, not flip, rect)
    x, y, w, h = rect
    for k in (0, 1):
        if k in edges:
            g.grid(1, b, lambda t, v: outer[round(v * b), k * a] * (1 - t) + inner[round(v * b), k * a] * t, rim, (k == 0) != flip, (x + w * k * .98, y, .02 * w, h))
        if k + 2 in edges:
            g.grid(a, 1, lambda u, t: outer[k * b, round(u * a)] * (1 - t) + inner[k * b, round(u * a)] * t, rim, (k == 0) != flip, (x, y + h * k * .98, w, .02 * h))
    return sampler(outer)


def hull(points):
    """Planes of the convex hull, as outward normals and offsets."""
    planes = ConvexHull(points).equations
    return planes[:, :3], planes[:, 3]


def reach(planes, origin, direction):
    """How far a ray from inside the hull travels before it leaves."""
    normal, offset = planes
    speed = normal @ direction
    gap = -(normal @ origin + offset)
    ahead = speed > 1e-9
    return float(np.min(gap[ahead] / speed[ahead]))


def arm(g, side):
    """The pattern of one sleeve: 1 is the wearer's left."""
    return g.b.pattern.sleeve(side)


def on_arm(g, side, t, angle, off=0.):
    """A point on the arm. t runs from shoulder to wrist; angle 0 is the top, a quarter turn the front."""
    cut = arm(g, side)
    return cut.center(t) + cut.radial @ (cut.radius(t, angle) + g.s * off * np.array([cos(angle), sin(angle)]))


def ragged(a, seed, depth=1., fine=1.):
    """A torn edge: how far the hem drops at angle a, as a share of depth."""
    tear = .5 * sin(5 * a + seed) + .27 * sin(11 * a + 2.3 * seed) + .16 * sin(23 * a + 4.1 * seed)
    notch = abs(sin(37 * a * fine + 5.7 * seed)) ** 6 - .25
    return depth * (.55 * tear + .45 * notch)


class group:
    """Mark what is drawn inside as one of the garment's cloth groups.

    0 is fitted to the body, 1 hangs from the waist and 2 from the shoulders.
    The two hanging groups follow the simulated skirt and mantle. 3 is fitted
    like 0 but worn over the mantle, such as a basket on the shoulders."""

    def __init__(self, g, kind):
        self.g, self.kind = g, kind

    def __enter__(self):
        self.start = len(self.g.p)

    def __exit__(self, *error):
        if not hasattr(self.g, 'groups'):
            self.g.groups = []
        self.g.groups.append((self.start, len(self.g.p), self.kind))


def outward(g, start, core):
    """Turn the faces drawn since vertex `start` so that they look away from core(point)."""
    first = len(g.f)
    while first and g.f[first - 1][0] >= start:
        first -= 1
    if first == len(g.f):
        return
    faces = np.asarray(g.f[first:])
    points = np.asarray(g.p[start:], dtype=float)
    f = faces - start
    cross = np.cross(points[f[:, 1]] - points[f[:, 0]], points[f[:, 2]] - points[f[:, 0]])
    middle = points[f].mean(1)
    if (cross * (middle - np.array([core(q) for q in middle]))).sum() < 0:
        g.f[first:] = [tuple(int(i) for i in row[::-1]) for row in faces]


def apart(position, normal, uv):
    """Nudge the cloth coordinates of vertices that are alike in every stream.

    Two panels that meet along an edge and map it alike can end with a vertex
    each at one place, with one normal and one coordinate. LSLib writes such
    twins but cannot read the model back. The game file keeps coordinates in
    half precision, so the nudge is a few steps of that."""
    uv = np.array(uv, dtype=np.float64)
    half = uv.astype(np.float16)
    key = np.column_stack([np.round(np.asarray(position, np.float64) * 1e5), half.astype(np.float64) * 1e6]).astype(np.int64)
    _, inverse, counts = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    inverse = inverse.ravel()
    twins = np.flatnonzero(counts[inverse] > 1)
    order = twins[np.argsort(inverse[twins], kind='stable')]
    if not len(order):
        return uv
    for cluster in np.split(order, np.flatnonzero(np.diff(inverse[order])) + 1):
        for k, vertex in enumerate(cluster[1:], 1):
            if (np.asarray(normal[vertex], np.float64) * normal[cluster[0]]).sum() < .999:
                continue
            step = 4 * float(np.spacing(np.float16(max(uv[vertex, 0], .01))))
            uv[vertex, 0] += -k * step if uv[vertex, 0] % .25 > .125 else k * step
    return uv
