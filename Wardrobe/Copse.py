"""The Coppicer, cut from its concept sheet in art/Armour/May King.

A linen shirt open at the throat with the sleeves rolled, under a buckskin
jerkin in one piece with a hole for the head, the front running on over the
shoulders into the back, tied together down both sides under the arms and
whipped round every edge with thong, with a broad
band of plaited rush let in across the chest. A linen sash knotted on the
right hip with its two ends hanging, a patch pocket on the left, and a green
kilt slit at both sides. Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians

import numpy as np

from model import unit, blue, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, ragged, couch, blanket

SHIRT, VEST, RUSH, KILT, SASH, POUCH, THONG = linen, suede, quilt, willow, ivory, brown, belt
LEAF, BARK, BLOSSOM = rose, wine, blue


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


def axis(g):
    """Somewhere inside the wearer at the height of a point, for telling which side of a cloth faces out."""
    middle = .5 * (g.b.point(0, .5, 0)[2] + g.b.point(pi, .5, 0)[2])
    return lambda q: np.array([0., q[1], middle])


def sleeves(g):
    s = g.s
    for side in (-1, 1):
        cut = Drape.arm(g, side)
        cloth = g.sleeve(side, -.20, .49, SHIRT, .013, None, .019, seam=SHIRT)

        # Rolled up above the elbow, the roll loose and uneven.
        def roll(u, v):
            a = 2 * pi * u
            turn = 2 * pi * v
            middle = .458 + .012 * cos(a + side * .5) + .007 * sin(3 * a - side)
            high = .0115 * (1 + .25 * sin(3 * a + side) + .12 * sin(8 * a))
            t = middle + .038 * cos(turn) * (1 + .12 * sin(2 * a + .7))
            base = cloth(u, min((t + .20) / .69, 1.)) + cut.center(max(t, .49)) - cut.center(.49)
            return base + unit(base - cut.center(t)) * s * (high * (1.02 + sin(turn)) + .0015 * sin(5 * a + 4 * turn))
        start = len(g.p)
        g.grid(max(8, round(32 * g.rate)), max(5, round(12 * g.rate)), roll, SHIRT)
        outward(g, start, lambda q: cut.center(.46))


def shirt(g, neck):
    """Loose linen, open at the throat, with a soft collar turned back."""
    pt, s = g.b.point, g.s

    def folds(a, v):
        return (.0050 * sin(13 * a + v * 1.6) + .0030 * sin(24 * a - v) + .0020 * sin(5 * a + 8 * v)) * (1 - .6 * v)
    edge = neck.vee(lambda a: max(1.010 + .028 * (.5 - .5 * cos(a)), neck.floor(a) + .004), .81, .40, .9)
    start, first = len(g.p), len(g.f)
    g.wrap(.035, .90, SHIRT, .006, hi=lambda a: edge(a) - .90, wave=folds, m=22, n=80)
    neck.finish(start, first, SHIRT)
    for side in (-1, 1):
        def leaf(u, v, side=side):
            a = side * (.03 + 1.50 * u)
            deep = (.026 * min(1., u / .22) ** .7 + .014 * exp(-((u - .26) / .10) ** 2)) * (1 - .30 * blend(u, .6, 1.))
            rise = .005 * sin(pi * min(1., v / .2)) if v < .2 else 0.
            t = edge(a) + (rise - deep * max(0., v - .1) / .9) / (g.b.h / s)
            return pt(a, t, .0060 + .0050 * min(1., v / .1) + .0012 * sin(pi * v))
        slab(g, 20, 6, leaf, SHIRT, .0020, flip=side < 0, edges=(1, 2))


def vest(g):
    """Buckskin in one piece with a hole for the head: the front and the back run on
    over the shoulders into each other, and are tied together under the arms."""
    pt = g.b.point
    low, edge = -.160, 1.40
    core = axis(g)
    before = len(g.p)

    # Over each shoulder the leather lies from well out past the shirt's collar to a
    # little short of the point of the shoulder, where the shirt shows.
    widest = min(abs(pt(pi / 2, .945, .0185)[0]), abs(pt(-pi / 2, .945, .0185)[0]))
    outer = min(.90 * g.b.width, .95 * widest)
    inner = outer - .050 * g.s

    def reach(x, back):
        """The angle from the middle of the front or back at which the panel's top is x out from the middle."""
        lo, hi = 0., pi / 2
        for _ in range(24):
            mid = (lo + hi) / 2
            if abs(pt(pi + mid if back else mid, .945, .0185)[0]) < x:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    span = {back: (reach(inner, back), reach(outer, back)) for back in (False, True)}

    def top(a, back):
        over = abs(a)
        a0, a1 = span[back]
        if over < a0:
            # A deep round neck in front, nearly straight across behind.
            neck = .945 - (.030 if back else .160) * (1 - (over / a0) ** (2.6 if back else 1.8))
        else:
            neck = .945
        # Past the strap the armhole is cut down to the rush band.
        return neck - (.945 - .640) * blend(over, a1, a1 + .30)
    pieces = {}
    for back in (False, True):
        def at(u, v, back=back):
            x = 2 * u - 1
            a = x * edge
            t = low + .008 * cos(3 * a) + (top(a, back) - low) * v
            # It follows the hips to their widest and hangs straight from there.
            q = pt(a + (pi if back else 0), max(t, -.03), .0185 + .0026 * sin(9 * a + 3 * v) * (1 - v))
            q[1] = g.b.y + g.b.h * t
            return q
        face = pieces[back] = slab(g, 44, 36, at, VEST, .0030, flip=False)
        # Whipped with thong along the hem, up both sides and round the neck.
        blanket(g, face, 'v0', 46, .028, THONG, radius=.0021, core=core)
        for name in ('u0', 'u1'):
            blanket(g, face, name, 30, .030, THONG, radius=.0021, core=core, hi=.60)
        if g.level < 2:
            # And round the neck and the armholes: everywhere along the top but where it runs on over the shoulder.
            a0, a1 = span[back]
            for lo, hi in ((0., .5 - a1 / (2 * edge)), (.5 - a0 / (2 * edge), .5 + a0 / (2 * edge)), (.5 + a1 / (2 * edge), 1.)):
                count = max(3, round((hi - lo) * 66))
                for k in range(count):
                    u = lo + (hi - lo) * (k + .5 + .2 * sin(2.7 * k)) / count
                    couch(g, face, [(u, .996), (u + .005, .968)], .0019, THONG, core=core, sides=3)

        # A broad band of plaited rush is let in across the chest, a twisted cord along each edge.
        def band(u, v, back=back):
            a = (2 * u - 1) * edge
            return pt(a + (pi if back else 0), .435 + .200 * v + .008 * cos(2 * a), .0225 + .0020 * sin(pi * v))
        strip = slab(g, 40, 7, band, RUSH, .0034, flip=False)
        if g.level < 3:
            for v in (0., 1.):
                for k in (0, 1):
                    g.points(97, lambda u, v=v, k=k: strip(u, v) + unit(strip(u, v) - core(strip(u, v))) * (.0036 + .0022 * cos(2 * pi * 30 * u + k * pi)) * g.s + np.array([0, .0026 * g.s * sin(2 * pi * 30 * u + k * pi), 0]), .0026, THONG if k else VEST)
    # Over each shoulder the front runs on into the back, lying on the shirt: each
    # slice across the strap is laid round the shoulder just outside whatever is
    # outermost there, measured along rays from inside the shoulder.
    cloth = Drape.samples(g, before)
    n, m = 10, 18
    for side in (-1, 1):
        xs = [inner + (outer - inner) * i / n for i in range(n + 1)]
        fronts = [pt(side * reach(x, False), .945, .0185) for x in xs]
        rears = [pt(pi - side * reach(x, True), .945, .0185) for x in xs]
        over = Drape.over_shoulder(g, cloth, fronts, rears)
        out = Drape.normals(over)
        inside = np.array([side * .5 * (inner + outer), over[:, :, 1].mean() - .09 * g.s, over[:, :, 2].mean()])
        face = slab(g, n, m, sampler(over), VEST, .0030, flip=bool((out * (over - inside)).sum() < 0), edges=(0, 1))
        # Whipped along the neck and the armhole like every other edge.
        for name in ('u0', 'u1'):
            blanket(g, face, name, 13, .10, THONG, radius=.0021, core=lambda q, inside=inside: inside)
    # Thongs tie the front to the back down each side under the arms, each in a bow.
    if g.level < 3:
        for side in (-1, 1):
            for t in (.56, .40, .28, .04, -.08):
                front, rear = pt(side * (edge - .03), t, .021), pt(pi - side * (edge - .03), t, .021)
                knot = pt(side * pi / 2, t + .006, .026)
                g.tube([front, (front + knot) / 2 + [0, .004 * g.s, 0], knot, (rear + knot) / 2 + [0, .004 * g.s, 0], rear], .0030, THONG, 4)
                g.bead(knot, .0068, THONG)
                out = unit(knot - core(knot))
                for way in (-1, 1):
                    along = np.array([0, 0, way * 1.]) if abs(out[0]) > .5 else np.array([way * 1., 0, 0])
                    # A loop to either side, and an end hanging below each.
                    g.tube([knot + g.s * (along * .020 * sin(pi * w) + np.array([0, -.024 * sin(pi * w) ** 2 - .004 * w, 0])) + out * (.004 + .006 * sin(pi * w)) * g.s for w in np.linspace(0, 1, 11)], .0027, THONG, 4)
                    g.tube([knot, knot + g.s * (along * .010 + np.array([0, -.035, 0])) + out * .005 * g.s, knot + g.s * (along * .020 + np.array([0, -.085, 0])) + out * .003 * g.s], .0029, THONG, 4)
    return pieces


def sash(g):
    """A broad strip of coarse linen wound three times round the waist, each turn riding over the last."""
    start = len(g.p)
    for k in range(3):
        low = .112 + .036 * k

        def tilt(a, k=k):
            return .016 * sin(a + .8 + 2.1 * k) + .006 * sin(2 * a + 1.3 * k)

        def crush(a, v, k=k):
            # Folded along its length it rolls, and its creases wander as they go round.
            return .0064 * sin(pi * v) ** .6 + .0040 * sin(9 * v + 3 * sin(2 * a + k) + 4 * a) + .0022 * sin(17 * v + 5 * a + 2 * k)
        g.wrap(low, low + .066, SASH, .030 + .0046 * k, hem=tilt, hi=tilt, wave=crush, n=64, m=8)
    return start


KNOT = -.55


def knot(g):
    """The sash is knotted on the right hip: one turn drawn through a loop, the two ends left to hang."""
    pt, s = g.b.point, g.s
    middle = pt(KNOT, .182, .054)
    out = unit(middle - axis(g)(middle))
    across = unit(np.cross([0, 1, 0], out))
    g.bead(middle, (.031, .033, .021), SASH)
    # The turn that holds it shows as a second lump below.
    g.bead(middle + s * (across * .010 + np.array([0, -.030, 0])) - out * .004 * s, (.024, .020, .017), SASH)
    # The loop stands up out of the knot and falls over to one side.

    def loop(u, v):
        turn = pi * v
        return middle + s * (across * (.036 * sin(turn) * 1. - .014) + np.array([0, .044 * sin(turn) ** .8 + .004, 0]) * (1 if v < .5 else .9) + across * .024 * cos(turn) + out * (.010 + .008 * sin(turn)) + np.array([0, 1., 0]) * (u - .5) * .034)
    start = len(g.p)
    slab(g, 3, 12, loop, SASH, .0018, edges=(0, 1))


def pouch(g, vest):
    """A patch pocket sewn on the left of the jerkin below the sash, whipped round with thong."""
    pt, s = g.b.point, g.s
    core = axis(g)

    def bag(u, v):
        # Round below, as a pouch is.
        a = .66 + (.64 * u - .32) * (1 - .34 * (1 - v) ** 2.6)
        t = -.135 + .225 * v - .030 * (1 - v) ** 1.5 * (1 - abs(2 * u - 1) ** 2.2) + .020 * (1 - v) ** 1.5
        # It stands a little open at the top.
        return pt(a, t, .0260 + .014 * sin(pi * u) ** .6 * (.35 + .65 * v ** 2))
    face = slab(g, 12, 10, bag, POUCH, .0026, flip=False)
    blanket(g, face, 'v0', 14, .07, THONG, radius=.0020, core=core)
    for name in ('u0', 'u1'):
        blanket(g, face, name, 9, .06, THONG, radius=.0020, core=core)
    if g.level < 3:
        g.points(19, lambda u: face(u, 1.), .0022, THONG)
        # What shows inside the mouth of it is in shadow.
        g.grid(8, 1, lambda u, v: pt(.34 + .64 * u, .090 - .020 * v, .0190 + .016 * sin(pi * u) ** .6 * (1 - v)), THONG)


def kilt(g):
    """A green kilt to above the knee, open at both sides from the hem half way up, and the two ends of the sash."""
    b, s = g.b, g.s
    core = axis(g)

    def fall(a, y, off=0.):
        p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
        spread = .010 * max(0., 1 - y / b.y)
        p += s * np.array([spread * sin(a), 0, -spread * .78 * cos(a)])
        p[1] = y
        return p

    def top(a):
        return b.y + b.h * (.115 + .010 * sin(a + 1.))
    slit = .66
    for back in (False, True):
        def panel(u, v, back=back):
            x = 2 * u - 1
            a = x * slit + (pi if back else 0)
            low = b.y * (.640 + .010 * cos(2 * x * pi) + .010 * ragged(3 * x, 2. + back))
            # Below the top of the slit the two edges swing apart.
            part = .075 * abs(x) ** 6 * blend(1 - v, .25, 1.)
            flutes = .010 * sin(15 * a + 1.3 * back) * (1 - v) ** .7
            return fall(a - part * np.sign(x), low + (top(a) - low) * v, flutes + .002 * sin(27 * a))
        face = slab(g, 44, 14, panel, KILT, .0018, edges=(0, 1, 2))
        if g.level < 3:
            for name in ('u0', 'u1'):
                # Each slit is whipped where it stops.
                where = 0. if name == 'u0' else 1.
                for k in range(3):
                    couch(g, face, [(where + (.012 if where < .5 else -.012), .40 + .018 * k), (where + (.030 if where < .5 else -.030), .415 + .018 * k)], .0019, cord, core=core, sides=3)
    # Each side between the two panels is a plain piece that the slits open on.
    for side in (-1, 1):
        def flank(u, v, side=side):
            a = side * (slit - .10 + (pi - 2 * slit + .20) * u)
            low = b.y * (.650 + .008 * sin(5 * u))
            return fall(a, low + (top(a) - low) * v, -.004 + .006 * sin(13 * a) * (1 - v) ** .7)
        slab(g, 22, 10, flank, KILT, .0018, flip=side < 0, edges=(2,))
    for k, (a0, long) in enumerate(((KNOT - .045, .815), (KNOT + .065, .865))):
        def end(u, v, a0=a0, long=long, k=k):
            x = 2 * u - 1
            a = a0 + x * .074 * (1 + .50 * (1 - v)) * (.72 + .28 * cos(3.4 * v + 1.7 * k)) + .024 * sin(5 * v + k)
            low = b.y * (long + .018 * ragged(5 * x, 7. + k, fine=2.))
            # A fold runs down each, and they turn a little as they hang.
            fold = .0060 * cos(pi * x) * (.4 + .6 * sin(4 * v + k) ** 2)
            return fall(a, low + (b.y + b.h * .170 - low) * v, .038 + .008 * k + .006 * sin(7 * v + k) + fold + .0030 * sin(40 * a))
        slab(g, 9, 20, end, SASH, .0014, edges=())

    def driver(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * .640
        return fall(a, low + (b.y + .205 * b.h - low) * v, .012)
    g.skirt = driver


def sprig(g):
    """Hawthorn pinned to the left of the chest above the rush, and the sign of the cup worked beside it."""
    from Insignia import blossom
    pt, s = g.b.point, g.s
    if g.level > 2:
        return
    root = pt(.20, .665, .027)
    out = unit(root - np.array([0, root[1], pt(pi / 2, .665, 0)[2]]))
    across = unit(np.cross([0, 1, 0], out))
    g.tube([root + s * np.array([0, -.050, 0]) + out * .001, root + s * (across * .004 + np.array([0, -.020, 0])), root, root + s * (across * -.010 + np.array([0, .022, 0]))], .0016, LEAF, 4)
    for dx, dy, long in ((-.030, .010, .040), (.026, .016, .036), (-.012, .034, .034), (.016, -.014, .032)):
        along = unit(across * dx + np.array([0, dy, 0]))
        side = unit(np.cross(out, along))

        def blade(u, v, along=along, side=side, long=long):
            x = 2 * u - 1
            wide = .40 * long * sin(pi * v) ** .7 * (.85 - .2 * cos(6 * pi * v))
            return root + s * (along * long * v + side * wide * x) + out * s * (.004 + .004 * sin(pi * v) * (1 - abs(x)))
        for under in (0, 1):
            start = len(g.p)
            g.grid(4, 7, lambda u, v: blade(u, v) - out * .0008 * s * under, LEAF)
            outward(g, start, (lambda q: q + out) if under else (lambda q: q - out))
    blossom(g, root + out * .010 * s, out, 1.25, BLOSSOM, gold, outward=True)
    # The cup is worked in ochre thread: for a starter it is drawn on the swatch the petals had.
    g.badge(.52, .790, .020)


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        shirt(g, neck)
        pieces = vest(g)
        sash(g)
        knot(g)
        pouch(g, pieces)
        sprig(g)
    with group(g, 1):
        kilt(g)
    g.drivers = [(g.skirt, 1, True)]


def trousers(g, leg):
    """Coarse brown wool, cut very full and bloused over the leg bindings below the knee."""
    s, k, h = g.s, leg.knee, leg.hip
    WOOL, SEAM = brown, belt
    gather = k * .765

    def ease(angle, y, side):
        t = leg.t(y)
        if y < gather:
            return .0045
        # Full from the seat down, fullest where the cloth hangs over the binding.
        swell = .012 + .016 * blend(y, gather, k * .80) + .008 * exp(-((y - k * .84) / (k * .07)) ** 2)
        swell += .010 * exp(-((t - 1.38) / .30) ** 2) - .010 * blend(t, 1.62, 1.95)
        # The weight of it sags in rings, deeper at the knee and the back of the thigh.
        rings = sin(31 * t + 1.3 * cos(2 * angle + side) + 3.3 * side) + .5 * sin(53 * t + 3 * angle)
        swell += .0042 * rings * (.45 + exp(-((t - 1.02) / .22) ** 2)) * blend(y, gather, k * .82)
        swell += .0030 * sin(3 * angle + 5 * t + side) * blend(t, .9, 1.2)
        return swell * (.35 + .65 * blend(y, gather - k * .005, k * .795))
    leg.cloth(WOOL, ease, 40, 60)
    for side in (-1, 1):
        if g.level < 3:
            # The outside seam, felled and a little proud of the cloth.
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0008) for y in np.linspace(gather, leg.waist, 46)], .0024, SEAM, 4)
    if g.level < 3:
        # The thorn worked in red on the right thigh.
        def thorn(t, across=0., along=0.):
            y = k + (h - k) * (.10 + .26 * t + along)
            angle = .50 + .16 * t + .10 * sin(t * 7) + across
            return leg.at(-1, angle, y, ease(angle, y, -1), .0035)
        g.tube([thorn(t) for t in np.linspace(0, 1, 17)], .0030, red, 5)
        for j in range(5):
            t = .12 + .18 * j
            g.tube([thorn(t, (-1) ** j * w * .30, .045 * w * w) for w in np.linspace(0, 1, 6)], .0019, red, 4)


def shoes(g, foot):
    """Linen bands wound crosswise from the ankle to below the knee, over low leather shoes."""
    s, leg = g.s, foot.leg
    k = leg.knee
    BAND, SOCK, HIDE, SOLE, THREAD, IRON = linen, suede, brown, belt, cord, gold
    low, high = foot.ankle + .052 * s, k * .775
    long = foot.long + .030 * s
    back = foot.back + .012 * s
    for side in foot.sides():
        # What shows between the bands: an ochre footcloth wound close to the shin.
        def sock(u, v, side=side):
            y = low - .050 * s + (high + .006 * s - low + .050 * s) * v
            angle = 2 * pi * u
            return leg.at(side, angle, y, .0060 + .0012 * sin(40 * v + 3 * angle))
        g.patch(32, 22, sock, SOCK, side < 0)

        def wound(turns, hand, y0, y1, wide, lift, start=pi, side=side):
            def band(u, v):
                angle = start + hand * 2 * pi * turns * u
                y = y0 + (y1 - y0) * u + (v - .5) * wide * s * (1 + .10 * sin(9 * u * turns + hand))
                rise = lift + .0016 * sin(pi * v) + .0008 * sin(23 * u * turns)
                return leg.at(side, angle, y, .0060, rise)
            return band
        # Two bands climb in opposite turns and cross three times in front.
        for hand in (-1, 1):
            band = wound(3., hand, low + .022 * s, high - .050 * s, .040, .0030 + .0014 * (hand > 0))
            g.patch(110, 2, band, BAND, (side < 0) == (hand > 0))
        # Both are finished with level turns: two under the knee and one over the shoe.
        for y, lift in ((high - .016 * s, .0058), (high - .050 * s, .0050), (low + .010 * s, .0052)):
            turn = wound(1., 1, y - .003 * s, y + .003 * s, .042, lift)
            g.patch(40, 2, turn, BAND, side < 0)
        if g.level < 3:
            # The end is tucked under on the outside of the calf.
            g.tube([leg.at(side, pi / 2 + .25 * sin(4 * t), high - (.020 + .050 * t) * s, .0060, .0062 + .0015 * t) for t in np.linspace(0, 1, 9)], .0034, BAND, 5)

        # The shoe: a full round toe, a stout sole with a low heel, and a strap
        # buckled over the instep.
        thick = .015 * s
        ax, az = foot.x, foot.z
        top = foot.ankle + .046 * s

        def plan(u, grow=0.):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.76 + .30 * blend(f, .10, .60) - .05 * blend(f, .80, 1.)) + .008 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .62
            return np.array([side * (.5 * (inner + outer) + half * spread), 0., back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0035 * s)
            q[1] = thick
            return q

        def wall(u):
            q, f = plan(u)
            q[1] = thick + (.030 + .006 * blend(f, .6, .2)) * s
            return q

        def girth(u):
            # Over the toes the leather follows the foot; behind them it climbs to the ankle.
            q, f = plan(u)
            pull = .30 + .22 * blend(f, .40, .95)
            q[0] += (side * ax - q[0]) * pull
            q[2] += (az - .028 * s - q[2]) * pull * .80
            reach = max(0., min(1., (back - q[2]) / foot.long))
            q[1] = max(thick + .046 * s, foot.section(reach)[2] * (.70 + .30 * blend(f, .25, .85)) + .014 * s)
            return q

        def collar(u):
            turn = 2 * pi * u
            # Round the ankle the same way as round the sole: heel behind, outside out.
            return leg.at(side, pi - turn, top - .008 * cos(turn) * s, .0125)
        upper = Drape.through([welt, wall, girth, collar])
        g.patch(44, 18, upper, HIDE, side > 0)
        if g.level < 4:
            # The top edge is turned over in a soft roll.
            g.ring(lambda u, v: collar(u) + [0, .002 * s, 0], 0, .0046, HIDE)
        # Sole, with a heel a little deeper than the tread.
        def sole(u, v):
            q, f = plan(u, .0035 * s)
            q[1] = thick * v - .001 * (1 - v)
            return q
        g.patch(44, 3, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            middle = np.array([side * ax, -.001, back - .5 * long])
            return q + (middle - q) * v
        g.patch(44, 4, tread, SOLE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0032, SOLE)
            g.stitch(lambda u, v: welt(u) + [0, .004 * s, 0], 0, 54, THREAD, r=.0011)
            # A seam across the toe, and the strap with its buckle on the outside.
            g.points(19, lambda t: upper(.5 + (t - .5) * .34, .52 + .06 * sin(pi * t)) + [0, .0014 * s, 0], .0017, THREAD)

            # The strap lies over the instep from one side of the sole to the other.
            where = back - .47 * long
            cloud = np.array([upper(u, v) for u in np.linspace(.22, .78, 57) for v in np.linspace(.03, .80, 40)])
            cloud = cloud[abs(cloud[:, 2] - where) < .006 * s]
            mid = np.array([cloud[:, 0].mean(), thick])
            turns = np.arctan2(cloud[:, 1] - mid[1], side * (cloud[:, 0] - mid[0]))
            radii = np.hypot(cloud[:, 1] - mid[1], cloud[:, 0] - mid[0])
            order = np.argsort(turns)
            turns, radii = turns[order], radii[order]

            def strap(u, v):
                turn = .10 + (pi - .20) * u
                far = np.interp(turn, turns, radii) + .0032 * s
                return np.array([mid[0] + side * far * cos(turn), mid[1] + far * sin(turn), where + (v - .5) * .022 * s])
            start = len(g.p)
            g.patch(16, 2, strap, HIDE, False)
            outward(g, start, lambda q: np.array([mid[0], mid[1], q[2]]))
            for v in (0., 1.):
                g.points(15, lambda u: strap(u, v) + [0, .0006 * s, 0], .0013, THREAD)
            at = strap(.14, .5)
            away = unit(at - np.array([mid[0], mid[1], at[2]]))
            g.tube([at + s * np.array([0, d, e]) + away * .002 * s for d, e in ((-.010, -.013), (.010, -.013), (.010, .013), (-.010, .013), (-.010, -.013))], .0022, IRON, 4)


def head(g, at):
    """A twist of hawthorn twigs with a few leaves and one flower over the left temple."""
    from Insignia import blossom

    def ring(a, d, add=.005):
        return at(a, d, add)
    middle = (at(0, 0, 0) + at(pi, 0, 0)) / 2

    def core(q):
        return np.array([middle[0], q[1], middle[2]])
    if g.level > 2:
        g.patch(40, 2, lambda u, v: ring(2 * pi * u - pi, (v - .5) * .012, .005), brown)
    for k in range(2):
        g.points(97, lambda t: ring(2 * pi * t, .006 * sin(2 * pi * 10 * t + k * pi), .006 + .003 * cos(2 * pi * 10 * t + k * pi)), .0036, brown)
    count = (7, 7, 5, 3, 3)[g.level]
    for i in range(count):
        turn = 2 * pi * (i + .3 * sin(2.1 * i)) / count + .4

        def leaf(u, v, turn=turn, i=i):
            x = 2 * u - 1
            wide = .012 * sin(pi * v) ** .65 * (1 - .15 * cos(6 * pi * v))
            return ring(turn + .24 * v, .004 + .022 * v * (1 if i % 2 else -1) * .5 + .014 * v + wide * x, .010 + .010 * v + .005 * (1 - .66 * abs(x)) * sin(pi * v))
        for under in (0, 1):
            start = len(g.p)
            g.patch(5, 8, lambda u, v: leaf(u, v) + unit(core(leaf(u, v)) - leaf(u, v)) * .0007 * g.s * under, rose)
            outward(g, start, (lambda q: 2 * q - core(q)) if under else core)
    if g.level < 3:
        blossom(g, ring(.75, .004, .018), [sin(.75), .15, -cos(.75)], 1.0, petal, gold, outward=True)
    else:
        g.bead(ring(.75, .004, .020), .008, petal)
