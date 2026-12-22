"""The Watch, cut from its concept sheet in art/Armour/Warden.

A sleeveless coat of taupe linen quilted in upright channels over a dark blue
woollen shirt with buttoned cuffs. The coat has a standing blue collar open at
the throat, a broad blue band down the front, blue binding at the armholes and
the hem, and closes with three leather straps on the chest and one below the
belt; from there down the fronts hang apart. A leather belt at the waist, a
small iron key on a knotted blue cord, the cup worked in gold thread on the
left breast, and on the back a square of blue cloth with the barred gate sewn
on in tape. Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np

from model import unit, blue, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, couch, turnup

SHIRT, QUILT, FACING = ink, quilt, blue
LEATHER, DARK = brown, belt
TAPE, THREAD, IRON, KNOT, BRASS = ivory, cord, orange, red, gold
LANES = 22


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


def patch(g, grid, mat, core, thick=.0018):
    """A piece of cloth sewn flat on another, given as a grid of points: its face and its four edges.
    Returns the face and its outward lean as functions."""
    out = Drape.normals(grid)
    flip = bool(sum(float(n @ (q - core(q))) for n, q in zip(out.reshape(-1, 3)[::5], grid.reshape(-1, 3)[::5])) < 0)
    if flip:
        out = -out
    inner = grid - out * thick * g.s
    b, a = grid.shape[0] - 1, grid.shape[1] - 1
    sheet(g, grid, mat, flip)
    middle = grid.reshape(-1, 3).mean(0)
    for k in (0, 1):
        # Each edge looks away from the middle of the piece, whichever way the grid runs.
        start = len(g.p)
        g.grid(1, b, lambda t, v: grid[round(v * b), k * a] * (1 - t) + inner[round(v * b), k * a] * t, mat)
        outward(g, start, lambda q: middle)
        start = len(g.p)
        g.grid(a, 1, lambda u, t: grid[k * b, round(u * a)] * (1 - t) + inner[k * b, round(u * a)] * t, mat)
        outward(g, start, lambda q: middle)
    return sampler(grid), sampler(out)


def gate(g, at, lean, wide, tall, strip=.0125, lift=.0022):
    """The barred gate sewn on in tape in the middle of a flat piece: an arch, three bars and a sill.

    The piece is laid out by distance, not by its own coordinates, so the
    arch stays an arch however the cloth is stretched over the back."""
    from scipy.interpolate import LinearNDInterpolator
    s = g.s
    origin = at(.5, .5)
    out = unit(lean(.5, .5))
    up = unit(np.array([0., 1., 0.]) - out * out[1])
    right = np.cross(up, out)
    flat, where = [], []
    for u in np.linspace(0, 1, 23):
        for v in np.linspace(0, 1, 23):
            q = at(u, v) - origin
            flat.append((q @ right, q @ up))
            where.append((u, v))
    find = LinearNDInterpolator(np.array(flat), np.array(where))

    def place(x, y):
        u, v = find(x * s, y * s)
        if np.isnan(u):
            return None
        return at(float(u), float(v)) + unit(lean(float(u), float(v))) * lift * s

    def ribbon(path, seed):
        path = np.asarray(path, float)
        way = unit(np.gradient(path, axis=0))
        across = np.column_stack([-way[:, 1], way[:, 0]])
        rows = []
        for k, (p, e) in enumerate(zip(path, across)):
            half = strip * (1 + .08 * sin(k * 1.7 + seed)) / 2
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
    posts = np.linspace(foot, spring, 5)[::fine]
    arc = np.linspace(pi, 0, 13)[::fine]
    ribbon([(-half, y) for y in posts] + [(half * cos(t), spring + half * sin(t)) for t in arc[1:-1]] + [(half, y) for y in posts[::-1]], 1.)
    for k, x in enumerate((-.5 * half, 0., .5 * half)):
        ribbon([(x, y) for y in np.linspace(foot, spring + sqrt(half * half - x * x), 9)[::fine]], 2. + k)
    ribbon([(x, foot) for x in np.linspace(-half - .010, half + .010, 9)[::fine]], 6.)


def sleeves(g):
    """The shirt's sleeves, gathered into buttoned cuffs."""
    for side in (-1, 1):
        g.sleeve(side, -.20, .875, SHIRT, .014, None, .026, seam=SHIRT)
        cuff = g.sleeve(side, .862, .952, SHIRT, .0062, None)
        if g.level < 3:
            for v in (.08, .92):
                g.tube([cuff(i / 24, v) for i in range(25)], .0015, THREAD)
            for v in (.30, .70):
                g.bead(cuff(.72, v), .0040, DARK)


def coat(g, neck):
    """The body of the coat from the belt up: quilted linen, a blue band down the front, a standing blue collar."""
    pt, s = g.b.point, g.s

    def rolls(a, v):
        return 0. if g.level else .0046 * abs(sin(LANES / 2 * a)) ** .7 * (1 - blend(v, .84, .97))
    edge = neck.vee(lambda a: max(1.052 + .010 * (.5 - .5 * cos(a)), neck.floor(a) + .004), .935, .20, .9)

    # The coat has no sleeves. Over the shoulder it reaches from the collar to a
    # little short of the point of the shoulder; past that the shoulder and the
    # arm are the shirt's, and under the arm the armhole is cut down.
    widest = min(abs(pt(pi / 2, .945, .0160)[0]), abs(pt(-pi / 2, .945, .0160)[0]))
    outer = min(.80 * g.b.width, .82 * widest)

    def reach(x, back):
        """The angle from the middle of the front or the back at which the coat's top is x out."""
        lo, hi = 0., pi / 2
        for _ in range(24):
            mid = (lo + hi) / 2
            if abs(pt(pi + mid if back else mid, .945, .0160)[0]) < x:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    armhole = {back: reach(outer, back) for back in (False, True)}

    def top(a):
        back = abs(near(a, 0)) > pi / 2
        over = abs(near(a, pi if back else 0))
        return min(.968, edge(a) - .012) - .25 * blend(over, armhole[back], armhole[back] + .24)
    # Past the armhole the shoulder is the shirt's, which runs on under the coat.
    for side in (-1, 1):
        lo, hi = armhole[False] - .10, pi - armhole[True] + .10
        g.wrap(.80, .90, SHIRT, .0125, hi=lambda a: .990 - .90, span=(lo, hi) if side > 0 else (-hi, -lo), n=20, m=8)
    g.wrap(.30, .90, QUILT, .0160, hi=lambda a: top(a) - .90, wave=rolls, n=132, m=28)
    if g.level < 2:
        # The stitching that holds the wadding, in the furrow between one roll and the next.
        for k in range(LANES):
            a = -pi + 2 * pi * k / LANES
            if abs(near(a, 0)) > .30:
                g.points(26, lambda t: pt(a, .31 + (top(a) - .325) * t, .0166), .0010, THREAD)
    g.wrap(.30, .90, FACING, .0215, hi=lambda a: top(a) - .90, span=(-.27, .27), n=8, m=28)
    if g.level < 3:
        for a in (-.245, .245):
            g.points(34, lambda t: pt(a, .31 + (top(a) - .32) * t, .0228), .0011, THREAD)
        g.points(30, lambda t: pt(0., .31 + (top(0.) - .32) * t, .0222), .0016, DARK)
    start, first = len(g.p), len(g.f)
    g.wrap(.940, .90, FACING, .0250, hi=lambda a: edge(a) - .90, n=64, m=6)
    neck.finish(start, first, FACING)
    return edge


def fastenings(g):
    """Three leather straps across the chest, each through a keeper on either side, and the belt."""
    pt, s = g.b.point, g.s
    for t0 in (.870, .705, .540):
        def strap(u, v, t0=t0):
            return pt(-.34 + .68 * u, t0 + .030 * (v - .5), .0245 + .0010 * sin(pi * u))
        slab(g, 8, 1, strap, LEATHER, .0024)
        for side in (-1, 1):
            def keeper(u, v, t0=t0, side=side):
                return pt(side * .245 + .034 * (u - .5), t0 + .052 * (v - .5), .0282 - .0030 * (2 * v - 1) ** 2)
            slab(g, 1, 4, keeper, DARK, .0020)

    def band(u, v):
        return pt(2 * pi * u - pi, .322 + .072 * v, .0275 + .0030 * sin(pi * v) ** .6)
    face = slab(g, 64, 2, band, LEATHER, .0030, edges=(2, 3))
    if g.level < 3:
        for k in range(5):
            q = face(.5 + (-.060 + .022 * k), .5)
            g.bead(q + unit(q - axis(g)(q)) * .0006 * s, (.0030, .0030, .0012), DARK)

        def loop(u, v):
            return pt(.44 + .030 * (u - .5), .322 + .072 * (v * 1.16 - .08), .0320 - .0030 * (2 * v - 1) ** 2)
        slab(g, 1, 4, loop, DARK, .0020)


def fall(g, a, y, off=0., depth=0.):
    """Where the skirt of the coat passes at angle a and height y."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
    drop = max(0., 1 - y / b.y)
    swell = .040 * drop
    fold = depth * cos(LANES * a) * min(1., drop * 5.) if depth else 0.
    p += g.s * np.array([(swell + fold) * sin(a), 0, -(swell * .8 + fold) * cos(a)])
    p[1] = y
    return p


def skirt(g):
    """The coat below the belt: open in front from the last strap down, its edges faced in blue and its hem bound."""
    b, s = g.b, g.s
    core = axis(g)
    top = b.y + b.h * .345

    def hem(a):
        return .735 + .004 * cos(LANES * a) + .004 * sin(3 * a + .5)

    def part(v):
        return .012 + .034 * (1 - v) ** 2

    def at(u, v, off=.010, depth=.0045):
        a = part(v) + (2 * pi - 2 * part(v)) * u
        low = b.y * hem(a)
        return fall(g, a, low + (top - low) * v, off, depth)
    # The hips are drawn as an oval, and some builds stand out beyond it: move clear of the body itself.
    env = Envelope(b)
    face = table(g, 100, 14, at)
    # Further out over the seat, where the trousers are underneath.
    room = np.repeat(.008 + .009 * np.linspace(0, 1, face.shape[0]) ** .7, face.shape[1]) * s
    face = env.clear(face, room)
    sheet(g, face, QUILT)
    turnup(g, face, QUILT)
    if g.level < 2:
        # Stitched down every furrow, and round the hem.
        cloth = sampler(face)
        lifted = lambda u, v: cloth(u, v) + unit(cloth(u, v) - core(cloth(u, v))) * .0007 * s
        for k in range(1, LANES):
            u = (2 * pi * (k + .5) / LANES - part(.5)) / (2 * pi - 2 * part(.5))
            if .05 < u < .95:
                g.tube([lifted(u, v) for v in np.linspace(.02, .96, 18)], .0010, THREAD, 3)
        g.tube([lifted(i / 100, .030) for i in range(101)], .0009, THREAD, 3)
    g.tube([face[0, i] + [0, .002 * s, 0] for i in range(face.shape[1])], .0044, FACING)
    # The blue facing down both front edges.
    for side in (1, -1):
        def facing(u, v, side=side):
            a = part(v) + .26 * u
            low = b.y * hem(a)
            return env.clear([fall(g, side * a, low + (top - low) * v, .0135)], .0115 * s)[0]
        band = slab(g, 4, 14, facing, FACING, .0016, flip=side < 0, edges=(0, 2))
        if g.level < 3:
            g.points(24, lambda t: band(.92, t) + unit(band(.92, t) - core(band(.92, t))) * .0008 * s, .0011, THREAD)

    # Inside, a lining of the same blue, deeper than the folds.
    def lining(u, v):
        a = 2 * pi * u - pi
        low = b.y * (hem(a) + .010)
        # Only below the seat: higher up a coarse lining would cut across the hollow of the back and show through.
        y = low + (b.y * .97 - low) * v
        return fall(g, a, y, -.006 - .012 * min(1., 4 * max(0., 1 - y / b.y)))
    start = len(g.p)
    sheet(g, table(g, 48, 5, lining), FACING)
    outward(g, start, lambda q: 2 * q - core(q))
    # The fourth strap holds the fronts together below the belt.
    high = b.y + b.h * .215

    def strap(u, v):
        return env.clear([fall(g, -.34 + .68 * u, high + .030 * b.h * (v - .5), .0205 + .0010 * sin(pi * u))], .0165 * s)[0]
    slab(g, 8, 1, strap, LEATHER, .0024)
    for side in (-1, 1):
        def keeper(u, v, side=side):
            return env.clear([fall(g, side * .245 + .034 * (u - .5), high + .052 * b.h * (v - .5), .0242 - .0030 * (2 * v - 1) ** 2)], .0190 * s)[0]
        slab(g, 1, 4, keeper, DARK, .0020)

    def driver(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * .735
        return fall(g, a, low + (b.y + .205 * b.h - low) * v, .010)
    g.skirt = driver


def key(g):
    """A small iron key on a blue cord knotted round the belt, on the right."""
    b, s, pt = g.b, g.s, g.b.point
    a0 = -.47
    top = b.y + b.h * .335
    origin = fall(g, a0, top, .024)
    down = unit(fall(g, a0, top - .12 * s, .024) - origin)
    out = np.array([sin(a0), 0., -cos(a0)])
    right = unit(np.cross(down, out))
    if right @ np.array([cos(a0), 0., sin(a0)]) < 0:
        right = -right
    out = np.cross(right, down)
    if out @ np.array([sin(a0), 0., -cos(a0)]) < 0:
        out = -out

    def spot(x, y, z=0.):
        return origin + s * (right * x + down * y + out * (z + .006))
    # The cord: doubled over the belt, knotted twice below it, and through the bow.
    for k in (-1, 1):
        g.tube([pt(a0 + .012 * k, .392, .0330), pt(a0 + .010 * k, .362, .0352), pt(a0 + .006 * k, .335, .0330), spot(.003 * k, .012, .002),
                spot(-.003 * k, .026, .003), spot(.003 * k, .040, .002), spot(.0025 * k, .052, .001)], .0026, KNOT, 5)
    for y in (.018, .033):
        g.bead(spot(0., y, .003), (.0070, .0058, .0058), KNOT)
    turn = np.linspace(0, 2 * pi, 17)
    g.tube([spot(.0130 * sin(t), .066 - .0115 * cos(t), .001) for t in turn], .0030, IRON, 6)
    g.tube([spot(0., y, .001) for y in (.076, .090, .108, .126)], .0029, IRON, 6)
    g.tube([spot(0., .0815, .001), spot(0., .0865, .001)], .0042, IRON, 6)
    thick = out * .0034 * s
    for x0, x1, y0, y1 in ((.002, .012, .108, .127), (.012, .019, .108, .114), (.012, .019, .121, .127)):
        block(g, spot(x0, y0, -.0005), right * (x1 - x0) * s, down * (y1 - y0) * s, thick, IRON)


def badge(g):
    """A square of the blue cloth sewn between the shoulders, and the gate on it in tape."""
    pt, s = g.b.point, g.s
    core = axis(g)

    def at(u, v):
        t = .618 + .322 * v
        here = pt(pi, t, .0215)
        # As wide at the waist of it as at the shoulders: the angle it takes grows where the back is narrower.
        half = .105 * s / max(.05, float(np.hypot(here[0], here[2] - core(here)[2])))
        return pt(pi + half * (1 - 2 * u), t, .0215)
    face, lean = patch(g, table(g, 14, 12, at), FACING, core)
    gate(g, face, lean, .150, .135)
    if g.level < 2:
        # Long running stitches hold it down.
        for k in range(40):
            w = (k + .5) / 40
            for u, v, du, dv in ((w, .035, .014, 0.), (w, .965, .014, 0.), (.03, w, 0., .016), (.97, w, 0., .016)):
                ends = [face(u - du / 2, v - dv / 2), face(u + du / 2, v + dv / 2)]
                g.tube([q + unit(q - core(q)) * .0009 * s for q in ends], .0010, THREAD, 3)


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        coat(g, neck)
        fastenings(g)
        badge(g)
        # The cup is worked in gold thread on the left breast.
        g.badge(.50, .800, .0215)
    with group(g, 1):
        skirt(g)
        key(g)
    g.drivers = [(g.skirt, 1, True)]


def trousers(g, leg):
    """Dark brown wool, cut straight and rather full, creased at the knee and pushed into the boots.
    The wound is a few red strokes that cross on the right thigh."""
    s, k, h = g.s, leg.knee, leg.hip
    WOOL, SEAM = brown, belt
    tuck = k * .775

    def ease(angle, y, side):
        t = leg.t(y)
        if y < tuck - k * .03:
            return .0050
        loose = .0145 + .0050 * exp(-((t - 1.05) / .20) ** 2) + .0040 * exp(-((t - 1.50) / .30) ** 2) - .0070 * blend(t, 1.64, 1.95)
        rings = sin(41 * t + 1.6 * cos(2 * angle + side) + 2.6 * side) + .5 * sin(67 * t + 3 * angle - side)
        loose += .0034 * rings * (.35 + 1.0 * exp(-((t - .86) / .12) ** 2) + .8 * exp(-((t - 1.08) / .16) ** 2))
        loose += .0030 * sin(4 * angle + 5 * t + side) * blend(t, 1.0, 1.3)
        loose *= 1 - .60 * blend(t, 1.85, 2.05)
        return .0050 + (loose - .0050) * blend(y, tuck - k * .03, tuck + k * .05)
    leg.cloth(WOOL, ease, 40, 62)
    if g.level < 3:
        for side in (-1, 1):
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0008) for y in np.linspace(tuck, leg.waist, 46)], .0022, SEAM, 4)
        # The strokes of the wound, each from high outside to low inside or back again.
        for a0, t0, a1, t1, bend in ((.62, 1.80, .10, 1.42, .05), (.10, 1.84, .58, 1.46, -.04), (.40, 1.86, .34, 1.36, .03), (.70, 1.66, .22, 1.58, .02), (.16, 1.70, .52, 1.30, -.03)):
            def stroke(w, a0=a0, t0=t0, a1=a1, t1=t1, bend=bend):
                angle = a0 + (a1 - a0) * w + bend * sin(pi * w)
                y = leg.height(t0 + (t1 - t0) * w)
                return leg.at(-1, angle, y, ease(angle, y, -1), .0032)
            g.tube([stroke(w) for w in np.linspace(0, 1, 12)], .0024, red, 5)


def shoes(g, foot):
    """Plain brown boots to the middle of the calf, the top a little wide, with a strap round the ankle and one over the instep."""
    s, leg = g.s, foot.leg
    k = leg.knee
    HIDE, STRAP, SOLE, SEAM = brown, suede, belt, cord
    top = k * .625
    ankle = foot.ankle + .050 * s
    long = foot.long + .022 * s
    back = foot.back + .012 * s
    thick = .013 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        def loose(angle, v, side=side):
            # A plain stiff shaft: a few folds over the ankle, and the mouth stands open.
            folds = sin(17 * v + 2 * cos(2 * angle - 3 * v) + 2 * side) + .4 * sin(31 * v + 2 * angle)
            return max(.0072, .0118 + .0058 * folds * (.20 + 1.1 * exp(-(v / .30) ** 2)) * min(1, v * 7) + .0050 * blend(v, .55, 1.) + .0016 * cos(5 * angle + 2 * v))

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            y = ankle + (top + k * .012 * cos(angle) - ankle) * v
            return leg.at(side, angle, y, loose(angle, v), lift)
        g.patch(44, 22, shaft, HIDE, side < 0)
        # The mouth is turned in, so that the top has an edge and an inside.
        g.patch(44, 2, lambda u, v: shaft(u, 1.) + (shaft(u, .93, -.0085) - shaft(u, 1.)) * v, HIDE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: shaft(u, 1.), 0, .0026, SOLE)
            g.tube([shaft(.0, v, .0016) for v in np.linspace(.10, .98, 22)], .0019, SEAM, 4)
            g.tube([shaft(.5, v, .0016) for v in np.linspace(.04, .98, 22)], .0019, SEAM, 4)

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
        g.patch(44, 18, upper, HIDE, side > 0)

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

        # One strap round the ankle, high behind the heel, and one across the instep under it.
        def band(u, v, side=side):
            angle = 2 * pi * u
            y = ankle + (.014 + .030 * v + .012 * (1 - cos(angle))) * s
            return leg.at(side, angle, y, .0118 + .0030, .0020 + .0012 * sin(pi * v))
        g.patch(40, 3, band, STRAP, side < 0)

        def instep(u, v, side=side):
            x = 2 * u - 1
            return upper(.5 + .23 * x, .74 + .12 * v - .10 * x * x) + np.array([0, .0026 * s * (1 - .5 * x * x), -.0010 * s])
        start = len(g.p)
        g.patch(14, 2, instep, STRAP)
        outward(g, start, lambda q, side=side: np.array([side * ax, 0., back - .5 * long]))
        if g.level < 3:
            for v in (0., 1.):
                g.ring(band, v, .0016, SOLE)
            q = band(.25, .5)
            g.bead(q + unit(q - leg.middle(side, q[1])) * .003 * s, .0044, gold)


def head(g, at):
    """A fillet of the coat's blue cloth, stitched along both edges and knotted behind, the two ends hanging."""
    CLOTH, STITCH = blue, cord
    g.patch(56, 3, lambda u, v: at(2 * pi * u - pi, (v - .5) * .022, .0040 + .0012 * sin(pi * v) + .0005 * sin(14 * pi * u)), CLOTH)
    g.patch(56, 2, lambda u, v: at(2 * pi * u - pi, (v - .5) * .022, .0016), CLOTH, True)
    if g.level < 3:
        for d in (-.0075, .0075):
            g.stitch(lambda u, v, d=d: at(2 * pi * u - pi, d, .0052), 0, 60, STITCH, r=.0008)
    g.bead(at(pi, 0., .0085), (.0100, .0085, .0070), CLOTH)
    middle = (at(0, 0, 0) + at(pi, 0, 0)) / 2
    for way in (-1, 1):
        def end(u, v, way=way):
            x = 2 * u - 1
            return at(pi + way * (.050 + .030 * v) + .030 * x, -.008 - .062 * v + .004 * abs(x) * v, .0070 + .0040 * sin(pi * v) + .0020 * way * x)
        for under in (0, 1):
            start = len(g.p)
            g.patch(3, 6, lambda u, v: end(u, v) + unit(middle - end(u, v)) * .0010 * g.s * under, CLOTH)
            outward(g, start, (lambda q: 2 * q - middle) if under else (lambda q: middle))
