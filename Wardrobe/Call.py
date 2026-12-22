"""The First Call, cut from its concept sheet in art/Armour/Voice of the Ruler.

A sleeveless tunic of frayed cream homespun with a standing collar open in a
V, a madder stripe down each side of the chest and of the back, and a ragged
skirt in two layers, parted before and behind. A harness of three broad straps
fans across the chest from under the right arm to the left shoulder, set with
three brass chevrons, and returns as one strap across the back, laced near the
right side. The left shoulder carries brass scales over a quilted leather
sleeve laced along the forearm; the right arm is bare but for windings of red
cord. A long madder sash is wound many times round the waist, its fringed ends
hanging at the left hip before and behind, under a slanting belt from which a
brass horn hangs by its narrow end. Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np

from model import unit, orange, brown, linen, wine, rose, ink, quilt, suede, red, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import group, slab, table, sheet, sampler, outward, on_arm, ragged, couch

TUNIC, STRIPE, WOUND = linen, red, petal
SASH, BORDER, FRINGE = wine, orange, rose
LEATHER, STRAP, QUILT = brown, belt, quilt
BRASS, LACE, WRAP = suede, cord, ink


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


def laid(g, face, place, n, m, mat, lift, core):
    """Sew a flat piece on a surface: place(x, y) gives where on the face each corner of the piece goes."""
    on = lifted(face, core)
    start = len(g.p)
    a, b = max(2, round(n * g.rate)), max(1, round(m * g.rate))
    g.grid(a, b, lambda x, y: on(*place(x, y), lift * g.s), mat)
    outward(g, start, core)
    return lambda x, y, more=0.: on(*place(x, y), (lift + more) * g.s)


def arm_point(g, side, t, a, loose, bury=True):
    """A point of a sleeve. a is the angle round the arm, 0 the top and a quarter turn the front; loose is how far it stands off."""
    cut = Drape.arm(g, side)
    xy = cut.radius(t, a) + g.s * loose * np.array([cos(a), sin(a)])
    if bury:
        # The small end of a sleeve is buried in the yoke.
        f = blend(t, -.19, .065)
        xy = xy * (.43 + .57 * f)
        xy[0] -= .031 * g.s * (1 - f)
    return cut.center(t) + cut.radial @ xy


def arms(g):
    """The right armhole is torn off short and frays; the left arm is in quilted leather to the wrist."""
    s = g.s
    ring, rows = max(8, round(32 * g.rate)), max(3, round(8 * g.rate))

    # Right: a ragged stub that covers the point of the shoulder and no more.
    def end(a):
        return .122 + .062 * (.5 + .5 * cos(a)) ** .8 + .010 * ragged(a, 2.3, fine=.9)

    def stub(u, v, inner=0.):
        a = 2 * pi * u
        t = -.19 + (end(a) + .19) * v
        loose = .0080 + .0016 * sin(5 * a + 3 * v) + .0010 * sin(11 * a - 2 * v) - inner
        return arm_point(g, -1, t, a, loose)
    g.grid(ring, rows, stub, TUNIC, True)
    # Its under side shows inside the armhole.
    g.grid(ring, max(1, rows // 3), lambda u, v: stub(u, 1 - .30 * v, .0018 + .004 * v), TUNIC, True)

    # Left: padded leather, creased at the elbow, narrow at the wrist.
    begin, last = -.19, .958

    def sleeve(u, v, more=0.):
        a = 2 * pi * u
        t = begin + (last - begin) * v
        elbow = exp(-((t - .532) / .126) ** 2)
        loose = .0100 + .0030 * sin(pi * v) ** .9 + .0015 * sin(6 * a + v * 3) * (.6 + .4 * elbow)
        loose += .0026 * elbow * cos(74 * t + 2.9 * cos(2 * a + t * 3)) - .0035 * blend(v, .86, 1.) + more
        return arm_point(g, 1, t, a, loose)
    g.grid(ring, max(8, round(44 * g.rate)), sleeve, QUILT)
    g.grid(ring, 2 if g.level < 2 else 1, lambda u, v: sleeve(u, 1 - .06 * v, -.006 * v), QUILT)
    if g.level < 3:
        # A rolled edge at the wrist.
        g.tube([sleeve(i / 24, 1., .0012) for i in range(25)], .0034, STRAP, 5)
    if g.level < 2:
        # Laced along the outside of the forearm through brass rings.
        def lace(v, x):
            return sleeve(.80 + .055 * x, v, .0030)
        holes = [(.735 + .034 * k, x) for k in range(7) for x in (-1, 1)]
        for v, x in holes:
            g.bead(lace(v, x), (.0040, .0040, .0022), gold)
        for sign in (-1, 1):
            g.tube([lace(.735 + .034 * k, sign * (1 if k % 2 else -1)) + 0 for k in range(7)], .0019, LACE, 4)
        g.tube([lace(.735 + .034 * 6, -1), lace(.975, -.4), lace(.990, .2)], .0017, LACE, 4)
    return sleeve


def tunic(g, neck):
    """Loose homespun, pressed flat under the harness and gathered by the sash."""
    pt, s = g.b.point, g.s

    def folds(a, v):
        flat = 1 - .72 * blend(v, .40, .58) * (.5 + .5 * cos(a)) ** .5
        hang = .0045 * sin(6 * a + .8 + .7 * sin(3 * v)) * (.5 - .5 * cos(a)) * sin(pi * min(1., v * 1.3)) ** .7
        gather = .0048 * sin(15 * a + 1.2 * sin(4 * a)) * exp(-((v - .36) / .11) ** 2)
        return (.0052 * sin(9 * a + v * 1.9) + .0030 * sin(21 * a - 2.3 * v) + .0020 * sin(5 * a + 8 * v)) * flat * (1 - .35 * v) + hang + gather

    def stand(a):
        return max(1.012 + .016 * (.5 - .5 * cos(a)), neck.floor(a) + .004)
    edge = neck.vee(stand, .795, .44, .92)
    start, first = len(g.p), len(g.f)
    cloth = g.wrap(.035, .90, TUNIC, .008, hi=lambda a: edge(a) - .90, wave=folds, m=24, n=84)
    g.tucked = [(start, len(g.p))]
    neck.finish(start, first, TUNIC)
    return cloth, edge


def collar(g, edge):
    """A standing collar open in front, its top rolled out, and a hem turned back down both edges of the V."""
    pt, s = g.b.point, g.s
    per = g.b.h / s

    def stand(u, v):
        a = .44 + (2 * pi - .88) * u
        back = .5 - .5 * cos(a)
        front = min(u, 1 - u) * (2 * pi - .88)
        tall = (.034 + .016 * back) * (1 - .55 * exp(-(front / .16) ** 2))
        t = edge(a) - .012 + (tall + .012) * v
        roll = .0050 * blend(v, .65, 1.) ** 1.5
        return pt(a, t, .0080 + .0030 * v ** 1.3 + roll + .0008 * sin(7 * a + 2 * v))
    face = slab(g, 56, 6, stand, TUNIC, .0028, edges=(0, 1, 3))
    core = lambda q: np.array([0., q[1] - .03, g.b.pattern.neckline[1]])
    if g.level < 2:
        g.stitch(lambda x, v: lifted(face, core)(x, v, .0006 * s), .86, 46, STRIPE, r=.0011)
    for side in (-1, 1):
        def hem(u, v, side=side):
            a0 = side * (.035 + .405 * u)
            a = a0 + side * (.012 + .050 * v)
            return pt(a, edge(a0) - .004 * v, .0105 + .0022 * sin(pi * v))
        strip = slab(g, 16, 2, hem if side > 0 else (lambda u, v: hem(1 - u, v)), TUNIC, .0020, edges=(2, 3))
        if g.level < 2:
            g.stitch(lambda x, v: lifted(strip, core)(x, v, .0006 * s), .5, 14, STRIPE, r=.0011)


def stripes(g, cloth, edge):
    """A woven madder band down each side of the chest, and one down each side of the back."""
    for centre, low in ((.56, .33), (-.56, .33), (pi - .56, .12), (pi + .56, .12)):
        def place(x, y, centre=centre, low=low):
            a = centre + (x - .5) * .20
            a = (a + pi) % (2 * pi) - pi
            top = edge(a)
            t = low + (min(top - .012, .905) - low) * y
            return (a + pi) / (2 * pi), (t - .035) / (top - .035)
        laid(g, cloth, place, 3, 30, STRIPE, .0011, axis(g))


def wound_on(g, face, stem, twigs, core, thick=.0031):
    """The Fisher King's wound worked in red: a crooked stem and the twigs that leave it. Places are (u, v) on the face."""
    if g.level > 2:
        return
    couch(g, face, stem, thick, WOUND, core=core, sides=5)
    if g.level > 1:
        return
    for twig in twigs:
        couch(g, face, twig, thick * .68, WOUND, core=core)


def harness(g):
    """Three straps fanned from under the right arm, the uppermost passing over the left shoulder and back across the back."""
    pt, s = g.b.point, g.s
    core = axis(g)

    def upper(a):
        """The middle line of the strap that goes all the way round, and half its width."""
        if a > -1.55:
            share = min(1.12, (a + 1.55) / 2.75)
            return .585 + .340 * share ** 1.25, .040 + .0060 * share
        return float(np.interp(-a, [1.55, 1.90, 2.60, 3.14, 3.70, 4.10], [.585, .525, .545, .640, .800, .915])), .046

    def strap(first, last, line, off, n, m=4):
        def at(u, v):
            a = first + (last - first) * v
            t, half = line(a)
            return pt(a, t + (2 * u - 1) * (half + .0030 * sin(5 * a + 2)), off + .0012 * sin(pi * u))
        return at, slab(g, m, n, at, LEATHER, .0032)

    def second(a):
        return float(np.interp(a, [-1.55, 0., 1.5], [.565, .655, .740])), float(np.interp(a, [-1.55, 0., 1.5], [.040, .062, .075]))

    def third(a):
        return float(np.interp(a, [-1.55, 0., 1.5], [.545, .545, .490])), float(np.interp(a, [-1.55, 0., 1.5], [.045, .060, .090]))
    # Lowest first: each lies over the one below it.
    faces = {}
    for name, first, last, line, off, n in (('third', 1.50, -1.55, third, .0160, 44), ('second', 1.50, -1.55, second, .0225, 44),
                                            ('upper', 1.22, -4.10, upper, .0290, 76)):
        at, face = strap(first, last, line, off, n)
        faces[name] = face
        if g.level < 2:
            for u in (.09, .91):
                g.stitch(lambda x, v, face=face: lifted(face, core)(v, x, .0005 * s), u, 3 * n // 2, LACE, r=.0011)
    # Brass studs along the round strap, before and behind.
    if g.level < 3:
        on = lifted(faces['upper'], core)
        for v in (.07, .15, .24, .44, .50, .58, .82, .90):
            g.bead(on(.5 if v > .4 else .22, v, .0012 * s), (.0042, .0042, .0026), gold)

    # The chevrons: three brass plates riveted over the straps at the breast.
    for k in range(3):
        apex, rise, thick, half = .632 - .066 * k, .062, .039, .43 - .015 * k
        off = (.0355, .0305, .0268)[k]

        def plate(x, y, more=0., apex=apex, off=off, half=half):
            a = .02 + (2 * x - 1) * half
            return pt(a, apex + rise * abs(2 * x - 1) + thick * y, off + more)
        start = len(g.p)
        g.grid(max(4, 2 * round(5 * g.rate)), 2 if g.level < 2 else 1, plate, gold)
        if g.level < 3:
            rim = [plate(x, 0.) for x in np.linspace(0, 1, 9)] + [plate(x, 1.) for x in np.linspace(1, 0, 9)]
            g.tube(rim + rim[:1], .0017, gold, 4)
            g.tube([plate(x, .5, .0016) for x in np.linspace(.04, .96, 9)], .0011, gold, 3)
            for x in (.06, .94):
                g.bead(plate(x, .5, .0022), (.0036, .0036, .0022), BRASS)

    # A strap comes down from under the scales and is buckled to the two lower ones.
    def tongue(u, v):
        return pt(.93 + (u - .5) * .105, .425 + .465 * v, .0365 + .0010 * sin(pi * u))
    face = slab(g, 3, 30, tongue, STRAP, .0030)
    if g.level < 3:
        for v, big in ((.66, .8), (.27, 1.15)):
            def frame(k, v=v, big=big):
                x, y = [(-.20, -.045), (1.20, -.045), (1.20, .045), (-.20, .045), (-.20, -.045)][k]
                return tongue(x, v + y * big) + unit(tongue(.5, v) - core(tongue(.5, v))) * .0035 * s
            g.tube([frame(k) for k in range(5)], .0032 * big ** .5, gold, 5)
            g.tube([tongue(.5, v - .045 * big) + unit(tongue(.5, v) - core(tongue(.5, v))) * .0045 * s,
                    tongue(.5, v + .03 * big) + unit(tongue(.5, v) - core(tongue(.5, v))) * .0045 * s], .0022, gold, 4)
        for v in (.08, .46, .86):
            g.bead(lifted(face, core)(.5, v, .0010 * s), (.0030, .0030, .0018), BRASS)

    # Behind, the round strap is laced to itself near the right side.
    if g.level < 2:
        back = faces['upper']
        knot = [(.50, .715)]
        eyes = [(.18, .680), (.82, .680), (.18, .750), (.82, .750), (.50, .662), (.50, .768)]
        for u, v in eyes:
            g.bead(lifted(back, core)(u, v, .0010 * s), (.0034, .0034, .0020), gold)
        for i, j in ((0, 3), (1, 2), (4, 5), (0, 1), (2, 3)):
            couch(g, back, [eyes[i], knot[0], eyes[j]] if (i, j) in ((0, 3), (1, 2), (4, 5)) else [eyes[i], eyes[j]], .0018, LACE, core=core)
    return faces, upper


def shoulder(g, sleeve):
    """Brass scales over the left shoulder on a leather cap, the strap that holds them, and the ring behind."""
    s = g.s
    cut = Drape.arm(g, 1)
    middle = lambda q: cut.center(.06)

    def cap(t, a, off):
        xy = cut.radius(t, a) + s * off * np.array([cos(a), sin(a)])
        f = blend(t, -.17, .05)
        xy = xy * (.72 + .28 * f)
        xy[0] -= .010 * s * (1 - f)
        return cut.center(t) + cut.radial @ xy

    def leather(u, v):
        return cap(-.175 + .445 * v, -2.05 + 4.1 * u, .0185 + .0045 * sin(pi * v))
    slab(g, 24, 12, leather, LEATHER, .0030, edges=(0, 1, 3))
    if g.level > 2:
        # From far off the scales are one brass shell.
        g.grid(8, 4, lambda u, v: cap(-.155 + .405 * v, -1.85 + 3.7 * u, .0235 + .0045 * sin(pi * v)), BRASS)
    else:
        size = .0200 * s
        sides = 10 if g.level == 0 else 7 if g.level == 1 else 5
        start = len(g.p)
        for k in range(9):
            t = -.150 + .0455 * k
            count = 10 if k % 2 else 9
            for j in range(count):
                a = -1.80 + 3.60 * (j + .5) / count
                c = cap(t + .018, a, .0245 + .0016 * (5 - k) * .0)
                down = unit(cap(t + .04, a, .0245) - cap(t, a, .0245))
                out = unit(c - cut.center(t + .018))
                out = unit(out - down * (out @ down))
                across = np.cross(down, out)
                # A round scale with a low rib down the middle, its lower edge lifted over the next row.
                # It has an under side of its own a hair below, for whoever looks up at the lifted edge.
                for under in (0, 1):
                    first = len(g.p)
                    sink = out * .0007 * s * under
                    g.p.append(c + out * size * .26 - sink)
                    g.uv.append(((BRASS % 4 + .035 + .93 * .5) / 4, (BRASS // 4 + .965 - .93 * .5) / 4))
                    for i in range(sides):
                        phi = 2 * pi * i / sides
                        lift = .06 + .30 * (.5 + .5 * sin(phi))
                        g.p.append(c + size * (cos(phi) * across * .94 + sin(phi) * down) + out * size * lift - sink)
                        g.uv.append(((BRASS % 4 + .035 + .93 * (.5 + .46 * cos(phi))) / 4, (BRASS // 4 + .965 - .93 * (.5 + .46 * sin(phi))) / 4))
                    fan = [(first, first + 1 + i, first + 1 + (i + 1) % sides) for i in range(sides)]
                    # Which way is up for this scale decides the winding, not a count of the whole shoulder.
                    turned = np.cross(g.p[first + 1] - g.p[first], g.p[first + 2] - g.p[first]) @ out < 0
                    if turned != bool(under):
                        fan = [(i, k, j) for i, j, k in fan]
                    g.f.extend(fan)

    # The strap over the shoulder, with its keeper on top.
    def over(u, v):
        return cap(-.175 + .050 * u, -1.80 + 3.60 * v, .0300 + .0015 * sin(pi * u))
    slab(g, 3, 22, over, STRAP, .0030)
    if g.level < 3:
        def keeper(u, v):
            return cap(-.188 + .076 * u, -.16 + .32 * v, .0345 + .0020 * sin(pi * u))
        slab(g, 4, 3, keeper, STRAP, .0030)
        g.bead(cap(-.150, 0., .0385), (.0048, .0048, .0026), BRASS)


def ring_and_tail(g):
    """A brass ring hangs from the harness behind the left shoulder, and a strap end hangs from the ring."""
    pt, s = g.b.point, g.s
    core = axis(g)
    at = pi - .80
    centre = pt(at, .835, .0375)
    right = unit(pt(at + .1, .835, .0375) - pt(at - .1, .835, .0375))
    up = unit(pt(at, .86, .0375) - pt(at, .81, .0375))
    if g.level < 3:
        g.tube([centre + s * .0215 * (cos(f) * right + sin(f) * up) for f in np.linspace(0, 2 * pi, 19)], .0042, gold, 6)

        def tab(u, v):
            return pt(at + (u - .5) * .085, .852 + .058 * v, .0395 + .0030 * sin(pi * v))
        slab(g, 3, 4, tab, STRAP, .0028)

    def tail(u, v):
        return pt(at + .01 + (u - .5) * (.090 + .012 * (1 - v)), .615 + .205 * v, .0325 + .0030 * (1 - v) + .0012 * sin(pi * u))
    face = slab(g, 3, 14, tail, STRAP, .0028)
    if g.level < 3:
        g.bead(lifted(face, core)(.5, .09, .0010 * s), (.0040, .0040, .0024), BRASS)
        g.bead(lifted(face, core)(.5, .93, .0010 * s), (.0034, .0034, .0020), BRASS)


def cords(g):
    """Red cord wound round the bare right forearm in three places."""
    if g.level > 2:
        return
    s = g.s
    for first, turns, pitch, thick in ((.628, 6, .0190, .0044), (.822, 3, .0165, .0036), (.922, 3, .0135, .0032)):
        for k in range(turns):
            t = first + pitch * k

            def turn(f, t=t, k=k):
                a = 2 * pi * f
                return on_arm(g, -1, t + .0045 * sin(a + 1.3 * k) + .002 * sin(2 * a + k), a, thick * .55 + .0008)
            g.tube([turn(f) for f in np.linspace(0, 1, 21)], thick, WRAP, 5)


def sash(g):
    """Madder cloth twisted into thick ropes and wound five times round the waist, no two turns level."""
    start = len(g.p)
    for k, (low, tall, out) in enumerate(((.100, .074, .034), (.150, .070, .041), (.202, .072, .037), (.252, .066, .043), (.298, .066, .038))):
        def tilt(a, k=k):
            droop = -.030 * exp(-(near(a, -2.35) / .60) ** 2) - .022 * exp(-(near(a, -.85) / .50) ** 2) if k == 0 else 0.
            return .017 * sin(a + .9 + 1.9 * k) + .008 * sin(3 * a + k) + .008 * sin(a) + droop

        def crush(a, v, k=k):
            roll = .0135 * sin(pi * v) ** .55
            twist = .0040 * sin(2 * pi * (2.2 * v + (5.5 + k) * a / pi) + k) + .0020 * sin(2 * pi * (4 * v - 9 * a / pi))
            return roll + twist + .0026 * cos(7 * a + k)
        g.wrap(low, low + tall, SASH, out, hem=tilt, hi=tilt, wave=crush, n=72, m=8)
    g.band_range = (start, len(g.p))


def belt_line(a):
    """How high the belt rides: low on the left hip, where the horn hangs."""
    return .100 - .038 * sin(a) - .010 * cos(a)


def girdle(g):
    """A studded belt slung under the sash, low on the left hip."""
    pt, s = g.b.point, g.s

    def at(u, v):
        # From under the sash at the right hip, round the left one, and under the sash again behind.
        a = -1.00 + 3.75 * u
        show = min(1., u / .12, (1 - u) / .10)
        return pt(a, belt_line(a) + (v - .5) * .070, .0140 + .0330 * show ** .7 + .0014 * sin(pi * v))
    face = slab(g, 44, 3, at, STRAP, .0034, edges=(2, 3))
    core = axis(g)
    if g.level < 3:
        on = lifted(face, core)
        for a in (-.45, -.18, .35, .62, .88, 1.38, 1.62, 1.88, 2.14):
            g.bead(on((a + 1.00) / 3.75, .5, .0010 * s), (.0040, .0040, .0024), BRASS)
        # A keeper beside the ring the chain hangs from.
        for a, wide in ((1.26, .045),):
            def loop(u, v, a=a, wide=wide):
                return on((a + (u - .5) * wide + 1.00) / 3.75, -.12 + 1.24 * v, (.0026 + .0016 * sin(pi * v)) * s)
            start = len(g.p)
            g.grid(2, 4, loop, LEATHER)
            outward(g, start, core)
    return face


def fall(g, a, y, off=0.):
    """Where cloth hanging from the sash passes at angle a and height y."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
    spread = .040 * max(0., 1 - y / b.y)
    p += g.s * np.array([spread * sin(a), 0, -spread * .75 * cos(a)])
    p[1] = y
    return p


def skirts(g):
    """The skirt of the tunic in two ragged layers, parted before and behind, and the ends of the sash."""
    b, s = g.b, g.s
    core = axis(g)

    def top(a):
        return b.y + b.h * (.135 + .012 * sin(a + 1.1))

    def outer(a):
        return .820 + .034 * ragged(a, 1., fine=1.3) - .042 * exp(-(near(a, -.85) / .55) ** 2) + .012 * exp(-(near(a, pi) / .7) ** 2)

    def under(a):
        return outer(a) - .072 + .034 * ragged(a, 3., fine=.9) - .022 * exp(-(near(a, -2.4) / .5) ** 2)
    faces = {}
    for name, hem, off, flute, count, seed in (('under', under, .0000, .011, 11, 3.), ('outer', outer, .0085, .013, 9, 1.)):
        for side in (-1, 1):
            def at(u, v, side=side, hem=hem, off=off, flute=flute, count=count, seed=seed):
                # The two halves part at the middle before and behind, more towards the hem.
                part = (1 - v) ** 1.4
                a = side * (.045 + .085 * part + (pi - .09 - .135 * part) * u)
                low = b.y * hem(side * (.045 + (pi - .09) * u))
                y = low + (top(a) - low) * v
                wave = flute * sin(count * a + seed + side) * (1 - v) ** .8 + .0022 * sin(31 * a + 4 * v + seed)
                return fall(g, a, y, off + wave * min(1., (1 - v) * 4))
            faces[name, side] = slab(g, 46, 12, at if side > 0 else (lambda u, v, at=at: at(1 - u, v)), TUNIC, .0017, edges=(0, 1, 2))
    # The stripes of the back run on down the skirt.
    for side in (-1, 1):
        def place(x, y, side=side):
            a = pi - .56 * side
            u = (abs(near(a, 0)) - .045) / (pi - .09)
            u = u if side > 0 else 1 - u
            return u + (x - .5) * .084, .02 + .96 * y
        laid(g, faces['outer', side], place, 4, 24, STRIPE, .0022, core)

    # The wound runs down the right of the skirt in front.
    face = faces['outer', -1]
    stem = [(.86 - .30 * w + .035 * sin(9 * w) + .02 * sin(23 * w), .97 - .93 * w) for w in np.linspace(0, 1, 30)]
    twigs = []
    for j, w in enumerate((.10, .22, .33, .45, .56, .68, .80, .90)):
        u, v = .86 - .30 * w + .035 * sin(9 * w) + .02 * sin(23 * w), .97 - .93 * w
        sign = 1 if j % 2 else -1
        reach = .085 + .03 * sin(j * 2.1)
        twigs.append([(u + sign * reach * f, v - .060 * f - .03 * f * f) for f in np.linspace(0, 1, 6)])
        if j % 3 == 1:
            twigs.append([(u + sign * reach * (.55 + .35 * f), v - .060 * .55 - .075 * f) for f in np.linspace(0, 1, 4)])
    wound_on(g, face, stem, twigs, core)

    # The ends of the sash: a short one in front of a long one at the left hip, and one behind.
    ends = {}
    for name, a0, a1, hem, off, seed in (('long', .40, .92, .600, .0200, 2.), ('short', .16, .52, .745, .0285, 5.), ('rear', pi - .84, pi - .34, .610, .0220, 8.)):
        middle = (a0 + a1) / 2

        def end(u, v, a0=a0, a1=a1, hem=hem, off=off, seed=seed, middle=middle):
            # Gathered where it leaves the belt, it spreads as it falls.
            a = middle + (a0 + (a1 - a0) * u - middle) * (.50 + .50 * (1 - v) ** .6)
            low = b.y * (hem + .012 * sin(5 * u + seed))
            y = low + (top(a) - low) * v
            wave = .0115 * sin(2 * pi * 2.5 * u + seed) * (.45 + .55 * (1 - v)) + .0030 * sin(17 * u + 5 * v)
            return fall(g, a, y, (off + wave) * (.40 + .60 * (1 - v) ** .5))
        face = ends[name] = slab(g, 16, 20, end, SASH, .0022, edges=(0, 1, 2))
        # A patterned border across the foot and up the edge that shows.
        laid(g, face, lambda x, y: (.02 + .96 * x, .035 + .085 * y), 8, 1, BORDER, .0010, core)
        laid(g, face, (lambda x, y: (.03 + .13 * x, .14 + .70 * y)) if name != 'rear' else (lambda x, y: (.84 + .13 * x, .14 + .70 * y)), 1, 10, BORDER, .0010, core)
        # The fringe.
        teeth = max(4, round(15 * g.rate))

        def fringe(u, v, face=face, seed=seed):
            k = round(u * 2 * teeth)
            long = (.060 + .014 * sin(k * 2.3 + seed)) if k % 2 else .020
            q = face(u, 0.)
            return q - np.array([0, long * s * (1 - v), 0]) + unit(q - core(q)) * .0006 * s
        start = len(g.p)
        for back in (0, 1):
            first = len(g.p)
            g.grid(2 * teeth, 1, lambda u, v: fringe(u, v) - unit(fringe(u, v) - core(fringe(u, v))) * .0012 * s * back, FRINGE)
            outward(g, first, (lambda q: 2 * q - core(q)) if back else core)

    def lowest(a):
        best = min(under(a), outer(a))
        for a0, a1, hem in ((.40, .92, .600), (.16, .52, .745), (pi - .84, pi - .34, .610)):
            if abs(near(a, (a0 + a1) / 2)) <= (a1 - a0) / 2 + .08:
                best = min(best, hem - .07)
        return best

    def skirt(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * min(lowest(a + d) for d in (-.12, 0, .12))
        return fall(g, a, low + (b.y + .205 * b.h - low) * v, .014)
    g.skirt = skirt
    return ends


def horn(g):
    """A brass horn hung by its narrow end from the belt at the left hip, the bell down and outwards."""
    b, s = g.b, g.s
    at = 1.08
    hang = g.b.point(at, belt_line(at) - .020, .050)
    out = unit(np.array([sin(at), 0., -cos(at)]))
    down = np.array([0., -1., 0.])
    # Chain: four links, turned a quarter each time.
    link = .0125 * s
    point = hang.copy()
    side = np.cross(out, down)
    for k in range(3):
        middle = point + down * link * .85
        wide = side if k % 2 else out
        if g.level < 3:
            g.tube([middle + link * (.95 * cos(f) * down + .55 * sin(f) * wide) for f in np.linspace(0, 2 * pi, 11)], .0024, gold, 4)
        point = point + down * link * 1.55
    # The horn: a curve from the mouthpiece to the rim of the bell.
    start = point + down * .004 * s
    long = .250 * s

    def spine(w):
        swing = out * (.52 * w ** 1.5) + down * (w - .30 * w ** 2.2) + side * (.26 * w ** 1.6)
        return start + long * swing

    def girth(w):
        return s * (.0100 + .0280 * w + .0180 * w ** 3.0 + .0090 * blend(w, .82, 1.) ** 2)

    def frame(w):
        ahead = unit(spine(min(w + .02, 1.02)) - spine(max(w - .02, -.02)))
        left = unit(np.cross(ahead, out))
        return ahead, left, np.cross(left, ahead)

    def shell(u, v, inside=0.):
        w = v
        ahead, left, up = frame(w)
        f = 2 * pi * u
        return spine(w) + (girth(w) - inside) * (cos(f) * left + sin(f) * up)
    first = len(g.p)
    g.grid(max(8, round(18 * g.rate)), max(6, round(20 * g.rate)), shell, BRASS)
    outward(g, first, lambda q: spine(min(max((start[1] - q[1]) / long, 0.), 1.)))
    # Inside the bell, as far as anyone can see in.
    first = len(g.p)
    g.grid(max(8, round(18 * g.rate)), 4, lambda u, v: shell(u, 1 - .42 * v, .0022 * s + .010 * s * v), BRASS)
    outward(g, first, lambda q: 2 * q - spine(min(max((start[1] - q[1]) / long, 0.), 1.)))
    stop = len(g.p)
    g.grid(max(8, round(18 * g.rate)), 1, lambda u, v: shell(u, .58, .0122 * s) * (1 - v) + spine(.58) * v, BRASS)
    outward(g, stop, lambda q: spine(.30))
    if g.level < 3:
        # The mouthpiece, its rings, the band round the bell and the rolled rim.
        for w, thick in ((.0, .0042), (.06, .0030), (.17, .0034), (.22, .0030), (.70, .0026), (.745, .0022), (1., .0040)):
            g.tube([shell(u, w) for u in np.linspace(0, 1, 15)], thick, gold if w in (0., 1.) else BRASS, 5)
        if g.level < 2:
            # Three chevrons chased on the bell.
            for k in range(3):
                g.tube([shell(.60 + x * .12, .80 + .045 * k + .040 * abs(x), -.0016 * s) for x in np.linspace(-1, 1, 7)], .0016, gold, 4)
    # The ring it hangs by.
    if g.level < 3:
        g.tube([hang + s * .0105 * (cos(f) * down + sin(f) * side) + down * .002 * s for f in np.linspace(0, 2 * pi, 11)], .0026, gold, 4)


def cut(g):
    neck = Drape.Neck(g)
    core = axis(g)
    with group(g, 0):
        sleeve = arms(g)
        g.after_sleeves = len(g.p)
        cloth, edge = tunic(g, neck)
        collar(g, edge)
        stripes(g, cloth, edge)
        # The wound begins on the breast below the harness.
        place = lambda a, t: ((a + pi) / (2 * pi), (t - .035) / (edge(a) - .035))
        stem = [place(-.13 - .10 * w + .035 * sin(8 * w), .505 - .150 * w) for w in np.linspace(0, 1, 12)]
        twigs = [[place(-.13 - .10 * w + .035 * sin(8 * w) + sign * .11 * f, .505 - .150 * w - .030 * f) for f in np.linspace(0, 1, 5)]
                 for w, sign in ((.25, 1), (.50, -1), (.78, 1))]
        wound_on(g, cloth, stem, twigs, core, .0028)
        harness(g)
        shoulder(g, sleeve)
        ring_and_tail(g)
        cords(g)
        sash(g)
        girdle(g)
    with group(g, 1):
        skirts(g)
        horn(g)
    with group(g, 0):
        # The cup of the Fisher King, pinned to the harness below the left collar bone.
        if g.level < 3:
            from Insignia import brooch
            pin = len(g.p)
            brooch(g, .52, .822, .048, gold, 1.7)
            g.pin = (pin, len(g.p))
    # Nothing hangs from the shoulders: only the skirt and what hangs with it is driven.
    g.drivers = [(g.skirt, 1, True)]


def trousers(g, leg):
    """Dark rough cloth, full in the thigh and bagging over the tops of the boots. The wound runs on down the right thigh."""
    s, k, h = g.s, leg.knee, leg.hip
    CLOTH, SEAM = brown, belt
    tuck = k * .925

    def ease(angle, y, side):
        t = leg.t(y)
        if y < tuck - k * .03:
            return .0050
        swell = .017 + .013 * exp(-((t - 1.07) / .15) ** 2) + .005 * exp(-((t - 1.45) / .30) ** 2) - .009 * blend(t, 1.62, 1.95)
        # Cloth pushed down by its own weight lies in rings above the boot and behind the knee.
        rings = sin(41 * t + 1.6 * cos(2 * angle + side) + 2.1 * side) + .55 * sin(67 * t + 3 * angle + side)
        swell += .0042 * rings * (.40 + 1.2 * exp(-((t - 1.05) / .20) ** 2) + .5 * exp(-((t - 1.62) / .14) ** 2))
        swell += .0030 * sin(4 * angle + 6 * t + side) * blend(t, 1.0, 1.3)
        return .0050 + (swell - .0050) * blend(y, tuck - k * .03, tuck + k * .05)
    leg.cloth(CLOTH, ease, 40, 62)
    for side in (-1, 1):
        if g.level < 3:
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0008) for y in np.linspace(tuck, leg.waist, 46)], .0022, SEAM, 4)
    if g.level < 3:
        def wound(w, across=0., along=0.):
            y = k + (h - k) * (.80 - .52 * w - along)
            angle = .52 - .18 * w + .12 * sin(w * 9) + .05 * cos(w * 21) + across
            return leg.at(-1, angle, y, ease(angle, y, -1), .0034)
        g.tube([wound(w) for w in np.linspace(0, 1, 33)], .0032, red, 6)
        for j in range(7):
            w = .10 + .12 * j
            sign = (-1) ** j
            g.tube([wound(w, sign * f * .30, .055 * f * f) for f in np.linspace(0, 1, 7)], .0021, red, 4)


def shoes(g, foot):
    """Tall boots of worn leather bound with straps that cross twice up the shin, a broad band at the top and a buckled one at the ankle."""
    s, leg = g.s, foot.leg
    k = leg.knee
    HIDE, BAND, SOLE, SEAM = brown, suede, belt, cord
    top = k * .915
    ankle = foot.ankle + .050 * s
    long = foot.long + .026 * s
    back = foot.back + .013 * s
    thick = .017 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        middle = lambda q, side=side: leg.middle(side, q[1])

        def loose(angle, v, side=side):
            # Stiff old leather: a few deep folds above the ankle and under the top band.
            folds = sin(19 * v + 2 * cos(3 * angle - 4 * v) + side) + .45 * sin(37 * v + 2 * angle)
            return max(.0075, .0135 + .0056 * folds * (.35 + .9 * exp(-(v / .28) ** 2) + .3 * exp(-((v - .7) / .2) ** 2)) * min(1, v * 7) + .0022 * cos(9 * angle + 3 * v))

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            y = ankle + (top - ankle) * v
            return leg.at(side, angle, y, loose(angle, v), lift)
        g.patch(44, 26, shaft, HIDE, side < 0)
        # The mouth of the boot is turned in, so that nobody looks down into nothing.
        g.patch(44, 2, lambda u, v: shaft(u, 1., -.012 * v) - np.array([0, .012 * s * v, 0]), HIDE, side < 0)

        def strap(low, high, lift, tilt=0., wave=0., side=side):
            def at(u, v):
                angle = 2 * pi * u
                y = ankle + (top - ankle) * (low + (high - low) * v + tilt * cos(angle) + wave * sin(2 * angle + side))
                return leg.at(side, angle, y, .0135 + .0056 * 1.25, lift + .0012 * sin(pi * v))
            return at
        # The band at the top, tied at the outside.
        head = strap(.80, .985, .0050, .012, .008)
        g.patch(44, 3, head, BAND, side < 0)
        # Two straps wound opposite ways, crossing on the shin and on the calf.
        for way in (-1, 1):
            def wound(u, v, way=way, side=side):
                angle = way * 2 * pi * 2 * u
                rise = .115 + .695 * u + .062 * (v - .5)
                y = ankle + (top - ankle) * rise
                return leg.at(side, angle, y, .0135 + .0056 * 1.25, .0026 + .0018 * (way > 0) + .0010 * sin(pi * v))
            slab(g, 72, 2, wound if way > 0 else (lambda u, v, wound=wound: wound(1 - u, v)), BAND, .0022, flip=side < 0, edges=(2, 3))
        # The ankle strap and its buckle.
        low = strap(.020, .118, .0052, .016)
        g.patch(40, 3, low, BAND, side < 0)
        if g.level < 3:
            for at in (head, low):
                for v in (0., 1.):
                    g.ring(at, v, .0016, SOLE)

            def frame(j, side=side):
                x, y = [(-.030, -.25), (.030, -.25), (.030, 1.25), (-.030, 1.25), (-.030, -.25)][j]
                return low(.25 + x, min(max(y, 0.), 1.)) + np.array([0, (y - min(max(y, 0.), 1.)) * .012 * s, 0]) + unit(low(.25, .5) - middle(low(.25, .5))) * .0030 * s
            g.tube([frame(j) for j in range(5)], .0026, gold, 5)
            g.tube([low(.25, 0.) + unit(low(.25, .5) - middle(low(.25, .5))) * .0040 * s, low(.25, 1.) + unit(low(.25, .5) - middle(low(.25, .5))) * .0040 * s], .0018, gold, 4)
            # The ends of the tie hang from the top band.
            for j, drop in enumerate((.055, .075)):
                q = head(.27 + .02 * j, .30)
                out = unit(q - middle(q)) * .004 * s
                g.tube([q + out, q + out * 1.6 - np.array([0, drop * s * .5, 0]), q + out * 1.2 - np.array([(.004 - .008 * j) * s * side, drop * s, 0])], .0019, SEAM, 4)
            g.tube([shaft(.0, v, .0016) for v in np.linspace(.14, .78, 20)], .0018, SEAM, 4)

        # The foot: broad and round in the toe, on a thick sole with a low heel.
        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.76 + .28 * blend(f, .10, .62) - .10 * blend(f, .80, 1.)) + .008 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .62
            return np.array([side * (.5 * (inner + outer) + half * spread), 0., back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0040 * s)
            q[1] += thick
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + (.030 + .010 * blend(f, .6, .2)) * s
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
            q[1] = (q[1] + thick) * v - .001 * (1 - v) + (0 if v else .008 * s * blend(f, .30, .36) * (1 - blend(f, .80, 1.)))
            return q
        g.patch(44, 3, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            centre = np.array([side * ax, q[1], back - .5 * long])
            return q + (centre - q) * v * .96
        g.patch(44, 4, tread, SOLE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0032, SOLE)
            g.stitch(lambda u, v: welt(u) + [0, .004 * s, 0], 0, 54, SEAM, r=.0011)
            # The seam of the toe cap.
            g.points(15, lambda w: upper(.5 + .16 * (2 * w - 1), .30 + .34 * (1 - (2 * w - 1) ** 2) ** .5) + [0, .0014 * s, 0], .0017, SEAM)


def head(g, at):
    """A leather brow band set with three small brass chevrons, struck from the brass of a broken horn."""
    def band(u, v, add=.0045):
        return at(2 * pi * u - pi, (v - .5) * .019, add + .0010 * sin(pi * v))
    slab(g, 56, 3, band, belt, .0024, edges=(2, 3))
    if g.level < 3:
        for v in (0., 1.):
            g.tube([band(u, v, .0045) for u in np.linspace(0, 1, 41)], .0012, cord, 4)
    for k in range(3):
        def chevron(x, y, k=k):
            a = (2 * x - 1) * (.150 - .012 * k)
            return at(a, .0115 - .0098 * k - .0095 * (1 - abs(2 * x - 1)) + .0058 * (y - .5), .0072 + .0006 * k)
        g.patch(6, 1, chevron, gold)
        if g.level < 2:
            g.tube([chevron(x, 0.) for x in np.linspace(0, 1, 7)] + [chevron(x, 1.) for x in np.linspace(1, 0, 7)] + [chevron(0., 0.)], .0009, gold, 3)
