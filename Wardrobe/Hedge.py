"""The Hedgewalker, cut from its concept sheet in art/Armour/May King.

A cream shirt with the sleeves rolled above the elbow, an open moss felt vest
stitched with ferns, a wide sash with hanging tails, a pointed felt shawl down
the back and a nest of woven withies over the shoulders, where the companion
sits. Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians

import numpy as np
from scipy.interpolate import CubicSpline

from model import unit, orange, brown, linen, wine, rose, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, ragged

SHIRT, FELT, SASH, FRINGE = linen, willow, suede, ivory
WITHY, STRAW, SHADE, STRAP = brown, cord, belt, orange
LEAF, BARK = rose, wine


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


def shirt(g):
    def folds(a, v):
        return (.0042 * sin(13 * a + v * 1.6) + .0026 * sin(24 * a - v)) * (1 - .6 * v)
    start = len(g.p)
    g.wrap(.035, 1.008, SHIRT, .007, wave=folds, m=20, n=56)
    g.tucked = [(start, len(g.p))]
    # The placket and its horn buttons show between the fronts of the vest.
    pt = g.b.point
    g.wrap(.31, .93, SHIRT, .0105, span=(-.048, .048), n=4, m=20)
    if g.level < 3:
        for t in (.40, .50, .60, .70, .79):
            g.bead(pt(0, t, .014), (.0052, .0052, .0026), STRAW)


def vest(g):
    """Two felt fronts, and a plain back and sides that the shawl and the nest cover."""
    pt = g.b.point

    def opening(t):
        return .20 + .17 * blend(t, .50, .95)

    def seam(t):
        return 1.45 - .40 * blend(t, .56, .74) + .45 * blend(t, .78, .90)

    def front(side):
        low = .168 if side > 0 else .15

        def at(u, v):
            edge = low + (.020 * u if side > 0 else 0)
            t = edge + (.955 - .075 * u - edge) * v
            a = opening(t) + (seam(t) - opening(t)) * u
            # The left front hangs outside the sash to the hip. The right one
            # is caught under it and comes out below as the long panel.
            hang = (.044 * (1 - blend(t, .30, .40)) + .008 * (1 - v) ** 2) if side > 0 else 0
            fold = .0028 * sin(9 * a + 3 * v) * (1 - v)
            return pt(side * a, t, .021 + hang + fold)
        if side < 0:
            return slab(g, 18, 32, lambda u, v: at(1 - u, v), FELT, .0032)
        return slab(g, 18, 32, at, FELT, .0032)
    fronts = {side: front(side) for side in (1, -1)}

    def top(a):
        return (.56 - .20) + .37 * (1 - blend(abs(a - pi), 1.0, 1.32))
    g.wrap(.20, .56, FELT, .018, span=(1.45, 2 * pi - 1.45), hi=lambda a: top(a) - .36, n=44, m=16)
    return fronts


def sash(g):
    """A long cloth wound four times round the waist, each turn lying across the last."""
    start = len(g.p)
    for k in range(4):
        low = .092 + .043 * k

        def tilt(a, k=k):
            return .030 * sin(a + .9 + 1.9 * k) + .008 * sin(3 * a + k)

        def crush(a, v, k=k):
            roll = .0075 * sin(pi * v) ** .6
            return roll + .0052 * sin(11 * v + 3 * sin(2 * a + k) + 5 * a) + .003 * cos(7 * a + k)
        g.wrap(low, low + .092, SASH, .037 + .004 * k + .004 * (k % 2), hem=tilt, hi=tilt, wave=crush, n=64, m=8)
    g.band_range = (start, len(g.p))
    # Tied off on the right hip: a flat knot with the two ends turned through it.
    pt = g.b.point
    for da, dt, size in [(0, 0, (.034, .030, .017)), (-.085, .020, (.026, .019, .014)), (.075, -.022, (.024, .021, .014))]:
        g.bead(pt(-.62 + da, .200 + dt, .056), size, SASH)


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


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


# The pieces that hang from the sash, from the skin outwards. Heights are
# shares of the hip height, so the lengths follow the leg and not the torso.
#   name: (cloth, from angle, to angle, hem, how far out, columns, rows, seed)
def hems(b):
    def shirt(a):
        return .805 + .018 * ragged(a, 1.) + .012 * sin(2 * a + .8)

    def green(a):
        return .79 + .040 * ragged(a, 3., fine=.6)

    def olive(a):
        return .775 - .195 * exp(-(near(a, pi - .06) / .17) ** 2) + .026 * ragged(a, 4.)

    def panel(a):
        return .735 + .10 * abs(near(a, -.74) / .56) ** 1.35 + .008 * ragged(a, 5.)

    def fringe(a):
        return .565 + .11 * abs(near(a, -.16) / .20) ** 1.6 + .020 * ragged(a, 6., fine=1.6)

    def end(a):
        return .70 + .08 * abs(near(a, -.34) / .2) ** 1.4 + .012 * ragged(a, 7., fine=1.5)

    def side(a):
        return .845 + .022 * ragged(a, 8.)

    def knot(a):
        return .80 + .05 * abs(near(a, -.60) / .12) + .01 * ragged(a, 9., fine=2.)
    return [(SHIRT, -pi, pi, shirt, 0., 80, 10, 1.),
            (FELT, pi - 1.25, pi + 1.25, green, .009, 36, 9, 3.),
            (FRINGE, pi - .62, pi + .50, olive, .015, 24, 15, 4.),
            (FELT, .95, 2.20, side, .012, 18, 7, 8.),
            (FELT, -1.30, -.18, panel, .013, 22, 13, 5.),
            (SASH, -.54, -.14, end, .019, 10, 12, 7.),
            (FRINGE, -.36, .04, fringe, .024, 12, 18, 6.),
            (SASH, -.72, -.48, knot, .030, 7, 8, 9.)]


def tails(g):
    b = g.b
    pieces = hems(b)

    def top(a):
        return b.y + b.h * (.125 + .012 * sin(a + 1.1))
    for cloth, a0, a1, hem, off, n, m, seed in pieces:
        def at(u, v, a0=a0, a1=a1, hem=hem, off=off, seed=seed):
            a = a0 + (a1 - a0) * u
            low = b.y * hem(a)
            y = low + (top(a) - low) * v
            return fall(g, a, y, off + .0035 * sin(7 * a + seed) * (1 - v))
        slab(g, n, m, at, cloth, .0016, edges=())

    # The simulated skirt reaches as low as the longest piece at each angle.
    def lowest(a):
        return min(hem(a) for cloth, a0, a1, hem, *rest in pieces if abs(near(a, (a0 + a1) / 2)) <= (a1 - a0) / 2)

    def skirt(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * min(lowest(a + d) for d in (-.12, 0, .12))
        return fall(g, a, low + (b.y + .205 * b.h - low) * v, .012)
    g.skirt = skirt

    # A rope of twisted thorn twigs slung low across the hips.
    def rope(t, k):
        a = 2 * pi * t - pi
        y = b.y + b.h * (.030 - .055 * cos(a - .9))
        twist = 2 * pi * (38 * t + k / 2)
        return fall(g, a, y + .0045 * g.s * sin(twist), .034 + .0045 * cos(twist))
    for k in (0, 1):
        g.points(150, lambda t: rope(t, k), .0041, WITHY if k else STRAW)
    if g.level < 2:
        for j in range(26):
            t = (j + .37 * sin(j * 5.1)) / 26
            root = rope(t, 0)
            out = unit(fall(g, 2 * pi * t - pi, root[1], .06) - root)
            g.tube([root, root + g.s * (.011 * out + np.array([0, .008 * sin(j * 2.3), 0]))], .0016, WITHY, 3)


def shawl(g):
    """A felt triangle down the back, and the ends of it that lie over the arms.

    The triangle hangs free from under the nest and follows the simulated
    mantle. Each end is cut round the back of its sleeve and moves with the
    arm, so nothing is stretched across the armpit. Returns where its
    vertices begin."""
    b = g.b
    s = g.s
    split = b.width * 1.02
    tip = np.array([-.03 * s, b.y - .11 * b.h])
    corner = b.y + .56 * b.h

    def crest(x):
        return b.y + b.h * (.80 - .05 * (x / b.width) ** 2)

    def low(x):
        share = min(1., abs(x - tip[0]) / (split - abs(tip[0])))
        tear = .017 * s * ragged(7 * x / split, 2., fine=.7) * (1 - share ** 6)
        return tip[1] + (corner - tip[1]) * share ** 1.08 + tear

    def rest(x, y, wide, v, lift):
        """A point of the back panel at this place, resting on whatever is already behind the wearer there."""
        z = b.point(pi, max(-.24, min((y - b.y) / b.h, .87)), .05)[2] - .020 * s * wide ** 2
        z += s * (.009 * sin(9 * wide + 2 * v) + .005 * cos(17 * wide - 3 * v)) * (1 - v) ** .7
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

    def spread(x, v, lift=.010):
        bottom = low(x)
        return rest(x, bottom + (crest(x) - bottom) * v, x / split, v, lift)

    def middle(u, v):
        return spread(-split + 2 * split * u, v)
    g.mantle = middle
    start = len(g.p)
    with group(g, 2):
        if g.level < 3:
            # A yellowed layer torn shorter on the left shows below the felt.
            # It lies under the felt and is rested on the coat where it hangs.
            def under(u, v):
                wide = (2 * u - 1) * .94
                x = wide * split
                bottom = low(x)
                y = bottom + (crest(x) - bottom) * v * .80
                y -= (.050 + .028 * sin(3 * wide + 1.) + .024 * ragged(9 * wide, 5., fine=.8)) * s * (1 - v) ** 1.5
                return rest(x, y, wide, v * .8, 0.)
            slab(g, 30, 12, under, FRINGE, .0016, flip=True, edges=())
        slab(g, 36, 30, middle, FELT, .0032, flip=True, edges=(0, 1, 2))
    with group(g, 3):
        for side in (1, -1):
            def wing(u, v, side=side):
                t = .03 + .40 * u
                under = -2.45 + .50 * u
                angle = .40 + (under - .40) * (1 - v)
                q = on_arm(g, side, t, angle, .033 + .004 * sin(7 * u + 3 * v) + .004 * ragged(5 * u, 3. + side, fine=.5) * (1 - v) ** 3)
                q[1] -= .022 * s * (1 - v) ** 2 * u
                return q
            slab(g, 14, 18, wing, FELT, .0032, flip=side > 0, edges=(1, 2, 3))
    return start


def nest(g, env):
    """A basket of woven withies over the shoulders and the upper back.

    The shape bridges the chest and the tops of the arms, then settles on
    whatever the wearer already has on. Angles run round the neck from the
    front; the left shoulder is a quarter turn. It is fullest on the left
    shoulder and across the back, and narrows to a bound knot on the right
    of the chest."""
    b, s, r = g.b, g.s, g.b.r
    centre = np.array([0., b.y + .79 * b.h, .5 * (b.point(0, .79, 0)[2] + b.point(pi, .79, 0)[2])])
    y = r.pos[:, 1]
    chest = np.isin(r.major, ['Spine2_M', 'Chest_M', 'Neck_M', 'Scapula_L', 'Scapula_R']) & (y > b.y + .38 * b.h) & (y < b.y + b.h)
    cloud = [r.pos[chest]]
    for side, far in ((1, .46), (-1, .38)):
        cut = Drape.arm(g, side)
        upper = np.char.startswith(r.major, 'Shoulder_' + ('L' if side > 0 else 'R'))
        along = (r.pos - cut.sh) @ unit(cut.wr - cut.sh) / np.linalg.norm(cut.wr - cut.sh)
        cloud.append(r.pos[upper & (along < far)])
    planes = Drape.hull(np.vstack(cloud).astype(float))
    turn = np.radians([-180, -150, -120, -90, -60, -38, -15, 10, 35, 60, 90, 120, 150, 180])
    low = CubicSpline(turn, np.radians([-58, -55, -42, -9, -15, -17, -25, -34, -40, -40, -11, -45, -56, -58]), bc_type='periodic')
    high = CubicSpline(turn, np.radians([36, 37, 40, 43, 32, 22, 20, 22, 28, 36, 43, 40, 37, 36]), bc_type='periodic')
    bulk = CubicSpline(turn, [.074, .068, .056, .050, .040, .042, .036, .040, .050, .062, .080, .070, .072, .074], bc_type='periodic')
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
    # Turn both rims in towards the body so nobody sees under the basket.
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


def weave(g, rise):
    """Long withies that wander round the basket and cross one another, with
    shorter rods worked in on top and a bundle of thick rods at each rim."""
    rng = np.random.default_rng(7)
    shades = [WITHY, WITHY, STRAW, WITHY, BARK]
    sides = 5 if g.level == 0 else 4
    rows = 14 if g.level < 2 else 10 if g.level < 3 else 6
    for k in range(rows):
        thick = rng.uniform(.0048, .0068)
        middle = (k + .5) / rows + rng.uniform(-.012, .012)
        sway = rng.uniform(.028, .062), rng.integers(1, 4), rng.uniform(0, 6)
        ripple = rng.uniform(.008, .022), rng.integers(5, 10), rng.uniform(0, 6)
        beat = rng.uniform(0, 6)

        def withy(t, k=k, thick=thick, middle=middle, sway=sway, ripple=ripple, beat=beat):
            v = middle + sway[0] * sin(2 * pi * sway[1] * t + sway[2]) + ripple[0] * sin(2 * pi * ripple[1] * t + ripple[2])
            over = 1.1 + .9 * cos(2 * pi * 13 * t + pi * k) + .5 * sin(2 * pi * 3 * t + beat)
            return rise(t, min(.975, max(.025, v)), thick * over)
        g.tube([withy(t) for t in np.linspace(0, 1, 81)], thick, shades[k % 5], sides)
    # More of the short rods go where the basket is deepest.
    spots = np.linspace(0, 1, 97)[:-1]
    depth = np.array([g.tall(u) for u in spots]) ** 2
    for j in range(26 if g.level < 2 else 12 if g.level < 3 else 0):
        start, span = rng.choice(spots, p=depth / depth.sum()) - .08, rng.uniform(.10, .26)
        level, climb = rng.uniform(.12, .88), rng.uniform(-.5, .5)
        thick = rng.uniform(.0042, .0058)
        phase = rng.uniform(0, 6)

        def stray(t, start=start, span=span, level=level, climb=climb, thick=thick, phase=phase):
            v = min(.97, max(.03, level + climb * (t - .5) + .03 * sin(5 * t + phase)))
            return rise(start + span * t, v, thick * (.3 + 2.6 * sin(pi * t) ** .5) + .003 * sin(9 * t + phase))
        g.tube([stray(t) for t in np.linspace(0, 1, max(9, round(80 * span)))], thick, shades[(j + 2) % 5], 4)
    # Both rims are bundles of thick rods that turn slowly round one another.
    for v, strands, thick in ((.972, 4, .0068), (.03, 3, .0058)):
        for k in range(strands if g.level < 3 else 2):
            def rod(t, v=v, k=k, strands=strands, thick=thick):
                wind = 2 * pi * (2 * t + k / strands)
                return rise(t, v + .021 * cos(wind), thick * (1.1 + 1.15 * (1 + sin(wind))) + .002 * sin(2 * pi * 9 * t + k))
            g.tube([rod(t) for t in np.linspace(0, 1, 81)], thick, shades[(k + 1) % 5], sides)
    # Bound on the right of the chest with a few turns of split withy.
    if g.level < 3:
        for k in range(6):
            u = (radians(-38) + pi) / (2 * pi) + (k - 2.5) * .0085
            g.tube([rise(u + .004 * sin(7 * v + k), v, .0165 * sin(pi * min(1, max(0, v))) ** .4 + .002 * sin(k * 2.2)) for v in np.linspace(-.04, 1.04, 19)], .0046, STRAW if k % 2 else WITHY, sides)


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


def companion(g, seat, face):
    """The leshy rides on the left shoulder with its legs over the front of the basket."""
    across = unit(np.cross([0, 1, 0], face))

    def local(x, y, z):
        return seat + g.s * (across * x + np.array([0, y, 0]) + face * z)
    g.bead(local(0, .029, 0), (.029, .040, .024), BARK)
    g.bead(local(0, .082, .01), (.043, .043, .041), BARK)
    for j in range(7):
        # A ruff of small leaves round the neck.
        def ruff(u, v, j=j):
            a = 2 * pi * j / 7 + .5 * (u - .5) * sin(pi * v) ** .7
            reach = .020 + .034 * v
            return local(reach * sin(a), .060 - .030 * v + .004 * sin(pi * u), .004 + reach * cos(a) * .9)
        for under in (0, 1):
            start = len(g.p)
            g.grid(3, 4, lambda u, v: ruff(u, v) + np.array([0, -.0008 * g.s * under, 0]), LEAF)
            outward(g, start, (lambda q: q + np.array([0, 1, 0])) if under else (lambda q: q - np.array([0, 1, 0])))
    for d in (-1, 1):
        g.bead(local(d * .016, .085, .048), .005, SHADE)
        g.bead(local(d * .016 - .0014, .086, .052), .00182, petal)
        g.points(12, lambda t: local(d * (.022 + .018 * t), .049 - .049 * t, .008 + .028 * t), .0075, BARK)
        g.bead(local(d * .04, 0, .036), (.009, .008, .01), BARK)
        g.points(15, lambda t: local(d * (.009 + .011 * t), .008 - .092 * t * t, .016 + .044 * sin(t * 2.15)), .008, BARK)
        g.bead(local(d * .021, -.085, .054), (.009, .008, .014), SHADE)
    g.points(14, lambda t: local(.032 * (t - .5), .067 + .022 * (t - .5) ** 2, .048), .00194, SHADE)
    g.bead(local(0, .078, .05), .004, STRAW)
    # Its cap is three rounds of leaves, one above another, ending in a point.
    for tier, (count, wide, high) in enumerate(((9, 1., .143), (7, .74, .176), (5, .46, .205))):
        for j in range(count):
            def leaf(u, v, j=j, count=count, wide=wide, high=high, tier=tier):
                a = 2 * pi * (j + .5 * tier) / count + .74 * (u - .5) * sin(pi * v) ** .61
                reach = .055 * wide * sin(v * 1.73)
                return local(reach * sin(a), high - .048 * v + .006 * cos(j) * v + .005 * sin(pi * u), .01 + reach * cos(a))
            crown = local(0, high - .045, .01)
            for under in (0, 1):
                start = len(g.p)
                g.panel(4 if tier else 6, 5 if tier else 6, lambda u, v: leaf(u, v) + (crown - leaf(u, v)) * .035 * under, LEAF)
                outward(g, start, (lambda q: 2 * q - crown) if under else (lambda q: crown))
            if not tier:
                g.points(12, lambda v: leaf(.5, v), .00131, BARK)
    g.points(9, lambda v: local(.006 * sin(3 * v), .200 + .034 * v, .010), .0034, LEAF)
    g.bead(local(0, .238, .010), (.006, .012, .006), LEAF)


def cut(g):
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        shirt(g)
        vest(g)
        strap(g)
        sash(g)
        g.neckband(FELT, SHIRT, FRINGE, 'coat')
    fitted = len(g.p)
    with group(g, 1):
        tails(g)
    g.support()
    start = shawl(g)
    env = Envelope(g.b)
    env.lay(g, 0, fitted)
    env.lay(g, start)
    with group(g, 3):
        at, rise, lean = nest(g, env)
        weave(g, rise)
        growth(g, at, rise, lean)
        u = (radians(78) + pi) / (2 * pi)
        if g.level < 3:
            companion(g, rise(u, .26, .004), unit(np.array([sin(.55), 0, -cos(.55)])))
    with group(g, 0):
        # The cup of the Fisher King, pinned where the basket crosses the heart.
        if g.level < 3:
            from Insignia import brooch
            pin = len(g.p)
            brooch(g, .40, .735, .075, gold, 1.9)
            g.pin = (pin, len(g.p))


def legs(g):
    """Baggy brown wool that bunches over the boot tops, a thorn stitched in red down the right thigh."""
    def trim(g, at, side, k, h, bottom, top):
        if g.level < 3:
            g.tube([at(.5, y, .0006) for y in np.linspace(bottom, top, 50)], .0022, belt)
        if side != -1:
            return

        def vine(t, across=0., along=0.):
            u = .285 + .040 * t + .017 * sin(t * 9) + .006 * cos(t * 22) + across
            return at(u, k + (h - k) * (.13 + .56 * t + along), .004)
        g.tube([vine(t) for t in np.linspace(0, 1, 33)], .0035, red, 6)
        for j in range(9):
            t = .06 + .105 * j
            sign = (-1) ** j
            g.tube([vine(t, sign * w * .052, .070 * w * w) for w in np.linspace(0, 1, 8)], .0021, red)
            if g.level < 2 and j % 2:
                g.tube([vine(t + .05, -sign * w * .030, .034 * w) for w in np.linspace(0, 1, 5)], .0016, red)
    return dict(fit=.019, crease=1.9, bag=.011, at=.97, over=.21, trim=trim)


def boots(g):
    """Tall plain boots with a broad cuff folded down, a strap and buckle at the ankle."""
    def trim(g, shaft, shoe, cuff, side):
        s = g.s
        g.ring(cuff, .02, .0040, belt)
        g.ring(cuff, .97, .0030, belt)
        if g.level > 2:
            return

        def band(u, v):
            turn = 2 * pi * u - pi
            return shaft(u, .062 + .080 * v - .046 * cos(turn), .0065 * s)
        g.patch(40, 3, band, brown, side < 0)
        for v in (0., 1.):
            g.ring(band, v, .0019, belt)
        # The buckle sits on the outside of the ankle.

        def frame(k):
            x, y = [(-.028, -.25), (.028, -.25), (.028, 1.25), (-.028, 1.25), (-.028, -.25)][k]
            return shaft(.75 + x, .062 + .080 * y, .011 * s)
        g.tube([frame(k) for k in range(5)], .0031, gold)
        g.tube([shaft(.75, .062 + .080 * .5, .0125 * s), shaft(.778, .062 + .080 * .5, .012 * s)], .0023, gold)
        # A seam down the front of the shaft, and a stitched toe cap.
        g.tube([shaft(.5, v, .0015 * s) for v in np.linspace(.16, 1 - g.turned['depth'], 24)], .0021, belt)
        if g.level < 2:
            def cap(u, v):
                return shoe(.293 + .414 * u, 1.35 + .091 * sin(pi * u) + .054 * v, .002)
            g.patch(26, 3, cap, belt, side < 0, (.1, .38, .55, .084))
            g.stitch(cap, .51, 33, r=.0012)
            g.stitch(cuff, .12, 40, cord, r=.0012)
    return dict(depth=.31, flare=.013, cloth=brown, trim=trim)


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
