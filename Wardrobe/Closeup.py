"""Close-ups of the actual game fittings from the packed Blender outfits."""
import bpy
import sys
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene
camera=scene.camera
folder=Path.cwd()/'art'/'Tailoring'
folder.mkdir(exist_ok=True,parents=True)
scene.render.resolution_x=1440
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.cycles.samples=21
scene.render.use_persistent_data=True
def shoot(label,center,normal,width):
    camera.location=center+normal.normalized()*5
    camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=width
    scene.render.filepath=str(folder/(label+'.png'))
    bpy.ops.render.render(write_still=True)
def get(name):
    return next(o for o in scene.objects if o.type=='MESH' and o.name.startswith('FK_'+name+'_'))
for garment in ['Ferryman','Murmur','Watch','Coppicer','Ranks']:
    cloth=get(garment)
    data=cloth.data
    # Find the dedicated embroidered thread patch. The seal threads keep their
    # place on the shared swatches, which sit at quarter size in the top left
    # corner of the outfit's sheet.
    coords=[cloth.matrix_world@data.vertices[f.vertex_index].co for f,uv in zip(data.loops,data.uv_layers[0].data)
            if 3.69<16*uv.uv.x<3.86 and .38<16*uv.uv.y-12<.51]
    if not coords:raise RuntimeError('Cannot find royal seal')
    center=sum(coords,Vector())/len(coords)
    shoot(garment+'-seal',center,Vector((-.58,1,.25)),.166)
for garment,label,view,width in [('MurmurHead','Veil',(.48,1,.15),.289),('CoppicerHead','Wreath',(-.34,1,.42),.289),('FerrymanHead','Reeds',(-.26,1,.23),.265)]:
    obj=get(garment)
    center=sum((obj.matrix_world@Vector(v) for v in obj.bound_box),Vector())/8
    for other in scene.objects:
        if other.type=='MESH':other.hide_render=other!=obj
    shoot(label,center,Vector(view),width)
