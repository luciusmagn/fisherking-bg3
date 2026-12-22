"""The Turnkey, cut from its concept sheet in art/Armour/Warden.

A gambeson of slate-blue wool quilted in upright channels, its short sleeves
over a linen shirt rolled at the elbow and its skirt falling in pleats to the
knee, parted in front, the right side cut shorter. A broad corset belt of dark
leather in three bands, strapped in front, laced behind and ending in points.
The strap of a satchel crosses the chest to the left hip, and a great iron key
hangs from the belt on the right. Over all a cape of coarse charcoal wool with
raw edges: a deep cowl rolled round the neck and pinned at the breast by the
cup, short on the left shoulder, falling over the right arm to the elbow and
down the right side behind in two torn lengths. The barred gate is sewn on it
in tape, once on the right breast and larger behind. Left and right are the
wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np
from scipy.interpolate import CubicSpline

from model import unit, blue, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, ragged, couch, turnup

SHIRT, QUILT, LEATHER, DARK, HIDE = linen, blue, brown, belt, orange
WOOL, UNDER, ROLL = ink, willow, wine
TAPE, THREAD, IRON, BRASS = ivory, cord, quilt, gold
PLEATS = 28


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


def axis(g):
    """Somewhere inside the wearer at the height of a point, for telling which side of a cloth faces out."""
    middle = .5 * (g.b.point(0, .5, 0)[2] + g.b.point(pi, .5, 0)[2])
    return lambda q: np.array([0., q[1], middle])


def block(g, corner, ex, ey, ez, mat):
    """A box from one corner along three edges."""
    centre = corner + (ex + ey + ez) / 2
    for o, e1, e2 in ((corner, ex, ey), (corner + ez, ex, ey), (corner, ey, ez), (corner + ex, ey, ez), (corner, ez, ex), (corner + ey, ez, ex)):
        start = len(g.p)
        g.grid(1, 1, lambda u, v, o=o, e1=e1, e2=e2: o + e1 * u + e2 * v, mat)
        outward(g, start, lambda q: centre)


def sleeves(g):
    """Short quilted sleeves over a linen shirt pushed up into a roll at the elbow, and long leather bracers."""
    s = g.s
    for side in (-1, 1):
        cut = Drape.arm(g, side)
        start = len(g.p)
        cloth = g.sleeve(side, -.19, .405, QUILT, .026, None, 0, seam=THREAD)
        if g.level == 0:
            # The channels of the quilting stand up as rolls, eight round the arm.
            ring, cuts = 32, 42
            for j in range(cuts + 1):
                t = -.19 + .595 * j / cuts
                middle = cut.center(t)
                for i in range(ring + 1):
                    k = start + j * (ring + 1) + i
                    rib = .0034 * abs(sin(8 * pi * i / ring)) ** .7 * blend(t, -.02, .10)
                    g.p[k] = g.p[k] + unit(g.p[k] - middle) * rib * s
        g.tube([cloth(i / 32, .992) for i in range(33)], .0046, QUILT)
        if g.level < 2:
            # The stitching that holds the wadding, in the furrow between one roll and the next.
            for k in range(8):
                g.tube([cloth(k / 8, v) for v in np.linspace(.30, .97, 16)], .0010, THREAD, 3)
        # The shirt shows below it, turned up twice into a thick uneven roll.
        under = g.sleeve(side, .30, .50, SHIRT, .004, None, .006)

        def roll(u, v, side=side, cut=cut, under=under):
            a = 2 * pi * u
            turn = 2 * pi * v
            middle = .480 + .010 * cos(a + side * .7) + .005 * sin(3 * a + side)
            high = .0118 * (1 + .22 * sin(3 * a + 2 * side) + .13 * sin(7 * a + 1))
            t = middle + .034 * cos(turn) * (1 + .15 * sin(2 * a + 1.3))
            base = under(u, min(max((t - .30) / .20, 0.), 1.)) + cut.center(max(t, .50)) - cut.center(.50)
            out = unit(base - cut.center(t))
            crease = .0016 * sin(5 * a + 4 * turn)
            return base + out * s * (high * (1.02 + sin(turn)) + crease)
        start = len(g.p)
        g.grid(max(8, round(32 * g.rate)), max(5, round(12 * g.rate)), roll, SHIRT)
        outward(g, start, lambda q, cut=cut: cut.center(.48))
        # A bracer from below the elbow to the wrist, bound with three straps.
        guard = g.sleeve(side, .615, .935, DARK, .010, None)
        if g.level < 3:
            for v in (.13, .50, .87):
                g.tube([guard(i / 24, v + .03 * sin(2 * pi * i / 24 + side)) for i in range(25)], .0038, LEATHER)
                g.bead(guard(.25, v + .03 * sin(pi / 2 + side)), .0044, BRASS)
            g.tube([guard(.70, v) for v in np.linspace(.04, .96, 12)], .0018, THREAD)


def shirt(g, neck):
    """Only the collar of the linen shirt is seen: a soft band open at the throat."""
    pt, s = g.b.point, g.s
    edge = neck.vee(lambda a: max(1.028 + .020 * (.5 - .5 * cos(a)), neck.floor(a) + .004), .895, .30, .9)
    start, first = len(g.p), len(g.f)
    g.wrap(.80, .90, SHIRT, .006, hi=lambda a: edge(a) - .90, n=64, m=10)
    neck.finish(start, first, SHIRT)
    # The two corners of the band stand a little apart and turn back.
    for side in (-1, 1):
        def leaf(u, v, side=side):
            a = side * (.02 + .95 * u)
            deep = (.020 * min(1., u / .22) ** .7 + .010 * exp(-((u - .25) / .10) ** 2)) * (1 - .5 * blend(u, .5, 1.))
            rise = .005 * sin(pi * min(1., v / .2)) if v < .2 else 0.
            t = edge(a) + (rise - deep * max(0., v - .1) / .9) / (g.b.h / s)
            return pt(a, t, .0066 + .0046 * min(1., v / .1) + .0010 * sin(pi * v))
        slab(g, 14, 5, leaf, SHIRT, .0018, flip=side < 0, edges=(1, 2))
    return edge


def gambeson(g, edge):
    """The quilted body, from under the belt to the neck. Its channels run upright, twenty-four round the chest."""
    def rolls(a, v):
        return 0. if g.level else .0036 * abs(sin(12 * a)) ** .7

    def top(a):
        return min(edge(a) - .016, .955 - .055 * max(0., cos(a)) ** 3)
    start = len(g.p)
    g.wrap(.16, .90, QUILT, .015, hi=lambda a: top(a) - .90, wave=rolls, n=96, m=30)
    g.tucked = [(start, len(g.p))]
    if g.level < 2:
        # The stitching that holds the wadding, in the furrow between one roll and the next.
        pt = g.b.point
        for k in range(24):
            a = -pi + k * pi / 12
            g.points(28, lambda t: pt(a, .17 + (top(a) - .18) * t, .0156), .0010, THREAD)


def strap(g):
    """The strap of the satchel: over the right shoulder, across the chest and the back, and under the belt on the left."""
    pt = g.b.point
    for a0, a1, wide, tilt in ((-.62, 1.10, .073, .021), (2 * pi - 2.25, 2.05, .067, -.022)):
        def at(u, v, a0=a0, a1=a1, wide=wide, tilt=tilt):
            x = 2 * u - 1
            return pt(a0 + (a1 - a0) * v + wide * x, .865 - .435 * v + tilt * x, .0285 - .006 * blend(v, .88, 1.) + .002 * sin(pi * u))
        face = slab(g, 3, 40, at, HIDE, .003)
        if g.level < 3:
            for u in (0., 1.):
                g.points(30, lambda v: face(u, v), .0016, DARK)
            for v in np.arange(.10, .95, .12):
                g.bead(face(.5, v) + unit(face(.5, v) - axis(g)(face(.5, v))) * .002 * g.s, .0036, BRASS)


def corset(g):
    """A corset belt of thick leather: a band with points below, a belt, and a deep band above it
    that closes in front with three straps and is laced behind."""
    pt, s = g.b.point, g.s
    start = len(g.p)
    tabs = ((-.30, .060, .30), (.30, .060, .30), (-1.20, .034, .26), (1.20, .034, .26), (pi - .50, .046, .30), (pi + .50, .046, .30))

    def points(a):
        return max(deep * max(0., 1 - abs(near(a, c)) / wide) for c, deep, wide in tabs)

    def peplum(u, v):
        a = 2 * pi * u - pi
        low = .140 - points(a)
        return pt(a, low + (.222 - low) * v, .027 + .009 * (1 - v) ** 2 + .0015 * sin(7 * a))
    slab(g, 96, 5, peplum, LEATHER, .0030, edges=(2,))

    def band(u, v):
        a = 2 * pi * u - pi
        return pt(a, .205 + .095 * v, .0345 + .0035 * sin(pi * v) ** .6)
    slab(g, 72, 3, band, DARK, .0034, edges=(2, 3))

    def top(a):
        return .452 - .030 * exp(-(near(a, 0) / .30) ** 2) - .012 * exp(-(near(a, pi - .16) / .22) ** 2)

    def cincher(u, v):
        a = 2 * pi * u - pi
        return pt(a, .285 + (top(a) - .285) * v, .0300 + .0030 * sin(pi * v) ** .6 + .0012 * sin(9 * a + 4 * v))
    slab(g, 80, 8, cincher, LEATHER, .0032, edges=(2, 3))
    # Three straps buckle it across the front.
    for t0 in (.322, .368, .414):
        def tongue(u, v, t0=t0):
            return pt(-.175 + .35 * u, t0 + .022 * (v - .5) - .010 * (u - .5) ** 2, .0372 + .0012 * sin(pi * u))
        slab(g, 6, 1, tongue, DARK, .0022)
        if g.level < 3:
            for a in (-.135, .14):
                g.bead(pt(a, t0, .0412), .0040, BRASS)
            g.tube([pt(.052 + dx, t0 + dy, .0420) for dx, dy in ((-.032, -.016), (.032, -.016), (.032, .016), (-.032, .016), (-.032, -.016))], .0021, BRASS)
    if g.level < 3:
        g.points(12, lambda t: pt(0, .292 + (top(0) - .297) * t, .0338), .0016, DARK)
        # Laced behind, a little left of the spine.
        a0, rows = pi - .16, 5
        for k in range(rows):
            t1, t2 = .305 + .026 * k, .305 + .026 * (k + 1)
            for way in (-1, 1):
                g.tube([pt(a0 - way * .050, t1, .0350), pt(a0, (t1 + t2) / 2, .0372), pt(a0 + way * .050, t2, .0350)], .0015, THREAD, 4)
        for k in range(rows + 1):
            for way in (-1, 1):
                g.bead(pt(a0 + way * .050, .305 + .026 * k, .0352), .0030, BRASS)
        g.points(10, lambda t: pt(a0, .292 + .150 * t, .0336), .0022, DARK)
        # A rivet at every point.
        for c, deep, wide in tabs:
            g.bead(pt(c, .140 - deep + .022, .0395), .0040, BRASS)
    g.band_range = (start, len(g.p))


def fall(g, a, y, off=0., depth=0.):
    """Where the skirt of the gambeson passes at angle a and height y: it hangs nearly straight, in pleats."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
    drop = max(0., 1 - y / b.y)
    swell = .050 * drop
    fold = depth * cos(PLEATS * a) * min(1., drop * 5.) if depth else 0.
    p += g.s * np.array([(swell + fold) * sin(a), 0, -(swell * .8 + fold) * cos(a)])
    p[1] = y
    return p


def hemline(a):
    """The hem as a share of the hip height: level behind and on the left, a hand shorter on the right front, and parted in the middle."""
    a = near(a, 0)
    cut = .105 * blend(-a, .02, .10) * (1 - blend(-a, 1.25, 2.05))
    slit = .110 * exp(-(a / .030) ** 2)
    return .625 + cut + slit + .004 * cos(PLEATS * a) + .003 * sin(3 * a + 1.)


def skirt(g):
    b = g.b
    core = axis(g)
    top = b.y + b.h * .205

    def at(u, v):
        a = 2 * pi * u - pi
        low = b.y * hemline(a)
        return fall(g, a, low + (top - low) * v, .010, .0090)
    # The hips are drawn as an oval, and some builds stand out beyond it: move clear of the body itself.
    face = table(g, 112, 16, at)
    room = np.repeat(.008 + .008 * np.linspace(0, 1, face.shape[0]) ** .7, face.shape[1]) * g.s
    face = Envelope(b).clear(face, room)
    face[:, -1] = face[:, 0]
    sheet(g, face, QUILT)
    turnup(g, face, QUILT, closed=True)
    if g.level < 2:
        # Stitched down every furrow of the pleats, and twice round the hem.
        cloth = sampler(face, closed=True)
        lifted = lambda u, v: cloth(u, v) + unit(cloth(u, v) - core(cloth(u, v))) * .0007 * g.s
        for k in range(PLEATS):
            u = (k + .5) / PLEATS
            g.tube([lifted(u, v) for v in np.linspace(.015, .93, 20)], .0010, THREAD, 3)
        for v in (.018, .040):
            g.tube([lifted(i / 112, v) for i in range(113)], .0009, THREAD, 3)

    # Nobody sees daylight through it: a lining hangs inside, deeper than the pleats.
    def lining(u, v):
        a = 2 * pi * u - pi
        low = b.y * (hemline(a) + .012)
        # Only below the seat: higher up a coarse lining would cut across the hollow of the back and show through.
        y = low + (b.y * .97 - low) * v
        return fall(g, a, y, -.006 - .014 * min(1., 4 * max(0., 1 - y / b.y)))
    start = len(g.p)
    sheet(g, table(g, 56, 5, lining), QUILT)
    outward(g, start, lambda q: 2 * q - core(q))

    def driver(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * .625
        return fall(g, a, low + (b.y + .205 * b.h - low) * v, .010)
    g.skirt = driver


def satchel(g):
    """A leather satchel on the left hip, its flap marked with the gate."""
    b, s = g.b, g.s
    core = axis(g)
    a0, half = 1.08, .56
    top, tall = b.y + b.h * .085, b.h * .48

    def face(u, v, off=.047):
        return fall(g, a0 + half * (2 * u - 1), top - tall * (1 - v), off)
    slab(g, 8, 10, face, HIDE, .034, edges=(0, 1, 2, 3))

    def flap(u, v):
        x = 2 * u - 1
        drop = .50 + .05 * (1 - x * x)
        return face(.5 + .52 * x, 1.02 - drop * (1 - v), .0525 + .002 * sin(pi * v))
    lid = slab(g, 8, 6, flap, HIDE, .0035, edges=(0, 1, 2))
    if g.level < 3:
        wide, high = Drape.span(lid)
        # The gate, small, in pale thread.
        w, h = .046 * s / wide, .056 * s / high
        arch = [(.5 - w / 2, .30), (.5 - w / 2, .30 + h - w / 2 * wide / high)]
        arch += [(.5 - w / 2 * cos(k * pi / 8), .30 + h - w / 2 * wide / high + w / 2 * wide / high * sin(k * pi / 8)) for k in range(1, 8)]
        arch += [(.5 + w / 2, .30 + h - w / 2 * wide / high), (.5 + w / 2, .30)]
        couch(g, lid, arch, .0013, THREAD, core=core)
        couch(g, lid, [(.5 - w * .62, .30), (.5 + w * .62, .30)], .0013, THREAD, core=core)
        for x in (-.25, 0., .25):
            reach = sqrt(max(0., .25 - x * x)) * w * wide / high
            couch(g, lid, [(.5 + w * x, .30), (.5 + w * x, .30 + h - w / 2 * wide / high + reach)], .0011, THREAD, core=core)
        # Stitching inside the edge of the flap.
        couch(g, lid, [(.06, v) for v in np.linspace(1., .10, 8)] + [(u, .08 + .04 * (1 - (2 * u - 1) ** 2)) for u in np.linspace(.08, .92, 9)] + [(.94, v) for v in np.linspace(.10, 1., 8)], .0010, THREAD, core=core)
    # Two short straps hold it to the belt.
    for u in (.16, .84):
        a = a0 + half * (2 * u - 1)

        def hanger(x, v, a=a):
            return fall(g, a + .05 * (2 * x - 1), top - .02 * s + (b.y + b.h * .20 - top + .02 * s) * v, .030 + .020 * (1 - v))
        slab(g, 2, 4, hanger, DARK, .0026)


def key(g):
    """The great iron key: an oval bow, a long shaft with collars and a notched bit,
    hung by a brass ring from a leather loop under the right front point of the belt."""
    b, s = g.b, g.s
    a0 = -.40
    top = b.y + b.h * .085
    origin = fall(g, a0, top, .024)
    down = unit(fall(g, a0, top - .25 * s, .024) - origin)
    out = np.array([sin(a0), 0., -cos(a0)])
    right = unit(np.cross(down, out))
    if right @ np.array([cos(a0), 0., sin(a0)]) < 0:
        right = -right
    out = np.cross(right, down)
    if out @ np.array([sin(a0), 0., -cos(a0)]) < 0:
        out = -out

    def spot(x, y, z=0.):
        """x towards the wearer's left, y down from the belt, z out from the skirt, in metres on the human pattern."""
        return origin + s * (right * x + down * y + out * (z + .008))
    # The leather loop.
    start = len(g.p)
    g.grid(1, 4, lambda u, v: spot(.009 * (2 * u - 1), -.050 + .078 * v, .003 * sin(pi * v)), DARK)
    outward(g, start, lambda q: q - out)
    if g.level < 3:
        g.bead(spot(0., -.012, .004), .0038, BRASS)
    turn = np.linspace(0, 2 * pi, 17)
    g.tube([spot(.0115 * cos(t), .036 + .0115 * sin(t), .002) for t in turn], .0023, BRASS, 6)
    g.tube([spot(0., .060 + .016 * sin(t), .002 + .0075 * cos(t)) for t in turn], .0026, BRASS, 6)
    # The bow, the shaft and its collars.
    bow = np.linspace(0, 2 * pi, 29)
    g.tube([spot(.034 * sin(t), .100 - .0265 * cos(t), .003) for t in bow], .0066, IRON, 8)
    g.tube([spot(0., y, .003) for y in (.124, .136, .200, .262, .296)], .0061, IRON, 8)
    for y, r in ((.129, .0092), (.139, .0100), (.149, .0092), (.238, .0086), (.249, .0092)):
        g.tube([spot(0., y - .0032, .003), spot(0., y + .0032, .003)], r, IRON, 8)
    # The bit: a plate with two wards cut out of it.
    thick = out * .0070 * s
    for x0, x1, y0, y1 in ((.004, .026, .254, .296), (.026, .043, .254, .267), (.026, .043, .283, .296), (.034, .043, .267, .272)):
        block(g, spot(x0, y0, -.0005), right * (x1 - x0) * s, down * (y1 - y0) * s, thick, IRON)


def gate(g, at, rise, lean, u0, v0, wide, tall, strip=.0125, lift=.0024, du=.095, dv=.45, closed=True):
    """The barred gate sewn on in tape: an arch, three bars and a sill.

    It is drawn flat and true on the cloth round (u0, v0) of a surface: the
    cloth there is laid out by distance, not by the surface's own coordinates,
    so the arch stays an arch however the cape is stretched. du and dv say how
    much of the surface to lay out."""
    from scipy.interpolate import LinearNDInterpolator
    s = g.s
    wrap = (lambda u: u % 1.) if closed else (lambda u: min(max(u, 0.), 1.))
    origin = at(u0, v0)
    out = unit(lean(u0, v0))
    up = unit(np.array([0., 1., 0.]) - out * out[1])
    right = np.cross(up, out)
    flat, where = [], []
    for u in np.linspace(u0 - du, u0 + du, 27):
        if not closed and not 0 <= u <= 1:
            continue
        for v in np.linspace(max(0., v0 - dv), min(1., v0 + dv), 27):
            q = at(wrap(u), v) - origin
            flat.append((q @ right, q @ up))
            where.append((u, v))
    find = LinearNDInterpolator(np.array(flat), np.array(where))

    def place(x, y):
        u, v = find(x * s, y * s)
        if np.isnan(u):
            return None
        return rise(wrap(float(u)), float(v), lift)

    def ribbon(path, seed):
        path = np.asarray(path, float)
        way = unit(np.gradient(path, axis=0))
        across = np.column_stack([-way[:, 1], way[:, 0]])
        rows = []
        for k, (p, e) in enumerate(zip(path, across)):
            half = strip * (1 + .10 * sin(k * 1.7 + seed)) / 2
            p = p + e * .0012 * sin(k * 2.3 + seed * 3)
            ends = place(*(p - e * half)), place(*(p + e * half))
            if ends[0] is None or ends[1] is None:
                continue
            rows.append(ends)
        if len(rows) < 2:
            return
        n = len(rows) - 1
        start = len(g.p)
        g.grid(n, 1, lambda u, v: rows[round(u * n)][round(v)], TAPE)
        outward(g, start, lambda q: q - out)
    fine = 1 if g.level < 2 else 2
    half, foot = wide / 2, -tall / 2
    spring = tall / 2 - half
    posts = np.linspace(foot, spring, 7)[::fine]
    arc = np.linspace(pi, 0, 13)[::fine]
    frame = [(-half, y) for y in posts] + [(half * cos(t), spring + half * sin(t)) for t in arc[1:-1]] + [(half, y) for y in posts[::-1]]
    ribbon(frame, 1.)
    for k, x in enumerate((-.5 * half, 0., .5 * half)):
        ribbon([(x + .0015 * sin(3 * y / tall + k), y) for y in np.linspace(foot, spring + sqrt(half * half - x * x), 9)[::fine]], 2. + k)
    ribbon([(x, foot) for x in np.linspace(-half - .010, half + .010, 9)[::fine]], 6.)


def hang(g, grid, mat, core, thick=.0030, sides=(0, 1), under=1.):
    """Both sides of a cloth given as a grid of points with its free hem first, and the edges between them.

    core(point) is somewhere behind the cloth. under is how much of it, from
    the hem up, has an inner side. Returns the outer side and its outward lean
    as functions."""
    out = Drape.normals(grid)
    flip = bool(sum(float(n @ (q - core(q))) for n, q in zip(out.reshape(-1, 3)[::7], grid.reshape(-1, 3)[::7])) < 0)
    if flip:
        out = -out
    inner = grid - out * thick * g.s
    b, a = grid.shape[0] - 1, grid.shape[1] - 1
    rows = max(1, min(b, round(b * under)))
    sheet(g, grid, mat, flip)
    sheet(g, inner[:rows + 1], mat, not flip)
    for k in sides:
        g.grid(1, rows, lambda t, v: grid[round(v * rows), k * a] * (1 - t) + inner[round(v * rows), k * a] * t, mat, (k == 0) != flip)
    g.grid(a, 1, lambda u, t: grid[0, round(u * a)] * (1 - t) + inner[0, round(u * a)] * t, mat, not flip)
    return sampler(grid), sampler(out)


def cape(g, env):
    """The front of the cape: it lies on the shoulders and bridges the chest and the right arm.

    Angles run round the neck from the front; the left shoulder is a quarter
    turn. From the brooch its raw edge runs down across the chest to the right
    elbow, and the gate is sewn on the right breast; on the left it only
    covers the shoulder. Behind, the cape hangs free from under the cowl (see
    train), and this part is only a strip there."""
    b, s, r = g.b, g.s, g.b.r
    centre = np.array([0., b.y + .79 * b.h, .5 * (b.point(0, .79, 0)[2] + b.point(pi, .79, 0)[2])])
    y = r.pos[:, 1]
    chest = np.isin(r.major, ['Spine1_M', 'Spine2_M', 'Chest_M', 'Neck_M', 'Scapula_L', 'Scapula_R']) & (y > b.y + .30 * b.h) & (y < b.y + b.h)
    cloud = [r.pos[chest]]
    for side, far in ((1, .20), (-1, .52)):
        cut = Drape.arm(g, side)
        upper = np.char.startswith(r.major, 'Shoulder_' + ('L' if side > 0 else 'R'))
        along = (r.pos - cut.sh) @ unit(cut.wr - cut.sh) / np.linalg.norm(cut.wr - cut.sh)
        cloud.append(r.pos[upper & (along < far)])
    planes = Drape.hull(np.vstack(cloud).astype(float))
    turn = np.radians([-180, -150, -125, -112, -100, -90, -75, -60, -40, -20, 0, 12, 35, 60, 90, 110, 125, 150, 180])
    high = CubicSpline(turn, np.radians([40, 40, 41, 42, 43, 43, 40, 34, 22, 8, -3, -2, 12, 30, 43, 42, 41, 40, 40]), bc_type='periodic')
    low = CubicSpline(turn, np.radians([33, 33, 33, 18, -34, -47, -53, -54, -52, -40, -15, -11, -8, -8, -24, -22, 26, 33, 33]), bc_type='periodic')
    bulk = CubicSpline(turn, [.014, .014, .014, .015, .016, .016, .016, .015, .013, .010, .006, .006, .010, .013, .014, .014, .014, .014, .014], bc_type='periodic')
    n, m = 96, 20

    def design(u, v):
        a = 2 * pi * u - pi
        lift = float(high(a) + (low(a) - high(a)) * v)
        ray = np.array([cos(lift) * sin(a), sin(lift), -cos(lift) * cos(a)])
        return centre + ray * (Drape.reach(planes, centre, ray) + s * (.010 + float(bulk(a)) * sin(pi * (.10 + .80 * v)) ** .5))
    shell = np.array([[design(i / n, j / m) for i in range(n + 1)] for j in range(m + 1)])
    shell = Drape.settle(shell, env, .011 * s, rounds=7, closed=True)
    at = sampler(shell, closed=True)
    out = Drape.normals(shell, closed=True, smooth=3)
    if (out * (shell - centre)).sum() < 0:
        out = -out
    lean = sampler(out, closed=True)

    def rise(u, v, h):
        return at(u, v) + unit(lean(u, v)) * h * s
    FRONT = ((radians(-31) + pi) / (2 * pi), .53)

    def calm(u, v):
        """1 where the gate is sewn, so that it lies flat."""
        return exp(-((near(2 * pi * u, 2 * pi * FRONT[0]) / .36) ** 2 + ((v - FRONT[1]) / .34) ** 2))

    def torn(u):
        """How much of its depth the cape keeps at this place: the lower edge is raw and torn."""
        a = 2 * pi * u - pi
        return 1 - .060 * min(1., max(0., .5 + .5 * ragged(9 * a, 2., fine=.8)))

    def cloth(u, v, h=0.):
        a = 2 * pi * u - pi
        v = v * torn(u)
        folds = (.0060 * sin(13 * a + 2.5 * v) + .0034 * sin(29 * a - 4 * v)) * v ** 1.3 * (1 - calm(u, v))
        return rise(u, v, folds + h)
    # Only from the back of the right arm round the front to the back of the left shoulder.
    u0, u1 = (radians(-118) + pi) / (2 * pi), (radians(128) + pi) / (2 * pi)
    a, c = max(20, round(64 * g.rate)), max(6, round(16 * g.rate))
    # Over the breast it stays with the chest (see steady): from the front of the right shoulder to the left collar bone.
    still = lambda u: radians(-62) < 2 * pi * (u0 + (u1 - u0) * u) - pi < radians(48)
    for under in (0, 1):
        start = len(g.p)
        if under:
            # Its under side, where anyone can look up under the free edge: the same
            # places as the outer side, or it would cut through between them.
            rows = c - round(c * .44)
            g.grid(a, rows, lambda u, v: cloth(u0 + (u1 - u0) * u, (c - rows + round(v * rows)) / c, -.0020), WOOL)
            outward(g, start, lambda q: 2 * q - centre)
        else:
            rows = c
            g.grid(a, rows, lambda u, v: cloth(u0 + (u1 - u0) * u, v), WOOL)
            outward(g, start, lambda q: centre)
        g.steady.append(np.array([start + j * (a + 1) + i for j in range(rows + 1) for i in range(a + 1) if still(i / a)]))
    start = len(g.p)
    gate(g, at, rise, lean, FRONT[0], FRONT[1], .112, .142)
    g.steady.append(np.arange(start, len(g.p)))
    # A paler band of the same wool is folded along the edge that runs over the left shoulder.
    path = [(6, .52), (20, .66), (36, .76), (58, .78), (80, .66), (98, .50), (112, .34)]
    knots = CubicSpline([k / (len(path) - 1) for k in range(len(path))], np.array(path, float), axis=0)

    def band(t, x):
        deg, v = knots(t)
        fold = .0050 + .0055 * sin(pi * x) ** .7 * (1 + .3 * sin(9 * t + 4 * x)) + .0030 * sin(2 * pi * (1.5 * x + 3 * t))
        return rise((radians(deg) + pi) / (2 * pi), v + (x - .5) * .15 * (1 - .45 * t), fold)
    start = len(g.p)
    cols = max(8, round(30 * g.rate))
    g.grid(cols, 4, band, ROLL)
    outward(g, start, lambda q: centre)
    g.steady.append(np.array([start + j * (cols + 1) + i for j in range(5) for i in range(cols + 1) if knots(i / cols)[0] < 48]))
    if g.level < 2:
        # Long uneven stitches hold the raw edge.
        for k in range(44):
            u = u0 + (u1 - u0) * (k + .5 + .35 * sin(k * 2.1)) / 44
            start = len(g.p)
            g.tube([cloth(u, .93, .0014), cloth(u + .004 * sin(k * 1.3), .985, .0014)], .0011, THREAD, 3)
            if still((u - u0) / (u1 - u0)):
                g.steady.append(np.arange(start, len(g.p)))


def steady(g):
    """Keep the marked cloth with the trunk. Left to itself, cloth that stands near an arm
    takes some of its movement from the arm, and the gate sewn on the breast would turn
    whenever the arm is lowered."""
    measure = g.skin
    names = list(g.b.r.names)
    trunk = np.array([name in ('Root_M', 'Spine1_M', 'Spine2_M', 'Chest_M', 'Neck_M') for name in names])
    chest = names.index('Chest_M')

    def skin(points):
        joints, weights = measure(points)
        ids = np.unique(np.concatenate(g.steady)) if g.steady else np.zeros(0, int)
        ids = ids[ids < len(points)]
        if len(ids):
            kept = weights[ids] * trunk[joints[ids]]
            total = kept.sum(1)
            lost = total < .05
            kept[lost] = 0
            kept[lost, 0] = 1
            block = joints[ids]
            block[lost, 0] = chest
            joints[ids] = block
            weights[ids] = kept / kept.sum(1, keepdims=True)
        return joints, weights
    g.skin = skin


def train(g):
    """The cape behind: three torn lengths, one over another, that hang free from under the cowl.

    The first falls on the slant from the left shoulder to the right hip and
    carries the gate; the second ends at the right knee and the third at the
    shin. They follow the simulated mantle. Returns where their vertices begin."""
    b, s = g.b, g.s
    w = b.width
    # Places across the back are counted in shoulder widths from the spine, the right
    # shoulder at -1; what hangs beyond it is counted on to -1.62, a hand and a half out.
    left, right = .95, -1.62
    beyond = .20 * s / .62
    hems = (((-1.62, -.16), (-1.24, .08), (-.6, .36), (0., .57), (.30, .64), (.65, .70), (.95, .74)),
            ((-1.62, -.64), (-1.35, -.42), (-.82, .02), (-.3, .26), (.05, .48)),
            ((-1.62, -.98), (-1.45, -1.06), (-1.2, -.76), (-.8, -.36), (-.35, .08)))
    ends = (.95, .05, -.35)
    back = float(b.r.bones['Shoulder_R'][2])

    def crest(x):
        return .915 - .075 * min(1., x * x)

    def hem(x, k):
        xs, ts = zip(*hems[k])
        t = min(float(np.interp(x, xs, ts)), crest(x) - .02)
        return t + (.020 * ragged(7 * x, 2. + 3 * k, fine=.6) + .012 * sin(9 * x + k)) * min(1., (ends[k] - x) / .3) * s / (b.h / .59)

    def top(x, k):
        return crest(x) if k == 0 else min(crest(x), float(np.interp(x, *zip(*hems[k - 1]))) + .10)
    GATE = (-.60, .655)

    def rest(x, t, v, lift, wave=1.):
        y = b.y + b.h * t
        # Off the right shoulder the cloth hangs down beside the arm: it spreads as it falls.
        x = left - (left - x) * (1.95 + .62 * (1 - blend(t, .25, .80))) / 2.57
        calm = exp(-(((x - GATE[0]) / .60) ** 2 + ((t - GATE[1]) / .22) ** 2))
        wide = x / 1.1
        x = x * w if x > -1 else -w + (x + 1) * beyond
        z = b.point(pi, max(-.24, min(t, .87)), .05)[2] - s * (.020 * wide ** 2 + .070 * max(0., -wide - .75) ** 2 * blend(-t, .05, .45))
        z += wave * s * (.030 * sin(11 * wide + 2.0 * v + .6) + .012 * cos(23 * wide - 3 * v)) * (1 - v) ** .45 * min(1., (1 - v) * 6) * (1 - calm)
        q = np.array([x, y, z])
        ix = 105 + q[0] / (.004 * s)
        iy = q[1] / (.009 * s)
        k, l = int(ix), int(iy)
        if 0 <= k < 209 and 0 <= l < 209:
            a, c = g.drape[k, l:l + 2]
            e, d = g.drape[k + 1, l:l + 2]
            depth = (a + (ix - k) * (e - a)) * (1 - iy + l) + (c + (ix - k) * (d - c)) * (iy - l)
            gap = depth - q[2]
            q[2] += .5 * (gap + sqrt(gap * gap + (.012 * s) ** 2))
        # The right arm hangs in front of the cloth when it is lowered: stay behind it.
        need = back + (.102 + .020 * exp(-((t - .46) / .12) ** 2)) * s
        if q[2] < need:
            q[2] += (need - q[2]) * blend(-x / w, .60, .92) * (1 - blend(-t, .14, .42)) * blend(.90 - t, 0., .08)
        q[2] += lift * s
        return q

    def length(k, lift):
        def at(u, v):
            x = ends[k] + (right - ends[k]) * u
            low = hem(x, k)
            return rest(x, low + (top(x, k) - low) * v, v, lift)
        return at

    def driver(u, v):
        x = left + (right - left) * u
        low = min(float(np.interp(x, *zip(*hems[k]))) for k in range(3) if x <= ends[k] + 1e-9)
        low = min(low, crest(x) - .04)
        return rest(x, low + (crest(x) - low) * v, v, .012, 0.)
    g.mantle = driver
    start = len(g.p)
    with group(g, 2):
        behind = lambda q: q - np.array([0., 0., 1.])
        hang(g, table(g, 26, 22, length(2, .006)), UNDER, behind)
        hang(g, table(g, 30, 22, length(1, .013)), UNDER, behind)
        grid = table(g, 44, 26, length(0, .020))
        at, lean = hang(g, grid, WOOL, behind)
        # Where the gate is to lie, counted before the cloth is drawn in towards the shoulder.
        nominal = left - (left - GATE[0]) * 2.57 / (1.95 + .62 * (1 - blend(GATE[1], .25, .80)))
        u0 = (left - nominal) / (left - right)
        low = hem(nominal, 0)
        v0 = (GATE[1] - low) / (crest(nominal) - low)
        gate(g, at, lambda u, v, h: at(u, v) + unit(lean(u, v)) * h * s, lean, u0, v0, .150, .196, du=.24, dv=.48, closed=False)
    return start


def cowl(g, env):
    """The cowl: three thick rolls of the cape round the neck, as wide as the shoulders,
    high behind the head and drawn down in front to the brooch. Inside, the cloth turns down to the neck."""
    b, s = g.b, g.s
    wide, middle, deep = b.pattern.neckline
    base = b.y + b.h
    # Along the fold from the outer foot up over the rim and down inside: how far out
    # (1 is the outline of the cowl) and how high above the root of the neck, behind and in front.
    fold = np.array([(1.00, -.078, -.150), (1.10, -.042, -.126), (1.01, -.010, -.108), (.90, .008, -.095), (1.00, .036, -.080),
                     (.90, .060, -.064), (.78, .070, -.054), (.86, .092, -.042), (.76, .106, -.032), (.64, .106, -.030),
                     (.54, .086, -.046), (.44, .050, -.066), (.38, .022, -.082)])
    curve = CubicSpline(np.linspace(0, 1, len(fold)), fold, axis=0)

    def dip(a):
        return exp(-(abs(near(a, .04)) / .70) ** 1.8)

    def at(u, v):
        a = 2 * pi * u - pi
        reach, behind, before = curve(v)
        across, along = 1.12 * b.width, (.135 if cos(a) > 0 else .165) * s
        span = 1 / sqrt((sin(a) / across) ** 2 + (cos(a) / along) ** 2)
        front = dip(a)
        reach = reach * (1 - .10 * front) + (.030 * sin(7 * a + 9 * v) + .020 * sin(13 * a - 11 * v + 1.) + .010 * sin(29 * a + 5 * v)) * sin(pi * v) ** .6
        high = behind + (before - behind) * front - .105 * sin(a) ** 2 * min(1., reach) ** 2 * (1 - blend(v, .55, .8))
        return np.array([span * reach * sin(a), base + s * high, middle - span * reach * cos(a)])
    grid = table(g, 72, 24, at)
    outer = grid.shape[0] * 3 // 4
    grid[:outer] = env.clear(grid[:outer], .004 * s)
    grid[:, -1] = grid[:, 0]
    start = len(g.p)
    sheet(g, grid, WOOL)
    outward(g, start, lambda q: np.array([0., q[1], middle]))


def pinned(g, first):
    """The cup of the Fisher King holds the cape together at the breast, on the outermost fold there.
    first is where the cloth it may rest on begins."""
    from Insignia import brooch
    b, s = g.b, g.s
    a0, t0 = .045, .826
    base = b.point(a0, t0, 0.)
    way = unit(b.point(a0, t0, .05) - base)
    # How far out the last cloth lies along the line through that place.
    points = np.asarray(g.p, dtype=float)
    faces = np.asarray([f for f in g.f if f[0] >= first])
    p0, p1, p2 = points[faces].transpose(1, 0, 2)
    e1, e2 = p1 - p0, p2 - p0
    h = np.cross(way, e2)
    det = (e1 * h).sum(1)
    good = abs(det) > 1e-12
    inv = np.where(good, 1. / np.where(good, det, 1.), 0.)
    off = base - p0
    u = (off * h).sum(1) * inv
    q = np.cross(off, e1)
    v = (q @ way) * inv
    far = (e2 * q).sum(1) * inv
    hit = good & (u >= 0) & (v >= 0) & (u + v <= 1) & (far > 0) & (far < .11 * s)
    reach = float(far[hit].max()) if hit.any() else .02 * s
    pin = len(g.p)
    brooch(g, a0, t0, (reach + .003 * s) / (.436 * s), gold, 1.9)
    g.pin = (pin, len(g.p))


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        edge = shirt(g, neck)
        gambeson(g, edge)
        strap(g)
        corset(g)
    fitted = len(g.p)
    with group(g, 1):
        skirt(g)
        satchel(g)
        key(g)
    g.support()
    start = train(g)
    env = Envelope(g.b)
    env.lay(g, 0, fitted)
    env.lay(g, start)
    g.steady = []
    steady(g)
    with group(g, 3):
        over = mark = len(g.p)
        cape(g, env)
        env.lay(g, mark)
        mark = len(g.p)
        cowl(g, env)
        env.lay(g, mark)
    with group(g, 0):
        if g.level < 3:
            pinned(g, over)


def trousers(g, leg):
    """Stout brown cloth, close on the thigh and creased at the knee, pushed into the boots.
    The wound runs in red down the right thigh."""
    s, k, h = g.s, leg.knee, leg.hip
    CLOTH, SEAM = brown, belt
    tuck = k * .885

    def ease(angle, y, side):
        t = leg.t(y)
        if y < tuck - k * .03:
            return .0050
        loose = .0105 + .0060 * exp(-((t - 1.02) / .13) ** 2) + .0030 * exp(-((t - 1.50) / .28) ** 2) - .0050 * blend(t, 1.66, 1.95)
        # It bunches above the boot and behind the knee, and drags in long folds down the thigh.
        rings = sin(52 * t + 1.4 * cos(2 * angle + side) + 1.7 * side) + .5 * sin(83 * t + 3 * angle + side)
        loose += .0032 * rings * (.30 + 1.2 * exp(-((t - .98) / .15) ** 2) + .35 * exp(-((t - 1.60) / .12) ** 2))
        loose += .0024 * sin(3 * angle + 5 * t + 2 * side) * blend(t, 1.05, 1.35) * (1 - blend(t, 1.6, 1.9))
        loose *= 1 - .50 * blend(t, 1.85, 2.05)
        return .0050 + (loose - .0050) * blend(y, tuck - k * .03, tuck + k * .04)
    leg.cloth(CLOTH, ease, 40, 62)
    if g.level < 3:
        for side in (-1, 1):
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0008) for y in np.linspace(tuck, leg.waist, 46)], .0022, SEAM, 4)

        def wound(t, across=0., along=0.):
            y = k + (h - k) * (.10 + .70 * t + along)
            angle = .30 + .22 * t + .12 * sin(t * 8 + .4) + .05 * cos(t * 19) + across
            return leg.at(-1, angle, y, ease(angle, y, -1), .0034)
        g.tube([wound(t) for t in np.linspace(0, 1, 41)], .0032, red, 6)
        for j, (t, sign, reach) in enumerate(((.10, 1, .30), (.22, -1, .36), (.33, 1, .26), (.45, -1, .40), (.56, 1, .34), (.66, -1, .28), (.77, 1, .38), (.88, -1, .30), (.95, 1, .20))):
            g.tube([wound(t, sign * w * reach, .075 * w * w) for w in np.linspace(0, 1, 8)], .0021, red, 4)
            if g.level < 2 and j % 2 == 0:
                g.tube([wound(t + .05, -sign * w * reach * .5, .035 * w) for w in np.linspace(0, 1, 5)], .0016, red, 4)


def shoes(g, foot):
    """Tall plain boots of brown leather. The top is turned down in a deep stiff cuff
    that stands away from the leg; a strap lies round the ankle."""
    s, leg = g.s, foot.leg
    k = leg.knee
    HIDE_, CUFF, SOLE, SEAM = brown, suede, belt, cord
    top = k * .885
    ankle = foot.ankle + .050 * s
    long = foot.long + .022 * s
    back = foot.back + .012 * s
    thick = .013 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        def loose(angle, v, side=side):
            # Stiffer than most: a few deep folds at the ankle, the leg almost smooth.
            folds = sin(19 * v + 2 * cos(2 * angle - 3 * v) + side) + .4 * sin(37 * v + 2 * angle)
            return max(.0072, .0112 + .0082 * folds * (.30 + 1.1 * exp(-(v / .34) ** 2)) * min(1, v * 7) + .0020 * cos(7 * angle + 2 * v))

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            return leg.at(side, angle, ankle + (top - ankle) * v, loose(angle, v), lift)
        g.patch(44, 24, shaft, HIDE_, side < 0)

        # The cuff: turned down from the top, deepest in front and behind, notched at the outside.
        def cuff(u, v, side=side):
            angle = 2 * pi * u
            deep = k * (.215 + .008 * cos(angle - .5) - .030 * exp(-(near(angle, pi / 2) / .10) ** 2))
            y = top + k * .012 - deep * (1 - v)
            return leg.at(side, angle, y, loose(angle, 1.) + .004, .004 + .013 * (1 - v) ** .7 + .0015 * sin(4 * angle + 2 * v))
        slab(g, 44, 7, cuff, CUFF, .0038, flip=side < 0, edges=(2,))
        g.patch(44, 2, lambda u, v: cuff(u, 1.) + (shaft(u, .97, -.004) - cuff(u, 1.)) * v, CUFF, side < 0)
        if g.level < 3:
            g.tube([shaft(.0, v, .0016) for v in np.linspace(.10, .80, 22)], .0019, SEAM, 4)
            g.tube([shaft(.5, v, .0016) for v in np.linspace(.04, .86, 22)], .0019, SEAM, 4)

        # The foot: a round toe, a stout welted sole and a low heel.
        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.76 + .26 * blend(f, .10, .60) - .10 * blend(f, .80, 1.)) + .007 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .64
            lift = .006 * s * blend(f, .80, 1.) ** 2
            return np.array([side * (.5 * (inner + outer) + half * spread), lift, back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0040 * s)
            q[1] += thick
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + (.030 + .008 * blend(f, .6, .2)) * s
            return q

        def girth(u):
            q, f = plan(u)
            pull = .30 + .22 * blend(f, .40, .95)
            q[0] += (side * ax - q[0]) * pull
            q[2] += (az - .026 * s - q[2]) * pull * .80
            reach = max(0., min(1., (back - q[2]) / foot.long))
            q[1] = max(thick + .046 * s, foot.section(reach)[2] * (.70 + .30 * blend(f, .25, .85)) + .015 * s)
            return q

        def collar(u, side=side):
            # Round the ankle the same way as round the sole: heel behind, outside out.
            return shaft(.5 - u, 0.)
        upper = Drape.through([welt, wall, girth, collar])
        g.patch(44, 18, upper, HIDE_, side > 0)

        def sole(u, v):
            q, f = plan(u, .0040 * s)
            heel = .009 * s * (1 - blend(f, .26, .30))
            q[1] = (q[1] + thick) * v - (.001 + (0 if v else heel)) * (1 - v) + (0 if v else .005 * s * blend(f, .30, .36) * (1 - blend(f, .80, 1.)))
            return q
        g.patch(44, 3, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            middle = np.array([side * ax, q[1], back - .5 * long])
            return q + (middle - q) * v * .96
        g.patch(44, 4, tread, SOLE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0030, SOLE)
            g.stitch(lambda u, v: welt(u) + [0, .004 * s, 0], 0, 54, SEAM, r=.0011)
            g.points(15, lambda t: upper(.0, .30 + .60 * t) + [0, 0, .0014 * s], .0017, SEAM)

        # A strap round the ankle, low over the instep and high behind the heel, with a small buckle outside.
        def band(u, v, side=side):
            angle = 2 * pi * u
            y = ankle + (.010 + .026 * v + .012 * (1 - cos(angle))) * s
            return leg.at(side, angle, y, .0112 + .0082 * 1.1, .0022 + .0012 * sin(pi * v))
        g.patch(40, 3, band, CUFF, side < 0)
        if g.level < 3:
            for v in (0., 1.):
                g.ring(band, v, .0016, SOLE)
            q = band(.25, .5)
            g.bead(q + unit(q - leg.middle(side, q[1])) * .003 * s, .0046, gold)


def head(g, at):
    """A plain circlet of dark iron, like the bow of a key, with the barred gate standing small at the brow."""
    METAL = quilt
    if g.level > 2:
        g.patch(40, 2, lambda u, v: at(2 * pi * u - pi, (v - .5) * .010, .004), METAL)
        return
    g.patch(56, 2, lambda u, v: at(2 * pi * u - pi, (v - .5) * .010, .0045), METAL)
    g.patch(56, 2, lambda u, v: at(2 * pi * u - pi, (v - .5) * .010, .0020), METAL, True)
    for d in (-.005, .005):
        g.points(73, lambda t: at(2 * pi * t - pi, d, .0034), .0017, METAL)
    # The gate: an arch and three bars rising from the band.
    wide = .19
    foot, spring = .005, .020
    arc = [(wide * cos(t), spring + .021 * sin(t)) for t in np.linspace(pi, 0, 13)]
    g.tube([at(a, d, .0046) for a, d in [(-wide, foot)] + arc + [(wide, foot)]], .0021, METAL, 5)
    for x in (-.5, 0., .5):
        g.tube([at(wide * x, d, .0046) for d in np.linspace(foot, spring + .021 * sqrt(1 - x * x), 5)], .0017, METAL, 4)
    if g.level < 2:
        for k in range(10):
            a = pi * (k + .5) / 5 - pi
            if abs(near(a, 0)) > .3:
                g.bead(at(a, 0., .0052), .0024, gold)
