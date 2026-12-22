"""The Ferryman, cut from its concept sheet in art/Armour/Wayfarer.

A linen shirt open at the throat, the sleeves rolled above the elbow. Over it
a jerkin of faded blue canvas with short sleeves and a standing collar: the
left front crosses the chest on the slant to the right hip, and its edge is
turned back all the way down to show an orange facing. A broad piece of
leather is wrapped round the waist over it, low on the right and high on the
left, where two wooden toggles hold it; a belt below. The skirt of the jerkin
is cut into tabs that part in front, behind and on both hips. A square yoke
lies across the back of the shoulders, an orange tag and a kingfisher's
feather hanging from it. Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np

from model import unit, blue, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, couch

SHIRT, CANVAS, FACING, HIDE, STRAP = linen, blue, orange, brown, belt
THREAD, ROPE, PEG = cord, suede, willow
PLUME, TIP = ink, petal

# The edge of the left front: from the left of the neck down across the chest to the right side.
TOP, FOOT = (.43, .975), (-1.342, .440)
# The leather: its upper edge at the right side and at the toggles on the left, and where it ends there.
LEATHER = (.445, .626, 1.08)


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


def slant(t):
    """Where the edge of the left front lies at height t."""
    return FOOT[0] + (TOP[0] - FOOT[0]) * (t - FOOT[1]) / (TOP[1] - FOOT[1])


def leather(a):
    """The upper edge of the leather at angle a, in front; behind, it runs level under the hem of the back."""
    a = near(a, 0)
    if -1.5 <= a <= LEATHER[2]:
        return LEATHER[0] + (LEATHER[1] - LEATHER[0]) * (a + 1.5) / (LEATHER[2] + 1.5)
    if a < -1.5:
        # Round the right side it comes down from the level of the back to its lowest.
        return LEATHER[0] + (.525 - LEATHER[0]) * blend(-a, 1.5, 2.3)
    return .525


def running(g, at, v, count, lo=0., hi=1., lift=.0013, core=None):
    """A row of running stitches in pale thread along at(x, v)."""
    if g.level > 1:
        return
    core = core or axis(g)
    g.stitch(lambda x, w: at(x, w) + unit(at(x, w) - core(at(x, w))) * lift * g.s, v, count, THREAD, lo, hi, .0012)


def sleeves(g):
    """The short sleeves of the jerkin, and the linen ones that come out of them, rolled above the elbow."""
    s = g.s
    for side in (-1, 1):
        cut = Drape.arm(g, side)
        # Set in at the shoulder, cut off a hand below it and hemmed with two rows of stitching.
        cap = g.sleeve(side, -.19, .230, CANVAS, .0235, None, .004, seam=CANVAS)
        for v in (.90, .955):
            running(g, cap, v, 30, core=lambda q, cut=cut: cut.center(.15))
        # The shirt's sleeve is drawn from inside it: only what shows.
        first, last = .105, .51
        cloth = g.sleeve(side, first, last, SHIRT, .0090, None, .0150, seam=SHIRT)

        def roll(u, v, side=side, cut=cut, cloth=cloth):
            a = 2 * pi * u
            turn = 2 * pi * v
            middle = .478 + .011 * cos(a - side * .6) + .006 * sin(3 * a + 2 * side)
            high = .0118 * (1 + .22 * sin(3 * a - side) + .12 * sin(7 * a + 2))
            t = middle + .037 * cos(turn) * (1 + .13 * sin(2 * a + .4))
            base = cloth(u, min((t - first) / (last - first), 1.)) + cut.center(max(t, last)) - cut.center(last)
            return base + unit(base - cut.center(t)) * s * (high * (1.02 + sin(turn)) + .0016 * sin(5 * a + 4 * turn))
        start = len(g.p)
        g.grid(max(8, round(32 * g.rate)), max(5, round(12 * g.rate)), roll, SHIRT)
        outward(g, start, lambda q, cut=cut: cut.center(.48))


def shirt(g, neck):
    """What shows of the shirt: the top of it, open in a V, the soft collar fallen back to either side."""
    pt, s = g.b.point, g.s

    def folds(a, v):
        return (.0046 * sin(12 * a + v * 1.6) + .0028 * sin(25 * a - v) + .0018 * sin(5 * a + 8 * v)) * (1 - .6 * v)
    edge = neck.vee(lambda a: max(1.008 + .028 * (.5 - .5 * cos(a)), neck.floor(a) + .004), .80, .42, .9)
    start, first = len(g.p), len(g.f)
    g.wrap(.52, .90, SHIRT, .006, hi=lambda a: edge(a) - .90, wave=folds, m=13, n=76)
    neck.finish(start, first, SHIRT)
    for side in (-1, 1):
        def fallen(u, v, side=side):
            a = side * (.03 + 1.45 * u)
            deep = (.024 * min(1., u / .22) ** .7 + .012 * exp(-((u - .26) / .10) ** 2)) * (1 - .30 * blend(u, .6, 1.))
            rise = .005 * sin(pi * min(1., v / .2)) if v < .2 else 0.
            t = edge(a) + (rise - deep * max(0., v - .1) / .9) / (g.b.h / s)
            return pt(a, t, .0060 + .0048 * min(1., v / .1) + .0012 * sin(pi * v) + .0010 * sin(17 * u + 3 * v))
        slab(g, 20, 6, fallen, SHIRT, .0020, flip=side < 0, edges=(1, 2))
    return edge


def jerkin(g, edge):
    """Blue canvas: the body of it, the left front that crosses over, its orange facing, the collar and the yoke."""
    pt, s, b = g.b.point, g.s, g.b
    core = axis(g)

    # Where the two fronts cross, a hand below the hollow of the throat.
    cross = (.02, .775)

    def top(a):
        a = near(a, 0)
        high = .965
        if -.44 < a < .50:
            # The right front runs from the right of the neck down to the crossing and on under the left one.
            high = cross[1] + (.965 - cross[1]) * min(1., abs(a - cross[0]) / .44) ** 1.1
        return min(high, edge(a) - .022)
    start = len(g.p)
    body = g.wrap(.275, .90, CANVAS, .0135, hi=lambda a: top(a) - .90, wave=lambda a, v: .0012 * sin(9 * a + 5 * v), n=76, m=24)
    # Over the shoulders the canvas lies on the shirt, which lies on the wearer: the pattern alone runs inside the muscle there.
    points = np.array(g.p[start:], dtype=float)
    high = points[:, 1] > b.y + .84 * b.h
    points[high] = b._envelope.clear(points[high], .0105 * s)
    g.p[start:] = list(points)
    ease(g)
    over = Envelope(b)
    over.lay(g, 0)
    if g.level < 3:
        # The edge of the right front, hemmed.
        g.points(15, lambda x: pt(-.44 + .46 * x, top(-.44 + .46 * x) - .004, .0150), .0026, CANVAS)

    # The left front: from its slanting edge round to the left side.
    def front(u, v):
        t = .425 + (.968 - .425) * v
        first = slant(t)
        last = 1.50
        a = first + (last - first) * u
        # Above the shoulder seam it narrows to the side of the neck.
        if t > .90:
            a = first + (max(first + .02, 1.50 - 1.02 * blend(t, .90, .968)) - first) * u
        return pt(a, min(t, edge(a) - .016), .0190 + .0012 * sin(7 * a + 4 * v))
    begun = len(g.p)
    left = slab(g, 30, 26, sampler(over.clear(table(g, 30, 26, front), .0040 * s)), CANVAS, .0026, edges=(0,))
    over.lay(g, begun)
    # Its facing, turned back along the whole of the edge: broad at the collar, narrow at the hip.
    wide, tall = Drape.span(left)

    def facing(u, v):
        # v runs down the edge from the collar; u from the edge inwards.
        t = TOP[1] - .004 + (FOOT[1] + .010 - TOP[1]) * v
        broad = (.062 - .050 * v ** .75) * sin(pi / 2 * min(1., .12 + v * 7)) ** .6 * s
        a = slant(t) + u * broad / (.165 * s)
        return pt(a, min(t - .020 * u * (1 - v), edge(a) - .012), .0236 + .0030 * sin(pi * u) + .0020 * (1 - u))
    lapel = slab(g, 5, 30, sampler(over.clear(table(g, 5, 30, facing), .0045 * s)), FACING, .0026, flip=True, edges=(0, 1, 2, 3))
    running(g, lambda x, w: lapel(w, x), .86, 44, .02, .98)
    running(g, lambda x, w: lapel(w, x), .12, 44, .02, .98)

    # The standing collar, open in front.
    for side in (-1, 1):
        def stand(u, v, side=side):
            a = side * (.40 + (pi - .40) * u)
            lift = .046 * min(1., u / .08) ** .5
            lean = .0150 + .0090 * v ** 1.3 + .0080 * v * exp(-(u / .12) ** 2)
            return pt(a, min(.955, edge(a) - .020) + lift * v / (b.h / s), lean)
        band = over.clear(table(g, 26, 4, stand), .0045 * s)
        face = slab(g, 26, 4, sampler(band), CANVAS, .0034, flip=side < 0, edges=(0, 3))
        running(g, face, .80, 30, .02, 1.)
        running(g, face, .15, 30, .02, 1.)

    # The yoke: a square piece across the back of the shoulders, its lower edge free.
    def yoke(u, v):
        x = 2 * u - 1
        a = pi + x * 1.20
        low = .792 + .010 * abs(x) ** 2
        t = low + (.972 - low) * v
        return pt(a, min(t, edge(a) - .014), .0215 + .0030 * (1 - v) ** 2 + .0010 * sin(9 * a))
    back = slab(g, 34, 8, sampler(over.clear(table(g, 34, 8, yoke), .0050 * s)), CANVAS, .0030, edges=(0, 1, 2))
    for v in (.07, .16):
        running(g, back, v, 54, .02, .98)
    for u in (.035, .965):
        running(g, lambda x, w, u=u: back(u, x), 0, 12, .05, .95)
    # Seams down the back, each sewn twice.
    for a in (pi, pi - .62, pi + .62):
        for d in (-.012, .012):
            running(g, lambda x, w, a=a, d=d: pt(a + d, .515 + .270 * x, .0142), 0, 34)
    # A seam over each shoulder in front.
    for side in (-1, 1):
        running(g, lambda x, w, side=side: pt(side * (.50 + .92 * x), .905 - .012 * x, .0205 if side > 0 else .0150), 0, 22, .05, .95)

    # The hem of the back hangs over the leather.
    def hem(u, v):
        a = 1.50 + (2 * pi - 3.00) * u
        low = .495 - .030 * blend(u, .80, 1.) + .004 * sin(6 * a)
        return pt(a, low + .075 * v, .0300 - .0150 * v)
    flap = slab(g, 44, 3, hem, CANVAS, .0026, edges=(2,))
    for v in (.12, .32):
        running(g, flap, v, 70, .01, .99)

    # An orange tag at the middle of the yoke, point down, and a kingfisher's feather hanging from it.
    def tag(u, v):
        x = (2 * u - 1) * (.040 * v + .002)
        return back(.5 + x / max(wide_back, 1e-6) * s, .0) + np.array([0, (.058 * v - .040) * s, 0]) + unit(back(.5, 0.) - core(back(.5, 0.))) * (.0030 + .0020 * v) * s
    wide_back, _ = Drape.span(back)
    start = len(g.p)
    g.grid(4, 5, tag, FACING)
    outward(g, start, core)
    if g.level < 3:
        root = tag(.5, .0)
        away = unit(root - core(root))
        across = unit(np.cross([0, 1., 0], away))

        def vane(u, v, under=0.):
            x = 2 * u - 1
            broad = .0125 * sin(pi * (.10 + .85 * v)) ** .7
            return root + s * (np.array([0, -.016 - .100 * v, 0]) + across * (.012 * v + broad * x) + away * (.0030 + .0050 * sin(pi * v) - .0030 * abs(x) - .0008 * under))
        for under in (0, 1):
            start = len(g.p)
            g.grid(3, 9, lambda u, v: vane(u, v, under), PLUME)
            outward(g, start, (lambda q: 2 * q - core(q)) if under else core)
        # The tip of it is white, and its quill pale.
        start = len(g.p)
        g.grid(3, 2, lambda u, v: vane(u, .84 + .16 * v) + away * .0006 * s, TIP)
        outward(g, start, core)
        g.tube([root + s * np.array([0, -.004, 0]) + away * .004 * s] + [vane(.5, v) + away * .0012 * s for v in np.linspace(0, .95, 8)], .0010, TIP, 3)
    return left


def waist(g):
    """The leather wrapped round the waist, the two toggles that hold it on the left, and the belt."""
    pt, s = g.b.point, g.s
    core = axis(g)
    end = LEATHER[2]

    def crush(a, v):
        return .0016 * sin(11 * a + 5 * v) + .0012 * sin(pi * v)
    band = g.wrap(.305, .440, HIDE, .0245, hi=lambda a: leather(a) - .440, wave=crush, span=(1.50 - 2 * pi, end), n=72, m=8)
    if g.level < 3:
        # Its edges are turned and sewn: along the top in front, and down the end by the toggles.
        g.points(60, lambda x: band(.52 + .48 * x, 1.) + unit(band(.52 + .48 * x, 1.) - core(band(.52 + .48 * x, 1.))) * .0010 * s, .0030, HIDE)
        g.points(12, lambda x: band(1., x) + unit(band(1., x) - core(band(1., x))) * .0010 * s, .0030, HIDE)
        running(g, band, .90, 46, .53, .985)
        running(g, lambda x, w: band(w, x), .975, 12, .06, .94)
        # Two wooden toggles, each caught in a loop of rope sewn to the canvas.
        for t in (.545, .430):
            peg = [pt(end - .190 + .290 * x, t + .010 * (x - .5), .0400) for x in np.linspace(0, 1, 7)]
            thick = [.0058, .0084, .0094, .0096, .0094, .0084, .0058]
            for k in range(6):
                g.tube(peg[k:k + 2], (thick[k] + thick[k + 1]) / 2, PEG, 6)
            for k in (0, 1):
                # The loop comes from behind the edge of the leather, goes once round the peg and back.
                def loop(w, k=k, t=t):
                    turn = 2 * pi * w
                    a = end + .215 - .170 * sin(pi * w) ** .8
                    return pt(a, t + .004 + (.016 * sin(turn) if w > .15 and w < .85 else 0.) * (1 if k else -1) * .6 + .006 * (k - .5), .0330 + .0120 * sin(pi * w) ** 2)
                g.points(17, loop, .0026, ROPE)
            g.bead(pt(end + .215, t + .004, .0330), .0066, ROPE)

    # The belt, with its buckle in front and a keeper beside it.
    strap = g.wrap(.268, .322, STRAP, .0345, wave=lambda a, v: .0016 * sin(pi * v) + .0008 * sin(7 * a), n=72, m=3)
    if g.level < 2:
        for v in (.16, .84):
            running(g, strap, v, 100)
    if g.level < 3:
        def frame(k):
            x, y = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)][k]
            return pt(.045 + .072 * x, .295 + .030 * y, .0440)
        g.tube([frame(k) for k in range(5)], .0034, gold, 5)
        g.tube([pt(.045 - .07, .295, .0452), pt(.045 + .08, .295, .0452)], .0022, gold, 4)
        g.wrap(.262, .328, STRAP, .0395, span=(.30, .345), n=3, m=3)


def fall(g, a, y, off=0., flare=.030):
    """Where the skirt of the jerkin passes at angle a and height y."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
    spread = flare * max(0., 1 - y / b.y)
    p += g.s * np.array([spread * sin(a), 0, -spread * .78 * cos(a)])
    p[1] = y
    return p


# The skirt is cut in tabs.  name: from angle, to angle, hem at each end as a share of the hip height, columns
def tabs():
    return {'front right': (-1.42, -.012, .942, .932, 22),
            'front left': (.012, 1.42, .934, .918, 22),
            'back left': (1.52, pi - .010, .930, .936, 24),
            'back right': (pi + .010, 2 * pi - 1.52, .936, .930, 24)}


def skirt(g):
    """The skirt of the jerkin: four tabs that hang from the belt and part towards the hem, each hemmed with two rows of stitching."""
    b, s = g.b, g.s
    core = axis(g)

    def top(a):
        return b.y + b.h * .282
    for name, (a0, a1, hem0, hem1, n) in tabs().items():
        def at(u, v, a0=a0, a1=a1, hem0=hem0, hem1=hem1):
            # The tabs touch at the belt and stand apart at the hem.
            part = .060 * (1 - v) ** 1.2
            a = a0 + part * (1 - u) ** 3 - part * u ** 3 + (a1 - a0) * u
            low = b.y * (hem0 + (hem1 - hem0) * u)
            y = low + (top(a) - low) * v
            fold = .0045 * cos(2 * pi * 2 * u + a0) * (1 - v) ** .8 + .0016 * sin(13 * a + 3 * v)
            return fall(g, a, y, .0120 + fold, .085)
        face = slab(g, n, 9, at, CANVAS, .0024, edges=(0, 1, 2))
        for v in (.035, .075):
            running(g, face, v, 40, .02, .98)
        for u in (.03, .97):
            running(g, lambda x, w, u=u, face=face: face(u, x), 0, 14, .10, .92)

    def proxy(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * .918
        return fall(g, a, low + (b.y + .205 * b.h - low) * v, .012, .085)
    g.skirt = proxy


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        edge = shirt(g, neck)
        jerkin(g, edge)
        waist(g)
        # The cup is worked in ochre thread on the left of the chest.
        g.badge(.60, .745, .0225)
    with group(g, 1):
        skirt(g)
    g.drivers = [(g.skirt, 1, True)]


def trousers(g, leg):
    """Dark brown wool, cut straight, creased at the knee and pushed into the boots. A small red thorn is worked on the right thigh."""
    s, k, h = g.s, leg.knee, leg.hip
    WOOL, SEAM = belt, brown
    tuck = k * .945

    def ease(angle, y, side):
        t = leg.t(y)
        if y < tuck - k * .03:
            return .0048
        swell = .0125 + .0070 * exp(-((t - 1.08) / .15) ** 2) + .0045 * exp(-((t - 1.48) / .28) ** 2) - .0060 * blend(t, 1.62, 1.95)
        # Deep soft creases behind the knee and where the cloth is pushed into the boot.
        rings = sin(39 * t + 1.5 * cos(2 * angle - side) + 2.6 * side) + .5 * sin(64 * t + 3 * angle - side)
        swell += .0036 * rings * (.35 + 1.1 * exp(-((t - 1.06) / .19) ** 2) + .45 * exp(-((t - 1.58) / .13) ** 2))
        swell += .0024 * sin(3 * angle + 7 * t - side) * blend(t, 1.0, 1.3)
        return .0048 + (swell - .0048) * blend(y, tuck - k * .03, tuck + k * .05)
    leg.cloth(WOOL, ease, 40, 62)
    if g.level < 3:
        for side in (-1, 1):
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0007) for y in np.linspace(tuck, leg.waist, 42)], .0020, SEAM, 4)

        # The thorn: a short stem that forks twice, high on the right thigh.
        def on(across, up):
            y = k + (h - k) * (.42 + up)
            angle = .46 + across
            return leg.at(-1, angle, y, ease(angle, y, -1), .0034)
        stem = [(-.010 * sin(5 * w), .030 + .255 * w) for w in np.linspace(0, 1, 13)]
        g.tube([on(*q) for q in stem], .0032, red, 5)
        for root, way, long in ((.55, -1, .17), (.62, 1, .15), (.86, -1, .09), (.90, 1, .10)):
            x0, y0 = -.010 * sin(5 * root), .030 + .255 * root
            g.tube([on(x0 + way * long * 1.6 * w, y0 + long * .62 * w + .03 * w * w) for w in np.linspace(0, 1, 7)], .0024, red, 4)
            if g.level < 2:
                for w0, turn in ((.5, .8), (.85, -.7)):
                    xa, ya = x0 + way * long * 1.6 * w0, y0 + long * .62 * w0 + .03 * w0 * w0
                    g.tube([on(xa + way * turn * .045 * w, ya + .040 * w) for w in np.linspace(0, 1, 4)], .0017, red, 4)


def shoes(g, foot):
    """Tall boots of brown leather, much worn: a deep cuff turned down below
    the knee, the leg sunk in folds, and a strap from the heel over the instep."""
    s, leg = g.s, foot.leg
    k = leg.knee
    HIDE_, CUFF, SOLE, SEAM = brown, suede, belt, cord
    top = k * .965
    ankle = foot.ankle + .048 * s
    long = foot.long + .025 * s
    back = foot.back + .012 * s
    thick = .012 * s
    heel = .011 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        def loose(angle, v, side=side):
            # Old soft leather: it has sunk in folds half way up the leg.
            folds = sin(19 * v + 2.2 * cos(3 * angle - 3 * v) - side) + .5 * sin(33 * v + 2 * angle + side)
            return max(.0072, .0125 + .0075 * folds * (.30 + .9 * exp(-(v / .34) ** 2) + .4 * exp(-((v - .55) / .2) ** 2)) * min(1, v * 7) + .0022 * cos(8 * angle + 3 * v))

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            y = ankle + (top - ankle) * v
            return leg.at(side, angle, y, loose(angle, v), lift)
        g.patch(44, 26, shaft, HIDE_, side < 0)

        # The cuff, turned down: deeper on the outside of the leg than on the inside.
        def cuff(u, v, side=side):
            angle = 2 * pi * u
            deep = k * (.215 + .030 * sin(angle))
            y = top - deep * (1 - v)
            return leg.at(side, angle, y, loose(angle, 1.) + .0032, .0030 + .0090 * (1 - v) ** .75 + .0014 * sin(5 * angle + 2 * v))
        slab(g, 44, 6, cuff, CUFF, .0036, flip=side < 0, edges=(2,))
        g.patch(44, 2, lambda u, v: cuff(u, 1.) + (shaft(u, .97, -.004) - cuff(u, 1.)) * v, CUFF, side < 0)
        if g.level < 3:
            g.tube([shaft(.25, v, .0014) for v in np.linspace(.08, .72, 22)], .0020, SEAM, 4)

        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.77 + .26 * blend(f, .10, .60) - .15 * blend(f, .78, 1.)) + .0072 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .72
            lift = .007 * s * blend(f, .80, 1.) ** 2
            return np.array([side * (.5 * (inner + outer) + half * spread), lift, back - f * long + grow * cos(turn)]), f

        def step(f):
            return heel * (1 - blend(f, .30, .36))

        def welt(u):
            q, f = plan(u, .0038 * s)
            q[1] += thick + step(f)
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + step(f) + (.029 + .009 * blend(f, .6, .2)) * s
            return q

        def girth(u):
            q, f = plan(u)
            pull = .30 + .22 * blend(f, .40, .95)
            # Round the heel the leather stands up straight: the leg of the trousers is inside it.
            free = blend(f, .0, .24)
            q[0] += (side * ax - q[0]) * pull * (.30 + .70 * free)
            q[2] += (az - .026 * s - q[2]) * pull * .80 * free
            reach = max(0., min(1., (back - q[2]) / foot.long))
            q[1] = max(thick + heel + .045 * s, foot.section(reach)[2] * (.70 + .30 * blend(f, .25, .85)) + .015 * s)
            return q

        def collar(u, side=side):
            # Round the ankle the same way as round the sole: heel behind, outside out.
            return shaft(.5 - u, 0.)
        upper = Drape.through([welt, wall, girth, collar])
        g.patch(44, 18, upper, HIDE_, side > 0)

        def sole(u, v):
            q, f = plan(u, .0038 * s)
            q[1] = (q[1] + thick + step(f)) * v - .001 * (1 - v) + (0 if v else .007 * s * blend(f, .31, .37) * (1 - blend(f, .82, 1.)))
            return q
        g.patch(44, 3, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            middle = np.array([side * ax, q[1], back - .5 * long])
            return q + (middle - q) * v * .96
        g.patch(44, 4, tread, SOLE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0029, SOLE)
            g.stitch(lambda u, v: welt(u) + [0, .004 * s, 0], 0, 54, SEAM, r=.0011)

        # The strap: from either side of the heel up over the instep.
        def band(x, w, side=side):
            row = .33 + .47 * sin(pi * x) ** 1.2 + .13 * (w - .5)
            q = upper(.10 + .80 * x, min(.97, max(.03, row)))
            return q + unit(q - np.array([side * ax, q[1] * .6, back - .45 * long])) * .0030 * s
        g.patch(40, 2, band, CUFF, side > 0)


def head(g, at):
    """A thong plaited in two strands round the brow, an orange tag behind the left ear and a kingfisher's feather hanging from it."""
    middle = (at(0, 0, 0) + at(pi, 0, 0)) / 2

    def core(q):
        return np.array([middle[0], q[1], middle[2]])
    if g.level > 2:
        g.patch(40, 2, lambda u, v: at(2 * pi * u - pi, (v - .5) * .010, .005), brown)
    for k in range(2):
        g.points(121, lambda t: at(2 * pi * t, .0052 * sin(2 * pi * 13 * t + k * pi), .0062 + .0034 * cos(2 * pi * 13 * t + k * pi)), .0036, (brown, belt)[k])
    turn = 2.05

    def tag(u, v):
        x = (2 * u - 1) * (.016 * (1 - v) + .001)
        return at(turn + x / .09, -.004 - .030 * v, .0125 + .0010 * v)
    start = len(g.p)
    g.patch(3, 4, tag, orange)
    outward(g, start, core)
    if g.level < 3:
        def vane(u, v, under=0.):
            x = 2 * u - 1
            broad = .0105 * sin(pi * (.10 + .85 * v)) ** .7
            return at(turn + .10 * v + broad * x / .09, -.036 - .082 * v, .0130 + .0040 * sin(pi * v) - .0025 * abs(x) - .0007 * under)
        for under in (0, 1):
            start = len(g.p)
            g.patch(3, 8, lambda u, v: vane(u, v, under), ink)
            outward(g, start, (lambda q: 2 * q - core(q)) if under else core)
        start = len(g.p)
        g.patch(3, 2, lambda u, v: vane(u, .84 + .16 * v) + unit(vane(.5, .9) - core(vane(.5, .9))) * .0006 * g.s, petal)
        outward(g, start, core)
