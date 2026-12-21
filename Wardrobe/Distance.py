"""Combine original fittings and graded simulation surfaces into a single runtime model."""
import json,struct,copy
import numpy as np
from math import pi

distances=(7.5,13.,25.,41.,0.)
def proxy(garment,level):
    if hasattr(garment,'drivers'):
        from Drape import proxy as driven
        return driven(garment,level)
    if hasattr(garment,'cloth_proxy'):return garment.cloth_proxy(level)
    p=garment.path
    body=garment.b
    obj=type(garment)(body,p,garment.code,level)
    bottom={'Warden':-.39,'Enthraller':-.222,'Wayfarer':-.246,'Ruler':-.29,'May':-.31}[p]
    off={'Warden':.013,'Enthraller':.007,'Wayfarer':.006,'Ruler':.003,'May':.006}[p]
    # Two black rings at the belt hold the skirt in place. The cloth is
    # least constrained at the hem. The side seam is welded to form a loop.
    n,m=(32,26,20)[level],(8,7,6)[level]
    mask=[]
    for j in range(m+1):
        t=bottom+(.16-bottom)*j/m
        for i in range(n):
            obj.p.append(body.point(-pi+i*2*pi/n,t,off))
            obj.uv.append((.1+.36*i/n,.42-.32*j/m))
            mask.append(round(147*max(0,(m-1-j)/(m-1))**1.35))
            if j<m:
                a=j*n+i;b=j*n+(i+1)%n
                obj.f.extend([(a,a+n,b),(b,a+n,b+n)])
    if p=='Enthraller':
        # A separate, narrow hanging flap. Never drive the high collar.
        n,m=4,10
        obj.grid(n,m,lambda u,v:body.point(-.66+.42*u,.451+.42*v,.042),5)
        for j in range(m+1):mask.extend([round(85*max(0,(m-j-1)/(m-1))**1.4)]*(n+1))
    return obj,mask

def weights(garment):
    h=(np.asarray(garment.p)[:,1]-garment.b.y)/garment.b.h
    if hasattr(garment,'panels'):
        return np.where(((garment.panels==1)&(h<.045))|((garment.panels==2)&(h<.68)),255,0)
    red=np.where(h<.052,255,0)
    red[:garment.after_sleeves]=0
    if hasattr(garment,'scarf_range'):
        start,end=garment.scarf_range
        red[start:end]=np.where(h[start:end]<.774,255,0)
    return red

def export(source,*,cloth=True):
    from model import cache
    directory=cache/('game' if cloth else 'equipment')
    directory.mkdir(exist_ok=True)
    merged=None
    blob=bytearray()
    def append(obj,level,paint,simulation=False):
        nonlocal merged
        d,raw=obj.save(return_parts=True)
        if merged is None:
            merged=copy.deepcopy(d)
            merged['nodes'].pop()
            merged['scenes'][0]['nodes']=[0]
            merged['meshes']=[];merged['accessors']=[];merged['bufferViews']=[]
        order=len(merged['meshes'])
        name=source.name+('_Cloth' if simulation else '')+'_Mesh'+('_LOD'+str(level) if level else '')
        mesh=d['meshes'][0];mesh['name']=name
        mesh['extensions']['EXT_lslib_profile'].update(Cloth=paint is not None,ClothPhysics=simulation,
            ExportOrder=order,LOD=level,LODDistance=distances[level])
        prim=mesh['primitives'][0]
        if paint is not None:
            attr=d['accessors'][prim['attributes']['COLOR_0']]
            offset=d['bufferViews'][attr['bufferView']]['byteOffset']
            colors=np.ndarray((attr['count'],4),np.uint8,raw,offset)
            colors[:,0]=paint
            assert 0<np.count_nonzero(colors[:,0])<len(colors)
            del colors
        # Each mesh was fitted against the identical body. Share one armature.
        new=len(merged['accessors'])
        for a in d['accessors']:a['bufferView']+=len(merged['bufferViews'])
        for b in d['bufferViews']:b['byteOffset']+=len(blob)
        prim['indices']+=new
        for key in prim['attributes']:prim['attributes'][key]+=new
        merged['accessors'].extend(d['accessors'])
        merged['bufferViews'].extend(d['bufferViews'])
        merged['scenes'][0]['nodes'].append(len(merged['nodes']))
        merged['nodes'].append(dict(mesh=order,skin=0,name=name))
        merged['meshes'].append(mesh)
        blob.extend(raw)
    for level in range(len(distances)):
        if level:
            g=type(source)(source.b,getattr(source,'title',source.path),source.code,level)
            g.decorate()
        else:g=source
        append(g,level,weights(g) if cloth and level<3 else None)
        if cloth and level<3:
            surface,paint=proxy(g,level)
            append(surface,level,paint,True)
    merged['buffers'][0]['byteLength']=len(blob)
    js=json.dumps(merged,separators=(',',':')).encode('utf-8')
    js+=b' '*(-len(js)%4)
    out=directory/(source.name+'.glb')
    out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
