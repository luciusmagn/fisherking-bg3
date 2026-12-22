"""The Ranks, cut from its concept sheet in art/Armour/Voice of the Ruler.

A sleeveless tunic of cream cloth quilted in upright channels, cut in a V at
the neck over a madder neckerchief that is knotted behind. One broad band of
the same cloth is dyed madder across the chest and the back, and three pale
chevrons stand on it in front. A wide belt of brown leather in four pieces is
laced at the sides; below it the skirts hang in four panels, parted before,
behind and at each hip. Three leaves of red leather, whipped with pale thong,
lie round the left shoulder and arm, and a cord is knotted round the arm below
them. Both forearms are bound in linen with a madder tie at the wrist. Left
and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp

import numpy as np

from model import unit, brown, linen, wine, rose, ink, willow, red, ivory, gold, belt, cord
from Tailor import blend
import Drape
from Drape import group, slab, outward, on_arm, ragged, couch, blanket

TUNIC, BAND, SCARF = linen, red, wine
HIDE, GIRDLE, THONG = rose, brown, cord
BINDING, TIE, WOUND = ivory, ink, willow


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


def axis(g):
    """Somewhere inside the wearer at the height of a point, for telling which side of a cloth faces out."""
    middle = .5 * (g.b.point(0, .5, 0)[2] + g.b.point(pi, .5, 0)[2])
    return lambda q: np.array([0., q[1], middle])


def lifted(face, core=None, eps=.012):
    """A surface a little way off another: at(u, v, lift) with lift in metres, on the side away from core(point)."""
    def at(u, v, lift=0.):
        u, v = min(max(u, 0.), 1.), min(max(v, 0.), 1.)
        q = face(u, v)
        across = face(min(u + eps, 1.), v) - face(max(u - eps, 0.), v)
        up = face(u, min(v + eps, 1.)) - face(u, max(v - eps, 0.))
        out = unit(np.cross(across, up))
        if core is not None and out @ (q - core(q)) < 0:
            out = -out
        return q + out * lift
    return at


def arm_point(g, side, t, a, loose, bury=True):
    """A point of a sleeve. a is the angle round the arm, 0 the top and a quarter turn the front; loose is how far it stands off."""
    cut = Drape.arm(g, side)
    xy = cut.radius(t, a) + g.s * loose * np.array([cos(a), sin(a)])
    if bury:
        f = blend(t, -.19, .065)
        xy = xy * (.43 + .57 * f)
        xy[0] -= .031 * g.s * (1 - f)
    return cut.center(t) + cut.radial @ xy


def arms(g):
    """The tunic ends at the point of each shoulder. Both forearms are bound in linen, tied at the wrist."""
    s = g.s
    ring = max(8, round(32 * g.rate))
    for side in (-1, 1):
        def end(a):
            # The skin under the tunic is not drawn as far as a tenth of the way down the arm on some bodies.
            return .108 + .030 * (.5 + .5 * cos(a)) ** .8

        def cap(u, v, inner=0., side=side):
            a = 2 * pi * u
            t = -.19 + (end(a) + .19) * v
            # The coarser copies cut the corner of the shoulder, so they are cut a little fuller.
            return arm_point(g, side, t, a, .0094 + .0018 * g.level + .0010 * sin(7 * a + side) - inner)
        g.grid(ring, max(3, round(8 * g.rate)), cap, TUNIC, side < 0)
        g.grid(ring, max(1, round(2 * g.rate)), lambda u, v: cap(u, 1 - .30 * v, .0018 + .004 * v), TUNIC, side < 0)
        if g.level < 3:
            # The armhole is bound.
            g.tube([cap(i / 24, 1., -.0004) for i in range(25)], .0027, TUNIC, 5)
            g.stitch(lambda x, v: cap(x, v, -.0007), .90, 30, THONG, r=.0010)

        # Linen wound from the middle of the forearm to the wrist, each turn over the last.
        first, last, turns = .700, .975, 9

        def bound(u, v, more=0., side=side):
            a = 2 * pi * u
            t = first + (last - first) * v
            lap = (v * turns + u * side) % 1.
            return on_arm(g, side, t, a, .0042 + .0019 * lap + .0006 * sin(9 * a + 5 * v) + more)
        start = len(g.p)
        g.grid(ring, max(6, round(27 * g.rate)), bound, BINDING, side < 0)
        g.grid(ring, 1, lambda u, v: bound(u, 1., -.005 * v), BINDING, side < 0)
        g.grid(ring, 1, lambda u, v: bound(u, 0., -.005 * (1 - v)), BINDING, side < 0)
        if g.level < 3:
            # The madder tie.
            for k, t in enumerate((.905, .922)):
                g.tube([on_arm(g, side, t + .004 * sin(2 * pi * f + k), 2 * pi * f, .0095) for f in np.linspace(0, 1, 21)], .0040, TIE, 5)
            knot = on_arm(g, side, .914, .9 * side * 0 - .9, .0135)
            g.bead(knot, (.0075, .0060, .0060), TIE)
            for k in (-1, 1):
                g.tube([knot, on_arm(g, side, .914 + .030 * k, -.9 - .22, .0125), on_arm(g, side, .914 + .052 * k, -.9 - .36, .0100)], .0032, TIE, 4)


def tunic(g, neck):
    """Quilted cloth to the neck in three lengths: cream, the madder band, cream again, and a V cut at the throat."""
    pt, s = g.b.point, g.s
    core = axis(g)

    def folds(a, t):
        # Padded cloth hardly creases: it buckles a little above the belt and under the arms.
        return .0030 * sin(7 * a + 9 * t) * exp(-((t - .42) / .08) ** 2) + .0016 * sin(13 * a - 5 * t) * (1 - blend(t, .5, .8))

    def stand(a):
        return max(.992 + .014 * (.5 - .5 * cos(a)), neck.floor(a) + .004)
    def edge(a):
        # Deeper than bare skin would allow: the kerchief lies in the opening.
        a = (a + pi) % (2 * pi) - pi
        cut = stand(a) - (stand(0.) - .800) * max(0., 1 - abs(a) / .50) * (1., 1., 1., .6, 0.)[g.level]
        # From far off the kerchief is too coarse to trust: there the tunic covers the skin itself.
        return max(cut, neck.floor(a) + .001) if g.level > 2 else cut
    faces = {}
    for name, low, high, cloth in (('skirt', .035, .46, TUNIC), ('band', .46, .73, BAND)):
        faces[name] = g.wrap(low, high, cloth, .0100, wave=lambda a, v, low=low, high=high: folds(a, low + (high - low) * v), n=84, m=max(6, round(38 * (high - low))))
    start, first = len(g.p), len(g.f)
    faces['yoke'] = g.wrap(.73, .90, TUNIC, .0100, hi=lambda a: edge(a) - .90, wave=lambda a, v: folds(a, .73 + (edge(a) - .73) * v), n=84, m=12)
    neck.finish(start, first, TUNIC)
    # The V is bound with a strip of the same cloth.
    for side in (-1, 1):
        def hem(u, v, side=side):
            a0 = side * (.025 + .435 * u)
            a = a0 + side * (.010 + .046 * v)
            return pt(a, edge(a0) - .003 * v, .0128 + .0024 * sin(pi * v))
        strip = slab(g, 16, 2, hem if side > 0 else (lambda u, v: hem(1 - u, v)), TUNIC, .0022, edges=(2, 3))
        if g.level < 2:
            g.stitch(lambda x, v: lifted(strip, core)(x, v, .0006 * s), .5, 16, THONG, r=.0010)

    # Three pale chevrons on the band: broad in the middle and drawn out to a point at either end.
    band = faces['band']
    wide, deep, thin, step = .37, .078, .037, .062
    for k in range(3):
        top = .722 - step * k

        def place(x, y, top=top):
            a = (2 * x - 1) * wide
            share = 1 - abs(2 * x - 1)
            t = top - thin * share - y * ((deep - thin) * share + .0045)
            return (a + pi) / (2 * pi), (t - .46) / .27
        on = lifted(band, core)
        first = len(g.p)
        n = max(4, 2 * round(8 * g.rate))
        g.grid(n, 2 if g.level < 2 else 1, lambda x, y: on(*place(x, y), .0008 * s), TUNIC)
        outward(g, first, core)
    return faces, edge


def scarf(g, edge):
    """A madder neckerchief: rolled round the neck, a fold of it filling the V, knotted behind with two short ends."""
    pt, s = g.b.point, g.s

    neck = Drape.Neck(g)

    def upper(a):
        # The kerchief stands highest behind and dips to the collar bones in front.
        back = .5 - .5 * cos(a)
        return max(1.040 + .022 * back - .100 * exp(-(a / .55) ** 2), neck.floor(a) + .006)

    def drape(u, v):
        a = 2 * pi * u - pi
        low = edge(a) - .024
        high = upper(a)
        if v <= .78:
            # A thick soft roll in two or three folds, its foot under the edge of the tunic.
            w = v / .78
            t = low + (high - low) * w
            swell = sin(pi * w ** .8) ** .7
            folds = .0050 * sin(2 * pi * 1.6 * w + 1.5 * a) + .0024 * sin(9 * a + 5 * w) + .0016 * sin(19 * a - 3 * w)
            off = .0045 + (.0290 + folds) * swell
        else:
            w = (v - .78) / .22
            t = high - .030 * w
            off = .0045 - .0080 * w
        return pt(a, t, off)
    g.grid(max(12, round(64 * g.rate)), max(7, round(18 * g.rate)), drape, SCARF)
    # The knot and its two ends.
    knot = pt(pi, .975, .0340)
    g.bead(knot, (.0200, .0170, .0150), SCARF)
    for side in (-1, 1):
        def tail(u, v, side=side):
            x = 2 * u - 1
            long = .200 + .025 * side
            wide = .085 * sin(pi * min(1., (1 - v) * 1.5 + .12) / 2) ** .8 * (1 - .92 * (1 - v) ** 3)
            a = pi + side * (.045 + .150 * (1 - v)) + x * wide
            return pt(a, .975 - long * (1 - v), .0150 + .0150 * v ** 2 + .0022 * sin(pi * u) + .0012 * sin(11 * v + side))
        slab(g, 4, 10, tail, SCARF, .0022)


def girdle(g):
    """A wide belt of brown leather in four pieces, laced where they meet before and behind each hip."""
    pt, s = g.b.point, g.s
    core = axis(g)
    low, high, off = .100, .360, .0205
    seams = (.92, 2.24, -2.24, -.92)
    gap = .050
    faces = []
    for k in range(4):
        first, last = seams[k - 1] + gap, seams[k] - gap
        if k == 0:
            first -= 2 * pi
        if k == 2:
            last += 2 * pi

        def at(u, v, first=first, last=last):
            a = first + (last - first) * u
            rise = .010 * cos(a) + .006 * sin(2 * a)
            return pt(a, low + rise * (v - .15) + (high - low) * v, off - .0050 * (1 - v) ** 2 + .0016 * sin(pi * v) + .0010 * sin(3 * a))
        face = slab(g, 22 if k % 2 == 0 else 16, 9, at, GIRDLE, .0040)
        faces.append(face)
        if g.level < 2:
            for v in (.07, .93):
                g.stitch(lambda x, w, face=face: lifted(face, core)(x, w, .0006 * s), v, 34, THONG, r=.0011)
    # The lacing.
    if g.level < 3:
        for c in seams:
            def eye(side, j, c=c):
                a = c + side * (gap + .030)
                return pt(a, low + (high - low) * (.12 + .19 * j), off - .0050 * (1 - (.12 + .19 * j)) ** 2 + .0042)
            holes = [eye(side, j) for j in range(5) for side in (-1, 1)]
            if g.level < 2:
                for q in holes:
                    g.bead(q, (.0034, .0034, .0020), THONG)
            for way in (-1, 1):
                g.tube([eye(way * (1 if j % 2 else -1), j) for j in range(5)], .0024, THONG, 4)
    return faces, seams, (low, high, off)


def shoulder(g):
    """Three leaves of red leather round the left shoulder and arm, each over the next, and a knotted cord below them."""
    s = g.s
    cut = Drape.arm(g, 1)
    middle = lambda q: cut.center(.10)

    def cap(t, a, off):
        xy = cut.radius(t, a) + s * off * np.array([cos(a), sin(a)])
        f = blend(t, -.17, .05)
        xy = xy * (.72 + .28 * f)
        xy[0] -= .010 * s * (1 - f)
        return cut.center(t) + cut.radial @ xy
    # Lowest first.
    for first, last, half, off, count in ((.150, .305, 2.55, .0115, 30), (.050, .215, 2.45, .0165, 30), (-.115, .118, 1.95, .0215, 26)):
        def leaf(u, v, first=first, last=last, half=half, off=off):
            x = 2 * u - 1
            round_ = 1. if first > 0 else .62 + .38 * sin(pi * min(1., v * 1.5) / 2) ** .8
            a = x * half * round_
            # The lower edge stands off the arm, and its corners are rounded.
            t = first + (last - first) * v * (1 - .16 * abs(x) ** 3)
            return cap(t, a, off + .0050 * v ** 2 + (.0100 * (1 - v) ** 2 if first < 0 else 0.) + .0012 * sin(5 * a + 3 * v))
        face = slab(g, 28, 9, leaf, HIDE, .0034)
        blanket(g, face, 'v1', count, .13, THONG, radius=.0016, core=middle)
        if first < 0:
            blanket(g, face, 'u0', 9, .05, THONG, radius=.0016, core=middle, lo=.25)
            blanket(g, face, 'u1', 9, .05, THONG, radius=.0016, core=middle, lo=.25)
    # The cord: twice round the arm, knotted at the outside.
    if g.level < 3:
        for k, t in enumerate((.338, .356)):
            g.tube([on_arm(g, 1, t + .008 * sin(2 * pi * f + 1.4 * k) + .004 * (k - .5) * cos(2 * pi * f), 2 * pi * f, .0040) for f in np.linspace(0, 1, 25)], .0033, THONG, 5)
        knot = on_arm(g, 1, .347, .55, .0085)
        g.bead(knot, (.0068, .0055, .0055), THONG)
        for k in (-1, 1):
            g.tube([knot, on_arm(g, 1, .347 + .022 * k, .55 + .10, .0090), on_arm(g, 1, .347 + .040 * k, .55 + .26 * k, .0060)], .0028, THONG, 4)


def fall(g, a, y, off=0.):
    """Where cloth hanging from the belt passes at angle a and height y."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
    spread = .010 * max(0., 1 - y / b.y)
    p += g.s * np.array([spread * sin(a), 0, -spread * .75 * cos(a)])
    p[1] = y
    return p


def skirts(g, seams, belt_):
    """Four quilted panels from under the belt, parted before and behind and at each hip, and the ends of the lacing."""
    b, s = g.b, g.s
    core = axis(g)
    low, high, off = belt_

    def top(a):
        return b.y + b.h * .125

    def hem(a):
        return .778 - .026 * exp(-(near(a, 0) / .55) ** 2) - .012 * exp(-(near(a, pi) / .6) ** 2) + .004 * sin(5 * a)
    faces = {}
    for name, first, last in (('front', .030, 1.500), ('back', 1.640, pi - .030)):
        for side in (-1, 1):
            def at(u, v, side=side, first=first, last=last):
                # Each parting opens towards the hem.
                part = (1 - v) ** 1.3
                a0 = first + (.050 if first < 1 else .060) * part
                a1 = last - (.060 if first < 1 else .050) * part
                a = side * (a0 + (a1 - a0) * u)
                bottom = b.y * hem(a)
                y = bottom + (top(a) - bottom) * v
                wave = .0050 * sin(5 * a + 2 * side) * (1 - v) + .0016 * sin(21 * a)
                return fall(g, a, y, (.0030 + wave) * (1 - v) + .0010)
            faces[name, side] = face = slab(g, 26, 12, at if side > 0 else (lambda u, v, at=at: at(1 - u, v)), TUNIC, .0036, edges=(0, 1, 2))
            if g.level < 2:
                # The hem is turned up and sewn.
                g.stitch(lambda x, v, face=face: lifted(face, core)(x, v, .0006 * s), .075, 30, THONG, r=.0010)
    # The wound: a small twig in red on the right front, near the hem.
    if g.level < 3:
        face = faces['front', -1]
        root = np.array([.52, .10])
        for path, thick in (([root + (0, .0), root + (-.01, .11), root + (.0, .17)], .0030), ([root + (-.01, .11), root + (-.07, .21), root + (-.085, .27)], .0026),
                            ([root + (.0, .17), root + (.055, .255), root + (.06, .30)], .0024), ([root + (-.005, .06), root + (.04, .10)], .0020)):
            couch(g, face, [tuple(q) for q in path], thick, WOUND, core=core, sides=5)
        # The ends of the laces hang over the skirts.
        for c in seams:
            for k in (-1, 1):
                long = .135 + .030 * k + .015 * sin(c)
                a = c + k * .035
                start = g.b.point(a, low, off - .0050 + .0040)
                path = [start]
                for w in np.linspace(.15, 1, 7):
                    y = start[1] - long * s * w
                    path.append(fall(g, a + k * .020 * w, y, .0105 + .0030 * sin(5 * w + c)))
                g.tube(path, .0026, THONG, 4)

    def skirt(u, v):
        a = (u - .5) * 2 * pi
        bottom = b.y * (hem(a) - .01)
        return fall(g, a, bottom + (b.y + .205 * b.h - bottom) * v, .012)
    g.skirt = skirt


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        arms(g)
        g.after_sleeves = len(g.p)
        faces, edge = tunic(g, neck)
        scarf(g, edge)
        pieces, seams, belt_ = girdle(g)
        shoulder(g)
        # The cup is worked in ochre thread on the left of the chest, above the band.
        g.badge(.50, .802, .0105)
    with group(g, 1):
        skirts(g, seams, belt_)
    g.drivers = [(g.skirt, 1, True)]


def trousers(g, leg):
    """Brown wool, full in the leg and bloused over the leg wraps below the knee. A small twig in red on the right thigh."""
    s, k, h = g.s, leg.knee, leg.hip
    WOOL, SEAM = brown, belt
    tuck = k * .905

    def ease(angle, y, side):
        t = leg.t(y)
        if y < tuck - k * .03:
            return .0045
        swell = .016 + .015 * exp(-((t - 1.04) / .14) ** 2) + .005 * exp(-((t - 1.45) / .30) ** 2) - .008 * blend(t, 1.62, 1.95)
        rings = sin(39 * t + 1.6 * cos(2 * angle + side) + 2.1 * side) + .5 * sin(63 * t + 3 * angle + side)
        swell += .0036 * rings * (.35 + 1.2 * exp(-((t - 1.03) / .18) ** 2) + .4 * exp(-((t - 1.62) / .14) ** 2))
        swell += .0026 * sin(4 * angle + 6 * t + side) * blend(t, 1.0, 1.3)
        return .0045 + (swell - .0045) * blend(y, tuck - k * .03, tuck + k * .05)
    leg.cloth(WOOL, ease, 40, 62)
    for side in (-1, 1):
        if g.level < 3:
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0008) for y in np.linspace(tuck, leg.waist, 46)], .0022, SEAM, 4)
    if g.level < 3:
        def twig(w, across=0.):
            y = k + (h - k) * (.36 + .17 * w)
            angle = .30 + across
            return leg.at(-1, angle, y, ease(angle, y, -1), .0032)
        g.tube([twig(w) for w in np.linspace(0, .62, 7)], .0030, red, 5)
        g.tube([twig(.62 + .38 * w, -.30 * w) for w in np.linspace(0, 1, 5)], .0026, red, 5)
        g.tube([twig(.62 + .38 * w, .26 * w) for w in np.linspace(0, 1, 5)], .0026, red, 5)
        g.tube([twig(.28 + .22 * w, .20 * w) for w in np.linspace(0, 1, 4)], .0020, red, 4)


def shoes(g, foot):
    """Madder cloth wound up the shin from ankle to knee, each strip crossing the last, over plain brown ankle boots."""
    s, leg = g.s, foot.leg
    k = leg.knee
    WRAP, HIDE, SOLE, SEAM = red, brown, belt, cord
    top = k * .925
    ankle = foot.ankle + .040 * s
    long = foot.long + .024 * s
    back = foot.back + .012 * s
    thick = .015 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        middle = lambda q, side=side: leg.middle(side, q[1])

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            y = ankle + (top - ankle) * v
            return leg.at(side, angle, y, .0080 + .0012 * sin(7 * angle + 9 * v), lift)
        g.patch(40, 14, shaft, WRAP, side < 0)
        g.patch(40, 2, lambda u, v: shaft(u, 1., -.010 * v) - np.array([0, .010 * s * v, 0]), WRAP, side < 0)
        # Seven strips, wound alternately up to the left and up to the right.
        for j in range(7):
            low = .020 + .140 * j
            tilt = .070 * (-1) ** j

            def strip(u, v, low=low, tilt=tilt, j=j, side=side):
                angle = 2 * pi * u
                y = ankle + (top - ankle) * min(1.005, low + .168 * v + tilt * cos(angle + .4 * j))
                return leg.at(side, angle, y, .0080 + .0012, .0020 + .0011 * j % .003 + .0013 * sin(pi * v))
            slab(g, 40, 2, strip, WRAP, .0020, flip=side < 0, edges=(2, 3))

        # The boot: soft brown leather to just over the ankle, the top folded down.
        def loose(angle, v):
            return .0105 + .0030 * sin(17 * v + 2 * cos(3 * angle)) * min(1., v * 5)

        def quarter(u, v, lift=0., side=side):
            angle = 2 * pi * u
            y = foot.ankle + (.050 + .034 * v) * s
            return leg.at(side, angle, y, loose(angle, v) + .0035, lift + .0030 * v)
        g.patch(40, 5, quarter, HIDE, side < 0)

        def fold(u, v, side=side):
            angle = 2 * pi * u
            y = foot.ankle + (.084 - .026 * v * (1 + .2 * sin(angle + side))) * s
            return leg.at(side, angle, y, loose(angle, 1.) + .0035, .0030 + .0050 * v ** .7)
        slab(g, 40, 3, fold, HIDE, .0030, flip=side > 0, edges=(3,))

        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.70 + .25 * blend(f, .10, .62) - .13 * blend(f, .78, 1.)) + .0055 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .64
            return np.array([side * (.5 * (inner + outer) + half * spread), 0., back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0035 * s)
            q[1] += thick
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + (.028 + .009 * blend(f, .6, .2)) * s
            return q

        def girth(u):
            q, f = plan(u)
            pull = .30 + .22 * blend(f, .40, .95)
            q[0] += (side * ax - q[0]) * pull
            q[2] += (az - .026 * s - q[2]) * pull * .80
            reach = max(0., min(1., (back - q[2]) / foot.long))
            q[1] = max(thick + .044 * s, foot.section(reach)[2] * (.70 + .30 * blend(f, .25, .85)) + .014 * s)
            return q

        def collar(u, side=side):
            # Round the ankle the same way as round the sole: heel behind, outside out.
            return quarter(.5 - u, 0.)
        upper = Drape.through([welt, wall, girth, collar])
        g.patch(44, 16, upper, HIDE, side > 0)

        def sole(u, v):
            q, f = plan(u, .0035 * s)
            q[1] = (q[1] + thick) * v - .001 * (1 - v) + (0 if v else .007 * s * blend(f, .30, .36) * (1 - blend(f, .80, 1.)))
            return q
        g.patch(44, 3, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            centre = np.array([side * ax, q[1], back - .5 * long])
            return q + (centre - q) * v * .96
        g.patch(44, 4, tread, SOLE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0030, SOLE)
            g.stitch(lambda u, v: welt(u) + [0, .004 * s, 0], 0, 54, SEAM, r=.0011)
            # A strap sewn across the instep.
            g.points(15, lambda w: upper(.5 + .20 * (2 * w - 1), .52 + .10 * (1 - (2 * w - 1) ** 2)) + [0, .0016 * s, 0], .0022, SOLE)


def head(g, at):
    """A plain headband of madder cloth knotted behind, three small brass chevrons sewn to the brow."""
    def band(u, v, add=.0042):
        return at(2 * pi * u - pi, (v - .5) * .022, add + .0012 * sin(pi * v) + .0005 * sin(40 * u))
    slab(g, 56, 3, band, red, .0022, edges=(2, 3))
    # The knot behind, and two short ends.
    knot = at(pi, 0., .0100)
    g.bead(knot, (.0105, .0085, .0080), red)
    for side in (-1, 1):
        def tail(u, v, side=side):
            return at(pi + side * (.05 + .10 * (1 - v)) + (u - .5) * .08 * (.4 + .6 * v), -.045 * (1 - v), .0070 + .0030 * v)
        slab(g, 2, 5, tail, red, .0018)
    for k in range(3):
        def chevron(x, y, k=k):
            share = 1 - abs(2 * x - 1)
            a = (2 * x - 1) * .135
            return at(a, .0105 - .0072 * k - .0040 * share - y * (.0050 * share + .0006), .0070)
        g.patch(6, 1, chevron, gold, True)
