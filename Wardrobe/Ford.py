"""The Fordkeeper, cut from its concept sheet in art/Armour/Wayfarer.

A linen shirt with a low standing collar, open at the throat, the sleeves
rolled above the elbow. Over it a jerkin of russet leather: a plain yoke that
crosses from the left shoulder to the right collar bone, broad plates under it
on the left, and on the right long leaves of leather that sweep from the middle
to the side, each lapping the one below, where a thong laces them to the back.
The back is leaved from the spine to both sides. A belt, a few leaves hanging
from it over the left hip, and a short quilted skirt in split panels. A long
rag of rust red hangs in front over the skirt, worked with the red wound, and
another behind from under its hem. A shawl of teal felt lined with orange lies
round the neck, is pinned on the right collar bone and hangs down the back to
a point by the right knee, a kingfisher worked on it. Left and right are the
wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np
from scipy.interpolate import CubicSpline

from model import unit, blue, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, ragged, couch, blanket

SHIRT, HIDE, RUSSET, UNDER, QUILT = linen, brown, suede, belt, quilt
SASH, VEIN, THONG = red, wine, cord
WOOL, LINING, GAUZE, GILT, TEAL = blue, orange, rose, ivory, willow
WING, THROAT = ink, petal

# Where the leaves of the jerkin are rooted, as heights on the torso, from the top one down.
ROOTS = (.745, .662, .579, .496)
SEAM = -.035
LACE = (-1.27, -1.56)


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


def axis(g):
    """Somewhere inside the wearer at the height of a point, for telling which side of a cloth faces out."""
    middle = .5 * (g.b.point(0, .5, 0)[2] + g.b.point(pi, .5, 0)[2])
    return lambda q: np.array([0., q[1], middle])


def ease(g):
    """Ease over the shoulders what has been drawn so far, as the tailor does to a finished garment.

    The tailor lifts whatever lies below the top layer along with it. A piece
    that stands off the body, drawn before this, would hide from that easing
    the sleeve beneath it; when the arm turns and the piece no longer covers
    the place, the skin comes through. So the close layers are eased first and
    such pieces are laid on them afterwards."""
    import Yoke
    points = np.asarray(g.p, dtype=np.float32)
    faces = np.asarray(g.f, dtype=np.int32)
    Yoke.adjust(g.b, points, faces, g.level)
    if g.level:
        Yoke.ease(g.b, points, faces, slice(0, 0), g.level)
    g.p[:] = list(points.astype(float))


def yoke_low(a):
    """The lower edge of the yoke: from the right collar bone down across the chest to the left side."""
    return .758 - .128 * a


def yoke_neck(a):
    """The neck edge of the jerkin: from the pin on the right collar bone up to the left side of the neck."""
    return .805 + .150 * min(1., max(0., (a + .36) / .91))


def sleeves(g):
    """Linen sleeves pushed up above the elbow into a thick roll, a seam run down each in dark thread."""
    s = g.s
    for side in (-1, 1):
        cut = Drape.arm(g, side)
        cloth = g.sleeve(side, -.19, .52, SHIRT, .013, None, .020, seam=THONG)

        def roll(u, v, side=side, cut=cut, cloth=cloth):
            a = 2 * pi * u
            turn = 2 * pi * v
            middle = .488 + .010 * cos(a + side * .9) + .007 * sin(3 * a + side)
            high = .0125 * (1 + .20 * sin(3 * a + 2 * side) + .12 * sin(8 * a + 1))
            t = middle + .040 * cos(turn) * (1 + .14 * sin(2 * a + 1.3))
            base = cloth(u, min((t + .19) / .71, 1.)) + cut.center(max(t, .52)) - cut.center(.52)
            out = unit(base - cut.center(t))
            crease = .0018 * sin(5 * a + 4 * turn) + .0010 * sin(13 * a - 3 * turn)
            return base + out * s * (high * (1.02 + sin(turn)) + crease)
        start = len(g.p)
        g.grid(max(8, round(32 * g.rate)), max(5, round(12 * g.rate)), roll, SHIRT)
        outward(g, start, lambda q, cut=cut: cut.center(.49))


def shirt(g, neck):
    """What shows of the shirt: the top of it, and a low collar that stands
    round the neck with its ends apart at the throat."""
    pt, s = g.b.point, g.s

    def folds(a, v):
        return (.0040 * sin(11 * a + v * 1.6) + .0024 * sin(23 * a - 2 * v)) * (1 - .55 * v)

    edge = neck.vee(lambda a: max(1.008 + .030 * (.5 - .5 * cos(a)), neck.floor(a) + .004), .855, .36, .9)
    start, first = len(g.p), len(g.f)
    g.wrap(.56, .90, SHIRT, .007, hi=lambda a: edge(a) - .90, wave=folds, m=12, n=72)
    neck.finish(start, first, SHIRT)
    for side in (-1, 1):
        def stand(u, v, side=side):
            a = side * (.085 + 2.30 * u)
            lift = .014 * min(1., u / .10) ** .55 * (1 - .30 * blend(u, .55, 1.))
            lean = .0068 + .003 * v ** 1.4 + .010 * v * exp(-(u / .14) ** 2)
            return pt(a, edge(a) - .004 + lift * v / (g.b.h / s), lean)
        face = slab(g, 22, 3, stand, SHIRT, .0026, flip=side < 0, edges=(0, 3))
        if g.level < 2:
            # A running stitch in dark thread just inside the edge.
            g.stitch(lambda x, v: face(x, v) + unit(face(x, v) - np.array([0., face(x, v)[1], 0.])) * .0012 * s, .78, 26, THONG, .03, .97, .0011)
    return edge


def leaf(g, rib, half, off, mat, n=14, m=5, place=None, thick=.0030, lift=.0050, sag=.22, vein=UNDER, broad=.17):
    """A long leaf of leather, like a feather: broad at the root, drawn to a point.

    rib(u) is its midrib from root to point, as an angle round the wearer and
    a height on the torso; half is its half breadth in metres on the human
    pattern, measured square to the rib. The lower edge stands off the body so
    that it lies on the leaf below. place(a, t, off) says where a point is; by
    default it is on the trunk."""
    pt, s = g.b.point, g.s
    place = place or (lambda a, t, off: pt(a, t, off))
    round_, tall = .165 * s, g.b.h

    def at(u, v):
        w = 2 * v - 1
        a, t = rib(u)
        ahead, back = np.array(rib(min(u + .02, 1.))), np.array(rib(max(u - .02, 0.)))
        along = (ahead - back) * [round_, tall]
        along /= np.linalg.norm(along)
        across = np.array([-along[1], along[0]])
        if across[1] < 0 or (abs(across[1]) < .2 and across[0] < 0):
            across = -across
        wide = half * s * sin(pi * (broad + (1 - broad) * u)) ** .72
        aside = across * wide * (w - sag * (1 - w * w))
        return place(a + aside[0] / round_, t + aside[1] / tall, off + lift * (1 - w) / 2 * (.35 + .65 * u) + .0018 * (1 - w * w))
    # Whichever way the rib runs, the face must look outwards.
    ahead, back = np.array(rib(.52)), np.array(rib(.48))
    run = (ahead - back) * [round_, tall]
    across = np.array([-run[1], run[0]])
    if across[1] < 0 or (abs(across[1]) < .2 * np.linalg.norm(across) and across[0] < 0):
        across = -across
    face = slab(g, n, m, at, mat, thick, flip=run[0] * across[1] - run[1] * across[0] < 0)
    if g.level < 2 and vein is not None:
        out = lambda q: np.array([0., q[1], 0.])
        couch(g, face, [(u, .46 + .05 * sin(pi * u)) for u in np.linspace(.03, .95, 12)], .0014, vein, core=out, sides=3)
    return face


def jerkin(g, edge):
    """The leather: a dark shell under everything, then the yoke, plates and leaves upon it."""
    pt, s = g.b.point, g.s
    core = axis(g)

    def top(a):
        a = near(a, 0)
        if -.36 <= a <= .62:
            high = yoke_neck(a) - .020
        elif a < -.36:
            high = .785 + .13 * blend(-a, .36, 1.5)
        else:
            high = .93
        return min(high, edge(a) - .030, .93)
    g.wrap(.215, .90, UNDER, .0105, hi=lambda a: top(a) - .90, n=72, m=22)

    # The left front below the yoke: two broad plates, the upper lapping the lower.
    for k, (low, high, off, mat) in enumerate(((lambda a: .292, lambda a: yoke_low(a) - .125, .0180, HIDE),
                                              (lambda a: yoke_low(a) - .168, lambda a: yoke_low(a) + .030, .0245, RUSSET))):
        def plate(u, v, low=low, high=high, off=off, k=k):
            a = SEAM + .012 + (1.50 - SEAM - .012) * u
            bottom, crest = low(a), high(a)
            t = bottom + (crest - bottom) * v
            return pt(a, t, off + .0050 * (1 - v) ** 2 * k + .0016 * sin(7 * a + 5 * v))
        slab(g, 30, 9, plate, mat, .0030, edges=(0, 2) if k else (0,))

    # The yoke: one smooth piece from the right collar bone over the left of the chest to the shoulder.
    def yoke(u, v):
        a = -.36 + 1.86 * u
        bottom = yoke_low(a)
        crest = yoke_neck(a) if a < .55 else .955 + (edge(a) - .014 - .955) * blend(a, .55, .95)
        # Towards the point of the shoulder it stops at the seam, where the sleeve is set in.
        crest += (.915 - crest) * blend(a, .95, 1.30)
        t = bottom + (crest - bottom) * v
        return pt(a, t, .0300 + .0040 * (1 - v) ** 2 + .0014 * sin(5 * a + 3 * v))
    face = slab(g, 40, 10, yoke, HIDE, .0034, edges=(2, 3))
    if g.level < 3:
        # Its neck edge is rolled, and both edges are sewn down.
        g.points(40, lambda x: face(.49 * x, 1.) + unit(face(.49 * x, 1.) - core(face(.49 * x, 1.))) * .0020 * s, .0034, HIDE)
        g.stitch(lambda x, v: face(x, v) + unit(face(x, v) - core(face(x, v))) * .0014 * s, .07, 44, THONG, .03, .97, .0012)
        g.stitch(lambda x, v: face(x, v) + unit(face(x, v) - core(face(x, v))) * .0014 * s, .93, 22, THONG, .03, .47, .0012)

    # The right of the chest above the leaves, mostly under the shawl.
    def breast(u, v):
        a = -1.50 + 1.14 * u
        return pt(a, .770 + (top(a) + .006 - .770) * v, .0170)
    slab(g, 18, 5, breast, HIDE, .0028, edges=())

    # The leaves of the right front, rooted on the middle seam and laced at the side.
    faces = []
    for j, height in list(enumerate(ROOTS))[::-1]:
        faces.append(leaf(g, lambda u, height=height: (SEAM + (LACE[0] + .02 - SEAM) * u, height - .150 * u ** 1.55), .050, .0180 + .0008 * j, RUSSET if j % 2 else HIDE, 16, 5))
    # The back is leaved from the spine to both sides, and plain above.
    for way in (-1, 1):
        for j, height in list(enumerate(ROOTS))[::-1]:
            reach = pi + LACE[1] - .02 if way > 0 else 1.62
            leaf(g, lambda u, height=height, way=way, reach=reach: (pi + way * reach * u, height - .150 * u ** 1.55), .050, .0180 + .0008 * j, HIDE if j % 2 else RUSSET, 16, 5)
    g.wrap(.760, .93, HIDE, .0200, span=(1.46, 2 * pi - 1.46), hi=lambda a: min(top(a) + .004, .93) - .93, n=40, m=5)
    if g.level < 3:
        # The seams down the middle before and behind.
        g.points(36, lambda x: pt(SEAM, .40 + .36 * x, .0262), .0030, UNDER)
        g.points(36, lambda x: pt(pi, .40 + .41 * x, .0262), .0030, UNDER)

    # The belt.
    def girdle(a, v):
        return .0020 * sin(pi * v) + .0010 * sin(9 * a)
    band = g.wrap(.226, .300, UNDER, .0330, wave=girdle, n=72, m=3)
    if g.level < 2:
        for v in (.17, .83):
            g.stitch(lambda x, w: band(x, w) + unit(band(x, w) - core(band(x, w))) * .0012 * s, v, 96, THONG, .0, 1., .0012)

    # A thong laces the leaves of the front to those of the back down the right side.
    if g.level < 3:
        rungs = [h - .132 for h in ROOTS] + [ROOTS[-1] - .185]
        eyes = [[pt(a, t - .004 * k, .0265) for t in rungs] for k, a in enumerate((LACE[0] + .06, LACE[1] - .06))]
        for k in (0, 1):
            for q in eyes[k]:
                away = unit(q - core(q))
                across = unit(np.cross(away, [0, 1., 0]))
                up = np.cross(across, away)
                g.tube([q + (across * cos(w) + up * sin(w)) * .0062 * s for w in np.linspace(0, 2 * pi, 11)], .0020, UNDER, 4)
        path = []
        for j in range(len(rungs)):
            first, second = (eyes[0][j], eyes[1][j]) if j % 2 == 0 else (eyes[1][j], eyes[0][j])
            path += [first, (first + second) / 2 + unit((first + second) / 2 - core((first + second) / 2)) * .004 * s, second]
        g.tube(path, .0026, THONG, 5)
        g.lace = path[-1]

    # A cap of the same leather covers the head of the left sleeve. It is cut
    # round the arm and then laid down on the shoulder: left where the arm's
    # pattern puts it, it would stand a hand above the skin near the joint and
    # hide from the easing of the shoulders what lies under it.
    def cap(u, v):
        x = 2 * u - 1
        angle = .15 + x * 1.50
        t = -.085 + (.200 - .055 * abs(x) ** 1.7) * v
        return on_arm(g, 1, t, angle, .0235 - .0040 * v + .0015 * sin(pi * u))
    ease(g)
    beneath = Envelope(g.b)
    beneath.lay(g, 0)
    drawn = table(g, 16, 8, cap)
    flat = drawn.reshape(-1, 3).copy()
    for _ in range(5):
        depth, which = beneath.depth(flat)
        flat -= beneath.normals[which] * (np.clip(depth - .0062 * s, 0, None) * .85)[:, None]
    flat = beneath.clear(flat, .0058 * s)
    wing = slab(g, 16, 8, sampler(flat.reshape(drawn.shape)), HIDE, .0032, flip=True, edges=(0, 1, 3))
    if g.level < 2:
        cut = Drape.arm(g, 1)
        g.stitch(lambda x, v: wing(x, v - .10 * abs(2 * x - 1) ** 1.7) + unit(wing(x, v) - cut.center(.10)) * .0014 * s, .88, 30, THONG, .04, .96, .0012)


def fall(g, a, y, off=0., flare=.040):
    """Where cloth hanging from the belt passes at angle a and height y."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
    spread = flare * max(0., 1 - y / b.y)
    p += g.s * np.array([spread * sin(a), 0, -spread * .75 * cos(a)])
    p[1] = y
    return p


# The quilted skirt is cut in six panels that part at the middle of the front,
# on both hips and twice behind.  name: from angle, to angle, hem as a share of
# the hip height, how far out, columns
def panels():
    return {'right': (-1.46, -.30, lambda a: .920 + .010 * sin(3 * a + 1.), .0150, 22),
            'left': (.17, .80, lambda a: .915 - .006 * (a - .17), .0150, 13),
            'hip': (.85, 1.46, lambda a: .907 - .022 * (a - .85) / .61, .0165, 12),
            'behind left': (1.54, 2.56, lambda a: .913 + .008 * sin(4 * a), .0150, 18),
            'seat': (2.61, 3.68, lambda a: .918 + .006 * sin(5 * a), .0165, 19),
            'behind right': (3.73, 4.74, lambda a: .913 + .008 * sin(4 * a + 2), .0150, 18)}


def hangings():
    """The rags of the sash: cloth, from angle, to angle, hem, top as a height on the torso, how far out, columns, rows, seed."""
    def front(a):
        return .612 - .070 * exp(-((a + .30) / .060) ** 2) + .020 * ragged(9 * a, 2., fine=1.4)

    def under(a):
        return .668 + .020 * ragged(9 * a, 5., fine=1.4) + .05 * abs(near(a, -.43) / .13) ** 2

    def behind(a):
        return .700 + .018 * ragged(8 * a, 7., fine=1.3) + .040 * abs(near(a, pi + .40) / .23) ** 2
    return {'under': (-.57, -.29, under, .245, .0265, 8, 16, 5.),
            'front': (-.39, .08, front, .250, .0320, 16, 26, 2.),
            'behind': (pi + .10, pi + .56, behind, .140, .0030, 12, 16, 7.)}


def skirt(g):
    """Everything that hangs from the belt: the quilted skirt, the leaves over the hips, the two rags and the ends of the lace."""
    b, s = g.b, g.s
    core = axis(g)

    def top(a):
        return b.y + b.h * (.238 + .006 * sin(a + 1.1))
    for name, (a0, a1, hem, off, n) in panels().items():
        def at(u, v, a0=a0, a1=a1, hem=hem, off=off):
            # Each panel hangs a little open towards the hem.
            a = a0 + (a1 - a0) * (u + (u - .5) * .03 * (1 - v))
            low = b.y * hem(a0 + (a1 - a0) * u)
            y = low + (top(a) - low) * v
            fold = .0060 * cos(2 * pi * 3 * u) * (1 - v) ** .7 + .0020 * sin(11 * a + 4 * v)
            return fall(g, a, y, off + fold * blend(1 - v, .0, .5), .026)
        slab(g, n, 7, at, QUILT, .0048, edges=(0, 1, 2))

    # Leaves of leather hang from the belt over the left hip, before and behind.
    def hip(a, t, off):
        # Above the hips the cloth lies closer, as everything on the trunk does.
        return fall(g, a, b.y + b.h * t, off - .006 - .011 * (1 - blend(t, .065, .222)), .026)
    for k, (a, lean, mat) in enumerate(((.52, .13, HIDE), (.84, .15, RUSSET), (1.16, .17, HIDE), (2.72, -.13, RUSSET), (2.40, -.15, HIDE), (2.08, -.17, RUSSET))):
        leaf(g, lambda u, a=a, lean=lean, k=k: (a + lean * u ** 1.4, .268 - (.225 + .022 * (k % 3)) * u), .040, .0420 - .0030 * (k % 3), mat, 10, 4, place=hip, lift=.0030, sag=0., broad=.22)
    # The lowest leaf of the right front is the longest: from the seam above the belt down over the right hip.
    leaf(g, lambda u: (SEAM - .80 * u ** .9, .398 - .350 * u ** 1.35), .056, .0440, HIDE, 20, 5, place=hip, lift=.0040)

    faces = {}
    for name, (a0, a1, hem, high, off, n, m, seed) in hangings().items():
        def at(u, v, a0=a0, a1=a1, hem=hem, high=high, off=off, seed=seed):
            a = a0 + (a1 - a0) * (.5 + (u - .5) * (.80 + .20 * (1 - v) ** .6))
            low = b.y * hem(a0 + (a1 - a0) * u)
            y = low + (b.y + b.h * high - low) * v
            wave = .0075 * sin(2 * pi * 2.5 * u + seed) * (1 - v) ** .5 + .0028 * sin(41 * a + 3 * v + seed + 1.5 * sin(9 * v)) * (.3 + .7 * (1 - v))
            return fall(g, a, y, off + wave * blend(1 - v, .0, .25), .034)
        faces[name] = slab(g, n, m, at, SASH, .0014, edges=(0, 1))
    if g.level < 3:
        # The wound: a red stem down the rag that branches as it goes.
        face = faces['front']

        rng = np.random.default_rng(11)

        def veins(face, start, heading, long, thick, depth=0):
            """A vein that runs from `start`, bends as it goes, thins and forks. Lengths are metres on the rag."""
            wide, tall = (x / s for x in Drape.span(face))
            steps = max(6, round(long / .018))
            points, ways = [np.array(start, float)], [heading]
            bend = rng.normal(0, 4.)
            for k in range(steps):
                bend = .75 * bend + rng.normal(0, 7.)
                heading += bend * long / steps
                # Keep to the cloth: near an edge it turns back, and nothing climbs.
                u = points[-1][0] / wide
                heading += .35 * (blend(.14 - u, 0, .14) - blend(u - .86, 0, .14)) * (1 if sin(heading) < 0 else -1)
                heading = -pi / 2 + max(-1.25, min(1.25, heading + pi / 2))
                points.append(points[-1] + long / steps * np.array([cos(heading), sin(heading)]))
                ways.append(heading)
            couch(g, face, [(q[0] / wide, q[1] / tall) for q in points], thick, VEIN, core=core, sides=5 if thick > .003 else 4)
            if depth < (2 if g.level < 2 else 1):
                forks = sorted(rng.choice(np.arange(1, steps - 1), size=min(4 if depth == 0 else 2, steps - 2), replace=False))
                for i, k in enumerate(forks):
                    side = 1 if (i + depth) % 2 else -1
                    veins(face, points[k], ways[k] + side * rng.uniform(.50, .95), long * rng.uniform(.36, .58) * (1 - .4 * k / steps), thick * .70, depth + 1)
        wide, tall = (x / s for x in Drape.span(faces['front']))
        veins(faces['front'], (.22 * wide, .955 * tall), -pi / 2 + .25, .42, .0036)
        wide, tall = (x / s for x in Drape.span(faces['under']))
        veins(faces['under'], (.70 * wide, .93 * tall), -pi / 2 - .15, .22, .0026, 1)
    if g.level < 3 and hasattr(g, 'lace'):
        # The two ends of the lace hang from the last eyelet, knotted once.
        angle = atan2(g.lace[0], -g.lace[2])
        for k, (low, lean) in enumerate(((.800, .05), (.765, -.03))):
            g.tube([g.lace] + [fall(g, angle + lean * w, b.y + b.h * .32 + (b.y * low - b.y - b.h * .32) * w, .030 + .003 * sin(5 * w + k), .026) for w in np.linspace(.08, 1, 14)], .0024, THONG, 5)

    def lowest(a):
        ends = [hem(a) for a0, a1, hem, *rest in panels().values() if abs(near(a, (a0 + a1) / 2)) <= (a1 - a0) / 2]
        ends += [hem(a) for a0, a1, hem, *rest in hangings().values() if abs(near(a, (a0 + a1) / 2)) <= (a1 - a0) / 2]
        return min(ends + [.90])

    def proxy(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * min(lowest(a + d) for d in (-.12, 0, .12))
        return fall(g, a, low + (b.y + .205 * b.h - low) * v, .014, .028)
    g.skirt = proxy


def mantle(g):
    """The shawl where it hangs free: down the back from both shoulders, cut on
    the slant from under the left arm to a long point by the right knee, and
    round the outside of the right arm, where its right edge hangs.

    It follows the simulated mantle. Returns its outer face."""
    b, s = g.b, g.s
    left = b.width * 1.07
    point = b.y * .690
    under = b.y + b.h * .545
    arm = Drape.arm(g, -1)
    # Where the right arm hangs when it is lowered. Across the back the cloth
    # reaches this far; the rest of its breadth turns round the outside of the arm.
    pivot = float(arm.sh[0]) - .030 * s
    BACK = .76
    armpit = .735
    spine = BACK * left / (left - pivot)
    g.bird = (1 - spine - .07, .50)

    def crest(u):
        w = min(u / BACK, 1.)
        across = .865 - .050 * (2 * w - 1) ** 2
        # Past the shoulder the cloth starts below the arm, which is raised when the outfit is cut.
        return b.y + b.h * (across + (armpit - across) * blend(u, BACK - .05, BACK + .06))

    def low(u):
        # u runs from the left edge to the right one; the point hangs just behind the right arm.
        tip = BACK + .13
        if u < tip:
            base = under + (point - under) * (max(u, 0.) / tip) ** 1.12
        else:
            base = point + b.y * .060 * ((u - tip) / (1 - tip)) ** 1.2
        wave = .016 * s * sin(13 * u + 1.3) * min(1., max(u, 0.) * 6) * (1 - blend(u, tip - .12, tip))
        return base + wave + .009 * s * ragged(9 * u, 2., fine=.8)

    def behind(u, y, v):
        """Across the back at this share of the way to the right arm, resting on whatever the wearer has on there."""
        x = left + (pivot - left) * min(u / BACK, 1.)
        # The cloth lies smooth where the kingfisher is worked.
        calm = 1 - .8 * exp(-((u - spine - .07) / .22) ** 2 - ((v - .58) / .30) ** 2)
        wide = x / (b.width * 1.1)
        z = b.point(pi, max(-.24, min((y - b.y) / b.h, .87)), .05)[2] - .018 * s * wide ** 2
        # Room for the right arm, which hangs in front of this part of the cloth.
        z += .030 * s * blend(u, BACK - .36, BACK - .04) * blend(.86 - (y - b.y) / b.h, .0, .20)
        # It is drawn across the back from the left shoulder to the point, and the folds lie along that pull.
        slant = u - .50 * v
        z += s * calm * (.022 * sin(24 * slant + 1.2) + .009 * cos(41 * slant - 2 * v) + .012 * sin(33 * u) * (1 - v) ** 2) * (1 - v) ** .45 * min(1., (1 - v) * 5)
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
        q[2] += .010 * s
        return q

    def rest(u, v, lower=0., out=0.):
        bottom = low(u) - lower
        y = bottom + (crest(u) - bottom) * v
        if u <= BACK:
            q = behind(u, y, v)
            q[2] += out * s
            return q
        # Round the arm: a little more than a quarter turn. Under the arm it lies close; below the elbow it stands off.
        q = behind(BACK, y, v)
        turn = (u - BACK) / (1 - BACK) * (pi / 2 + .55)
        drop = min(1., max(0., (b.y + b.h * armpit - y) / (b.y + b.h * armpit - point)))
        radius = s * (.056 + .044 * min(1., drop / .2) + .026 * drop + .007 * sin(5 * turn + 1.) * (1 - v))
        q[0] -= (radius + out * s) * sin(turn)
        q[2] += out * s * cos(turn) - radius * (1 - cos(turn))
        return q
    g.mantle = lambda u, v: rest(1 - u, v)
    # Drawn from the right edge to the left, so that it faces outwards.
    face = slab(g, 56, 30, lambda u, v: rest(1 - u, v), WOOL, .0034, flip=True, edges=(0, 1, 2))
    # The lining shows along the left edge.
    slab(g, 3, 20, lambda u, v: rest(.045 - .080 * u, v, out=-.0040), LINING, .0016, flip=True, edges=(1,))
    # A fine gauze is sewn in along the hem of the right half and down the front edge, and hangs out past both in ragged ends.
    def fringe(u, v):
        where = 1.06 - .50 * u
        frayed = b.y * (.034 + .026 * ragged(13 * u, 6., fine=1.6) + .012 * sin(7 * u + 1.))
        return rest(where, .070 * v, lower=frayed * (1 - v), out=-.0042)

    def selvage(u, v):
        where = 1.105 - .125 * u * (.45 + .55 * v) - .030 * (1 - v) * (1 + ragged(9 * v, 8., fine=1.3)) * (1 - u)
        return rest(where, .04 + .56 * v, lower=b.y * .034 * (1 - v), out=-.0042)
    g.gauze = slab(g, 30, 4, fringe, GAUZE, .0010, flip=True, edges=())
    slab(g, 5, 16, selvage, GAUZE, .0010, flip=True, edges=())
    return face


def bird(g, face):
    """The kingfisher on the back of the shawl: stooping from the left shoulder
    towards the right hip, wings thrown up behind it."""
    if g.level > 2:
        return
    s = g.s
    behind = lambda q: q - np.array([0., 0., 1.])
    wide, tall = Drape.span(face)
    wide, tall = wide / s, tall / s
    # Where the bird's middle lies on the shawl, and how it is turned: it dives down and to the wearer's right.
    middle = np.array(g.bird)
    lean = radians(-58)

    def on(x, y, lift):
        # x runs along the bird from tail to beak, y to its back; metres on the human pattern.
        x, y = x * 1.60, y * 1.60
        ca, sa = cos(lean), sin(lean)
        # On the back of the wearer the picture's right is the wearer's right, which is the low end of u.
        px, py = x * ca - y * sa, x * sa + y * ca
        u, v = middle[0] - px / wide, middle[1] + py / tall
        u, v = min(max(u, .01), .99), min(max(v, .01), .99)
        q = face(u, v)
        across = face(min(u + .012, 1.), v) - face(max(u - .012, 0.), v)
        up = face(u, min(v + .012, 1.)) - face(u, max(v - .012, 0.))
        out = unit(np.cross(across, up))
        if out @ (q - behind(q)) < 0:
            out = -out
        return q + out * lift * s

    def patch(outline, mat, lift):
        """A flat piece laid on the cloth: outline is a row of (x, y) pairs down one side and a row down the other.
        It is cut fine enough to follow every fold of the cloth beneath."""
        one, other = (np.array(row, float) for row in outline)
        long = max(np.linalg.norm(np.diff(row, axis=0), axis=1).sum() for row in (one, other)) * 1.60
        broad = np.linalg.norm(one - other, axis=1).max() * 1.60
        fine = (.011, .016, .030)[g.level]
        m, n = max(len(one) - 1, round(long / fine)), max(1, round(broad / fine))
        stops = np.linspace(0, 1, len(one))

        def at(u, v):
            a = np.array([np.interp(v, stops, one[:, k]) for k in (0, 1)])
            c = np.array([np.interp(v, stops, other[:, k]) for k in (0, 1)])
            return on(*(a * (1 - u) + c * u), lift)
        start = len(g.p)
        g.grid(n, m, at, mat, False, (.2, .2, .6, .6))
        outward(g, start, behind)

    def feather(root, way, long, broad, mat, lift, bend=0.):
        """One feather from its quill to its tip."""
        way = np.array([cos(way), sin(way)])
        side = np.array([-way[1], way[0]])
        rows = 5 if g.level < 2 else 3
        one, other = [], []
        for k in range(rows + 1):
            f = k / rows
            centre = np.array(root) + way * long * f + side * bend * long * f * f
            half = broad * sin(pi * (.12 + .80 * f)) ** .8 * (1 if f < 1 else .15)
            one.append(centre - side * half)
            other.append(centre + side * half)
        patch((one, other), mat, lift)

    # Two wings swept back and up behind it: long blue flight feathers fanned out, orange where they spring from.
    # The far wing first, so that the near one lies over it.
    for wing, (root, first, last, long) in enumerate((((.000, .022), 2.10, 2.72, .150), ((.012, .020), 2.62, 3.46, .185))):
        count = (6, 8)[wing] if g.level < 2 else 4
        for k in range(count):
            f = k / (count - 1)
            turn = first + (last - first) * f
            feather(root, turn, long * (.74 + .26 * f), .0100, WING, .0020 + .0005 * k + .0034 * wing, bend=.10)
        for k in range(count - 3):
            f = (k + .5) / (count - 3)
            turn = first + (last - first) * (.15 + .7 * f)
            feather(root, turn, long * .36, .0095, LINING, .0062 + .0004 * k + .0034 * wing, bend=.08)
    # The tail.
    for k, turn in enumerate((2.96, 3.14, 3.32)):
        feather((-.056, .004), turn, .046, .0075, WING, .0022 + .0004 * k)
    # The body: orange beneath, blue above, from the tail to the nape.
    spine = [(-.060, .002), (-.035, .006), (-.005, .008), (.020, .006), (.040, .002)]
    belly = [(-.060, -.004), (-.035, -.026), (-.005, -.034), (.020, -.028), (.040, -.016)]
    back = [(-.060, .008), (-.035, .022), (-.005, .028), (.020, .024), (.040, .016)]
    patch((belly, spine), LINING, .0098)
    patch((spine, back), WING, .0100)
    # The head, the orange of the cheek, the white of the throat and the long bill.
    patch(([(.040, -.016), (.058, -.020), (.076, -.014), (.088, -.003)], [(.040, .016), (.058, .022), (.076, .018), (.088, .007)]), WING, .0104)
    patch(([(.050, -.017), (.062, -.018), (.074, -.012)], [(.052, -.005), (.063, -.004), (.074, -.004)]), LINING, .0112)
    patch(([(.036, -.024), (.046, -.029), (.056, -.024)], [(.036, -.012), (.046, -.015), (.056, -.016)]), THROAT, .0112)
    patch(([(.086, -.004), (.116, -.003), (.148, .000)], [(.086, .009), (.116, .006), (.148, .001)]), LINING, .0104)
    if g.level < 2:
        g.bead(on(.071, .009, .0116), .0030, UNDER)
        # The feet, drawn up under it.
        for x in (-.030, -.018):
            g.tube([on(x, -.032, .0100), on(x - .012, -.046, .0100), on(x - .004, -.054, .0100)], .0014, LINING, 3)


def threads(g, face, lines, core, thick=.0013):
    """Long loose threads of gold and blue-green laid across a cloth: each a row of (u, v) places."""
    if g.level > 1:
        return
    for k, path in enumerate(lines):
        places = np.array(path, float)
        steps = np.linspace(0, 1, 25)
        spline = CubicSpline(np.linspace(0, 1, len(places)), places)
        couch(g, face, [tuple(q) for q in spline(steps)], thick, GILT if k % 2 == 0 else TEAL, core=core, sides=3)


def shawl(g, env):
    """The shawl where it lies on the wearer: bunched round the back of the neck,
    over the right shoulder and down to the pin on the right collar bone, over
    the top of the left shoulder, and down the right arm to above the elbow.
    The corner that hangs from the pin has fallen open and shows its lining."""
    b, s, r = g.b, g.s, g.b.r
    centre = np.array([0., b.y + .79 * b.h, .5 * (b.point(0, .79, 0)[2] + b.point(pi, .79, 0)[2])])
    y = r.pos[:, 1]
    chest = np.isin(r.major, ['Spine2_M', 'Chest_M', 'Neck_M', 'Scapula_L', 'Scapula_R']) & (y > b.y + .50 * b.h) & (y < b.y + 1.05 * b.h)
    cloud = [r.pos[chest]]
    for side in (1, -1):
        cut = Drape.arm(g, side)
        upper = np.char.startswith(r.major, 'Shoulder_' + ('L' if side > 0 else 'R'))
        along = (r.pos - cut.sh) @ unit(cut.wr - cut.sh) / np.linalg.norm(cut.wr - cut.sh)
        cloud.append(r.pos[upper & (along < .22)])
    planes = Drape.hull(np.vstack(cloud).astype(float))
    # Round the neck from the top of the left shoulder, behind, over the right shoulder, to the pin.
    FIRST, LAST = -262., -22.
    turn = np.radians([-262, -240, -210, -180, -150, -120, -90, -65, -45, -22])
    low = CubicSpline(turn, np.radians([22, 8, -9, -17, -12, -10, -14, -19, -12, 7]))
    high = CubicSpline(turn, np.radians([33, 42, 46, 47, 46, 45, 44, 40, 32, 11]))
    bulk = CubicSpline(turn, [.005, .034, .058, .068, .062, .050, .040, .030, .018, .006])
    n, m = 70, 12

    def design(u, v):
        a = radians(FIRST + (LAST - FIRST) * u)
        lift = float(high(a) + (low(a) - high(a)) * v)
        ray = np.array([cos(lift) * sin(a), sin(lift), -cos(lift) * cos(a)])
        swell = sin(pi * (.06 + .88 * v)) ** .6
        return centre + ray * (Drape.reach(planes, centre, ray) + s * (.010 + float(bulk(a)) * swell))
    shell = np.array([[design(i / n, j / m) for i in range(n + 1)] for j in range(m + 1)])
    shell = Drape.settle(shell, env, .010 * s, rounds=6)
    at = sampler(shell)
    out = Drape.normals(shell, smooth=2)
    if (out * (shell - centre)).sum() < 0:
        out = -out
    lean = sampler(out)

    def rise(u, v, h=0.):
        # Thick soft rolls that run round the neck, deepest behind it, drawn together at the pin.
        a = radians(FIRST + (LAST - FIRST) * u)
        deep = float(bulk(a)) / .068
        rolls = (.0150 * sin(2 * pi * 2.3 * v + 2.0 * sin(2.3 * u * pi) + 1.) + .0050 * sin(2 * pi * 5.1 * v + 7 * u)) * deep * sin(pi * v) ** .5
        gather = .0018 * sin(2 * pi * 5 * v + 9 * u) * blend(u, .62, .98) * sin(pi * v)
        return at(u, v) + unit(lean(u, v)) * (h + rolls + gather) * s
    a_, c_ = max(24, round(76 * g.rate)), max(6, round(20 * g.rate))
    start = len(g.p)
    g.grid(a_, c_, lambda u, v: rise(u, v), WOOL)
    outward(g, start, lambda q: centre)
    # Behind the neck its inner side shows from in front.
    start = len(g.p)
    g.grid(a_, max(3, c_ // 2), lambda u, v: rise(u, .60 * v, -.0045), WOOL)
    outward(g, start, lambda q: 2 * q - centre)
    # Both rims are turned in towards the body, so that nobody sees under the shawl.
    for v, seen in ((0., 1.), (1., -1.)):
        def lip(u, w, v=v):
            rim = rise(u, v)
            inward = centre - rim
            inward[1] = 0
            drop = np.array([0, -.010 * s * sin(pi * w) * v, 0])
            if not v:
                # Round the neck the edge only turns under.
                return rim + unit(inward) * .022 * s * w - np.array([0, .012 * s * w * w, 0])
            return env.clear([rim + unit(inward) * .04 * s * w + drop], .003 * s)[0] if w else rim
        start = len(g.p)
        g.grid(a_, 3, lip, WOOL, False, (0, .88, 1, .12))
        outward(g, start, lambda q, seen=seen: q - np.array([0, seen, 0]))
    core = lambda q: centre

    # Down the right arm: over the top and the back of it to above the elbow, the front edge running out from the pin.
    cut = Drape.arm(g, -1)

    def sleeve(u, v):
        t = -.020 + .440 * u
        front = min(2.60, 3.30 - 2.60 * u ** 1.3)
        back = -2.55 + .25 * u
        angle = back + (front - back) * v
        hang = .024 + .010 * u + .004 * sin(7 * u + 3 * v) + .0045 * ragged(6 * v, 3., fine=.6) * u ** 3
        q = on_arm(g, -1, t, angle, hang)
        # Past the elbow it would hang free: let the end droop a little.
        q[1] -= .030 * s * u ** 2.5 * (1 - .5 * v)
        return q
    wing = slab(g, 22, 18, sleeve, WOOL, .0032, flip=False, lining=LINING, edges=(1, 2, 3))
    out_arm = lambda q: cut.center(.2)
    if g.level < 2:
        blanket(g, wing, 'v1', 30, .05, GILT, core=out_arm, radius=.0013)
        blanket(g, wing, 'u1', 22, .05, GILT, core=out_arm, radius=.0013)
    # The gauze under it hangs out past its end, ragged.
    def veil(u, v):
        t = .330 + .170 * u
        front = min(2.60, 3.30 - 2.60 * min(1., (t + .020) / .440) ** 1.3) + .10
        back = -2.2
        angle = back + (front - back) * v
        q = on_arm(g, -1, min(t, .50), angle, .0255 + .016 * u + .0030 * sin(9 * v + 5 * u))
        q[1] -= .030 * s * .9 + s * (.050 + .030 * ragged(7 * v, 4., fine=.9)) * u
        return q
    gauze = slab(g, 8, 16, veil, GAUZE, .0010, flip=False, edges=())
    threads(g, wing, [[(.02, .97), (.40, .80), (.98, .74)], [(.02, .90), (.45, .62), (.98, .42)], [(.05, .74), (.50, .40), (.98, .16)],
                      [(.10, .50), (.55, .22), (.96, .04)]], out_arm)

    # The corner below the pin, fallen open: the orange lining shows.
    pt = b.point

    def lapel(u, v):
        # u runs from its edge by the middle of the chest out towards the arm, v up to the pin.
        a = -.50 - .62 * u
        low = .585 + .055 * u
        a = a + (-.36 - a) * v ** 1.1
        t = low + (.812 - low) * v
        return pt(a, t, .0360 + .0015 * sin(pi * v) * (1 - u) + .0022 * sin(5 * u + 4 * v) + .0060 * u * (1 - v))
    flap = slab(g, 10, 12, lambda u, v: lapel(1 - u, v), LINING, .0030, lining=WOOL, edges=(1, 2))
    if g.level < 2:
        trunk = axis(g)
        blanket(g, flap, 'u1', 16, .08, GILT, core=trunk, radius=.0013)
        blanket(g, flap, 'v0', 14, .05, GILT, core=trunk, radius=.0013)
    return at, rise


def wrists(g):
    """Threads of gold and blue-green wound round both wrists, a few of them straying over the hand."""
    if g.level > 2:
        return
    for side, turns in ((-1, 7), (1, 5)):
        for k in range(turns):
            start = .915 + .011 * k + .004 * sin(k * 2.1)
            tilt = .014 * sin(k * 1.7 + side)
            g.tube([on_arm(g, side, start + tilt * sin(w + k), w, .0030 + .0012 * (k % 3)) for w in np.linspace(0, 2 * pi, 17)], .0012 if k % 3 else .0015, (GILT, TEAL, THONG)[k % 3], 3)
        if g.level < 2:
            for k in range(3 if side < 0 else 1):
                g.tube([on_arm(g, side, .955 + .050 * w, .9 + 1.3 * k + (1.6 + .4 * k) * w, .0035 + .0015 * sin(pi * w)) for w in np.linspace(0, 1, 9)], .0011, (TEAL, GILT, TEAL)[k], 3)


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        edge = shirt(g, neck)
        jerkin(g, edge)
    fitted = len(g.p)
    with group(g, 1):
        skirt(g)
    g.support()
    start = len(g.p)
    with group(g, 2):
        face = mantle(g)
        bird(g, face)
        behind = lambda q: q - np.array([0., 0., 1.])
        # Threads drift across the back from the left shoulder to the point.
        threads(g, face, [[(.70, .86), (.50, .52), (.36, .30), (.30, .04)], [(.76, .58), (.56, .44), (.40, .20), (.34, .02)],
                          [(.62, .92), (.44, .60), (.20, .30), (.04, .12)], [(.58, .26), (.40, .26), (.18, .22), (.02, .34)],
                          [(.36, .70), (.22, .50), (.10, .22), (.04, .03)]], behind)
        if g.level < 2:
            blanket(g, face, 'v0', 70, .028, GILT, core=behind, radius=.0014)
    env = Envelope(g.b)
    env.lay(g, 0, fitted)
    env.lay(g, start)
    with group(g, 3):
        at, rise = shawl(g, env)
    with group(g, 0):
        wrists(g)
        # The cup of the Fisher King pins the shawl on the right collar bone.
        if g.level < 3:
            from Insignia import brooch
            pin = len(g.p)
            where = rise(.985, .5)
            bare = g.b.point(-.36, .815, 0.)
            brooch(g, -.36, .815, max(.050, float(np.linalg.norm(where - bare)) / (.436 * g.s) + .012), gold, 1.9)
            g.pin = (pin, len(g.p))


def trousers(g, leg):
    """Dark wool, close in the leg and creased, pushed into the tops of the boots."""
    s, k, h = g.s, leg.knee, leg.hip
    WOOL_, SEAM_ = brown, belt
    tuck = k * .955

    def ease(angle, y, side):
        t = leg.t(y)
        if y < tuck - k * .03:
            return .0050
        swell = .0135 + .0060 * exp(-((t - 1.05) / .14) ** 2) + .0050 * exp(-((t - 1.50) / .30) ** 2) - .0065 * blend(t, 1.62, 1.95)
        # The cloth rucks up above the boot and behind the knee, and draws across the thigh.
        rings = sin(58 * t + 1.4 * cos(2 * angle + side) + 1.7 * side) + .5 * sin(87 * t + 3 * angle + side)
        swell += .0034 * rings * (.40 + 1.0 * exp(-((t - 1.05) / .17) ** 2) + .5 * exp(-((t - 1.60) / .13) ** 2))
        swell += .0020 * sin(3 * angle + 9 * t + side) * blend(t, 1.0, 1.3)
        return .0050 + (swell - .0050) * blend(y, tuck - k * .03, tuck + k * .05)
    leg.cloth(WOOL_, ease, 40, 62)
    if g.level < 3:
        for side in (-1, 1):
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0006) for y in np.linspace(tuck, leg.waist, 40)], .0018, SEAM_, 4)

        # The wound, under the rag that carries it on.
        def thorn(t, across=0., along=0.):
            y = k + (h - k) * (.22 + .58 * t + along)
            angle = .30 + .12 * t + .11 * sin(t * 8) + .05 * cos(t * 19) + across
            return leg.at(-1, angle, y, ease(angle, y, -1), .0034)
        g.tube([thorn(t) for t in np.linspace(0, 1, 33)], .0032, red, 6)
        for j in range(8):
            t = .07 + .115 * j
            sign = (-1) ** j
            g.tube([thorn(t, sign * w * .30, .055 * w * w) for w in np.linspace(0, 1, 7)], .0021, red, 4)


def shoes(g, foot):
    """Tall riding boots of plain brown leather: a broad cuff turned down under
    the knee, a seam up the back, a strap round the ankle and a low heel."""
    s, leg = g.s, foot.leg
    k = leg.knee
    HIDE_, CUFF, SOLE, SEAM_ = brown, suede, belt, cord
    top = k * .975
    ankle = foot.ankle + .052 * s
    long = foot.long + .026 * s
    back = foot.back + .013 * s
    thick = .013 * s
    heel = .012 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        def loose(angle, v, side=side):
            # A stiffer leg than most: it stands, and breaks into folds only at the ankle.
            folds = sin(21 * v + 2 * cos(2 * angle - 3 * v) + side) + .4 * sin(37 * v + 2 * angle)
            return max(.0070, .0110 + .0062 * folds * (.25 + 1.0 * exp(-(v / .24) ** 2)) * min(1, v * 7) + .0020 * cos(7 * angle + 3 * v) + .0015 * v)

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            y = ankle + (top - ankle) * v
            return leg.at(side, angle, y, loose(angle, v), lift)
        g.patch(44, 24, shaft, HIDE_, side < 0)

        # The cuff: turned down from the top, deep and plain, standing off the leg at its lower edge.
        def cuff(u, v, side=side):
            angle = 2 * pi * u
            y = top - k * .245 * (1 - v) * (1 + .04 * sin(angle + 2 * side))
            return leg.at(side, angle, y, loose(angle, 1.) + .0030, .0030 + .0075 * (1 - v) ** .7 + .0012 * sin(4 * angle + 2 * v))
        face = slab(g, 44, 6, cuff, CUFF, .0038, flip=side < 0, edges=(2,))
        g.patch(44, 2, lambda u, v: cuff(u, 1.) + (shaft(u, .97, -.004) - cuff(u, 1.)) * v, CUFF, side < 0)
        if g.level < 3:
            # The seam up the back of the leg, and the stitching round the foot of the cuff.
            g.tube([shaft(.5, v, .0014) for v in np.linspace(.06, .74, 24)], .0022, SEAM_, 4)
            g.stitch(lambda x, v: cuff(x, v) + unit(cuff(x, v) - leg.middle(side, cuff(x, v)[1])) * .0016 * s, .10, 40, SEAM_, 0., 1., .0012)

        # The foot: a broad round toe and a stout sole with a low heel.
        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.78 + .25 * blend(f, .10, .60) - .17 * blend(f, .78, 1.)) + .0075 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .74
            lift = .006 * s * blend(f, .80, 1.) ** 2
            return np.array([side * (.5 * (inner + outer) + half * spread), lift, back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0040 * s)
            q[1] += thick + heel * (1 - blend(f, .30, .36))
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + heel * (1 - blend(f, .30, .36)) + (.030 + .010 * blend(f, .6, .2)) * s
            return q

        def girth(u):
            q, f = plan(u)
            pull = .30 + .22 * blend(f, .40, .95)
            # Round the heel the leather stands up straight: the leg of the trousers is inside it.
            free = blend(f, .0, .24)
            q[0] += (side * ax - q[0]) * pull * (.30 + .70 * free)
            q[2] += (az - .026 * s - q[2]) * pull * .80 * free
            reach = max(0., min(1., (back - q[2]) / foot.long))
            q[1] = max(thick + heel + .046 * s, foot.section(reach)[2] * (.70 + .30 * blend(f, .25, .85)) + .016 * s)
            return q

        def collar(u, side=side):
            # Round the ankle the same way as round the sole: heel behind, outside out.
            return shaft(.5 - u, 0.)
        upper = Drape.through([welt, wall, girth, collar])
        g.patch(44, 18, upper, HIDE_, side > 0)

        def sole(u, v):
            q, f = plan(u, .0040 * s)
            step = heel * (1 - blend(f, .30, .36))
            q[1] = (q[1] + thick + step) * v - .001 * (1 - v) + (0 if v else .008 * s * blend(f, .31, .37) * (1 - blend(f, .82, 1.)))
            return q
        g.patch(44, 3, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            middle = np.array([side * ax, q[1], back - .5 * long])
            return q + (middle - q) * v * .96
        g.patch(44, 4, tread, SOLE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0030, SOLE)
            g.stitch(lambda u, v: welt(u) + [0, .004 * s, 0], 0, 54, SEAM_, r=.0011)
            # A seam over the toe and one up the back of the heel.
            g.points(13, lambda t: upper(.5 + .16 * (2 * t - 1), .52 + .10 * sin(pi * t)) + [0, .0014 * s, 0], .0017, SEAM_)
            g.points(9, lambda t: upper(.0, .10 + .78 * t) + [0, 0, .0014 * s], .0019, SEAM_)

        # A plain strap round the ankle, low over the instep.
        def band(u, v, side=side):
            angle = 2 * pi * u
            y = ankle + (.006 + .026 * v + .012 * (1 - cos(angle))) * s
            return leg.at(side, angle, y, loose(angle, (y - ankle) / (top - ankle)) + .0028, .0012 * sin(pi * v))
        g.patch(40, 3, band, CUFF, side < 0)
        if g.level < 3:
            for v in (0., 1.):
                g.ring(band, v, .0016, SOLE)


def head(g, at):
    """Three threads twisted round the brow, gold, blue-green and pale, as on the wrists, and two feathers of the kingfisher."""
    middle = (at(0, 0, 0) + at(pi, 0, 0)) / 2

    def core(q):
        return np.array([middle[0], q[1], middle[2]])
    if g.level > 2:
        g.patch(40, 2, lambda u, v: at(2 * pi * u - pi, (v - .5) * .010, .005), ivory)
    for k in range(3):
        g.points(121, lambda t: at(2 * pi * t, .0060 * sin(2 * pi * 11 * t + k * 2.095), .0060 + .0030 * cos(2 * pi * 11 * t + k * 2.095)), .0030 if k else .0034, (ivory, willow, cord)[k])
    for j, (turn, long, mat, lean) in enumerate(((1.02, .100, ink, .30), (1.16, .078, orange, .42), (.90, .066, ink, .16))[:3 if g.level < 3 else 1]):
        # The feathers lie back along the band over the left temple.
        def vane(u, v, turn=turn, long=long, lean=lean):
            x = 2 * u - 1
            wide = .0115 * sin(pi * (.10 + .86 * v)) ** .7
            return at(turn + (long / .09) * v * .62, .004 + lean * long * v + wide * x, .0100 + .0045 * v - .0030 * abs(x))
        for under in (0, 1):
            start = len(g.p)
            g.patch(3, 8, lambda u, v: vane(u, v) + unit(core(vane(u, v)) - vane(u, v)) * .0007 * g.s * under, mat)
            outward(g, start, (lambda q: 2 * q - core(q)) if under else core)
        if g.level < 2:
            g.tube([vane(.5, v) + unit(vane(.5, v) - core(vane(.5, v))) * .0008 * g.s for v in np.linspace(.0, .97, 9)], .0008, cord, 4)
