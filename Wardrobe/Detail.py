"""Render close views from the packed front preview. Run with Blender in background mode."""
from pathlib import Path
import bpy
from mathutils import Vector

scene=bpy.context.scene
camera=scene.camera
scene.render.resolution_x=1600
scene.render.resolution_y=1600
scene.cycles.samples=14
scene.render.resolution_percentage=100
folder=Path.cwd()/'art'/'Tailoring'
folder.mkdir(parents=True,exist_ok=True)
# Aim at details in the original five-person arrangement. Blender world X
# points to the viewer's left. Use the same materials, lighting and rig as the overview.
shots=[
    ('Ferryman',-.041,.075,-.25,.515),
    ('Murmur',-.015,.067,-.23,.514),
    ('Ranks',-.108,.121,-.44,.658),
    ('Coppicer',-.039,.006,-.23,.638),
    ('Watch',.009,.064,-.15,.632),
]
for i,(name,dx,dz,angle,scale) in enumerate(shots):
    cloth=next(o for o in scene.objects if o.type=='MESH' and o.name.startswith('FK_'+name+'_'))
    target=Vector((cloth.parent.location.x+dx,0,1.275+dz))
    camera.location=target+Vector((angle*7,7,.16))
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=scale
    scene.render.filepath=str(folder/(name+'.png'))
    bpy.ops.render.render(write_still=True)
