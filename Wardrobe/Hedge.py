"""The Hedgewalker, cut from its concept sheet in art/Armour/May King.

A coarse linen shirt open at the throat, the sleeves rolled above the elbow
and the tails hanging out ragged. Over it a moss felt vest worked with fern
croziers and blanket-stitched round every edge, the right front falling below
the waist. A sash of twisted rags, a rope of thorn twigs, and torn strips of
crinkled cloth hanging from them in front and behind. A felt shawl falls in
points down the back, and over the shoulders lies a cape of woven withies,
drawn together and bound on the right of the chest. Left and right are the
wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np
from scipy.interpolate import CubicSpline

from model import unit, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, ragged, couch, blanket

SHIRT, FELT, SASH, RAG, TWIST = linen, willow, suede, ivory, ink
WITHY, STRAW, SHADE, STRAP = brown, cord, belt, orange
LEAF, BARK, THREAD = rose, wine, quilt


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


def axis(g):
    """Somewhere inside the wearer at the height of a point, for telling which side of a cloth faces out."""
    middle = .5 * (g.b.point(0, .5, 0)[2] + g.b.point(pi, .5, 0)[2])
    return lambda q: np.array([0., q[1], middle])


def crozier(end, way, size, turn, coils=1.45, steps=20):
    """A coil that begins at `end` heading `way` and winds in on itself. turn is 1 to the left, -1 to the right."""
    way = np.asarray(way, float) / np.linalg.norm(way)
    side = np.array([-way[1], way[0]]) * turn
    centre = np.asarray(end, float) + side * size
    start = atan2(-side[1], -side[0])
    return [centre + size * (1 - .80 * (k / steps) ** .8) * np.array([cos(start + turn * 2 * pi * coils * k / steps), sin(start + turn * 2 * pi * coils * k / steps)]) for k in range(steps + 1)]


def fern(g, face, at, tall, lean=1, mat=THREAD, core=None, thick=.0030):
    """A fern frond worked in thick thread: a stem that ends in a crozier, two
    lesser croziers off it and leaflets between. `at` is the foot of the stem
    on the panel, tall its height in metres, lean 1 if it bends to the right."""
    if g.level > 2:
        return
    wide, high = Drape.span(face)
    wide, high = wide / g.s, high / g.s

    def lay(points, radius):
        couch(g, face, [(at[0] + x * tall / wide, at[1] + y * tall / high) for x, y in points], radius, mat, core=core)

    def stem(t):
        return np.array([lean * (.10 * t + .22 * t * t), .70 * t + .04 * sin(pi * t)])
    main = [stem(t) for t in np.linspace(0, 1, 14)]
    lay(main + crozier(main[-1], main[-1] - main[-2], .155, lean)[1:], thick)
    if g.level > 1:
        return
    for t, way, size, turn in ((.30, (-lean * .9, .55), .085, -lean), (.58, (lean * 1., .30), .075, lean)):
        root = stem(t)
        twig = [root + np.array(way) * .17 * k / 5 + np.array([0, .012 * sin(pi * k / 5)]) for k in range(6)]
        lay(twig + crozier(twig[-1], twig[-1] - twig[-2], size, turn, 1.3, 14)[1:], thick * .86)
    if g.level > 0:
        return
    for k, t in enumerate((.08, .17, .44, .50, .72, .80, .90)):
        root = stem(t)
        sign = lean * (1 if k % 2 else -1)
        tip = root + np.array([sign * .085, .050])
        lay([root, (root + tip) / 2 + np.array([0, .014]), tip], thick * .62)


def sleeves(g):
    s = g.s
    for side in (-1, 1):
        cut = Drape.arm(g, side)
        cloth = g.sleeve(side, -.19, .50, SHIRT, .012, None, .018, seam=SHIRT)

        # Turned up twice into a thick, uneven roll that sits above the elbow.
        def roll(u, v):
            a = 2 * pi * u
            turn = 2 * pi * v
            middle = .468 + .012 * cos(a + side * .7) + .006 * sin(3 * a + side)
            high = .0105 * (1 + .22 * sin(3 * a + 2 * side) + .13 * sin(7 * a + 1))
            t = middle + .036 * cos(turn) * (1 + .15 * sin(2 * a + 1.3))
            base = cloth(u, min((t + .19) / .69, 1.)) + cut.center(max(t, .50)) - cut.center(.50)
            out = unit(base - cut.center(t))
            crease = .0016 * sin(5 * a + 4 * turn)
            return base + out * s * (high * (1.02 + sin(turn)) + crease)
        start = len(g.p)
        g.grid(max(8, round(32 * g.rate)), max(5, round(12 * g.rate)), roll, SHIRT)
        outward(g, start, lambda q: cut.center(.47))


def shirt(g, neck):
    """Coarse linen, open at the throat: it stands round the back of the neck
    and falls open in front, the two points of the collar turned back."""
    pt, s = g.b.point, g.s

    def folds(a, v):
        return (.0052 * sin(11 * a + v * 1.6) + .0032 * sin(23 * a - 2 * v) + .0022 * sin(5 * a + 9 * v)) * (1 - .55 * v)

    edge = neck.vee(lambda a: max(1.014 + .030 * (.5 - .5 * cos(a)), neck.floor(a) + .004), .79, .46, .85)
    start, first = len(g.p), len(g.f)
    cloth = g.wrap(.035, .90, SHIRT, .007, hi=lambda a: edge(a) - .90, wave=folds, m=24, n=80)
    g.tucked = [(start, len(g.p))]
    neck.finish(start, first, SHIRT)
    # The placket and its horn buttons show between the fronts of the vest.
    low = edge(0.) - .025
    g.wrap(.31, low, SHIRT, .0105, span=(-.048, .048), n=4, m=18)
    if g.level < 3:
        for t in np.arange(.40, low - .02, .10):
            g.bead(pt(0, t, .014), (.0052, .0052, .0026), STRAW)
    # The collar is turned back along the opening and over the stand.
    for side in (-1, 1):
        def leaf(u, v, side=side):
            a = side * (.03 + 1.55 * u)
            deep = (.030 * min(1., u / .22) ** .7 + .016 * exp(-((u - .27) / .10) ** 2)) * (1 - .35 * blend(u, .6, 1.))
            rise = .006 * sin(pi * min(1., v / .2)) if v < .2 else 0.
            t = edge(a) + (rise - deep * max(0., v - .1) / .9) / (g.b.h / s)
            return pt(a, t, .0070 + .0050 * min(1., v / .1) + .0012 * sin(pi * v))
        slab(g, 20, 6, leaf, SHIRT, .0020, flip=side < 0, edges=(1, 2))


def vest(g):
    """Two felt fronts, and a plain back and sides that the shawl and the cape cover."""
    pt = g.b.point

    def opening(t):
        return .20 + .17 * blend(t, .50, .95)

    def seam(t):
        return 1.45 - .40 * blend(t, .56, .74) + .45 * blend(t, .78, .90)

    def front(side):
        low = .305 if side > 0 else .15

        def at(u, v):
            edge = low + (.012 * u if side > 0 else 0)
            t = edge + (.955 - .075 * u - edge) * v
            a = opening(t) + (seam(t) - opening(t)) * u
            # The left front hangs outside the sash and ends square on it. The
            # right one is caught under it and comes out below as the long flap.
            hang = (.046 * (1 - blend(t, .33, .46)) + .008 * (1 - v) ** 2) if side > 0 else 0
            fold = .0030 * sin(9 * a + 3 * v) * (1 - v)
            return pt(side * a, t, .021 + hang + fold)
        if side < 0:
            return slab(g, 18, 32, lambda u, v: at(1 - u, v), FELT, .0032)
        return slab(g, 18, 32, at, FELT, .0032)
    fronts = {side: front(side) for side in (1, -1)}
    core = axis(g)
    # The left front is worked with a fern from its lower corner to the cape.
    fern(g, fronts[1], (.42, .03), .175, 1, core=core)
    blanket(g, fronts[1], 'u0', 34, .10, THREAD, core=core, hi=.62)
    blanket(g, fronts[1], 'v0', 16, .035, THREAD, core=core)
    blanket(g, fronts[-1], 'u1', 22, .10, THREAD, core=core, lo=.22, hi=.62)

    def top(a):
        return (.56 - .20) + .37 * (1 - blend(abs(a - pi), 1.0, 1.32))
    g.wrap(.20, .56, FELT, .018, span=(1.45, 2 * pi - 1.45), hi=lambda a: top(a) - .36, n=44, m=16)
    return fronts


def sash(g):
    """Strips of rag twisted into ropes and wound five times round the waist,
    no two of them level."""
    start = len(g.p)
    for k, (low, tall, cloth, out) in enumerate(((.128, .058, SASH, .034), (.160, .052, TWIST, .040), (.196, .060, SASH, .037),
                                                 (.232, .050, RAG, .043), (.262, .056, SASH, .039))):
        def tilt(a, k=k):
            return .020 * sin(a + .9 + 1.9 * k) + .009 * sin(3 * a + k) + .010 * sin(a)

        def crush(a, v, k=k):
            roll = .0100 * sin(pi * v) ** .55
            twist = .0036 * sin(2 * pi * (2.2 * v + (5.5 + k) * a / pi) + k) + .0018 * sin(2 * pi * (4 * v - 9 * a / pi))
            return roll + twist + .0026 * cos(7 * a + k)
        g.wrap(low, low + tall, cloth, out, hem=tilt, hi=tilt, wave=crush, n=72, m=8)
    g.band_range = (start, len(g.p))


def cowl(g):
    """The felt of the shawl stands up round the back of the neck."""
    pt = g.b.point

    def at(u, v):
        a = pi + (u - .5) * 5.0
        back = sin(pi * u) ** .6
        t = .925 + (.030 + .100 * back) * v
        return pt(a, t, .024 + .020 * v ** 1.4 * back + .003 * sin(9 * a + 3 * v))
    face = slab(g, 40, 6, at, FELT, .0034)
    blanket(g, face, 'v1', 44, .34, THREAD, core=lambda q: np.array([0., q[1] - .05, 0.]))


def strap(g):
    """A shoulder strap from under the nest on the left to the right hip, with a buckle."""
    pt = g.b.point

    def at(u, v):
        x = 2 * u - 1
        return pt(1.12 - 2.02 * v + .086 * x, .86 - .70 * v - .0204 * x, .0335 + .002 * sin(pi * u))
    face = slab(g, 3, 44, at, STRAP, .003)
    if g.level < 3:
        for u in (0., 1.):
            g.points(34, lambda v: face(u, v), .0017, SHADE)

        def frame(k):
            x, y = [(-.25, -.022), (1.25, -.022), (1.25, .022), (-.25, .022), (-.25, -.022)][k]
            return face(x if 0 <= x <= 1 else min(max(x, 0), 1), .43 + y) + (face(1, .43) - face(0, .43)) * (x - min(max(x, 0), 1))
        lift = unit(np.cross(face(1, .43) - face(0, .43), face(.5, .46) - face(.5, .40))) * .004 * g.s
        if lift @ (face(.5, .43) - np.array([0, face(.5, .43)[1], 0])) < 0:
            lift = -lift
        g.tube([frame(k) + lift for k in range(5)], .0034, gold)
        g.tube([face(.5, .425) + lift, face(.5, .452) + lift * 1.3], .0026, gold)


def fall(g, a, y, off=0.):
    """Where cloth hanging from the sash passes at angle a and height y."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
    spread = .040 * max(0., 1 - y / b.y)
    p += g.s * np.array([spread * sin(a), 0, -spread * .75 * cos(a)])
    p[1] = y
    return p


# The pieces that hang from the sash, from the skin outwards. Heights are
# shares of the hip height, so the lengths follow the leg and not the torso.
#   name: cloth, from angle, to angle, hem, how far out, columns, rows, seed,
#         depth of the flutes, flutes to a turn, depth of the crinkle
def hems():
    def tails(a):
        return .945 - .050 * exp(-(near(a, .95) / .62) ** 2) - .050 * exp(-(near(a, pi) / 1.1) ** 2) + .022 * ragged(a, 1.)

    def under(a):
        return .845 + .045 * ragged(a, 3., fine=.8) + .03 * abs(near(a, -.8) / .55) ** 2

    def behind(a):
        # A second piece of felt under the shawl: it falls to a ragged point on the thigh and shows all across below it.
        return .705 + .225 * abs(near(a, pi - .22) / .95) ** 1.25 + .030 * ragged(a, 4., fine=1.3)

    def tail(a):
        return .555 + .30 * abs(near(a, pi - .04) / .27) ** 1.6 + .030 * ragged(a, 5., fine=1.5)

    def over(a):
        return .715 + .24 * abs(near(a, pi + .06) / .33) ** 1.4 + .018 * ragged(a, 6., fine=1.5)

    def side(a):
        return .925 + .022 * ragged(a, 8.)

    def flap(a):
        return .925 - .018 * near(a, -.72) + .006 * ragged(a, 5.)

    def long(a):
        return .640 + .26 * abs(near(a, -.20) / .20) ** 1.7 + .026 * ragged(a, 7., fine=1.6)

    def short(a):
        return .825 + .16 * abs(near(a, -.13) / .21) ** 1.5 + .024 * ragged(a, 9., fine=1.6)
    return {'tails': (SHIRT, -pi, pi, tails, 0., 72, 9, 1., .016, 17, 0.),
            'under': (RAG, -1.36, -.26, under, .008, 22, 10, 3., .005, 9, .0055),
            'behind': (FELT, pi - 1.17, pi + .52, behind, .027, 30, 12, 4., .017, 11, 0.),
            'tail': (RAG, pi - .31, pi + .23, tail, .017, 14, 18, 5., .004, 7, .0066),
            'over': (RAG, pi - .27, pi + .39, over, .021, 14, 12, 6., .004, 7, .0060),
            'side': (FELT, .95, 2.20, side, .012, 18, 7, 8., .007, 8, 0.),
            'flap': (FELT, -1.26, -.21, flap, .015, 24, 13, 5., .006, 7, 0.),
            'long': (RAG, -.40, .00, long, .021, 11, 20, 7., .003, 9, .0062),
            'short': (RAG, -.34, .08, short, .026, 11, 12, 9., .003, 9, .0062)}


def tails(g):
    """Everything that hangs from the waist: the tails of the shirt, the long
    right front of the vest, and the torn strips before and behind."""
    b = g.b
    pieces = hems()

    def top(a):
        return b.y + b.h * (.125 + .012 * sin(a + 1.1))
    faces = {}
    for name, (cloth, a0, a1, hem, off, n, m, seed, flute, count, crinkle) in pieces.items():
        def at(u, v, a0=a0, a1=a1, hem=hem, off=off, seed=seed, flute=flute, count=count, crinkle=crinkle):
            a = a0 + (a1 - a0) * u
            low = b.y * hem(a)
            y = low + (top(a) - low) * v
            wave = flute * sin(count * a + seed) * (1 - v) ** .8 + crinkle * sin(58 * a + 3 * v + seed + 1.5 * sin(9 * v)) * (.35 + .65 * (1 - v))
            return fall(g, a, y, off + wave)
        faces[name] = slab(g, n, m, at, cloth, .0016, edges=())
    core = axis(g)
    # The long front is worked like the rest of the vest.
    fern(g, faces['flap'], (.60, .10), .21, -1, core=core)
    blanket(g, faces['flap'], 'v0', 34, .055, THREAD, core=core)
    blanket(g, faces['flap'], 'u1', 22, .07, THREAD, core=core, hi=.9)
    # So is the felt behind: a fern above its point and the same stitches along its torn edge.
    fern(g, faces['behind'], (.50, .10), .20, 1, core=core, thick=.0032)
    fern(g, faces['behind'], (.24, .30), .15, -1, core=core, thick=.0030)
    blanket(g, faces['behind'], 'v0', 34, .050, THREAD, core=core, radius=.0017)

    # The simulated skirt reaches as low as the longest piece at each angle.
    def lowest(a):
        return min(hem(a) for cloth, a0, a1, hem, *rest in pieces.values() if abs(near(a, (a0 + a1) / 2)) <= (a1 - a0) / 2)

    def skirt(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * min(lowest(a + d) for d in (-.12, 0, .12))
        return fall(g, a, low + (b.y + .205 * b.h - low) * v, .012)
    g.skirt = skirt

    # A rope of twisted thorn twigs hangs in a swag from the sash to the left hip.
    def rope(t, k):
        a = 2 * pi * t - pi
        y = b.y + b.h * (.060 - .075 * exp(-(near(a, .95) / .85) ** 2) - .020 * cos(a - .9))
        twist = 2 * pi * (38 * t + k / 2)
        return fall(g, a, y + .0045 * g.s * sin(twist), .036 + .0045 * cos(twist))
    for k in (0, 1):
        g.points(150, lambda t: rope(t, k), .0041, WITHY if k else STRAW)
    if g.level < 2:
        for j in range(26):
            t = (j + .37 * sin(j * 5.1)) / 26
            root = rope(t, 0)
            out = unit(fall(g, 2 * pi * t - pi, root[1], .06) - root)
            g.tube([root, root + g.s * (.011 * out + np.array([0, .008 * sin(j * 2.3), 0]))], .0016, WITHY, 3)


def shawl(g):
    """A felt shawl down the back, and the ends of it that lie over the arms.

    It hangs free from under the cape in deep waves, high on the left hip and
    falling to a point below the seat on the right, and follows the simulated
    mantle. Each end is cut round the back of its sleeve and moves with the
    arm, so nothing is stretched across the armpit. Returns where its vertices
    begin."""
    b = g.b
    s = g.s
    split = b.width * 1.10
    tip = np.array([-.050 * s, b.y * .815])
    left, right = b.y + .17 * b.h, b.y + .055 * b.h

    def crest(x):
        return b.y + b.h * (.80 - .05 * (x / b.width) ** 2)

    def low(x):
        if x >= tip[0]:
            share, end = min(1., (x - tip[0]) / (split - tip[0])), left
        else:
            share, end = min(1., (tip[0] - x) / (split + tip[0])), right
        wave = .030 * s * sin(8 * x / split + 1.3) * (1 - share ** 4) * min(1., share * 5)
        return tip[1] + (end - tip[1]) * share ** .82 + wave + .008 * s * ragged(7 * x / split, 2., fine=.7) * (1 - share ** 6)

    def rest(x, y, wide, v, lift):
        """A point of the back panel at this place, resting on whatever is already behind the wearer there."""
        z = b.point(pi, max(-.24, min((y - b.y) / b.h, .87)), .05)[2] - .020 * s * wide ** 2
        z += s * (.040 * sin(12 * wide + 2.0 * v + .6) + .014 * cos(25 * wide - 3 * v)) * (1 - v) ** .45 * min(1., (1 - v) * 6)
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

    def middle(u, v):
        x = -split + 2 * split * u
        bottom = low(x)
        return rest(x, bottom + (crest(x) - bottom) * v, x / split, v, .010)
    g.mantle = middle
    start = len(g.p)
    with group(g, 2):
        face = slab(g, 50, 26, middle, FELT, .0032, flip=True, edges=(0, 1, 2))
        behind = lambda q: q - np.array([0., 0., 1.])
        fern(g, face, (.30, .20), .25, 1, core=behind, thick=.0034)
        fern(g, face, (.70, .36), .19, -1, core=behind, thick=.0032)
        fern(g, face, (.47, .50), .16, 1, core=behind, thick=.0030)
        blanket(g, face, 'v0', 80, .030, THREAD, core=behind, radius=.0017)
    with group(g, 3):
        for side in (1, -1):
            def wing(u, v, side=side):
                t = .03 + .40 * u
                under = -2.45 + .50 * u
                angle = .40 + (under - .40) * (1 - v)
                q = on_arm(g, side, t, angle, .033 + .004 * sin(7 * u + 3 * v) + .004 * ragged(5 * u, 3. + side, fine=.5) * (1 - v) ** 3)
                q[1] -= .022 * s * (1 - v) ** 2 * u
                return q
            face = slab(g, 14, 18, wing, FELT, .0032, flip=side > 0, edges=(1, 2, 3))
            if side < 0:
                cut = Drape.arm(g, side)
                core = lambda q, cut=cut: cut.center(.25)
                blanket(g, face, 'u1', 26, .06, THREAD, core=core)
                blanket(g, face, 'v0', 14, .05, THREAD, core=core)
                fern(g, face, (.55, .30), .15, 1, core=core, thick=.0028)
    return start


def cape(g, env):
    """A cape of woven withies over the shoulders and the upper back.

    The shape bridges the chest and the tops of the arms, then settles on
    whatever the wearer already has on. Angles run round the neck from the
    front; the left shoulder is a quarter turn. It is fullest behind and over
    the left arm, where it hangs to the elbow, and both ends are drawn in to
    one bound knot low on the right of the chest, leaving the throat open."""
    b, s, r = g.b, g.s, g.b.r
    centre = np.array([0., b.y + .79 * b.h, .5 * (b.point(0, .79, 0)[2] + b.point(pi, .79, 0)[2])])
    y = r.pos[:, 1]
    chest = np.isin(r.major, ['Spine2_M', 'Chest_M', 'Neck_M', 'Scapula_L', 'Scapula_R']) & (y > b.y + .38 * b.h) & (y < b.y + b.h)
    cloud = [r.pos[chest]]
    for side, far in ((1, .54), (-1, .40)):
        cut = Drape.arm(g, side)
        upper = np.char.startswith(r.major, 'Shoulder_' + ('L' if side > 0 else 'R'))
        along = (r.pos - cut.sh) @ unit(cut.wr - cut.sh) / np.linalg.norm(cut.wr - cut.sh)
        cloud.append(r.pos[upper & (along < far)])
    planes = Drape.hull(np.vstack(cloud).astype(float))
    turn = np.radians([-180, -150, -120, -90, -60, -38, -17, 5, 35, 60, 90, 120, 150, 180])
    low = CubicSpline(turn, np.radians([-64, -60, -38, 4, -2, -20, -31, -33, -36, -38, -25, -48, -61, -64]), bc_type='periodic')
    high = CubicSpline(turn, np.radians([36, 37, 40, 43, 28, -3, -21, -6, 14, 30, 43, 40, 37, 36]), bc_type='periodic')
    bulk = CubicSpline(turn, [.070, .064, .050, .040, .030, .017, .010, .024, .040, .056, .074, .068, .070, .070], bc_type='periodic')
    n, m = 96, 18

    def design(u, v):
        a = 2 * pi * u - pi
        lift = float(high(a) + (low(a) - high(a)) * v)
        ray = np.array([cos(lift) * sin(a), sin(lift), -cos(lift) * cos(a)])
        swell = sin(pi * (.03 + .80 * v)) ** .55
        return centre + ray * (Drape.reach(planes, centre, ray) + s * (.012 + float(bulk(a)) * swell))
    shell = np.array([[design(i / n, j / m) for i in range(n + 1)] for j in range(m + 1)])
    shell = Drape.settle(shell, env, .012 * s, rounds=9, closed=True)
    at = sampler(shell, closed=True)
    out = Drape.normals(shell, closed=True, smooth=3)
    if (out * (shell - centre)).sum() < 0:
        out = -out
    lean = sampler(out, closed=True)

    def rise(u, v, h):
        return at(u, v) + unit(lean(u, v)) * h * s
    a, c = max(24, round(72 * g.rate)), max(6, round(14 * g.rate))
    start = len(g.p)
    g.grid(a, c, lambda u, v: at(u, v), SHADE)
    outward(g, start, lambda q: centre)
    # Turn both rims in towards the body so nobody sees under the cape.
    # The lip at the neck is seen from above and the outer one from below.
    for v, seen in ((0., 1.), (1., -1.)):
        def lip(u, w, v=v):
            rim = at(u, v)
            inward = centre - rim
            inward[1] = 0
            drop = np.array([0, -.012 * s * sin(pi * w) * v, 0])
            return env.clear([rim + unit(inward) * .05 * s * w + drop], .004 * s)[0] if w else rim
        start = len(g.p)
        g.grid(a, 3, lip, SHADE, False, (0, .88, 1, .12))
        outward(g, start, lambda q, seen=seen: q - np.array([0, seen, 0]))
    g.tall = lambda u: float(np.linalg.norm(at(u, 1.) - at(u, 0.)))
    return at, rise, lean


KNOT = (radians(-17) + pi) / (2 * pi)


def weave(g, rise):
    """Withies that cross one another on the slant all round the cape, each
    passing over one and under the next, with a twisted bundle at either rim.
    All of them run into the knot on the right of the chest and are bound there."""
    rng = np.random.default_rng(7)
    shades = [WITHY, WITHY, STRAW, WITHY, BARK]
    sides = 3
    rods = 32 if g.level < 2 else 18 if g.level < 3 else 8
    for k in range(rods):
        thick = rng.uniform(.0036, .0052)
        middle = (k + .5) / rods
        sway = rng.uniform(.10, .26) * (1 if k % 2 else -1), int(rng.integers(2, 5)), rng.uniform(0, 6)
        ripple = rng.uniform(.006, .016), int(rng.integers(3, 7)), rng.uniform(0, 6)

        def withy(t, k=k, thick=thick, middle=middle, sway=sway, ripple=ripple):
            # Every rod comes level into the knot and leaves it level.
            slack = min(1., abs(near(2 * pi * t, 2 * pi * KNOT)) / .55) ** 1.2
            v = middle + slack * (sway[0] * sin(2 * pi * sway[1] * (t - KNOT) + sway[2] * 0) + ripple[0] * sin(2 * pi * ripple[1] * t + ripple[2]))
            over = 1.1 + .8 * cos(2 * pi * 11 * t + pi * k)
            return rise(t, min(.975, max(.025, v)), thick * over)
        g.tube([withy(t) for t in np.linspace(0, 1, 97)], thick, shades[k % 5], sides)
    # More short rods go where the cape is deepest.
    spots = np.linspace(0, 1, 97)[:-1]
    depth = np.array([g.tall(u) for u in spots]) ** 2
    for j in range(15 if g.level < 2 else 8 if g.level < 3 else 0):
        start, span = rng.choice(spots, p=depth / depth.sum()) - .08, rng.uniform(.10, .24)
        level, climb = rng.uniform(.12, .88), rng.uniform(-.9, .9)
        thick = rng.uniform(.0040, .0054)
        phase = rng.uniform(0, 6)

        def stray(t, start=start, span=span, level=level, climb=climb, thick=thick, phase=phase):
            v = min(.97, max(.03, level + climb * (t - .5) + .03 * sin(5 * t + phase)))
            return rise(start + span * t, v, thick * (.3 + 2.6 * sin(pi * t) ** .5) + .003 * sin(9 * t + phase))
        g.tube([stray(t) for t in np.linspace(0, 1, max(9, round(80 * span)))], thick, shades[(j + 2) % 5], 4)
    # Both rims are bundles of thick rods that turn slowly round one another.
    for v, strands, thick in ((.972, 3, .0062), (.03, 2, .0050)):
        for k in range(strands if g.level < 3 else 2):
            def rod(t, v=v, k=k, strands=strands, thick=thick):
                wind = 2 * pi * (2 * t + k / strands)
                return rise(t, v + .021 * cos(wind), thick * (1.1 + 1.15 * (1 + sin(wind))) + .002 * sin(2 * pi * 9 * t + k))
            g.tube([rod(t) for t in np.linspace(0, 1, 73)], thick, shades[(k + 1) % 5], 4)
    if g.level < 3:
        # Bound with a few turns of split withy, the cut ends standing out beyond.
        for k in range(8):
            u = KNOT + (k - 3.5) * .0058
            g.tube([rise(u + .003 * sin(7 * v + k), v, .0190 * sin(pi * min(1, max(0, v))) ** .4 + .002 * sin(k * 2.2)) for v in np.linspace(-.30, 1.30, 17)], .0048, STRAW, 5)
        for k in range(9):
            v = .15 + .70 * rng.random()
            reach = rng.uniform(.030, .075)
            root = rise(KNOT - .012, v, .012)
            way = unit(rise(KNOT - .030, v + rng.uniform(-.5, .5), .020 + reach) - root)
            g.tube([root, root + way * reach * .6 * g.s + np.array([0, .004 * g.s, 0]), root + way * reach * g.s], rng.uniform(.0036, .0048), shades[k % 5], sides)


def growth(g, at, rise, lean):
    """Buds, fiddleheads and hawthorn blossom coming out of the basket."""
    from Insignia import blossom
    s = g.s
    rng = np.random.default_rng(11)
    if g.level > 2:
        return

    def place(a, v):
        return (radians(a) + pi) / (2 * pi), v
    # Leaf buds on short shoots, mostly behind the left shoulder.
    for a, v in [(96, .86), (112, .70), (128, .93), (148, .55), (171, .30), (-165, .78), (-140, .46), (-118, .88), (80, .50), (64, .90), (20, .88), (154, .97), (-176, .97), (132, .22)][::1 if g.level < 2 else 2]:
        u, v = place(a, v)
        root, tip = rise(u, v, .004), rise(u + rng.uniform(-.012, .012), v + rng.uniform(-.05, .05), .040)
        g.tube([root, (root + tip) / 2 + unit(lean(u, v)) * .006 * s, tip], .0024, LEAF, 4)
        across = unit(np.cross(lean(u, v), [0, 1, 0]))
        up = unit(np.cross(across, lean(u, v)))
        for k in (-1, 1):
            def leaf(x, y, k=k, tip=tip, across=across, up=up, u=u, v=v):
                wide = .013 * sin(pi * y) ** .7 * (2 * x - 1)
                return tip + s * ((.6 * k * across + .8 * up) * .038 * y + (across * .8 - k * .6 * up) * wide + unit(lean(u, v)) * (.004 * sin(pi * y) - .003 * abs(2 * x - 1)))
            for flip in (False, True):
                start = len(g.p)
                g.grid(2, 4, lambda x, y: leaf(x, y) + unit(lean(u, v)) * (.0007 * s if flip else 0), LEAF)
                outward(g, start, (lambda q: q - lean(u, v)) if flip else (lambda q: q + lean(u, v)))
    # Fern fiddleheads uncurling from the left side and the back.
    for a, v, turn in [(100, .93, 1), (118, .80, -1), (-158, .25, 1), (166, .52, -1), (74, .97, 1)][::1 if g.level < 2 else 2]:
        u, v = place(a, v)
        root = rise(u, v, .003)
        out = unit(lean(u, v))
        across = unit(np.cross(out, [0, 1, 0])) * turn
        up = unit(np.cross(across, out)) * turn
        def curl(t, root=root, out=out, across=across, up=up):
            spin = 2 * pi * 1.6 * t ** 1.3
            reach = .019 * (1 - .78 * t)
            stem = out * (.012 + .040 * min(1, t / .45)) + up * .024 * min(1, t / .45)
            return root + s * (stem * (1 if t < .45 else 1) + (t > .45) * (reach * (cos(spin) * up + sin(spin) * across) - .019 * up))
        g.tube([curl(t) for t in np.linspace(0, 1, 26)], .0041, LEAF, 5)
    # Hawthorn in flower across the back.
    detailed = g.full
    g.full = False
    for a, v, size in [(152, .36, 1.15), (158, .44, 1.0), (-172, .62, 1.2), (176, .70, 1.05), (-146, .80, 1.1), (140, .58, .95), (-150, .30, .9)][::1 if g.level < 2 else 2]:
        u, v = place(a, v)
        blossom(g, rise(u, v, .013), lean(u, v), size, petal, gold)
    g.full = detailed


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        shirt(g, neck)
        vest(g)
        strap(g)
        sash(g)
        cowl(g)
    fitted = len(g.p)
    with group(g, 1):
        tails(g)
    g.support()
    start = shawl(g)
    env = Envelope(g.b)
    env.lay(g, 0, fitted)
    env.lay(g, start)
    with group(g, 3):
        at, rise, lean = cape(g, env)
        weave(g, rise)
        growth(g, at, rise, lean)
    with group(g, 0):
        # The cup of the Fisher King, pinned where the cape crosses the heart.
        if g.level < 3:
            from Insignia import brooch
            pin = len(g.p)
            brooch(g, .34, .715, .075, gold, 1.9)
            g.pin = (pin, len(g.p))


def trousers(g, leg):
    """Rough brown wool, loose and much creased, pushed into the tops of the
    boots. A thorn is stitched in red down the right thigh."""
    s, k, h = g.s, leg.knee, leg.hip
    WOOL, SEAM = brown, belt
    tuck = k * .935

    def ease(angle, y, side):
        t = leg.t(y)
        if y < tuck - k * .03:
            return .0050
        swell = .017 + .009 * exp(-((t - 1.06) / .16) ** 2) + .006 * exp(-((t - 1.45) / .30) ** 2) - .009 * blend(t, 1.62, 1.95)
        # Pushed-down cloth lies in rings above the boot and behind the knee.
        rings = sin(46 * t + 1.6 * cos(2 * angle + side) + 2.1 * side) + .55 * sin(71 * t + 3 * angle + side)
        swell += .0040 * rings * (.40 + 1.1 * exp(-((t - 1.04) / .20) ** 2) + .5 * exp(-((t - 1.62) / .14) ** 2))
        swell += .0028 * sin(4 * angle + 6 * t + side) * blend(t, 1.0, 1.3)
        return .0050 + (swell - .0050) * blend(y, tuck - k * .03, tuck + k * .05)
    leg.cloth(WOOL, ease, 40, 62)
    for side in (-1, 1):
        if g.level < 3:
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0008) for y in np.linspace(tuck, leg.waist, 46)], .0024, SEAM, 4)
    if g.level < 3:
        def thorn(t, across=0., along=0.):
            y = k + (h - k) * (.14 + .62 * t + along)
            angle = .42 + .10 * t + .13 * sin(t * 9) + .05 * cos(t * 21) + across
            return leg.at(-1, angle, y, ease(angle, y, -1), .0036)
        g.tube([thorn(t) for t in np.linspace(0, 1, 37)], .0034, red, 6)
        for j in range(10):
            t = .05 + .095 * j
            sign = (-1) ** j
            g.tube([thorn(t, sign * w * .34, .060 * w * w) for w in np.linspace(0, 1, 8)], .0022, red, 4)
            if g.level < 2 and j % 2:
                g.tube([thorn(t + .045, -sign * w * .20, .030 * w) for w in np.linspace(0, 1, 5)], .0017, red, 4)


def shoes(g, foot):
    """Tall soft boots, much wrinkled, with a broad cuff turned down below the
    knee and worked with a vine. A strap lies round the ankle."""
    s, leg = g.s, foot.leg
    k = leg.knee
    HIDE, CUFF, SOLE, SEAM, VINE = brown, suede, belt, cord, quilt
    top = k * .935
    ankle = foot.ankle + .050 * s
    long = foot.long + .024 * s
    back = foot.back + .012 * s
    thick = .014 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        def loose(angle, v, side=side):
            # Soft leather sinks into folds, most of them above the ankle.
            folds = sin(24 * v + 2 * cos(3 * angle - 4 * v) + side) + .45 * sin(43 * v + 2 * angle)
            return max(.0070, .0150 + .0072 * folds * (.40 + .9 * exp(-(v / .30) ** 2) + .5 * exp(-((v - .62) / .2) ** 2)) * min(1, v * 7) + .0026 * cos(9 * angle + 3 * v))

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            y = ankle + (top - ankle) * v
            return leg.at(side, angle, y, loose(angle, v), lift)
        g.patch(44, 26, shaft, HIDE, side < 0)

        # The cuff is turned down from the top and stands away from the leg below.
        def cuff(u, v, side=side):
            angle = 2 * pi * u
            y = top - k * .205 * (1 - v) * (1 + .05 * sin(angle + side))
            return leg.at(side, angle, y, loose(angle, 1.) + .004, .004 + .017 * (1 - v) ** .8 + .002 * sin(5 * angle + 3 * v))
        face = slab(g, 44, 7, cuff, CUFF, .0034, flip=side < 0, edges=(2,))
        g.patch(44, 2, lambda u, v: cuff(u, 1.) + (shaft(u, .97, -.004) - cuff(u, 1.)) * v, CUFF, side < 0)
        if g.level < 3:
            # A vine runs round the cuff, throwing a curl up and a curl down by turns.
            out = lambda q, side=side: leg.middle(side, q[1])
            couch(g, face, [(u, .50 + .16 * sin(2 * pi * 4 * u)) for u in np.linspace(0, 1, 49)], .0026, VINE, core=out)
            wide, tall = Drape.span(face)
            for j in range(8):
                u = (j + .5) / 8
                sign = 1 if j % 2 else -1
                root = np.array([u, .50 + .16 * sin(2 * pi * 4 * u)])
                coil = crozier((0, 0), (.6, sign * .8), .020 * s, sign, 1.2, 12)
                couch(g, face, [(root[0] + x / wide, root[1] + y_ / tall) for x, y_ in coil], .0021, VINE, core=out)
            g.tube([shaft(.0, v, .0016) for v in np.linspace(.10, .78, 22)], .0020, SEAM, 4)

        # The foot: a round toe a little turned up, and a stout sole with a low heel.
        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.74 + .28 * blend(f, .10, .62) - .12 * blend(f, .78, 1.)) + .007 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .66
            lift = .010 * s * blend(f, .78, 1.) ** 2
            return np.array([side * (.5 * (inner + outer) + half * spread), lift, back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0035 * s)
            q[1] += thick
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + (.028 + .008 * blend(f, .6, .2)) * s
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
            return shaft(.5 - u, 0.)
        upper = Drape.through([welt, wall, girth, collar])
        g.patch(44, 18, upper, HIDE, side > 0)

        def sole(u, v):
            q, f = plan(u, .0035 * s)
            q[1] = (q[1] + thick) * v - .001 * (1 - v) + (0 if v else .006 * s * blend(f, .30, .36) * (1 - blend(f, .80, 1.)))
            return q
        g.patch(44, 3, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            middle = np.array([side * ax, q[1], back - .5 * long])
            return q + (middle - q) * v
        g.patch(44, 4, tread, SOLE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0030, SOLE)
            g.stitch(lambda u, v: welt(u) + [0, .004 * s, 0], 0, 54, SEAM, r=.0011)
            g.points(21, lambda t: upper(.5, .12 + .80 * t) + [0, .0014 * s, 0], .0018, SEAM)
        # A strap passes round the ankle, low over the instep and high behind the heel.
        def band(u, v, side=side):
            angle = 2 * pi * u
            y = ankle + (.012 + .030 * v + .010 * (1 - cos(angle))) * s
            return leg.at(side, angle, y, .0135 + .0048 * 1.6, .0030 + .0012 * sin(pi * v))
        g.patch(40, 3, band, CUFF, side < 0)
        if g.level < 3:
            for v in (0., 1.):
                g.ring(band, v, .0017, SOLE)


def head(g, at):
    """A circlet of twisted hedge twigs with a few hawthorn leaves and two flowers."""
    from Insignia import blossom

    def ring(a, d, add=.005):
        return at(a, d, add)
    middle = (at(0, 0, 0) + at(pi, 0, 0)) / 2

    def core(q):
        return np.array([middle[0], q[1], middle[2]])

    def ring_leaf(leaf, u, v, under):
        q = leaf(u, v)
        return q + unit(core(q) - q) * .0007 * g.s * under
    if g.level > 2:
        # From far away the twigs are one brown band.
        g.patch(40, 2, lambda u, v: ring(2 * pi * u - pi, (v - .5) * .016, .006), brown)
    for k in range(3):
        g.points(117, lambda t: ring(2 * pi * t, .010 * sin(2 * pi * 8 * t + k * 2.095), .008 + .0042 * cos(2 * pi * 8 * t + k * 2.095)), .0043 if k else .0050, (brown, cord, brown)[k])
    count = (9, 9, 6, 4, 3)[g.level]
    for i in range(count):
        turn = 2 * pi * (i + .35 * sin(3.1 * i)) / count
        for sign in (-1, 1):
            def leaf(u, v):
                x = 2 * u - 1
                wide = .0125 * sin(pi * v) ** .65 * (1 - .15 * cos(6 * pi * v))
                return ring(turn + sign * (.05 + .25 * v) + .02 * sin(pi * v), .004 + sign * (.016 * v) + .020 * v + wide * x * .9,
                            .012 + .010 * v + .006 * (1 - .66 * abs(x)) * sin(pi * v))
            for under in (0, 1):
                start = len(g.p)
                g.patch(5, 9, lambda u, v: ring_leaf(leaf, u, v, under), rose)
                outward(g, start, (lambda q: 2 * q - core(q)) if under else core)
            if g.level < 2:
                g.tube([leaf(.5, v) for v in np.linspace(.05, .94, 10)], .0007, cord, 4)
    if g.level < 3:
        for a, size in ((.62, 1.0), (-.95, .9)):
            blossom(g, ring(a, .004, .020), [sin(a), .12, -cos(a)], size, petal, gold, outward=True)
    else:
        for a in (.62, -.95):
            g.bead(ring(a, .004, .022), .008, petal)
