"""Measure how much open sky each vertex of an outfit sees. Run inside Blender.

    blender -b --factory-startup --python Wardrobe/Shade.py -- Ferryman Murmur
    blender -b --factory-startup --python Wardrobe/Shade.py -- --behind Ferryman

Each of the four items is measured alone, because they can be worn apart. The
result feeds two things. Panels that see almost nothing are linings and take
less room on the sheet. Everything else gets soft shading under collars, belts
and overlaps in the occlusion channel.

The sky behind each vertex is measured as well. The game draws one side of
every face. A panel that sees nothing in front and open sky behind was wound
facing in, and Layout turns it round. With --behind only that second
measurement is taken and the first is kept as it stands.
"""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from Layout import PIECES, SHEETS, Model, source, titles

wanted = [a for a in sys.argv[sys.argv.index('--') + 1:] if not a.startswith('-')] if '--' in sys.argv else []
table = titles()
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 96
scene.render.bake.target = 'VERTEX_COLORS'
world = scene.world or bpy.data.worlds.new('World')
scene.world = world
REACH = 1.2
world.light_settings.distance = REACH
blank = bpy.data.materials.new('Blank')
RAYS = 96


def behind(mesh):
    """Open sky on the far side of each vertex, from rays against the item itself."""
    from mathutils.bvhtree import BVHTree
    P = mesh.position.astype(np.float64)
    N = mesh.normal.astype(np.float64)
    tree = BVHTree.FromPolygons(P.tolist(), mesh.faces.tolist())
    # A fixed spiral of directions, denser towards the pole like diffuse light.
    k = np.arange(RAYS) + .5
    r, a = np.sqrt(k / RAYS), k * 2.399963229728653
    spiral = np.column_stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)])
    pole = -N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    spare = np.eye(3)[np.abs(pole).argmin(axis=1)]
    east = np.cross(pole, spare)
    east /= np.maximum(np.linalg.norm(east, axis=1, keepdims=True), 1e-12)
    north = np.cross(pole, east)
    start = P + pole * 1e-4
    seen = np.zeros(len(P), np.float32)
    for first in range(0, len(P), 2048):
        rows = slice(first, first + 2048)
        aim = (spiral[None, :, 0, None] * east[rows, None] + spiral[None, :, 1, None] * north[rows, None]
               + spiral[None, :, 2, None] * pole[rows, None])
        for offset, (origin, directions) in enumerate(zip(start[rows].tolist(), aim.tolist())):
            seen[first + offset] = sum(tree.ray_cast(origin, d, REACH)[0] is None for d in directions) / RAYS
    return seen


for title in wanted or list(table):
    code = table[title]
    result = {}
    kept = SHEETS / (title + '.sky.npz')
    if '--behind' in sys.argv:
        with np.load(kept) as old:
            result = {key: old[key] for key in old.files}
    for piece in PIECES:
        path = source(title, piece, code)
        far = behind(next(Model(path).meshes()))
        result[(piece or 'Body') + '.behind'] = np.clip(np.rint(far * 255), 0, 255).astype(np.uint8)
        print(f'BEHIND {title} {piece or "Body"} {len(far)} vertices, mean {far.mean():.3f}', flush=True)
        if '--behind' in sys.argv:
            continue
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
        target = None
        for thing in list(bpy.data.objects):
            keep = thing.type == 'MESH' and thing.name.startswith('FK_') and '_LOD' not in thing.name and '_Cloth' not in thing.name
            if keep:
                target = thing
            elif thing.type == 'MESH':
                bpy.data.objects.remove(thing, do_unlink=True)
        mesh = target.data
        mesh.materials.clear()
        mesh.materials.append(blank)
        layer = mesh.color_attributes.new('sky', 'FLOAT_COLOR', 'POINT')
        mesh.color_attributes.active_color = layer
        bpy.ops.object.select_all(action='DESELECT')
        target.select_set(True)
        bpy.context.view_layer.objects.active = target
        bpy.ops.object.bake(type='AO')
        seen = np.zeros(len(mesh.vertices) * 4, np.float32)
        layer.data.foreach_get('color', seen)
        seen = seen.reshape(-1, 4)[:, 0]
        # The importer keeps one vertex per exported vertex. Check, then match by position if it did not.
        reference = next(Model(path).meshes()).position.astype(np.float64)
        if len(seen) != len(reference):
            from mathutils.kdtree import KDTree
            tree = KDTree(len(mesh.vertices))
            for index, vertex in enumerate(mesh.vertices):
                tree.insert(vertex.co, index)
            tree.balance()
            # Blender is Z up; the exported model is Y up.
            seen = np.array([seen[tree.find((x, -z, y))[1]] for x, y, z in reference.tolist()], np.float32)
        result[piece or 'Body'] = np.clip(np.rint(seen * 255), 0, 255).astype(np.uint8)
        print(f'SKY {title} {piece or "Body"} {len(seen)} vertices, mean {seen.mean():.3f}', flush=True)
    SHEETS.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(SHEETS / (title + '.sky.npz'), **result)
