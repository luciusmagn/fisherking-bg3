"""Look for skin the game will not draw showing inside an open neckline.

An outfit with an open neck leaves part of the chest bare (see Masks.py). The
rest of the torso is hidden, and the game draws nothing where it was. Every
hidden vertex near the opening must therefore have cloth before or just
behind it from wherever it could be seen: straight out from the skin and from
well to each side. Skin the game does draw, and the neck, also fill the view.

    python Wardrobe/CheckNeck.py Hedgewalker [more titles]
"""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import json
import sys
from math import sin, cos, pi, radians
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from model import cache, refs, paths, Shape, Rig
from Collections import collection
from Drape import SLOT, slots

SLOTS = (0, 2, 4, 6, 7)


def normals(points, faces):
    cross = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
    out = np.zeros_like(points)
    for k in range(3):
        np.add.at(out, faces[:, k], cross)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)


def inspect(file, level, bare, body=None):
    """Count the hidden vertices round the opening that some line of sight reaches."""
    code = file.stem[3:].split('_', 1)[1]
    b = body or Shape(Rig(refs / (code + '.glb')))
    skin = b.r.pos.astype(float)
    value = slots(b)
    chest = np.isin(value, list(SLOT.values()))
    shown = np.isin(value, [SLOT[name] for name in bare])
    out = normals(skin, np.asarray(b.r.faces))
    middle = skin[chest].mean(0)
    if ((skin[chest] - middle) * out[chest])[:, [0, 2]].sum() < 0:
        out = -out
    reach = .07 * b.sc
    far, _ = cKDTree(skin[shown]).query(skin)
    watch = np.flatnonzero(chest & ~shown & (far < reach))
    mesh = Rig(file, SLOTS[level])
    points = mesh.pos.astype(float)
    faces = np.asarray(mesh.faces)
    tris = points[faces]
    # Skin the game does draw also stands in the way: the bare part of the
    # chest, the shoulders, and the neck, which belongs to the head.
    drawn = skin[np.asarray(b.r.faces)]
    drawn = drawn[~(chest & ~shown)[np.asarray(b.r.faces)].any(axis=1)]
    solid = [drawn]
    for head in sorted(Path('tools/armour/measure').glob(code + '_NKD_Head*.glb'))[:1]:
        other = Rig(head)
        solid.append(other.pos.astype(float)[np.asarray(other.faces)])
    solid = np.vstack(solid)
    cloth = len(tris)
    tris = np.vstack([tris, solid])
    either_all = np.arange(len(tris)) >= cloth
    # Only a triangle the line of sight passes close to can lie on it.
    middle = tris.mean(1)
    size = np.linalg.norm(tris - middle[:, None], axis=2).max(1) + 1e-4
    # A line of sight may cross the whole hidden body before it meets cloth.
    far_ = 3.
    exposed, worst = 0, None
    for i in watch:
        n = out[i]
        side = np.cross(n, [0, 1, 0])
        side = side / max(np.linalg.norm(side), 1e-9)
        up = np.cross(side, n)
        seen = False
        origin = skin[i] + n * .0008
        rel = middle - origin
        apart = (rel * rel).sum(1)
        for turn in (None, 0, 1, 2, 3):
            way = n if turn is None else n * cos(radians(48)) + (side * cos(turn * pi / 2) + up * sin(turn * pi / 2)) * sin(radians(48))
            if way[1] < -.75:
                # Seen only from underneath, from inside the skirts.
                continue
            along = rel @ way
            pick = np.flatnonzero((apart - along * along < size * size) & (along > -.03 * b.sc - size) & (along < far_ + size))
            if not len(pick):
                seen = True
                break
            local = tris[pick]
            a, ab, ac = local[:, 0], local[:, 1] - local[:, 0], local[:, 2] - local[:, 0]
            h = np.cross(way, ac)
            det = (ab * h).sum(1)
            good = abs(det) > 1e-14
            inv = np.where(good, 1. / np.where(good, det, 1.), 0.)
            s = origin - a
            u = (s * h).sum(1) * inv
            q = np.cross(s, ab)
            v = (q @ way) * inv
            t = (ac * q).sum(1) * inv
            # Cloth lying just inside where the hidden skin was still fills the view.
            # The coarser copies lie deeper where the body swells between their corners.
            reach = np.where(either_all[pick], 1e-4, -(.025 + .013 * level) * b.sc)
            hit = good & (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1 + 1e-5) & (t > reach) & (t < far_) & (either_all[pick] | (np.cross(ab, ac) @ way > 0))
            if not hit.any():
                seen = True
                break
            if turn is None:
                # Where the body swells out through a coarse copy of the cloth, the hidden
                # skin stands a little outside it. None of that skin is drawn. What matters
                # there is whether the cloth can be looked under, so look out from just
                # beneath the cloth instead of from the skin.
                met = t[hit & ~either_all[pick]]
                if len(met):
                    nearest = float(met[np.argmin(abs(met))])
                    if nearest < 0:
                        origin = skin[i] + n * (nearest - .002)
                        rel = middle - origin
                        apart = (rel * rel).sum(1)
        if seen:
            exposed += 1
            if worst is None or far[i] < far[worst]:
                worst = i
    report = dict(name=file.stem, level=level, watched=int(len(watch)), exposed=exposed)
    if worst is not None:
        report['where'] = [round(float(x), 3) for x in skin[worst]]
        report['height'] = round(float((skin[worst, 1] - b.y) / b.h), 3)
    return report


if __name__ == '__main__':
    import Masks
    titles = [a for a in sys.argv[1:] if not a.startswith('-')] or list(Masks.bare)
    rows = []
    for title in titles:
        if title not in Masks.bare:
            continue
        for f in sorted(refs.glob('*.glb')):
            b = Shape(Rig(f))
            for level in range(5):
                rows.append(inspect(cache / 'game' / f'FK_{title}_{f.stem}.glb', level, Masks.bare[title], b))
        mine = [r for r in rows if r['name'].startswith(f'FK_{title}_')]
        print(title, len(mine), 'necklines,', sum(r['exposed'] > 0 for r in mine), 'show hidden skin', flush=True)
    bad = [r for r in rows if r['exposed']]
    for r in bad[:20]:
        print('  ', r)
    assert not bad, len(bad)
