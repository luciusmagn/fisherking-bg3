"""Blender-only visual check of the four reduced models for each complete set."""
import bpy
import math
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene
assets=Path.cwd()/'tools/armour/out'
garments=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('FK_')]
assert len(garments)==20
assert sum(len(o.data.polygons) for o in garments)>500000
assert len([i for i in bpy.data.images if i.packed_file])>=3
print('Packed full-scene check passed',flush=True)
rows=[garments]
for k in range(1,5):rows.append([])
for o in garments:
    stem=o.name.removesuffix('_Mesh')
    folder='equipment' if (assets/'equipment'/(stem+'.glb')).exists() else 'game'
    bpy.ops.import_scene.gltf(filepath=str(assets/folder/(stem+'.glb')))
    for f in bpy.context.selected_objects:
        if f.type!='MESH':continue
        f.hide_render=True
        if not f.name.startswith(stem+'_Mesh_LOD'):continue
        level=int(f.name.split('_LOD')[-1][0])
        f.parent.matrix_world=o.parent.matrix_world.copy()
        f.data.materials.clear()
        f.data.materials.append(o.data.materials[0])
        rows[level].append(f)
scene.cycles.samples=6
scene.render.resolution_percentage=100
for i,row in enumerate(rows):
    assert len(row)==20,(i,[o.name for o in row])
    for f in row:f.hide_render=i==0
    if i==0:continue
    scene.render.resolution_x=1760 if i==1 else 1120
    scene.render.resolution_y=620 if i==1 else 395
    scene.render.filepath=str(assets/f'Range{i}.png')
    bpy.ops.render.render(write_still=True)
    for f in row:f.hide_render=True
