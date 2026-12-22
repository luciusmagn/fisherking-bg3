"""One texture sheet per outfit, with every panel laid flat at its true size.

The tailoring code drops each panel into one of sixteen shared swatches, so a
cuff and a full skirt both receive the same square of cloth. Measured on the
fitted meshes the weave was stretched about twice over on the median face and
more than three times over on a fifth of the surface, and its scale changed
from panel to panel.

This module reads the fitted meshes back, recovers the panels the tailor
emitted, flattens each one with as little distortion as its shape allows and
packs them on a single sheet per outfit. Only texture coordinates and tangents
change. Positions, weights and vertex order stay as fitted, so the fits and
cloth bindings hold.

    python Wardrobe/Layout.py Ferryman        lay out one outfit
    python Wardrobe/Layout.py                 lay out all of them
    python Wardrobe/Layout.py --mend Ferryman fit panels that Outward turned into the sheet as laid out
"""
import os
# One maths thread per process. The tools run several processes side by side.
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
import json
import struct
import sys
from pathlib import Path

import numpy as np

OUT = Path('tools/armour/out')
SHEETS = OUT / 'sheets'
PIECES = ('', 'Legs', 'Boots', 'Head')
SWATCHES = 'blue orange brown linen wine rose ink quilt willow suede red ivory gold belt cord petal'.split()
# The tailor insets every swatch by this margin and uses the rest.
INSET, SPAN = .035, .93
# Beads, single stitches and end caps keep their old coordinates inside a
# reduced copy of the shared swatches. They need colour, not weave.
LEGACY = 1024
SHEET = 4096
GUTTER = 6


def titles():
    sys.path.insert(0, str(Path(__file__).parent))
    from Collections import collection, mannequin
    starters = dict(Ferryman='Wayfarer', Murmur='Enthraller', Ranks='Ruler', Coppicer='May', Watch='Warden')
    table = {title: mannequin[house] for title, house in starters.items()}
    for title, (house, _) in collection.items():
        table[title] = mannequin.get(title, mannequin[house])
    return table


def source(title, piece, code):
    """The multi-level model that Divine converts for the game."""
    folder = 'equipment' if piece else 'game'
    return OUT / folder / f'FK_{title}{piece}_{code}.glb'


class Model:
    """A GLB whose vertex streams can be rewritten in place."""
    kinds = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
    widths = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

    def __init__(self, path):
        self.path = Path(path)
        self.raw = bytearray(self.path.read_bytes())
        magic, version, _ = struct.unpack_from('<4sII', self.raw, 0)
        size, kind = struct.unpack_from('<I4s', self.raw, 12)
        assert magic == b'glTF' and version == 2 and kind == b'JSON', path
        self.doc = json.loads(bytes(self.raw[20:20 + size]))
        self.base = 28 + size

    def view(self, index):
        accessor = self.doc['accessors'][index]
        chunk = self.doc['bufferViews'][accessor['bufferView']]
        dtype = np.dtype(self.kinds[accessor['componentType']])
        width = self.widths[accessor['type']]
        start = self.base + chunk.get('byteOffset', 0) + accessor.get('byteOffset', 0)
        stride = chunk.get('byteStride', dtype.itemsize * width)
        return np.ndarray((accessor['count'], width), dtype, self.raw, start, (stride, dtype.itemsize))

    def meshes(self):
        """Visible meshes in export order. Simulation surfaces are skipped."""
        for index, mesh in enumerate(self.doc['meshes']):
            flags = mesh.get('extensions', {}).get('EXT_lslib_profile', {})
            if flags.get('ClothPhysics'):
                continue
            part = mesh['primitives'][0]
            a = part['attributes']
            corners = self.view(part['indices'])
            yield Mesh(index, mesh['name'], flags.get('LOD', 0),
                       self.view(a['POSITION']), self.view(a['NORMAL']), self.view(a['TANGENT']),
                       self.view(a['TEXCOORD_0']), corners.reshape(-1, 3))

    def save(self, path=None):
        Path(path or self.path).write_bytes(bytes(self.raw))


class Mesh:
    def __init__(self, index, name, level, position, normal, tangent, uv, faces):
        self.index, self.name, self.level = index, name, level
        self.position, self.normal, self.tangent, self.uv = position, normal, tangent, uv
        # The stored triangles, writable in place, and a working copy of them.
        self.corners = faces
        self.faces = faces.astype(np.int64)


class Patch:
    """One connected piece of a mesh: a grid from Garment.grid or a free triangulation."""

    def __init__(self, order, vertices, faces, mesh, weld):
        self.order = order
        self.vertices = vertices
        self.start = int(vertices[0])
        # Vertices the tailor duplicated at one place on the cloth solve as one.
        self.joined, self.weld = np.unique(weld[vertices], return_inverse=True)
        P = mesh.position[vertices].astype(np.float64)
        uv = mesh.uv[vertices].astype(np.float64)
        middle = (uv.min(0) + uv.max(0)) / 2
        self.cell = np.floor(middle * 4)
        self.swatch = int(self.cell[1] * 4 + self.cell[0])
        local = uv * 4 - self.cell
        # Coordinates the tailor passed to grid(): u across, v from the first row to the last.
        self.g = np.column_stack([(local[:, 0] - INSET) / SPAN, (1 - INSET - local[:, 1]) / SPAN])
        lo, hi = self.g.min(0), self.g.max(0)
        self.rect = (float(lo[0]), float(lo[1]), float(hi[0]), float(hi[1]))
        tri = mesh.position[faces].astype(np.float64)
        areas = .5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
        self.area = float(areas.sum())
        self.faces = faces
        mid = tri.mean(1)
        self.centre = (mid * areas[:, None]).sum(0) / max(self.area, 1e-12) if len(faces) else P.mean(0)
        self.n = self.m = 0
        size = len(vertices)
        contiguous = int(vertices[-1]) - self.start + 1 == size
        if contiguous and size >= 4 and len(self.joined) == size:
            v = uv[:, 1]
            change = np.flatnonzero(np.abs(v - v[0]) > 1e-7)
            row = int(change[0]) if len(change) else 0
            if row < 2 and len(faces):
                # A panel whose first row was re-spaced still starts with the cell (k, k+n+1, k+1).
                first = faces[(faces == self.start).any(axis=1)]
                row = int(first.max()) - self.start if len(first) else 0
            if row >= 2 and size % row == 0 and size // row >= 2:
                u = uv[:, 0].reshape(size // row, row)
                if np.allclose(u, u[0], atol=2e-6) and (np.diff(u[0]) > 0).all():
                    self.n, self.m = row - 1, size // row - 1
        self.grid = self.n > 0

    @property
    def cells(self):
        """Which way the cells of a grid run: True where the tailor asked for the reverse. None for a free cut."""
        if not self.grid:
            return None
        for corner in self.faces.tolist():
            if self.start in corner:
                return corner[(corner.index(self.start) + 1) % 3] == self.start + 1
        return None

    @property
    def trim(self):
        """Beads, single stitches and caps. Long piping and cords are panels."""
        return self.area < 8e-4 or (not self.grid and self.rect[2] - self.rect[0] < .11)

    def local_faces(self):
        return np.searchsorted(self.vertices, self.faces)

    def welded(self, values):
        """One row per joined vertex, taken from any of its duplicates."""
        out = np.zeros((len(self.joined), values.shape[1]))
        out[self.weld] = values
        return out

    def param(self, rect=None, lattice=True):
        """Position of each vertex inside the panel, both axes from 0 to 1.

        A grid counts rows and columns. Anything else, or a grid being carried
        onto a panel that was cut freely, reads the tailor's own coordinates.
        """
        if self.grid and lattice:
            j, i = np.divmod(np.arange(len(self.vertices)), self.n + 1)
            return np.column_stack([i / self.n, j / self.m])
        u0, v0, u1, v1 = rect or self.rect
        return np.column_stack([(self.g[:, 0] - u0) / max(u1 - u0, 1e-9), (self.g[:, 1] - v0) / max(v1 - v0, 1e-9)])


def patches(mesh):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    count = len(mesh.position)
    f = mesh.faces
    i = np.concatenate([f[:, 0], f[:, 1]])
    j = np.concatenate([f[:, 1], f[:, 2]])
    _, label = connected_components(coo_matrix((np.ones(len(i), bool), (i, j)), shape=(count, count)), directed=False)
    # The tailor cuts some panels into pieces that meet edge to edge with the
    # same cloth coordinates, such as a trouser leg at the boot line. Join
    # those so the weave runs through. A hem turned back over its own panel
    # also meets it edge to edge, but lies on the same region of the swatch,
    # and stays a separate piece.
    keyed = np.round(np.column_stack([mesh.position, mesh.uv]).astype(np.float64) * 2e5).astype(np.int64)
    _, weld = np.unique(keyed, axis=0, return_inverse=True)
    weld = weld.ravel()
    pieces = int(label.max()) + 1
    low = np.full((pieces, 2), np.inf)
    high = np.full((pieces, 2), -np.inf)
    uv = mesh.uv.astype(np.float64)
    np.minimum.at(low, label, uv)
    np.maximum.at(high, label, uv)
    order = np.argsort(weld, kind='stable')
    same = weld[order][1:] == weld[order][:-1]
    pairs = np.unique(np.sort(np.column_stack([label[order][:-1][same], label[order][1:][same]]), axis=1), axis=0)
    parent = np.arange(pieces)

    def root(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    for a, b in pairs.tolist():
        if a == b:
            continue
        overlap = np.clip(np.minimum(high[a], high[b]) - np.maximum(low[a], low[b]), 0, None).prod()
        smaller = min((high[a] - low[a]).prod(), (high[b] - low[b]).prod())
        if overlap <= .02 * smaller:
            ra, rb = root(a), root(b)
            if ra != rb:
                parent[max(ra, rb)] = min(ra, rb)
    label = np.array([root(k) for k in range(pieces)])[label]
    used = np.zeros(count, bool)
    used[f.ravel()] = True
    order = np.argsort(label, kind='stable')
    bounds = np.flatnonzero(np.diff(label[order])) + 1
    groups = [g for g in np.split(order, bounds) if used[g].any()]
    groups.sort(key=lambda g: g[0])
    face_order = np.argsort(label[f[:, 0]], kind='stable')
    face_label = label[f[face_order, 0]]
    cuts = np.flatnonzero(np.diff(face_label)) + 1
    by_label = {int(face_label[s[0]]): f[face_order[s]] for s in np.split(np.arange(len(f)), cuts) if len(s)}
    return [Patch(k, g, by_label[int(label[g[0]])], mesh, weld) for k, g in enumerate(groups)]


def frames(P, faces):
    """Each triangle laid flat in its own plane, wound as on the surface."""
    a, b, c = P[faces[:, 0]], P[faces[:, 1]], P[faces[:, 2]]
    e1, e2 = b - a, c - a
    length = np.linalg.norm(e1, axis=1)
    ex = e1 / np.maximum(length, 1e-12)[:, None]
    normal = np.cross(e1, e2)
    double = np.linalg.norm(normal, axis=1)
    ey = np.cross(normal / np.maximum(double, 1e-18)[:, None], ex)
    x = np.zeros((len(faces), 3, 2))
    x[:, 1, 0] = length
    x[:, 2, 0] = (e2 * ex).sum(1)
    x[:, 2, 1] = (e2 * ey).sum(1)
    return x, double / 2


def conformal(P, faces):
    """Least squares conformal map. Angles are kept, scale is free."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve
    x, area = frames(P, faces)
    count = len(P)
    # Two pins fix position, turn and scale. Take the pair farthest apart.
    first = int(np.argmax(np.linalg.norm(P - P.mean(0), axis=1)))
    second = int(np.argmax(np.linalg.norm(P - P[first], axis=1)))
    scale = 1 / np.sqrt(np.maximum(2 * area, 1e-18))
    rows, cols, vals = [], [], []
    t = np.arange(len(faces))
    for k in range(3):
        w = (x[:, (k + 2) % 3] - x[:, (k + 1) % 3]) * scale[:, None]
        v = faces[:, k]
        rows += [2 * t, 2 * t, 2 * t + 1, 2 * t + 1]
        cols += [2 * v, 2 * v + 1, 2 * v, 2 * v + 1]
        vals += [w[:, 0], -w[:, 1], w[:, 1], w[:, 0]]
    A = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(2 * len(faces), 2 * count)).tocsc()
    pinned = np.array([2 * first, 2 * first + 1, 2 * second, 2 * second + 1])
    free = np.setdiff1d(np.arange(2 * count), pinned)
    target = np.array([0., 0., np.linalg.norm(P[second] - P[first]), 0.])
    rhs = -(A[:, pinned] @ target)
    left = A[:, free]
    solution = spsolve((left.T @ left).tocsc() + 1e-12 * _eye(len(free)), left.T @ rhs)
    flat = np.zeros(2 * count)
    flat[pinned] = target
    flat[free] = solution
    return flat.reshape(count, 2)


def _eye(n):
    from scipy.sparse import identity
    return identity(n, format='csc')


def rigid(P, faces, start, rounds=12):
    """As-rigid-as-possible refinement: trade a little angle for even scale."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import factorized
    x, area = frames(P, faces)
    count = len(P)
    # Cotangent of the angle opposite each directed edge i -> j.
    weights = np.zeros((len(faces), 3))
    for k in range(3):
        p, q = x[:, (k + 1) % 3] - x[:, k], x[:, (k + 2) % 3] - x[:, k]
        weights[:, k] = (p * q).sum(1) / np.maximum(np.abs(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]), 1e-12)
    weights = np.clip(weights, 1e-4, 1e3)
    i = np.concatenate([faces[:, (k + 1) % 3] for k in range(3)])
    j = np.concatenate([faces[:, (k + 2) % 3] for k in range(3)])
    w = np.concatenate([weights[:, k] for k in range(3)])
    L = coo_matrix((np.concatenate([w, w, -w, -w]), (np.concatenate([i, j, i, j]), np.concatenate([i, j, j, i]))), shape=(count, count)).tocsc()
    keep = np.arange(1, count)
    solve = factorized(L[keep][:, keep].tocsc())
    u = start.copy()
    for _ in range(rounds):
        S = np.zeros((len(faces), 2, 2))
        for k in range(3):
            a, b = (k + 1) % 3, (k + 2) % 3
            du = u[faces[:, a]] - u[faces[:, b]]
            dx = x[:, a] - x[:, b]
            S += weights[:, k, None, None] * du[:, :, None] * dx[:, None, :]
        left, _, right = np.linalg.svd(S)
        flip = np.linalg.det(left @ right) < 0
        left[flip, :, 1] *= -1
        R = left @ right
        rhs = np.zeros((count, 2))
        for k in range(3):
            a, b = (k + 1) % 3, (k + 2) % 3
            term = weights[:, k, None] * np.einsum('tij,tj->ti', R, x[:, a] - x[:, b])
            np.add.at(rhs, faces[:, a], term)
            np.add.at(rhs, faces[:, b], -term)
        anchor = u[0].copy()
        rhs = rhs[keep] - (L[keep][:, [0]] @ anchor[None, :])
        u[keep] = np.column_stack([solve(rhs[:, 0]), solve(rhs[:, 1])])
        u[0] = anchor
    return u


def distortion(P, faces, flat):
    """Median and worst-tenth texel stretch, and the share of faces folded over."""
    x, area = frames(P, faces)
    ok = area > 1e-14
    d1, d2 = flat[faces[:, 1]] - flat[faces[:, 0]], flat[faces[:, 2]] - flat[faces[:, 0]]
    s1, s2 = x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]
    det = s1[:, 0] * s2[:, 1] - s1[:, 1] * s2[:, 0]
    det = np.where(np.abs(det) < 1e-18, 1e-18, det)
    # Jacobian of flat with respect to the triangle's own plane.
    J = np.empty((len(faces), 2, 2))
    J[:, :, 0] = (d1 * s2[:, 1:2] - d2 * s1[:, 1:2]) / det[:, None]
    J[:, :, 1] = (d2 * s1[:, 0:1] - d1 * s2[:, 0:1]) / det[:, None]
    singular = np.linalg.svd(J[ok], compute_uv=False)
    ratio = singular[:, 0] / np.maximum(singular[:, 1], 1e-12)
    folded = float((area[ok] * (np.linalg.det(J[ok]) <= 0)).sum() / area[ok].sum())
    return quantile(ratio, area[ok], .5), quantile(ratio, area[ok], .9), folded, float((area[ok] * singular.prod(1)).sum() / area[ok].sum())


def level(P, shape):
    """Lay a grid flat row by row. Each row keeps its measured length and stays straight."""
    points = P.reshape(*shape, 3)
    across = np.linalg.norm(np.diff(points, axis=1), axis=2)
    along = np.linalg.norm(np.diff(points, axis=0), axis=2)
    y = np.concatenate([[0.], np.cumsum(along.mean(axis=1))])
    x = np.concatenate([np.zeros((shape[0], 1)), np.cumsum(across, axis=1)], axis=1)
    n = shape[1] - 1
    x -= (.5 * (x[:, n // 2] + x[:, (n + 1) // 2]))[:, None]
    return np.stack([x, np.broadcast_to(y[:, None], x.shape)], axis=2).reshape(-1, 2)


def flatten(P, faces, q, shape=None, weld=None):
    """Lay one panel flat, in centimetres, with the tailor's upward direction up.

    Tries the low-distortion solve first. A panel that folds over itself or
    overlaps when flattened falls back to straight rows for a grid, or to the
    tailor's own parameters scaled to the measured size of the cloth.
    """
    x, area = frames(P, faces)
    good = area > 1e-14
    faces = faces[good]
    total = float(area[good].sum())
    result = None
    try:
        flat = rigid(P, faces, conformal(P, faces))
        mid, far, folded, grown = distortion(P, faces, flat)
        if np.isfinite(flat).all() and folded < .01 and far < 2.5 and .8 < grown < 1.25 and not overlapping(flat, faces, total):
            result = flat
    except Exception:
        result = None
    if result is not None and shape is not None and (result.max(0) - result.min(0)).prod() > 2.2 * total:
        # A ring, a cord or a ball unrolls into an arc or a star that leaves
        # most of its place on the sheet empty. Straight rows keep each
        # row's own length and pack as tightly as the cloth allows.
        result = None
    if result is None:
        d1, d2 = q[faces[:, 1]] - q[faces[:, 0]], q[faces[:, 2]] - q[faces[:, 0]]
        e1, e2 = P[faces[:, 1]] - P[faces[:, 0]], P[faces[:, 2]] - P[faces[:, 0]]
        det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
        ok = np.abs(det) > 1e-12
        w = area[good][ok]
        if shape is not None:
            # Rows are counted in the tailor's order. The points arrive in
            # joined order, which sorts them by where they are.
            if weld is None:
                result = level(P, shape)
            else:
                result = np.zeros((len(P), 2))
                result[weld] = level(P[weld], shape)
        else:
            du = (e1[ok] * d2[ok, 1:2] - e2[ok] * d1[ok, 1:2]) / det[ok, None]
            dv = (e2[ok] * d1[ok, 0:1] - e1[ok] * d2[ok, 0:1]) / det[ok, None]
            wide = np.sqrt((w * (du * du).sum(1)).sum() / w.sum())
            tall = np.sqrt((w * (dv * dv).sum(1)).sum() / w.sum())
            result = np.column_stack([q[:, 0] * wide, q[:, 1] * tall])
        # Mirror across the panel when the faces are wound the other way,
        # so the front of the cloth always faces the reader of the sheet.
        if (w * np.sign(det[ok])).sum() < 0:
            result = result * [-1., 1.]
        return result * 100, False
    # Turn the sheet so the tailor's v axis points up, then keep the faces
    # wound the same way on every panel for a consistent tangent frame.
    centred = result - result.mean(0)
    lift = q[:, 1] - q[:, 1].mean()
    direction = (centred * lift[:, None]).sum(0)
    angle = np.arctan2(direction[0], direction[1])
    c, s = np.cos(angle), np.sin(angle)
    turned = centred @ np.array([[c, s], [-s, c]])
    return turned * 100, True


def overlapping(flat, faces, total):
    """True when distinct parts of the flattened panel land on each other."""
    from PIL import Image, ImageDraw
    low = flat.min(0)
    # Stretch the panel to a square first. Overlap survives that, and a long
    # strip of piping still covers enough pixels to be measured.
    scale = 380 / np.maximum(flat.max(0) - low, 1e-9)
    pts = (flat - low) * scale + 2
    image = Image.new('1', (386, 386))
    draw = ImageDraw.Draw(image)
    for tri in pts[faces]:
        draw.polygon([tuple(p) for p in tri], fill=1)
    covered = np.asarray(image).sum() / (scale[0] * scale[1])
    return covered < .93 * total


def stretch(position, uv, faces, sheet):
    """Texel shape per face: (longer side / shorter side, texels per cm, area)."""
    P = position.astype(np.float64)
    U = uv.astype(np.float64) * np.asarray(sheet, float)
    e1, e2 = P[faces[:, 1]] - P[faces[:, 0]], P[faces[:, 2]] - P[faces[:, 0]]
    d1, d2 = U[faces[:, 1]] - U[faces[:, 0]], U[faces[:, 2]] - U[faces[:, 0]]
    det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    area = .5 * np.linalg.norm(np.cross(e1, e2), axis=1)
    ok = (np.abs(det) > 1e-9) & (area > 1e-12)
    du = (e1[ok] * d2[ok, 1:2] - e2[ok] * d1[ok, 1:2]) / det[ok, None]
    dv = (e2[ok] * d1[ok, 0:1] - e1[ok] * d2[ok, 0:1]) / det[ok, None]
    E, G, F = (du * du).sum(1), (dv * dv).sum(1), (du * dv).sum(1)
    half, prod = (E + G) / 2, E * G - F * F
    root = np.sqrt(np.maximum(half * half - prod, 0))
    long, short = np.sqrt(half + root), np.sqrt(np.maximum(half - root, 1e-30))
    return long / short, 1 / (np.sqrt(long * short) * 100), area[ok]


def quantile(values, weights, q):
    order = np.argsort(values)
    total = np.cumsum(weights[order])
    return float(values[order][min(len(order) - 1, np.searchsorted(total, q * total[-1]))])


class Bin:
    """Maximal rectangles, best short side fit. A box may be turned a quarter circle."""

    def __init__(self, width, height):
        self.free = [(0, 0, width, height)]

    def place(self, w, h, turn=False):
        best = None
        for x, y, fw, fh in self.free:
            for turned, (bw, bh) in enumerate(((w, h), (h, w))[:2 if turn else 1]):
                if bw <= fw and bh <= fh:
                    score = (min(fw - bw, fh - bh), max(fw - bw, fh - bh), y, x)
                    if best is None or score < best[0]:
                        best = (score, x, y, bw, bh, bool(turned))
        if best is None:
            return None
        _, x, y, w, h, turned = best
        fresh = []
        for fx, fy, fw, fh in self.free:
            if x >= fx + fw or x + w <= fx or y >= fy + fh or y + h <= fy:
                fresh.append((fx, fy, fw, fh))
                continue
            if x > fx:
                fresh.append((fx, fy, x - fx, fh))
            if x + w < fx + fw:
                fresh.append((x + w, fy, fx + fw - x - w, fh))
            if y > fy:
                fresh.append((fx, fy, fw, y - fy))
            if y + h < fy + fh:
                fresh.append((fx, y + h, fw, fy + fh - y - h))
        fresh.sort(key=lambda r: -r[2] * r[3])
        kept = []
        for r in fresh:
            if not any(k[0] <= r[0] and k[1] <= r[1] and k[0] + k[2] >= r[0] + r[2] and k[1] + k[3] >= r[1] + r[3] for k in kept):
                kept.append(r)
        self.free = kept
        return x, y, turned


def pack(sizes, width, height, reserved):
    """Largest common scale at which every box fits. Sizes are in centimetres."""
    order = sorted(range(len(sizes)), key=lambda k: -max(sizes[k]))

    def attempt(scale):
        page = Bin(width, height)
        assert page.place(*reserved)[:2] == (0, 0)
        spots = [None] * len(sizes)
        for k in order:
            w = int(np.ceil(sizes[k][0] * scale)) + 2 * GUTTER
            h = int(np.ceil(sizes[k][1] * scale)) + 2 * GUTTER
            spot = page.place(w, h, turn=True)
            if spot is None:
                return None
            spots[k] = (spot[0] + GUTTER, spot[1] + GUTTER, spot[2])
        return spots

    low, high = .5, 80.
    best = attempt(low)
    assert best is not None, 'The panels do not fit on the sheet at all.'
    for _ in range(18):
        mid = (low + high) / 2
        spots = attempt(mid)
        if spots is None:
            high = mid
        else:
            low, best = mid, spots
    return low, best


def hidden(sky):
    """Share of the sheet a panel earns from how much open sky it sees."""
    return 1. if sky >= .25 else .8 if sky >= .15 else .6 if sky >= .06 else .4


def compose(title, code=None, sheet=(SHEET, SHEET)):
    """Lay out the reference fit of one outfit. Returns metadata and arrays.

    With a sky measurement from Shade.py beside the layout, linings that are
    never seen give part of their share of the sheet to the cloth in front.
    """
    import Looks
    code = code or titles()[title]
    width, height = sheet
    measured = SHEETS / (title + '.sky.npz')
    sky = np.load(measured) if measured.exists() else None
    panels, flats, sizes = [], {}, []
    for piece in PIECES:
        model = Model(source(title, piece, code))
        mesh = next(model.meshes())
        seen = sky[piece or 'Body'] / 255. if sky is not None else None
        cut = [patch for patch in patches(mesh) if not patch.trim]
        lights = {patch.order: float(seen[patch.vertices].mean()) if seen is not None else 1. for patch in cut}
        # Small panels of one kind, such as the scales of a pauldron, keep one
        # size between them: that of the one seen best.
        kinds = {}
        for patch in cut:
            if patch.grid and patch.area < .04:
                kinds.setdefault((patch.swatch, patch.n, patch.m, patch.cells, tuple(round(x, 2) for x in patch.rect)), []).append(patch.order)
        best = {order: max(lights[o] for o in orders) for orders in kinds.values() if len(orders) > 2 for order in orders}
        for patch in cut:
            ident = f'{piece or "Body"}{patch.order}'
            light = lights[patch.order]
            weight = hidden(best.get(patch.order, light)) * Looks.look(title, piece, SWATCHES[patch.swatch]).get('share', 1.)
            P = patch.welded(mesh.position[patch.vertices].astype(np.float64))
            flat, solved = flatten(P, patch.weld[patch.local_faces()], patch.welded(patch.param()),
                                   (patch.m + 1, patch.n + 1) if patch.grid else None, patch.weld)
            flat = flat[patch.weld] * weight
            flat = flat - flat.min(0)
            span = flat.max(0)
            flats[ident] = flat.astype(np.float32)
            # Keep the cut itself. Once the models move to the sheet their old
            # coordinates are gone, and the painter still needs each panel.
            flats[ident + '.v'] = patch.vertices.astype(np.int32)
            flats[ident + '.f'] = patch.local_faces().astype(np.int32)
            flats[ident + '.q'] = patch.param().astype(np.float32)
            flats[ident + '.w'] = patch.weld.astype(np.int32)
            sizes.append((max(float(span[0]), .25), max(float(span[1]), .25)))
            panels.append(dict(id=ident, piece=piece, order=patch.order, start=patch.start, count=len(patch.vertices),
                               n=patch.n, m=patch.m, swatch=patch.swatch, rect=[round(x, 5) for x in patch.rect],
                               area=round(patch.area * 1e4, 2), centre=[round(float(x), 5) for x in patch.centre],
                               solved=bool(solved), weight=weight, sky=round(light, 3)))
    scale, spots = pack(sizes, width, height, (LEGACY, LEGACY))
    for panel, spot, size in zip(panels, spots, sizes):
        if spot[2]:
            # A quarter turn keeps the winding: (x, y) -> (y, width - x).
            flat = flats[panel['id']]
            flats[panel['id']] = np.column_stack([flat[:, 1], size[0] - flat[:, 0]]).astype(np.float32)
            size = (size[1], size[0])
        panel['turned'] = bool(spot[2])
        panel['size'] = [round(size[0], 3), round(size[1], 3)]
        panel['box'] = [int(spot[0]), int(spot[1]), int(np.ceil(size[0] * scale)), int(np.ceil(size[1] * scale))]
    meta = dict(title=title, code=code, sheet=[width, height], scale=round(scale, 5), legacy=[0, 0, LEGACY, LEGACY], panels=panels)
    if title in Looks.OWN:
        half = LEGACY // 2
        meta['trims'] = {piece or 'Body': [half * (k % 2), half * (k // 2), half, half] for k, piece in enumerate(PIECES)}
    return meta, flats


def save(meta, flats):
    SHEETS.mkdir(parents=True, exist_ok=True)
    (SHEETS / (meta['title'] + '.json')).write_text(json.dumps(meta, indent=1))
    np.savez_compressed(SHEETS / (meta['title'] + '.npz'), **flats)


def load(title):
    meta = json.loads((SHEETS / (title + '.json')).read_text())
    with np.load(SHEETS / (title + '.npz')) as data:
        flats = {key: data[key] for key in data.files}
    return meta, flats


def mend(title):
    """Fit panels that Outward turned round into a sheet that is already laid out.

    A turned panel lies mirrored in its place, and one that was taken for a
    lining was given less room than it needs. Each is mirrored back and, where
    the sheet has free places for all panels of its kind, moved there at its
    proper size. Nothing else moves, so only the models that hold such panels
    change.
    """
    from Outward import listed
    meta, flats = load(title)
    width, height = meta['sheet']
    scale = meta['scale']
    sky = np.load(SHEETS / (title + '.sky.npz'))
    named = {(name, row['order']) for name, rows in listed().get(title, {}).items() for row in rows}
    turned = []
    for piece in PIECES:
        mesh = next(Model(source(title, piece, meta['code'])).meshes())
        seen = sky[piece or 'Body'] / 255.
        mine = [p for p in meta['panels'] if p['piece'] == piece]
        inside = np.full(len(mesh.position), -1)
        for k, panel in enumerate(mine):
            inside[flats[panel['id'] + '.v']] = k
        owner = inside[mesh.faces[:, 0]]
        for k, panel in enumerate(mine):
            if (piece or 'Body', panel['order']) not in named:
                continue
            members = flats[panel['id'] + '.v']
            local = np.searchsorted(members, mesh.faces[owner == k])
            flat = flats[panel['id']].astype(np.float64)
            e1, e2 = flat[local[:, 1]] - flat[local[:, 0]], flat[local[:, 2]] - flat[local[:, 0]]
            # Flattened panels run the same way round as their faces. One that does not has been turned since.
            if (e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum() < 0:
                flat[:, 0] = flat[:, 0].max() - flat[:, 0]
                flats[panel['id']] = flat.astype(np.float32)
                flats[panel['id'] + '.f'] = local.astype(np.int32)
                panel['sky'] = round(float(seen[members].mean()), 3)
                turned.append(panel)
    taken = np.zeros((height, width), bool)
    lx, ly, lw, lh = meta['legacy']
    taken[ly:ly + lh, lx:lx + lw] = True
    for p in meta['panels']:
        x, y, w, h = p['box']
        taken[y:y + h, x:x + w] = True

    def seat(room, w, h):
        """The first free place for a box with a gutter all round, or None."""
        total = np.zeros((height + 1, width + 1), np.int32)
        total[1:, 1:] = room.cumsum(0, dtype=np.int32).cumsum(1, dtype=np.int32)
        a, b = h + 2 * GUTTER, w + 2 * GUTTER
        if a > height or b > width:
            return None
        window = total[a:, b:] - total[:-a, b:] - total[a:, :-b] + total[:-a, :-b]
        free = np.flatnonzero(window.ravel() == 0)
        if not len(free):
            return None
        y, x = divmod(int(free[0]), window.shape[1])
        return x + GUTTER, y + GUTTER

    # Panels of one kind, such as the scales of a pauldron, keep one size between them.
    kinds = {}
    for panel in turned:
        kinds.setdefault((panel['piece'], panel['swatch'], panel['n'], panel['m']) if panel['n'] else panel['id'], []).append(panel)
    moved = 0
    for members in sorted(kinds.values(), key=lambda group: -sum(p['area'] for p in group)):
        now = members[0]['weight']
        wanted = max(hidden(p['sky']) for p in members)
        for weight in (wanted, .8, .6):
            if weight <= now or weight > wanted:
                continue
            room = taken.copy()
            for p in members:
                x, y, w, h = p['box']
                room[y:y + h, x:x + w] = False
            spots = []
            for p in sorted(members, key=lambda p: -p['size'][0] * p['size'][1]):
                grow = weight / p['weight']
                w, h = int(np.ceil(p['size'][0] * grow * scale)), int(np.ceil(p['size'][1] * grow * scale))
                spot = seat(room, w, h)
                if spot is None:
                    break
                room[spot[1]:spot[1] + h, spot[0]:spot[0] + w] = True
                spots.append((p, spot[0], spot[1], w, h))
            if len(spots) == len(members):
                taken = room
                for p, x, y, w, h in spots:
                    grow = weight / p['weight']
                    flats[p['id']] = (flats[p['id']].astype(np.float64) * grow).astype(np.float32)
                    p['weight'] = weight
                    p['size'] = [round(p['size'][0] * grow, 3), round(p['size'][1] * grow, 3)]
                    p['box'] = [x, y, w, h]
                moved += len(members)
                break
    save(meta, flats)
    return len(turned), moved


def trims(meta, piece):
    """Where one item's beads, stitches and caps sit on the sheet.

    Outfits with their own cut keep a quarter of the corner for each item, so
    that a bead on a boot can take the boot's leather and not the coat's."""
    return meta.get('trims', {}).get(piece or 'Body', meta['legacy'])


def place(panel, flat, scale, sheet):
    """Sheet coordinates (0 to 1) of the reference vertices of one panel.

    The flattened panel is turned half a circle, which keeps its winding and
    puts the tailor's upward direction at the top of the image.
    """
    x0, y0, w, h = panel['box']
    return np.column_stack([(x0 + w - flat[:, 0] * scale) / sheet[0], (y0 + h - flat[:, 1] * scale) / sheet[1]])


def carry(panel, flat, scale, sheet, q, reference):
    """Sheet coordinates for another fit or level of the same panel."""
    target = place(panel, flat, scale, sheet)
    if panel['n']:
        rows, cols = panel['m'], panel['n']
        grid = target.reshape(rows + 1, cols + 1, 2)
        fj, fi = np.clip(q[:, 1], 0, 1) * rows, np.clip(q[:, 0], 0, 1) * cols
        j = np.clip(np.floor(fj).astype(int), 0, rows - 1)
        i = np.clip(np.floor(fi).astype(int), 0, cols - 1)
        b, a = (fj - j)[:, None], (fi - i)[:, None]
        return (grid[j, i] * (1 - a) + grid[j, i + 1] * a) * (1 - b) + (grid[j + 1, i] * (1 - a) + grid[j + 1, i + 1] * a) * b
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    inside = LinearNDInterpolator(reference, target)(q)
    missing = np.isnan(inside[:, 0])
    if missing.any():
        inside[missing] = NearestNDInterpolator(reference, target)(q[missing])
    return inside


def tangents(position, normal, uv, faces):
    """The same frame the tailor writes: tangent along +u, handedness -1."""
    P, N, U = position.astype(np.float32), normal.astype(np.float32), uv.astype(np.float32)
    da, db = P[faces[:, 1]] - P[faces[:, 0]], P[faces[:, 2]] - P[faces[:, 0]]
    s1, t1 = (U[faces[:, 1]] - U[faces[:, 0]]).T
    s2, t2 = (U[faces[:, 2]] - U[faces[:, 0]]).T
    tan = (da * t2[:, None] - db * t1[:, None]) * np.sign(s1 * t2 - s2 * t1)[:, None]
    T = np.zeros_like(P)
    for k in range(3):
        np.add.at(T, faces[:, k], tan)
    T = T - N * (T * N).sum(1, keepdims=True)
    length = np.linalg.norm(T, axis=1, keepdims=True)
    T = T / np.maximum(length, 1e-10)
    # Where the faces around a vertex cancel out, take any direction in the
    # surface. A tangent off the surface would bend the stored normal.
    lost = length[:, 0] < 1e-6
    if lost.any():
        axis = np.eye(3, dtype=np.float32)[np.abs(N[lost]).argmin(axis=1)]
        spare = np.cross(N[lost], axis)
        T[lost] = spare / np.maximum(np.linalg.norm(spare, axis=1, keepdims=True), 1e-10)
    return np.column_stack([T, -np.ones(len(T), np.float32)])


def alike(patch, panel, slack=.09):
    """Whether a patch could be another fit or level of a panel of the layout."""
    if patch.swatch != panel['swatch']:
        return False
    a, b = patch.rect, panel['rect']
    if patch.grid and panel['n']:
        # Piping takes a strip of the swatch as long as its number of rings,
        # which changes with the level of detail. Compare where it starts.
        piping = b[2] - b[0] < .11
        return all(abs(a[k] - b[k]) < slack for k in (0, 1, 2)) and (piping or abs(a[3] - b[3]) < slack)
    # A free triangulation can arrive in two halves at a reduced level, or as
    # a plain grid over the same region of the swatch.
    return a[0] > b[0] - slack and a[1] > b[1] - slack and a[2] < b[2] + slack and a[3] < b[3] + slack


def assign(every, panels, reference=None):
    """Match the patches of one mesh to the panels of the layout.

    The reference fit matches by position in the tailor's output, and another
    body at full detail usually does too. Reduced levels emit fewer patches, so
    they are paired with the full-detail mesh of the same body by swatch region
    and by where the panel sits.
    """
    from scipy.optimize import linear_sum_assignment
    if reference is None:
        by_order = {p['order']: p for p in panels}
        direct = {p.order: by_order[p.order] for p in every if p.order in by_order and alike(p, by_order[p.order])
                  and (not p.grid or p.n == by_order[p.order]['n'])}
        if len(direct) == len(panels):
            return direct
        pool = [(p, np.array(p['centre'])) for p in panels]
        # Another body: compare positions relative to the height of the garment.
        low = min(p.centre[1] for p in every)
        high = max(p.centre[1] for p in every)
        ref_low, ref_high = min(c[1] for _, c in pool), max(c[1] for _, c in pool)
        ratio = (ref_high - ref_low) / max(high - low, 1e-6)

        limit = .2

        def norm(c):
            return np.array([c[0] * ratio, ref_low + (c[1] - low) * ratio, c[2] * ratio])
    else:
        pool = reference
        limit = .1

        def norm(c):
            return c
    result = {}
    for swatch in {p['swatch'] for p, _ in pool}:
        choices = [(p, c) for p, c in pool if p['swatch'] == swatch]
        local = []
        for p in every:
            if p.swatch != swatch:
                continue
            fits = [(np.linalg.norm(norm(p.centre) - c), k) for k, (panel, c) in enumerate(choices) if alike(p, panel)]
            if not fits:
                continue
            if p.grid:
                local.append(p)
            elif min(fits)[0] < limit:
                # Several pieces of one free triangulation share its panel.
                result[p.order] = choices[min(fits)[1]][0]
        if not local:
            continue
        cost = np.array([[np.linalg.norm(norm(p.centre) - c) if alike(p, panel) else 1e3 for panel, c in choices] for p in local])
        rows, cols = linear_sum_assignment(cost)
        for r, c in zip(rows, cols):
            if cost[r, c] < limit:
                result[local[r].order] = choices[c][0]
    return result


def separate(position, normal, uv):
    """Nudge apart vertices that the game file would store identically.

    GR2 keeps texture coordinates in half precision. A ring flattens to a
    ring, so the two ends of its seam share a place on the sheet as well as in
    space. LSLib writes such twins but cannot read the model back.
    """
    uv = uv.astype(np.float64).copy()
    half = uv.astype(np.float16)
    key = np.column_stack([np.round(position.astype(np.float64) * 1e5), half.astype(np.float64) * 1e6]).astype(np.int64)
    _, inverse, counts = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    inverse = inverse.ravel()
    twins = np.flatnonzero(counts[inverse] > 1)
    order = twins[np.argsort(inverse[twins], kind='stable')]
    for group in np.split(order, np.flatnonzero(np.diff(inverse[order])) + 1):
        for k, vertex in enumerate(group[1:], 1):
            if (normal[vertex].astype(np.float64) * normal[group[0]]).sum() < .999:
                continue
            step = 4 * float(np.spacing(np.float16(max(uv[vertex, 0], .01))))
            uv[vertex, 0] += -k * step if uv[vertex, 0] > .5 else k * step
    # A second look. Twins whose first neighbour in that place faced another
    # way were passed over above, though they are alike among themselves.
    half = uv.astype(np.float16)
    key = np.column_stack([np.round(position.astype(np.float64) * 1e5), half.astype(np.float64) * 1e6, np.round(normal.astype(np.float64) * 127)]).astype(np.int64)
    _, inverse, counts = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    inverse = inverse.ravel()
    twins = np.flatnonzero(counts[inverse] > 1)
    order = twins[np.argsort(inverse[twins], kind='stable')]
    if len(order):
        for group in np.split(order, np.flatnonzero(np.diff(inverse[order])) + 1):
            for k, vertex in enumerate(group[1:], 1):
                step = 4 * float(np.spacing(np.float16(max(uv[vertex, 0], .01))))
                uv[vertex, 0] += -k * step if uv[vertex, 0] > .5 else k * step
    return uv


def fresh(mesh):
    """True while a mesh still carries the tailor's coordinates into the shared swatches."""
    local = (mesh.uv.astype(np.float64) * 4) % 1
    return bool(((local > .03) & (local < .97)).all(axis=1).mean() > .995)


def dress(model, meta, flats, piece):
    """Rewrite texture coordinates and tangents of every visible mesh in a model.

    The reference fit takes its coordinates straight from the layout. Other
    bodies and reduced levels are carried over panel by panel.
    """
    panels = [p for p in meta['panels'] if p['piece'] == piece]
    sheet = meta['sheet']
    lx, ly, lw, lh = trims(meta, piece)
    reference = None
    summary = []
    for mesh in model.meshes():
        assert fresh(mesh), f'{model.path.name} is already on its sheet'
        every = patches(mesh)
        matched = assign(every, panels, reference)
        if reference is None:
            reference = [(matched[p.order], p.centre) for p in every if p.order in matched]
        old = mesh.uv.astype(np.float64)
        new = np.column_stack([(lx + old[:, 0] * lw) / sheet[0], (ly + old[:, 1] * lh) / sheet[1]])
        covered = 0.
        for patch in every:
            panel = matched.get(patch.order)
            if panel is None:
                continue
            flat = flats[panel['id']]
            if len(flat) == len(patch.vertices) and patch.n == panel['n'] and patch.m == panel['m'] and patch.start == panel['start']:
                new[patch.vertices] = place(panel, flat, meta['scale'], sheet)
            else:
                new[patch.vertices] = carry(panel, flat, meta['scale'], sheet, patch.param(panel['rect'], lattice=bool(panel['n'])),
                                            flats[panel['id'] + '.q'].astype(np.float64))
            covered += patch.area
        total = sum(p.area for p in every)
        mesh.uv[:] = separate(mesh.position, mesh.normal, new).astype(np.float32)
        mesh.tangent[:] = tangents(mesh.position, mesh.normal, mesh.uv, mesh.faces)
        summary.append((mesh.name, mesh.level, len(every), len(matched), covered / max(total, 1e-12)))
    return summary


if __name__ == '__main__':
    wanted = [a for a in sys.argv[1:] if not a.startswith('-')] or list(titles())
    if '--mend' in sys.argv:
        for title in wanted:
            turned, moved = mend(title)
            print(f'{title}: {turned} turned panels mirrored back' + (f', {moved} of them given more room' if moved else ''), flush=True)
        sys.exit()
    for title in wanted:
        assert fresh(next(Model(source(title, '', titles()[title])).meshes())), f'{title} is already on its sheet. Lay out from freshly tailored models.'
        meta, flats = compose(title)
        save(meta, flats)
        solved = sum(p['solved'] for p in meta['panels'])
        ink = sum(p['area'] * p['weight'] ** 2 for p in meta['panels']) * meta['scale'] ** 2 / (meta['sheet'][0] * meta['sheet'][1])
        print(f"{title}: {len(meta['panels'])} panels ({solved} solved) at {meta['scale']:.2f} texels per cm, {ink * 100:.0f}% of the sheet is cloth", flush=True)
