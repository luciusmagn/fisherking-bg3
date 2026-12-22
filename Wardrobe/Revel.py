"""The May Revel, cut from its concept sheet in art/Armour/May King.

A cream robe worked with fern scrolls, crossed left over right and open in a V
on the chest, its wide sleeves ending at the elbow. Its skirts part in front
over pleats of green and yellow that fall in points, and hang in waves over
three pleated tiers behind. A broad green sash bound with gilt cords, two long
embroidered stoles down the back, hawthorn in leaf and flower heaped on the
shoulders and across the back, one garland down the right front, and ribbons
in red, yellow and blue. Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np
from scipy.interpolate import CubicSpline

from model import unit, blue, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, ragged, couch, turnup

SHIFT, ROBE, PLEAT, GREEN, SASH, STOLE = linen, quilt, ivory, willow, suede, wine
LEAF, BLOSSOM, STEM = rose, petal, brown
RIBBONS = (red, orange, blue)
FERN, GILT = ink, cord


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


def axis(g):
    """Somewhere inside the wearer at the height of a point, for telling which side of a cloth faces out."""
    middle = .5 * (g.b.point(0, .5, 0)[2] + g.b.point(pi, .5, 0)[2])
    return lambda q: np.array([0., q[1], middle])


def fall(g, a, y, off=0., flare=.20, pleats=0, depth=0., lean=0., flute=0., count=0, phase=0.):
    """Where a skirt passes at angle a and height y.

    It hangs from the hips and opens like a bell towards the ground. Pleats
    are pressed in below the sash and deepen on the way down, and a full hem
    falls into flutes as well."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .005 + off)
    drop = max(0., 1 - y / b.y)
    swell = flare * drop ** 2.0
    fold = depth * cos(pleats * a + 1.7 * sin(3 * a) + lean * drop * 5) * min(1., drop * 3.2) if pleats else 0.
    if flute:
        fold += flute * sin(count * a + phase + .6 * sin(2 * a)) * min(1., drop * 1.7) ** 1.5
    p += g.s * np.array([(swell + fold) * sin(a), 0, -(swell * .82 + fold) * cos(a)])
    p[1] = y
    return p


def curl(end, way, size, turn, coils=1.35, steps=16):
    """A scroll that begins at `end` heading `way` and winds in on itself. turn is 1 to the left, -1 to the right."""
    way = np.asarray(way, float) / np.linalg.norm(way)
    side = np.array([-way[1], way[0]]) * turn
    centre = np.asarray(end, float) + side * size
    start = atan2(-side[1], -side[0])
    return [centre + size * (1 - .80 * (k / steps) ** .8) * np.array([cos(start + turn * 2 * pi * coils * k / steps), sin(start + turn * 2 * pi * coils * k / steps)]) for k in range(steps + 1)]


def scroll(g, face, at, tall, lean, mat, core, thick=.0030, sprays=3):
    """A running scroll in couched thread: a stem that winds up the panel and
    throws a curl to one side and then the other. `at` is its foot on the
    panel and tall its height in metres."""
    if g.level > 2:
        return
    wide, high = Drape.span(face)
    wide, high = wide / g.s, high / g.s

    def lay(points, radius):
        couch(g, face, [(at[0] + x * tall / wide, at[1] + y * tall / high) for x, y in points], radius, mat, core=core)

    def stem(t):
        return np.array([lean * .10 * sin(2 * pi * sprays * .5 * t), t])
    lay([stem(t) for t in np.linspace(0, 1, 8 * sprays + 1)], thick)
    if g.level > 1:
        return
    for k in range(sprays):
        t = (k + .35) / sprays
        turn = lean * (1 if k % 2 else -1)
        root = stem(t)
        twig = [root + np.array([-turn * .15, .10]) * j / 4 for j in range(5)]
        lay(twig + curl(twig[-1], twig[-1] - twig[-2], .30 / sprays, turn)[1:], thick * .9)
        if g.level == 0:
            for d in (.10, .22):
                leaf = stem(t + d / sprays)
                lay([leaf, leaf + np.array([turn * .09, .05]), leaf + np.array([turn * .13, .02])], thick * .6)


def sleeves(g):
    """Wide sleeves cut on the slant: they end at the elbow on top and hang
    open to the wrist below, in soft folds."""
    s = g.s
    for side in (-1, 1):
        cut = Drape.arm(g, side)
        g.sleeve(side, -.19, .30, ROBE, .014, None, .012, seam=ROBE)

        def bell(u, v):
            a = 2 * pi * u
            under = .5 - .5 * cos(a - pi)                       # 1 beneath the arm, 0 on top
            t = .27 + (.25 + .34 * under ** 1.3) * v
            folds = (.016 * sin(9 * a + 2 * v + side) + .007 * sin(17 * a - 2 * v)) * v ** 1.2
            wide = .020 + v ** 1.3 * (.010 + .135 * under) + folds * (.35 + .65 * under)
            q = cut.center(t) + cut.radial @ (cut.radius(min(t, .5), a) + s * wide * np.array([cos(a), sin(a)]))
            q[1] -= s * (.060 * under * v ** 1.6 + .010 * sin(5 * a) * v)
            return q
        outer = table(g, 40, 16, bell)
        rows, cols = outer.shape[0] - 1, outer.shape[1] - 1
        start = len(g.p)
        g.grid(cols, rows, lambda u, v: outer[round(v * rows), round(u * cols)], ROBE)
        outward(g, start, lambda q: cut.center(.4))
        # The lining shows inside the open cuff.

        def lining(u, v):
            q = outer[round(v * rows), round(u * cols)]
            a = 2 * pi * round(u * cols) / cols
            under = .5 - .5 * cos(a - pi)
            return q + (cut.center(.27 + (.25 + .34 * under ** 1.3) * round(v * rows) / rows) - q) * .035
        start = len(g.p)
        g.grid(cols, rows, lining, SHIFT)
        outward(g, start, lambda q: 2 * q - cut.center(.4))
        if g.level < 3:
            # A fern border is worked round the hem.
            face = sampler(outer, closed=True)
            core = lambda q, cut=cut: cut.center(.5)
            couch(g, face, [(u, .90 + .040 * sin(2 * pi * 9 * u)) for u in np.linspace(0, 1, 109)], .0026, FERN, core=core)
            couch(g, face, [(u, .975) for u in np.linspace(0, 1, 49)], .0021, GILT, core=core)


def bodice(g, neck):
    """The shift, open in a V at the throat, and the robe crossed over it left over right."""
    pt, s = g.b.point, g.s

    def folds(a, v):
        return (.0038 * sin(15 * a + v * 1.6) + .0022 * sin(26 * a - v)) * (1 - .6 * v)
    edge = neck.vee(lambda a: max(.972, neck.floor(a) + .004), .70, .56, 1.)
    start, first = len(g.p), len(g.f)
    shift = g.wrap(.035, .90, SHIFT, .006, hi=lambda a: edge(a) - .90, wave=folds, m=20, n=80)
    g.tucked = [(start, len(g.p))]
    neck.finish(start, first, SHIFT)
    if g.level < 3:
        # The shift is bound with a narrow worked band along the opening.
        couch(g, shift, [(u, .988) for u in np.linspace(.40, .60, 41)], .0022, GILT, core=axis(g))

    # Each front of the robe runs from the side of the neck to the far side of the waist.
    def front(t):
        return -.13 + .80 * max(0., (t - .31) / .675) ** 1.5

    def top(a):
        a = abs(near(a, 0))
        return .31 + .675 * min(1., ((a + .13) / .80)) ** (1 / 1.5) if a < .67 else .985

    def soft(a, v):
        return (.0060 * sin(17 * a + 1.2 * v) + .0034 * sin(31 * a - 2 * v)) * (.4 + .6 * (1 - v))
    g.wrap(.21, .45, ROBE, .017, hi=lambda a: top(a) - .45, wave=soft, n=80, m=26)
    for side in (1, -1):
        def band(u, v, side=side):
            t = (.30 if side > 0 else .50) + ((.985) - (.30 if side > 0 else .50)) * v
            a = side * (front(t) + .25 * u * (.55 + .45 * v))
            return pt(a, t, .0245 + .005 * (side > 0) + .0016 * sin(pi * u))
        face = slab(g, 3, 30, band, ROBE, .0024, flip=side < 0)
        if g.level < 3:
            couch(g, face, [(.5 + .32 * sin(2 * pi * 7 * v), v) for v in np.linspace(.02, .98, 57)], .0022, FERN, core=axis(g))
            for u in (.04, .96):
                couch(g, face, [(u, v) for v in np.linspace(0, 1, 25)], .0019, GILT, core=axis(g))


def sash(g):
    """A broad sash folded three times round the waist and bound with gilt cords."""
    start = len(g.p)
    for k in range(3):
        low = .122 + .070 * k

        def tilt(a, k=k):
            return .016 * sin(a + .6 + 2.2 * k)

        def crush(a, v, k=k):
            return .0060 * sin(pi * v) ** .6 + .0040 * sin(10 * v + 3 * sin(2 * a + k) + 4 * a)
        g.wrap(low, low + .098, SASH, .040 + .004 * k, hem=tilt, hi=tilt, wave=crush, n=64, m=7)
    g.band_range = (start, len(g.p))
    if g.level < 3:
        pt = g.b.point
        for k in range(2):
            # Two cords cross and recross all the way round.
            g.points(121, lambda u, k=k: pt(2 * pi * u - pi, .240 + (.082 if k else -.082) * sin(2 * pi * 5 * u), .0565 + .003 * cos(2 * pi * 5 * u + k * pi)), .0036, GILT)
        for a in (-.42, .0, .42):
            for turn in (-1, 1):
                ring = curl((0, 0), (turn * .7, .7), .020, turn, 1.3, 14)
                g.tube([pt(a + x / (.13 * g.s) * g.s, .240 + y / g.b.h * g.s, .0585) for x, y in ring], .0028, GILT, 4)


def skirts(g):
    """Everything that hangs from the sash, from the skin outwards."""
    b = g.b
    s = g.s
    core = axis(g)

    def top(a):
        return b.y + b.h * (.150 + .010 * sin(a + 1.1))

    def points(a, wide, deep, shift=0.):
        """A hem that hangs in handkerchief points."""
        return deep * abs(sin(wide * a + shift)) ** .7

    def band(cloth, hem, off, flare, pleats, depth, n, m, tall, span=(-pi, pi), flute=.016, count=11, phase=0.):
        """The foot of a pleated skirt. Nobody sees more of it than shows below the layer above."""
        def at(u, v):
            a = span[0] + (span[1] - span[0]) * u
            low = b.y * hem(a)
            return fall(g, a, low + b.y * tall * v, off, flare, pleats, depth, 0., flute, count, phase)
        face = table(g, n, m, at)
        sheet(g, face, cloth)
        # The hem has an under side, for whoever looks up from the ground.
        turnup(g, face, cloth, closed=span[1] - span[0] > 6.28)
        return sampler(face)

    # Three pleated tiers reach the ground: cream, yellow over it, cream again.
    band(SHIFT, lambda a: .070 + .008 * sin(5 * a), 0., .250, 44, .0095, 160, 5, .17, flute=.022, count=19)
    band(PLEAT, lambda a: .125 + .012 * sin(4 * a + .3) + .006 * sin(9 * a), .012, .262, 44, .0095, 160, 6, .22, flute=.028, count=17, phase=1.)
    band(SHIFT, lambda a: .190 + .014 * sin(4 * a + 1.1) + .007 * sin(11 * a), .024, .272, 44, .0095, 132, 7, .34, span=(.9, 2 * pi - .9), flute=.032, count=16, phase=2.)

    def cascade(cloth, a0, a1, tip, at_, rise, off, n, m, count, phase):
        """A fall of pleats that comes to a point and climbs away from it on either side in steps."""
        middle = (a0 + a1) / 2

        def hem(a):
            away = abs(near(a, at_)) / max(abs(a1 - at_), abs(a0 - at_))
            return tip + rise * away ** .8 + .012 * sin(7 * a + phase)

        def at(u, v):
            # Gathered under the sash, it spreads as it falls.
            a = middle + (a0 + (a1 - a0) * u - middle) * (.70 + .30 * (1 - v) ** .8)
            low = b.y * hem(a0 + (a1 - a0) * u)
            return fall(g, a, low + (top(a) - low) * v ** .9, off, .285, 44, .0085, .3, .030, count, phase)
        return slab(g, n, m, at, cloth, .0016, edges=())
    # Behind them in front hangs the plain pleated front of the skirt.
    def apron(u, v):
        a = -1.05 + 2.10 * u
        low = b.y * .20
        return fall(g, a, low + (top(a) - low) * v, .016, .268, 44, .0085)
    start = len(g.p)
    sheet(g, table(g, 64, 7, apron), PLEAT)
    outward(g, start, core)
    # Nobody should see daylight through the skirts: a plain lining hangs inside them all,
    # further in than the deepest fold of the pleats, or its back would show between them.
    def lining(u, v):
        a = 2 * pi * u - pi
        low = b.y * .090
        y = low + (top(a) - low) * v
        return fall(g, a, y, -.004 - .046 * min(1., 1.6 * max(0., 1 - y / b.y)) ** 2, .236)
    start = len(g.p)
    sheet(g, table(g, 48, 5, lining), SHIFT)
    outward(g, start, lambda q: 2 * q - core(q))
    # In front the green falls on the right and the yellow on the left, each in two lengths.
    cascade(GREEN, -.80, .10, .105, -.30, .20, .030, 44, 14, 21, .4)
    cascade(GREEN, -.70, -.06, .300, -.42, .16, .044, 30, 10, 23, 1.9)
    cascade(PLEAT, -.10, .95, .125, .36, .17, .030, 50, 14, 19, 2.6)
    cascade(PLEAT, .10, .80, .330, .30, .14, .044, 30, 10, 22, .9)

    # The skirts of the robe hang open at the front in two tiers, in deep soft
    # flutes, longest at the sides and behind. The left front comes nearer the
    # middle and its corner is rounded; a garland runs down the edge of the
    # right one.
    faces = {}

    def tier(length, lift, off, n, m, name, count):
        for side in (1, -1):
            start = .08 if side > 0 else .44

            def hem(a, side=side, start=start):
                front = abs(near(a, 0))
                corner = lift * exp(-((front - start) / .34) ** 2)
                return length + corner + .135 * blend(front, 1.5, 2.5) + .012 * sin(5 * a + side) + .008 * sin(11 * a)

            def at(u, v, side=side, start=start):
                edge = start + (.34 if side > 0 else .22) * (1 - v) ** 1.3          # the fronts part further towards the hem
                a = side * (edge + (pi - edge) * u)
                low = b.y * hem(side * (start + (pi - start) * u))
                # Where a flute swings out its hem hangs a little lower.
                swing = sin(count * a + 1.3 * side + .6 * sin(2 * a))
                y = low + (top(a) - low) * v ** .9 - b.y * .010 * swing * (1 - v) ** 3
                return fall(g, a, y, off + .006 * sin(9 * a + 2 * v) * (1 - v), .300, 0, 0., 0., .040, count, 1.3 * side)
            faces[name, side] = slab(g, n, m, (lambda u, v, at=at: at(1 - u, v)) if side < 0 else at, ROBE, .0018, edges=())
    tier(.19, .22, .052, 84, 8, 'long', 19)
    tier(.31, .26, .072, 84, 7, 'short', 17)
    if g.level < 3:
        # Fern croziers up the left front, and a worked border along every hem.
        scroll(g, faces['short', 1], (.085, .12), .40, 1, FERN, core, thick=.0058, sprays=3)
        scroll(g, faces['long', 1], (.075, .07), .24, -1, FERN, core, thick=.0050, sprays=2)
        if g.level < 2:
            for u, v in ((.06, .42), (.12, .60), (.05, .74)):
                q = faces['short', 1](u, v)
                bloom(g, q + unit(q - core(q)) * .010 * s, unit(q - core(q)), .022 * s, u * 40)
        for (name, side), face in faces.items():
            across = np.linspace(.03, .97, 161)
            couch(g, face, [(u, .075 + .028 * sin(2 * pi * 15 * u)) for u in across], .0026, FERN, core=core)
            couch(g, face, [(u, .020) for u in across[::2]], .0020, GILT, core=core)

    # Two stoles down the back, pointed at the shin and worked in gilt.
    for side in (1, -1):
        def stole(u, v, side=side):
            x = 2 * u - 1
            a = pi + side * .265 + .190 * x
            low = b.y * (.215 + .095 * abs(x) ** 1.3)
            return fall(g, a, low + (top(a) - low) * v, .072 + .003 * sin(6 * v), .315)
        face = slab(g, 10, 24, stole, STOLE, .0022, flip=False)
        if g.level < 3:
            scroll(g, face, (.5, .14), .56, side, GILT, core, thick=.0042, sprays=5)
            for u in (.06, .94):
                couch(g, face, [(u, v) for v in np.linspace(.10, 1, 21)], .0022, GILT, core=core)
            if g.level < 2:
                q = face(.5, .30)
                bloom(g, q + unit(q - core(q)) * .010 * s, unit(q - core(q)), .026 * s, .4)

    def skirt(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * .070
        return fall(g, a, low + (b.y + .205 * b.h - low) * v, .020, .270)
    g.skirt = skirt


def bloom(g, centre, out, size, turn):
    """A hawthorn flower: five round petals a little cupped, and a gold eye.

    Each petal is three triangles of its own, light enough to strew by the hundred."""
    right = unit(np.cross(out, [0, 1, 0]) + 1e-6)
    up = np.cross(right, out)
    first = len(g.f)
    for j in range(5):
        phase = turn + j * .4 * pi
        k = len(g.p)
        for radius, swing, lift in ((.14, 0., .10), (.62, -.50, .20), (1., -.27, .36), (1., .27, .36), (.62, .50, .20)):
            angle = phase + swing
            g.p.append(centre + size * radius * (cos(angle) * right + sin(angle) * up) + out * size * lift)
            g.uv.append(((BLOSSOM % 4 + .035 + .93 * (.44 + .03 * swing)) / 4, (BLOSSOM // 4 + .965 - .93 * (.40 + .08 * radius)) / 4))
        g.f.extend([(k, k + 1, k + 2), (k, k + 2, k + 3), (k, k + 3, k + 4)])
    if g.level < 2:
        k = len(g.p)
        for j in range(5):
            angle = turn + j * .4 * pi + .2 * pi
            g.p.append(centre + size * .15 * (cos(angle) * right + sin(angle) * up) + out * size * .13)
            g.uv.append(((gold % 4 + .035 + .93 * (.385 + .03 * cos(angle))) / 4, (gold // 4 + .965 - .93 * (.455 + .03 * sin(angle))) / 4))
        g.p.append(centre + out * size * .27)
        g.uv.append(((gold % 4 + .035 + .93 * .385) / 4, (gold // 4 + .965 - .93 * .455) / 4))
        g.f.extend([(k + j, k + (j + 1) % 5, k + 5) for j in range(5)])
    # Every face looks the way the flower does.
    for index in range(first, len(g.f)):
        i, j, k = g.f[index]
        if np.cross(g.p[j] - g.p[i], g.p[k] - g.p[i]) @ out < 0:
            g.f[index] = (i, k, j)


def sprig(g, centre, out, along, size, both=True, light=False):
    """One hawthorn leaf, folded along its rib. A light one is flat and has six corners."""
    across = unit(np.cross(out, along))

    def blade(u, v):
        x = 2 * u - 1
        return centre + along * size * v + across * size * .36 * x * sin(pi * (.08 + .88 * v)) ** .6 + out * size * (.04 + .10 * abs(x) * sin(pi * v))
    for under in ((0, 1) if both else (0,)):
        start = len(g.p)
        g.grid(1 if light else 2, 2 if light else 3, lambda u, v: blade(u, v) - out * .0007 * g.s * under, LEAF, False, (.3, .1, .3, .6))
        outward(g, start, (lambda q: q + out) if under else (lambda q: q - out))


def strew(g, at, lean, count, rng, flowers=.62, big=1., where=None):
    """Scatter flowers and leaves over a surface given as at(u, v) with its outward lean(u, v)."""
    side = max(1, round(sqrt(count)))
    for k in range(side * side):
        u, v = (k % side + rng.uniform(.1, .9)) / side, (k // side + rng.uniform(.1, .9)) / side
        if where is not None and rng.uniform() > where(u, v):
            continue
        p, o = at(u, v), unit(lean(u, v))
        o = unit(o + rng.normal(0, .22, 3))
        lift = rng.uniform(.010, .026) * g.s
        if rng.uniform() < flowers:
            bloom(g, p + o * lift, o, rng.uniform(.021, .030) * g.s * big, rng.uniform(0, 2 * pi))
        elif g.level < 3:
            sprig(g, p + o * lift * .4, o, unit(np.cross(o, rng.normal(0, 1, 3))), rng.uniform(.040, .058) * g.s * big, both=g.level < 2)


def mantle(g, env):
    """Hawthorn in leaf and flower heaped on the shoulders and across the top of the back.

    The leaves are a shell that bridges the back and the tops of the arms and
    rests on the robe. It is open in front: an end comes down over each
    collar bone and stops short of the opening of the robe."""
    b, s, r = g.b, g.s, g.b.r
    centre = np.array([0., b.y + .79 * b.h, .5 * (b.point(0, .79, 0)[2] + b.point(pi, .79, 0)[2])])
    y = r.pos[:, 1]
    chest = np.isin(r.major, ['Spine2_M', 'Chest_M', 'Neck_M', 'Scapula_L', 'Scapula_R']) & (y > b.y + .50 * b.h) & (y < b.y + b.h)
    cloud = [r.pos[chest]]
    for side in (1, -1):
        cut = Drape.arm(g, side)
        upper = np.char.startswith(r.major, 'Shoulder_' + ('L' if side > 0 else 'R'))
        along = (r.pos - cut.sh) @ unit(cut.wr - cut.sh) / np.linalg.norm(cut.wr - cut.sh)
        cloud.append(r.pos[upper & (along < .50)])
    planes = Drape.hull(np.vstack(cloud).astype(float))
    # Angles run from the front of the right shoulder round the back to the front of the left.
    turn = np.radians([-338, -320, -300, -270, -240, -210, -180, -150, -120, -90, -60, -40, -22])
    low = CubicSpline(turn, np.radians([8, -22, -30, -16, -34, -42, -44, -42, -34, -16, -30, -22, 8]))
    high = CubicSpline(turn, np.radians([20, 30, 38, 43, 40, 37, 36, 37, 40, 43, 38, 30, 20]))
    n, m = 90, 12

    def design(u, v):
        a = radians(-338 + 316 * u)
        lift = float(high(a) + (low(a) - high(a)) * v)
        ray = np.array([cos(lift) * sin(a), sin(lift), -cos(lift) * cos(a)])
        return centre + ray * (Drape.reach(planes, centre, ray) + s * (.014 + .022 * sin(pi * (.05 + .85 * v)) ** .6))
    shell = np.array([[design(i / n, j / m) for i in range(n + 1)] for j in range(m + 1)])
    shell = Drape.settle(shell, env, .010 * s, rounds=6)
    at = sampler(shell)
    out = Drape.normals(shell, smooth=2)
    if (out * (shell - centre)).sum() < 0:
        out = -out
    lean = sampler(out)
    a, c = max(24, round(70 * g.rate)), max(4, round(10 * g.rate))
    start = len(g.p)
    g.grid(a, c, lambda u, v: at(u, v), LEAF)
    outward(g, start, lambda q: centre)
    start = len(g.p)
    g.grid(a, 2, lambda u, w: env.clear([at(u, 1.) + unit(centre * [1, 0, 1] - at(u, 1.) * [1, 0, 1]) * .035 * s * w], .004 * s)[0] if w else at(u, 1.), LEAF, False, (0, .88, 1, .12))
    outward(g, start, lambda q: q + np.array([0, 1., 0]))
    rng = np.random.default_rng(5)
    if g.level < 4:
        # Leaves lie all over it like shingles, their tips outward and down.
        count = (169, 121, 64, 16)[g.level]
        side = max(1, round(sqrt(count)))
        for k in range(side * side):
            u, v = (k % side + rng.uniform(.1, .9)) / side, (k // side + rng.uniform(.1, .9)) / side
            p, o = at(u, v), unit(lean(u, v))
            down = unit(at(u, min(1., v + .08)) - at(u, max(0., v - .08)) + rng.normal(0, .012, 3))
            sprig(g, p + o * rng.uniform(.008, .020) * s, unit(o + down * .25 + rng.normal(0, .25, 3)), unit(down + np.cross(o, down) * rng.uniform(-.9, .9)), rng.uniform(.044, .060) * s, both=g.level < 2, light=True)
        strew(g, at, lean, (225, 144, 81, 36)[g.level], rng, flowers=1., big=1.08)
    # Leaves stand out past the rim all the way round.
    if g.level < 3:
        for k in range(84 if g.level < 2 else 36):
            u = (k + rng.uniform(.2, .8)) / (84 if g.level < 2 else 36)
            rim, o = at(u, 1.), unit(lean(u, .96))
            down = unit(at(u, 1.) - at(u, .86))
            sprig(g, rim - down * .006 * s + o * .006 * s, o, unit(down + rng.normal(0, .3, 3)), rng.uniform(.040, .054) * s)
    return at, lean


def garland(g, path, lean, rng, pitch=.028):
    """Leaves and flowers strung along a line. path(t) gives the line and lean(t) its outward side."""
    points = [path(t) for t in np.linspace(0, 1, 40)]
    length = float(sum(np.linalg.norm(q - p) for p, q in zip(points, points[1:])))
    g.tube(points, .0042, STEM, 4)
    count = max(3, round(length / (pitch * g.s) * (1., 1., .6, .35, 0)[g.level]))
    for k in range(count if g.level < 4 else 0):
        t = (k + rng.uniform(.25, .75)) / count
        p, o = path(t), unit(lean(t))
        along = unit(path(min(1., t + .02)) - path(max(0., t - .02)))
        side = unit(np.cross(o, along)) * (1 if k % 2 else -1)
        if k % 4 != 3:
            bloom(g, p + (o * .016 + side * rng.uniform(.006, .030)) * g.s, unit(o + side * .5 + rng.normal(0, .15, 3)), rng.uniform(.024, .033) * g.s, rng.uniform(0, 6))
        if g.level < 3:
            sprig(g, p + o * .005 * g.s, unit(o + side * .3), unit(side + along * rng.uniform(-.6, .6)), rng.uniform(.038, .052) * g.s, both=g.level < 2)


def ribbon(g, path, lean, cloth, wide=.021, rng=None):
    """A silk ribbon that turns as it falls. path(t) is its middle line, lean(t) the way it faces."""
    turn0, turns = rng.uniform(0, 6), rng.uniform(.6, 1.6)

    def at(u, v):
        x = 2 * u - 1
        along = unit(path(min(1., v + .01)) - path(max(0., v - .01)))
        o = unit(lean(v))
        side = unit(np.cross(o, along))
        twist = turn0 + turns * 2 * pi * v
        across = cos(twist) * side + sin(twist) * o * .9
        sway = side * .014 * g.s * sin(11 * v + turn0) * v + o * .008 * g.s * sin(8 * v + 2 * turn0) * v
        return path(v) + sway + across * x * wide * g.s * .5 + o * .004 * g.s * sin(7 * v + turn0)
    slab(g, 2, 46, at, cloth, .0009, edges=())


def trimmings(g, at, lean):
    """What comes down from the mantle: one garland down the right front of
    the robe and another along the hem of the left sleeve, ribbons from both
    shoulders, and a garland down the outer edge of each stole."""
    b, s, pt = g.b, g.s, g.b.point
    rng = np.random.default_rng(9)

    def top(a):
        return b.y + b.h * (.150 + .010 * sin(a + 1.1))

    def out(q):
        return unit(q - np.array([0, q[1], pt(0, .3, 0)[2] * .2]))

    def line(t):
        if t < .40:
            w = t / .40
            return pt(-(.44 - .06 * w), .72 - .56 * w, .064 + .012 * sin(pi * w))
        w = (t - .40) / .60
        a = -(.44 + .13 * w + .03 * sin(5 * w))
        return fall(g, a, b.y + b.h * .16 - (b.y + b.h * .16 - b.y * .40) * w, .086, .310)
    garland(g, line, lambda t: out(line(t)), rng)

    # On the right the ribbons hang straight from under the flowers. On the
    # left they start at the cup and are carried out towards the hip.
    hangs = [(-1, .58, red, .46, .05), (-1, .51, orange, .30, .0), (-1, .65, blue, .38, .04), (-1, .72, orange, .52, .08),
             (1, .30, blue, .46, .50), (1, .34, red, .34, .72), (1, .26, orange, .52, .36), (1, .38, orange, .40, .95)]
    for k, (side, a0, cloth, reach, sweep) in enumerate(hangs):
        def fallen(t, side=side, a0=a0, reach=reach, sweep=sweep, k=k):
            if t < .30:
                w = t / .30
                return pt(side * (a0 - .03 * w), .735 - .575 * w, .064 + .003 * k + .010 * sin(pi * w))
            w = (t - .30) / .70
            a = side * (a0 - .03 + sweep * w ** 1.2 + .07 * sin(6 * w + k) * w)
            return fall(g, a, b.y + b.h * .16 - (b.y + b.h * .16 - b.y * reach) * w, .092 + .004 * k + (.035 + .05 * sweep) * sin(5 * w + k) * w, .33)
        ribbon(g, fallen, lambda t, fallen=fallen: out(fallen(t)), cloth, rng=rng)
    # A garland down the outer edge of each stole.
    for side in (1, -1):
        def edge(t, side=side):
            a = pi + side * (.52 + .03 * sin(6 * t))
            return fall(g, a, top(a) - (top(a) - b.y * .30) * t, .088, .330)
        garland(g, edge, lambda t, edge=edge: unit(edge(t) - np.array([0, edge(t)[1], 0])), rng)


def cuffs(g):
    """Blossom along the hem of the left sleeve, behind and below the arm."""
    if g.level > 2:
        return
    rng = np.random.default_rng(21)
    cut = Drape.arm(g, 1)

    def hem(t):
        a = pi * (.55 + .9 * t)
        under = .5 - .5 * cos(a - pi)
        q = cut.center(.58) + cut.radial @ (cut.radius(.5, a) + g.s * (.070 + .085 * under) * np.array([cos(a), sin(a)]))
        q[1] -= g.s * .110 * under
        return q
    garland(g, hem, lambda t: unit(hem(t) - cut.center(.58)), rng, pitch=.034)


def tresses(g):
    """Ribbons tied at the nape that fall down the back to the hips."""
    b, s = g.b, g.s
    rng = np.random.default_rng(13)

    def strip(u, v):
        x = (2 * u - 1) * b.width * .42
        y = b.y + b.h * (-.30 + 1.23 * v)
        z = b.point(pi, max(-.24, min((y - b.y) / b.h, .9)), .050)[2] + .08 * s * max(0., 1 - y / b.y) ** 1.7 * 3
        q = np.array([x, y, z])
        ix, iy = 105 + q[0] / (.004 * s), q[1] / (.009 * s)
        k, l = int(ix), int(iy)
        if 0 <= k < 209 and 0 <= l < 209:
            a, c = g.drape[k, l:l + 2]
            e, d = g.drape[k + 1, l:l + 2]
            depth = (a + (ix - k) * (e - a)) * (1 - iy + l) + (c + (ix - k) * (d - c)) * (iy - l)
            gap = depth - q[2]
            q[2] += .5 * (gap + sqrt(gap * gap + (.010 * s) ** 2))
        return q
    g.mantle = strip
    for k, cloth in enumerate((RIBBONS[0], RIBBONS[1], RIBBONS[2], RIBBONS[1], RIBBONS[0])):
        low = (.02, -.10, .10, -.04, .14)[k]

        def fallen(t, k=k, low=low):
            v = 1 - (1 - low) * t
            return strip(.5 + (k - 2) * .13 + .10 * sin(7 * t + k * 1.9) * t, v) + np.array([0, 0, (.004 + .003 * k) * s])
        ribbon(g, fallen, lambda t: np.array([0, 0, 1.]), cloth, rng=rng)


def bracelet(g):
    """A living vine wound round the left forearm."""
    if g.level > 2:
        return
    for k in range(3):
        g.tube([on_arm(g, 1, .66 + .31 * t, 2 * pi * (2.6 * t + k / 3), .0045 + .0015 * sin(9 * t + k)) for t in np.linspace(0, 1, 44)], .0026, STEM, 4)
    cut = Drape.arm(g, 1)
    for k in range(5):
        t = .68 + .06 * k
        angle = 2 * pi * (2.6 * (t - .66) / .31) + 1.
        root = on_arm(g, 1, t, angle, .006)
        sprig(g, root, unit(root - cut.center(t)), unit(cut.wr - cut.sh) * (1 if k % 2 else -1), .030 * g.s)


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        bodice(g, neck)
        sash(g)
        bracelet(g)
    fitted = len(g.p)
    env = Envelope(g.b)
    env.lay(g, 0, fitted)
    with group(g, 1):
        skirts(g)
    g.support()
    with group(g, 2):
        tresses(g)
    with group(g, 3):
        at, lean = mantle(g, env)
        cuffs(g)
    with group(g, 1):
        trimmings(g, at, lean)
    with group(g, 0):
        # The cup is pinned high on the left breast, under the flowers.
        if g.level < 3:
            from Insignia import brooch
            pin = len(g.p)
            brooch(g, .40, .735, .062, gold, 1.6)
            g.pin = (pin, len(g.p))


def trousers(g, leg):
    """Plain cream linen to the ankle. Little of it shows under the skirts."""
    leg.cloth(ivory, lambda angle, y, side: .009 + .003 * sin(31 * leg.t(y) + 2 * angle) * blend(y, leg.hem, leg.knee * .4), 32, 40, 12)


def shoes(g, foot):
    """Soft green shoes to the ankle with a narrow toe, worked with a gilt vine
    and a few hawthorn flowers."""
    s, leg = g.s, foot.leg
    CLOTH, SOLE, VINE = willow, belt, cord
    long = foot.long + .030 * s
    back = foot.back + .010 * s
    thick = .010 * s
    ax, az = foot.x, foot.z
    top = foot.ankle + .030 * s
    for side in foot.sides():
        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.74 + .26 * blend(f, .10, .58) - .38 * blend(f, .70, 1.) ** 1.4) + .006 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .80
            lift = .012 * s * blend(f, .80, 1.) ** 2
            return np.array([side * (.5 * (inner + outer) + half * spread), lift, back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0025 * s)
            q[1] += thick
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + (.022 + .008 * blend(f, .6, .2)) * s
            return q

        def girth(u):
            q, f = plan(u)
            pull = .30 + .22 * blend(f, .40, .95)
            q[0] += (side * ax - q[0]) * pull
            q[2] += (az - .026 * s - q[2]) * pull * .80
            reach = max(0., min(1., (back - q[2]) / foot.long))
            q[1] = max(thick + .038 * s, foot.section(reach)[2] * (.70 + .30 * blend(f, .25, .85)) + .010 * s)
            return q

        def collar(u, side=side):
            turn = 2 * pi * u
            # Round the ankle the same way as round the sole: heel behind, outside out.
            return leg.at(side, pi - turn, top + .010 * s * cos(turn), .0105)
        upper = Drape.through([welt, wall, girth, collar])
        g.patch(44, 18, upper, CLOTH, side > 0)

        def sole(u, v):
            q, f = plan(u, .0025 * s)
            q[1] = (q[1] + thick) * v - .001 * (1 - v)
            return q
        g.patch(44, 2, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            middle = np.array([side * ax, q[1], back - .5 * long])
            return q + (middle - q) * v
        g.patch(44, 3, tread, SOLE, side < 0)
        # A stocking of the same cloth closes the top, for when no trousers reach it.
        g.patch(32, 3, lambda u, v, side=side: leg.at(side, 2 * pi * u, top + (.010 * cos(2 * pi * u + pi) + .030 * v) * s, .0095), CLOTH, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0026, VINE)
            g.ring(lambda u, v: collar(u), 0, .0024, VINE)
            # The vine climbs from the toe and parts round the instep.
            for way in (-1, 1):
                g.tube([upper(.5 + way * (.02 + .16 * t ** 1.3) + .012 * sin(9 * t), .22 + .58 * t) + [0, .0016 * s, 0] for t in np.linspace(0, 1, 22)], .0021, VINE, 4)
            if g.level < 2:
                rng = np.random.default_rng(3 + side)
                for u, v in ((.47, .42), (.55, .60), (.36, .70)):
                    p = upper(u, v)
                    away = unit(p - np.array([side * ax, p[1] - .03 * s, az - .03 * s]))
                    bloom(g, p + away * .004 * s, away, .016 * s, rng.uniform(0, 6))


def head(g, at):
    """A crown of hawthorn in leaf and flower, tied behind with a bow whose ribbons fall to the nape."""
    rng = np.random.default_rng(17)

    def ring(a, d, add=.005):
        return at(a, d, add)
    middle = (at(0, 0, 0) + at(pi, 0, 0)) / 2

    def away(q):
        return unit(q - np.array([middle[0], q[1], middle[2]]))
    if g.level > 2:
        g.patch(40, 2, lambda u, v: ring(2 * pi * u - pi, (v - .5) * .026, .010), rose)
    for k in range(2):
        g.points(97, lambda t: ring(2 * pi * t, .008 * sin(2 * pi * 7 * t + k * pi), .008 + .004 * cos(2 * pi * 7 * t + k * pi)), .0042, brown)
    count = (30, 22, 14, 0, 0)[g.level]
    for i in range(count):
        a = 2 * pi * (i + rng.uniform(.2, .8)) / count
        p = ring(a, rng.uniform(-.004, .020), .016)
        o = unit(away(p) + [0, rng.uniform(.1, .6), 0])
        sprig(g, p, o, unit(np.cross(o, [0, 1, 0]) * (1 if i % 2 else -1) + [0, rng.uniform(.2, .8), 0]), rng.uniform(.034, .046) * g.s)
    count = (20, 14, 9, 6, 4)[g.level]
    for i in range(count):
        a = 2 * pi * (i + rng.uniform(.3, .7)) / count
        p = ring(a, .004 + .016 * (i % 2) + rng.uniform(-.004, .004), .022 + .006 * (i % 3))
        bloom(g, p, unit(away(p) + [0, .25 + .3 * (i % 2), 0]), rng.uniform(.022, .030) * g.s, rng.uniform(0, 6))
    if g.level > 2:
        return
    # The bow sits at the back of the head.
    knot = ring(pi, -.004, .016)
    back = away(knot)
    side = unit(np.cross([0, 1, 0], back))
    g.bead(knot + back * .004 * g.s, (.009, .010, .007), orange)
    for way in (-1, 1):
        def loop(u, v, way=way):
            turn = 2 * pi * v
            return knot + g.s * (side * way * (.026 * (1 - cos(turn)) * .5 + .004) + np.array([0, .016 * sin(turn), 0]) + back * (.006 + .010 * sin(turn / 2)) + np.array([0, 1, 0]) * (u - .5) * .014)
        for under in (0, 1):
            start = len(g.p)
            g.patch(2, 14, lambda u, v: loop(u, v) - back * .0008 * g.s * under, orange)
            outward(g, start, (lambda q: q + back) if under else (lambda q: q - back))
    for k, cloth in enumerate((red, orange, blue, orange, red)):
        long = (.15, .19, .13, .17, .12)[k]

        def tail(u, v, k=k, long=long):
            x = 2 * u - 1
            sway = .012 * sin(9 * v + k * 1.7) * v
            return knot + g.s * (side * ((k - 2) * .011 + sway + x * .0085 * cos(3 * v + k)) + np.array([0, -long * v, 0]) + back * (.008 + .016 * v + .004 * k + x * .006 * sin(3 * v + k)))
        slab(g, 2, 16, tail, cloth, .0009, edges=())
