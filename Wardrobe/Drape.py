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


def turnup(g, grid, mat, rows=1, thick=.003, closed=False, flip=False):
    """The under side of a hem: the lowest rows of a hanging cloth again, just inside it and facing the other way.

    grid is the cloth as drawn by sheet, hem first. A hem turned up at a slope
    of its own pokes out through pleats that stand steeper than it does, and
    the game then shows a hole there; this one lies along the cloth itself."""
    rows = min(rows, grid.shape[0] - 1)
    out = normals(grid, closed) * (-1 if flip else 1)
    under = grid[:rows + 1] - out[:rows + 1] * thick * g.s
    under[0] = grid[0]
    a = grid.shape[1] - 1
    g.grid(a, rows, lambda u, v: under[round(v * rows), round(u * a)], mat, not flip)


def samples(g, upto, step=.004):
    """Everything drawn up to vertex upto, and the body, as points a few millimetres apart."""
    faces = np.asarray(g.f)
    faces = faces[faces.max(1) < upto]
    corners = np.asarray(g.p, dtype=float)[faces]
    longest = np.max([np.linalg.norm(corners[:, k] - corners[:, (k + 1) % 3], axis=1) for k in range(3)], axis=0)
    steps = np.clip(np.ceil(longest / (step * g.s)), 2, 30).astype(int)
    found = [g.b.r.pos.astype(float)]
    for k in np.unique(steps):
        i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing='ij')
        ok = i + j <= k
        w = np.stack([1 - (i[ok] + j[ok]) / k, i[ok] / k, j[ok] / k], 1)
        found.append(np.einsum('sk,tkd->tsd', w, corners[steps == k]).reshape(-1, 3))
    return np.vstack(found)


def over_shoulder(g, cloth, fronts, rears, margin=.0085, m=18):
    """A strap over the shoulder from the top edge of a front to that of a back.

    fronts and rears are the points, one for each slice across the strap, where
    it starts and ends. Each slice is laid round the shoulder just outside
    whatever of cloth is outermost there, measured along rays from inside the
    shoulder, so a puffed sleeve or a collar beneath can never come through.
    Returns the grid, front to back by slice."""
    rows = []
    for front, rear in zip(fronts, rears):
        x = .5 * (front[0] + rear[0])
        centre = np.array([x, min(front[1], rear[1]) - .070 * g.s, .5 * (front[2] + rear[2])])
        slab_ = cloth[np.abs(cloth[:, 0] - x) < .005 * g.s]
        d = slab_[:, 1:] - centre[1:]
        angle, far = np.arctan2(d[:, 0], d[:, 1]), np.hypot(d[:, 0], d[:, 1])
        ends = [np.arctan2(q[1] - centre[1], q[2] - centre[2]) for q in (front, rear)]
        column = []
        for j in range(m + 1):
            v = j / m
            th = ends[0] + (ends[1] - ends[0]) * v
            near = np.abs(angle - th) < .05
            r = far[near].max() + margin * g.s if near.any() else -1.
            # The two ends are the edges of the front and the back themselves.
            r0 = np.hypot(*(front - centre)[1:]) * (1 - v) + np.hypot(*(rear - centre)[1:]) * v
            lean = min(1., 4 * min(v, 1 - v))
            r = r0 if r < 0 else r0 * (1 - lean) + max(r, r0 if lean < 1 else 0.) * lean
            column.append(centre + r * np.array([0., sin(th), cos(th)]))
        rows.append(column)
    grid = np.array(rows).transpose(1, 0, 2)
    # Eased a little along the strap, never in towards the shoulder.
    for _ in range(3):
        padded = np.pad(grid, ((1, 1), (0, 0), (0, 0)), mode='edge')
        eased = (padded[:-2] + 2 * grid + padded[2:]) / 4
        grid[1:-1] = np.where((eased - grid)[1:-1, :, 1:2] > 0, eased[1:-1], grid[1:-1])
    return grid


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


def proxy(g, level):
    """The simulated surfaces of a garment cut on its own, from its list of drivers.

    Each driver is a surface fn(u, v) with v from the free hem up to the pinned
    top, the cloth group it moves (1 or 2), and whether it is closed into a ring."""
    obj = type(g)(g.b, getattr(g, 'title', g.path), g.code, level)
    masks, panels = [], []
    for fn, channel, closed in g.drivers:
        n, m = [(24, 8), (20, 7), (14, 6)][level]
        if not closed:
            n = max(4, n // 2)
        cols = n if closed else n + 1
        base = len(obj.p)
        for j in range(m + 1):
            for i in range(cols):
                obj.p.append(fn(i / n, j / m))
                obj.uv.append((.1 + .36 * i / n, .42 - .32 * j / m))
                masks.append(round((118 if channel == 1 else 170) * max(0, (m - 1 - j) / (m - 1)) ** 1.4))
                panels.append(channel)
                if j < m and i < n:
                    a, c = base + j * cols + i, base + j * cols + (i + 1) % cols
                    if closed or i + 1 < cols:
                        obj.f.extend([(a, a + cols, c), (c, a + cols, c + cols)])
    obj.panels = np.array(panels)
    return obj, masks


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
    # A second look: twins whose first neighbour faced another way were passed over.
    half = uv.astype(np.float16)
    key = np.column_stack([np.round(np.asarray(position, np.float64) * 1e5), half.astype(np.float64) * 1e6, np.round(np.asarray(normal, np.float64) * 127)]).astype(np.int64)
    _, inverse, counts = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    inverse = inverse.ravel()
    twins = np.flatnonzero(counts[inverse] > 1)
    order = twins[np.argsort(inverse[twins], kind='stable')]
    if len(order):
        for cluster in np.split(order, np.flatnonzero(np.diff(inverse[order])) + 1):
            for k, vertex in enumerate(cluster[1:], 1):
                step = 4 * float(np.spacing(np.float16(max(uv[vertex, 0], .01))))
                uv[vertex, 0] += -k * step if uv[vertex, 0] % .25 > .125 else k * step
    return uv


class Leg:
    """Where the wearer's legs and seat are, for cutting trousers and boots to them.

    Heights are metres above the ground. ankle, knee and hip are the joints,
    crotch is where the legs part, waist is where trousers end under the coat
    and hem is as low as they may reach. Below `cut` a tall boot of any set
    hides them. Angles are measured round one leg: 0 is the front, a quarter
    turn the outside, half a turn the back, and minus a quarter the inside.
    Above the crotch each leg has half the seat, from the centre front at minus
    a quarter turn to the centre back at three quarters."""

    def __init__(self, g):
        self.g = g
        self.ankle, self.knee, self.hip, self.measure = g.leg()
        self.crotch = self.knee + .695 * (self.hip - self.knee)
        self.waist = g.b.y + g.b.h * .117
        self.hem = self.ankle * .76
        self.cut = self.knee * .746

    def t(self, y):
        """0 at the ankle, 1 at the knee and 2 at the hip."""
        return min(1., (y - self.ankle) / (self.knee - self.ankle)) + max(0., (y - self.knee) / (self.hip - self.knee))

    def height(self, t):
        """The height where t() gives t."""
        return self.ankle + (self.knee - self.ankle) * min(t, 1.) + (self.hip - self.knee) * max(0., t - 1.)

    def at(self, side, angle, y, ease=0., lift=0.):
        """A point `ease` clear of the leg or seat at height y. lift raises it further, straight out, for what lies on the cloth."""
        g, s, b = self.g, self.g.s, self.g.b
        angle = (angle + pi / 2) % (2 * pi) - pi / 2
        cx, rx, cz, rz = self.measure(max(0., min(self.t(y), 1.695)))
        si, co = sin(angle), cos(angle)
        # The inside of one leg never crosses to the other.
        inner = min(cx - .002, rx + s * ease)
        x = cx + (rx + s * ease if si > 0 else inner) * si
        z = cz - (rz + s * ease) * co
        if y >= self.crotch - 1e-6:
            share = min(1., 1.7 * max(0., y - self.crotch) / (self.waist - self.crotch))
            alpha = angle / 2 - pi / 4
            wide, middle, deep = b.profile(round((y - b.y) / b.h, 4))
            px = (wide + (.002 + ease) * s) * cos(alpha) * (1 + .11 * sin(alpha) ** 2)
            pz = middle + (deep + (.004 + ease) * s) * sin(alpha) * (1 + .17 * cos(alpha) ** 2)
            x = (1 - share) * (x - (cx - inner) * max(0., -si) ** 4) + share * px
            z = (1 - share) * z + share * pz
        return np.array([side * (x + lift * s * si), y, z - lift * s * co])

    def cloth(self, mat, ease, n=40, m=60, seat=16):
        """Draw both legs and the seat to the ease an outfit gives.

        ease(angle, y, side) is how far the cloth stands off, in metres on the
        human pattern. Each leg is cut in a front and a back that meet at the
        inside and outside seams, and the seat is a piece of its own, so that
        every piece can be laid flat on the sheet."""
        g = self.g
        for side in (-1, 1):
            for half, first in enumerate((-pi / 2, pi / 2)):
                def leg(u, v, side=side, first=first):
                    y = self.hem + (self.crotch - self.hem) * v
                    angle = first + pi * u
                    return self.at(side, angle, y, ease(angle, y, side))
                g.patch(n // 2, m, leg, mat, side < 0, (.02 + .50 * half, .02, .46, .72))

            def above(u, v, side=side):
                y = self.crotch + (self.waist - self.crotch) * v
                angle = 2 * pi * u - pi / 2
                return self.at(side, angle, y, ease(angle, y, side) * (1 - .5 * v))
            g.patch(n, seat, above, mat, side < 0, (.02, .78, .96, .20))

    def middle(self, side, y):
        """The centre of the leg at height y."""
        cx, _, cz, _ = self.measure(max(0., min(self.t(y), 1.695)))
        return np.array([side * cx, y, cz])


class Foot:
    """Where the wearer's feet are, for cutting shoes round them.

    Measured on the bare left foot; the right is its mirror. f runs along the
    foot from the back of the heel (0) to the tip of the toes (1), and
    section(f) gives the inner edge, the outer edge and the height of the foot
    there. back and tip are where the foot ends, x and z where the ankle joint
    stands, and ankle how high. leg measures the shin above."""

    def __init__(self, g):
        from scipy.interpolate import PchipInterpolator
        from scipy.ndimage import gaussian_filter1d
        self.g = g
        self.leg = Leg(g)
        r = g.b.r
        self.ankle = self.leg.ankle
        joint = r.bones['Ankle_L']
        self.x, self.z = float(joint[0]), float(joint[2])
        p = r.pos[(r.pos[:, 0] > 0) & (r.pos[:, 1] < self.ankle * 1.14)]
        self.back, self.tip = float(p[:, 2].max()), float(p[:, 2].min())
        self.long = self.back - self.tip
        rows = []
        for f in np.linspace(0, 1, 17):
            q = p[abs(p[:, 2] - (self.back - f * self.long)) < self.long * .055]
            rows.append((q[:, 0].min(), q[:, 0].max(), q[:, 1].max()))
        rows = gaussian_filter1d(np.array(rows), .8, axis=0, mode='nearest')
        self.section = PchipInterpolator(np.linspace(0, 1, 17), rows)
        self.wide = float((rows[:, 1] - rows[:, 0]).max())

    def sides(self):
        """The right foot, then the left. Draw each shoe whole inside its turn."""
        for side in (-1, 1):
            if side == 1:
                self.g.split = len(self.g.p)
            yield side

    def along(self, f):
        """How far forward of the ankle joint the foot is at f (z, forward is negative)."""
        return self.back - f * self.long


def through(rings, closed=True):
    """A surface through several rings: fn(u, v) with v from the first ring to the last.

    Each ring is a function of u. The surface passes through every ring and
    bends smoothly between them."""
    from scipy.interpolate import PchipInterpolator
    stops = np.linspace(0, 1, len(rings))

    def at(u, v):
        points = np.array([ring(u) for ring in rings], dtype=float)
        return PchipInterpolator(stops, points, axis=0)(min(max(v, 0.), 1.))
    return at


SLOT = {'Torso': 50, 'decolletage_01': 110, 'decolletage_02': 130, 'Underwear_Bra': 208}


def slots(body):
    """The mask slot of each vertex of the bare body, as the value the game keeps in green."""
    colours = body.r.colors
    green = colours[:, 1].astype(float)
    if colours.dtype == np.uint16:
        green = green / 257.
    elif colours.dtype != np.uint8:
        green = green * 255.
    return np.rint(green).astype(int)


def strike(body, origins, directions, reach=.08):
    """How far each ray travels before it meets the bare body, or reach if it never does."""
    cache = getattr(body, '_strike', None)
    if cache is None:
        points = body.r.pos.astype(float)
        faces = np.asarray(body.r.faces)
        keep = (points[faces][:, :, 1].max(1) > body.y + .30 * body.h) & (points[faces][:, :, 1].min(1) < body.y + 1.25 * body.h)
        a, b, c = points[faces[keep]].transpose(1, 0, 2)
        cache = body._strike = (a, b - a, c - a)
    a, ab, ac = cache
    out = np.full(len(origins), float(reach))
    for k, (origin, way) in enumerate(zip(np.asarray(origins, float), np.asarray(directions, float))):
        h = np.cross(way, ac)
        det = (ab * h).sum(1)
        good = abs(det) > 1e-12
        inv = np.where(good, 1. / np.where(good, det, 1.), 0.)
        s = origin - a
        u = (s * h).sum(1) * inv
        q = np.cross(s, ab)
        v = (q @ way) * inv
        t = (ac * q).sum(1) * inv
        hit = good & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-5) & (t < reach)
        if hit.any():
            out[k] = t[hit].min()
    return out


class Neck:
    """How far a neckline may open on this body, and how to finish its edge.

    The outfit names in Masks.bare which parts of the chest it leaves bare.
    floor(a) is the lowest height, as the share of the torso that
    Shape.point takes, to which the cloth may be cut away at angle a so that
    only bare skin shows inside the opening. It differs from body to body."""

    def __init__(self, g, margin=.011):
        import Masks
        from model import paths
        from scipy.ndimage import maximum_filter1d, gaussian_filter1d
        b = g.b
        self.g = g
        title = getattr(g, 'title', None) or paths[g.path]
        self.bare = Masks.bare[title]
        g.open_neck = list(self.bare)
        # No standing band is sewn round this neck, so nothing is held back
        # when the yoke is eased over the shoulders.
        g.facing = slice(0, 0)
        key = tuple(self.bare)
        cache = getattr(b, '_neck', None)
        if cache is None:
            cache = b._neck = {}
        if key not in cache:
            value = slots(b)
            chest = np.isin(value, list(SLOT.values()))
            shown = np.isin(value, [SLOT[name] for name in self.bare])
            hidden = b.r.pos[chest & ~shown & (b.r.pos[:, 1] > b.y + .45 * b.h)].astype(float)
            angles = np.linspace(-pi, pi, 241)[:-1]
            heights = np.linspace(.45, 1.12, 135)
            grid = np.array([[b.point(a, t, 0.) for a in angles] for t in heights])
            _, near = cKDTree(grid.reshape(-1, 3)).query(hidden)
            row, column = np.divmod(near, len(angles))
            top = np.full(len(angles), .45)
            np.maximum.at(top, column, heights[row])
            # Each hidden vertex also guards the cloth a little to either side of it.
            top = maximum_filter1d(top, 9, mode='wrap')
            top = np.maximum(top, gaussian_filter1d(top, 2., mode='wrap'))
            cache[key] = angles, top
        self.angles, self.top = cache[key]
        self.margin = margin * g.s / b.h

    def floor(self, a):
        """The lowest the cloth's edge may be at angle a."""
        x = ((a + pi) % (2 * pi)) / (2 * pi) * len(self.angles)
        i = int(x) % len(self.angles)
        j = (i + 1) % len(self.angles)
        return float(self.top[i] * (1 - (x - int(x))) + self.top[j] * (x - int(x))) + self.margin

    def vee(self, stand, low, wide, power=1.):
        """A V-shaped opening as deep as this body allows, as the edge height at each angle.

        stand(a) is the edge away from the opening, low the depth wished for at
        the centre front and wide half the width of the V in radians. The V
        keeps its shape on every body; only its depth gives way."""
        angles = np.linspace(-wide, wide, 81)[1:-1]
        # Coarser copies cut corners, so they open a little less.
        spare = .003 + .006 * self.g.level
        room = min((stand(a) - self.floor(a) - spare) / (1 - abs(a) / wide) ** power for a in angles)
        # From far off the opening closes: the coarsest copies cannot follow it.
        depth = max(0., min(stand(0.) - low, room)) * (1., 1., 1., .5, 0.)[self.g.level]

        def edge(a):
            a = (a + pi) % (2 * pi) - pi
            cut = stand(a) - depth * max(0., 1 - abs(a) / wide) ** power
            return max(cut, self.floor(a) + .001)
        return edge

    def finish(self, start, first, mat, margin=.005, sink=.003):
        """Finish a wrap whose last row is the neckline.

        start is where its vertices begin and first where its faces do. The
        patterns narrow to a ring at the root of the neck, and on most bodies
        the muscle there stands outside that ring. The top of the cloth is
        moved clear of it, and then the edge is turned in to the skin."""
        g, b = self.g, self.g.b
        if not hasattr(b, '_envelope'):
            b._envelope = Envelope(b)
        row = int(g.f[first][1] - g.f[first][0])
        points = np.array(g.p[start:], dtype=float)
        high = points[:, 1] > b.y + .86 * b.h
        points[high] = b._envelope.clear(points[high], (margin + .0012 * g.level) * g.s)
        g.p[start:] = list(points)
        return self.lip(points[-row:], mat, sink=sink)

    def lip(self, edge, mat, n=64, sink=.003):
        """Turn the edge of the cloth in to the skin, so that nobody sees under it.

        edge(u) is the edge as it runs round the opening, u from 0 to 1, or
        the points of the edge themselves."""
        g, b = self.g, self.g.b
        if callable(edge):
            n = max(8, round(n * g.rate))
            rim = np.array([edge(i / n) for i in range(n + 1)], dtype=float)
        else:
            rim = np.asarray(edge, dtype=float)
            n = len(rim) - 1
        w, c, d = b.pattern.neckline
        way = np.column_stack([-rim[:, 0], np.zeros(len(rim)), c - rim[:, 2]])
        way = unit(way)
        far = strike(b, rim, way, .05 * g.s)
        land = rim + way * (far + sink * g.s)[:, None]
        start = len(g.p)
        g.grid(n, 2, lambda u, v: rim[round(u * n)] * (1 - v) + land[round(u * n)] * v, mat)
        # Seen from inside the opening: from above and from in front.
        outward(g, start, lambda q: q - np.array([0, 1., 0]) + unit(np.array([q[0], 0, q[2] - c])) * .3)
        return land


def couch(g, face, path, radius, mat, lift=.0010, core=None, sides=4):
    """Lay a cord on a surface along a path of (u, v) places: embroidery, a twig or a seam.

    core(point) is somewhere behind the surface, so the cord lies on the side away from it."""
    points = []
    for u, v in path:
        u, v = min(max(u, 0.), 1.), min(max(v, 0.), 1.)
        q = face(u, v)
        across = face(min(u + .012, 1.), v) - face(max(u - .012, 0.), v)
        up = face(u, min(v + .012, 1.)) - face(u, max(v - .012, 0.))
        out = unit(np.cross(across, up))
        if core is not None and out @ (q - core(q)) < 0:
            out = -out
        points.append(q + out * (lift + radius * .55) * g.s)
    if len(points) > 1:
        g.tube(points, radius, mat, sides)


def span(face):
    """Roughly how wide and how tall a panel is, in metres."""
    wide = sum(np.linalg.norm(face((i + 1) / 6, .5) - face(i / 6, .5)) for i in range(6))
    tall = sum(np.linalg.norm(face(.5, (i + 1) / 6) - face(.5, i / 6)) for i in range(6))
    return float(wide), float(tall)


def blanket(g, face, edge, count, depth, mat, radius=.0015, core=None, lo=0., hi=1.):
    """Blanket stitch along one edge of a panel: 'u0', 'u1', 'v0' or 'v1'.

    Each stitch runs in from the edge by depth, a share of the panel, and a
    thread lies along the edge itself."""
    if g.level > 1:
        return
    count = max(3, round(count * (1. if g.level == 0 else .5)))
    axis, end = edge[0], float(edge[1])

    def place(w, d):
        return (w, abs(end - d)) if axis == 'v' else (abs(end - d), w)
    for k in range(count):
        # Worked by hand: no two stitches quite alike.
        w = lo + (hi - lo) * (k + .5 + .22 * sin(k * 2.7)) / count
        lean = (.10 + .30 * sin(k * 1.9) ** 2) * (hi - lo) / count
        couch(g, face, [place(w, 0.), place(w + lean, depth * (.75 + .5 * ((k * 7) % 5) / 5))], radius, mat, core=core, sides=3)
    couch(g, face, [place(lo + (hi - lo) * i / (2 * count), 0.) for i in range(2 * count + 1)], radius, mat, core=core, sides=3)
