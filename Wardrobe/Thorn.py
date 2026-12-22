"""The Thorn Guard, cut from its concept sheet in art/Armour/May King.

A cuirass of cherry bark: broad bands wound on the slant across the chest and
level lames below them, each lapping the next, their pale sapwood showing at
the edges, beaded with resin and set with thorns. A collar open at the
throat. Rows of bark plates over a pleated green kilt, and a long tabard
worked with ferns. Oak leaves lie broad over both shoulders, and a cloak of
them hangs to the calves, shingled from top to bottom either side of a fern
worked down the middle. Left and right are the wearer's.
"""
from math import sin, cos, pi, sqrt, exp, radians, atan2

import numpy as np
from scipy.interpolate import CubicSpline

from model import unit, blue, orange, brown, linen, wine, rose, ink, quilt, willow, suede, red, ivory, gold, belt, cord, petal
from Tailor import blend
import Drape
from Drape import Envelope, group, slab, table, sheet, sampler, outward, on_arm, ragged, couch

BARK, SAP, RESIN, UNDER = brown, suede, orange, belt
LEAF, PALE, GROUND, TABARD = willow, rose, ink, quilt
STRAW, REED, VINE, THREAD = cord, ivory, linen, wine


def near(a, centre):
    """Angle from centre, wrapped to half a turn either way."""
    return (a - centre + pi) % (2 * pi) - pi


def axis(g):
    """Somewhere inside the wearer at the height of a point, for telling which side of a cloth faces out."""
    middle = .5 * (g.b.point(0, .5, 0)[2] + g.b.point(pi, .5, 0)[2])
    return lambda q: np.array([0., q[1], middle])


def oak(g, root, along, across, out, long, wide, cloth, lobes=4, both=True, rows=10):
    """One oak leaf: round lobes with sharp notches between them, the tip curled up a little.

    root is where the stalk meets the cloth, along the way the leaf points,
    out the side it shows. It is cut to its outline: a rib down the middle
    and the edge either side of it."""
    spans = (2 * lobes, 2 * lobes, lobes, 2, 2)[g.level]

    def half(v):
        """Half the width at v along the leaf, as a share of the whole width."""
        swell = (.12 + sin(pi * v) ** .55) * (1 - .30 * v)
        return .5 * swell * (.40 + .60 * abs(sin(pi * lobes * v + .25)) ** .62) if g.level < 3 else .5 * sin(pi * v) ** .6

    def place(v, x):
        curl = .10 * sin(pi * v) * (1 - x * x) + .07 * v * v - .018 * abs(x) * sin(2 * pi * lobes * v)
        return root + along * long * v + across * wide * half(v) * x + out * long * curl
    tile = ((cloth % 4 + .035) / 4, (cloth // 4 + .965) / 4)

    def coordinate(v, x):
        return (tile[0] + .93 / 4 * (.12 + .30 * (.5 + .5 * x * 2 * half(v))), tile[1] - .93 / 4 * (.06 + .74 * v))
    for under in ((0, 1) if both else (0,)):
        first = len(g.f)
        rib = len(g.p)
        for i in range(spans + 1):
            v = i / spans
            g.p.append(place(v, 0.) - out * .0009 * g.s * under)
            g.uv.append(coordinate(v, 0.))
        for x in (-1., 1.):
            edge = len(g.p)
            for j in range(2 * spans + 1):
                v = j / (2 * spans)
                g.p.append(place(v, x) - out * .0009 * g.s * under)
                g.uv.append(coordinate(v, x))
            for i in range(spans):
                a, b = rib + i, rib + i + 1
                e0, e1, e2 = edge + 2 * i, edge + 2 * i + 1, edge + 2 * i + 2
                g.f.extend([(a, e0, e1), (a, e1, b), (b, e1, e2)])
        way = -out if under else out
        for index in range(first, len(g.f)):
            i, j, k = g.f[index]
            if np.cross(g.p[j] - g.p[i], g.p[k] - g.p[i]) @ way < 0:
                g.f[index] = (i, k, j)


def crozier(end, way, size, turn, coils=1.4, steps=18):
    """A coil that begins at `end` heading `way` and winds in on itself."""
    way = np.asarray(way, float) / np.linalg.norm(way)
    side = np.array([-way[1], way[0]]) * turn
    centre = np.asarray(end, float) + side * size
    start = atan2(-side[1], -side[0])
    return [centre + size * (1 - .80 * (k / steps) ** .8) * np.array([cos(start + turn * 2 * pi * coils * k / steps), sin(start + turn * 2 * pi * coils * k / steps)]) for k in range(steps + 1)]


def arms(g):
    """Short caps under the leaves. The arms are bare below them."""
    for side in (-1, 1):
        g.sleeve(side, -.18, .15, UNDER, .010, None, .004, seam=UNDER)


def cuirass(g, neck):
    """Bark over a close jerkin: wound on the slant across the chest, in level lames round the belly."""
    pt, s = g.b.point, g.s
    core = axis(g)
    edge = neck.vee(lambda a: max(1.012 + .030 * (.5 - .5 * cos(a)), neck.floor(a) + .004), .80, .42, .9)
    start, first = len(g.p), len(g.f)
    g.wrap(.035, .90, UNDER, .008, hi=lambda a: edge(a) - .90, m=20, n=80)
    neck.finish(start, first, UNDER)
    # The collar stands open either side of the throat.
    for side in (-1, 1):
        def stand(u, v, side=side):
            a = side * (.10 + 2.2 * u)
            lift = .016 * min(1., u / .15) ** .6 * (1 - .4 * blend(u, .5, 1.))
            return pt(a, edge(a) - .004 + lift * v / (g.b.h / s), .0090 + .012 * v ** 1.5)
        slab(g, 20, 3, stand, UNDER, .0024, flip=side < 0, edges=(0, 3))
    # Seven turns of bark from the hips to the collar bone. The upper ones climb
    # steeply to the left shoulder; the lower ones lie nearly level.
    for j in range(7):
        low = .060 + .118 * j
        steep = .035 + .028 * j

        def seam(a, j=j, steep=steep):
            return steep * sin(a - .25) + .016 * cos(4 * a + .47 * j) + .007 * sin(9 * a + j)

        def grain(a, v):
            return .0026 * sin(12 * a + 4 * v) + .0055 * (1 - v) ** 2
        plate = g.wrap(low, low + .205, BARK, .018 + .0044 * j, hem=seam, hi=seam, n=84, m=7, wave=grain, top=False)
        # The cut edge shows the pale wood under the bark.
        g.points(90, lambda u: plate(u, .012) + unit(plate(u, .012) - core(plate(u, .012))) * .0016 * s, .0034, SAP)
        if g.level < 2:
            rng = np.random.default_rng(31 + j)
            for k in range(26):
                # Thorns stand along every edge.
                u = (k + rng.uniform(.2, .8)) / 26
                root = plate(u, .03)
                away = unit(root - core(root))
                g.tube([root, root + (away * .008 + np.array([0, -.005, 0])) * s], .0013, SAP, 3)
        if g.level < 3 and j > 2:
            # Where the bark has split, resin fills the wound: a long amber eye in a lip of sapwood.
            for u in (.44 + .035 * (j - 3), .575 + .02 * (j % 2)):
                def eye(t, w, u=u):
                    return plate(u + .050 * (t - .5), .45 + .16 * w * sin(pi * t) ** .8) + unit(plate(u, .5) - core(plate(u, .5))) * .0022 * s
                g.grid(8, 2, lambda t, w: eye(t, 2 * w - 1), RESIN, False, (.3, .3, .3, .3))
                for w in (-1.15, 1.15):
                    g.points(11, lambda t: eye(t, w) + [0, 0, 0], .0024, SAP)
    # Strips of sapwood cover the right shoulder like a short sleeve.
    cut = Drape.arm(g, -1)
    for layer in range(3):
        for k in range(7):
            def strip(u, v, k=k, layer=layer):
                angle = -.85 + .30 * k + .26 * (u - .5)
                t = .02 + .075 * layer + (.105 - .012 * abs(k - 3)) * (1 - v)
                q = on_arm(g, -1, t, angle, .020 - .004 * layer + .004 * (1 - v))
                return q
            slab(g, 2, 4, strip, STRAW if (k + layer) % 2 else REED, .0022, flip=True, edges=(0, 1, 2))


def skirt(g):
    """Rows of bark plates over a pleated kilt, and the long tabard in front."""
    b, s = g.b, g.s
    core = axis(g)

    def fall(a, y, off=0., pleats=0, flute=0.):
        p = b.point(a, max((y - b.y) / b.h, -.25), .006 + off)
        drop = max(0., 1 - y / b.y)
        spread = .034 * drop + (.0075 * cos(pleats * a) * min(1., drop * 4) if pleats else 0.) + flute * sin(17 * a + .5 * sin(3 * a)) * min(1., drop * 2.2) ** 1.5
        p += s * np.array([spread * sin(a), 0, -spread * .78 * cos(a)])
        p[1] = y
        return p

    def top(a):
        return b.y + b.h * (.105 + .012 * sin(a + 1.))

    # The kilt: dark green, pleated, cut in leaf points at the hem, open in front.
    def kilt(u, v):
        a = .95 + (2 * pi - 1.90) * u
        low = b.y * (.400 + .030 * abs(sin(11 * a)) ** .6 + .012 * sin(3 * a))
        return fall(a, low + (top(a) - low) * v, -.002, 40, .018)
    slab(g, 108, 9, kilt, GROUND, .0016, edges=(0, 1))
    # Three rows of plates, each lapping the one below, hanging lower on the left.
    tiers = ((24, .900, .120, .030), (23, .835, .130, .023), (22, .765, .140, .016), (21, .690, .150, .009))
    for row, (count, level, long, off) in list(enumerate(tiers))[::-1]:
        for j in range(count):
            middle = 2 * pi * (j + .5 * (row % 2)) / count - pi
            reach = level - .075 * sin(middle - .30) * (1 + .25 * row)
            cloth = (STRAW, REED)[(j + row) % 2] if row else BARK

            def plate(u, v, middle=middle, reach=reach, long=long, off=off, count=count):
                x = 2 * u - 1
                wide = 2 * pi / count * .54
                a = middle + x * wide * (.80 + .20 * v ** .7)
                tip = b.y * reach
                headline = tip + long * b.y
                # A plate is nearly square below, its corners cut away to a blunt point.
                y = tip + (headline - tip) * (v + (1 - v) * .24 * abs(x) ** 1.15)
                return fall(a, min(y, top(a)), off + .007 * sin(pi * u) * (1 - v) + .005 * (1 - v))
            slab(g, 4, 6, plate, cloth, .0026, edges=(0, 1, 2))
    # The tabard hangs a little left of the middle, in two leaves, worked with ferns and blossom.
    panels = []
    for k, (low, off, wide) in enumerate(((.36, .030, .30), (.30, .038, .24))):
        def panel(u, v, low=low, off=off, wide=wide, k=k):
            x = 2 * u - 1
            a = .20 + x * wide * (.55 + .45 * v) + .02 * k
            tip = b.y * (low + .09 * abs(x - .3 * (1 - k)) ** 1.3 + .010 * ragged(3 * x, 4. + k))
            # The top is caught under the lowest turn of bark.
            return fall(a, tip + (top(a) - tip) * v, (off + .004 * sin(7 * v + k)) * (1 - .62 * v ** 4))
        panels.append(slab(g, 12, 26, panel, TABARD, .0022, edges=(0, 1, 2)))
    if g.level < 3:
        from Insignia import blossom
        face = panels[1]
        wide, tall = Drape.span(face)
        wide, tall = wide / s, tall / s

        def lay(points, radius, at):
            couch(g, face, [(at[0] + x / wide, at[1] + y / tall) for x, y in points], radius, THREAD, core=core)
        # A stem climbs the panel and uncurls twice.
        stem = [np.array([.012 * sin(9 * t), .30 * t]) for t in np.linspace(0, 1, 15)]
        lay(stem + crozier(stem[-1], stem[-1] - stem[-2], .034, 1)[1:], .0034, (.50, .12))
        twig = [stem[7] + np.array([-.050, .030]) * k / 4 for k in range(5)]
        lay(twig + crozier(twig[-1], twig[-1] - twig[-2], .024, -1, 1.3, 14)[1:], .0030, (.50, .12))
        for u in (.06, .94):
            couch(g, face, [(u, v) for v in np.linspace(.03, .9, 23)], .0022, THREAD, core=core)
        if g.level < 2:
            detailed, g.full = g.full, False
            for u, v, size in ((.34, .44), (.62, .30), (.40, .20)) if False else ((.34, .44, 1.0), (.64, .30, .9), (.40, .19, 1.0), (.60, .12, .85)):
                q = face(u, v)
                away = unit(q - core(q))
                blossom(g, q + away * .008 * s, away, size, petal, gold)
            g.full = detailed

    def proxy(u, v):
        a = (u - .5) * 2 * pi
        low = b.y * .30
        return fall(a, low + (b.y + .205 * b.h - low) * v, .014)
    g.skirt = proxy


def cloak(g):
    """A cloak from the nape to the calves: a green cloth with a great fern worked down the middle of it in gold,
    parted below into two points, and shingled with oak leaves over the shoulders and down both sides, where
    they turn the edge and show from the front as well."""
    b, s = g.b, g.s
    floor = b.y * .30

    def hang(x, v):
        # x runs from -1 on the right to 1 on the left; v from the hem up to the nape.
        wide = b.width * (1.42 + .62 * (1 - v))
        # The cloth is cut up the middle from the hem into two points.
        low = floor + b.y * (.035 * abs(x) ** 2 + .105 * max(0., 1 - abs(x) / .26) ** 1.5 - .030 * exp(-((abs(x) - .30) / .13) ** 2))
        y = low + (b.y + b.h * (.965 - .085 * abs(x) ** 1.7) - low) * v
        t = (y - b.y) / b.h
        z = max(b.point(pi, max(-.24, min(t, .87)), .043)[2], (.150 + .060 * float(np.clip((.65 - t) * 2.1, 0, 1)) + .15 * max(0, 1 - y / b.y)) * s)
        z += s * (.020 * sin(7 * pi * x + 2 * v) + .008 * cos(11 * pi * x - 4 * v) - .080 * x * x) * (1 - .5 * v)
        q = np.array([wide * x, y, z])
        fold = max(0., (v - .80) * 5) ** 1.4
        q = q * (1 - fold) + b.point(pi - 1.42 * x, .955 - .095 * abs(x) ** 1.65, .037) * fold
        ix, iy = 105 + q[0] / (.004 * s), q[1] / (.009 * s)
        k, l = int(ix), int(iy)
        if 0 <= k < 209 and 0 <= l < 209:
            a, c = g.drape[k, l:l + 2]
            e, d = g.drape[k + 1, l:l + 2]
            depth = (a + (ix - k) * (e - a)) * (1 - iy + l) + (c + (ix - k) * (d - c)) * (iy - l)
            gap = depth - q[2]
            q[2] += .5 * (gap + sqrt(gap * gap + (.014 * s) ** 2)) * min(1, (1 - v) * 84)
        return q

    def mantle(u, v):
        return hang(2 * u - 1, v)
    g.mantle = mantle
    face = slab(g, 40, 30, mantle, GROUND, .0020, flip=True, edges=())
    behind = lambda q: q - np.array([0., 0., 1.])
    if g.level < 3:
        # The fern: a rib down the middle and fronds leaving it by turns.
        couch(g, face, [(.5 + .004 * sin(30 * v), v) for v in np.linspace(.13, .82, 41)], .0058, THREAD, core=behind)
        nodes = 12 if g.level < 2 else 6
        for k in range(nodes):
            v = .81 - (.63 / nodes) * k
            # The fronds leave the rib in pairs, longest in the middle of the back, and sweep towards the hem.
            reach = .100 + .080 * sin(pi * (k + .5) / nodes)
            for way in (-1, 1):
                def frond(w, v=v, way=way, reach=reach):
                    return (.5 + way * (.008 + reach * w), v - .070 * w - .024 * sin(pi * w) + .004 * way)
                couch(g, face, [frond(w) for w in np.linspace(0, 1, 9)], .0046, THREAD, core=behind)
                if g.level < 2:
                    # Leaflets on both sides of each frond, shorter towards its tip.
                    for w in (.18, .36, .54, .72, .88):
                        u0, v0 = frond(w)
                        size = .050 * (1.18 - w)
                        for turn in (-1, 1):
                            couch(g, face, [(u0, v0), (u0 + way * size * .50, v0 + turn * size * .80 - .012)], .0030, THREAD, core=behind, sides=3)
        # Both points of the hem are bound in the same gold.
        for way in (-1, 1):
            couch(g, face, [(.5 + way * (.004 + .150 * w), .012 + .0 * w) for w in np.linspace(0, 1, 15)], .0034, THREAD, core=behind)
    # Rows of leaves from the shoulders to the hem, each row lapping the one below
    # and set between the leaves of the last.
    rng = np.random.default_rng(23)
    rows = (14, 10, 7, 5, 4)[g.level]
    across = (5, 4, 3, 2, 2)[g.level]
    inner = .40
    for r in range(rows):
        v = .03 + .80 * (r + .5) / rows
        # The leaves keep clear of the fern, closing over it only on the shoulders.
        clear = inner * (1 - .75 * max(0., (v - .66) / .17) ** 1.5)
        for side in (-1, 1):
            for k in range(across):
                x = side * (clear + (.95 - clear) * (k + .5 * (r % 2) + rng.uniform(-.12, .12)) / (across - .5))
                if abs(x) > .985:
                    continue
                root = hang(x, v) + np.array([0, 0, .004 * s])
                down = unit(hang(x + side * .03, max(0., v - .08)) - hang(x, v))
                out = unit(np.cross(hang(min(1., x + .05), v) - hang(max(-1., x - .05), v), down))
                if out[2] < 0:
                    out = -out
                # The leaves at the hem and towards the edges are seen from both sides.
                seen = g.level < 2 or r == 0 or k >= across - 2
                # They point down and away from the middle, some more than others, like feathers.
                lean = side * rng.uniform(.22, .62)
                oak(g, root, unit(down + out * .24 + np.array([lean, 0, 0])), unit(np.cross(out, down)), out,
                    rng.uniform(.225, .285) * s, rng.uniform(.108, .128) * s, LEAF if (r + k) % 3 else PALE, lobes=4, both=seen, rows=12)
            if g.level < 3 and r % 2 == 0 and v < .80:
                # Leaves on the inside of each edge: these are what the wearer shows in front.
                for k in range(2):
                    x = side * (.93 - .17 * k + rng.uniform(-.03, .03))
                    root = hang(x, v) - np.array([0, 0, .006 * s])
                    down = unit(hang(x, max(0., v - .08)) - hang(x, v))
                    out = unit(np.cross(hang(min(1., x + .05), v) - hang(max(-1., x - .05), v), down))
                    if out[2] > 0:
                        out = -out
                    oak(g, root, unit(down + out * .25 + np.array([-side * rng.uniform(.05, .40), 0, 0])), unit(np.cross(out, down)), out,
                        rng.uniform(.225, .285) * s, rng.uniform(.108, .128) * s, PALE if (r // 2 + k) % 3 else LEAF, lobes=4, both=True, rows=12)


def collar(g, env):
    """Oak leaves laid broad over the shoulders, stalks to the neck, with fern croziers standing among them."""
    b, s, r = g.b, g.s, g.b.r
    centre = np.array([0., b.y + .79 * b.h, .5 * (b.point(0, .79, 0)[2] + b.point(pi, .79, 0)[2])])
    y = r.pos[:, 1]
    chest = np.isin(r.major, ['Spine2_M', 'Chest_M', 'Neck_M', 'Scapula_L', 'Scapula_R']) & (y > b.y + .55 * b.h) & (y < b.y + b.h)
    cloud = [r.pos[chest]]
    for side in (1, -1):
        cut = Drape.arm(g, side)
        upper = np.char.startswith(r.major, 'Shoulder_' + ('L' if side > 0 else 'R'))
        along = (r.pos - cut.sh) @ unit(cut.wr - cut.sh) / np.linalg.norm(cut.wr - cut.sh)
        cloud.append(r.pos[upper & (along < .30)])
    planes = Drape.hull(np.vstack(cloud).astype(float))
    # Open in front: from the right collar bone round the back to the left.
    turn = np.radians([-335, -315, -290, -270, -240, -210, -180, -150, -120, -90, -70, -45, -25])
    low = CubicSpline(turn, np.radians([4, -12, -14, -4, -20, -25, -26, -25, -20, -4, -14, -12, 4]))
    high = CubicSpline(turn, np.radians([18, 28, 38, 44, 41, 39, 38, 39, 41, 44, 38, 28, 18]))
    n, m = 66, 8

    def design(u, v):
        a = radians(-335 + 310 * u)
        lift = float(high(a) + (low(a) - high(a)) * v)
        ray = np.array([cos(lift) * sin(a), sin(lift), -cos(lift) * cos(a)])
        return centre + ray * (Drape.reach(planes, centre, ray) + s * (.012 + .012 * sin(pi * (.05 + .85 * v)) ** .6))
    shell = np.array([[design(i / n, j / m) for i in range(n + 1)] for j in range(m + 1)])
    shell = Drape.settle(shell, env, .010 * s, rounds=6)
    at = sampler(shell)
    out = Drape.normals(shell, smooth=2)
    if (out * (shell - centre)).sum() < 0:
        out = -out
    lean = sampler(out)
    a, c = max(24, round(56 * g.rate)), max(3, round(8 * g.rate))
    start = len(g.p)
    g.grid(a, c, lambda u, v: at(u, v), GROUND)
    outward(g, start, lambda q: centre)
    rng = np.random.default_rng(29)
    # The outer ring stands out past the shoulders; the inner one lies over its stalks.
    for ring, (count, v0, long, wide) in enumerate((((24, 17, 11, 7, 6)[g.level], .50, .215, .112), ((20, 13, 9, 6, 0)[g.level], .14, .165, .090))):
        for k in range(count):
            u = (k + rng.uniform(.25, .75)) / count
            o = unit(lean(u, v0))
            down = unit(at(u, min(1., v0 + .3)) - at(u, v0))
            # They lie over the shoulders and droop past them; they do not stand out like a ruff.
            oak(g, at(u, v0) + o * .006 * s, unit(down + o * .10 + np.array([0, -.40, 0]) + rng.normal(0, .10, 3)), unit(np.cross(o, down)), o,
                rng.uniform(.9, 1.12) * long * s, rng.uniform(.9, 1.1) * wide * s, LEAF if (k + ring) % 3 else PALE, lobes=4, rows=9)
    if g.level < 3:
        # Croziers rise beside the neck.
        for u, tall, way in ((.20, .085, 1), (.26, .060, -1), (.76, .090, -1), (.82, .058, 1)):
            root = at(u, .08)
            up = unit(unit(lean(u, .08)) * .5 + np.array([0, 1., 0]))
            side = unit(np.cross(up, lean(u, .08)))
            coil = crozier((0, 0), (0, 1), .020, way, 1.5, 16)
            g.tube([root + up * tall * s * t for t in np.linspace(0, 1, 6)] + [root + up * tall * s + (side * x + up * yy) * s for x, yy in coil[1:]], .0046, PALE, 5)
    return at, lean


def bracers(g):
    """Living vines wound about both forearms, in flower here and there."""
    if g.level > 2:
        return
    for side in (-1, 1):
        for k in range(4):
            way = 1 if k % 2 else -1
            g.tube([on_arm(g, side, .60 + .36 * t, 2 * pi * (1.45 * t * way + k / 4), .0045 + .0015 * sin(9 * t + k)) for t in np.linspace(0, 1, 34)], .0030, VINE, 4)
        if g.level < 2:
            cut = Drape.arm(g, side)
            for t, angle in ((.66, .6), (.78, 2.3), (.90, 4.2)):
                q = on_arm(g, side, t, angle, .008)
                away = unit(q - cut.center(t))
                for j in range(5):
                    phase = j * .4 * pi
                    across = unit(np.cross(away, [0, 1, 0]) + 1e-6)
                    up = np.cross(across, away)
                    g.bead(q + (across * cos(phase) + up * sin(phase)) * .0065 * g.s, .0038, petal)
                g.bead(q + away * .002 * g.s, .0030, gold)


def cut(g):
    neck = Drape.Neck(g)
    with group(g, 0):
        arms(g)
        g.after_sleeves = len(g.p)
        cuirass(g, neck)
        bracers(g)
    fitted = len(g.p)
    env = Envelope(g.b)
    env.lay(g, 0, fitted)
    with group(g, 1):
        skirt(g)
    g.support()
    with group(g, 2):
        cloak(g)
    with group(g, 3):
        at, lean = collar(g, env)
        if g.level < 3:
            from Insignia import blossom
            detailed, g.full = g.full, False
            for u, v in ((.10, .42), (.13, .66), (.07, .58), (.90, .44), (.87, .64), (.93, .60)):
                blossom(g, at(u, v) + unit(lean(u, v)) * .022 * g.s, lean(u, v), 1.15, petal, gold)
            g.full = detailed
    with group(g, 0):
        # The cup hangs on the right of the chest at the edge of the leaves.
        if g.level < 3:
            from Insignia import brooch
            pin = len(g.p)
            brooch(g, -.34, .745, .062, gold, 1.8)
            g.pin = (pin, len(g.p))


def trousers(g, leg):
    """Rough brown wool pushed into the boot tops. A thorn is stitched in red down the right thigh."""
    s, k, h = g.s, leg.knee, leg.hip
    WOOL, SEAM = brown, belt
    tuck = k * .915

    def ease(angle, y, side):
        t = leg.t(y)
        if y < tuck - k * .03:
            return .0050
        swell = .014 + .008 * exp(-((t - 1.05) / .15) ** 2) + .005 * exp(-((t - 1.5) / .30) ** 2) - .007 * blend(t, 1.62, 1.95)
        rings = sin(41 * t + 1.4 * cos(2 * angle - side) + 1.1 * side) + .5 * sin(67 * t + 3 * angle)
        swell += .0034 * rings * (.40 + exp(-((t - 1.03) / .20) ** 2) + .4 * exp(-((t - 1.62) / .14) ** 2))
        return .0050 + (swell - .0050) * blend(y, tuck - k * .03, tuck + k * .05)
    leg.cloth(WOOL, ease, 40, 60)
    if g.level < 3:
        for side in (-1, 1):
            g.tube([leg.at(side, pi / 2, y, ease(pi / 2, y, side), .0008) for y in np.linspace(tuck, leg.waist, 46)], .0024, SEAM, 4)

        def thorn(t, across=0., along=0.):
            y = k + (h - k) * (.12 + .50 * t + along)
            angle = .38 + .10 * t + .12 * sin(t * 8) + across
            return leg.at(-1, angle, y, ease(angle, y, -1), .0036)
        g.tube([thorn(t) for t in np.linspace(0, 1, 33)], .0033, red, 6)
        for j in range(8):
            t = .08 + .115 * j
            sign = (-1) ** j
            g.tube([thorn(t, sign * w * .32, .055 * w * w) for w in np.linspace(0, 1, 8)], .0021, red, 4)


def shoes(g, foot):
    """Tall boots of stout hide with a broad cuff turned down, a vine worked on cuff and shaft."""
    s, leg = g.s, foot.leg
    k = leg.knee
    HIDE, CUFF, SOLE, SEAM, VINE_ = brown, suede, belt, cord, willow
    top = k * .915
    ankle = foot.ankle + .052 * s
    long = foot.long + .026 * s
    back = foot.back + .013 * s
    thick = .016 * s
    ax, az = foot.x, foot.z
    for side in foot.sides():
        def loose(angle, v, side=side):
            folds = sin(19 * v + 2 * cos(3 * angle - 3 * v) + 2 * side) + .4 * sin(37 * v + 2 * angle)
            return max(.0075, .0150 + .0056 * folds * (.35 + exp(-(v / .26) ** 2) + .3 * exp(-((v - .55) / .2) ** 2)) * min(1, v * 7) + .0022 * cos(8 * angle + 3 * v))

        def shaft(u, v, lift=0., side=side):
            angle = 2 * pi * u
            return leg.at(side, angle, ankle + (top - ankle) * v, loose(angle, v), lift)
        g.patch(44, 26, shaft, HIDE, side < 0)

        def cuff(u, v, side=side):
            angle = 2 * pi * u
            y = top - k * .185 * (1 - v) * (1 + .04 * sin(angle - side))
            return leg.at(side, angle, y, loose(angle, 1.) + .004, .004 + .015 * (1 - v) ** .8 + .002 * sin(5 * angle + 3 * v))
        face = slab(g, 44, 7, cuff, CUFF, .0036, flip=side < 0, edges=(2,))
        g.patch(44, 2, lambda u, v: cuff(u, 1.) + (shaft(u, .97, -.004) - cuff(u, 1.)) * v, CUFF, side < 0)
        if g.level < 3:
            out = lambda q, side=side: leg.middle(side, q[1])
            wide, tall = Drape.span(face)
            # A scrolling vine on the cuff, and one climbing the front of the shaft.
            for j in range(6):
                u0 = (j + .5) / 6
                turn = 1 if j % 2 else -1
                coil = crozier((0, 0), (1., turn * .5), .022 * s, turn, 1.25, 12)
                couch(g, face, [(u0 - .07 + .07 * t, .5 - turn * .18 * (1 - t)) for t in np.linspace(0, 1, 5)] + [(u0 + x / wide, .5 + y_ / tall) for x, y_ in coil[1:]], .0022, VINE_, core=out)
            g.tube([shaft(.02 * sin(11 * v), v, .0016) for v in np.linspace(.12, .76, 22)], .0020, VINE_, 4)

        def plan(u, grow=0., side=side):
            turn = 2 * pi * u
            f = .5 - .5 * cos(turn)
            inner, outer, high = foot.section(min(max(f * foot.long / long, 0.), 1.))
            half = .5 * foot.wide * (.78 + .26 * blend(f, .10, .60) - .08 * blend(f, .80, 1.)) + .008 * s + grow
            spread = np.sign(sin(turn)) * abs(sin(turn)) ** .64
            return np.array([side * (.5 * (inner + outer) + half * spread), .006 * s * blend(f, .82, 1.) ** 2, back - f * long + grow * cos(turn)]), f

        def welt(u):
            q, f = plan(u, .0040 * s)
            q[1] += thick
            return q

        def wall(u):
            q, f = plan(u)
            q[1] += thick + (.030 + .008 * blend(f, .6, .2)) * s
            return q

        def girth(u):
            q, f = plan(u)
            pull = .30 + .22 * blend(f, .40, .95)
            q[0] += (side * ax - q[0]) * pull
            q[2] += (az - .026 * s - q[2]) * pull * .80
            reach = max(0., min(1., (back - q[2]) / foot.long))
            q[1] = max(thick + .046 * s, foot.section(reach)[2] * (.70 + .30 * blend(f, .25, .85)) + .015 * s)
            return q

        def collar_(u, side=side):
            # Round the ankle the same way as round the sole: heel behind, outside out.
            return shaft(.5 - u, 0.)
        upper = Drape.through([welt, wall, girth, collar_])
        g.patch(44, 18, upper, HIDE, side > 0)

        def sole(u, v):
            q, f = plan(u, .0040 * s)
            q[1] = (q[1] + thick) * v - .001 * (1 - v)
            return q
        g.patch(44, 3, sole, SOLE, side > 0, (0, .32, 1, .12))

        def tread(u, v):
            q = sole(u, 0.)
            middle = np.array([side * ax, q[1], back - .5 * long])
            return q + (middle - q) * v * .96
        g.patch(44, 4, tread, SOLE, side < 0)
        if g.level < 3:
            g.ring(lambda u, v: welt(u), 0, .0032, SOLE)
            g.stitch(lambda u, v: welt(u) + [0, .004 * s, 0], 0, 54, SEAM, r=.0011)

        def band(u, v, side=side):
            angle = 2 * pi * u
            y = ankle + (.014 + .030 * v + .012 * (1 - cos(angle))) * s
            return leg.at(side, angle, y, .0230, .0030 + .0012 * sin(pi * v))
        g.patch(40, 3, band, CUFF, side < 0)
        if g.level < 3:
            for v in (0., 1.):
                g.ring(band, v, .0017, SOLE)


def head(g, at):
    """A circlet from which fern fiddleheads rise all round."""
    def ring(a, d, add=.005):
        return at(a, d, add)
    middle = (at(0, 0, 0) + at(pi, 0, 0)) / 2
    if g.level > 2:
        g.patch(40, 2, lambda u, v: ring(2 * pi * u - pi, (v - .5) * .016, .006), willow)
    for k in range(2):
        g.points(97, lambda t: ring(2 * pi * t, .006 * sin(2 * pi * 9 * t + k * pi), .007 + .003 * cos(2 * pi * 9 * t + k * pi)), .0046, willow)
    count = (11, 11, 9, 7, 5)[g.level]
    for i in range(count):
        a = 2 * pi * (i + .5) / count + .06 * sin(3 * i)
        root = ring(a, .004, .008)
        away = unit(root - np.array([middle[0], root[1], middle[2]]))
        side = unit(np.cross([0, 1, 0], away))
        tall = (.060 + .030 * (i % 2) + .012 * sin(2.3 * i)) * g.s
        curl = (.016 + .004 * (i % 3)) * g.s
        way = 1 if i % 2 else -1

        def crozier(t, root=root, away=away, side=side, tall=tall, curl=curl, way=way):
            if t < .55:
                w = t / .55
                return root + np.array([0, tall * w, 0]) + away * (.010 * g.s * sin(pi * w * .5))
            w = (t - .55) / .45
            spin = 2 * pi * 1.4 * w
            reach = curl * (1 - .80 * w)
            top = root + np.array([0, tall, 0]) + away * .010 * g.s
            return top + np.array([0, curl, 0]) * 0 + (side * way * (curl - reach * cos(spin)) + np.array([0, reach * sin(spin), 0]))
        g.tube([crozier(t) for t in np.linspace(0, 1, 44 if g.level < 2 else 24)], .0048, rose if i % 3 else willow, 5)
