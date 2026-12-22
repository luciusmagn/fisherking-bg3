"""Paint the texture sheet of one outfit from its panel layout.

    python Wardrobe/Sheet.py Ferryman     write the four maps for one outfit
    python Wardrobe/Sheet.py              paint every outfit that has a layout

Maps follow the game's conventions, as the shared swatches did. BM is colour.
NM keeps the vertical slope in green and the horizontal slope in alpha. PM is
metalness, roughness and occlusion. MSK names the dye channel of each texel.
"""
import os
# One maths thread per process. The tools run several processes side by side.
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import Fabric
import Layout
import Looks
from Layout import GUTTER, OUT, PIECES, SHEETS, SWATCHES

Image.MAX_IMAGE_PIXELS = None
CLOTH = ('canvas', 'linen', 'homespun', 'satin', 'gauze', 'sheer', 'wool', 'herringbone', 'velvet', 'brocade', 'pleated', 'quilt', 'cord')
HIDE = ('leather', 'softhide', 'suede')


def border(faces):
    """Open edges of a triangulation, joined into chains of vertex indices."""
    edges = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    big = int(edges.max()) + 1
    lone = edges[~np.isin(edges[:, 0] * big + edges[:, 1], edges[:, 1] * big + edges[:, 0])]
    after = {}
    for a, b in lone.tolist():
        after.setdefault(a, []).append(b)
    chains = []
    while after:
        start = next(iter(after))
        chain, here = [start], start
        while here in after:
            nxt = after[here].pop()
            if not after[here]:
                del after[here]
            chain.append(nxt)
            here = nxt
            if here == start:
                break
        chains.append(chain)
    return chains


def sow(chains, points, position, shape):
    """Texels along some edges, each with its distance along the edge in mm."""
    rows, cols, arcs = [], [], []
    for chain in chains:
        x = points[chain]
        steps = np.linalg.norm(np.diff(x, axis=0), axis=1)
        reach = np.concatenate([[0.], np.cumsum(steps)])
        if reach[-1] < 1e-6:
            continue
        length = np.concatenate([[0.], np.cumsum(np.linalg.norm(np.diff(position[chain], axis=0), axis=1))]) * 1000
        t = np.arange(0, reach[-1] + .5, .5)
        cols.append(np.clip(np.floor(np.interp(t, reach, x[:, 0])).astype(int), 0, shape[1] - 1))
        rows.append(np.clip(np.floor(np.interp(t, reach, x[:, 1])).astype(int), 0, shape[0] - 1))
        arcs.append(np.interp(t, reach, length))
    if not rows:
        return np.zeros(0, int), np.zeros(0, int), np.zeros(0)
    return np.concatenate(rows), np.concatenate(cols), np.concatenate(arcs)


def spread(points, faces, values, shape):
    """Rasterise a flattened panel and interpolate vertex values across it."""
    image = Image.new('I', (shape[1], shape[0]), 0)
    draw = ImageDraw.Draw(image)
    for k, tri in enumerate(points[faces].tolist()):
        corners = [tuple(c) for c in tri]
        draw.polygon(corners, fill=k + 1, outline=k + 1)
    ids = np.asarray(image)
    rows, cols = np.nonzero(ids)
    tri = faces[ids[rows, cols] - 1]
    a, b, c = points[tri[:, 0]], points[tri[:, 1]], points[tri[:, 2]]
    at = np.column_stack([cols + .5, rows + .5]) - a
    e1, e2 = b - a, c - a
    det = e1[:, 0] * e2[:, 1] - e2[:, 0] * e1[:, 1]
    det = np.where(np.abs(det) < 1e-9, 1e-9, det)
    w1 = np.clip((at[:, 0] * e2[:, 1] - e2[:, 0] * at[:, 1]) / det, 0, 1)
    w2 = np.clip((e1[:, 0] * at[:, 1] - at[:, 0] * e1[:, 1]) / det, 0, 1)
    w0 = np.clip(1 - w1 - w2, 0, 1)
    total = w0 + w1 + w2
    out = np.zeros((*shape, values.shape[1]), np.float32)
    out[rows, cols] = (values[tri[:, 0]] * w0[:, None] + values[tri[:, 1]] * w1[:, None] + values[tri[:, 2]] * w2[:, None]) / total[:, None]
    return ids > 0, out


def flood(data, filled, pick=False):
    """Fill the empty parts of a sheet from the nearest painted texels.

    Works down a pyramid and back up, so a gutter takes the colour beside it
    and a large unused area takes a local average. Reduced mip levels then
    never mix in unpainted texels. With pick, values are copied, never mixed,
    which the dye mask needs.
    """
    values = data.astype(np.float32) * filled[:, :, None]
    weight = filled.astype(np.float32)
    stack = []
    while min(weight.shape) > 1:
        stack.append((values, weight))
        h, w = weight.shape
        v4 = values.reshape(h // 2, 2, w // 2, 2, -1)
        w4 = weight.reshape(h // 2, 2, w // 2, 2)
        if pick:
            flat_w = w4.transpose(0, 2, 1, 3).reshape(h // 2, w // 2, 4)
            flat_v = v4.transpose(0, 2, 1, 3, 4).reshape(h // 2, w // 2, 4, -1)
            first = flat_w.argmax(axis=2)
            values = np.take_along_axis(flat_v, first[:, :, None, None], axis=2)[:, :, 0]
            weight = flat_w.max(axis=2)
        else:
            values, weight = v4.sum(axis=(1, 3)), w4.sum(axis=(1, 3))
    current = values / np.maximum(weight, 1e-6)[:, :, None]
    for values, weight in reversed(stack):
        up = np.repeat(np.repeat(current, 2, axis=0), 2, axis=1)
        own = values / np.maximum(weight, 1e-6)[:, :, None]
        current = np.where(weight[:, :, None] > 0, own, up)
    return current


def extend(values, inside, rounds=3):
    """Carry a field a few texels past the edge of its panel."""
    out = np.where(inside, values, 0).astype(np.float32)
    known = inside.astype(np.float32)
    for _ in range(rounds):
        total = np.zeros_like(out)
        count = np.zeros_like(known)
        for axis, shift in ((0, 1), (0, -1), (1, 1), (1, -1)):
            total += np.roll(out * known, shift, axis)
            count += np.roll(known, shift, axis)
        grown = (known == 0) & (count > 0)
        out[grown] = total[grown] / count[grown]
        known[grown] = 1
    return out


def lay(panel, cut, position, meta, rng, sky=None):
    """Build the painter's view of one panel from its stored cut."""
    ident = panel['id']
    flat, faces, weld = cut[ident], cut[ident + '.f'], cut[ident + '.w']
    q = cut[ident + '.q'].astype(np.float64)
    sheet = np.array(meta['sheet'], float)
    weight = panel.get('weight', 1.)
    mm = 10. / (meta['scale'] * weight)
    x0, y0, w, h = panel['box']
    pad = GUTTER - 1
    origin = np.array([x0 - pad, y0 - pad], float)
    shape = (h + 2 * pad, w + 2 * pad)
    points = Layout.place(panel, flat, meta['scale'], sheet) * sheet - origin
    tube = loop = False
    if panel['n']:
        n, m = panel['n'], panel['m']
        grid = position.reshape(m + 1, n + 1, 3)
        su = np.concatenate([np.zeros((m + 1, 1)), np.cumsum(np.linalg.norm(np.diff(grid, axis=1), axis=2), axis=1)], axis=1)
        sv = np.concatenate([np.zeros((1, n + 1)), np.cumsum(np.linalg.norm(np.diff(grid, axis=0), axis=2), axis=0)], axis=0)
        su, sv = su.ravel() * 1000, sv.ravel() * 1000
        loop = bool(np.linalg.norm(grid[:, 0] - grid[:, -1], axis=1).max() < 2e-4)
        tube = loop and n <= 8
        row = np.arange(n + 1)
        col = np.arange(m + 1) * (n + 1)
        chains = {'v0': [row], 'v1': [row + m * (n + 1)], 'u0': [col], 'u1': [col + n]}
    else:
        wide, tall = panel['size'][::-1] if panel.get('turned') else panel['size']
        su = q[:, 0] * wide / weight * 10
        sv = q[:, 1] * tall / weight * 10
        first = np.zeros(int(weld.max()) + 1, int)
        first[weld] = np.arange(len(weld))
        chains = {'rim': [first[np.array(chain)] for chain in border(weld[faces])]}
    light = np.ones(len(q)) if sky is None else sky
    inside, values = spread(points, faces, np.column_stack([q, su, sv, light]), shape)
    seeds = {name: sow(parts, points, position, shape) for name, parts in chains.items()}
    field = Fabric.Field(shape, mm, inside, values[:, :, 0], values[:, :, 1], values[:, :, 2], values[:, :, 3],
                         seeds, rng, tube=tube, loop=loop, extra=dict(sky=values[:, :, 4]))
    if panel.get('turned'):
        # Keep the yarns running up the garment on a panel packed sideways.
        field.x, field.y = field.y, field.x
    return field, (int(origin[0]), int(origin[1]))


def printed(title, panel):
    """The printed or embroidered design a panel carries and the part of it the panel shows.

    Returns the name and a window (left, bottom, right, top) inside the design.
    Most printed panels show the whole design. A pair of hip tails takes the
    two outer thirds of one.
    """
    if panel['swatch'] != 15:
        return None, None
    from Woven import uv
    for key, (u, v, w, h) in uv.items():
        if key[0].isupper() != (Looks.collection(title) != 'Court'):
            continue
        a = panel['rect']
        window = ((a[0] - u) / w, (a[1] - v) / h, (a[2] - u) / w, (a[3] - v) / h)
        inside = min(window[:2]) > -.03 and max(window[2:]) < 1.03
        if inside and (window[2] - window[0]) * (window[3] - window[1]) > .15:
            return key, window
    return None, None


_motifs = {}


def motif(name, solid=False):
    """A picture from art/Motifs with the cloth it was drawn on keyed out."""
    if (name, solid) not in _motifs:
        from scipy.ndimage import gaussian_filter
        picture = np.asarray(Image.open(Path('art/Motifs') / (name + '.png')).convert('RGB'), np.float32) / 255
        h, w = picture.shape[:2]
        frame = max(4, int(.04 * min(h, w)))
        edge = np.concatenate([picture[:frame].reshape(-1, 3), picture[-frame:].reshape(-1, 3),
                               picture[:, :frame].reshape(-1, 3), picture[:, -frame:].reshape(-1, 3)])
        ground = np.median(edge, axis=0)
        away = np.linalg.norm(gaussian_filter(picture, (1., 1., 0)) - ground, axis=2)
        # Anything the bare cloth itself reaches is cloth.
        spread = np.linalg.norm(edge - ground, axis=1)
        low = float(np.median(spread) + 6 * np.median(np.abs(spread - np.median(spread)))) + .03
        cover = Fabric.ramp(away, low, low + .10)
        outline = Path('art/Motifs') / (name + '.mask.png')
        if outline.exists():
            # Thread the same colour as the cloth cannot be told apart by
            # colour. A drawn outline of the needlework settles those places.
            from scipy.ndimage import binary_closing, binary_fill_holes
            drawn = binary_closing(np.asarray(Image.open(outline).convert('L').resize((w, h), Image.BILINEAR)) > 100, iterations=2)
            if solid:
                # A bird is stitched solid. A river is only its lines.
                drawn = binary_fill_holes(drawn)
            cover = np.maximum(cover, gaussian_filter(drawn.astype(np.float32), 1.))
        rows, cols = np.indices((h, w))
        rim = np.minimum.reduce([rows, cols, h - 1 - rows, w - 1 - cols]) / (.03 * min(h, w))
        cover = cover * np.clip(rim, 0, 1)
        light = picture.mean(axis=2)
        grain = light - gaussian_filter(light, 2.5)
        _motifs[name, solid] = (picture, cover.astype(np.float32), grain.astype(np.float32))
    return _motifs[name, solid]


def embroider(f, p, window, art):
    """Work one motif into a panel at its true proportions."""
    from scipy.ndimage import gaussian_filter, map_coordinates
    picture, cover, grain = motif(art['file'], art.get('solid', False))
    high, wide = cover.shape
    left, bottom, right, top = window
    # Size of the whole print area in mm, from the part this panel shows.
    span_u = float(f.su[f.inside].max()) / max(right - left, 1e-6)
    span_v = float(f.sv[f.inside].max()) / max(top - bottom, 1e-6)
    x = (left + f.u * (right - left) - art['at'][0]) * span_u
    y = (bottom + f.v * (top - bottom) - art['at'][1]) * span_v
    width = art['wide'] * span_u if 'wide' in art else art['tall'] * span_v * wide / high
    scale = (wide - 1) / width
    col = (wide - 1) / 2 + (-x if art.get('mirror') else x) * scale
    row = (high - 1) / 2 - y * scale
    where = np.array([row, col])
    seen = (row >= 0) & (row <= high - 1) & (col >= 0) & (col <= wide - 1) & f.inside
    if not seen.any():
        return
    amount = map_coordinates(cover, where, order=1, mode='constant') * seen
    if art.get('disc'):
        # Dyed into the cloth: fade the motif out toward the rim of the picture.
        reach = np.hypot((col - (wide - 1) / 2) / (wide / 2), (row - (high - 1) / 2) / (high / 2))
        amount = np.clip(.55 + .7 * amount, 0, 1) * Fabric.ramp(.90 - reach, 0, .30) * seen
    colour = np.stack([map_coordinates(picture[:, :, k], where, order=1, mode='nearest') for k in range(3)], axis=2)
    thread = map_coordinates(grain, where, order=1, mode='nearest')
    p.flat()
    p.blend(colour, amount)
    raised = .0 if art.get('disc') else .30
    p.height += amount * (raised + 1.6 * thread)
    p.rough += (.58 - p.rough) * amount * (0. if art.get('disc') else 1.)
    p.metal += (art.get('metal', 0.) - p.metal) * amount * np.clip(thread * 6 + .5, 0, 1) if art.get('metal') else 0
    if not art.get('disc'):
        halo = np.clip(gaussian_filter(amount, 2.2 / f.mm) - amount, 0, 1)
        p.shade *= 1 - .45 * halo
        p.tone *= 1 - .18 * halo
        p.mask[amount > .5] = (0, 255, 128)


def dress(field, spec, title, panel):
    """Paint one panel according to its look."""
    f = field
    kind = spec['kind']
    thread = spec.get('thread', 'c8b48a')
    base = Fabric.rgb(spec['colour'])
    own = (Fabric.rgb(Looks.CHANNEL[panel['swatch']]) * 255).astype(np.uint8)
    mask = (Fabric.rgb(spec['dye']) * 255).astype(np.uint8) if 'dye' in spec else own
    p = Fabric.Paint(f, base, mask)
    design, window = printed(title, panel)
    plan = Looks.PRINTS.get(design, {})
    if design and 'ground' in plan:
        # Needlework on the same cloth as the rest of the garment.
        ground = plan['ground']
        spec = dict(ground) if isinstance(ground, dict) else Looks.look(title, '' if ground[0] == 'Body' else ground[0], ground[1], big=len(ground) > 2)
        kind = spec['kind']
        thread = spec.get('thread', thread)
        p.colour[:] = Fabric.rgb(spec['colour'])
        design = None
    if design:
        from Prints import marks
        left, bottom, right, top = window
        colour, chosen = marks(design, np.clip(left + f.u * (right - left), 0, 1).astype(np.float64),
                               np.clip(bottom + f.v * (top - bottom), 0, 1).astype(np.float64))
        p.colour[:] = colour / 255
        dyed = plan.get('dyed')
        plain = np.asarray(chosen, np.float32) < .5
        if dyed and (f.inside & plain).any():
            # The printed ground takes the colour this outfit's cloth has. The figure keeps its own.
            cloth = Fabric.rgb(Looks.look(title, '' if dyed[0] == 'Body' else dyed[0], dyed[1])['colour'])
            p.colour[plain] *= cloth / np.maximum(np.median(p.colour[f.inside & plain], axis=0), 1e-3)
        Fabric.cloth(f, p, pitch=1.9, tooth=.05, streak=.08, relief=.12)
        raised = chosen.astype(np.float32)
        p.height += .30 * raised
        p.rough -= .12 * raised
        ground = 'ff0000' if design in ('ranks', 'GoldenHerald', 'WarCry', 'scarf') else 'ff8000'
        target = 'ff8080' if design in ('ranks', 'arch', 'GoldenHerald') else '00ff80'
        a, b = Fabric.rgb(ground) * 255, Fabric.rgb(target) * 255
        p.mask[:] = (a + (b - a) * raised[:, :, None]).astype(np.uint8) if design != 'rush' else a.astype(np.uint8)
        kind = 'printed'
    elif f.tube:
        if kind == 'cord':
            Fabric.rope(f, p)
        elif kind == 'metal':
            Fabric.metal(f, p, rough=.32, worn=.4)
        elif kind == 'wood':
            Fabric.wood(f, p)
        elif kind in HIDE:
            Fabric.piping(f, p)
        else:
            Fabric.rope(f, p, strands=2, pitch=3.)
        return p
    elif kind == 'canvas':
        Fabric.cloth(f, p, pitch=2.1, tooth=.12, streak=.12, mottle=.09, relief=.30, twill=True, crease=.5, faded=.7)
    elif kind == 'linen':
        Fabric.cloth(f, p, pitch=1.7, tooth=.045, streak=.12, slub=.9, relief=.13, crease=.9, rough=.9)
    elif kind == 'satin':
        Fabric.cloth(f, p, pitch=1.4, tooth=.025, streak=.06, relief=.06, rough=.46, crease=.8, faded=.2)
    elif kind == 'gauze':
        Fabric.cloth(f, p, pitch=1.5, tooth=.12, streak=.07, relief=.2, rough=.9, crease=.5)
    elif kind == 'wool':
        Fabric.felt(f, p, flecks=spec.get('flecks', ()))
    elif kind == 'homespun':
        # Coarse open linen: thick uneven yarns you can count.
        Fabric.cloth(f, p, pitch=2.6, tooth=.12, streak=.15, slub=1.1, relief=.30, crease=.8, rough=.92, faded=.6)
    elif kind == 'velvet':
        Fabric.velvet(f, p)
    elif kind == 'sheer':
        Fabric.cloth(f, p, pitch=1.3, tooth=.14, streak=.05, relief=.16, rough=.86, crease=.6, faded=.2)
    elif kind == 'herringbone':
        # Twill that turns back on itself every couple of centimetres.
        zig = np.where(np.mod(f.x, 24.) < 12., f.x + f.y, f.x - f.y)
        Fabric.felt(f, p, flecks=spec.get('flecks', ()))
        rib = np.cos(np.pi * zig / 1.7)
        p.tone *= 1 + .09 * rib
        p.height += .16 * rib
    elif kind == 'brocade':
        Fabric.cloth(f, p, pitch=1.6, tooth=.03, streak=.05, relief=.07, rough=.62, faded=.25)
        figure = Fabric.figured(f, p, pitch=spec.get('repeat', 52.))
        if 'figure' in spec:
            p.flat()
            p.blend(Fabric.rgb(spec['figure']), .55 * figure)
    elif kind == 'pleated':
        Fabric.cloth(f, p, pitch=1.7, tooth=.04, streak=.09, relief=.10, rough=.86, faded=.4)
        Fabric.pleats(f, p, pitch=spec.get('pleat', 15.))
    elif kind == 'bark':
        Fabric.bark(f, p)
    elif kind == 'wicker':
        Fabric.wicker(f, p, spec.get('tones', (spec['colour'],)), spec.get('gap', '20150d'))
        return p
    elif kind == 'plait':
        Fabric.plait(f, p, spec.get('tones', (spec['colour'],)), spec.get('gap', '2a2612'))
    elif kind == 'foliage':
        Fabric.foliage(f, p, spec.get('tones', (spec['colour'],)), gap=spec.get('gap', '1f2a12'))
        return p
    elif kind == 'leaf':
        Fabric.leaf(f, p)
        return p
    elif kind == 'leather':
        Fabric.leather(f, p)
    elif kind == 'softhide':
        Fabric.leather(f, p, creases=.3, scuff=.3, gloss=.68)
    elif kind == 'suede':
        Fabric.leather(f, p, soft=True)
    elif kind == 'quilt':
        Fabric.cloth(f, p, pitch=1.9, tooth=.05, streak=.09, relief=.12)
        channel = spec.get('channel', 34.)
        lane = np.abs(np.mod(f.su + channel / 2, channel) - channel / 2)
        if spec.get('diamond'):
            lane = np.minimum(np.abs(np.mod(f.su + f.sv + channel / 2, channel) - channel / 2),
                              np.abs(np.mod(f.su - f.sv + channel / 2, channel) - channel / 2)) * .7
        p.height += 1.5 * (1 - Fabric.ridge(lane, channel * .28)) - 1.2
        p.tone *= 1 - .20 * Fabric.ridge(lane, 1.6)
        p.shade *= 1 - .35 * Fabric.ridge(lane, 2.4)
        dash = Fabric.ridge(lane, .8) * (np.mod(f.sv, 6.) < 3.8)
        p.flat()
        p.blend(Fabric.rgb(thread), .85 * dash)
        p.height += .3 * dash
    elif kind == 'metal':
        Fabric.metal(f, p, hammered=.5)
        return p
    elif kind == 'wood':
        Fabric.wood(f, p)
        return p
    elif kind == 'cord':
        Fabric.cloth(f, p, pitch=1.4, tooth=.08, streak=.1, relief=.2)
    else:
        raise ValueError(f'No recipe for {kind}')
    if 'ferns' in spec and min(panel['size']) / panel.get('weight', 1.) * 10 > 110:
        Fabric.ferns(f, p, seed=panel['order'], **spec['ferns'])
    if 'stripes' in spec:
        # Bands woven in along the length of the cloth, in the swatch's own dye.
        bands = spec['stripes']
        for at in bands['at']:
            band = Fabric.ramp(bands['wide'] / 2 - np.abs(f.u - at), -.004, .004)
            weave = p.tone.copy()
            p.flat()
            p.blend(Fabric.rgb(bands['colour']), .92 * band)
            p.tone *= 1 + (weave - 1) * band
            p.mask[band > .5] = own
    # Free edges are finished; a panel sewn round into a tube has a seam instead.
    size = min(panel['size']) / panel.get('weight', 1.) * 10
    names = [e for e in ('v0', 'v1', 'u0', 'u1', 'rim') if f.has(e)]
    sides = ('u0', 'u1') if f.loop else ()
    finish = spec.get('edge', 'burnish' if kind in HIDE or kind == 'bark' else 'hem')
    for name in names:
        if name in sides or finish is None:
            continue
        if finish == 'hem':
            if size > 26:
                Fabric.hem(f, p, name, thread, rows=spec.get('rows', 1))
            else:
                Fabric.hem(f, p, name, thread, fold=3.5, offset=2.4, length=3.4, gap=1.7, width=1.1)
        elif finish == 'burnish':
            Fabric.burnish(f, p, name, thread if size > 14 else None)
        elif finish == 'bound':
            Fabric.bound(f, p, name, spec['binding'], thread=thread)
        elif finish == 'whip':
            Fabric.burnish(f, p, name, depth=.14)
            if size > 14:
                Fabric.whip(f, p, name, spec.get('binding', '6b4a30'))
        elif finish == 'gilt':
            if size > 40:
                Fabric.gilt(f, p, name, spec.get('binding', 'c9a24c'), width=spec.get('band', 11.))
            else:
                Fabric.hem(f, p, name, spec.get('binding', 'c9a24c'), fold=3.5, offset=2.4, length=3.4, gap=1.7, width=1.1)
        elif finish == 'raw':
            Fabric.fray(f, p, name)
    if sides:
        Fabric.seam(f, p, sides, thread if kind in CLOTH and size > 60 else None, felled=kind == 'canvas')
    if 'vine' in spec and size > 55:
        for name in names:
            if name not in sides:
                Fabric.vine(f, p, name, spec['vine'])
    if window is not None:
        bands = plan.get('chevrons')
        if bands:
            # Three woven gold chevrons, each a hand wide.
            left, bottom, right, top = window
            x = left + f.u * (right - left)
            y = bottom + f.v * (top - bottom)
            for row in bands['rows']:
                stripe = Fabric.ramp(.021 - np.abs(y - row - bands['rise'] * np.abs(x - .5)), -.0015, .0015) * (np.abs(x - .5) < bands['half'])
                weave = .85 + .2 * np.cos(2 * np.pi * (f.x + f.y) / 1.6)
                p.flat()
                p.blend(Fabric.rgb(bands['colour']) * weave[:, :, None], stripe * .96)
                p.height += .35 * stripe
                p.rough += (.42 - p.rough) * stripe
                p.metal += (.6 - p.metal) * stripe
                p.mask[stripe > .5] = (0, 255, 128)
        for art in plan.get('art', ()):
            embroider(f, p, window, art)
    return p


def paint(title, strength=1.):
    meta, flats = Layout.load(title)
    width, height = meta['sheet']
    colour = np.zeros((height, width, 3), np.float32)
    slope = np.zeros((height, width, 2), np.float32)
    matter = np.zeros((height, width, 3), np.float32)        # metal, rough, occlusion
    mask = np.zeros((height, width, 3), np.uint8)
    filled = np.zeros((height, width), bool)
    seed = int.from_bytes(title.encode()[:4].ljust(4, b'.'), 'little')
    measured = SHEETS / (title + '.sky.npz')
    sky = np.load(measured) if measured.exists() else None
    for piece in PIECES:
        mesh = next(Layout.Model(Layout.source(title, piece, meta['code'])).meshes())
        seen = sky[piece or 'Body'] / 255. if sky is not None else None
        for panel in meta['panels']:
            if panel['piece'] != piece:
                continue
            members = flats[panel['id'] + '.v']
            rng = np.random.default_rng([seed, PIECES.index(piece), panel['order']])
            field, (ox, oy) = lay(panel, flats, mesh.position[members].astype(np.float64), meta, rng,
                                  None if seen is None else seen[members])
            spec = Looks.look(title, piece, SWATCHES[panel['swatch']], panel)
            p = dress(field, spec, title, panel)
            # Shade under collars, belts and overlaps. Grime gathers there too.
            open_sky = np.clip(field.extra['sky'], 0, 1)
            p.shade *= .30 + .70 * open_sky ** .8
            p.tone *= 1 - .16 * (1 - open_sky) ** 2
            inside = field.inside
            # Carry the relief past the edge before taking its slope.
            gy, gx = np.gradient(extend(p.height, inside))
            rows, cols = np.nonzero(inside)
            keep = (rows + oy >= 0) & (rows + oy < height) & (cols + ox >= 0) & (cols + ox < width)
            rows, cols = rows[keep], cols[keep]
            at = (rows + oy, cols + ox)
            colour[at] = np.clip(p.colour * p.tone[:, :, None], 0, 1)[rows, cols]
            slope[at] = np.stack([gx, gy], axis=2)[rows, cols] / field.mm * strength
            matter[at] = np.stack([np.clip(p.metal, 0, 1), np.clip(p.rough, .04, 1), np.clip(p.shade, 0, 1)], axis=2)[rows, cols]
            mask[at] = p.mask[rows, cols]
            filled[at] = True
    if 'trims' in meta:
        # Beads, stitches and caps take the plain colour of their own material,
        # item by item. Nothing here is borrowed from another outfit.
        gloss = dict(metal=(.88, .36), wood=(0, .68), wicker=(0, .68), leaf=(0, .62), bark=(0, .42), leather=(0, .52),
                     softhide=(0, .66), suede=(0, .90), cord=(0, .86), satin=(0, .46), velvet=(0, .92))
        for piece in PIECES:
            x0, y0, w, h = Layout.trims(meta, piece)
            for k, name in enumerate(SWATCHES):
                spec = Looks.look(title, piece, name)
                tile = np.s_[y0 + h * (k // 4) // 4:y0 + h * (k // 4 + 1) // 4, x0 + w * (k % 4) // 4:x0 + w * (k % 4 + 1) // 4]
                metal, rough = gloss.get(spec['kind'], (0, .86))
                colour[tile] = Fabric.rgb(spec['colour'])
                slope[tile] = 0
                matter[tile] = (metal, rough, 1.)
                mask[tile] = (Fabric.rgb(spec.get('dye', Looks.CHANNEL[k])) * 255).astype(np.uint8)
                filled[tile] = True
    else:
        # Beads, stitches and caps: a reduced copy of the shared swatches.
        lx, ly, lw, lh = meta['legacy']
        loom = Looks.collection(title)
        old = {key: Image.open(OUT / f'FK_{loom}_{key}.png') for key in ('BM', 'NM', 'PM', 'MSK')}
        small = {key: np.asarray(image.resize((lw, lh), Image.NEAREST if key == 'MSK' else Image.BOX)) for key, image in old.items()}
        box = np.s_[ly:ly + lh, lx:lx + lw]
        colour[box] = small['BM'][:, :, :3] / 255.
        nm = small['NM'].astype(np.float32)
        gx, gy = (128 - nm[:, :, 3]) / 127, (128 - nm[:, :, 1]) / 127
        flat = np.sqrt(np.clip(1 - gx * gx - gy * gy, .05, 1))
        slope[box] = np.stack([gx / flat, gy / flat], axis=2)
        matter[box] = small['PM'][:, :, :3] / 255.
        mask[box] = small['MSK'][:, :, :3]
        filled[box] = True
    # Spread every map into the gutters so reduced mip levels stay clean.
    colour, slope, matter = (flood(m, filled) for m in (colour, slope, matter))
    mask = flood(mask, filled, pick=True)
    scale = 127 / np.sqrt(1 + (slope * slope).sum(2))
    zero = np.zeros((height, width), np.float32)
    maps = {
        'BM': np.dstack([colour * 255, zero + 255]),
        'NM': np.dstack([zero, 128 - slope[:, :, 1] * scale, zero + 255, 128 - slope[:, :, 0] * scale]),
        'PM': np.dstack([matter * 255, zero + 255]),
        'MSK': np.dstack([mask.astype(np.float32), zero + 255]),
    }
    SHEETS.mkdir(parents=True, exist_ok=True)
    for key, data in maps.items():
        Image.fromarray(np.clip(np.rint(data), 0, 255).astype(np.uint8)).save(SHEETS / f'FK_{title}_{key}.png', compress_level=3)
    return filled.mean()


if __name__ == '__main__':
    wanted = [a for a in sys.argv[1:] if not a.startswith('-')] or sorted(p.stem for p in SHEETS.glob('*.json'))
    for title in wanted:
        share = paint(title)
        print(f'{title}: painted', flush=True)
