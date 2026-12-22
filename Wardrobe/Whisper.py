"""The Whisper, cut from its concept sheet in art/Armour/Enthraller.

A cropped bodice of dark leather, built of overlapping pieces that end in
points, over a cream shirt whose full sleeves are caught into laced bracers.
A lilac scarf is wound high round the neck, to be pulled up over the mouth,
and fine gilt chains hung with pearls fall from under it. A broad wine sash is
wound low round the hips and knotted on the left, its ends hanging to the knee
with a fringed length of figured cloth. Over everything lies a great shawl of
wine wool: bunched like a hood behind the neck, thrown over the right shoulder
and arm, and falling down the back and the right side in ragged layers, the
figured ones worked with a moth's eye. Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np

from model import unit, blue, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, ragged, couch, blanket, turnup

SHIRT, HIDE, STRAP, THONG = linen, brown, belt, cord
SHAWL, FIGURED, SCARF = wine, ink, rose
THREAD, PEARL = quilt, petal
PUPIL, IRIS, HALO, RING = blue, orange, red, willow


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


def axis(g):
    """Somewhere inside the wearer at the height of a point, for telling which side of a cloth faces out."""
    middle = .5 * (g.b.point(0, .5, 0)[2] + g.b.point(pi, .5, 0)[2])
    return lambda q: np.array([0., q[1], middle])


def torn(x, seed):
    """A torn edge: how far the hem wanders at x, between -1 and 1. No square notches."""
    return .46 * sin(5 * x + seed) + .30 * sin(11 * x + 2.3 * seed) + .16 * sin(23 * x + 4.1 * seed) + .08 * sin(41 * x + 1.7 * seed)


def roll(g, line, out, thick, mat, n, m=7, reach=(-2.0, 2.0), closed=True, tall=1., seed=0.):
    """A soft fold of cloth. line(u) is its middle, out(u) the way it faces and
    thick(u) how far it stands out; it is `tall` times as high as that. Only
    its outside is drawn, from under it to over its top."""
    def at(u, v):
        phi = reach[0] + (reach[1] - reach[0]) * v
        crease = 1 + .07 * sin(3 * phi + 9 * u + seed) * cos(phi)
        return line(u) + thick(u) * crease * (cos(phi) * out(u) + tall * sin(phi) * np.array([0., 1., 0.]))
    face = table(g, n, m, at)
    if closed:
        face[:, -1] = face[:, 0]
    sheet(g, face, mat)
    return face


def tip(d, wide, deep):
    """A point cut into an edge: deep at its middle, gone at `wide` to either side."""
    return deep * max(0., 1 - abs(d) / wide)


def piece(g, n, m, fn, mat, thick, core, edges=()):
    """A slab whose outer face looks away from core(point), whichever way its rows run."""
    probe = np.array([[fn(u, v) for u in (.45, .55)] for v in (.45, .55)])
    q = probe.mean((0, 1))
    flip = bool(np.cross(probe[1, 0] - probe[0, 0], probe[0, 1] - probe[0, 0]) @ (q - core(q)) < 0)
    return slab(g, n, m, fn, mat, thick, flip=flip, edges=edges)


def drop(g, at, long, mat=THREAD, pearl=.0046):
    """A pearl hanging by a thread from `at`."""
    if g.level > 2:
        return
    end = at - np.array([0, long * g.s, 0])
    if g.level < 2:
        g.tube([at, end], .0009, mat, 3)
    g.bead(end - np.array([0, pearl * g.s, 0]), (pearl, pearl * 1.35, pearl), PEARL)


def fringe(g, face, count, long, mat=THREAD, lo=0., hi=1., thick=.0011, core=None):
    """Threads hanging from the lower edge of a panel, no two the same length."""
    if g.level > 2:
        return
    count = max(3, round(count * (1., .6, .35)[g.level]))
    for k in range(count):
        u = lo + (hi - lo) * (k + .5 + .25 * sin(k * 3.1)) / count
        root = face(u, 0.)
        down = long * g.s * (.72 + .28 * sin(k * 2.3) ** 2)
        sway = np.array([.004 * sin(k * 1.7), 0, .004 * cos(k * 2.9)]) * g.s
        g.tube([root + np.array([0, .004 * g.s, 0]), root - np.array([0, down * .5, 0]) + sway * .5, root - np.array([0, down, 0]) + sway], thick, mat, 3)


def eye(g, face, at, size, core):
    """A moth's eye laid on the cloth: a dark pupil, an ochre iris, a rose halo and a dark ring.

    Each is a piece of its own that follows the cloth. The eye is measured out
    in the plane of the cloth at its middle, so it is round however the panel
    is cut, fluted or laid on the sheet. at is its middle on the panel and
    size its radius in metres on the human pattern."""
    if g.level > 3:
        return
    step = .02

    def frame(u, v):
        across = (face(min(u + step, 1.), v) - face(max(u - step, 0.), v)) / (min(u + step, 1.) - max(u - step, 0.))
        up = (face(u, min(v + step, 1.)) - face(u, max(v - step, 0.))) / (min(v + step, 1.) - max(v - step, 0.))
        return across, up
    centre = face(*at)
    across, up = frame(*at)
    e1 = unit(across)
    out = unit(np.cross(across, up))
    if out @ (centre - core(centre)) < 0:
        out = -out
    e2 = unit(np.cross(out, e1))
    if e2 @ up < 0:
        e2 = -e2

    def place(x, y):
        """The point of the cloth that lies x across and y up from the middle of the eye."""
        u, v = at
        for _ in range(4):
            q = face(u, v)
            du, dv = frame(u, v)
            miss = centre + x * e1 + y * e2 - q
            miss -= out * (miss @ out)
            step_, *_ = np.linalg.lstsq(np.column_stack([du, dv]), miss, rcond=None)
            u, v = min(max(u + step_[0], 0.), 1.), min(max(v + step_[1], 0.), 1.)
        q = face(u, v)
        du, dv = frame(u, v)
        lift = unit(np.cross(du, dv))
        if lift @ out < 0:
            lift = -lift
        return q + lift * .0022 * g.s
    spokes = max(10, round(40 * g.rate))
    radius = size * g.s
    for k, (inner, outer, squash, mat, turns) in enumerate(((0., .26, .82, PUPIL, 3), (.26, .56, .94, IRIS, 3), (.56, .80, .98, HALO, 2), (.80, 1., 1., RING, 2))):
        def ring(u, v, inner=inner, outer=outer, squash=squash):
            angle = 2 * pi * u
            share = inner + (outer - inner) * v
            # The outer edge wanders a little, as a woven figure does.
            r = radius * share * (1 + (.05 * sin(5 * angle) if share > .99 else 0))
            return place(r * cos(angle), r * (squash + (1 - squash) * share) * sin(angle))
        start = len(g.p)
        g.grid(spokes, max(1, round(turns * max(g.rate, .5))), ring, mat)
        outward(g, start, core)


def sleeves(g):
    """Cream sleeves that billow between the leather of the upper arm and the laced bracers."""
    s = g.s
    for side in (-1, 1):
        cut = Drape.arm(g, side)
        g.sleeve(side, -.19, .34, SHIRT, .014, None, 0., seam=SHIRT)
        along = unit(cut.center(.9) - cut.center(.1))
        middle = lambda q, cut=cut, along=along: cut.center(.5) + along * ((q - cut.center(.5)) @ along)

        # The fullness of the sleeve, gathered above and below and sagging towards the bracer.
        def puff(u, v, side=side):
            angle = 2 * pi * u
            t = .270 + .385 * v
            swell = sin(pi * v) ** .75 * (1 + .34 * sin(2 * pi * (v - .40)))
            gathers = (.0034 * sin(13 * angle + 2 * v + side) + .0020 * sin(23 * angle - 3 * v)) * (.35 + .65 * abs(2 * v - 1) ** 1.5)
            folds = .0030 * sin(9 * v + 2 * cos(2 * angle + side)) * sin(pi * v)
            return on_arm(g, side, t, angle, .0080 + .0230 * swell + gathers + folds)
        start = len(g.p)
        g.grid(max(8, round(32 * g.rate)), max(4, round(16 * g.rate)), puff, SHIRT)
        outward(g, start, middle)

        # Leather over the upper arm.
        def upper(u, v, side=side):
            angle = 2 * pi * u
            t = -.015 + (.310 + .030 * cos(angle + side)) * v
            # Coarser copies cut corners, so they stand a little further off.
            return on_arm(g, side, t, angle, .0200 + .0026 * g.level + .0014 * sin(7 * angle + 5 * v) + .0020 * v + .0030 * (1 - v) ** 2)
        start = len(g.p)
        g.grid(max(14, round(26 * g.rate)), max(3, round(8 * g.rate)), upper, HIDE)
        outward(g, start, middle)
        if side > 0:
            # Three straps buckled round it, as the left arm shows.
            for k in range(3):
                def strap(u, v, k=k, side=side):
                    angle = 2 * pi * u
                    t = .045 + .086 * k + .034 * v + .022 * cos(angle + .8 * k)
                    return on_arm(g, side, t, angle, .0245 + .0026 * g.level + .0012 * sin(pi * v))
                start = len(g.p)
                g.grid(max(14, round(26 * g.rate)), 1, strap, STRAP)
                outward(g, start, middle)
                if g.level < 3:
                    g.bead(on_arm(g, side, .062 + .086 * k + .022 * cos(1.2 + .8 * k), 1.2, .0265), .0038, gold)

        # The bracer: stiff leather from below the elbow to the wrist, laced crosswise.
        def bracer(u, v, lift=0., side=side):
            angle = 2 * pi * u
            t = .615 + .020 * cos(angle) + (.320 - .020 * cos(angle)) * v
            return on_arm(g, side, t, angle, .0132 - .0048 * v + .0010 * sin(6 * angle + 3 * v) + lift)
        start = len(g.p)
        g.grid(max(8, round(26 * g.rate)), max(3, round(10 * g.rate)), bracer, STRAP)
        outward(g, start, middle)
        if g.level < 3:
            for v in (0., 1.):
                g.tube([bracer(u, v, .0010) for u in np.linspace(0, 1, 25)], .0022, HIDE, 4)
            for k in range(4 if g.level < 2 else 2):
                g.tube([bracer((.5 * w + .25 * k + .12) % 1., .08 + .84 * w, .0016) for w in np.linspace(0, 1, 15)], .0017, THONG, 3)

        # The cuff of the shirt shows below it as a soft frill, with an inside of its own.
        def frill(u, v, side=side):
            angle = 2 * pi * u
            return on_arm(g, side, .925 + .068 * v, angle, .0080 + .0105 * v + .0030 * sin(9 * angle + side) * v)
        face = table(g, 24, 3, frill)
        out = Drape.normals(face)
        if (out * (face - cut.center(.96))).sum() < 0:
            out = -out
        start = len(g.p)
        sheet(g, face, SHIRT)
        outward(g, start, middle)
        start = len(g.p)
        sheet(g, face - out * .0012 * s, SHIRT)
        outward(g, start, lambda q, middle=middle: 2 * q - middle(q))


def shirt(g, neck):
    """The body of the shirt. Little of it shows: the yoke between the bodice and the scarf."""
    def folds(a, v):
        return (.0036 * sin(13 * a + v * 1.6) + .0022 * sin(27 * a - 2 * v)) * (1 - .6 * v)

    edge = lambda a: max(1.012 + .026 * (.5 - .5 * cos(a)), neck.floor(a) + .004)
    start, first = len(g.p), len(g.f)
    g.wrap(.035, .90, SHIRT, .0065, hi=lambda a: edge(a) - .90, wave=folds, m=20, n=64)
    neck.finish(start, first, SHIRT)


def bodice(g):
    """Dark leather, cropped at the waist. Its lower edge is cut in points, the
    middle of the front is one long piece closed with studs, and three bands
    lie across the right side on the slant, each lapping the one below."""
    pt, s = g.b.point, g.s

    def points(a):
        return -(tip(near(a, .12), .34, .105) + tip(near(a, -.62), .24, .060) + tip(near(a, 1.20), .26, .055)
                 + tip(near(a, -1.45), .24, .045) + tip(near(a, pi), .42, .040))

    def skirt(u, v):
        # The edge of the bodice stands a little away from the sash and ends in points.
        a = 2 * pi * u - pi
        low = .262 + points(a)
        t = low + (.300 - low) * v
        return pt(a, t, .0150 + .0060 * (1 - v) + .030 * (1 - blend(t, .15, .24)))

    def top(a):
        # High over the bust and the shoulder blades, cut away under the arms.
        return -.050 * exp(-(near(abs(a), 1.55) / .42) ** 2) + .018 * exp(-(near(a, pi) / .9) ** 2)

    def crease(a, v):
        return .0014 * sin(9 * a + 5 * v) + .0010 * sin(21 * a - 3 * v)
    g.wrap(.130, .800, HIDE, .0125, hi=top, wave=crease, n=72, m=22)
    slab(g, 72, 3, skirt, HIDE, .0030, edges=(2,))
    core = axis(g)

    # The long middle piece, a little to the left, pointed below.
    def middle(u, v):
        a = -.085 + .50 * u
        low = .262 - .115 * (1 - abs(2 * u - 1.) ** 1.3) + .03 * u
        t = low + (.792 - .012 * u - low) * v
        return pt(a, t, .0172 + .0012 * sin(pi * u) + .031 * (1 - blend(t, .15, .24)))
    face = slab(g, 10, 24, middle, STRAP, .0030)
    if g.level < 3:
        for k in range(7):
            g.bead(face(.13, .13 + .125 * k) + unit(face(.13, .5) - core(face(.13, .5))) * .0020 * s, .0040, gold)
        g.tube([face(.26, v) + unit(face(.26, v) - core(face(.26, v))) * .0008 * s for v in np.linspace(.04, .98, 20)], .0013, THONG, 3)
        drop(g, face(.5, 0.), .034)
    # Three bands across the right side, each ending in a point towards the middle.
    for k in range(3):
        def band(u, v, k=k):
            a = -1.34 + 1.30 * u
            sharp = .060 * max(0., (u - .72) / .28) ** 1.2
            t = (.725 - .128 * k) - (.150 + .02 * k) * u + (.112 - .9 * sharp) * v + sharp * .5
            return pt(a, t, .0162 + .0024 * (2 - k) + .0010 * sin(pi * v))
        face = slab(g, 22, 5, band, STRAP if k % 2 else HIDE, .0030, edges=(1, 2, 3))
        if g.level < 3:
            g.bead(face(.94, .5) + unit(face(.94, .5) - core(face(.94, .5))) * .0020 * s, .0038, gold)
            if k == 2:
                drop(g, face(1., .5), .040)
    # A broad belt closes the back.
    g.wrap(.330, .405, STRAP, .0170, span=(1.25, 2 * pi - 1.25), n=40, m=3)
    if g.level < 3:
        for a in np.linspace(1.6, 2 * pi - 1.6, 7):
            g.bead(pt(a, .368, .0195), .0040, gold)


def chains(g):
    """Fine gilt chains across the chest, hung with pearls."""
    if g.level > 2:
        return
    pt, s = g.b.point, g.s
    for k, (left, right, high, sag, pearls) in enumerate(((-.50, .62, .835, .075, (.5,)), (-.42, .58, .815, .125, (.30, .68)),
                                                           (-.30, .52, .800, .175, (.5,)), (-.12, .40, .790, .215, (.36, .64)))):
        def chain(w, left=left, right=right, high=high, sag=sag, k=k):
            a = left + (right - left) * w
            return pt(a, high - sag * sin(pi * w) ** .8 + .006 * sin(5 * w + k), .0245 + .0010 * k)
        g.tube([chain(w) for w in np.linspace(0, 1, 25)], .0010, THREAD, 3)
        for w in pearls:
            drop(g, chain(w), .012 + .006 * k)
    # One longer strand hangs straight down with two pearls.
    top = pt(.20, .62, .0245)
    g.tube([top, top - np.array([0, .050 * s, 0])], .0010, THREAD, 3)
    drop(g, top - np.array([0, .016 * s, 0]), .012)
    drop(g, top - np.array([0, .050 * s, 0]), .010)


def sash(g):
    """Wine cloth wound five times round the hips, rising to the knot on the left.
    One turn shows the figured side."""
    pt = g.b.point
    start = len(g.p)
    for k, (low, tall, cloth, out) in enumerate(((-.048, .086, SHAWL, .027), (.000, .072, SHAWL, .036), (.040, .070, FIGURED, .040),
                                                 (.082, .076, SHAWL, .035), (.130, .066, SHAWL, .028))):
        def tilt(a, k=k):
            return .046 * cos(a - 1.15) + .009 * sin(3 * a + 1.3 * k) + .006 * sin(a * 2 + k)

        def crush(a, v, k=k, out=out):
            roll_ = .0140 * sin(pi * v) ** .55
            twist = .0042 * sin(2 * pi * (1.6 * v + (3.5 + k) * a / pi) + k) + .0020 * sin(2 * pi * (3 * v - 7 * a / pi))
            # Flatter at the sides, where the arms hang.
            flat = exp(-(near(abs(a), 1.62) / .34) ** 2)
            return (roll_ + twist + .0026 * cos(7 * a + k)) * (1 - .45 * flat) - (out - .020) * .55 * flat
        g.wrap(low, low + tall, cloth, out, hem=tilt, hi=tilt, wave=crush, n=72, m=8)
    g.band_range = (start, len(g.p))
    # The knot on the left hip: the two ends crossed, and the bunch they make behind it.
    for k, (a0, a1, t0, t1, thick, off) in enumerate(((.72, 1.16, .215, .085, .0200, .050), (1.14, .76, .200, .100, .0190, .054), (1.95, 2.45, .150, .085, .0190, .036))):
        g.tube([pt(a0 + (a1 - a0) * w, t0 + (t1 - t0) * w + .012 * sin(pi * w), off + .010 * sin(pi * w)) for w in np.linspace(0, 1, 9)], thick, SHAWL, 8)


def fall(g, a, y, off=0.):
    """Where cloth hanging from the sash passes at angle a and height y."""
    b = g.b
    p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
    spread = .045 * max(0., 1 - y / b.y)
    p += g.s * np.array([spread * sin(a), 0, -spread * .75 * cos(a)])
    p[1] = y
    return p


# What hangs from the sash, from the skin outwards. Heights are shares of the
# hip height, so the lengths follow the leg and not the torso.
#   name: cloth, from angle, to angle, hem, how far out, top (share of the torso),
#         columns, rows, seed, depth of the flutes, flutes to a turn
def hems():
    def tasset(a):
        return .925 - tip(near(a, -.60), .40, .070)

    def apron(a):
        return .880 - tip(near(a, .30), .30, .040) + .008 * torn(9 * a, 2.)

    def under(a):
        return .365 + .30 * abs(near(a, .98) / .40) ** 1.4 + .028 * torn(9 * a, 8.)

    def front(a):
        return .540 + .22 * abs(near(a, .86) / .40) ** 1.4 + .024 * torn(11 * a, 3.)

    def back(a):
        return .560 + .24 * abs(near(a, 2.24) / .38) ** 1.4 + .026 * torn(11 * a, 5.)

    def short(a):
        return .780 + .06 * abs(near(a, 2.16) / .30) ** 2 + .008 * torn(13 * a, 6.)
    return {'tasset': (HIDE, -1.00, -.20, tasset, .012, .110, 12, 6, 1., .000, 1),
            'apron': (FIGURED, .02, .58, apron, .016, .100, 10, 6, 2., .004, 9),
            'under': (SHAWL, .60, 1.34, under, .006, .120, 16, 20, 8., .012, 7),
            'back': (SHAWL, 1.88, 2.60, back, .012, .130, 14, 16, 5., .010, 8),
            'front': (SHAWL, .48, 1.24, front, .016, .130, 16, 16, 3., .010, 9),
            'short': (FIGURED, 1.86, 2.46, short, .024, .135, 12, 9, 6., .006, 9)}


def hangings(g):
    """The ends of the sash on the left, the fringed pieces in front, and the leather over the right thigh."""
    b, s = g.b, g.s
    core = axis(g)
    pieces = hems()
    faces = {}
    for name, (cloth, a0, a1, hem, off, high, n, m, seed, flute, count) in pieces.items():
        def at(u, v, a0=a0, a1=a1, hem=hem, off=off, high=high, seed=seed, flute=flute, count=count):
            a = a0 + (a1 - a0) * u
            low = b.y * hem(a)
            y = low + (b.y + b.h * high - low) * v
            wave = flute * sin(count * a + seed) * (1 - v) ** .8 + .0030 * sin(47 * a + 3 * v + seed) * (1 - v)
            return fall(g, a, y, off + wave)
        faces[name] = slab(g, n, m, at, cloth, .0030 if cloth == HIDE else .0016, edges=(0, 1, 2) if cloth == HIDE else ())
    fringe(g, faces['apron'], 26, .050)
    fringe(g, faces['short'], 34, .085)
    fringe(g, faces['front'], 30, .045, lo=.05, hi=.95)
    fringe(g, faces['under'], 26, .040, mat=SHAWL, thick=.0014)
    if g.level < 3:
        # A gilt medallion on the front end, and scrolls on the one behind.
        face = faces['front']
        for reach in (.085, .055):
            couch(g, face, [(.50 + reach * cos(w) * 1.25, .30 + reach * sin(w)) for w in np.linspace(0, 2 * pi, 17)], .0016, THREAD, core=core, sides=3)
        for turn in range(4):
            w = turn * pi / 2 + pi / 4
            couch(g, face, [(.50 + r * cos(w + .5 * sin(3 * r * 9)) * 1.25, .30 + r * sin(w + .5 * sin(3 * r * 9))) for r in np.linspace(.0, .12, 7)], .0014, THREAD, core=core, sides=3)
        face = faces['back']
        for k in range(3):
            couch(g, face, [(.25 + .25 * k + .07 * sin(7 * v + k), v) for v in np.linspace(.10, .78, 15)], .0015, THREAD, core=core, sides=3)
        for name in ('front', 'back', 'short', 'apron', 'under'):
            couch(g, faces[name], [(u, .035 + .012 * sin(40 * u)) for u in np.linspace(.03, .97, 25)], .0015, THREAD, core=core, sides=3)
        drop(g, faces['front'](.15, .62), .030)
        drop(g, faces['front'](.70, .50), .034)
        drop(g, faces['apron'](.10, .55), .030)
        blanket(g, faces['tasset'], 'v0', 16, .08, THONG, core=core)
    return pieces


def curtain(g):
    """The end of the shawl that falls from the right shoulder down the outside of the arm.

    It is drawn round where the arm hangs when it is lowered, open towards
    the front so that the forearm comes out of it, and spreads as it falls:
    wine from under the arm to the hip, the figured length with its eye below
    that, and two more of wine to the knee and the shin. Angles here run
    round the arm: 0 is straight out to the side, a quarter turn the front."""
    b, s = g.b, g.s
    arm = Drape.arm(g, -1)
    sx, sy, sz = (float(v) for v in arm.sh)
    long = float(np.linalg.norm(arm.wr - arm.sh))
    lean = float(arm.sh[2] - arm.wr[2]) / long          # the lowered arm hangs a little forward of the shoulder
    crown = b.y + .72 * b.h

    def line(y):
        # Where the arm hangs at rest: a little out from the body and forward of the shoulder.
        down = min(max(sy - y, 0.), long)
        return np.array([sx - .10 * down, y, sz - lean * down])
    core = lambda q: line(q[1])

    def hang(turn, y, off):
        elbow = crown - .22 * b.h
        sink = min(1.35, max(0., (elbow - y) / (elbow - .45 * b.y)))
        # It comes out from under the cloth on the arm, close to the arm; below the
        # elbow it is wide at the side and stays close at the front edge.
        rise = blend(crown - y, 0., .22 * b.h)
        reach = (.074 + (.014 + off) * rise + .152 * sink ** 1.15) * s * (1 - .40 * blend(turn, .45, 1.20) * rise)
        return line(y) + np.array([-reach * cos(turn), 0., -.9 * reach * sin(turn)])

    def hip(turn):
        return 1.040 + .030 * turn + .014 * torn(11 * turn, 2.)

    def eyed(turn):
        return .770 + .050 * turn + .014 * torn(15 * turn, 4.) - tip(turn - .25, .26, .040)

    def knee(turn):
        return .500 + .14 * abs((turn - .50) / .48) ** 1.4 + .026 * torn(13 * turn, 7.)

    def shin(turn):
        return .330 + .22 * abs((turn - .42) / .38) ** 1.4 + .028 * torn(13 * turn, 9.)
    #         cloth, from, to, hem, how far out, top (share of the torso), columns, rows, seed, depth of the flutes, flutes
    pieces = {'shin': (SHAWL, .10, .78, shin, .000, .30, 12, 22, 9., .017, 12),
              'knee': (SHAWL, .04, .96, knee, .009, .38, 14, 20, 7., .017, 11),
              'eyed': (FIGURED, -.02, 1.22, eyed, .018, .48, 18, 14, 4., .013, 9),
              'hip': (SHAWL, -.06, 1.28, hip, .027, .72, 18, 12, 2., .012, 8)}
    faces = {}
    for name, (cloth, t0, t1, hem, off, high, n, m, seed, flute, count) in pieces.items():
        def at(u, v, t0=t0, t1=t1, hem=hem, off=off, high=high, seed=seed, flute=flute, count=count):
            turn = t0 + (t1 - t0) * u
            low = b.y * hem(turn)
            y = low + (b.y + b.h * high - low) * v
            # Every length hangs in the same folds, deeper towards the hem, so none comes through another.
            deep = min(1., max(0., (crown - .22 * b.h - y) / (.40 * b.y))) ** .7
            wave = .014 * sin(9.5 * turn + 1.3) * deep + .0022 * sin(31 * turn + 3 * v + seed) * (1 - v)
            return hang(turn, y, off + wave)
        faces[name] = piece(g, n, m, at, cloth, .0016, core)
    eye(g, faces['eyed'], (.62, .42), .082, core)
    fringe(g, faces['eyed'], 40, .050)
    fringe(g, faces['knee'], 30, .035, mat=SHAWL, thick=.0014)
    fringe(g, faces['shin'], 24, .040, mat=SHAWL, thick=.0014)
    if g.level < 3:
        for name in pieces:
            couch(g, faces[name], [(u, .030 + .010 * sin(38 * u)) for u in np.linspace(.02, .98, 31)], .0016, THREAD, core=core, sides=3)
        face = faces['eyed']
        for k, (u, lean_) in enumerate(((.22, 1), (.95, -1))):
            couch(g, face, [(u + lean_ * (.05 * sin(5 * v) + .04 * v), v) for v in np.linspace(.08, .80, 15)], .0016, THREAD, core=core, sides=3)

    def side(w, v):
        # For the simulated mantle: this end of it, from the front edge round to behind the arm.
        turn = 1.20 - 1.18 * w
        bottom = b.y * min(hem(min(max(turn, t0), t1)) for cloth, t0, t1, hem, *rest in pieces.values() if t0 - .2 <= turn <= t1 + .2)
        return hang(turn, bottom + (crown - bottom) * v, .012)
    return side


def scarf(g):
    """The lilac scarf: wound round and round the neck in soft rolls, high
    enough to pull over the mouth, the lowest turn hanging in a swag on the chest."""
    b, pt, s = g.b, g.b.point, g.s
    middle = .5 * (pt(0, 1., 0)[2] + pt(pi, 1., 0)[2])
    core = lambda q: np.array([0., q[1], middle])
    faces = []
    #        height behind, how far it sags in front, where it sags most, how far it stands out, how far off the neck
    turns = ((.900, .140, .20, .0255, .036), (.935, .112, .02, .0275, .040), (.972, .080, .26, .0265, .037),
             (1.012, .054, -.05, .0235, .032), (1.050, .034, .10, .0195, .027))
    for k, (high, sag, where, thick, off) in enumerate(turns):
        def line(u, high=high, sag=sag, where=where, off=off, k=k):
            a = 2 * pi * u - pi
            front = max(0., cos(a - where)) ** 1.25
            return pt(a, high - sag * front + .007 * sin(3 * a + 1.9 * k) + .004 * sin(7 * a + k), off + .005 * sin(2 * a + k))

        def out(u):
            a = 2 * pi * u - pi
            return np.array([sin(a), 0., -cos(a)])

        def girth(u, thick=thick, k=k):
            a = 2 * pi * u - pi
            return thick * s * (1 + .22 * sin(3 * a + 2.1 * k) + .12 * sin(8 * a + k) + .07 * sin(19 * a + 3 * k))
        faces.append(roll(g, line, out, girth, SCARF, 60, 7, tall=1.5, seed=k))
    # Nobody looks down inside it: the top turn is tucked in towards the neck.
    rim = faces[-1][-1]
    n = len(rim) - 1

    def lip(u, w):
        q = rim[round(u * n)]
        return q + unit(core(q) - q) * .030 * s * w - np.array([0, .016 * s * w * w, 0])
    start = len(g.p)
    g.grid(n, 2, lip, SCARF)
    outward(g, start, lambda q: q - np.array([0., 1., 0.]))
    if g.level < 3:
        low = sampler(faces[0], closed=True)
        drop(g, low(.5 + .50 / (2 * pi), .30), .024)
        # A few darns in gilt thread, as on the sheet.
        for u, v in ((.545, .55), (.47, .62), (.60, .50)):
            for k in range(3):
                couch(g, sampler(faces[1], closed=True), [(u + .007 * k, v), (u + .007 * k + .004, v + .16)], .0011, THREAD, core=core, sides=3)


def hood(g):
    """The top of the shawl: bunched behind the neck like a hood thrown back,
    lying over both shoulders, and falling over the right of the chest."""
    from scipy.interpolate import PchipInterpolator
    b, pt, s = g.b, g.b.point, g.s
    core = axis(g)
    first, last = .95, 2 * pi - .30
    knots = [.95, 1.57, 2.2, pi, 2 * pi - 2.2, 2 * pi - 1.57, 2 * pi - 1.2, 2 * pi - .75, 2 * pi - .30]
    low = PchipInterpolator(knots, [.905, .868, .76, .60, .77, .895, .74, .60, .80])

    def at(u, v):
        a = first + (last - first) * u
        bottom = float(low(a))
        top = 1.000 - .035 * (1 - blend(u, .0, .08)) - .035 * (1 - blend(1 - u, .0, .08))
        t = bottom + (top - bottom) * v
        back = exp(-(near(a, pi) / 1.9) ** 4)
        thick = .020 + .024 * back + .020 * exp(-(near(a, pi) / 1.1) ** 2)
        return pt(a, t, thick + .010 * sin(pi * v) ** .6 + .0030 * sin(13 * a + 5 * v))
    piece(g, 64, 8, at, SHAWL, .0040, core, edges=(0, 1, 2))
    # Four heavy folds lie on it, each hanging lower than the one inside it.
    for k, (share, thick, off) in enumerate(((.07, .0300, .054), (.30, .0330, .056), (.54, .0300, .053), (.78, .0250, .049))):
        def line(u, share=share, off=off, k=k):
            a = first + (last - first) * u
            bottom = float(low(a))
            top = 1.000 - .035 * (1 - blend(u, .0, .08)) - .035 * (1 - blend(1 - u, .0, .08))
            deep = (top - bottom) / .37
            return pt(a, bottom + (top - bottom) * share + (.012 * sin(5 * a + 2 * k) + .008 * sin(11 * a + k)) * deep, off - .026 * (1 - exp(-(near(a, pi) / 1.9) ** 4)) + .016 * exp(-(near(a, pi) / 1.1) ** 2) + .004 * sin(3 * a + k))

        def out(u):
            a = first + (last - first) * u
            return np.array([sin(a), 0., -cos(a)])

        def girth(u, thick=thick, k=k):
            a = first + (last - first) * u
            deep = (1.0 - float(low(a))) / .37
            ends = blend(u, 0., .05) * blend(1 - u, 0., .05)
            chest = .34 + .66 * exp(-(near(a, pi) / 1.9) ** 4)
            return thick * s * chest * (.40 + .60 * deep ** .6) * (.25 + .75 * ends) * (1 + .20 * sin(4 * a + 2.3 * k) + .10 * sin(13 * a + k))
        roll(g, line, out, girth, SHAWL, 64, 7, closed=False, tall=1.45, seed=2. * k)


def wing(g):
    """The shawl where it lies over the right arm, down to the elbow, with the figured layer showing below the wine."""
    s, side = g.s, -1
    cut = Drape.arm(g, side)
    along = unit(cut.center(.9) - cut.center(.1))
    core = lambda q: cut.center(.3) + along * ((q - cut.center(.3)) @ along)
    faces = []
    for cloth, long, out, seed in ((FIGURED, .640, .034, 3.), (SHAWL, .540, .042, 1.)):
        def at(u, v, long=long, out=out, seed=seed):
            front = 1.95 - .30 * sin(pi * v) - .10 * sin(7 * v + seed)
            angle = front - (front + 2.40) * u
            hem = long + .028 * torn(9 * u, seed) - .030 * sin(pi * u)
            t = hem + (-.035 - hem) * v
            flute = .0105 * sin(15 * u + seed) * (1 - v) ** .8 + .0085 * sin(10 * u - 8 * v + seed) * sin(pi * v)
            return on_arm(g, side, t, angle, out + .014 * (1 - v) + flute + .0028 * sin(23 * u + 3 * v))
        faces.append(piece(g, 28, 14, at, cloth, .0026, core, edges=(0, 1, 2)))
    if g.level < 3:
        for face in faces:
            couch(g, face, [(u, .040 + .012 * sin(36 * u)) for u in np.linspace(.03, .97, 31)], .0016, THREAD, core=core, sides=3)
    fringe(g, faces[0], 30, .040)
    return faces


def strip(g):
    """The other end of the shawl, thrown over the left shoulder: a narrow length hanging straight to the hip."""
    b, pt, s = g.b, g.b.point, g.s
    core = axis(g)

    def at(u, v):
        wide = .36 + .30 * v ** 2
        a = .50 + .10 * v + wide * u + .05 * sin(3 * v + 1)
        low = .050 + .030 * torn(7 * u, 5.) - .040 * sin(pi * u)
        t = low + (.935 - low) * v
        off = .034 + .024 * sin(pi * u) ** .6 * (.6 + .4 * v) + .0080 * sin(7 * v + 5 * u) + .0050 * sin(13 * u + 2 * v) + .0060 * sin(3 * u + 11 * v)
        q = pt(a, t, off)
        if t < .70:
            # It hangs from the breast and does not follow the waist in.
            high, foot = pt(a, .70, off), pt(a, .05, off)
            chord = foot + (high - foot) * (t - .05) / .65
            if np.hypot(chord[0], chord[2] - core(chord)[2]) > np.hypot(q[0], q[2] - core(q)[2]):
                q = np.array([chord[0], q[1], chord[2]])
        return q
    face = piece(g, 9, 30, at, SHAWL, .0036, core, edges=(0, 1, 2))
    fringe(g, face, 18, .055, mat=SHAWL, thick=.0016)
    if g.level < 3:
        couch(g, face, [(.10 + .03 * sin(9 * v), v) for v in np.linspace(.04, .90, 21)], .0015, THREAD, core=core, sides=3)
    return face


def backfall(g):
    """The shawl down the back, in four lengths that lap like tiles: wine to
    the waist, a figured one to the hip, a figured one with the eye over the
    right hip, and wine again to the right calf. It hangs from both shoulders
    and every hem runs down from the left to the right, in points. They follow
    the simulated mantle."""
    b, s = g.b, g.s
    right, left = -1.06 * b.width, .96 * b.width
    behind = lambda q: q - np.array([0., 0., 1.])

    def crest(x):
        return b.y + b.h * (.800 - .05 * (x / b.width) ** 2)

    def rest(x, y, v, lift, seed):
        wide = x / b.width
        z = b.point(pi, max(-.24, min((y - b.y) / b.h, .87)), .030)[2] - .022 * s * wide ** 2
        # Every length hangs in the same folds, deeper the further it falls, so none comes through another.
        deep = min(1., max(0., (crest(x) - y) / (.75 * b.h))) ** .6
        z += s * (.024 * sin(11 * wide + 1.2 * deep + 2.) + .009 * cos(24 * wide - 2 * deep)) * deep + s * .0020 * sin(31 * wide + seed + 5 * v)
        q = np.array([x, y, z])
        ix, iy = 105 + q[0] / (.004 * s), q[1] / (.009 * s)
        k, l = int(ix), int(iy)
        if 0 <= k < 209 and 0 <= l < 209:
            a, c = g.drape[k, l:l + 2]
            e, d = g.drape[k + 1, l:l + 2]
            depth = (a + (ix - k) * (e - a)) * (1 - iy + l) + (c + (ix - k) * (d - c)) * (iy - l)
            gap = depth - q[2]
            q[2] += .5 * (gap + sqrt(gap * gap + (.012 * s) ** 2))
        q[2] += lift * s
        return q

    def high(q, x):
        return (crest(x) - b.y) / b.h

    def top(q):
        t = .790 - .390 * (1 - q) ** .80 - .075 * abs(sin(2.3 * pi * q + .5)) ** .8 * min(1., 3 * (1 - q)) + .010 * torn(40 * q, 1.)
        return b.y + b.h * t

    def mid(q):
        t = .770 - .480 * (1 - q) ** .80 - .075 * abs(sin(2.0 * pi * q + 1.2)) ** .8 * min(1., 3 * (1 - q)) + .012 * torn(40 * q, 2.)
        return b.y + b.h * t

    def eyed(q):
        return b.y * (.715 + .27 * (q / .70) ** 1.5 + .016 * torn(40 * q, 3.))

    def long(q):
        return b.y * (.330 + .60 * abs(q - .22) ** 1.2 + .024 * torn(46 * q, 4.))
    #        cloth, from, to, hem, the hem of the one over it, lift, columns, rows, seed
    tiers = {'long': (SHAWL, 0., .56, long, eyed, .006, 24, 20, 4.),
             'eyed': (FIGURED, 0., .70, eyed, mid, .013, 28, 16, 3.),
             'mid': (FIGURED, 0., 1., mid, top, .020, 40, 12, 2.),
             'top': (SHAWL, 0., 1., top, None, .027, 40, 14, 1.)}
    faces = {}
    for name, (cloth, q0, q1, hem, above, lift, n, m, seed) in tiers.items():
        def at(u, v, q0=q0, q1=q1, hem=hem, above=above, lift=lift, seed=seed):
            q = q0 + (q1 - q0) * u
            x = right + (left - right) * q
            bottom = min(hem(q), crest(x) - .01 * b.h)
            head = crest(x) if above is None else max(bottom + .01 * b.h, min(crest(x), above(q) + .16 * b.h))
            y = bottom + (head - bottom) * v
            # Over the back of the right arm it reaches further round, down to the elbow.
            x -= .24 * b.width * blend((y - b.y) / b.h, .38, .62) * (1 - q) ** 2
            return rest(x, y, (y - bottom) / max(crest(x) - bottom, 1e-6), lift, seed)
        faces[name] = piece(g, n, m, at, cloth, .0016, behind, edges=(0, 1))
    eye(g, faces['eyed'], (.50, .36), .100, behind)
    if g.level < 3:
        for name, face in faces.items():
            couch(g, face, [(u, .030 + .010 * sin(44 * u)) for u in np.linspace(.02, .98, 41)], .0016, THREAD, core=behind, sides=3)
        # Scrolls in gilt thread beside the eye and up the long length.
        face = faces['eyed']
        for k, (u, lean) in enumerate(((.10, 1), (.70, -1), (.88, 1))):
            couch(g, face, [(u + lean * (.05 * sin(5 * v) + .05 * v), v) for v in np.linspace(.10, .82, 15)], .0016, THREAD, core=behind, sides=3)
        couch(g, faces['long'], [(.42 + .06 * sin(6 * v), v) for v in np.linspace(.08, .70, 17)], .0016, THREAD, core=behind, sides=3)
    for name, count, long_ in (('eyed', 30, .045), ('long', 24, .050), ('mid', 34, .030), ('top', 30, .026)):
        fringe(g, faces[name], count, long_, thick=.0010)

    def lowest(x):
        q = min(1., max(0., (x - right) / (left - right)))
        return min(min(hem(q), crest(x) - .01 * b.h) for cloth, q0, q1, hem, *rest_ in tiers.values() if q0 - 1e-9 <= q <= q1 + 1e-9)

    def mantle(u, v):
        x = right + (left - right) * u
        bottom = min(lowest(right + (left - right) * min(1., max(0., u + d))) for d in (-.04, 0., .04))
        return rest(x, bottom + (crest(x) - bottom) * v, v, .012, 2.)
    return mantle


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        shirt(g, neck)
        bodice(g)
        chains(g)
        sash(g)
        scarf(g)
        strip(g)
    with group(g, 1):
        low = hangings(g)
    b = g.b

    # The simulated skirt reaches as low as the longest piece at each angle.
    def lowest(a):
        a = near(a, 0)
        return min([hem(a + turn) for cloth, a0, a1, hem, *rest in low.values() for turn in (-2 * pi, 0, 2 * pi) if a0 <= a + turn <= a1] + [.90])

    def skirt(u, v):
        a = (u - .5) * 2 * pi
        bottom = b.y * min(lowest(a + d) for d in (-.12, 0, .12))
        return fall(g, a, bottom + (b.y + .205 * b.h - bottom) * v, .016)
    g.skirt = skirt
    g.support()
    # The whole shawl is one cloth: the end round the right arm and the fall down the back move together.
    with group(g, 2):
        back = backfall(g)
        side = curtain(g)
    g.mantle = lambda u, v: side(u / .26, v) if u < .26 else back((u - .26) / .74, v)
    with group(g, 3):
        hood(g)
        wing(g)
    with group(g, 0):
        # The cup of the Fisher King, pinned to the shawl on the right of the chest.
        if g.level < 3:
            from Insignia import brooch
            pin = len(g.p)
            brooch(g, -.80, .712, .052, gold, 1.6)
            g.pin = (pin, len(g.p))


def trousers(g, leg):
    """Close trousers of dark leather, creased at the knee and behind it. The
    red thorn of the Fisher King runs down the right thigh."""
    k, h = leg.knee, leg.hip
    LEATHER, SEAM = brown, belt

    def ease(angle, y, side):
        t = leg.t(y)
        creases = sin(52 * t + 1.7 * cos(2 * angle + side) + 2 * side) + .5 * sin(83 * t + 3 * angle)
        loose = .0058 + .0020 * creases * (.25 + 1.1 * exp(-((t - 1.03) / .13) ** 2) + .45 * exp(-((t - 1.66) / .14) ** 2))
        return max(.0036, loose + .0012 * sin(3 * angle + 5 * t + side))
    leg.cloth(LEATHER, ease, 36, 54, 12)
    if g.level < 3:
        for side in (-1, 1):
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0006) for y in np.linspace(leg.cut, leg.waist, 40)], .0018, SEAM, 4)

        def thorn(t, across=0., along=0.):
            y = k + (h - k) * (.10 + .68 * t + along)
            angle = .30 + .16 * t + .12 * sin(t * 8) + .05 * cos(t * 19) + across
            return leg.at(-1, angle, y, ease(angle, y, -1), .0030)
        g.tube([thorn(t) for t in np.linspace(0, 1, 37)], .0030, red, 6)
        for j in range(9):
            t = .06 + .105 * j
            sign = (-1) ** j
            g.tube([thorn(t, sign * w * .30, .055 * w * w) for w in np.linspace(0, 1, 8)], .0020, red, 4)


def shoes(g, foot):
    """Tall boots of dark leather, plain and much creased, the top turned down
    in a broad cuff below the knee. A low heel, a round toe, nothing else."""
    s, leg = g.s, foot.leg
    k = leg.knee
    HIDE_, CUFF, SOLE, SEAM = brown, suede, belt, cord
    top = k * .915
    ankle = foot.ankle + .046 * s
    long = foot.long + .020 * s
    back = foot.back + .010 * s
    thick = .012 * s
    heel = .012 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        def loose(angle, v, side=side):
            folds = sin(27 * v + 2 * cos(3 * angle - 4 * v) + side) + .45 * sin(47 * v + 2 * angle)
            return max(.0062, .0112 + .0052 * folds * (.35 + .9 * exp(-(v / .26) ** 2) + .35 * exp(-((v - .55) / .2) ** 2)) * min(1, v * 7) + .0018 * cos(9 * angle + 3 * v))

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            y = ankle + (top - ankle) * v
            return leg.at(side, angle, y, loose(angle, v), lift)
        g.patch(40, 26, shaft, HIDE_, side < 0)

        # The cuff: the top of the boot turned down, deep and standing well away.
        def cuff(u, v, side=side):
            angle = 2 * pi * u
            y = top - k * .250 * (1 - v) * (1 + .06 * sin(angle + 2 * side))
            return leg.at(side, angle, y, loose(angle, 1.) + .004, .005 + .026 * (1 - v) ** .7 + .0025 * sin(4 * angle + 3 * v + side))
        slab(g, 40, 7, cuff, CUFF, .0036, flip=side < 0, edges=(2,))
        g.patch(40, 2, lambda u, v: cuff(u, 1.) + (shaft(u, .97, -.004) - cuff(u, 1.)) * v, CUFF, side < 0)
        if g.level < 3:
            g.tube([shaft(.5, v, .0014) for v in np.linspace(.04, .74, 24)], .0016, SEAM, 4)

        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.72 + .26 * blend(f, .10, .60) - .16 * blend(f, .76, 1.)) + .006 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .70
            return np.array([side * (.5 * (inner + outer) + half * spread), 0., back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0030 * s)
            q[1] += thick + heel * (1 - blend(f, .26, .34))
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + heel * (1 - blend(f, .26, .34)) + (.024 + .008 * blend(f, .6, .2)) * s
            return q

        def girth(u):
            q, f = plan(u)
            pull = .30 + .22 * blend(f, .40, .95)
            q[0] += (side * ax - q[0]) * pull
            q[2] += (az - .024 * s - q[2]) * pull * .80
            reach = max(0., min(1., (back - q[2]) / foot.long))
            q[1] = max(thick + heel + .040 * s, foot.section(reach)[2] * (.70 + .30 * blend(f, .25, .85)) + .013 * s)
            return q

        def collar(u, side=side):
            # Round the ankle the same way as round the sole: heel behind, outside out.
            return shaft(.5 - u, 0.)
        upper = Drape.through([welt, wall, girth, collar])
        g.patch(40, 16, upper, HIDE_, side > 0)

        def sole(u, v):
            q, f = plan(u, .0030 * s)
            q[1] = (thick + heel * (1 - blend(f, .26, .34))) * v - .001 * (1 - v)
            return q
        g.patch(40, 3, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            middle = np.array([side * ax, q[1], back - .5 * long])
            return q + (middle - q) * v * .96
        g.patch(40, 4, tread, SOLE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0026, SOLE)
            # A strap lies round the ankle.
            def band(u, v, side=side):
                angle = 2 * pi * u
                y = ankle + (.010 + .024 * v + .008 * (1 - cos(angle))) * s
                return leg.at(side, angle, y, .0112 + .0052 * 1.5, .0026 + .0010 * sin(pi * v))
            g.patch(36, 2, band, CUFF, side < 0)


# How each head carries a veil: the height of its hem and of its top edge at the
# middle of the face, in millimetres from the head joint, how far it stands off
# the nose and the mouth, and how much it is taken in under the cheekbones.
VEILS = {'HUM_F': (-65, -2, .022, (0, .0024)), 'HUM_M': (-77, -3, .018, (.004, .006)), 'HUM_FS': (-71, -4, .024, (.009, .011)),
         'HUM_MS': (-84, -4, .017, (.009, .012)), 'GTY_F': (-67, -1, .009, (.002, .002)), 'GTY_M': (-79, -3, .004, (.002, .002)),
         'HFL_F': (-76, -2, .024, (.014, .012)), 'HFL_M': (-79, -2, .024, (.014, .003)), 'DWR_F': (-80, -1, .021, (.01, .007)),
         'DWR_M': (-87, -3, .026, (.01, .008)), 'GNO_F': (-70, -2, .024, (.012, .008)), 'GNO_M': (-77, -3, .024, (.011, .013)),
         'DGB_F': (-87, -19, .035, (.002, .002)), 'DGB_M': (-98, -21, .029, (.002, .002))}


def head(g, at):
    """The veil that goes with the scarf: lilac cloth over the nose and mouth,
    falling inside the top turn of the scarf and tied behind the head, and
    fine chains hung with pearls behind the head and by the ears."""
    from Equipment import heads
    s = g.s
    w, f, z, y, nose = np.array(heads[g.code]) * .001
    h = g.b.r.bones['Head_M'][1]
    z0 = (z + f) * .5
    dragon = g.code.startswith('DGB')
    base, tip_, ease, relief = VEILS[g.code]
    rise = 0. if dragon else 15.

    def veil(u, v, add=0.):
        a = (u - .5) * 3.76
        c = cos(a)
        fan = max(0., c) ** .88
        fold = .0019 * sin(v * 13 + 1.9 * sin(a * 2) + a) + .0010 * sin(7 * a - 4 * v)
        lower = (base - 9) * .001 * fan - .026 * s * (1 - fan)
        upper = (tip_ + rise * max(0., c) ** 3) * .001 * fan + .004 * (1 - fan) - .0047 * sin(a * 2) ** 2
        yy = lower + (upper - lower) * v
        clearance = .029 if dragon else .008
        front = nose - clearance + ease * max(0., 1 - v) ** (4 if dragon else 1.48)
        depth = z0 - front
        radius = w * ((1.025 if dragon else .975) - .043 * (1 - v) * fan) + add + fold * s
        if not dragon:
            radius -= s * (.002 + .003 * (1 - v) ** 2) * fan
            radius -= .0058 * s * (1 - v) ** 1.36 * (.38 + .62 * fan)
            depth -= relief[0] * (1 - v) + relief[1] * v
            yy += .0055 * abs(sin(a)) ** 2 - .0047 * (1 - v) ** 2 * fan ** 6
            yy += .0018 * sin(a * 3 + 1.6 * v)
        return np.array([radius * sin(a), h + yy * s + .002 * cos(4 * a), z0 - (depth + add + fold * s) * c * (1 + (.51 if dragon else .202) * sin(a) ** 2)])
    g.patch(44, 23, veil, rose, False, (0, .38, 1, .231))
    g.patch(44, 11, lambda u, v: veil(u, v, -.00165), rose, True, (0, .38, 1, .231))

    # The hem is turned back under the jaw, or a tilted head shows daylight through the veil.
    def tuck(u, v):
        rim = veil(u, 0)
        a = (u - .5) * 3.76
        p = np.array([.36 * w * sin(a), h - s * (.056 + .009 * cos(a)), z0 - .033 * s * cos(a)])
        fold = s * sin(pi * v) * (.004 + .001 * sin(9 * a + 12 * v))
        q = rim + (p - rim) * v
        q[1] -= fold
        return q
    g.patch(44, 8, tuck, rose, True)
    g.patch(44, 5, lambda u, v: tuck(u, v) + np.array([0, .0018 * s, 0]), rose)
    if g.level < 3:
        for v in (0, 1):
            g.ring(veil, v, .00120, quilt)
    for u in (0, 1):
        g.tube([veil(u, v) for v in np.linspace(0, 1, 18)], .00155, rose)
        knot = veil(u, .78)
        if g.level < 3:
            g.bead(knot, .0052, gold)
            for i in range(2):
                end = knot + np.array([(2 * u - 1) * .008, -.036 - i * .016, .005 + i * .006]) * s
                g.tube([knot, end], .00095, quilt)
                g.bead(end, (.0032, .0052, .0032), petal)
    # Two ties pass round the back of the head.
    for j in range(2):
        g.tube([np.array([(w + .001) * sin(a), h + (.004 - j * .020) * s, z0 - (z - z0) * cos(a)]) for a in np.linspace(1.59, 2 * pi - 1.59, 32)], .0024, rose)
    # Chains hung with pearls over the back of the head, as the hair is dressed on the sheet.
    if g.level < 3:
        for k, (span, sag, high) in enumerate(((1.25, .030, .030), (.95, .026, .012), (.60, .020, -.004))):
            def chain(q, span=span, sag=sag, high=high):
                a = pi + span * (2 * q - 1)
                return at(a, high - sag * sin(pi * q) ** .8, .006)
            g.tube([chain(q) for q in np.linspace(0, 1, 21)], .0010, quilt, 3)
            for q in ((.5,), (.28, .72), (.5,))[k]:
                root = chain(q)
                end = root - np.array([0, (.016 + .004 * k) * s, 0])
                g.tube([root, end], .0008, quilt, 3)
                g.bead(end - np.array([0, .004 * s, 0]), (.0036, .0050, .0036), petal)

