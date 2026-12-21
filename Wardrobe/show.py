"""Blender preview of our new garments only. No base game models in the render."""
import bpy,sys,math,os
from pathlib import Path
from mathutils import Vector
p=Path.cwd()
sys.path.insert(0,str(p/'Wardrobe'))
from Collections import lines,collection,mannequin
line=next((k for k in lines if '--'+k in sys.argv),None)
noble='--Noble' in sys.argv
prefix='Noble' if noble else line or 'Set'
assets=p/'tools/armour/out'
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=6
scene.cycles.max_bounces=3
scene.cycles.use_denoising=True
if 'OPTIX' in sys.argv:
    settings=bpy.context.preferences.addons['cycles'].preferences
    settings.compute_device_type='OPTIX'
    settings.refresh_devices()
    if any(d.type=='OPTIX' for d in settings.devices):
        for dev in settings.devices:dev.use=(dev.type=='OPTIX')
        scene.cycles.device='GPU'
        scene.cycles.denoiser='OPTIX'
        scene.cycles.denoising_use_gpu=True
        scene.render.use_persistent_data=True
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.24,.26,.32,1)
icon='--icons' in sys.argv
sets='--sets' in sys.argv
if sets and not icon:
    scene.cycles.samples=9
scene.render.film_transparent=icon
scene.render.resolution_x=512 if icon else 3200
scene.render.resolution_y=512 if icon else 1120 if sets else 760
# Each outfit is painted on its own sheet. Wardrobe/Sheet.py writes the PNG maps.
looms={}
def loom(title):
 if title in looms:return looms[title]
 m=looms[title]=bpy.data.materials.new('Sheet of '+title)
 m.use_nodes=True;nt=m.node_tree;link=nt.links.new
 shader=nt.nodes.get('Principled BSDF')
 def tex(name):
  t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(assets/'sheets'/('FK_'+title+'_'+name+'.png')))
  if name!='BM':t.image.colorspace_settings.name='Non-Color'
  return t
 link(tex('BM').outputs[0],shader.inputs[0])
 # Decode the packed channels of the game's normal map for the cloth preview.
 # Alpha holds the horizontal slope. Green holds the vertical slope with
 # down positive, the opposite of what Blender expects.
 nm=tex('NM')
 ny=nt.nodes.new('ShaderNodeSeparateColor')
 link(nm.outputs[0],ny.inputs[0])
 up=nt.nodes.new('ShaderNodeMath');up.operation='SUBTRACT';up.inputs[0].default_value=1
 link(ny.outputs[1],up.inputs[1])
 xyz=nt.nodes.new('ShaderNodeCombineColor')
 link(nm.outputs[1],xyz.inputs[0])
 link(up.outputs[0],xyz.inputs[1])
 xyz.inputs[2].default_value=1
 normal=nt.nodes.new('ShaderNodeNormalMap')
 normal.inputs['Strength'].default_value=1
 link(xyz.outputs[0],normal.inputs['Color'])
 link(normal.outputs[0],shader.inputs['Normal'])
 sep=nt.nodes.new('ShaderNodeSeparateColor')
 link(tex('PM').outputs[0],sep.inputs[0])
 link(sep.outputs[0],shader.inputs['Metallic'])
 link(sep.outputs[1],shader.inputs['Roughness'])
 return m
def point(o,target):
 o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(position,energy,size,color):
 bpy.ops.object.light_add(type='AREA',location=position);o=bpy.context.object
 o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.data.color=color
 point(o,(0,0,1.27))
lamp((1.5,3.8,5),415,4,(1,.84,.69))
lamp((-3,2,2.1),180,4,(.74,.81,1))
lamp((1,-1.7,3.3),360,3,(1,.93,.8))
bpy.ops.object.camera_add(location=(0,8,1.46))
camera=scene.camera=bpy.context.object
camera.data.type='ORTHO'
point(camera,(0,0,1.275))
camera.data.ortho_scale=1.58 if icon else 7.24
things=[]
models=zip(['Ferryman','Murmur','Ranks','Coppicer','Watch'],['HUM_M','HUM_F','HUM_MS','HUM_M','HUM_F'])
if line:models=[(t,mannequin.get(t,mannequin[collection[t][0]])) for t in lines[line]]
if noble:
    models=[('TatteredNoble',sys.argv[sys.argv.index('--fit')+1] if '--fit' in sys.argv else 'HUM_M')]
    if not icon:
        scene.render.resolution_x=1810
        scene.render.resolution_y=2360
        camera.data.ortho_scale=2.155
        camera.location.z=1.27
        lamp((-1.8,-2,2.4),225,1.3,(.86,.91,1))
        if '--detail' in sys.argv:
            camera.location.z=1.835
            camera.data.ortho_scale=1.01
            scene.render.resolution_x=1800
            scene.render.resolution_y=1700
            prefix='NobleDetail'
        point(camera,(0,0,camera.location.z))
        scene.cycles.samples=32
oak='--oak' in sys.argv
if oak:
    models=[('ThornGuard','HUM_M')]
    prefix='ThornGuard'
    scene.render.resolution_x=1400
    scene.render.resolution_y=1880
    camera.location.z=1.135
    camera.data.ortho_scale=1.6
    point(camera,(0,0,1.135))
    scene.cycles.samples=32
    lamp((-2.5,-1,2.4),165,1.2,(1,.91,.74))
for i,(title,code) in enumerate(models):
 if '--male' in sys.argv:code='HUM_M'
 pieces=['Boots','Head'] if sets and icon else ['','Legs','Boots','Head'] if sets else ['']
 if noble and icon:
    pieces=['','Head','Boots']
    scene.cycles.samples=24
 if line and icon and '--body' in sys.argv:pieces=['']
 if line and icon and '--boots' in sys.argv:pieces=['Boots']
 for piece in pieces:
    file=assets/f'FK_{title}{piece}_{code}.glb'
    if '--draft' in sys.argv and '--isolate' in sys.argv and not piece:
        file=assets/'sketch'/file.name
    bpy.ops.import_scene.gltf(filepath=str(file))
    o,=[f for f in bpy.context.selected_objects if f.type=='MESH' and f.name.startswith('FK_')]
    o.data.materials.clear();o.data.materials.append(loom(title))
    rig=o.parent
    for f in scene.objects:
        if f.type=='MESH' and not f.name.startswith('FK_'):f.hide_render=True
    bounds=[o.matrix_world@Vector(v) for v in o.bound_box]
    z=(max(v.z for v in bounds)+min(v.z for v in bounds))*.5
    rig.location.x=0 if icon or noble or oak else (2-i)*1.45
    rig.location.z=.26 if sets and not icon else 1.275-z
    # Leave room for the tall, swept crest above the strong male mannequin.
    if line=='War' and sets and not icon:rig.location.z-=.122
    rig.scale.x*=-1
    rig.rotation_mode='XYZ'
    rig.rotation_euler.z=math.pi-.18 if noble and '--rear' in sys.argv else math.pi if '--rear' in sys.argv else -.51 if icon else -.17 if sets else 0
    if oak:rig.rotation_euler.z=math.pi-.28
    if noble and '--side' in sys.argv:rig.rotation_euler.z=-1.42
    if icon:
        if piece=='Head':camera.location.z=3.64
        elif piece=='Boots':camera.location.z=2.86
        else:camera.location.z=1.46
        point(camera,(0,0,1.275))
        bpy.context.view_layer.update()
        inv=camera.matrix_world.inverted()
        verts=[inv @ (o.matrix_world @ v.co) for v in o.data.vertices]
        lo=[min(v[i] for v in verts) for i in range(2)]
        hi=[max(v[i] for v in verts) for i in range(2)]
        camera.location+=camera.matrix_world.to_quaternion() @ Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,0))
        camera.data.ortho_scale=max(hi[i]-lo[i] for i in range(2))*1.15
        scene.render.filepath=str(assets/(title+piece+'.png'))
        bpy.ops.render.render(write_still=True)
        camera.location.x=0;camera.location.y=8
        o.hide_render=True
    things.append(o)
if not icon:
 if '--draft' in sys.argv:
    scene.cycles.samples=3
    if '--above' in sys.argv:
        camera.location.z=5.8
        point(camera,(0,0,1.365))
        scene.render.resolution_y=905
        if hasattr(scene.render,'use_backface_culling'):scene.render.use_backface_culling=True
        for m in looms.values():
            nt=m.node_tree;link=nt.links.new
            transparent=nt.nodes.new('ShaderNodeBsdfTransparent')
            back=nt.nodes.new('ShaderNodeNewGeometry')
            mix=nt.nodes.new('ShaderNodeMixShader')
            link(back.outputs['Backfacing'],mix.inputs[0])
            link(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
            link(transparent.outputs[0],mix.inputs[2])
            link(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
    scene.render.resolution_percentage=49 if noble else 65
    if noble and '--rear' in sys.argv:prefix+='Rear'
    if noble and '--side' in sys.argv:prefix+='Side'
    scene.render.filepath=str(assets/(prefix+('-above.png' if '--above' in sys.argv else '-fitting.png')))
    bpy.ops.render.render(write_still=True)
    sys.exit(0)
 scene.render.filepath=str(assets/((prefix+'-' if sets else '')+('back.png' if '--rear' in sys.argv else 'front.png')))
 bpy.ops.render.render(write_still=True)
 bpy.ops.file.pack_all()
 # Pass --stills to render without saving the scene, for instance from a
 # Blender newer than the project's, whose files the older one cannot open.
 if '--rear' not in sys.argv and '--detail' not in sys.argv and '--stills' not in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=str(assets/(prefix+'s.blend' if sets else 'Court.blend')))
