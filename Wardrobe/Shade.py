"""Measure how much open sky each vertex of an outfit sees. Run inside Blender.

    blender -b --factory-startup --python Wardrobe/Shade.py -- Ferryman Murmur

Each of the four items is measured alone, because they can be worn apart. The
result feeds two things. Panels that see almost nothing are linings and take
less room on the sheet. Everything else gets soft shading under collars, belts
and overlaps in the occlusion channel.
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
world.light_settings.distance = 1.2
blank = bpy.data.materials.new('Blank')

for title in wanted or list(table):
    code = table[title]
    result = {}
    for piece in PIECES:
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete()
        path = source(title, piece, code)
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
