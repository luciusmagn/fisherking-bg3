"""The War Cry, cut from its concept sheet in art/Armour/Voice of the Ruler.

A cuirass of dark bronze in lames that come to a point before and behind, each
edged in gilt, with three gilt chevrons on the breast, over a red arming coat
whose collar stands open at the throat. The right shoulder carries three
lames worked with a laurel sprig; a fall of red cloth is bunched over the left.
Short ragged sleeves of cream linen, bracers of wound straps. Two studded
belts, and below them two tiers of straps, red cloth and dark leather by
turns, the longer ones worked with a gilt sprig at the foot, over a ragged red
kilt. A strip of cream linen hangs before the right thigh, and the wound is
worked on it in red. Two red banners hang down the back from sun discs at the
shoulder blades, each crossed by three gilt chevrons and cut on the slant at
the foot. Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp

import numpy as np

from model import unit, brown, linen, wine, ink, suede, red, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import group, slab, outward, on_arm, ragged, couch

COAT, BANNER, LINEN = wine, red, linen
BRONZE, GILT, GALLOON = ink, gold, cord
LEATHER, STRAP, WOUND = brown, belt, petal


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
    g.grid(max(2, round(n * g.rate)), max(1, round(m * g.rate)), lambda x, y: on(*place(x, y), lift * g.s), mat)
    outward(g, start, core)


def arm_point(g, side, t, a, loose, bury=True):
    """A point of a sleeve. a is the angle round the arm, 0 the top and a quarter turn the front; loose is how far it stands off."""
    cut = Drape.arm(g, side)
    xy = cut.radius(t, a) + g.s * loose * np.array([cos(a), sin(a)])
    if bury:
        f = blend(t, -.19, .065)
        xy = xy * (.43 + .57 * f)
        xy[0] -= .031 * g.s * (1 - f)
    return cut.center(t) + cut.radial @ xy


def cap(g, side, t, a, off):
    """A point over the shoulder and upper arm, for what is worn on top of the sleeve."""
    cut = Drape.arm(g, side)
    xy = cut.radius(t, a) + g.s * off * np.array([cos(a), sin(a)])
    f = blend(t, -.17, .05)
    xy = xy * (.72 + .28 * f)
    xy[0] -= .010 * g.s * (1 - f)
    return cut.center(t) + cut.radial @ xy


def sprig(g, face, foot, tall, mat, core, thick=.0022, pairs=4):
    """A sprig of laurel worked on a face: a stem and leaves in pairs. foot is (u, v), tall a share of the face's height."""
    if g.level > 2:
        return
    wide, high = Drape.span(face)
    lean = high / max(wide, 1e-6)
    stem = [(foot[0] + .012 * sin(5 * w), foot[1] + tall * w) for w in np.linspace(0, 1, 7)]
    couch(g, face, stem, thick, mat, core=core)
    if g.level > 1:
        return
    for k in range(pairs):
        w = (k + .6) / (pairs + .4)
        root = (foot[0] + .012 * sin(5 * w), foot[1] + tall * w)
        for sign in (-1, 1):
            tip = (root[0] + sign * tall * .34 * lean, root[1] + tall * .20)
            bend = (root[0] + sign * tall * .22 * lean, root[1] + tall * .04)
            couch(g, face, [root, bend, tip], thick * .9, mat, core=core)
    couch(g, face, [stem[-1], (stem[-1][0], stem[-1][1] + tall * .16)], thick * .9, mat, core=core)


def arms(g):
    """Short sleeves of ragged cream linen, and bracers of straps wound round both forearms."""
    s = g.s
    ring = max(8, round(32 * g.rate))
    for side in (-1, 1):
        def end(a, side=side):
            return .285 + .030 * ragged(a, 1.7 + side, fine=.9)

        def sleeve(u, v, inner=0., side=side):
            a = 2 * pi * u
            t = -.19 + (end(a) + .19) * v
            loose = .0105 + .0050 * sin(pi * v) + .0030 * sin(5 * a + 4 * v + side) * v + .0018 * sin(13 * a - 3 * v) - inner
            return arm_point(g, side, t, a, loose + .0050 * blend(v, .7, 1.))
        g.grid(ring, max(4, round(12 * g.rate)), sleeve, LINEN, side < 0)
        g.grid(ring, max(1, round(3 * g.rate)), lambda u, v: sleeve(u, 1 - .30 * v, .0018 + .005 * v), LINEN, side < 0)

        # The bracer: one long strap wound from the wrist to below the elbow, each turn over the last.
        first, last, turns = .655, .965, 7

        def bracer(u, v, more=0., side=side):
            a = 2 * pi * u
            t = first + (last - first) * v
            lap = (v * turns + u * side) % 1.
            return on_arm(g, side, t, a, .0062 + .0026 * lap + .0006 * sin(9 * a + 5 * v) + more)
        g.grid(ring, max(6, round(28 * g.rate)), bracer, STRAP, side < 0)
        g.grid(ring, 1, lambda u, v: bracer(u, 1., -.007 * v), STRAP, side < 0)
        g.grid(ring, 1, lambda u, v: bracer(u, 0., -.007 * (1 - v)), STRAP, side < 0)
        if g.level < 3:
            for t in (.700, .930):
                g.tube([on_arm(g, side, t + .004 * sin(2 * pi * f), 2 * pi * f, .0105) for f in np.linspace(0, 1, 21)], .0030, COAT, 5)


def coat(g, neck):
    """The red arming coat: all that shows of it is the standing collar and what lies between the plates."""
    pt, s = g.b.point, g.s

    def stand(a):
        return max(1.030 + .022 * (.5 - .5 * cos(a)), neck.floor(a) + .004)
    edge = neck.vee(stand, .905, .30, .9)
    start, first = len(g.p), len(g.f)
    g.wrap(.035, .90, COAT, .0050, hi=lambda a: edge(a) - .90, n=72, m=20)
    neck.finish(start, first, COAT)
    # The collar is edged in gilt.
    if g.level < 3:
        g.tube([pt(a, edge(a) - .004, .0085) for a in np.linspace(-pi, pi, 61)], .0022, GILT, 4)
    return edge


def cuirass(g):
    """Lames of dark bronze from the belt to the shoulders, every lower edge drawn to a point before and behind and edged in gilt."""
    pt, s = g.b.point, g.s
    core = axis(g)

    def point(a, deep):
        return deep * (max(0., 1 - abs(near(a, 0)) / .62) ** 1.2 + .85 * max(0., 1 - abs(near(a, pi)) / .62) ** 1.2)
    lames = [(.300, .105, .040), (.385, .105, .045), (.465, .110, .050), (.548, .115, .055)]
    for k, (low, tall, deep) in enumerate(lames):
        def lame(u, v, low=low, tall=tall, deep=deep, k=k):
            a = 2 * pi * u - pi
            foot = low - point(a, deep)
            t = foot + (low + tall - foot) * v
            return pt(a, t, .0150 + .0010 * k + .0042 * (1 - v) ** 1.6 + .0006 * sin(9 * a + k))
        start = len(g.p)
        g.grid(max(12, round(64 * g.rate)), max(2, round(5 * g.rate)), lame, BRONZE)
        if g.level < 3:
            g.tube([lame(u, 0.) for u in np.linspace(0, 1, 65)], .0019, GILT, 4)

    # The breast and back plate, cut low at the throat to show the collar.
    def top(a):
        front = .955 - .058 * max(0., 1 - abs(near(a, 0)) / .42) ** 1.1
        return front - .012 * max(0., 1 - abs(near(a, pi)) / .5)

    def plate(u, v):
        a = 2 * pi * u - pi
        foot = .640 - point(a, .060)
        t = foot + (top(a) - foot) * v
        return pt(a, t, .0195 + .0040 * (1 - v) ** 1.6 + .0024 * sin(pi * v) * (.5 + .5 * cos(a)) ** 2)
    g.grid(max(12, round(64 * g.rate)), max(4, round(12 * g.rate)), plate, BRONZE)
    # Its upper edge is turned in towards the coat.
    g.grid(max(12, round(64 * g.rate)), 1, lambda u, v: plate(u, 1.) * (1 - v) + pt(2 * pi * u - pi, top(2 * pi * u - pi) - .004, .0070) * v, BRONZE)
    if g.level < 3:
        g.tube([plate(u, 0.) for u in np.linspace(0, 1, 65)], .0021, GILT, 4)
        g.tube([plate(u, 1.) for u in np.linspace(0, 1, 65)], .0024, GILT, 4)
        # Studs down the shoulder straps.
        for side in (-1, 1):
            for way in (0, pi):
                for t in (.80, .86, .915):
                    a = way + side * (.62 if way == 0 else -.60)
                    g.bead(pt(a, t, .0235), (.0036, .0036, .0022), GILT)

    # Three gilt chevrons riveted across the breast.
    for k in range(3):
        apex, rise, thick, half = .662 - .078 * k, .100, .044, .46 - .02 * k

        def bar(x, y, more=0., apex=apex, half=half):
            a = (2 * x - 1) * half
            return pt(a, apex + rise * abs(2 * x - 1) ** 1.1 + thick * y, .0310 + more + .0016 * sin(pi * y))
        g.grid(max(4, 2 * round(6 * g.rate)), 2 if g.level < 2 else 1, bar, GILT)
        if g.level < 3:
            rim = [bar(x, 0.) for x in np.linspace(0, 1, 11)] + [bar(x, 1.) for x in np.linspace(1, 0, 11)]
            g.tube(rim + rim[:1], .0018, GILT, 4)
            for x in (.05, .95):
                g.bead(bar(x, .5, .0020), (.0038, .0038, .0022), BRONZE)


def disc(g, centre, out, size):
    """A gilt sun disc: a boss, a ring of rays and a rolled rim."""
    out = unit(out)
    right = unit(np.cross(out, [0, 1., 0]) + 1e-9)
    up = np.cross(right, out)
    n = (16, 12, 8, 6, 6)[g.level]
    first = len(g.p)
    g.p.append(centre + out * size * .30)
    g.uv.append(((GILT % 4 + .5) / 4, (GILT // 4 + .5) / 4))
    for i in range(n):
        f = 2 * pi * i / n
        g.p.append(centre + size * (cos(f) * right + sin(f) * up) + out * size * .06)
        g.uv.append(((GILT % 4 + .5 + .42 * cos(f)) / 4, (GILT // 4 + .5 + .42 * sin(f)) / 4))
    fan = [(first, first + 1 + i, first + 1 + (i + 1) % n) for i in range(n)]
    if np.cross(g.p[first + 1] - g.p[first], g.p[first + 2] - g.p[first]) @ out < 0:
        fan = [(i, k, j) for i, j, k in fan]
    g.f.extend(fan)
    if g.level < 3:
        g.tube([centre + size * (cos(f) * right + sin(f) * up) + out * size * .08 for f in np.linspace(0, 2 * pi, 17)], .0030, GILT, 5)
        g.bead(centre + out * size * .34, (size * .30 / g.s, size * .30 / g.s, size * .16 / g.s), GILT)
        if g.level < 2:
            for i in range(12):
                f = 2 * pi * i / 12
                g.tube([centre + size * .36 * (cos(f) * right + sin(f) * up) + out * size * .26, centre + size * .86 * (cos(f) * right + sin(f) * up) + out * size * .12], .0013, GILT, 3)


def shoulders(g):
    """Three lames with a laurel sprig on the right shoulder; red cloth bunched over the left."""
    s = g.s
    # Right: lowest lame first.
    middle = lambda q: Drape.arm(g, -1).center(.08)
    faces = []
    for first, last, half, off in ((.150, .300, 2.30, .0150), (.040, .205, 2.20, .0200), (-.150, .105, 1.90, .0250)):
        def lame(u, v, first=first, last=last, half=half, off=off):
            x = 2 * u - 1
            round_ = 1. if first > 0 else .62 + .38 * sin(pi * min(1., v * 1.5) / 2) ** .8
            t = first + (last - first) * v * (1 - .14 * abs(x) ** 3)
            return cap(g, -1, t, x * half * round_, off + .0055 * v ** 2 + (.0090 * (1 - v) ** 2 if first < 0 else 0.))
        face = slab(g, 24, 8, lame, BRONZE, .0030, flip=True)
        faces.append(face)
        if g.level < 3:
            g.tube([lame(u, 1.) for u in np.linspace(0, 1, 25)], .0021, GILT, 4)
    sprig(g, faces[-1], (.50, .30), .50, GILT, middle, .0024, 5)
    # The sun disc at its front corner.
    q = cap(g, -1, .020, 1.55, .0290)
    disc(g, q, q - Drape.arm(g, -1).center(.02), .026 * s)

    # Left: the cloak is drawn over the shoulder in thick folds and falls a hand's breadth in front.
    def bunch(u, v):
        x = 2 * u - 1
        folds = .0085 * sin(7 * x + 3 * v) + .0045 * sin(15 * x - 2 * v + 1.) + .0050 * sin(pi * u) ** 2
        return cap(g, 1, -.185 + .350 * v + .020 * x * x, -2.15 + 4.10 * u, .0235 + folds + .0050 * v ** 2 + .0080 * (1 - v) ** 2)
    slab(g, 30, 10, bunch, BANNER, .0026)

    def lappet(u, v):
        x = 2 * u - 1
        a = .86 + .16 * x * (.6 + .4 * (1 - v))
        return g.b.point(a, .690 + .225 * v + .018 * abs(x) * (1 - v), .0290 + .0050 * sin(5 * x + 2 * v) + .0030 * (1 - v))
    slab(g, 6, 10, lappet, BANNER, .0024)


def belts(g):
    """Two studded belts, a round boss, and the pointed plate that hangs from them in front."""
    pt, s = g.b.point, g.s
    start = len(g.p)
    for low, high, off, edges in ((.205, .260, .0215, (2,)), (.256, .312, .0200, (3,))):
        def at(u, v, low=low, high=high, off=off):
            a = 2 * pi * u - pi
            return pt(a, low + (high - low) * v + .004 * sin(2 * a), off + .0016 * sin(pi * v))
        slab(g, 64, 2, at, STRAP, .0036, edges=edges)
        if g.level < 3:
            for k in range(16):
                a = -pi + 2 * pi * (k + .5) / 16
                g.bead(pt(a, (low + high) / 2 + .004 * sin(2 * a), off + .0030), (.0036, .0036, .0022), GILT)
    g.band_range = (start, len(g.p))
    disc(g, pt(0, .258, .0285), pt(0, .258, .06) - pt(0, .258, .0), .020 * s)

    def tab(u, v):
        x = 2 * u - 1
        wide = .17 * (.25 + .75 * v ** .8)
        return pt(x * wide, .085 + .125 * v + .035 * abs(x) * (1 - v), .0300 + .0020 * sin(pi * u))
    slab(g, 6, 6, tab, LEATHER, .0034)
    if g.level < 3:
        g.tube([tab(u, 0.) for u in np.linspace(0, 1, 9)], .0018, GILT, 4)


def fall(g, a, y, off=0.):
    """Where whatever hangs from the belt passes at angle a and height y."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
    spread = .045 * max(0., 1 - y / b.y)
    p += g.s * np.array([spread * sin(a), 0, -spread * .75 * cos(a)])
    p[1] = y
    return p


def kilt(g):
    """Two tiers of straps over a ragged red kilt, and the strip of linen with the wound."""
    b, s = g.b, g.s
    core = axis(g)

    def top(a):
        return b.y + b.h * .212

    # The kilt: red cloth in soft flutes, its hem ragged and edged with galloon.
    def hem(a):
        return .735 + .030 * ragged(a, 4., fine=1.2) + .030 * exp(-(near(a, 0) / .7) ** 2)

    def cloth(u, v):
        a = 2 * pi * u - pi
        low = b.y * hem(a)
        y = low + (top(a) - low) * v
        return fall(g, a, y, .0040 + (.0085 * sin(13 * a + 1.) + .0030 * sin(29 * a)) * (1 - v) ** .8)
    face = slab(g, 84, 12, cloth, BANNER, .0018, edges=(2,))
    if g.level < 3:
        couch(g, face, [(u, .055 + .012 * sin(2 * pi * 9 * u)) for u in np.linspace(0, 1, 121)], .0024, GALLOON, core=core)

    # The straps: the longer tier beneath, the shorter over the gaps between them.
    count = 20
    for tier, (reach, off, wide) in enumerate(((.775, .0165, .122), (.905, .0240, .112))):
        for k in range(count):
            centre = -pi + 2 * pi * (k + (.5 if tier else 0.)) / count
            if tier == 0 and (abs(near(centre, -.55)) < .17 or abs(near(centre, pi + .62)) < .17):
                continue                                    # room for the linen strips
            leather = (k + tier) % 2 == 0
            long = reach + .018 * sin(k * 2.4 + tier)

            def strap(u, v, centre=centre, long=long, off=off, wide=wide, leather=leather):
                x = 2 * u - 1
                a = centre + x * wide * (.92 + .08 * v)
                tip = .022 * (1 - abs(x)) if leather else 0.
                low = b.y * (long - tip)
                y = low + (top(a) - low) * v
                return fall(g, a, y, off + .0030 * sin(pi * u) + .0045 * (1 - v) ** 1.5 * sin(3 * centre + tier))
            face = slab(g, 2, 7, strap, LEATHER if leather else BANNER, .0030 if leather else .0020, edges=(0, 1, 2))
            if g.level < 3:
                if leather:
                    for v in (.82, .55):
                        g.bead(lifted(face, core)(.5, v, .0012 * s), (.0034, .0034, .0020), GILT)
                else:
                    for u in (.10, .90):
                        couch(g, face, [(u, v) for v in np.linspace(.04, .96, 9)], .0017, GALLOON, core=core)
                    couch(g, face, [(u, .04) for u in np.linspace(.10, .90, 5)], .0017, GALLOON, core=core)
                if tier == 0:
                    sprig(g, face, (.5, .09), .26, GALLOON if not leather else GILT, core, .0019, 3)

    # Strips of linen before and behind the right thigh, the wound worked on each.
    for centre, reach in ((-.55, .565), (pi + .62, .600)):
        def strip(u, v, centre=centre, reach=reach):
            x = 2 * u - 1
            a = centre + .23 * x * (.85 + .15 * v)
            low = b.y * (reach + .060 * abs(x) ** 1.3 + .010 * ragged(x, 2.))
            y = low + (top(a) - low) * v
            return fall(g, a, y, .0125 + .0035 * sin(4 * x + 3 * v) * (1 - v))
        face = slab(g, 8, 20, strip, LINEN, .0018, edges=(0, 1, 2))
        if g.level < 3:
            stem = [(.56 - .16 * w + .05 * sin(8 * w) + .025 * sin(21 * w), .80 - .72 * w) for w in np.linspace(0, 1, 30)]
            couch(g, face, stem, .0031, WOUND, core=core, sides=5)
            if g.level < 2:
                for j, w in enumerate((.10, .24, .36, .50, .62, .76, .88)):
                    u, v = .56 - .16 * w + .05 * sin(8 * w) + .025 * sin(21 * w), .80 - .72 * w
                    sign = 1 if j % 2 else -1
                    couch(g, face, [(u + sign * .26 * f, v - .050 * f - .025 * f * f) for f in np.linspace(0, 1, 6)], .0021, WOUND, core=core)

    def skirt(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * (min(hem(a + d) for d in (-.1, 0, .1)) - .02 - .16 * exp(-(near(a, -.55) / .30) ** 2) - .13 * exp(-(near(a, pi + .62) / .30) ** 2))
        return fall(g, a, low + (b.y + .205 * b.h - low) * v, .016)
    g.skirt = skirt


def banners(g):
    """Two red banners from the sun discs at the shoulder blades to the back of the knee, cut on the slant and frayed."""
    b, s = g.b, g.s
    pt = b.point
    behind = lambda q: q - np.array([0., 0., 1.])
    drivers = []
    for side in (1, -1):
        clasp = pt(pi - side * .47, .875, .030)

        def rest(x, y, v, lift):
            """A point of the banner at this place, resting on whatever is already behind the wearer there."""
            z = pt(pi, max(-.24, min((y - b.y) / b.h, .875)), .045)[2]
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
            q[2] += lift * s
            return q

        def banner(u, v, side=side, clasp=clasp):
            # u runs from the inner edge to the outer. Gathered into the clasp, it spreads as it falls,
            # and the outer corner hangs lowest.
            w = 2 * u - 1
            low = b.y * (.790 - .170 * (.5 + .5 * w) ** 1.3 + .012 * ragged(3 * u, 2. + side, fine=.7))
            y = low + (clasp[1] - low) * v
            drop = 1 - v
            half = .026 * s + (.098 * s) * drop ** .75
            x = clasp[0] + side * (.042 * s * drop + w * half)
            folds = (.010 * sin(7 * u + 2. + side) + .004 * sin(17 * u)) * drop ** .5 * (1 - .6 * drop)
            return rest(x, y, v, .006 + folds + .014 * drop)
        drivers.append(banner)
        with group(g, 2):
            face = slab(g, 16, 30, banner if side > 0 else (lambda u, v, banner=banner: banner(1 - u, v)), BANNER, .0020, flip=True, edges=(0, 1, 2))
            # Galloon down both edges and along the foot, and three gilt chevrons.
            if g.level < 3:
                for u in (.045, .955):
                    laid(g, face, lambda x, y, u=u: (u + (x - .5) * .050, .03 + .90 * y), 1, 22, GALLOON, .0022, behind)
                laid(g, face, lambda x, y: (.03 + .94 * x, .025 + .035 * y), 12, 1, GALLOON, .0022, behind)
            for k in range(3):
                def chevron(x, y, k=k):
                    return .10 + .80 * x, .150 + .100 * k + .095 * abs(2 * x - 1) + .050 * y
                laid(g, face, chevron, 12, 2, GALLOON, .0024, behind)
        # The sun disc that holds it.
        with group(g, 3):
            disc(g, clasp + np.array([0., 0., .012 * s]), np.array([0., .1, 1.]), .028 * s)
    g.mantle = drivers[0]
    return drivers


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        arms(g)
        g.after_sleeves = len(g.p)
        coat(g, neck)
        cuirass(g)
        shoulders(g)
        belts(g)
    with group(g, 1):
        kilt(g)
    g.support()
    drivers = banners(g)
    with group(g, 0):
        # The cup of the Fisher King on the left breast.
        if g.level < 3:
            from Insignia import brooch
            pin = len(g.p)
            brooch(g, .50, .835, .042, gold, 1.6)
            g.pin = (pin, len(g.p))
    g.drivers = [(g.skirt, 1, True)] + [(fn, 2, False) for fn in drivers]


def trousers(g, leg):
    """Dark rough cloth, full in the leg and pushed into the tops of the greaves."""
    s, k, h = g.s, leg.knee, leg.hip
    CLOTH, SEAM = brown, belt
    tuck = k * .945

    def ease(angle, y, side):
        t = leg.t(y)
        if y < tuck - k * .03:
            return .0050
        swell = .016 + .012 * exp(-((t - 1.09) / .15) ** 2) + .005 * exp(-((t - 1.45) / .30) ** 2) - .008 * blend(t, 1.62, 1.95)
        rings = sin(41 * t + 1.6 * cos(2 * angle + side) + 2.1 * side) + .55 * sin(67 * t + 3 * angle + side)
        swell += .0040 * rings * (.40 + 1.2 * exp(-((t - 1.07) / .20) ** 2) + .5 * exp(-((t - 1.62) / .14) ** 2))
        swell += .0028 * sin(4 * angle + 6 * t + side) * blend(t, 1.0, 1.3)
        return .0050 + (swell - .0050) * blend(y, tuck - k * .03, tuck + k * .05)
    leg.cloth(CLOTH, ease, 40, 62)
    for side in (-1, 1):
        if g.level < 3:
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0008) for y in np.linspace(tuck, leg.waist, 46)], .0022, SEAM, 4)


def shoes(g, foot):
    """Tall boots of dark leather under bronze greaves worked with a laurel sprig, strapped and buckled behind the calf."""
    s, leg = g.s, foot.leg
    k = leg.knee
    HIDE, BAND, SOLE, SEAM, PLATE = brown, belt, belt, cord, suede
    top = k * .935
    ankle = foot.ankle + .050 * s
    long = foot.long + .026 * s
    back = foot.back + .013 * s
    thick = .017 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        middle = lambda q, side=side: leg.middle(side, q[1])

        def loose(angle, v, side=side):
            folds = sin(19 * v + 2 * cos(3 * angle - 4 * v) + side) + .45 * sin(37 * v + 2 * angle)
            return max(.0075, .0125 + .0046 * folds * (.35 + .9 * exp(-(v / .28) ** 2)) * min(1, v * 7) + .0020 * cos(9 * angle + 3 * v))

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            y = ankle + (top - ankle) * v
            return leg.at(side, angle, y, loose(angle, v), lift)
        g.patch(44, 24, shaft, HIDE, side < 0)
        g.patch(44, 2, lambda u, v: shaft(u, 1., -.012 * v) - np.array([0, .012 * s * v, 0]), HIDE, side < 0)

        # The greave: a plate down the shin, wider at the knee, with a rolled edge.
        def greave(u, v, side=side):
            x = 2 * u - 1
            half = .90 - .14 * (1 - v) ** 2
            flare = 0.
            y = ankle + (top - ankle) * (.045 + .80 * v - .030 * abs(x) ** 2 * (1 - v))
            return leg.at(side, x * half * side, y, .0125 + .0046 * 1.3, .0055 + flare + .0030 * (1 - x * x))
        face = slab(g, 12, 16, greave if side > 0 else (lambda u, v, greave=greave: greave(1 - u, v)), PLATE, .0030)
        if g.level < 3:
            rim = [face(0., v) for v in np.linspace(0, 1, 13)] + [face(u, 1.) for u in np.linspace(0, 1, 7)] + [face(1., v) for v in np.linspace(1, 0, 13)] + [face(u, 0.) for u in np.linspace(1, 0, 7)]
            g.tube(rim + rim[:1], .0024, gold, 4)
            sprig(g, face, (.5, .14), .62, gold, middle, .0022, 5)

        # The knee plate: six-sided, standing out over the head of the greave.
        def knee(u, v, side=side):
            x = 2 * u - 1
            half = 1.10 * (1 - .30 * abs(2 * v - 1) ** 1.5)
            y = ankle + (top - ankle) * (.800 + .250 * v)
            return leg.at(side, x * half * side, y, .0125 + .0046 * 1.3, .0100 + .0050 * sin(pi * v) + .0030 * (1 - x * x))
        cop = slab(g, 10, 5, knee if side > 0 else (lambda u, v, knee=knee: knee(1 - u, v)), PLATE, .0030)
        if g.level < 3:
            rim = [cop(0., v) for v in np.linspace(0, 1, 6)] + [cop(u, 1.) for u in np.linspace(0, 1, 6)] + [cop(1., v) for v in np.linspace(1, 0, 6)] + [cop(u, 0.) for u in np.linspace(1, 0, 6)]
            g.tube(rim + rim[:1], .0024, gold, 4)

        # Two straps round the calf, each with a buckle at the outside.
        for low in (.20, .72):
            def strap(u, v, low=low, side=side):
                angle = 2 * pi * u
                y = ankle + (top - ankle) * (low + .075 * v + .012 * cos(angle))
                return leg.at(side, angle, y, .0125 + .0046 * 1.3, .0030 + .0010 * sin(pi * v))
            g.patch(40, 2, strap, BAND, side < 0)
            if g.level < 3:
                for v in (0., 1.):
                    g.ring(strap, v, .0015, SOLE)

                def frame(j, strap=strap):
                    x, y = [(-.028, -.2), (.028, -.2), (.028, 1.2), (-.028, 1.2), (-.028, -.2)][j]
                    q = strap(.25 + x, min(max(y, 0.), 1.))
                    return q + np.array([0, (y - min(max(y, 0.), 1.)) * .010 * s, 0]) + unit(q - middle(q)) * .0030 * s
                g.tube([frame(j) for j in range(5)], .0024, gold, 5)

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
            # Two straps sewn across the instep.
            for w0 in (.42, .62):
                g.points(13, lambda w, w0=w0: upper(.5 + .19 * (2 * w - 1), w0 + .06 * (1 - (2 * w - 1) ** 2)) + [0, .0016 * s, 0], .0028, BAND)


def skull(g):
    """The top of the bare head along its middle, from the brow to the nape: a function of 0..1 giving (y, z)."""
    from pathlib import Path
    from model import Rig
    files = sorted(Path('tools/armour/measure').glob(g.code + '_NKD_Head*.glb'))
    points = np.concatenate([Rig(file).pos for file in files]).astype(float)
    strip = points[abs(points[:, 0]) < .022 * g.s]
    return strip


def head(g, at):
    """A bronze brow band wreathed in gilt laurel, and a crest of red horsehair from the brow to the nape."""
    front, behind = at(0., 0., 0.), at(pi, 0., 0.)
    middle = (front + behind) / 2
    core = lambda q: np.array([middle[0], q[1], middle[2]])

    def band(u, v, add=.0045):
        return at(2 * pi * u - pi, (v - .5) * .030, add + .0014 * sin(pi * v))
    slab(g, 56, 3, band, ink, .0026, edges=(2, 3))
    if g.level < 3:
        for v in (0., 1.):
            g.tube([band(u, v, .0050) for u in np.linspace(0, 1, 41)], .0016, gold, 4)
        # Laurel leaves from each temple towards the brow.
        for side in (-1, 1):
            for k in range(6 if g.level < 2 else 3):
                root = side * (1.30 - .21 * k * (2 if g.level > 1 else 1))

                def leaf(u, v, root=root, k=k, side=side):
                    x = 2 * u - 1
                    wide = .0058 * sin(pi * v) ** .7
                    return at(root - side * .20 * v, (.004 if k % 2 else -.004) + .010 * v * (1 if k % 2 else -1) * .6 + wide * x, .0078 + .0022 * sin(pi * v))
                start = len(g.p)
                g.patch(3, 5, leaf, gold)
                outward(g, start, core)

    # The crest follows the top of the head.
    strip = skull(g)
    z0, z1 = front[2] + .012 * g.s, behind[2] - .004 * g.s

    def crown(w):
        z = z0 + (z1 - z0) * w
        near_ = strip[abs(strip[:, 2] - z) < .014 * g.s]
        y = near_[:, 1].max() if len(near_) else front[1]
        return max(y, front[1] - .01 * g.s)
    table = np.array([crown(w) for w in np.linspace(0, 1, 25)])
    # Smooth what the ears, brows or horns add.
    for _ in range(3):
        table[1:-1] = .25 * table[:-2] + .5 * table[1:-1] + .25 * table[2:]

    def ridge(w, lift=0.):
        w = min(max(w, 0.), 1.)
        x = w * 24
        i = min(int(x), 23)
        y = table[i] * (1 - (x - i)) + table[i + 1] * (x - i)
        return np.array([middle[0], y + lift * g.s, z0 + (z1 - z0) * w])

    def holder(u, v):
        return ridge(.04 + .92 * v, .0050 + .0030 * sin(pi * u)) + np.array([(u - .5) * .020 * g.s, 0, 0])
    slab(g, 2, 20, holder, ink, .0022)

    def plume(u, v, side):
        # v runs from the brow to the nape, u from the holder out to the tips of the hair.
        w = .04 + .92 * v
        base = ridge(w, .0070)
        ahead = unit(ridge(w + .03) - ridge(w - .03))
        up = np.array([0., ahead[2], -ahead[1]])
        if up[1] < 0:
            up = -up
        # The hair stands up over the brow and streams back and down behind the head.
        long = (.085 + .085 * sin(pi * v ** .75) + .085 * v) * g.s * (1 + .09 * sin(37 * v) + .05 * sin(83 * v))
        lean = (8 + 118 * v ** 1.5) * pi / 180
        way = up * cos(lean) + ahead * sin(lean)
        tip = base + way * long + np.array([0., -.030 * g.s * v ** 3, 0.])
        q = base + (tip - base) * u ** .9
        # The two sides meet at the tips of the hair and at both ends of the crest.
        thick = .027 * g.s * sin(pi * min(1., u * 1.1 + .08)) ** .7 * (1 - u ** 3) * sin(pi * v) ** .35
        return q + np.array([side * thick, 0., 0.])
    for side in (-1, 1):
        start = len(g.p)
        g.patch(7, 30, lambda u, v, side=side: plume(u, v, side), red)
        outward(g, start, lambda q: np.array([middle[0], q[1], q[2]]))
