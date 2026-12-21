"""Exercise the local toolchain with synthetic geometry and constant texels only."""
import bpy, sys, os, struct, subprocess
from mathutils import Vector
from pathlib import Path
p=Path(__file__).parent
tmp=p/'smoke'
tmp.mkdir(exist_ok=True)
prefs=bpy.context.preferences.addons['io_scene_dos2de'].preferences
assert Path(prefs.lslib_path).is_file()
mode=sys.argv[-1] if '--' in sys.argv else 'gltf'
assert mode in ('collada','gltf')
out=tmp/(mode+'.gr2')
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.object.armature_add()
arm=bpy.context.object
arm.name="FK_Test_Rig"
arm.data.bones[0].name='Spine_Test'
bpy.ops.object.mode_set(mode='EDIT')
bone=arm.data.edit_bones.new('Neck_Test')
bone.head=(0,0,1)
bone.tail=(0,0,2)
bone.parent=arm.data.edit_bones['Spine_Test']
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.mesh.primitive_cube_add(size=1)
obj=bpy.context.object
obj.name="FK_Test_Mesh"
obj.data.name=obj.name
for v in obj.data.vertices:
    v.co.z+=1
    v.co.x*=0.25
    v.co.y*=0.5
obj.parent=arm
skin=obj.modifiers.new(name='Armature',type='ARMATURE')
skin.object=arm
lo=obj.vertex_groups.new(name="Spine_Test")
hi=obj.vertex_groups.new(name="Neck_Test")
for v in obj.data.vertices:
    w=0.25 if v.co.z<1 else 0.75
    hi.add([v.index],w,'REPLACE')
    lo.add([v.index],1-w,'REPLACE')
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.update()
exp=getattr(bpy.ops.export_scene,'dos2de_'+mode)
imp=getattr(bpy.ops.import_scene,'dos2de_'+mode)
assert exp(filepath=str(out))=={'FINISHED'}
assert out.stat().st_size>100
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
assert imp(filepath=str(out),directory=str(tmp)+os.sep,files=[{'name':out.name}])=={'FINISHED'}
print([(o.name,o.type,len(o.data.vertices) if o.type=='MESH' else 0, o.parent and o.parent.name) for o in bpy.context.scene.objects])
new,=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith("FK_Test_Mesh")]
rig,=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
bpy.context.view_layer.update()
dims=tuple(round(x,3) for x in new.dimensions)
print('Mesh',new.name,dims, len(new.data.vertices),len(new.data.uv_layers),list(rig.data.bones.keys()),list(new.vertex_groups.keys()))
assert sorted(dims)==[.25,.5,1.0]
pts=[new.matrix_world @ Vector(x) for x in new.bound_box]
bounds=tuple((round(min(x[i] for x in pts),4),round(max(x[i] for x in pts),4)) for i in range(3))
print("World bounds",bounds)
assert bounds==((-.125,.125),(-.25,.25),(.5,1.5))
assert len(new.data.uv_layers)>0 and len(new.data.vertices)>=8
assert set(['Neck_Test','Spine_Test'])<=set(rig.data.bones.keys())
assert any(m.type=='ARMATURE' and m.object==rig for m in new.modifiers)
for v in new.data.vertices:
    assert len(v.groups)==2 and all(abs(x-y)<0.01 for x,y in zip(sorted(g.weight for g in v.groups),[.25,.75]))
    expected=.25 if (new.matrix_world @ v.co).z<1 else .75
    assert abs(new.vertex_groups['Neck_Test'].weight(v.index)-expected)<.01
print('Round trip OK',mode,out.stat().st_size)
img=bpy.data.images.new('Test',width=16,height=16)
img.generated_color=(0.2,0.5,0.7,1.0)
img.filepath_raw=str(tmp/'sample.png')
img.file_format='PNG'
img.save()
for fmt,code in [('BC7_UNORM_SRGB',99),('BC5_UNORM',83)]:
    folder=tmp/fmt
    folder.mkdir(exist_ok=True)
    subprocess.run([str(p/'texconv.exe'),'-y','-dx10','-f',fmt,'-o',str(folder),str(tmp/'sample.png')],check=True)
    buf=(folder/'sample.dds').read_bytes()
    assert buf[:4]==b'DDS ' and struct.unpack_from('<I',buf,128)[0]==code and struct.unpack_from('<I',buf,28)[0]==5
    print('Texture OK',fmt,'5 mips')

