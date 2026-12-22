"""The Murmur, cut from its concept sheet in art/Armour/Enthraller.

A sleeveless jerkin of mulberry suede, cut close with shaped seams, laced with
dark red cord down both sides and girt with a narrow belt. Its skirts end in
points: one to each front, and three laid one over another behind. Under it a
khaki homespun shirt with full sleeves gathered into tied wristbands, its
tails hanging out below. A dusty-rose scarf is wound twice round the neck,
one end hanging on the chest with a moth's eye worked near its frayed edge,
and a veil of the same gauze covers the nose and mouth and falls into it.
Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np

from model import unit, blue, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, couch, blanket, turnup

SHIRT, HIDE, SCARF, STRAP = linen, wine, rose, belt
LACE, THREAD, TIE = red, cord, suede
DARK = ink


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


def axis(g):
    """Somewhere inside the wearer at the height of a point, for telling which side of a cloth faces out."""
    middle = .5 * (g.b.point(0, .5, 0)[2] + g.b.point(pi, .5, 0)[2])
    return lambda q: np.array([0., q[1], middle])


def torn(x, seed):
    """A frayed edge: how far it wanders at x, between -1 and 1."""
    return .46 * sin(5 * x + seed) + .30 * sin(11 * x + 2.3 * seed) + .16 * sin(23 * x + 4.1 * seed) + .08 * sin(41 * x + 1.7 * seed)


def piece(g, n, m, fn, mat, thick, core, edges=()):
    """A slab whose outer face looks away from core(point), whichever way its rows run."""
    probe = np.array([[fn(u, v) for u in (.45, .55)] for v in (.45, .55)])
    q = probe.mean((0, 1))
    flip = bool(np.cross(probe[1, 0] - probe[0, 0], probe[0, 1] - probe[0, 0]) @ (q - core(q)) < 0)
    return slab(g, n, m, fn, mat, thick, flip=flip, edges=edges)


def roll(g, line, out, thick, mat, n, m=7, reach=(-2.0, 2.0), tall=1., seed=0.):
    """A soft fold of cloth round the neck. line(u) is its middle, out(u) the way
    it faces and thick(u) how far it stands out; it is `tall` times as high."""
    def at(u, v):
        phi = reach[0] + (reach[1] - reach[0]) * v
        crease = 1 + .07 * sin(3 * phi + 9 * u + seed) * cos(phi)
        return line(u) + thick(u) * crease * (cos(phi) * out(u) + tall * sin(phi) * np.array([0., 1., 0.]))
    face = table(g, n, m, at)
    face[:, -1] = face[:, 0]
    sheet(g, face, mat)
    return face


def eye(g, face, at, size, core, mats):
    """A moth's eye worked on the cloth in rings, measured out in the plane of
    the cloth at its middle so that it is round however the cloth hangs. at is
    its middle on the panel and size its radius in metres on the human pattern."""
    if g.level > 2:
        return
    step = .03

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

    def place(x, y):
        u, v = at
        for _ in range(4):
            q = face(u, v)
            du, dv = frame(u, v)
            miss = centre + x * e1 + y * e2 - q
            miss -= out * (miss @ out)
            move, *_ = np.linalg.lstsq(np.column_stack([du, dv]), miss, rcond=None)
            u, v = min(max(u + move[0], 0.), 1.), min(max(v + move[1], 0.), 1.)
        return face(u, v) + out * .0016 * g.s
    spokes = max(10, round(24 * g.rate))
    radius = size * g.s
    for (inner, outer), mat in zip(((0., .24), (.24, .50), (.50, .74), (.74, 1.)), mats):
        if mat is None:
            continue
        start = len(g.p)
        g.grid(spokes, 1, lambda u, v, inner=inner, outer=outer: place(radius * (inner + (outer - inner) * v) * cos(2 * pi * u), radius * (inner + (outer - inner) * v) * sin(2 * pi * u)), mat)
        outward(g, start, core)
    if g.level < 2:
        # Short stitches stand round it like lashes.
        for k in range(12):
            w = 2 * pi * k / 12
            g.tube([place(radius * 1.10 * cos(w), radius * 1.10 * sin(w)), place(radius * 1.32 * cos(w), radius * 1.32 * sin(w))], .0009, mats[0], 3)


def sleeves(g):
    """Full sleeves, gathered at the shoulder and into a close wristband tied with a cord."""
    s = g.s
    for side in (-1, 1):
        cut = Drape.arm(g, side)
        g.sleeve(side, -.19, .86, SHIRT, .014, None, .060, seam=SHIRT)
        along = unit(cut.center(.9) - cut.center(.1))
        middle = lambda q, cut=cut, along=along: cut.center(.5) + along * ((q - cut.center(.5)) @ along)

        def band(u, v, lift=0., side=side):
            angle = 2 * pi * u
            return on_arm(g, side, .860 + .105 * v, angle, .0068 + .0010 * sin(7 * angle + 2 * v) + lift)
        start = len(g.p)
        g.grid(max(8, round(24 * g.rate)), max(2, round(4 * g.rate)), band, SHIRT)
        outward(g, start, middle)
        # The end of the band is turned in, so the hand does not show a hollow cuff.
        start = len(g.p)
        g.grid(max(8, round(24 * g.rate)), 1, lambda u, v: band(u, 1.) + (cut.center(.965) - band(u, 1.)) * .55 * v, SHIRT)
        outward(g, start, lambda q, cut=cut, along=along: q - along)
        if g.level < 3:
            # The cord goes twice round and is tied in a bow on the outside, its ends hanging.
            for k in range(2):
                g.tube([band(u, .30 + .30 * k + .10 * sin(2 * pi * u + k), .0016) for u in np.linspace(0, 1, 21)], .0015, TIE, 4)
            knot = band(.0, .45, .0030)
            out = unit(knot - middle(knot))
            g.bead(knot, .0034, TIE)
            for way in (-1, 1):
                loop = [knot + s * (along * way * .016 * sin(pi * w) * 1.0 + out * .004 * sin(pi * w) + np.cross(along, out) * .010 * sin(2 * pi * w) * way) for w in np.linspace(0, 1, 9)]
                g.tube(loop, .0012, TIE, 3)
                g.tube([knot, knot + s * (along * .012 * way + out * .003) - np.array([0, .020 * s, 0]), knot + s * along * .016 * way - np.array([0, .042 * s, 0])], .0012, TIE, 3)


def shirt(g, neck):
    """The body of the shirt: coarse homespun, gathered a little under the jerkin."""
    def folds(a, v):
        return (.0040 * sin(13 * a + v * 1.6) + .0024 * sin(27 * a - 2 * v)) * (1 - .6 * v)

    edge = lambda a: max(1.010 + .026 * (.5 - .5 * cos(a)), neck.floor(a) + .004)
    start, first = len(g.p), len(g.f)
    g.wrap(.035, .90, SHIRT, .0062, hi=lambda a: edge(a) - .90, wave=folds, m=20, n=64)
    neck.finish(start, first, SHIRT)


def tails(g):
    """The tails of the shirt, hanging out below the jerkin: one before and one
    behind, each with a rounded hem, parted at the hips."""
    b, s = g.b, g.s
    core = axis(g)

    def fall(a, y, off):
        p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
        spread = .016 * max(0., 1 - y / b.y)
        p += s * np.array([spread * sin(a), 0, -spread * .75 * cos(a)])
        p[1] = y
        return p
    for centre, half, low in ((0., 1.50, .925), (pi, 1.52, .900)):
        def at(u, v, centre=centre, half=half, low=low):
            x = 2 * u - 1
            a = centre + half * x
            # Rounded up to the vent at either hip.
            hem = b.y * (low + .105 * abs(x) ** 2.8 + .004 * sin(9 * a))
            y = hem + (b.y + .16 * b.h - hem) * v
            return fall(a, y, .0040 + .0070 * sin(11 * a + centre) * (1 - v) + .0026 * sin(29 * a) * (1 - v))
        piece(g, 40, 7, at, SHIRT, .0014, core)

    def skirt(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * .900
        return fall(a, low + (b.y + .205 * b.h - low) * v, .008)
    g.skirt = skirt


def jerkin(g):
    """The suede jerkin. Below the arms it goes all round; above them it is two
    fronts, open in a V, and a back, joined over the shoulders."""
    b, pt, s = g.b, g.b.point, g.s
    core = axis(g)

    def hem(a):
        # A point to each front, the left one a little the longer; behind, the
        # outer layer is notched up to the middle and ends in a corner on each hip.
        front = -.100 * max(0., 1 - abs(a) / .80) ** 1.15
        if near(a, 0.) > .03:
            # The left front laps over the right and hangs a finger lower.
            front -= .022 * max(0., 1 - abs(a - .03) / .55)
        d = abs(near(a, pi))
        back = .055 * max(0., 1 - d / .40) - .095 * max(0., 1 - abs(d - .52) / .42)
        return front + (back if d < 1.0 else 0.)

    def flare(a, v):
        # The skirt of it stands away from the hips a little, and the suede creases at the waist.
        return .0090 * max(0., 1 - v) ** 1.6 + .0014 * sin(9 * a + 5 * v) + .0010 * sin(23 * a - 3 * v)
    ring = g.wrap(.170, .362, HIDE, .0140, hem=hem, wave=flare, n=96, m=12)

    # Two more points lie under the notch behind, each lower than the one over it.
    for k, (half, top, low, off) in enumerate(((.86, .200, .000, .0185), (.60, .140, -.085, .0150))):
        def tail(u, v, half=half, top=top, low=low, off=off):
            x = 2 * u - 1
            edge = low + (top - low) * abs(x) ** 1.05
            t = edge + (top + .045 - edge) * v
            return pt(pi + half * x, t, off + .0040 * (1 - v))
        piece(g, 14, 5, tail, HIDE, .0028, core, edges=(2,))

    def opening(t):
        return .030 + .50 * blend(t, .700, .950)

    def armhole(t, deep=.50, wide=.36):
        return 1.50 - deep * blend(t, .58, .76) + wide * blend(t, .80, .92)
    fronts = {}
    for side in (1, -1):
        def front(u, v, side=side):
            t = .350 + (.972 - .058 * u - .350) * v
            a = opening(t) + (armhole(t) - opening(t)) * u
            return pt(side * a, t, .0145 + .0130 * u ** 1.5 * blend(t, .68, .86) + .0012 * sin(7 * a + 5 * v))
        fronts[side] = slab(g, 16, 30, front if side > 0 else (lambda u, v: front(1 - u, v)), HIDE, .0030, edges=(0, 1, 3))

    def back(u, v):
        x = 2 * u - 1
        t = .350 + (.972 - .058 * abs(x) ** 1.6 - .350) * v
        return pt(pi - x * (pi - armhole(t, .36, .24)), t, .0145 + .0130 * abs(x) ** 3 * blend(t, .68, .86) + .0012 * sin(5 * x + 4 * v))
    rear = piece(g, 28, 30, back, HIDE, .0030, core, edges=(0, 1, 3))
    if g.level < 3:
        # The shaped seams: one down each front and each side of the back, and the middle seams.
        for side in (1, -1):
            g.tube([pt(side * (.62 - .26 * blend(t, .30, .62) + .10 * blend(t, .62, .80)), t, .0158 + flare(0, (t - .17) / .43) * (t < .6)) for t in np.linspace(.10, .80, 30)], .0011, THREAD, 3)
            g.tube([pt(pi + side * (.62 - .22 * blend(t, .30, .62) + .08 * blend(t, .62, .80)), t, .0158 + flare(0, (t - .17) / .43) * (t < .6)) for t in np.linspace(.20, .84, 28)], .0011, THREAD, 3)
        g.tube([pt(.030, t, .0160 + flare(0, (t - .17) / .43) * (t < .6)) for t in np.linspace(.085, .70, 28)], .0012, THREAD, 3)
        g.tube([pt(pi, t, .0160 + flare(0, (t - .17) / .43) * (t < .6)) for t in np.linspace(.215, .95, 30)], .0011, THREAD, 3)
        # A red bar tack where the back is notched, and one on the right front.
        for a, t in ((pi, .222), (-.52, .205)):
            for way in (-1, 1):
                g.tube([pt(a - .035, t - .012 * way, .0240), pt(a + .035, t + .012 * way, .0240)], .0014, LACE, 3)
    # Laced down both sides with dark red cord, crossing eight times.
    if g.level < 3:
        for side in (1, -1):
            a = side * 1.50
            rows = np.linspace(.570, .215, 9)
            for k in range(8):
                off = .0162 + (flare(a, (rows[k] - .17) / .43) if rows[k] < .6 else 0.)
                for way in (-1, 1):
                    g.tube([pt(a - .040 * way, rows[k], off), pt(a, (rows[k] + rows[k + 1]) / 2, off + .0016), pt(a + .040 * way, rows[k + 1], off)], .0015, LACE, 4)
            if g.level < 2:
                for k in range(9):
                    for way in (-1, 1):
                        g.bead(pt(a + .040 * way, rows[k], .0160 + (flare(a, (rows[k] - .17) / .43) if rows[k] < .6 else 0.)), .0019, DARK)
            # The ends hang from the last crossing.
            foot = pt(a, rows[-1], .0185)
            for way in (-1, 1):
                g.tube([foot, foot + s * np.array([.004 * way, -.022, 0]), foot + s * np.array([.010 * way, -.046, 0])], .0013, LACE, 3)
    return fronts, rear


def girdle(g):
    """A narrow belt at the waist, buckled a little to the left."""
    pt, s = g.b.point, g.s
    g.wrap(.338, .374, STRAP, .0200, n=64, m=2)
    if g.level < 3:
        for t in (.338, .374):
            g.tube([pt(a, t, .0205) for a in np.linspace(-pi, pi, 49)], .0012, THREAD, 3)
        a = .26
        frame = [pt(a + da, .356 + dt, .0238) for da, dt in ((-.050, -.026), (.050, -.026), (.050, .026), (-.050, .026), (-.050, -.026))]
        g.tube(frame, .0024, gold, 5)
        g.tube([pt(a - .050, .356, .0245), pt(a + .040, .356, .0250)], .0017, gold, 4)
        # The end of the belt lies beyond the buckle, through a keeper.
        g.tube([pt(a + .16, .356 + dt, .0222) for dt in (-.022, .022)], .0020, STRAP, 4)


def scarf(g):
    """The scarf: twice round the neck, and one end hanging on the chest, frayed, with a moth's eye near the edge."""
    b, pt, s = g.b, g.b.point, g.s
    middle = .5 * (pt(0, 1., 0)[2] + pt(pi, 1., 0)[2])
    core = lambda q: np.array([0., q[1], middle])
    faces = []
    for k, (high, sag, where, thick, off) in enumerate(((.968, .046, -.10, .0150, .0215), (1.004, .030, .12, .0145, .0205), (1.040, .020, .0, .0125, .0185))):
        def line(u, high=high, sag=sag, where=where, off=off, k=k):
            a = 2 * pi * u - pi
            front = max(0., cos(a - where)) ** 1.25
            return pt(a, high - sag * front + .006 * sin(3 * a + 1.9 * k), off + .004 * sin(2 * a + k))

        def out(u):
            a = 2 * pi * u - pi
            return np.array([sin(a), 0., -cos(a)])

        def girth(u, thick=thick, k=k):
            a = 2 * pi * u - pi
            return thick * s * (1 + .18 * sin(3 * a + 2.1 * k) + .10 * sin(8 * a + k) + .06 * sin(19 * a + 3 * k))
        faces.append(roll(g, line, out, girth, SCARF, 52, 6, tall=1.45, seed=k))
    # The top turn is tucked in towards the neck, so nobody looks down inside it.
    rim = faces[-1][-1]
    n = len(rim) - 1

    def lip(u, w):
        q = rim[round(u * n)]
        return q + unit(core(q) - q) * .022 * s * w - np.array([0, .012 * s * w * w, 0])
    start = len(g.p)
    g.grid(n, 2, lip, SCARF)
    outward(g, start, lambda q: q - np.array([0., 1., 0.]))

    # The end: out from under the lowest turn, over the breast, and straight down.
    axis_ = axis(g)

    def end(u, v):
        a = -.44 + .46 * u + .03 * sin(4 * v)
        low = .560 + .012 * torn(9 * u, 3.)
        t = low + (.955 - low) * v
        off = .0215 + .0050 * sin(pi * u) + .0030 * sin(9 * u + 5 * v) + .0020 * sin(4 * u + 13 * v)
        q = pt(a, t, off)
        if t < .76:
            high, foot = pt(a, .76, off), pt(a, .50, off)
            chord = foot + (high - foot) * (t - .50) / .26
            if np.hypot(chord[0], chord[2] - axis_(chord)[2]) > np.hypot(q[0], q[2] - axis_(q)[2]):
                q = np.array([chord[0], q[1], chord[2]])
        return q
    face = piece(g, 10, 26, end, SCARF, .0016, axis_)
    eye(g, face, (.52, .135), .0185, axis_, (DARK, None, DARK, None))
    if g.level < 3:
        for k in range(16 if g.level < 2 else 8):
            u = (k + .5 + .25 * sin(k * 3.1)) / (16 if g.level < 2 else 8)
            root = face(u, 0.)
            g.tube([root + np.array([0, .003 * s, 0]), root - np.array([0, (.014 + .010 * sin(k * 2.3) ** 2) * s, 0])], .0009, SCARF, 3)
    return face


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        sleeves(g)
        g.after_sleeves = len(g.p)
        shirt(g, neck)
    with group(g, 1):
        tails(g)
    with group(g, 0):
        jerkin(g)
        girdle(g)
        scarf(g)
        # The cup of the Fisher King, worked in ochre thread on the left breast.
        g.badge(.50, .790, .0185)
    g.drivers = [(g.skirt, 1, True)]


def trousers(g, leg):
    """Close trousers of plum wool, creased at the knee. A short red thorn is
    worked high on the right thigh."""
    k, h = leg.knee, leg.hip
    WOOL, SEAM = brown, belt

    def ease(angle, y, side):
        t = leg.t(y)
        creases = sin(43 * t + 1.7 * cos(2 * angle + side) + 2 * side) + .5 * sin(71 * t + 3 * angle)
        loose = .0068 + .0024 * creases * (.25 + 1.0 * exp(-((t - 1.02) / .14) ** 2) + .4 * exp(-((t - 1.66) / .14) ** 2))
        if y < leg.cut:
            # Inside the boot they lie close.
            return .0034
        return max(.0040, loose + .0014 * sin(3 * angle + 5 * t + side)) * blend(y, leg.cut, leg.cut + k * .06) + .0034 * (1 - blend(y, leg.cut, leg.cut + k * .06))
    leg.cloth(WOOL, ease, 36, 54, 12)
    if g.level < 3:
        for side in (-1, 1):
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0006) for y in np.linspace(leg.cut, leg.waist, 40)], .0016, SEAM, 4)

        def thorn(t, across=0., along=0.):
            y = k + (h - k) * (.60 + .20 * t + along)
            angle = .22 + .34 * t + .04 * sin(t * 9) + across
            return leg.at(-1, angle, y, ease(angle, y, -1), .0028)
        g.tube([thorn(t) for t in np.linspace(0, 1, 13)], .0024, red, 5)
        for t, sign in ((.30, 1), (.55, -1), (.78, 1)):
            g.tube([thorn(t, sign * w * .16, .030 * w * w) for w in np.linspace(0, 1, 6)], .0017, red, 4)


def shoes(g, foot):
    """Slender boots of soft brown leather to below the knee, wrinkled at the
    ankle, bound with a thong that crosses twice and is tied at the top."""
    s, leg = g.s, foot.leg
    k = leg.knee
    HIDE_, SOLE, THONG = brown, belt, cord
    top = k * .800
    ankle = foot.ankle + .040 * s
    long = foot.long + .014 * s
    back = foot.back + .007 * s
    thick = .0085 * s
    heel = .008 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        def loose(angle, v, side=side):
            folds = sin(29 * v + 2 * cos(3 * angle - 4 * v) + side) + .45 * sin(51 * v + 2 * angle)
            return max(.0056, .0086 + .0034 * folds * (.30 + 1.0 * exp(-(v / .22) ** 2)) * min(1, v * 7) + .0012 * cos(9 * angle + 3 * v))

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            y = ankle + (top - ankle) * v
            return leg.at(side, angle, y, loose(angle, v), lift)
        g.patch(40, 26, shaft, HIDE_, side < 0)
        # The top edge is turned in to the leg.
        g.patch(40, 1, lambda u, v: shaft(u, 1.) + (shaft(u, .985, -.0042) - shaft(u, 1.)) * v, HIDE_, side < 0)
        if g.level < 3:
            g.tube([shaft(u, 1., .0008) for u in np.linspace(0, 1, 33)], .0019, HIDE_, 4)
            # The thong: twice round on the cross, tied on the outside below the top.
            for way in (-1, 1):
                g.tube([shaft((.25 + way * 1.5 * w) % 1., .30 + .56 * w, .0016) for w in np.linspace(0, 1, 33)], .0016, THONG, 4)
            g.tube([shaft(u, .885 + .012 * sin(2 * pi * u), .0018) for u in np.linspace(0, 1, 33)], .0016, THONG, 4)
            knot = shaft(.25, .885, .0034)
            out = unit(knot - leg.middle(side, knot[1]))
            g.bead(knot, .0036, THONG)
            for way in (-1, 1):
                fore = np.array([0., 0., -1.]) * way
                g.tube([knot + s * (fore * .020 * sin(pi * w) + out * .005 * sin(pi * w) + np.array([0, .012 * sin(2 * pi * w), 0])) for w in np.linspace(0, 1, 9)], .0013, THONG, 3)
                g.tube([knot, knot + s * (fore * .010 + out * .004) - np.array([0, .030 * s, 0]), knot + s * fore * .014 - np.array([0, .062 * s, 0])], .0013, THONG, 3)

        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.70 + .26 * blend(f, .10, .60) - .18 * blend(f, .74, 1.)) + .0045 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .72
            return np.array([side * (.5 * (inner + outer) + half * spread), 0., back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0022 * s)
            q[1] += thick + heel * (1 - blend(f, .26, .34))
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + heel * (1 - blend(f, .26, .34)) + (.020 + .006 * blend(f, .6, .2)) * s
            return q

        def girth(u):
            q, f = plan(u)
            pull = .30 + .22 * blend(f, .40, .95)
            q[0] += (side * ax - q[0]) * pull
            q[2] += (az - .022 * s - q[2]) * pull * .80
            reach = max(0., min(1., (back - q[2]) / foot.long))
            q[1] = max(thick + heel + .036 * s, foot.section(reach)[2] * (.70 + .30 * blend(f, .25, .85)) + .0105 * s)
            return q

        def collar(u, side=side):
            # Round the ankle the same way as round the sole: heel behind, outside out.
            return shaft(.5 - u, 0.)
        upper = Drape.through([welt, wall, girth, collar])
        g.patch(40, 16, upper, HIDE_, side > 0)

        def sole(u, v):
            q, f = plan(u, .0022 * s)
            q[1] = (thick + heel * (1 - blend(f, .26, .34))) * v - .001 * (1 - v)
            return q
        g.patch(40, 3, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            middle = np.array([side * ax, q[1], back - .5 * long])
            return q + (middle - q) * v * .96
        g.patch(40, 4, tread, SOLE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0020, SOLE)


# How each head carries a veil: the height of its hem and of its top edge at the
# middle of the face, in millimetres from the head joint, how far it stands off
# the nose and the mouth, and how much it is taken in under the cheekbones.
VEILS = {'HUM_F': (-65, -2, .022, (0, .0024)), 'HUM_M': (-77, -3, .018, (.004, .006)), 'HUM_FS': (-71, -4, .024, (.009, .011)),
         'HUM_MS': (-84, -4, .017, (.009, .012)), 'GTY_F': (-67, -1, .009, (.002, .002)), 'GTY_M': (-79, -3, .004, (.002, .002)),
         'HFL_F': (-76, -2, .024, (.014, .012)), 'HFL_M': (-79, -2, .024, (.014, .003)), 'DWR_F': (-80, -1, .021, (.01, .007)),
         'DWR_M': (-87, -3, .026, (.01, .008)), 'GNO_F': (-70, -2, .024, (.012, .008)), 'GNO_M': (-77, -3, .024, (.011, .013)),
         'DGB_F': (-87, -19, .035, (.002, .002)), 'DGB_M': (-98, -21, .029, (.002, .002))}


def head(g, at):
    """The veil: gauze from under the eyes over the nose and mouth, long enough
    to fall inside the scarf, held by a cord tied in a bow behind each ear."""
    from Equipment import heads
    s = g.s
    w, f, z, y, nose = np.array(heads[g.code]) * .001
    h = g.b.r.bones['Head_M'][1]
    z0 = (z + f) * .5
    dragon = g.code.startswith('DGB')
    base, tip_, ease, relief = VEILS[g.code]
    rise = 0. if dragon else 44.

    def veil(u, v, add=0.):
        a = (u - .5) * 3.76
        c = cos(a)
        fan = max(0., c) ** .88
        fold = .0020 * sin(v * 13 + 1.9 * sin(a * 2) + a) + .0010 * sin(7 * a - 4 * v)
        lower = (base - 22) * .001 * fan - .030 * s * (1 - fan)
        upper = (tip_ + rise * max(0., c) ** 2.5) * .001 * fan + .004 * (1 - fan) - .0047 * sin(a * 2) ** 2
        yy = lower + (upper - lower) * v
        clearance = .029 if dragon else .008
        front = nose - clearance + ease * max(0., 1 - v) ** (4 if dragon else 1.48)
        depth = z0 - front
        radius = w * ((1.025 if dragon else .975) - .043 * (1 - v) * fan) + add + fold * s
        if not dragon:
            radius -= s * (.002 + .003 * (1 - v) ** 2) * fan
            radius -= .0058 * s * (1 - v) ** 1.36 * (.38 + .62 * fan)
            depth -= relief[0] * (1 - v) + relief[1] * v
            # Above the tip of the nose it lies back towards the bridge.
            depth -= .011 * s * blend(v, .90, 1.) * max(0., c) ** 6 - .004 * s * exp(-((v - .84) / .09) ** 2) * max(0., c) ** 6
            yy += .0055 * abs(sin(a)) ** 2 - .0047 * (1 - v) ** 2 * fan ** 6
            yy += .0018 * sin(a * 3 + 1.6 * v)
        return np.array([radius * sin(a), h + yy * s + .002 * cos(4 * a), z0 - (depth + add + fold * s) * c * (1 + (.51 if dragon else .202) * sin(a) ** 2)])
    g.patch(44, 26, veil, rose, False, (0, .38, 1, .231))
    g.patch(44, 12, lambda u, v: veil(u, v, -.00165), rose, True, (0, .38, 1, .231))

    # The hem is drawn in under the jaw, where the scarf takes it.
    def tuck(u, v):
        rim = veil(u, 0)
        a = (u - .5) * 3.76
        p = np.array([.40 * w * sin(a), h - s * (.074 + .009 * cos(a)), z0 - .036 * s * cos(a)])
        fold = s * sin(pi * v) * (.004 + .001 * sin(9 * a + 12 * v))
        q = rim + (p - rim) * v
        q[1] -= fold
        return q
    g.patch(44, 8, tuck, rose, True)
    g.patch(44, 5, lambda u, v: tuck(u, v) + np.array([0, .0018 * s, 0]), rose)
    if g.level < 3:
        g.ring(veil, 1, .00115, suede)
    for u in (0, 1):
        g.tube([veil(u, v) for v in np.linspace(0, 1, 18)], .00150, rose)
        knot = veil(u, .86)
        if g.level < 3:
            # A bow behind the ear, its ends hanging.
            side = 2 * u - 1
            g.bead(knot, .0034, suede)
            for way in (-1, 1):
                g.tube([knot + s * np.array([side * .004 * sin(pi * q), way * .014 * sin(pi * q), .012 * sin(2 * pi * q) * way + .004 * sin(pi * q)]) for q in np.linspace(0, 1, 9)], .0011, suede, 3)
                g.tube([knot, knot + s * np.array([side * .003, -.020, .004 * way]), knot + s * np.array([side * .005, -.044, .008 * way])], .0011, suede, 3)
    # The cord passes round the back of the head.
    g.tube([np.array([(w + .001) * sin(a), h + (.006 + .004 * cos(a)) * s, z0 - (z - z0) * cos(a)]) for a in np.linspace(1.59, 2 * pi - 1.59, 32)], .0015, suede)
