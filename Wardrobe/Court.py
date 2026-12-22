"""The Living Court, cut from its concept sheet in art/Armour/Wayfarer.

A long coat of ivory brocade crossed left over right and open in a V, with a
worked band along every edge. Small pointed caps on the shoulders, and from
them hanging sleeves, open down the front over close blue ones buttoned with
pearls. A collar of gauze stands wired behind the head. A broad blue sash,
one end of it falling to the knee on the right, with a thorn worked in red
across it. The coat parts below the sash over marigold pleats, and a veil of
the same gauze hangs from two clasps on the shoulders to the calves, worked
with the river and the wheat. Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np

from model import unit, blue, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
from Woven import uv as areas
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, ragged, couch

COAT, PLEAT, SASH, GAUZE, BAND = linen, ivory, blue, rose, quilt
GILT, SILK, LINING = cord, ink, orange
VEIL = 15


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


def axis(g):
    """Somewhere inside the wearer at the height of a point, for telling which side of a cloth faces out."""
    middle = .5 * (g.b.point(0, .5, 0)[2] + g.b.point(pi, .5, 0)[2])
    return lambda q: np.array([0., q[1], middle])


def fall(g, a, y, off=0., flare=.20, pleats=0, depth=0., flute=0., count=0, phase=0.):
    """Where a skirt passes at angle a and height y: straight from the hips, opening towards the ground."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .005 + off)
    drop = max(0., 1 - y / b.y)
    swell = flare * drop ** 1.9
    fold = depth * cos(pleats * a + 1.7 * sin(3 * a)) * min(1., drop * 3.2) if pleats else 0.
    if flute:
        fold += flute * sin(count * a + phase + .6 * sin(2 * a)) * min(1., drop * 1.7) ** 1.5
    p += g.s * np.array([(swell + fold) * sin(a), 0, -(swell * .82 + fold) * cos(a)])
    p[1] = y
    return p


def spray(g, face, at, tall, lean, core, mat=None, thick=.0026):
    """A sprig worked in silk: a stem that leans as it climbs, with leaves in pairs. tall is in metres."""
    mat = SILK if mat is None else mat
    wide, high = Drape.span(face)
    wide, high = wide / g.s, high / g.s

    def lay(points, radius):
        couch(g, face, [(at[0] + x * tall / wide, at[1] + y * tall / high) for x, y in points], radius, mat, core=core)

    def stem(w):
        return np.array([lean * (.22 * w * w + .05 * sin(pi * w)), w])
    lay([stem(w) for w in np.linspace(0, 1, 9)], thick)
    if g.level > 1:
        return
    for k in range(5 if g.level == 0 else 3):
        w = .16 + .17 * k
        for way in (-1, 1):
            root = stem(w)
            reach = .30 * (1 - .45 * w)
            lay([root, root + np.array([way * reach * .55, .10]), root + np.array([way * reach, .22])], thick * .8)


def border(g, face, core, v=.06, turns=9, deep=.025, edge=.018):
    """A worked band along the foot of a panel: sprigs standing in a row between two lines of gilt."""
    if g.level > 2:
        return
    wide, high = Drape.span(face)
    across = np.linspace(.03, .97, 4 * turns + 1)
    for line in (edge, v + 2.6 * deep):
        couch(g, face, [(u, line) for u in across], .0020, GILT, core=core)
    for k in range(turns):
        spray(g, face, (.05 + .90 * (k + .5) / turns, edge + .012), 2.2 * deep * high / g.s, 1 if k % 2 else -1, core)


def sleeves(g):
    """Close blue sleeves buttoned with pearls, a pointed cap on each shoulder, and the coat's own sleeves hanging open from under it to the knee."""
    s = g.s
    for side in (-1, 1):
        cut = Drape.arm(g, side)
        under = g.sleeve(side, -.19, .965, SASH, .003, None, .004, seam=SASH)
        if g.level < 3:
            for k in range(7):
                # A row of pearl buttons up the back of the forearm.
                at = under(.50, .66 + .05 * k)
                g.bead(at + unit(at - cut.center(.66 + .04 * k)) * .003 * s, .0034, petal)
            g.points(33, lambda u: under(u, .985), .0026, GILT)

        # The hanging sleeve: whole round the top of the arm, open in front
        # below it, and cut on the slant so that it ends at the knee behind.
        def hanging(u, v):
            gap = .50 * blend(v, .22, .46)
            a = pi / 2 + gap + (2 * pi - 2 * gap) * u
            under_ = .5 - .5 * cos(a - pi)
            t = .08 + (.34 + .80 * under_ ** 1.25) * v
            folds = (.014 * sin(7 * a + 2 * v + side) + .006 * sin(13 * a - 2 * v)) * v
            wide = .024 + v ** 1.25 * (.018 + .105 * under_) + folds
            q = cut.center(t) + cut.radial @ (cut.radius(min(t, .5), a) + s * wide * np.array([cos(a), sin(a)]))
            q[1] -= s * (.070 * under_ * v ** 1.5)
            return q
        outer = table(g, 36, 22, hanging)
        rows, cols = outer.shape[0] - 1, outer.shape[1] - 1
        start = len(g.p)
        g.grid(cols, rows, lambda u, v: outer[round(v * rows), round(u * cols)], COAT)
        outward(g, start, lambda q: cut.center(.45))

        def lining(u, v):
            q = outer[round(v * rows), round(u * cols)]
            return q + (cut.center(.45) - q) * .03
        # The hanging sleeves are lined with marigold satin.
        start = len(g.p)
        g.grid(cols, rows, lining, LINING)
        outward(g, start, lambda q: 2 * q - cut.center(.45))
        face = sampler(outer)
        core = lambda q, cut=cut: cut.center(.45)
        border(g, face, core, .055, 7, .020, .014)
        if g.level < 3:
            for u in (.015, .985):
                couch(g, face, [(u, v) for v in np.linspace(.05, 1, 23)], .0022, GILT, core=core)

        # The cap: a short stiff wing over the point of the shoulder.
        def cap(u, v):
            x = 2 * u - 1
            angle = x * 1.10
            # It comes to a point over the arm and lies close.
            t = -.02 + (.115 - .075 * abs(x) ** 1.3) * v
            return on_arm(g, side, t, angle, .013 + .003 * v + .002 * sin(pi * u))
        wing = slab(g, 14, 6, cap, COAT, .0030, flip=side > 0, edges=(0, 1, 3))
        if g.level < 3:
            for v in (.90, .70):
                couch(g, wing, [(u, v - .12 * abs(2 * u - 1) ** 1.5) for u in np.linspace(.03, .97, 21)], .0022, GILT, core=core)


def bodice(g, neck):
    """The coat above the sash, open in a V, the left front lapped over the right with a worked band along each edge."""
    pt, s = g.b.point, g.s
    core = axis(g)
    edge = neck.vee(lambda a: max(.972, neck.floor(a) + .004), .66, .62, 1.)
    start, first = len(g.p), len(g.f)
    # Enough rows that the coarse copies still pass over the bust and not through it.
    g.wrap(.035, .90, COAT, .007, hi=lambda a: edge(a) - .90, wave=lambda a, v: .003 * sin(13 * a + 2 * v) * (1 - v), m=36, n=96)
    g.tucked = [(start, len(g.p))]
    neck.finish(start, first, COAT)

    # Each front runs from the side of the neck to the far side of the waist.
    def front(t):
        return -.14 + .76 * max(0., (t - .31) / .665) ** 1.45
    for side in (1, -1):
        def band(u, v, side=side):
            t = (.30 if side > 0 else .52) + (.975 - (.30 if side > 0 else .52)) * v
            a = side * (front(t) + .24 * u * (.55 + .45 * v))
            return pt(a, max(t, edge(a) - .0) if u < .02 else t, .0180 + .005 * (side > 0) + .0016 * sin(pi * u))
        face = slab(g, 3, 30, band, BAND, .0024, flip=side < 0)
        if g.level < 3:
            couch(g, face, [(.5 + .22 * sin(2 * pi * 11 * v), v) for v in np.linspace(.02, .98, 133)], .0020, SILK, core=core)
            for u in (.05, .95):
                couch(g, face, [(u, v) for v in np.linspace(0, 1, 25)], .0020, GILT, core=core)


def collar(g):
    """Gauze wired to stand behind the head: low where it leaves the coat in front, a hand high at the sides and back, its rim scalloped and set with pearls."""
    b, s, pt = g.b, g.s, g.b.point

    def fan(u, v):
        a = pi + (u - .5) * 5.1
        rise = sin(pi * u) ** .55
        scallop = abs(sin(7 * pi * u))
        q = pt(a, .955 + .020 * v, .012)
        away = np.array([sin(a), 0, -cos(a)])
        # Close to the neck at its foot, curling outward at the rim.
        q += s * away * (.004 + (.076 + .012 * scallop) * v ** 1.8 * rise)
        q[1] += s * (.072 * v * rise ** .8 + .014 * scallop * v ** 2 * rise)
        return q
    face = slab(g, 56, 9, fan, GAUZE, .0014, flip=False)
    if g.level < 3:
        g.points(85, lambda u: face(u, 1.), .0019, GILT)
        count = 29 if g.level < 2 else 15
        for k in range(count):
            g.bead(face((k + .5) / count, 1.) + np.array([0, .003 * s, 0]), .0034, petal)
        # The wires that hold it up.
        for k in range(1, 14):
            g.tube([face(k / 14, v) + np.array([0, 0, 0]) for v in np.linspace(.05, .98, 6)], .0012, GILT, 3)


def sash(g):
    """Blue silk folded three times round the waist."""
    start = len(g.p)
    for k in range(3):
        low = .132 + .062 * k

        def tilt(a, k=k):
            return .014 * sin(a + .5 + 2.3 * k)

        def crush(a, v, k=k):
            return .0055 * sin(pi * v) ** .6 + .0040 * sin(10 * v + 3 * sin(2 * a + k) + 4 * a)
        g.wrap(low, low + .092, SASH, .034 + .004 * k, hem=tilt, hi=tilt, wave=crush, n=64, m=7)
    g.band_range = (start, len(g.p))


def skirts(g):
    """Marigold pleats to the calf and the skirts of the coat over them, parted in front, with the fallen end of the sash."""
    b, s = g.b, g.s
    core = axis(g)

    def top(a):
        return b.y + b.h * (.165 + .010 * sin(a + 1.1))

    # Nobody should see daylight through the skirts: a plain lining hangs inside them all.
    def lining(u, v):
        a = .45 + (2 * pi - .90) * u
        low = b.y * .18
        return fall(g, a, low + (top(a) - low) * v, -.004, .240)
    start = len(g.p)
    sheet(g, table(g, 48, 5, lining), PLEAT)
    outward(g, start, lambda q: 2 * q - core(q))

    # The pleats part in front like the coat and fall away from the opening in steps.
    def pleats(u, v):
        a = .16 + (2 * pi - .34) * u
        open_ = min(u, 1 - u) * 2 * pi
        low = b.y * (.155 + .012 * sin(5 * a) + .07 * exp(-(open_ / .20) ** 2))
        return fall(g, a, low + (top(a) - low) * v ** .9, .004, .290, 46, .0090, .030, 17)
    slab(g, 168, 9, pleats, PLEAT, .0016, edges=())
    faces = {}
    for side in (1, -1):
        start_ = .06 if side > 0 else .20

        def at(u, v, side=side, start_=start_):
            edge = start_ + (.30 if side > 0 else .24) * (1 - v) ** 2.3
            a = side * (edge + (pi - edge) * u)
            low = b.y * (.215 + .018 * exp(-(u / .10) ** 2) + .010 * sin(5 * a))
            swing = sin(17 * a + side + .6 * sin(2 * a))
            y = low + (top(a) - low) * v ** .9 - b.y * .008 * swing * (1 - v) ** 3
            return fall(g, a, y, .024 + .005 * sin(9 * a + 2 * v) * (1 - v), .330, 0, 0., .042, 17, side * 1.)
        faces[side] = slab(g, 84, 9, (lambda u, v, at=at: at(1 - u, v)) if side < 0 else at, COAT, .0018, lining=BAND, edges=())
    for side, face in faces.items():
        border(g, face, core, .085, 13, .032, .020)
        if g.level < 3:
            u = .012 if side > 0 else .988
            couch(g, face, [(u, v) for v in np.linspace(.03, 1, 25)], .0024, GILT, core=core)
            couch(g, face, [(u + (.022 if side > 0 else -.022) + .007 * sin(2 * pi * 17 * v) * (1 if side > 0 else -1), v) for v in np.linspace(.04, .98, 205)], .0022, SILK, core=core)

    # One end of the sash falls on the right to the knee, spreading as it goes.
    def end(u, v):
        x = 2 * u - 1
        a = -.62 + x * (.13 + .15 * (1 - v)) + .02 * sin(5 * v)
        low = b.y * (.40 + .07 * abs(x - .3) ** 1.3 + .012 * sin(9 * x))
        return fall(g, a, low + (b.y + b.h * .20 - low) * v, .044 + .006 * sin(7 * v + 3 * x) * (1 - v) + .008 * sin(9 * a) * (1 - v), .30)
    drape = slab(g, 10, 24, end, SASH, .0014, edges=())
    if g.level < 3:
        couch(g, drape, [(u, .05 + .012 * sin(2 * pi * 4 * u)) for u in np.linspace(.04, .96, 33)], .0022, GILT, core=core)

        # The thorn: one stem from the cup down the fall of the sash and over
        # the front of the coat, forking again and again as it goes.
        rng = np.random.default_rng(41)

        def place(x, y):
            # It keeps to the right front of the coat, whose edge draws away from the middle towards the hem.
            return fall(g, -.27 - .24 * y ** 1.6 + x, b.y * (.90 - .56 * y), .062, .33)

        def branch(x, y, way, long, thick, depth):
            points = [(x, y)]
            for k in range(1, 7):
                w = k / 6
                points.append((x + way * long * (.45 if way > 0 else 1.) * w * (1 - .25 * w) + rng.normal(0, .006), y + long * .55 * w + rng.normal(0, .004)))
            g.tube([place(px, py) for px, py in points], thick, red, 4)
            if g.level < 2:
                for k in (2, 4):
                    px, py = points[k]
                    g.tube([place(px, py), place(px - way * .012, py + .012)], thick * .55, red, 3)
            if depth and g.level < 2:
                for k in (2, 4):
                    px, py = points[k]
                    branch(px, py, -way if k == 2 else way, long * .55, thick * .72, depth - 1)
        stem = [(.035 * sin(5 * w) - .04 * w, w) for w in np.linspace(0, 1, 33)]
        g.tube([place(x, y) for x, y in stem], .0036, red, 5)
        for j in range(8):
            x, y = stem[3 + 3 * j]
            branch(x, y, 1 if j % 2 else -1, .21 * (1 - .35 * y), .0030, 2 if g.level < 1 else 1)

    def driver(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * .155
        return fall(g, a, low + (b.y + .205 * b.h - low) * v, .014, .31)
    g.skirt = driver


def veil(g, env):
    """Gauze from two clasps on the shoulders down to the calves, falling in a swag between them and wide over both arms, worked with the river and the wheat."""
    b, s = g.b, g.s
    floor = b.y * .27

    def hang(x, v):
        # It hangs between the arms and spreads a little past them at the foot: the sleeves show either side.
        wide = b.width * (1.02 + 1.05 * (1 - v) ** .9)
        low = floor + b.y * (.20 * abs(x) ** 2.2)
        # Between the clasps the top edge sags.
        high = b.y + b.h * (.905 - .120 * (1 - abs(x) ** 2.4))
        y = low + (high - low) * v
        t = (y - b.y) / b.h
        z = max(b.point(pi, max(-.24, min(t, .87)), .050)[2], (.150 + .060 * float(np.clip((.65 - t) * 2.1, 0, 1)) + .21 * max(0, 1 - y / b.y) ** 1.6) * s)
        z += s * (.030 * sin(7 * pi * x + 2 * v) + .012 * cos(13 * pi * x - 4 * v)) * (1 - v) ** .4 - s * .100 * x * x * (1 - v) ** .5
        # Under the clasps the gauze gathers in hanging folds.
        z += s * .012 * sin(26 * (v + .10 * (1 - x * x))) * blend(v, .62, .95)
        # It rides over the heads of the hanging sleeves behind each shoulder.
        z += s * .040 * exp(-((abs(x) - .78) / .24) ** 2) * blend(v, .52, .80)
        q = np.array([wide * x, y, z])
        ix, iy = 105 + q[0] / (.004 * s), q[1] / (.009 * s)
        k, l = int(ix), int(iy)
        if 0 <= k < 209 and 0 <= l < 209:
            a, c = g.drape[k, l:l + 2]
            e, d = g.drape[k + 1, l:l + 2]
            depth = (a + (ix - k) * (e - a)) * (1 - iy + l) + (c + (ix - k) * (d - c)) * (iy - l)
            gap = depth - q[2]
            q[2] += .5 * (gap + sqrt(gap * gap + (.012 * s) ** 2))
        return q
    cloth = table(g, 48, 34, lambda u, v: hang(2 * u - 1, v))
    # It lies over the hanging sleeves as well as the back.
    cloth = Drape.settle(cloth, env, .026 * s, rounds=4, keep=(slice(-1, None),))
    face = sampler(cloth)
    g.mantle = face
    rows, cols = cloth.shape[0] - 1, cloth.shape[1] - 1
    out = Drape.normals(cloth)
    if out[:, :, 2].sum() < 0:
        out = -out
    start = len(g.p)
    sheet(g, cloth, GAUZE)
    outward(g, start, lambda q: q - np.array([0., 0., 1.]))
    start = len(g.p)
    sheet(g, cloth - out * .0012 * s, GAUZE)
    outward(g, start, lambda q: q + np.array([0., 0., 1.]))
    behind = lambda q: q - np.array([0., 0., 1.])
    if g.level < 3:
        # The river: it rises between the shoulders, winds down the back and parts again and again,
        # every arm of it reaching the wheat at the foot.
        def river(points, radius):
            couch(g, face, points, radius, GILT, core=behind)

        def stream(u0, v0, u1, v1, bends, radius, phase=0.):
            n = 15 if g.level < 2 else 8
            return [(u0 + (u1 - u0) * w + bends * sin(pi * w) * sin(2.6 * pi * w + phase), v0 + (v1 - v0) * w) for w in np.linspace(0, 1, n)], radius
        river(*stream(.50, .90, .47, .60, .030, .0046))
        arms = ((.47, .60, .30, .34, .030, .0040, 0.), (.47, .60, .62, .36, .026, .0040, 1.3),
                (.30, .34, .16, .10, .020, .0032, .6), (.30, .34, .36, .09, .018, .0032, 2.), (.62, .36, .55, .09, .018, .0032, 1.), (.62, .36, .80, .11, .022, .0032, 2.7))
        for u0, v0, u1, v1, bends, radius, phase in arms:
            river(*stream(u0, v0, u1, v1, bends, radius, phase))
        if g.level < 2:
            for u0, v0, u1, v1 in ((.40, .47, .50, .24), (.55, .46, .68, .25), (.23, .22, .08, .12), (.71, .23, .91, .14), (.44, .42, .26, .20)):
                river(*stream(u0, v0, u1, v1, .012, .0024, u0 * 9))
        # Wheat stands along the foot of it: a stalk bending outwards, and the ear in pairs of grains with a beard.
        ears = [(.08, .19), (.15, .11), (.22, .20), (.29, .10), (.36, .19), (.43, .11), (.50, .21), (.57, .11), (.64, .19), (.71, .10), (.78, .20), (.85, .11), (.92, .19)][::1 if g.level < 2 else 2]
        for u0, v0 in ears:
            lean = (u0 - .5) * .16
            river([(u0 - lean * w, v0 - .10 + .22 * w) for w in np.linspace(0, 1, 7)], .0028)
            if g.level < 2:
                for k in range(8):
                    for way in (-1, 1):
                        q = face(u0 - lean * (.50 + .065 * k) + way * .0125, v0 + .010 + .0135 * k)
                        g.bead(q + np.array([0, 0, .0034 * s]), (.0066, .0120, .0040), gold)
                # The beard.
                for way in (-1, 0, 1):
                    river([(u0 - lean * 1.02 + way * .004, v0 + .118), (u0 - lean * 1.12 + way * .022, v0 + .160)], .0016)
        # The foot is bound in gilt and hung with pearls.
        river([(u, .018) for u in np.linspace(.03, .97, 61)], .0024)
        count = 37 if g.level < 2 else 19
        for k in range(count):
            q = face(.03 + .94 * (k + .5) / count, .004)
            g.bead(q + np.array([0, -.004 * s, .002 * s]), .0042, petal)
    if g.level < 3:
        for side in (-1, 1):
            # The clasps.
            at = face(.5 + side * .47, 1.) + np.array([0, .004 * s, .004 * s])
            g.bead(at, (.018, .018, .009), gold)
            g.bead(at + np.array([0, 0, .006 * s]), .006, petal)


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        bodice(g, neck)
        sash(g)
        collar(g)
    with group(g, 1):
        skirts(g)
    g.support()
    env = Envelope(g.b)
    env.lay(g, 0)
    with group(g, 2):
        veil(g, env)
    with group(g, 0):
        # The cup is pinned on the sash, a little right of the middle.
        if g.level < 3:
            from Insignia import brooch
            pin = len(g.p)
            brooch(g, -.10, .225, .062, gold, 1.5)
            g.pin = (pin, len(g.p))


def trousers(g, leg):
    """Close blue trousers, gathered a little at the ankle."""
    def ease(angle, y, side):
        t = leg.t(y)
        return .0065 + .0030 * sin(37 * t + 2 * angle + side) * exp(-(t / .28) ** 2) + .0015 * sin(3 * angle + 9 * t)
    leg.cloth(blue, ease, 32, 44, 12)


def shoes(g, foot):
    """Gilt slippers with a long toe, cut low over the instep and worked with a leaf."""
    s, leg = g.s, foot.leg
    CLOTH, SOLE, VINE, HOSE = suede, belt, petal, blue
    long = foot.long + .034 * s
    back = foot.back + .008 * s
    thick = .008 * s
    ax, az = foot.x, foot.z
    top = foot.ankle + .034 * s
    for side in foot.sides():
        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.74 + .26 * blend(f, .10, .56) - .52 * blend(f, .66, 1.) ** 1.3) + .005 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .85
            return np.array([side * (.5 * (inner + outer) + half * spread), .010 * s * blend(f, .82, 1.) ** 2, back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0020 * s)
            q[1] += thick
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + (.018 + .010 * blend(f, .6, .2)) * s
            return q

        def girth(u):
            q, f = plan(u)
            pull = .30 + .22 * blend(f, .40, .95)
            q[0] += (side * ax - q[0]) * pull
            q[2] += (az - .026 * s - q[2]) * pull * .80
            reach = max(0., min(1., (back - q[2]) / foot.long))
            q[1] = max(thick + .030 * s, foot.section(reach)[2] * (.70 + .30 * blend(f, .25, .85)) + .008 * s)
            return q

        def collar_(u, side=side):
            # Round the ankle the same way as round the sole: heel behind, outside out.
            turn = 2 * pi * u
            return leg.at(side, pi - turn, top + .008 * s * cos(turn), .0085)
        whole = Drape.through([welt, wall, girth, collar_])
        # The slipper is cut away over the instep; the stocking shows there.
        def low(u, v):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            limit = .30 + .34 * blend(f, .55, .98) + .30 * blend(f, .0, .35) * (1 - blend(f, .35, .55))
            return whole(u, v * limit)
        g.patch(44, 12, low, CLOTH, side > 0)
        g.patch(44, 14, lambda u, v: whole(u, v) - unit(whole(u, v) - np.array([side * ax, whole(u, v)[1], az - .03 * s])) * .0030 * s, HOSE, side > 0)

        def sole(u, v):
            q, f = plan(u, .0020 * s)
            q[1] = (q[1] + thick) * v - .001 * (1 - v)
            return q
        g.patch(44, 2, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            middle = np.array([side * ax, q[1], back - .5 * long])
            return q + (middle - q) * v * .96
        g.patch(44, 3, tread, SOLE, side < 0)
        g.patch(32, 3, lambda u, v, side=side: leg.at(side, 2 * pi * u, top + (.008 * cos(2 * pi * u + pi) + .028 * v) * s, .0075), HOSE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0022, VINE)
            # A leaf worked on the toe: a rib and veins to either side.
            g.tube([low(.5, .25 + .70 * t) + [0, .0014 * s, 0] for t in np.linspace(0, 1, 12)], .0019, VINE, 4)
            for k in range(4):
                for way in (-1, 1):
                    g.tube([low(.5 + way * .10 * w, .34 + .14 * k + .10 * w) + [0, .0014 * s, 0] for w in np.linspace(0, 1, 5)], .0015, VINE, 3)


def head(g, at):
    """A slight gold tiara: a band across the brow with five points and a pearl on each."""
    def ring(a, d, add=.005):
        return at(a, d, add)
    n = (48, 32, 20, 12, 8)[g.level]
    # The band and its points are flat gold with two faces. Wire as fine as the
    # sheet draws it is dropped at a distance, and the tiara with it.
    for inside in (0, 1):
        g.grid(n, 1, lambda u, v: ring((u - .5) * 3.3, .001 + .0095 * v, .0050 - .0012 * inside), gold, bool(inside))
    for k in range(-2, 3):
        a = k * .19
        high = .040 - .008 * abs(k)
        for inside in (0, 1):
            g.grid(2, 3, lambda u, v: ring(a + (u - .5) * .095 * (1 - v) ** 1.2, .0095 + high * v, .0052 + .0040 * sin(pi * v) - .0012 * inside), gold, bool(inside))
        if g.level < 3:
            g.bead(ring(a, .012 + high, .010), .0036, petal)
    if g.level < 2:
        # A beaded edge along the top of the band.
        g.points(49, lambda t: ring((t - .5) * 3.3, .0105, .0052), .0016, gold)
    if g.level < 3:
        for side in (-1, 1):
            g.bead(ring(side * 1.62, .002, .005), .0042, petal)
