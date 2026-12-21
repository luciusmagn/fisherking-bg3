"""Reframe each reward at collar and belt height in the packed scene."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
sys.path.insert(0,str(Path.cwd()/'Wardrobe'))
from Collections import lines

scene=bpy.context.scene
camera=scene.camera
group=Path(bpy.data.filepath).stem[:-1]
folder=Path.cwd()/'art'/'Tailoring'
folder.mkdir(parents=True,exist_ok=True)
scene.render.resolution_x=1440
scene.render.resolution_y=1560
scene.render.resolution_percentage=100
scene.cycles.samples=12
scene.render.use_persistent_data=True
for obj in scene.objects:
    if obj.type=='MESH' and 'Head_' in obj.name:
        obj.hide_render=True
for title in lines[group]:
    o=next(obj for obj in scene.objects if obj.type=='MESH' and obj.name.startswith('FK_'+title+'_'))
    rig=o.parent
    def joint(name):
        return rig.matrix_world@rig.data.bones[name].head_local
    root=joint('Root_M')
    neck=joint('Neck_M')
    target=root.lerp(neck,.55)
    camera.location=target+Vector((-.38,6,.47))
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=(neck.z-root.z)*1.51
    scene.render.filepath=str(folder/(title+'.png'))
    bpy.ops.render.render(write_still=True)
