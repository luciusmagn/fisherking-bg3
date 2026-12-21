"""Turn round the panels the tailor wound facing in.

    python Wardrobe/Outward.py                  every listed outfit
    python Wardrobe/Outward.py FirstCall WarCry some outfits

The game draws one side of every face. The tailor's own previews draw both, so
a panel wound the wrong way looks right there and is missing in the game. The
brass scales and the horn of the First Call, the gilt shoulder plates of the War
Cry and the buds on the Thorn Guard's bough were all lost this way.

Run this after the tailor and before Shade, Layout and Reweave. Outward.json
lists the panels on the reference fit of each outfit. The same panels are found
on every body and level of detail, and their triangles and normals reversed. A
panel is recognised by its place in the tailor's output and by which way its
cells run, so a second run changes nothing, and a panel corrected in the
tailor's own code is left alone.

The list comes from looking at each reference fit along twenty-six directions
and counting which side of every triangle an outside viewer meets first. The
first command runs in Blender, after Shade has measured the sky:

    blender -b --factory-startup --python Wardrobe/Outward.py -- --watch
    python Wardrobe/Outward.py --decide

Both read freshly tailored models. --decide adds what it finds to the list and
never removes an entry.
"""
import os
# One maths thread per process. The tools run several processes side by side.
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('OMP_NUM_THREADS', '1')
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import Layout
from Layout import OUT, PIECES, SHEETS, SWATCHES, Model, patches, source, titles

LIST = Path(__file__).with_suffix('.json')
STEP = .003          # spacing of the sight lines in metres
NEAR = .025          # a reduced level of a panel lies this close to the full one


def facing(patch, mesh):
    normal = mesh.normal[patch.vertices].astype(np.float64).mean(0)
    return normal / max(float(np.linalg.norm(normal)), 1e-9)


def stores(title, piece, code):
    """The model Divine converts and the single-level copy the previews load."""
    path = source(title, piece, code)
    return path, OUT / path.name


def fits(title, piece):
    folder = OUT / ('equipment' if piece else 'game')
    return sorted(p.stem.split('_', 2)[2] for p in folder.glob(f'FK_{title}{piece}_*.glb'))


def watch(wanted):
    """Count, for every triangle of each reference fit, how often its front or its back is met first."""
    from mathutils.bvhtree import BVHTree
    sights = [d / np.linalg.norm(d) for d in np.array(list(np.ndindex(3, 3, 3)), float) - 1 if d.any()]
    for title in wanted:
        result = {}
        for piece in PIECES:
            mesh = next(Model(source(title, piece, titles()[title])).meshes())
            assert Layout.fresh(mesh), f'{title} is already on its sheet. Watch freshly tailored models.'
            P, F = mesh.position.astype(np.float64), mesh.faces
            tree = BVHTree.FromPolygons(P.tolist(), F.tolist())
            normal = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
            front, back = np.zeros(len(F), np.int32), np.zeros(len(F), np.int32)
            low, high = P.min(0), P.max(0)
            middle = (low + high) / 2
            box = np.array([[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]) - middle
            reach = float(np.linalg.norm(high - low))
            for sight in sights:
                east = np.cross(sight, np.eye(3)[np.abs(sight).argmin()])
                east /= np.linalg.norm(east)
                north = np.cross(sight, east)
                a, b = box @ east, box @ north
                across, up = np.arange(a.min(), a.max() + STEP, STEP), np.arange(b.min(), b.max() + STEP, STEP)
                eye = middle - sight * reach
                grid = (eye + across[:, None, None] * east + up[None, :, None] * north).reshape(-1, 3)
                aim = tuple(sight.tolist())
                met = np.array([-1 if face is None else face for face in (tree.ray_cast(o, aim)[2] for o in grid.tolist())])
                met = met[met >= 0]
                towards = normal[met] @ sight < 0
                np.add.at(front, met[towards], 1)
                np.add.at(back, met[~towards], 1)
            result[(piece or 'Body') + '.front'], result[(piece or 'Body') + '.back'] = front, back
            print(f'WATCHED {title} {piece or "Body"}: fronts met first {int(front.sum())}, backs {int(back.sum())}', flush=True)
        np.savez_compressed(SHEETS / (title + '.seen.npz'), **result)


def joins(mesh, every):
    """Pairs of patches that share an edge: how many shared edges run opposite ways, as on one surface, and how many the same way."""
    P = mesh.position.astype(np.float64)
    _, place = np.unique(np.round(P * 1e4).astype(np.int64), axis=0, return_inverse=True)
    place = place.ravel()
    owner = np.full(len(P), -1)
    for patch in every:
        owner[patch.vertices] = patch.order
    f = mesh.faces
    a, b = np.concatenate([f[:, 0], f[:, 1], f[:, 2]]), np.concatenate([f[:, 1], f[:, 2], f[:, 0]])
    pa, pb, own = place[a], place[b], owner[a]
    keep = pa != pb
    pa, pb, own = pa[keep], pb[keep], own[keep]
    key = np.minimum(pa, pb).astype(np.int64) * (int(place.max()) + 1) + np.maximum(pa, pb)
    forward = pa < pb
    order = np.argsort(key, kind='stable')
    key, own, forward = key[order], own[order], forward[order]
    table = {}
    for group in np.split(np.arange(len(key)), np.flatnonzero(np.diff(key)) + 1):
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                x, y = group[i], group[j]
                if own[x] != own[y]:
                    pair = (int(min(own[x], own[y])), int(max(own[x], own[y])))
                    table.setdefault(pair, [0, 0])[int(forward[x] == forward[y])] += 1
    return table, place, owner


def decide(title, say=print):
    """Panels of the reference fit that an outside viewer mostly meets from behind."""
    from scipy.spatial import cKDTree
    code = titles()[title]
    seen = np.load(SHEETS / (title + '.seen.npz'))
    sky = np.load(SHEETS / (title + '.sky.npz'))
    found = {}
    for piece in PIECES:
        name = piece or 'Body'
        mesh = next(Model(source(title, piece, code)).meshes())
        assert Layout.fresh(mesh), f'{title} is already on its sheet. Decide from freshly tailored models.'
        every = patches(mesh)
        by = {p.order: p for p in every}
        table, place, owner = joins(mesh, every)
        P, N = mesh.position.astype(np.float64), mesh.normal.astype(np.float64)
        size = max(by) + 1
        face_owner = owner[mesh.faces[:, 0]]
        fronts = np.bincount(face_owner, seen[name + '.front'], minlength=size)
        backs = np.bincount(face_owner, seen[name + '.back'], minlength=size)
        behind = sky[name + '.behind'] / 255.
        # Two patches on the same points are the two faces of one flap. Sight
        # lines cannot tell which of them they met.
        spots = {}
        for p in every:
            spots.setdefault(tuple(sorted(set(place[p.vertices].tolist()))), []).append(p.order)
        twins = {order for group in spots.values() if len(group) > 1 for order in group}
        # A leaf or badge with a face and a back a millimetre apart: each covers the other.
        tree = cKDTree(P)
        cover = {}
        for p in every:
            if p.order in twins:
                continue
            distance, near = tree.query(P[p.vertices], k=12, distance_upper_bound=.004)
            votes = {}
            for row, others, vertex in zip(distance, near, p.vertices):
                for d, other in zip(row, others):
                    if np.isfinite(d) and owner[other] >= 0 and owner[other] != p.order and N[other] @ N[vertex] < -.5:
                        votes.setdefault(int(owner[other]), set()).add(int(vertex))
            for other, hits in votes.items():
                if len(hits) >= .6 * len(p.vertices) and by[other].swatch == p.swatch:
                    cover.setdefault(p.order, set()).add(other)
        partner = {a: b for a, others in cover.items() for b in others if a in cover.get(b, ())}
        groups = {}
        for p in every:
            key = (p.swatch, p.n, p.m, tuple(round(x, 2) for x in p.rect), p.cells) if p.grid else ('free', p.order)
            groups.setdefault(key, []).append(p.order)
        chosen = {}
        for orders in groups.values():
            # Sight lines graze both faces of a thin leaf, so pairs are judged by their shape below.
            orders = [order for order in orders if order not in partner]
            if not orders:
                continue
            front, back = fronts[orders].sum(), backs[orders].sum()
            if back < 10 or back <= 2 * front or any(order in twins for order in orders):
                continue
            # The inside of a tunic is met from behind through its neck. In the game the wearer fills it.
            if np.mean([behind[by[order].vertices].mean() for order in orders]) < .05:
                continue
            # A lining continues the surface of its outer panel, which is met from the front.
            lining = any(agree > against and fronts[other] > 2 * backs[other] and fronts[other] > 50
                         for (x, y), (agree, against) in table.items()
                         for mine, other in ((x, y), (y, x)) if mine in orders and other not in orders)
            first = by[orders[0]]
            if lining:
                say(f'   kept {title} {name} {SWATCHES[first.swatch]} {first.n} by {first.m}, {len(orders)}: met from behind {back:.0f} times against {front:.0f}, but it lines a panel met from the front')
                continue
            for order in orders:
                chosen[order] = f'met from behind {back:.0f} times against {front:.0f}'
        # The two faces of a leaf are right when each looks away from the other.
        # Where they look at each other the game still shows one through the
        # other, but each shades the other on the sheet. Beads and threads
        # keep their swatch colour and are left as they are.
        def towards(a, b):
            """How squarely the normals of one face point at the other, from -1 to 1."""
            reach, near = cKDTree(P[by[b].vertices]).query(P[by[a].vertices])
            step = P[by[b].vertices][near] - P[by[a].vertices]
            apart = reach > 1e-6
            return float(((N[by[a].vertices] * step).sum(1)[apart] / reach[apart]).mean()) if apart.any() else 0.

        for a, b in partner.items():
            if a < b and not by[a].trim and not by[b].trim and towards(a, b) > .3 and towards(b, a) > .3:
                chosen[a] = chosen[b] = 'its two faces look at each other'
        # A rim that joins only turned panels turns with them.
        grown = True
        while grown:
            grown = False
            for p in every:
                if p.order in chosen or p.order in twins:
                    continue
                beside = [(other, agree > against) for (x, y), (agree, against) in table.items()
                          for mine, other in ((x, y), (y, x)) if mine == p.order]
                if beside and all(other in chosen and smooth for other, smooth in beside):
                    chosen[p.order] = 'joins turned panels'
                    grown = True
        rows = []
        for order in sorted(chosen):
            p = by[order]
            rows.append(dict(order=order, swatch=SWATCHES[p.swatch], n=p.n, m=p.m, rect=[round(x, 4) for x in p.rect], cells=p.cells,
                             facing=[round(float(x), 3) for x in facing(p, mesh)], area=round(p.area * 1e4, 2), why=chosen[order]))
        if rows:
            found[name] = rows
    return found


def listed():
    return json.loads(LIST.read_text()) if LIST.exists() else {}


def record(table):
    lines = []
    for title, pieces in table.items():
        parts = []
        for name, rows in pieces.items():
            parts.append(f'  {json.dumps(name)}: [\n' + ',\n'.join('   ' + json.dumps(row) for row in rows) + '\n  ]')
        lines.append(f' {json.dumps(title)}: {{\n' + ',\n'.join(parts) + '\n }')
    LIST.write_text('{\n' + ',\n'.join(lines) + '\n}\n')


def inward(patch, mesh, row):
    """Whether a patch is the listed panel and still faces the way the tailor wound it."""
    if SWATCHES[patch.swatch] != row['swatch'] or patch.n != row['n'] or patch.m != row['m']:
        return None
    if max(abs(a - b) for a, b in zip(patch.rect, row['rect'])) > 2e-3:
        return None
    if patch.grid:
        return patch.cells == row['cells']
    return bool(facing(patch, mesh) @ np.array(row['facing']) > 0)


def kin(patch, mesh, full):
    """The full-detail panel a reduced patch was cut from: same cloth, same part of the swatch, same place."""
    best, gap = None, NEAR
    way = patch.cells
    for other in full:
        if other['swatch'] != patch.swatch:
            continue
        if way is not None and other['cells'] is not None:
            if way != other['cells'] or max(abs(a - b) for a, b in zip(patch.rect, other['rect'])) > .02:
                continue
        else:
            a, b = patch.rect, other['rect']
            if a[0] < b[0] - .09 or a[1] < b[1] - .09 or a[2] > b[2] + .09 or a[3] > b[3] + .09:
                continue
            if facing(patch, mesh) @ other['facing'] <= 0:
                continue
        distance = float(np.linalg.norm(patch.centre - other['centre']))
        if distance < gap:
            best, gap = other, distance
    return best


def turn(mesh, chosen):
    """Reverse the triangles and normals of the chosen vertices in place."""
    rows = chosen[mesh.faces[:, 0]]
    mesh.corners[rows] = mesh.corners[rows][:, ::-1]
    mesh.faces[rows] = mesh.faces[rows][:, ::-1]
    mesh.normal[chosen] = -mesh.normal[chosen]


def outward(job):
    """Turn the listed panels of one model on every level of detail. Returns counts per level."""
    title, piece, code, rows = job
    path, single = stores(title, piece, code)
    model = Model(path)
    meshes = list(model.meshes())
    if not Layout.fresh(meshes[0]):
        return job[:3], None
    first = meshes[0]
    every = patches(first)
    by = {p.order: p for p in every}
    full, turned = [], set()
    for p in every:
        full.append(dict(order=p.order, swatch=p.swatch, rect=p.rect, cells=p.cells, centre=p.centre, facing=facing(p, first)))
    missing = 0
    for row in rows:
        patch = by.get(row['order'])
        state = inward(patch, first, row) if patch is not None else None
        if state is None:
            missing += 1
        elif state:
            turned.add(row['order'])
    counts = []
    masks = []
    for mesh in meshes:
        chosen = np.zeros(len(mesh.position), bool)
        if mesh is first:
            for order in turned:
                chosen[by[order].vertices] = True
            counts.append(len(turned))
        else:
            count = 0
            for patch in patches(mesh):
                origin = kin(patch, mesh, full)
                if origin is not None and origin['order'] in turned:
                    chosen[patch.vertices] = True
                    count += 1
            counts.append(count)
        masks.append(chosen)
    for mesh, chosen in zip(meshes, masks):
        if chosen.any():
            turn(mesh, chosen)
    if any(mask.any() for mask in masks):
        model.save()
    # The preview copy holds the full-detail mesh alone, vertex for vertex.
    copy = Model(single)
    alone = next(copy.meshes())
    assert np.array_equal(alone.position, first.position), single.name
    if Layout.fresh(alone) and not np.array_equal(alone.corners, first.corners):
        alone.corners[:] = first.corners
        alone.normal[:] = first.normal
        copy.save()
    return job[:3], (counts, missing)


if __name__ == '__main__':
    arguments = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    names = [a for a in arguments if not a.startswith('-')]
    if '--watch' in arguments:
        watch(names or list(titles()))
    elif '--decide' in arguments:
        table = listed()
        for title in names or list(titles()):
            for name, rows in decide(title).items():
                known = {row['order'] for row in table.get(title, {}).get(name, [])}
                fresh = [row for row in rows if row['order'] not in known]
                if fresh:
                    table.setdefault(title, {})[name] = sorted(table.get(title, {}).get(name, []) + fresh, key=lambda row: row['order'])
                    print(f'{title} {name}: {len(fresh)} panels to turn, {sum(row["area"] for row in fresh):.0f} square centimetres')
        record(table)
    else:
        from concurrent.futures import ProcessPoolExecutor
        table = listed()
        jobs = [(title, '' if name == 'Body' else name, code, rows)
                for title in names or list(table) for name, rows in table.get(title, {}).items()
                for code in fits(title, '' if name == 'Body' else name)]
        done = skipped = 0
        with ProcessPoolExecutor(int(os.environ.get('FISHERKING_JOBS', 6))) as pool:
            for (title, piece, code), outcome in pool.map(outward, jobs, chunksize=2):
                if outcome is None:
                    skipped += 1
                    continue
                counts, missing = outcome
                done += bool(sum(counts))
                if missing:
                    print(f'  {title}{piece} {code}: {missing} listed panels are not where the list expects them')
                if code == titles()[title]:
                    print(f'  {title} {piece or "Body"}: turned ' + ', '.join(f'{count} at level {level}' for level, count in enumerate(counts)))
        print(f'Turned panels in {done} of {len(jobs)} models.' + (f' {skipped} are already on their sheets and were left alone.' if skipped else ''))
