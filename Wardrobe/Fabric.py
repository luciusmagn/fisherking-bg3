"""Cloth, hide, thread and metal painted at true scale.

Every recipe works in millimetres on one flattened panel, so a yarn is as wide
on a cuff as on a skirt. Recipes write five things at once from the same
fields: colour, relief, roughness, metalness and occlusion. A stitch is raised,
shades its needle holes and catches the light with one description.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, zoom


def rgb(code):
    return np.array([int(code[k:k + 2], 16) for k in (0, 2, 4)], float) / 255


def ridge(z, width=1.):
    return np.exp(-np.square(z / width))


def ramp(z, low, high):
    t = np.clip((z - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


class Field:
    """One panel on the cutting table: where each texel sits on the cloth."""

    def __init__(self, shape, mm, inside, u, v, su, sv, seeds, rng, tube=False, loop=False, extra=None):
        self.shape = shape
        self.mm = mm                    # millimetres per texel
        self.inside = inside
        self.u, self.v = u, v           # position inside the panel, 0 to 1
        self.su, self.sv = su, sv       # millimetres along a row and along a column
        self.seeds = seeds              # edge name -> (rows, cols, arc length in mm)
        self.rng = rng
        self.tube, self.loop = tube, loop
        self.extra = extra or {}
        rows, cols = np.indices(shape, dtype=np.float32)
        self.x, self.y = cols * mm, rows * mm
        self._edges = {}

    def noise(self, size, sharp=False):
        """Smooth unit noise with features about `size` mm across. A pair is (down, across)."""
        down, across = (size, size) if np.isscalar(size) else size
        sigma = np.array([down, across]) / self.mm / 2.6
        step = int(max(1, min(sigma) // 1.5))
        small = (int(np.ceil(self.shape[0] / step)) + 2, int(np.ceil(self.shape[1] / step)) + 2)
        field = gaussian_filter(self.rng.standard_normal(small).astype(np.float32), sigma / step, mode='reflect')
        if step > 1:
            field = zoom(field, step, order=1)
        field = field[:self.shape[0], :self.shape[1]]
        field = field / (field.std() + 1e-9)
        return np.tanh(field * 1.6) if sharp else field

    def edge(self, name):
        """Distance to a named edge and arc length along it, both in mm."""
        if name not in self._edges:
            rows, cols, arc = self.seeds[name]
            if not len(rows):
                self._edges[name] = (np.full(self.shape, 1e6, np.float32), np.zeros(self.shape, np.float32))
            else:
                mark = np.ones(self.shape, bool)
                mark[rows, cols] = False
                along = np.zeros(self.shape, np.float32)
                along[rows, cols] = arc
                distance, nearest = distance_transform_edt(mark, return_indices=True)
                self._edges[name] = ((distance * self.mm).astype(np.float32), along[nearest[0], nearest[1]])
        return self._edges[name]

    def has(self, name):
        return name in self.seeds and len(self.seeds[name][0]) > 0


class Paint:
    def __init__(self, field, base, mask):
        shape = field.shape
        self.tone = np.ones(shape, np.float32)                  # multiplies the base colour
        self.colour = np.broadcast_to(np.asarray(base, np.float32), (*shape, 3)).copy()
        self.height = np.zeros(shape, np.float32)                # mm
        self.rough = np.full(shape, .85, np.float32)
        self.metal = np.zeros(shape, np.float32)
        self.shade = np.ones(shape, np.float32)                  # small-scale occlusion
        self.mask = np.broadcast_to(np.asarray(mask, np.uint8), (*shape, 3)).copy()

    def blend(self, colour, amount):
        amount = np.clip(amount, 0, 1)[:, :, None]
        self.colour += (np.asarray(colour, np.float32) - self.colour) * amount

    def flat(self):
        """Bake the running tone into the colour, for laying thread on top."""
        self.colour *= self.tone[:, :, None]
        self.tone[:] = 1


# ---------------------------------------------------------------- materials

def cloth(f, p, pitch=2.0, tooth=.09, streak=.12, mottle=.07, relief=.24, rough=.88, twill=False, slub=.5, crease=.0, faded=.5):
    """Woven yarn. `pitch` is the width of one yarn in mm, exaggerated as a painter would."""
    k = np.pi / pitch
    if twill:
        over = np.cos(k * (f.x + f.y)) * np.cos(k * .5 * (f.x - f.y))
    else:
        over = np.cos(k * f.x) * np.cos(k * f.y)
    warp = f.noise((9., pitch * .55))
    weft = f.noise((pitch * .55, 9.))
    top = .5 + .5 * np.tanh(over * 2.5)
    yarn = top * warp + (1 - top) * weft
    # Thick places along single yarns, a few millimetres long.
    lumps = np.maximum(0, f.noise((5., pitch * .7)) - 1.25) + np.maximum(0, f.noise((pitch * .7, 5.)) - 1.25)
    broad = f.noise(34.) * .65 + f.noise(110.) * .35
    p.tone *= 1 + tooth * over + streak * yarn + slub * .11 * lumps + mottle * broad + .03 * f.noise(1.1)
    p.height += relief * (.55 * over + .45 * yarn) + slub * .22 * lumps
    p.rough[:] = rough + .04 * broad - .05 * lumps
    p.shade *= 1 - .07 * (1 - top) * (over < 0)
    if faded:
        # Dye lifts unevenly with washing and sun, and darkens where damp gathers.
        sun = ramp(f.noise(55.) * .7 + f.noise(17.) * .4, .25, 1.7)
        damp = ramp(f.noise(70.) * .7 + f.noise(21.) * .4, .35, 1.7)
        grey = p.colour.mean(axis=2, keepdims=True)
        p.colour += faded * .30 * sun[:, :, None] * (grey * 1.12 + .05 - p.colour)
        p.tone *= 1 + faded * (.11 * sun - .13 * damp)
    if crease:
        folds = f.noise((16., 46.)) * .7 + f.noise((7., 22.)) * .4
        line = ridge(folds, .16) * np.clip(.5 + .5 * f.noise(60.), 0, 1)
        p.height += crease * (.9 * f.noise((22., 60.)) * .35 - .55 * line)
        p.tone *= 1 - crease * .12 * line + crease * .035 * folds
        p.shade *= 1 - crease * .12 * line


def felt(f, p, flecks=(), amount=.3, rough=.93):
    """Fulled wool: little visible weave, short fibres lying every way, heathered colour."""
    fibre = f.noise(.9) * .5 + f.noise((2.4, .7)) * .35 + f.noise((.7, 2.4)) * .35
    broad = f.noise(28.) * .6 + f.noise(90.) * .4
    pill = np.maximum(0, f.noise(2.2) - 1.3)
    twill = np.cos(np.pi * (f.x + f.y) / 1.9)
    p.tone *= 1 + .10 * fibre + .08 * broad + .10 * pill + .035 * twill
    p.height += .16 * fibre + .30 * pill + .10 * f.noise(6.) + .06 * twill
    p.rough[:] = rough
    worn = ramp(f.noise(48.) * .7 + f.noise(13.) * .4, .4, 1.8)
    p.tone *= 1 + .12 * worn
    for colour in flecks:
        # Stray fibres of another dye lot, each a hair wide and a few mm long.
        hair = np.maximum(0, f.noise((3.2, .8)) - 1.5) + np.maximum(0, f.noise((.8, 3.2)) - 1.5)
        p.blend(rgb(colour), amount * hair)


def velvet(f, p, rough=.92):
    pile = f.noise(.8)
    crush = f.noise((18., 30.)) * .6 + f.noise(70.) * .4
    stroke = ramp(crush, .2, 1.4)
    p.tone *= 1 + .05 * pile - .10 * ramp(-crush, .3, 1.5) + .16 * stroke
    p.height += .05 * pile + .10 * crush
    p.rough[:] = rough - .10 * stroke


def leather(f, p, grain=1.5, creases=.6, scuff=.5, gloss=.50, soft=False):
    """Hide: pebbled grain, broken creases where it flexes, rubbed high spots."""
    cells = np.abs(f.noise(grain * .8))
    fine = f.noise(grain * 2.4)
    broad = f.noise(26.) * .6 + f.noise(85.) * .4
    stain = f.noise(11.)
    p.tone *= 1 + .14 * broad + .07 * stain - .08 * cells + .035 * fine
    p.height += .13 * (1 - cells) + .08 * fine
    p.rough[:] = gloss + .10 * broad + .09 * cells
    if soft:
        # Buckskin and suede: an even nap that shows which way it was last
        # stroked, without the stains and scuffs of dressed hide.
        nap = f.noise(.9)
        stroked = f.noise((14., 30.))
        p.tone[:] = 1 + .05 * broad + .025 * stain + .05 * nap + .05 * ramp(stroked, .2, 1.6) - .04 * ramp(-stroked, .3, 1.6)
        p.rough[:] = .90 + .03 * nap
        p.height += .06 * nap
        return
    # Oil and handling darken some patches for good.
    dark = ramp(f.noise(38.) * .7 + f.noise(9.) * .45, .5, 1.8)
    p.tone *= 1 - .22 * dark
    p.rough -= .08 * dark
    field = f.noise((9., 26.)) + .35 * f.noise(4.)
    line = ridge(field, .085) * np.clip(.35 + .7 * f.noise(40.), 0, 1)
    branch = ridge(f.noise((20., 8.)), .06) * np.clip(f.noise(30.) - .2, 0, 1)
    cracks = np.clip(line + .7 * branch, 0, 1)
    p.tone *= 1 - .30 * creases * cracks
    p.height -= .36 * creases * cracks
    p.shade *= 1 - .24 * creases * cracks
    p.rough += .14 * creases * cracks
    # Fine scratches show the paler hide under the finish.
    nick = ridge(f.noise((1.4, 22.)), .05) * np.clip(f.noise(25.) - .5, 0, 1) + ridge(f.noise((18., 1.6)), .05) * np.clip(f.noise(25.) - .7, 0, 1)
    rub = np.clip(f.noise(15.) * .8 + f.noise(3.5) * .5 - .75, 0, 1)
    p.tone *= 1 + scuff * (.22 * rub + .30 * np.clip(nick, 0, 1))
    p.rough += scuff * (.16 * rub + .12 * np.clip(nick, 0, 1))


def pleats(f, p, pitch=15., depth=1.1):
    """Knife pleats pressed along the length of the panel: a soft face, a sharp shadowed fold."""
    lane = np.mod(f.su + 2.5 * f.noise((60., 8.)), pitch) / pitch
    p.height += depth * lane - .5 * depth
    fold = ridge(lane, .09) + ridge(lane - 1, .09)
    p.tone *= 1 - .26 * fold + .07 * ramp(lane, .35, .95)
    p.shade *= 1 - .40 * fold


def figured(f, p, pitch=52., lift=.10, sheen=.22):
    """Damask: an ogee lattice with a palmette in every cell, told apart by its sheen."""
    x, y = f.x / pitch, f.y / (pitch * 1.45)
    wave = .25 * np.cos(2 * np.pi * y)
    lattice = np.minimum(np.abs(np.mod(x + wave, 1) - .5), np.abs(np.mod(x - wave, 1) - .5))
    lines = ridge(lattice, .045)
    cx = np.mod(x, 1) - .5
    cy = np.mod(y + .5 * np.floor(x), 1) - .5
    angle = np.arctan2(cy * 1.7, cx)
    reach = np.hypot(cx * 2.3, cy * 2.9)
    flower = ramp(.62 * (.55 + .45 * np.abs(np.cos(2.5 * angle))) - reach, -.03, .03)
    heart = ramp(.16 - reach, -.02, .02)
    figure = np.clip(lines + flower - heart, 0, 1)
    p.tone *= 1 + lift * figure - .04 * (1 - figure)
    p.rough -= sheen * figure
    p.height += .07 * figure
    return figure


def bark(f, p):
    """Cherry bark: glossy bands around the limb, broken by pale raised lenticels."""
    band = f.noise((3.5, 60.))
    lens = np.maximum(0, f.noise((1.3, 11.)) - 1.15)
    curl = ridge(f.noise((7., 40.)), .08) * np.clip(f.noise(30.), 0, 1)
    p.tone *= 1 + .13 * band - .30 * curl + .05 * f.noise(1.)
    p.blend(rgb('c79a6a'), np.clip(lens * 1.3, 0, .85))
    p.height += .10 * band + .30 * lens - .30 * curl
    p.rough[:] = .34 + .10 * np.abs(band) + .35 * np.clip(lens, 0, 1)
    p.shade *= 1 - .20 * curl


def leaf(f, p, vein='b9b05a'):
    """A leaf: a midrib up the middle, side veins branching toward the tip."""
    across = np.abs(f.u - .5) * 2
    rib = ridge(across, .05)
    side = ridge(np.mod(f.v * 7 - across * 2.2, 1) - .5, .07) * (1 - rib)
    p.tone *= 1 + .12 * f.noise(9.) + .05 * f.noise(1.2) - .16 * across ** 2
    p.blend(rgb(vein), .55 * rib + .30 * side)
    p.height += .22 * rib + .10 * side + .08 * f.noise(4.)
    p.rough[:] = .62 + .08 * f.noise(6.)


def metal(f, p, rough=.36, worn=.5, hammered=.0):
    patina = f.noise(14.) * .6 + f.noise(3.) * .4
    brushed = f.noise((.6, 6.))
    p.tone *= 1 + .06 * brushed - .16 * worn * np.clip(patina - .4, 0, 1)
    p.height += .03 * brushed
    if hammered:
        dents = f.noise(4.5)
        p.height += hammered * .18 * dents
        p.tone *= 1 + hammered * .05 * dents
    p.metal[:] = .88
    p.rough[:] = rough + .16 * worn * np.clip(patina - .2, 0, 1) + .04 * brushed


def wood(f, p, rough=.7):
    """Driftwood and bone: grain running along the piece, worn smooth."""
    rings = np.sin(f.y / 1.3 + 2.2 * f.noise((30., 2.5)))
    pores = np.maximum(0, f.noise((6., .5)) - 1.)
    p.tone *= 1 + .09 * rings - .18 * pores + .06 * f.noise(12.)
    p.height += .05 * rings - .12 * pores
    p.rough[:] = rough + .08 * pores


def rope(f, p, strands=3, pitch=4.2, rough=.86):
    """Laid cord around a tube: strands climb as they go round."""
    girth = max(float(f.su[f.inside].max()), 1e-3) if f.inside.any() else 1.
    phase = f.sv / pitch + strands * f.su / girth
    twist = np.cos(2 * np.pi * phase)
    fibre = f.noise((.6, 2.5))
    p.tone *= 1 + .16 * twist + .06 * fibre
    p.height += .34 * twist + .05 * fibre
    p.shade *= 1 - .20 * ramp(-twist, .3, 1.)
    p.rough[:] = rough


def piping(f, p, gloss=.5):
    """A rolled leather edge: darker where it turns under, a line of wear on the crown."""
    girth = max(float(f.su[f.inside].max()), 1e-3) if f.inside.any() else 1.
    crown = np.cos(2 * np.pi * f.su / girth)
    grain = f.noise(1.2)
    p.tone *= 1 + .05 * grain + .05 * f.noise(18.)
    p.height += .05 * grain
    p.rough[:] = gloss + .08 * np.abs(grain)


# ---------------------------------------------------------------- sewing

def stitches(f, p, edge, thread, offset=5., length=5.4, gap=2.3, width=1.7, lift=.50, sunk=.18):
    """A row of running stitches following an edge at a fixed distance."""
    d, s = f.edge(edge)
    period = length + gap
    along = np.mod(s, period)
    centre = np.abs(along - length / 2)
    across = d - offset
    body = ridge(across, width / 2) * ramp(length / 2 - centre, -.15, .75)
    # Two plies twisted together catch the light in turns.
    ply = .5 + .5 * np.cos(2 * np.pi * along / 1.35 + across * 2.2)
    hole = ridge(centre - length / 2, .55) * ridge(across, .62)
    groove = ridge(across, 1.9) * (1 - body)
    p.tone *= 1 - .10 * groove - .30 * hole * (1 - body)
    p.shade *= 1 - .16 * groove - .34 * hole * (1 - body)
    p.height += lift * body * (.82 + .18 * ply) - sunk * groove - .30 * hole * (1 - body)
    p.height += .05 * np.cos(2 * np.pi * s / period) * ridge(across, 4.5)
    p.flat()
    p.blend(rgb(thread) * (.86 + .22 * ply[:, :, None]), body * .96)
    p.rough += (.80 - p.rough) * body


def hem(f, p, edge, thread, fold=8., offset=5., rows=1, spacing=3.4, wear=.6, turned=.30, **stitch):
    """A turned and topstitched edge. The doubled cloth stands proud of the panel."""
    d, _ = f.edge(edge)
    doubled = 1 - ramp(d, fold - 1., fold + .8)
    p.height += turned * doubled
    p.tone *= 1 - .09 * ridge(d - fold - .6, .8)
    p.shade *= 1 - .14 * ridge(d - fold - .6, 1.)
    # The fold and the ridge over the seam allowance rub pale first.
    grit = np.clip(.55 + .55 * f.noise(5.) + .25 * f.noise(1.2), 0, 1.3)
    rubbed = (ridge(d, 2.2) + .55 * ridge(d - fold + 1.2, 1.6)) * grit
    grey = p.colour.mean(axis=2, keepdims=True)
    p.colour += np.clip(wear * .34 * rubbed, 0, .6)[:, :, None] * (grey * 1.2 + .06 - p.colour)
    p.tone *= 1 + .12 * wear * rubbed
    p.rough += .05 * wear * rubbed
    for row in range(rows):
        stitches(f, p, edge, thread, offset=offset - row * spacing, **stitch)


def bound(f, p, edge, colour, width=5., thread=None, **stitch):
    """A strip of other cloth or hide folded over the raw edge."""
    d, _ = f.edge(edge)
    strip = 1 - ramp(d, width - .5, width + .5)
    p.flat()
    grain = f.noise(1.3)
    p.blend(rgb(colour) * (1 + .06 * grain[:, :, None]), strip)
    p.height += .34 * strip
    p.shade *= 1 - .18 * ridge(d - width - .4, .9)
    p.tone *= 1 - .10 * ridge(d - width - .4, .8)
    if thread:
        stitches(f, p, edge, thread, offset=width - 1.6, **stitch)


def burnish(f, p, edge, thread=None, depth=.26, offset=4., **stitch):
    """A cut leather edge, slicked dark, with a saddle stitch set in from it."""
    d, _ = f.edge(edge)
    grit = np.clip(.5 + .6 * f.noise(6.), 0, 1.2)
    p.tone *= 1 - depth * ridge(d, 1.2) + .16 * ridge(d - 2.6, 1.5) * grit - .05 * ridge(d - 7., 4.)
    p.rough += .10 * ridge(d - 2.6, 1.6) * grit - .12 * ridge(d, 1.3)
    p.height -= .10 * ridge(d, 1.) - .05 * ridge(d - 2., 1.5)
    if thread:
        stitches(f, p, edge, thread, offset=offset, **stitch)


def seam(f, p, edges, thread=None, offset=4., felled=False, wear=.5, **stitch):
    """Two panels joined: a shadowed ditch, and topstitching if the seam is felled."""
    for edge in edges:
        if not f.has(edge):
            continue
        d, _ = f.edge(edge)
        p.tone *= 1 - .22 * ridge(d, .9) - .05 * ridge(d, 3.5)
        p.shade *= 1 - .32 * ridge(d, 1.1)
        p.height -= .34 * ridge(d, .9) - .14 * ridge(d - 2.4, 1.7)
        rubbed = ridge(d - 2.4, 1.5) * np.clip(.5 + .6 * f.noise(5.), 0, 1.2)
        grey = p.colour.mean(axis=2, keepdims=True)
        p.colour += np.clip(wear * .28 * rubbed, 0, .5)[:, :, None] * (grey * 1.2 + .06 - p.colour)
        if thread:
            stitches(f, p, edge, thread, offset=offset, **stitch)
            if felled:
                stitches(f, p, edge, thread, offset=offset + 5.5, **stitch)


def whip(f, p, edge, colour, pitch=6.5, width=2.3, reach=5.5):
    """A thong whipped over the edge: slanted wraps, each sunk into a punched hole."""
    d, s = f.edge(edge)
    along = np.mod(s + d * .7, pitch)
    wrap = ridge(along - pitch / 2, width / 2) * (1 - ramp(d, reach - .6, reach + .6))
    hole = ridge(along - pitch / 2, .9) * ridge(d - reach, .9)
    p.tone *= 1 - .30 * hole * (1 - wrap) - .10 * ridge(d - reach, 2.4) * (1 - wrap)
    p.shade *= 1 - .35 * hole - .25 * ridge(along - pitch / 2, width * .9) * (1 - wrap) * (d < reach + 1)
    p.height += .55 * wrap - .30 * hole * (1 - wrap)
    p.flat()
    grain = .9 + .16 * np.cos(2 * np.pi * (along - pitch / 2) / width * .5)
    p.blend(rgb(colour) * grain[:, :, None], wrap * .97)
    p.rough += (.62 - p.rough) * wrap


def gilt(f, p, edge, colour, width=11.):
    """A woven gold band along an edge: two rails and a running scroll between them."""
    d, s = f.edge(edge)
    band = 1 - ramp(d, width - .6, width + .6)
    rails = ridge(d - 1.4, .7) + ridge(d - width + 1.4, .7)
    middle = (d - width / 2) / (width / 2 - 2.2)
    scroll = ridge(middle - .62 * np.sin(2 * np.pi * s / 15.), .34) + ridge(np.hypot(np.mod(s, 15.) - 7.5, d - width / 2), 1.1)
    thread = np.clip(rails + scroll, 0, 1) * band
    weave = .5 + .5 * np.cos(2 * np.pi * (s + d) / 1.6)
    p.shade *= 1 - .15 * ridge(d - width - .5, .9)
    p.height += .30 * thread + .10 * band
    p.flat()
    p.blend(rgb(colour) * (.82 + .26 * weave[:, :, None]), thread * .95)
    p.rough += (.42 - p.rough) * thread
    p.metal += (.55 - p.metal) * thread
    p.mask[thread > .5] = (0, 255, 128)


def fray(f, p, edge, depth=9., colour=None):
    """A raw edge worn to loose ends: paler, thinner, and uneven in length."""
    d, s = f.edge(edge)
    ragged = depth * (.45 + .75 * np.clip(.5 + .5 * f.noise((depth, 3.)), 0, 1))
    loose = (1 - ramp(d, ragged * .3, ragged)) * np.clip(.55 + .6 * f.noise((depth * .8, .6)), 0, 1)
    grey = p.colour.mean(axis=2, keepdims=True)
    p.colour += np.clip(.45 * loose, 0, .7)[:, :, None] * (grey * 1.25 + .05 - p.colour)
    p.tone *= 1 + .16 * loose - .10 * ridge(d - ragged, 1.5)
    p.height += .12 * loose * f.noise(.8) - .15 * (1 - ramp(d, 0, ragged * .5))
    p.rough += .06 * loose
    if colour is not None:
        p.blend(rgb(colour), .5 * loose)
